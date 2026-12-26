import io
import zipfile


def create_zip(files: dict[str, bytes]) -> bytes:
    """Compresses, in memory, a set of files {name: content}."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(
        buffer, "w", compression=zipfile.ZIP_DEFLATED
    ) as zip_:
        for name, content in files.items():
            zip_.writestr(name, content)
    return buffer.getvalue()
