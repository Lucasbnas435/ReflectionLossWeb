"""Upload form for the VNA .csv file."""

from flask_babel import lazy_gettext
from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed
from wtforms import FileField, SubmitField
from wtforms.validators import InputRequired


class UploadFileForm(FlaskForm):
    """File field (.csv only) and submit button, with CSRF protection."""

    file = FileField(
        lazy_gettext("VNA CSV file"),
        validators=[
            InputRequired(lazy_gettext("Select a .csv file to upload.")),
            FileAllowed(
                ["csv"],
                lazy_gettext(
                    "Invalid format: upload the .csv file exported by the VNA."
                ),
            ),
        ],
    )
    submit = SubmitField(lazy_gettext("Upload file"))
