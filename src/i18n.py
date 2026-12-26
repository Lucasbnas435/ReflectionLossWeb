"""
Idiomas do site (inglês e português).

Os textos do código e dos templates estão em português e são marcados com
``gettext``/``_``; as traduções para o inglês ficam em
``src/translations/en/LC_MESSAGES/messages.po`` (compilado em ``.mo``).

O idioma é escolhido, em ordem, pelo parâmetro ``?lang=`` da URL (usado pelo
botão do cabeçalho, que também grava a escolha num cookie), pelo cookie e,
por fim, pelo padrão: inglês.
"""

from urllib.parse import urlencode

from flask import Flask, Response, request
from flask_babel import Babel, get_locale

IDIOMA_PADRAO = "en"
# Código do idioma -> rótulo do botão e atributo lang do HTML
IDIOMAS = {
    "en": {"rotulo": "EN", "nome": "English", "html": "en"},
    "pt": {"rotulo": "PT", "nome": "Português", "html": "pt-BR"},
}
PARAMETRO_IDIOMA = "lang"
COOKIE_IDIOMA = "idioma"
DURACAO_COOKIE_SEGUNDOS = 365 * 24 * 60 * 60


def _idioma_valido(codigo: str | None) -> str | None:
    """Devolve o código se for um idioma do site, ou ``None``."""
    return codigo if codigo in IDIOMAS else None


def selecionar_idioma() -> str:
    """Idioma da requisição: parâmetro ``?lang=``, cookie ou o padrão."""
    return (
        _idioma_valido(request.args.get(PARAMETRO_IDIOMA))
        or _idioma_valido(request.cookies.get(COOKIE_IDIOMA))
        or IDIOMA_PADRAO
    )


def idioma_atual() -> str:
    """Código do idioma em uso (``en`` ou ``pt``)."""
    locale = get_locale()
    return locale.language if locale else IDIOMA_PADRAO


def url_no_idioma(codigo: str) -> str:
    """URL da página atual (com os mesmos parâmetros) no idioma ``codigo``."""
    parametros = request.args.to_dict(flat=False)
    parametros[PARAMETRO_IDIOMA] = [codigo]
    return f"{request.path}?{urlencode(parametros, doseq=True)}"


def configurar_idiomas(app: Flask) -> None:
    """Ativa as traduções, o cookie do idioma e as funções dos templates."""
    Babel(
        app,
        default_locale=IDIOMA_PADRAO,
        locale_selector=selecionar_idioma,
    )

    @app.after_request
    def gravar_idioma_escolhido(resposta: Response) -> Response:
        """Guarda no cookie o idioma escolhido pelo botão (``?lang=``)."""
        codigo = _idioma_valido(request.args.get(PARAMETRO_IDIOMA))
        if codigo and request.cookies.get(COOKIE_IDIOMA) != codigo:
            resposta.set_cookie(
                COOKIE_IDIOMA,
                codigo,
                max_age=DURACAO_COOKIE_SEGUNDOS,
                samesite="Lax",
                secure=app.config["SESSION_COOKIE_SECURE"],
                httponly=True,
            )
        return resposta

    @app.context_processor
    def variaveis_de_idioma() -> dict[str, object]:
        codigo = idioma_atual()
        return {
            "idioma_atual": codigo,
            "idioma_html": IDIOMAS[codigo]["html"],
            "idiomas": IDIOMAS,
            "url_no_idioma": url_no_idioma,
        }
