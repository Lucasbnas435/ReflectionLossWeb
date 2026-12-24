class ArquivoVnaInvalidoError(Exception):
    """O arquivo enviado não segue o formato gerado pelo VNA."""


class ParametroInvalidoError(ValueError):
    """Um parâmetro informado pelo usuário está fora do esperado."""
