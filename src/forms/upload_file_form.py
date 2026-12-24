"""Formulário de envio do arquivo .csv do VNA."""

from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed
from wtforms import FileField, SubmitField
from wtforms.validators import InputRequired


class UploadFileForm(FlaskForm):
    """Campo de arquivo (só .csv) e botão de envio, com proteção CSRF."""

    file = FileField(
        "Arquivo CSV do VNA",
        validators=[
            InputRequired("Selecione um arquivo .csv para enviar."),
            FileAllowed(
                ["csv"],
                "Formato inválido: envie o arquivo .csv exportado pelo VNA.",
            ),
        ],
    )
    submit = SubmitField("Enviar arquivo")
