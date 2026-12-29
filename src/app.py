"""
Flask application setup.

``create_app`` builds the application (configuration, CSRF, folders, routes,
error handlers and security headers). ``app`` is the instance used by the
WSGI server (PythonAnywhere, Gunicorn).
"""

import logging
import mimetypes
import os
import secrets
from typing import Any

from dotenv import load_dotenv
from flask import Flask, Response
from flask_wtf.csrf import CSRFProtect

from src.controllers import register_controllers
from src.controllers.errors import register_error_handlers
from src.i18n import configure_languages
from src.utils.paths import PROJECT_FOLDER, ensure_folders, static_folder

logger = logging.getLogger(__name__)

# Some systems (Windows, minimal containers) do not know the type of the
# web font served from static/fonts
mimetypes.add_type("font/woff2", ".woff2")

csrf = CSRFProtect()

# A VNA file is about 80 KB; the limit prevents abusive uploads
MAX_UPLOAD_SIZE_MB = 2

# The site does not use scripts, styles or resources from other domains
SECURITY_HEADERS = {
    "Content-Security-Policy": (
        "default-src 'self'; img-src 'self' data:; object-src 'none'; "
        "base-uri 'self'; form-action 'self'; frame-ancestors 'none'"
    ),
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "strict-origin-when-cross-origin",
}


def _env_flag(name: str) -> bool:
    """Reads an environment variable as true/false ("1", "true"...)."""
    return os.getenv(name, "").strip().lower() in ("1", "true", "yes")


def create_app(config: dict[str, Any] | None = None) -> Flask:
    """
    Creates and configures the Flask application.

    Args:
        config: Settings that override the defaults (used by the tests).
    """
    # Always the .env at the project root, whatever the working directory
    load_dotenv(PROJECT_FOLDER / ".env")
    logging.basicConfig(
        level=os.getenv("LOG_LEVEL", "INFO"),
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    app = Flask(
        __name__, static_folder=str(static_folder()), static_url_path="/static"
    )

    secret_key = os.getenv("SECRET_KEY")
    if not secret_key:
        logger.warning(
            "SECRET_KEY is not set: using a temporary key. "
            "Sessions will be lost when the server restarts."
        )
        secret_key = secrets.token_hex(32)
    app.config["SECRET_KEY"] = secret_key
    app.config["MAX_CONTENT_LENGTH"] = MAX_UPLOAD_SIZE_MB * 1024 * 1024
    app.config["SESSION_COOKIE_HTTPONLY"] = True
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
    # In production with HTTPS, set SESSION_COOKIE_SECURE=1
    app.config["SESSION_COOKIE_SECURE"] = _env_flag("SESSION_COOKIE_SECURE")

    if config:
        app.config.update(config)

    csrf.init_app(app)
    configure_languages(app)
    ensure_folders()
    register_controllers(app)
    register_error_handlers(app)

    @app.after_request
    def add_security_headers(response: Response) -> Response:
        """Adds the security headers to every response."""
        for name, value in SECURITY_HEADERS.items():
            response.headers.setdefault(name, value)
        return response

    return app


# Instance used by the WSGI server (e.g. PythonAnywhere)
app = create_app()


if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG") == "1")
