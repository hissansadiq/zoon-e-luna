"""Shared fixtures."""
from pathlib import Path

import pytest
from PIL import Image


@pytest.fixture
def photos_dir(tmp_path) -> Path:
    d = tmp_path / "photos"
    d.mkdir()
    for name in ("test-1.jpg", "test-2.jpg"):
        Image.new("RGB", (1200, 1500), (30, 40, 90)).save(d / name, quality=70)
    return d
