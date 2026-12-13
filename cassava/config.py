import os


def _positive_int_from_env(name: str, default: int) -> int:
    value = os.getenv(name)
    if value is None:
        return default

    try:
        parsed_value = int(value)
    except ValueError as error:
        raise ValueError(f"{name} must be a positive integer") from error

    if parsed_value <= 0:
        raise ValueError(f"{name} must be a positive integer")
    return parsed_value


MAX_IMAGE_UPLOAD_BYTES = _positive_int_from_env("MAX_IMAGE_UPLOAD_BYTES", 10 * 1024 * 1024)
MAX_IMAGE_PIXELS = _positive_int_from_env("MAX_IMAGE_PIXELS", 12_000_000)
