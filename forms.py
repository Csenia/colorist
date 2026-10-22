from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileRequired, FileAllowed
from wtforms import StringField, PasswordField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, Email, Length, EqualTo
from wtforms import BooleanField
from wtforms.validators import DataRequired


class RegisterForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Пароль', validators=[DataRequired(), Length(min=6)])
    password2 = PasswordField('Повторите пароль',
                              validators=[DataRequired(), EqualTo('password')])
    agree = BooleanField(
        'Я согласен с обработкой персональных данных',
        validators=[DataRequired(message='Нужно согласие на обработку данных')],
    )
    submit = SubmitField('Создать аккаунт')



class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Пароль', validators=[DataRequired()])
    submit = SubmitField('Войти')


class AnalyzeForm(FlaskForm):
    photo = FileField('Фото', validators=[
        FileRequired(),
        FileAllowed(['jpg', 'jpeg', 'png', 'webp'], 'Только изображения'),
    ])
    agree = BooleanField(
        'Я согласен с обработкой персональных данных',
        validators=[DataRequired(message='Нужно согласие на обработку данных')],
    )
    submit = SubmitField('Проанализировать фото')


class ClaimPaymentForm(FlaskForm):
    note = TextAreaField('Комментарий к переводу (необязательно)',
                         validators=[Length(max=500)])
    submit = SubmitField('Я оплатил')


class AdminConfirmForm(FlaskForm):
    """Форма без полей — нужна только для CSRF при подтверждении."""
    submit = SubmitField('Подтвердить оплату')


class AdminRejectForm(FlaskForm):
    note = TextAreaField('Причина', validators=[Length(max=500)])
    submit = SubmitField('Отклонить')