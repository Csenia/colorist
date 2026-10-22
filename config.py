import os
from dotenv import load_dotenv


class Config:
    SECRET_KEY = os.environ['SECRET_KEY']

    SQLALCHEMY_DATABASE_URI = os.environ['DATABASE_URL']
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Платёжные реквизиты
    CARD_NUMBER = os.environ.get('CARD_NUMBER', '0000 0000 0000 0000')
    CARD_HOLDER = os.environ.get('CARD_HOLDER', 'Ксюхаа.')
    PRICE_RUB   = int(os.environ.get('PRICE_RUB', '100'))

    # Кому отправлять письма о новых оплатах
    ADMIN_NOTIFY_EMAIL = os.environ.get('ADMIN_NOTIFY_EMAIL', '')

    # Отдельный вход администратора
    ADMIN_LOGIN = os.environ.get('ADMIN_LOGIN', '')
    ADMIN_PASSWORD_HASH = os.environ.get('ADMIN_PASSWORD_HASH', '')

    # Сколько секунд живёт админ-сессия (по умолчанию 1 час)
    ADMIN_SESSION_TTL = int(os.environ.get('ADMIN_SESSION_TTL', '3600'))

    PDF_DIR = os.environ.get('PDF_DIR', 'generated_reports')

    # Rate limiting
    ANALYZE_LIMIT_PER_DAY = os.environ.get('ANALYZE_LIMIT_PER_DAY', '5 per day')
    PAYMENT_REQUEST_LIMIT = 3

    # Mail (SMTP)
    MAIL_SERVER   = os.environ.get('MAIL_SERVER', 'smtp.yandex.ru')
    MAIL_PORT     = int(os.environ.get('MAIL_PORT', '465'))
    MAIL_USE_SSL  = os.environ.get('MAIL_USE_SSL', 'true').lower() == 'true'
    MAIL_USE_TLS  = os.environ.get('MAIL_USE_TLS', 'false').lower() == 'true'
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME', '')
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD', '')
    MAIL_DEFAULT_SENDER = os.environ.get('MAIL_DEFAULT_SENDER', MAIL_USERNAME)

    SENTRY_DSN = os.environ.get('SENTRY_DSN', '')

    LOG_DIR   = os.environ.get('LOG_DIR', 'logs')
    LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO')