"""
Error handling: invalid VNA file, invalid parameters, expired form (CSRF),
HTTP errors and unexpected errors.
"""

import logging

from flask import Flask, flash, redirect, render_template, url_for
from flask.typing import ResponseReturnValue
from flask_babel import gettext as _
from flask_babel import lazy_gettext
from flask_wtf.csrf import CSRFError
from werkzeug.exceptions import HTTPException

from src.exceptions import InvalidParameterError, InvalidVnaFileError

logger = logging.getLogger(__name__)

HTTP_ERROR_TITLES = {
    404: lazy_gettext("Page not found"),
    405: lazy_gettext("Method not allowed for this page"),
    413: lazy_gettext("The uploaded file is too large"),
}


def register_error_handlers(app: Flask) -> None:
    """Registers the site's error handlers on the application."""

    @app.errorhandler(InvalidVnaFileError)
    def invalid_file(error: InvalidVnaFileError) -> ResponseReturnValue:
        """Error page with the problem found in the file (HTTP 400)."""
        logger.warning("Invalid uploaded file: %s", error)
        return (
            render_template(
                "error.html", detail=str(error), show_instructions=True
            ),
            400,
        )

    @app.errorhandler(InvalidParameterError)
    def invalid_parameter(
        error: InvalidParameterError,
    ) -> ResponseReturnValue:
        """Goes back to the information page with the error message."""
        logger.info("Invalid parameter: %s", error)
        flash(str(error), "error")
        return redirect(url_for("pages.information"))

    @app.errorhandler(CSRFError)
    def expired_form(error: CSRFError) -> ResponseReturnValue:
        """Missing or expired CSRF token: asks the user to upload again."""
        logger.info("CSRF check failed: %s", error.description)
        flash(
            _("The form has expired. Select the file and upload it again."),
            "error",
        )
        return redirect(url_for("upload.upload_file"))

    @app.errorhandler(HTTPException)
    def http_error(error: HTTPException) -> ResponseReturnValue:
        """Error page keeping the HTTP status code (404, 405, 413...)."""
        code = error.code or 500
        logger.info("HTTP error %s in request: %s", code, error)
        title = str(HTTP_ERROR_TITLES.get(code, error.name))
        detail = None
        if code == 413:
            limit_mb = app.config["MAX_CONTENT_LENGTH"] // (1024 * 1024)
            detail = _(
                "The limit is %(limit)s MB; a VNA file is usually about "
                "80 KB.",
                limit=limit_mb,
            )
        return (
            render_template("error.html", title=title, detail=detail),
            code,
        )

    @app.errorhandler(Exception)
    def unexpected_error(error: Exception) -> ResponseReturnValue:
        """Logs the error with its traceback and shows a generic page (500)."""
        logger.exception("Unexpected error: %s", error)
        return (
            render_template(
                "error.html",
                title=_("An unexpected error occurred"),
                detail=_(
                    "Try again. If the problem persists, "
                    "upload the file again."
                ),
            ),
            500,
        )
