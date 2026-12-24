import logging
import os
import secrets

from dotenv import load_dotenv
from flask import Flask
from flask_wtf.csrf import CSRFProtect

from src.controllers import register_controllers
from src.controllers.erros import registrar_tratadores_erro
from src.utils.caminhos import garantir_pastas, pasta_static

logger = logging.getLogger(__name__)

csrf = CSRFProtect()

# Um arquivo do VNA tem cerca de 80 KB; o limite evita uploads abusivos
TAMANHO_MAXIMO_UPLOAD_MB = 2


def create_app(config: dict | None = None) -> Flask:
    """Cria e configura a aplicação Flask."""
    load_dotenv()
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

    if config:
        app.config.update(config)

    csrf.init_app(app)
    garantir_pastas()
    register_controllers(app)
    registrar_tratadores_erro(app)
    return app


# Instância usada pelo servidor WSGI (ex.: PythonAnywhere)
app = create_app()


if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG") == "1")
