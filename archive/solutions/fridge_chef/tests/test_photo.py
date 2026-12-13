import io

import pytest
from PIL import Image

from fridge_chef.photo import PhotoError, prepare_photo

GPS_TAG, ORIENTATION_TAG = 0x8825, 0x0112


def phone_photo(size=(3000, 2000), orientation=1) -> bytes:
    exif = Image.Exif()
    exif[GPS_TAG] = {1: "N", 2: (41.0, 52.0, 0.0)}
    exif[ORIENTATION_TAG] = orientation
    buffer = io.BytesIO()
    Image.new("RGB", size, "green").save(buffer, format="JPEG", exif=exif)
    return buffer.getvalue()


def test_gps_and_all_metadata_are_gone():
    original = phone_photo()
    assert dict(Image.open(io.BytesIO(original)).getexif().get_ifd(GPS_TAG))  # the test photo has GPS

    clean = Image.open(io.BytesIO(prepare_photo(original)))
    assert not dict(clean.getexif())


def test_large_photos_are_downscaled():
    assert Image.open(io.BytesIO(prepare_photo(phone_photo(), max_side=1024))).size == (1024, 683)


def test_phone_rotation_is_applied_before_it_is_dropped():
    sideways = phone_photo(size=(400, 200), orientation=6)  # 6: rotate 90 degrees to view
    assert Image.open(io.BytesIO(prepare_photo(sideways))).size == (200, 400)


@pytest.mark.parametrize("data", [b"not a picture", b"x" * (2 * 1024 * 1024)])
def test_bad_input_gets_a_clear_error(data):
    with pytest.raises(PhotoError):
        prepare_photo(data, max_mb=1)
