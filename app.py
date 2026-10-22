import os
from dotenv import load_dotenv
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, '.env'))
import uuid
from datetime import datetime

from flask import (Flask, render_template, request, redirect, url_for,
                   flash, jsonify, send_file, abort, current_app)
from flask_login import (login_user, logout_user, login_required, current_user)
from flask import send_from_directory
from config import Config
from extensions import db, migrate, login_manager, csrf, limiter, mail
from models import User, Order, PaymentRequest
from forms import (RegisterForm, LoginForm, AnalyzeForm,
                   ClaimPaymentForm, AdminConfirmForm, AdminRejectForm)
from color_analyzer import extract_colors
from season_classifier import classify_12_season
from season_data import render_report, SEASON_DATA
from pdf_report import generate_pdf
from mailer import send_report_to_user, notify_admin_about_payment, \
                   notify_user_payment_claimed
from logging_setup import setup_logging, audit
from functools import wraps
from time import time
from flask import session
from werkzeug.security import check_password_hash
from season_data import SEASON_DATA


app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)
migrate.init_app(app, db)
login_manager.init_app(app)
csrf.init_app(app)
mail.init_app(app)
limiter.init_app(app)

login_manager.login_view = 'login'
login_manager.login_message = 'Войдите, чтобы продолжить.'

audit_logger = setup_logging(app)

@app.route('/favicon.ico')
def favicon():
    return send_from_directory(os.path.join(app.root_path, 'static'),
                               'favicon.ico', mimetype='image/vnd.microsoft.icon')

def admin_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not session.get('is_admin'):
            flash('Войдите как администратор.', 'error')
            return redirect(url_for('admin_login', next=request.path))
        if time() - session.get('admin_since', 0) > current_app.config['ADMIN_SESSION_TTL']:
            session.pop('is_admin', None)
            session.pop('admin_since', None)
            flash('Сессия администратора истекла. Войдите заново.', 'error')
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return wrapper

@app.route('/privacy')
def privacy():
    return render_template('privacy.html')

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

@app.context_processor
def inject_season_data():
    return {'SEASON_DATA': SEASON_DATA}

@app.route('/season/<season_key>')
def season_page(season_key):
    from season_data import render_report
    if season_key not in SEASON_DATA:
        abort(404)
    report = render_report(season_key, {})
    return render_template('season.html', report=report, season_key=season_key)
# ===================== Публичные =====================

@app.route('/')
def index():
    return render_template('index.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        if User.query.filter_by(email=email).first():
            flash('Пользователь с таким email уже существует', 'error')
            return render_template('register.html', form=form)

        user = User(email=email)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()

        audit('register', user_id=user.id, email=email)
        login_user(user)
        return redirect(url_for('dashboard'))

    return render_template('register.html', form=form)


@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        user = User.query.filter_by(email=email).first()
        if not user or not user.check_password(form.password.data):
            flash('Неверный email или пароль', 'error')
            return render_template('login.html', form=form)

        login_user(user)
        audit('login', user_id=user.id, email=email)
        return redirect(url_for('dashboard'))

    return render_template('login.html', form=form)


@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))


# ===================== Кабинет =====================

@app.route('/dashboard')
@login_required
def dashboard():
    orders = Order.query.filter_by(user_id=current_user.id)\
                        .order_by(Order.created_at.desc()).all()
    form = AnalyzeForm()
    return render_template('dashboard.html', orders=orders, form=form)


@app.route('/order/new', methods=['POST'])
@login_required
@limiter.limit(lambda: current_app.config['ANALYZE_LIMIT_PER_DAY'])
def create_order():
    form = AnalyzeForm()
    if not form.validate_on_submit():
        for field, errors in form.errors.items():
            for e in errors:
                flash(f'{field}: {e}', 'error')
        return redirect(url_for('dashboard'))

    image_bytes = form.photo.data.read()
    if len(image_bytes) > 8 * 1024 * 1024:
        flash('Файл больше 8 МБ', 'error')
        return redirect(url_for('dashboard'))

    try:
        colors = extract_colors(image_bytes)
    except ValueError as e:
        flash(str(e), 'error')
        return redirect(url_for('dashboard'))
    except Exception as e:
        current_app.logger.exception('Ошибка анализа')
        flash(f'Ошибка анализа: {e}', 'error')
        return redirect(url_for('dashboard'))

    result = classify_12_season(colors['skin'], colors['hair'], colors['eye'])

    order = Order(
        user_id=current_user.id,
        season_key=result['season'],
        skin_lab=colors['skin'],
        hair_lab=colors['hair'],
        eye_lab=colors['eye'],
        undertone=result['undertone'],
        lightness=result['lightness'],
        contrast=result['contrast'],
        status='pending',
    )
    db.session.add(order)
    db.session.commit()

    audit('order_created', order_id=order.id, user_id=current_user.id,
          season=order.season_key)

    return redirect(url_for('payment', order_id=order.id))


