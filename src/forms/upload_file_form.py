"""Formulário de envio do arquivo .csv do VNA."""

from flask_babel import lazy_gettext
from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed
from wtforms import FileField, SubmitField
from wtforms.validators import InputRequired


class UploadFileForm(FlaskForm):
    """Campo de arquivo (só .csv) e botão de envio, com proteção CSRF."""

    file = FileField(
        lazy_gettext("Arquivo CSV do VNA"),
        validators=[
            InputRequired(
                lazy_gettext("Selecione um arquivo .csv para enviar.")
            ),
            FileAllowed(
                ["csv"],
                lazy_gettext(
                    "Formato inválido: envie o arquivo .csv "
                    "exportado pelo VNA."
                ),
            ),
        ],
    )
    submit = SubmitField(lazy_gettext("Enviar arquivo"))
