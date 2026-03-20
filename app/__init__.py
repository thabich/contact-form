# app/__init__.py
from flask import Flask
from flask_babel import Babel
from app.config import Config

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    babel = Babel(app)
    # Importiere Routes
    from .routes import root_bp
    app.register_blueprint(root_bp)

    return app
