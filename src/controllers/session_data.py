"""
Centralized access to the user session.

The session only stores the id of the uploaded file and the metadata shown on
the information page; the file paths are derived from the id.
"""

from collections.abc import Callable
from functools import wraps
from typing import Any, ParamSpec, TypedDict

from flask import flash, redirect, session, url_for
from flask.typing import ResponseReturnValue
from flask_babel import gettext as _
from werkzeug.wrappers import Response

from src.models.vna_data import VnaMetadata
from src.utils.paths import generated_txt_path

FILE_ID_KEY = "file_id"

P = ParamSpec("P")


class GraphArguments(TypedDict):
    """Arguments shared by the constructors of the graph classes."""

    csv_file_name: str
    txt_path: str
    frequency_unit: str
    file_id: str


# Metadata read from the VNA file (VnaMetadata attributes with the same
# name), shown on the information page
METADATA_FIELDS = (
    "cutoff_frequency",
    "frequency_unit",
    "sample_holder_length",
    "sample_distance",
    "sample_thickness",
    "ifbw",
    "power",
    "band",
)


def save_file_to_session(
    csv_file_name: str, file_id: str, metadata: VnaMetadata
) -> None:
    """Replaces the session with the data of the file just uploaded."""
    session.clear()
    session[FILE_ID_KEY] = file_id
    session["csv_file_name"] = csv_file_name
    for field in METADATA_FIELDS:
        session[field] = getattr(metadata, field)


def file_information() -> dict[str, Any]:
    """Name and metadata of the uploaded file, for the information page."""
    return {
        field: session.get(field, "")
        for field in ("csv_file_name", *METADATA_FIELDS)
    }


def file_id() -> str:
    """Id of the file uploaded in this session ("" if there is none)."""
    return str(session.get(FILE_ID_KEY, ""))


def csv_sample_thickness() -> float:
    """Sample thickness recorded in the header of the VNA file."""
    return float(session.get("sample_thickness", 1.0))


def graph_arguments() -> GraphArguments:
    """Arguments shared by every graph of the uploaded file."""
    current_id = file_id()
    return {
        "csv_file_name": str(session.get("csv_file_name", "")),
        "txt_path": str(generated_txt_path(current_id)),
        "frequency_unit": str(session.get("frequency_unit", "")),
        "file_id": current_id,
    }


def uploaded_file_available() -> bool:
    """Whether the session has an uploaded file whose data still exists."""
    current_id = file_id()
    return bool(current_id) and generated_txt_path(current_id).exists()


def redirect_to_upload() -> Response:
    """Goes back to the upload page, explaining why the file is missing."""
    if file_id():
        flash(
            _(
                "The data of the uploaded file has expired. "
                "Upload the file again."
            ),
            "error",
        )
    else:
        flash(_("Upload a VNA CSV file to get started."), "error")
    return redirect(url_for("upload.upload_file"))


def requires_uploaded_file(
    view: Callable[P, ResponseReturnValue],
) -> Callable[P, ResponseReturnValue]:
    """Redirects to the upload page when the session has no file."""

    @wraps(view)
    def protected_view(
        *args: P.args, **kwargs: P.kwargs
    ) -> ResponseReturnValue:
        if not uploaded_file_available():
            return redirect_to_upload()
        return view(*args, **kwargs)

    return protected_view
