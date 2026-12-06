from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from config import app_config
import os

db = SQLAlchemy()


def create_app(config_name):
    app = Flask(__name__)

    app.config.from_object(app_config[config_name])
    app.config["SQLALCHEMY_DATABASE_URI"] = os.environ["DATABASE_URI"]

    db.init_app(app)

    from app import models

    from .api import api as api_blueprint
    app.register_blueprint(api_blueprint, url_prefix='/api')
    
    from .html import html as html_blueprint
    app.register_blueprint(html_blueprint)

    return app