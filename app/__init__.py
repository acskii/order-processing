# winget install GnuWin32.Make (and add it to PATH and use & "$env:Path += ";C:\Program Files (x86)\GnuWin32\bin"" test if all else fails)

# docker compose exec -T mysql mysql -u root -proot bookstore -e "SHOW TRIGGERS\G"
# Get-Content -Raw test/test_triggers.sql | docker compose exec -T mysql mysql -u root -proot --force bookstore

"""Flask application factory"""

from flask import Flask
from flask_login import LoginManager
from app.models import Base, User
from config import config
from .db_connector import session, remove_session, get_engine

login_manager = LoginManager()
db = session

def create_app(config_name=None):
    if config_name is None:
        config_name = 'default'

    app_config = config.get(config_name, config['default'])
    app = Flask(__name__)
    app.config.from_object(app_config)

    # Database
    engine = get_engine()

    # Close the per-thread Session at end of every request/app-context.
    @app.teardown_appcontext
    def _shutdown_session(exception=None):
        remove_session()

    # Login Management
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message_category = 'warning'

    # Load user
    @login_manager.user_loader
    def load_user(user_id):
        try:
            return db.get(User, int(user_id))
        except (TypeError, ValueError):
            return None

    # Blueprints
    from app.routes import register_blueprints
    register_blueprints(app)

    # Create tables
    Base.metadata.create_all(engine)

    return app
