import os
import logging
from logging.handlers import RotatingFileHandler


def setup_logging(app):
    log_dir = app.config['LOG_DIR']
    os.makedirs(log_dir, exist_ok=True)

    level = getattr(logging, app.config['LOG_LEVEL'].upper(), logging.INFO)

    # Общий лог приложения
    handler = RotatingFileHandler(
        os.path.join(log_dir, 'app.log'),
        maxBytes=5 * 1024 * 1024,
        backupCount=10,
        encoding='utf-8',
    )
    handler.setLevel(level)
    handler.setFormatter(logging.Formatter(
        '%(asctime)s [%(levelname)s] %(name)s: %(message)s'
    ))

    # Отдельный лог для платежей/анализов
    audit = RotatingFileHandler(
        os.path.join(log_dir, 'audit.log'),
        maxBytes=5 * 1024 * 1024,
        backupCount=20,
        encoding='utf-8',
    )
    audit.setLevel(logging.INFO)
    audit.setFormatter(logging.Formatter(
        '%(asctime)s %(message)s'
    ))
    audit_logger = logging.getLogger('audit')
    audit_logger.addHandler(audit)
    audit_logger.setLevel(logging.INFO)
    audit_logger.propagate = False

    # Корневой логгер
    root = logging.getLogger()
    root.setLevel(level)
    root.addHandler(handler)

    # Sentry
    dsn = app.config.get('SENTRY_DSN')
    if dsn:
        import sentry_sdk
        from sentry_sdk.integrations.flask import FlaskIntegration
        sentry_sdk.init(
            dsn=dsn,
            integrations=[FlaskIntegration()],
            traces_sample_rate=0.1,
            environment=os.environ.get('FLASK_ENV', 'production'),
        )
        app.logger.info('Sentry инициализирован')

    return audit_logger


def audit(event, **fields):
    """Записать событие в audit.log."""
    import logging
    logger = logging.getLogger('audit')
    parts = [f'event={event}']
    for k, v in fields.items():
        parts.append(f'{k}={v}')
    logger.info(' '.join(parts))