@app.route('/order/<int:order_id>/payment', methods=['GET', 'POST'])
@login_required
def payment(order_id):
    order = Order.query.get_or_404(order_id)
    if order.user_id != current_user.id and not current_user.is_admin:
        abort(403)

    form = ClaimPaymentForm()
    limit = current_app.config['PAYMENT_REQUEST_LIMIT']

    if form.validate_on_submit():
        if order.is_paid():
            flash('Заказ уже оплачен.', 'info')
            return redirect(url_for('report', order_id=order.id))

        if not order.can_claim(limit):
            flash(f'Вы уже сообщали об оплате {limit} раз. '
                  f'Дождитесь проверки администратором.', 'error')
            return redirect(url_for('payment', order_id=order.id))

        # Фиксируем запрос
        pr = PaymentRequest(order_id=order.id, user_id=current_user.id,
                            note=form.note.data or '')
        db.session.add(pr)
        order.claim_count += 1
        order.last_claim_at = datetime.utcnow()
        order.status = 'payment_claimed' if order.status == 'pending' else order.status
        db.session.commit()

        audit('payment_claim', order_id=order.id, user_id=current_user.id,
              claim_count=order.claim_count)

        # Письмо админу (асинхронно было бы лучше; сейчас синхронно)
        try:
            notify_admin_about_payment(order, order.claim_count)
            pr.notified = True
            db.session.commit()
        except Exception:
            current_app.logger.exception('Не удалось уведомить админа')

        try:
            notify_user_payment_claimed(current_user.email, order)
        except Exception:
            current_app.logger.exception('Не удалось уведомить пользователя')

        flash('Спасибо! Мы получили ваше сообщение. '
              'Администратор проверит оплату и подтвердит заказ.', 'success')
        return redirect(url_for('dashboard'))

    return render_template(
        'payment.html',
        order=order,
        form=form,
        card_number=current_app.config['CARD_NUMBER'],
        card_holder=current_app.config['CARD_HOLDER'],
        price=current_app.config['PRICE_RUB'],
        claims_left=max(0, limit - order.claim_count),
        disclaimer=current_app.config.get('DISCLAIMER',
            'Сервис носит информационно-развлекательный характер, '
            'не является профессиональной колористической консультацией.'),
    )


@app.route('/order/<int:order_id>/report')
@login_required
def report(order_id):
    order = Order.query.get_or_404(order_id)
    if order.user_id != current_user.id and not current_user.is_admin:
        abort(403)
    if not order.is_paid():
        flash('Отчёт появится после подтверждения оплаты администратором.', 'error')
        return redirect(url_for('payment', order_id=order.id))

    full = render_report(order.season_key, {
        'undertone': order.undertone,
        'lightness': order.lightness,
        'contrast':  order.contrast,
        'raw': {
            'skin': order.skin_lab,
            'hair': order.hair_lab,
            'eye':  order.eye_lab,
        }
    })
    return render_template('report.html', report=full, order=order)


@app.route('/order/<int:order_id>/pdf')
@login_required
def download_pdf(order_id):
    order = Order.query.get_or_404(order_id)
    if order.user_id != current_user.id and not current_user.is_admin:
        abort(403)
    if not order.is_paid() or not order.pdf_path:
        abort(404)
    if not os.path.exists(order.pdf_path):
        abort(404)
    return send_file(
        order.pdf_path,
        as_attachment=True,
        download_name=f'colorist_report_{order.id}.pdf'
    )


