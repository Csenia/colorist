import os
import smtplib
from datetime import datetime
from email.message import EmailMessage

from flask import current_app


def _smtp_send(recipient, subject, body, attachment_path=None):
    cfg = current_app.config
    msg = EmailMessage()
    msg['From'] = cfg['MAIL_DEFAULT_SENDER']
    msg['To'] = recipient
    msg['Subject'] = subject
    msg.set_content(body)

    if attachment_path and os.path.exists(attachment_path):
        with open(attachment_path, 'rb') as f:
            data = f.read()
        msg.add_attachment(
            data,
            maintype='application',
            subtype='pdf',
            filename=os.path.basename(attachment_path),
        )

    if cfg['MAIL_USE_SSL']:
        with smtplib.SMTP_SSL(cfg['MAIL_SERVER'], cfg['MAIL_PORT']) as s:
            if cfg['MAIL_USERNAME']:
                s.login(cfg['MAIL_USERNAME'], cfg['MAIL_PASSWORD'])
            s.send_message(msg)
    else:
        with smtplib.SMTP(cfg['MAIL_SERVER'], cfg['MAIL_PORT']) as s:
            if cfg['MAIL_USE_TLS']:
                s.starttls()
            if cfg['MAIL_USERNAME']:
                s.login(cfg['MAIL_USERNAME'], cfg['MAIL_PASSWORD'])
            s.send_message(msg)


def send_report_to_user(user_email, order, pdf_path, season_title):
    subject = f'Ваш отчёт по цветотипу — {season_title}'
    body = (
        f'Здравствуйте!\n\n'
        f'Ваш заказ #{order.id} оплачен и подтверждён.\n'
        f'Определённый цветотип: {season_title}.\n\n'
        f'PDF-отчёт во вложении. Он же всегда доступен в личном кабинете '
        f'на сайте.\n\n'
        f'Напоминаем: сервис носит информационно-развлекательный характер '
        f'и не является профессиональной колористической консультацией.\n\n'
        f'С уважением,\nКоманда «Цветотип AI»'
    )
    _smtp_send(user_email, subject, body, attachment_path=pdf_path)


def notify_admin_about_payment(order, claim_count):
    to_addr = current_app.config.get('ADMIN_NOTIFY_EMAIL')
    if not to_addr:
        return
    subject = f'[Оплата] Заказ #{order.id} — пользователь сообщил об оплате'
    body = (
        f'Пользователь {order.user.email} нажал «Я оплатил» по заказу #{order.id}.\n\n'
        f'Цветотип: {order.season_key}\n'
        f'Сумма: {current_app.config["PRICE_RUB"]} ₽\n'
        f'Время: {datetime.utcnow().strftime("%d.%m.%Y %H:%M UTC")}\n'
        f'Это {claim_count}-е нажатие по данному заказу (максимум 3).\n\n'
        f'Проверьте поступление и подтвердите заказ в админ-панели.'
    )
    try:
        _smtp_send(to_addr, subject, body)
    except Exception as e:
        current_app.logger.error('Не удалось отправить письмо админу: %s', e)


def notify_user_payment_claimed(user_email, order):
    subject = f'Заказ #{order.id} — оплата на проверке'
    body = (
        f'Здравствуйте!\n\n'
        f'Мы получили ваше сообщение об оплате заказа #{order.id}.\n'
        f'Администратор проверит поступление и подтвердит заказ. '
        f'Как только это произойдёт, вы получите PDF-отчёт на этот email '
        f'и увидите его в личном кабинете.\n\n'
        f'С уважением,\nКоманда «Цветотип AI»'
    )
    try:
        _smtp_send(user_email, subject, body)
    except Exception as e:
        current_app.logger.error('Не удалось отправить письмо пользователю: %s', e)