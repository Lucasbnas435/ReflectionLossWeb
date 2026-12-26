"""
Criação e configuração da aplicação Flask.

``create_app`` monta a aplicação (configuração, CSRF, pastas, rotas,
tratadores de erro e cabeçalhos de segurança). ``app`` é a instância usada
pelo servidor WSGI (PythonAnywhere, Gunicorn).
"""

import logging
import os
import secrets
from typing import Any

from dotenv import load_dotenv
from flask import Flask, Response
from flask_wtf.csrf import CSRFProtect

from src.controllers import register_controllers
from src.controllers.erros import registrar_tratadores_erro
from src.i18n import configurar_idiomas
from src.utils.caminhos import PASTA_PROJETO, garantir_pastas, pasta_static

logger = logging.getLogger(__name__)

csrf = CSRFProtect()

# Um arquivo do VNA tem cerca de 80 KB; o limite evita uploads abusivos
TAMANHO_MAXIMO_UPLOAD_MB = 2

# O site não usa scripts, estilos ou recursos de outros domínios
CABECALHOS_SEGURANCA = {
    "Content-Security-Policy": (
        "default-src 'self'; img-src 'self' data:; object-src 'none'; "
        "base-uri 'self'; form-action 'self'; frame-ancestors 'none'"
    ),
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "strict-origin-when-cross-origin",
}


def _variavel_booleana(nome: str) -> bool:
    """Lê uma variável de ambiente como verdadeiro/falso ("1", "true"...)."""
    return os.getenv(nome, "").strip().lower() in ("1", "true", "sim", "yes")


def create_app(config: dict[str, Any] | None = None) -> Flask:
    """
    Cria e configura a aplicação Flask.

    Args:
        config: Configurações que sobrescrevem as padrões (usado nos testes).
    """
    # Sempre o .env da raiz do projeto, qualquer que seja o diretório atual
    load_dotenv(PASTA_PROJETO / ".env")
    logging.basicConfig(
        level=os.getenv("LOG_LEVEL", "INFO"),
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    app = Flask(
        __name__, static_folder=str(pasta_static()), static_url_path="/static"
    )

    secret_key = os.getenv("SECRET_KEY")
    if not secret_key:
        logger.warning(
            "SECRET_KEY não definida: usando uma chave temporária. "
            "As sessões serão perdidas quando o servidor reiniciar."
        )
        secret_key = secrets.token_hex(32)
    app.config["SECRET_KEY"] = secret_key
    app.config["MAX_CONTENT_LENGTH"] = TAMANHO_MAXIMO_UPLOAD_MB * 1024 * 1024
    app.config["SESSION_COOKIE_HTTPONLY"] = True
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
    # Em produção com HTTPS, defina SESSION_COOKIE_SECURE=1
    app.config["SESSION_COOKIE_SECURE"] = _variavel_booleana(
        "SESSION_COOKIE_SECURE"
    )

    if config:
        app.config.update(config)

    csrf.init_app(app)
    configurar_idiomas(app)
    garantir_pastas()
    register_controllers(app)
    registrar_tratadores_erro(app)

    @app.after_request
    def adicionar_cabecalhos_seguranca(resposta: Response) -> Response:
        """Acrescenta os cabeçalhos de segurança a todas as respostas."""
        for nome, valor in CABECALHOS_SEGURANCA.items():
            resposta.headers.setdefault(nome, valor)
        return resposta

    return app


# Instância usada pelo servidor WSGI (ex.: PythonAnywhere)
app = create_app()


if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG") == "1")