# ===================== Админ =====================
@app.route('/admin/login', methods=['GET', 'POST'])
@limiter.limit("5 per minute")
def admin_login():
    if session.get('is_admin'):
        return redirect(url_for('admin_panel'))

    if request.method == 'POST':
        login = (request.form.get('login') or '').strip()
        password = request.form.get('password') or ''

        cfg_login = current_app.config['ADMIN_LOGIN']
        cfg_hash = current_app.config['ADMIN_PASSWORD_HASH']

        if (cfg_login and cfg_hash
                and login == cfg_login
                and check_password_hash(cfg_hash, password)):
            session['is_admin'] = True
            session['admin_since'] = time()
            session['admin_login'] = login          # ← только здесь!
            audit('admin_login_ok', login=login, ip=request.remote_addr)
            nxt = request.args.get('next') or url_for('admin_panel')
            if not nxt.startswith('/'):
                nxt = url_for('admin_panel')
            return redirect(nxt)

        audit('admin_login_fail', login=login, ip=request.remote_addr)
        flash('Неверный логин или пароль администратора.', 'error')

    return render_template('admin_login.html')

@app.route('/admin/logout')
def admin_logout():
    session.pop('is_admin', None)
    session.pop('admin_since', None)
    flash('Вы вышли из админ-панели.', 'info')
    return redirect(url_for('index'))

@app.route('/admin')
@login_required
def admin_panel():
    

    status = request.args.get('status', 'pending')
    query = Order.query
    if status != 'all':
        query = query.filter_by(status=status)
    orders = query.order_by(Order.created_at.desc()).all()

    confirm_form = AdminConfirmForm()
    reject_form = AdminRejectForm()
    return render_template('admin.html', orders=orders, status=status,
                           confirm_form=confirm_form, reject_form=reject_form)


@app.route('/admin/order/<int:order_id>/confirm', methods=['POST'])
@login_required
def admin_confirm(order_id):
    

    form = AdminConfirmForm()
    if not form.validate_on_submit():
        abort(400)

    order = Order.query.get_or_404(order_id)
    if order.is_paid():
        flash('Заказ уже подтверждён.', 'info')
        return redirect(url_for('admin_panel'))

    order.status = 'paid'
    order.paid_at = datetime.utcnow()

    full = render_report(order.season_key, {
        'undertone': order.undertone,
        'lightness': order.lightness,
        'contrast':  order.contrast,
        'raw': {
            'skin': order.skin_lab,
            'hair': order.hair_lab,
            'eye':  order.eye_lab,
        }
    })

    pdf_dir = current_app.config['PDF_DIR']
    os.makedirs(pdf_dir, exist_ok=True)
    pdf_path = os.path.join(pdf_dir,
                            f'order_{order.id}_{uuid.uuid4().hex[:8]}.pdf')

    try:
        generate_pdf(full, pdf_path)
        order.pdf_path = pdf_path
    except Exception as e:
        current_app.logger.exception('Ошибка генерации PDF')
        flash(f'PDF не сгенерирован: {e}', 'error')

    # Отправляем PDF пользователю
    if order.pdf_path:
        try:
            season_title = SEASON_DATA.get(order.season_key, {}).get('title',
                                                                     order.season_key)
            send_report_to_user(order.user.email, order, order.pdf_path,
                                season_title)
            order.email_sent_at = datetime.utcnow()
            audit('email_sent', order_id=order.id, to=order.user.email)
        except Exception:
            current_app.logger.exception('Не удалось отправить PDF пользователю')

    db.session.commit()
    audit('order_confirmed', order_id=order.id, admin=session.get('admin_login', 'admin'))
    flash(f'Заказ #{order.id} подтверждён, PDF отправлен пользователю.', 'success')
    return redirect(url_for('admin_panel'))



@app.route('/admin/order/<int:order_id>/reject', methods=['POST'])
@login_required
def admin_reject(order_id):
    

    form = AdminRejectForm()
    if not form.validate_on_submit():
        abort(400)

    order = Order.query.get_or_404(order_id)
    order.status = 'rejected'
    order.admin_note = form.note.data or ''
    db.session.commit()
    audit('order_rejected', order_id=order.id, admin=current_user.email)
    flash(f'Заказ #{order.id} отклонён.', 'info')
    return redirect(url_for('admin_panel'))


# ===================== Обработчики ошибок =====================

@app.errorhandler(429)
def ratelimit_handler(e):
    flash('Слишком много запросов. Попробуйте позже.', 'error')
    return redirect(url_for('dashboard'))


@app.errorhandler(403)
def forbidden(e):
    return render_template('base.html',
                           content='<h1>403 — Доступ запрещён</h1>'), 403


if __name__ == '__main__':
    print('>>> app.py дошёл до app.run', flush=True)
    print('>>> MediaPipe инициализирован?', flush=True)
    app.run(debug=False, host='127.0.0.1', port=5001, use_reloader=False)