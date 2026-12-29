class InvalidVnaFileError(Exception):
    """The uploaded file does not follow the format produced by the VNA."""


class InvalidParameterError(ValueError):
    """A parameter entered by the user is outside the expected values."""
