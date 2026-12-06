"""Route blueprint registration."""

from flask import Blueprint
from app.routes.auth import auth_bp
from app.routes.shared import shared_bp
from app.routes.admin import admin_bp
from app.routes.customer import customer_bp


def register_blueprints(app):
    """Register all route blueprints with the Flask app."""
    app.register_blueprint(auth_bp)
    app.register_blueprint(shared_bp)
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(customer_bp, url_prefix='/customer')
