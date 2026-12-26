"""General pages of the site: home, file information, about and icon."""

from flask import Blueprint, render_template, send_from_directory
from flask.typing import ResponseReturnValue

from src.controllers.session_data import (
    csv_sample_thickness,
    file_information,
    requires_uploaded_file,
)
from src.utils.paths import static_folder
from src.utils.validation import MAX_CURVES, MAX_THICKNESS_MM

pages_bp = Blueprint("pages", __name__)


@pages_bp.route("/")
def home() -> ResponseReturnValue:
    """Home page, with the expected file format."""
    return render_template("home.html")


@pages_bp.route("/information")
@requires_uploaded_file
def information() -> ResponseReturnValue:
    """Metadata of the uploaded file and graph options."""
    thickness_valid = 0 < csv_sample_thickness() <= MAX_THICKNESS_MM
    return render_template(
        "information.html",
        **file_information(),
        max_thickness=f"{MAX_THICKNESS_MM:g}",
        file_thickness_valid=thickness_valid,
        max_curves=MAX_CURVES,
    )


@pages_bp.route("/about")
def about() -> ResponseReturnValue:
    """Presentation of the project and its authors."""
    return render_template("about.html")


@pages_bp.route("/favicon.ico")
def favicon() -> ResponseReturnValue:
    """Icon that browsers request automatically at /favicon.ico."""
    return send_from_directory(
        static_folder() / "images",
        "favicon.ico",
        mimetype="image/vnd.microsoft.icon",
    )
