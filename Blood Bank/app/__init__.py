"""
Flask Application Factory
Initializes the Flask app with all configurations and blueprints
"""

from flask import Flask, redirect, url_for
from app.config import config
from app.database import Database, close_db


def create_app(config_name='default'):
    """
    Application factory function
    Creates and configures the Flask application
    """
    
    # Create Flask app
    app = Flask(__name__)
    
    # Load configuration
    app.config.from_object(config[config_name])
    
    # Initialize database connection pool
    with app.app_context():
        Database.initialize_pool(config[config_name])
    
    # Register teardown function
    app.teardown_appcontext(close_db)
    
    # Register blueprints (route handlers)
    from app.routes.auth import auth_bp
    from app.routes.donor import donor_bp
    from app.routes.blood_unit import blood_unit_bp
    from app.routes.hospital import hospital_bp
    from app.routes.blood_request import blood_request_bp
    from app.routes.dashboard import dashboard_bp
    
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(donor_bp, url_prefix='/donors')
    app.register_blueprint(blood_unit_bp, url_prefix='/blood-units')
    app.register_blueprint(hospital_bp, url_prefix='/hospitals')
    app.register_blueprint(blood_request_bp, url_prefix='/requests')
    app.register_blueprint(dashboard_bp, url_prefix='/dashboard')
    
    # Register main route - redirect to login
    @app.route('/')
    def index():
        return redirect(url_for('auth.login'))
    
    return app
