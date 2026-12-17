from flask import Flask, Response, request, g
from flask_sqlalchemy import SQLAlchemy
from config import app_config
from prometheus_client import (
    Counter,
    Histogram,
    Gauge,
    generate_latest,
    CONTENT_TYPE_LATEST
)
import os
import time

db = SQLAlchemy()

# Métricas de ServiceDesk

http_requests_total = Counter(
    "servicedesk_http_requests_total",
    "Número total de peticiones HTTP"
)

http_errors_total = Counter(
    "servicedesk_http_errors_total",
    "Número total de respuestas HTTP de error"
)

http_request_duration_seconds = Histogram(
    "servicedesk_http_request_duration_seconds",
    "Tiempo de respuesta de las peticiones HTTP"
)

application_up = Gauge(
    "servicedesk_application_up",
    "Estado de la aplicación"
)

database_up = Gauge(
    "servicedesk_database_up",
    "Disponibilidad de la base de datos"
)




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

    application_up.set(1)

    def check_database():
        try:
            db.session.execute(db.text("SELECT 1"))
            database_up.set(1)
            return True

        except Exception:
            db.session.rollback()
            database_up.set(0)
            return False

    # Inicio de la medición
    @app.before_request
    def before_request():
        if request.path != "/metrics":
            g.start_time = time.perf_counter()

    # Registro de las métricas
    @app.after_request
    def after_request(response):
        if request.path != "/metrics":
            http_requests_total.inc()

            if response.status_code >= 400:
                http_errors_total.inc()

            if hasattr(g, "start_time"):
                duration = time.perf_counter() - g.start_time
                http_request_duration_seconds.observe(duration)

        return response

    # Endpoint de métricas
    @app.route("/metrics")
    def metrics_endpoint():
        check_database()

        return Response(
            generate_latest(),
            content_type=CONTENT_TYPE_LATEST
        )

    # Endpoint health
    @app.route("/health")
    def health():
        if check_database():
            return {
                "status": "ok",
                "database": "ok"
            }, 200

        return {
            "status": "error",
            "database": "error"
        }, 503


    return app