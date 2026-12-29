from flask import Flask

from .graphs import graphs_bp
from .pages import pages_bp
from .upload import upload_bp


def register_controllers(app: Flask) -> None:
    """Registers the page, file upload and graph blueprints."""
    app.register_blueprint(pages_bp)
    app.register_blueprint(upload_bp)
    app.register_blueprint(graphs_bp)
