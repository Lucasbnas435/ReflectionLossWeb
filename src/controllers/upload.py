"""Upload of the VNA file and download of the example file."""

import logging

from flask import Blueprint, redirect, render_template, send_file, url_for
from flask.typing import ResponseReturnValue

from src.controllers.session_data import save_file_to_session
from src.forms.upload_file_form import UploadFileForm
from src.models.vna_data import VnaData
from src.services.cleanup_service import remove_old_files
from src.utils.identifiers import generate_id
from src.utils.paths import example_file_path, uploaded_csv_path

logger = logging.getLogger(__name__)

upload_bp = Blueprint("upload", __name__)


@upload_bp.route("/upload", methods=["GET", "POST"])
def upload_file() -> ResponseReturnValue:
    """
    Upload form. A valid file is converted, its metadata goes to the session
    and the user moves on to the information page; a file outside the VNA
    format raises ``InvalidVnaFileError`` (error page).
    """
    form = UploadFileForm()

    if form.validate_on_submit():
        remove_old_files()
        file = form.file.data
        file_id = generate_id()
        logger.info("File %s received (id %s).", file.filename, file_id)
        file.save(uploaded_csv_path(file_id))

        try:
            metadata = VnaData(file_id).process()
        finally:
            # After the conversion (or an error) the CSV is no longer needed
            uploaded_csv_path(file_id).unlink(missing_ok=True)

        save_file_to_session(file.filename, file_id, metadata)
        return redirect(url_for("pages.information"))
    return render_template("upload.html", form=form)


@upload_bp.route("/example-file")
def download_example_file() -> ResponseReturnValue:
    """Download of the real VNA file used as an example."""
    return send_file(
        example_file_path(),
        as_attachment=True,
        download_name="example.csv",
    )
