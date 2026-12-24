import uuid


def gerar_identificador() -> str:
    """Identificador único (UUID4) de um envio de arquivo."""
    return str(uuid.uuid4())
