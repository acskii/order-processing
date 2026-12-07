"""Flask application factory."""

from flask import Flask
from config import config
from app.extensions import db
from app.db_connector import get_session, get_connection


def create_app(config_name=None):
    """Application factory pattern.

    Args:
        config_name: Configuration name ('development', 'production', 'default').

    Returns:
        Configured Flask application instance.
    """
    if config_name is None:
        config_name = 'default'

    app_config = config.get(config_name, config['default'])
    app = Flask(__name__)
    app.config.from_object(app_config)

    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message_category = 'warning'

    # Register blueprints
    from app.routes import register_blueprints
    register_blueprints(app)

    # Create tables
    with app.app_context():
        db.create_all()

    return app
