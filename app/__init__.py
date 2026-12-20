import os
import logging
from flask import Flask, jsonify
from flask_cors import CORS
from app.config import Config
from app.extensions import jwt, limiter, swagger
from app.models.product_model import db
from app.models.category_product_models import Category, ProductItem
from app.models.user_model import User
from app.routes.product_routes import product_bp
from app.routes.product_db_routes import product_db_bp
from app.routes.advanced_routes import advanced_bp
from app.routes.mongo_log_routes import mongo_bp
from app.routes.validation_routes import val_bp
from app.routes.auth_jwt_routes import auth_bp
from app.routes.swagger_doc_routes import doc_bp  # [BARU Pertemuan 13]
from app.utils.error_handlers import register_error_handlers


def _setup_logging(app):
    """Log galat ke logs/app_error.log (+ terminal) untuk Global Error Handler (Pertemuan 10)."""
    logger = logging.getLogger("backend_error_logger")
    if logger.handlers:
        return
    os.makedirs("logs", exist_ok=True)
    fmt = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")
    fh = logging.FileHandler(os.path.join("logs", "app_error.log"), encoding="utf-8")
    fh.setFormatter(fmt)
    sh = logging.StreamHandler()
    sh.setFormatter(fmt)
    logger.setLevel(logging.INFO)
    logger.addHandler(fh)
    logger.addHandler(sh)


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config is not None:
        app.config.update(test_config)

    _setup_logging(app)

    # 1. Inisialisasi Database, JWT, & Rate Limiter
    db.init_app(app)
    jwt.init_app(app)
    limiter.init_app(app)
    swagger.init_app(app)  # Mengaktifkan portal dokumentasi interaktif pada /apidocs/

    # Portal dokumentasi tidak boleh terkena batas laju (Swagger UI memuat banyak berkas statis)
    limiter.exempt(app.blueprints["flasgger"])

    # Pesan galat JWT dalam format JSON seragam (401), sama dengan Pertemuan 11
    @jwt.unauthorized_loader
    def jwt_missing(reason):
        return jsonify({"status": "fail", "code": 401,
                        "message": f"Token otorisasi diperlukan: {reason}"}), 401

    @jwt.invalid_token_loader
    def jwt_invalid(reason):
        return jsonify({"status": "fail", "code": 401,
                        "message": f"Token JWT tidak valid: {reason}"}), 401

    @jwt.expired_token_loader
    def jwt_expired(jwt_header, jwt_payload):
        return jsonify({"status": "fail", "code": 401,
                        "message": "Token JWT telah kedaluwarsa, silakan login ulang"}), 401

    # 2. Konfigurasi Whitelist CORS khusus untuk rute /api/*
    CORS(
        app,
        resources={r"/api/*": {"origins": app.config["ALLOWED_ORIGINS"]}},
        methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        allow_headers=["Content-Type", "Authorization"],
        supports_credentials=False
    )

    # 3. HTTP Security Response Headers (OWASP Hardening)
    @app.after_request
    def apply_security_headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Cache-Control"] = "no-store"
        return response

    # 4. Handler Khusus HTTP 429 (Rate Limit Exceeded)
    @app.errorhandler(429)
    def ratelimit_handler(error):
        return jsonify({
            "status": "fail",
            "code": 429,
            "message": f"Terlalu banyak permintaan. Silakan coba lagi nanti ({error.description})."
        }), 429

    # Registrasi seluruh Blueprint (Pertemuan 4-12)
    app.register_blueprint(product_bp)
    app.register_blueprint(product_db_bp)
    app.register_blueprint(advanced_bp)
    app.register_blueprint(mongo_bp)
    app.register_blueprint(val_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(doc_bp)  # [BARU Pertemuan 13] katalog terdokumentasi OpenAPI 3.0

    register_error_handlers(app)

    with app.app_context():
        db.create_all()

    return app
