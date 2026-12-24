import io
import zipfile


def criar_zip(arquivos: dict[str, bytes]) -> bytes:
    """Compacta, em memória, um conjunto de arquivos {nome: conteúdo}."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(
        buffer, "w", compression=zipfile.ZIP_DEFLATED
    ) as zip_:
        for nome, conteudo in arquivos.items():
            zip_.writestr(nome, conteudo)
    return buffer.getvalue()
