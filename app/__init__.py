# app/__init__.py
from flask import Flask
from flask_babel import Babel
from app.config import Config
import logging

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    babel = Babel(app)

    # Logging hier konfigurieren, mit app.config statt current_app
    logging.basicConfig(
        filename=app.config.get("CONTACT_LOG_FILE", "contact_form.log"),
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s"
    )

    from .routes import root_bp
    app.register_blueprint(root_bp)

    return app
