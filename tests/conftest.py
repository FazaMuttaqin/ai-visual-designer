"""Test configuration and fixtures."""
import os
import sys
import pytest
from fastapi.testclient import TestClient

# Ensure src is importable
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.main import app
from PIL import Image
import io


@pytest.fixture(scope="session")
def client():
    """FastAPI test client."""
    return TestClient(app)


@pytest.fixture(scope="session")
def test_image_png():
    """Create a small test PNG image (100x100 gradient)."""
    img = Image.new("RGB", (100, 100), color=(100, 150, 200))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf


@pytest.fixture(scope="session")
def test_image_jpg():
    """Create a small test JPG image (200x200)."""
    img = Image.new("RGB", (200, 200), color=(200, 100, 50))
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=85)
    buf.seek(0)
    return buf


@pytest.fixture(scope="session")
def test_image_png_2():
    """Second test image for multi-image operations."""
    img = Image.new("RGB", (120, 120), color=(50, 200, 100))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf


@pytest.fixture(scope="function")
def sample_menu_items():
    """Sample menu items JSON."""
    return [
        {"name": "Nasi Goreng", "price": "Rp25K", "description": "Nasi goreng spesial"},
        {"name": "Es Teh", "price": "Rp5K", "description": "Teh manis segar"},
    ]


@pytest.fixture(scope="function")
def sample_palette():
    """Sample color palette for style tests."""
    return ["#ff0000", "#00ff00", "#0000ff", "#ffff00", "#ff00ff"]
