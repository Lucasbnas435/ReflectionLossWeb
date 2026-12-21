from flask import Flask

from .arquivo import arquivo_bp
from .graficos import graficos_bp
from .paginas import paginas_bp


def register_controllers(app: Flask) -> None:
    app.register_blueprint(paginas_bp)
    app.register_blueprint(arquivo_bp)
    app.register_blueprint(graficos_bp)
