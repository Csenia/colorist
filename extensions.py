from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
from flask_wtf import CSRFProtect
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_mail import Mail

db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
csrf = CSRFProtect()
mail = Mail()


def user_or_ip_key():
    """Ключ для rate limit: user_id если вошёл, иначе IP."""
    from flask_login import current_user
    if current_user.is_authenticated:
        return f'user:{current_user.id}'
    return f'ip:{get_remote_address()}'


limiter = Limiter(key_func=user_or_ip_key)