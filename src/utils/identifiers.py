import uuid


def generate_id() -> str:
    """Unique id (UUID4) of a file upload."""
    return str(uuid.uuid4())
