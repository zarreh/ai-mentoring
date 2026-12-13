"""Make an uploaded photo safe and cheap to send. No model here, so it is easy to test."""

import io

from PIL import Image, ImageOps, UnidentifiedImageError


class PhotoError(ValueError):
    """A problem the user can fix. The message is shown in the UI."""


def prepare_photo(data: bytes, max_mb: int = 8, max_side: int = 1024) -> bytes:
    """Check the size, apply the rotation, shrink, drop all metadata, return JPEG bytes."""
    if len(data) > max_mb * 1024 * 1024:
        raise PhotoError(f"The photo is larger than {max_mb} MB.")
    try:
        image = Image.open(io.BytesIO(data))
        image = ImageOps.exif_transpose(image).convert("RGB")  # rotate BEFORE the metadata is gone
    except (UnidentifiedImageError, Image.DecompressionBombError, OSError) as error:
        raise PhotoError("That file is not a photo I can read. Use JPEG or PNG.") from error
    image.thumbnail((max_side, max_side))
    clean = Image.new("RGB", image.size)
    clean.paste(image)  # pixels only: no EXIF, no GPS position
    buffer = io.BytesIO()
    clean.save(buffer, format="JPEG", quality=85)
    return buffer.getvalue()
