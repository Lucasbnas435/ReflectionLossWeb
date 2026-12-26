"""
Site languages (English and Portuguese).

The texts in the code and templates are written in English and marked with
``gettext``/``_``; the Portuguese translations live in
``src/translations/pt/LC_MESSAGES/messages.po`` (compiled to ``.mo``).

The language is chosen, in order, by the ``?lang=`` URL parameter (used by
the header button, which also saves the choice in a cookie), by the cookie
and, finally, by the default: English.
"""

from urllib.parse import urlencode

from flask import Flask, Response, request
from flask_babel import Babel, get_locale

DEFAULT_LANGUAGE = "en"
# Language code -> button label, full name and HTML lang attribute
LANGUAGES = {
    "en": {"label": "EN", "name": "English", "html": "en"},
    "pt": {"label": "PT", "name": "Português", "html": "pt-BR"},
}
LANGUAGE_PARAMETER = "lang"
LANGUAGE_COOKIE = "lang"
COOKIE_MAX_AGE_SECONDS = 365 * 24 * 60 * 60


def _valid_language(code: str | None) -> str | None:
    """Returns the code if it is one of the site's languages, or ``None``."""
    return code if code in LANGUAGES else None


def select_language() -> str:
    """Language of the request: ``?lang=`` parameter, cookie or default."""
    return (
        _valid_language(request.args.get(LANGUAGE_PARAMETER))
        or _valid_language(request.cookies.get(LANGUAGE_COOKIE))
        or DEFAULT_LANGUAGE
    )


def current_language() -> str:
    """Code of the language in use (``en`` or ``pt``)."""
    locale = get_locale()
    return locale.language if locale else DEFAULT_LANGUAGE


def url_in_language(code: str) -> str:
    """URL of the current page (same parameters) in the language ``code``."""
    parameters = request.args.to_dict(flat=False)
    parameters[LANGUAGE_PARAMETER] = [code]
    return f"{request.path}?{urlencode(parameters, doseq=True)}"


def configure_languages(app: Flask) -> None:
    """Enables the translations, the language cookie and template helpers."""
    Babel(
        app,
        default_locale=DEFAULT_LANGUAGE,
        locale_selector=select_language,
    )

    @app.after_request
    def save_chosen_language(response: Response) -> Response:
        """Saves the language chosen with the button (``?lang=``)."""
        code = _valid_language(request.args.get(LANGUAGE_PARAMETER))
        if code and request.cookies.get(LANGUAGE_COOKIE) != code:
            response.set_cookie(
                LANGUAGE_COOKIE,
                code,
                max_age=COOKIE_MAX_AGE_SECONDS,
                samesite="Lax",
                secure=app.config["SESSION_COOKIE_SECURE"],
                httponly=True,
            )
        return response

    @app.context_processor
    def language_variables() -> dict[str, object]:
        code = current_language()
        return {
            "current_language": code,
            "html_lang": LANGUAGES[code]["html"],
            "languages": LANGUAGES,
            "url_in_language": url_in_language,
        }
