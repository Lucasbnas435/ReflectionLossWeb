# Minimal types for Flask-Babel 4.0.0, which publishes no type hints.
# They cover only what the project uses; version 5 (typed) needs Python 3.11+.
from collections.abc import Callable
from typing import Any

from babel.core import Locale
from flask import Flask

class LazyString:
    def __str__(self) -> str: ...
    def __html__(self) -> str: ...

class Babel:
    def __init__(
        self,
        app: Flask | None = ...,
        default_locale: str = ...,
        default_translation_directories: str = ...,
        default_domain: str = ...,
        default_timezone: str = ...,
        locale_selector: Callable[[], str | None] | None = ...,
        timezone_selector: Callable[[], str | None] | None = ...,
        **kwargs: Any,
    ) -> None: ...

def get_locale() -> Locale | None: ...
def gettext(string: str, **variables: Any) -> str: ...
def lazy_gettext(string: str, **variables: Any) -> LazyString: ...
