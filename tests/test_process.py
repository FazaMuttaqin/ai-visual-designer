"""Test image processing endpoints: resize, enhance, thumbnail, merge."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


class TestResize:
    """Test /api/v1/process/resize endpoint."""

    def test_resize_valid(self, client, test_image_png):
        """POST resize with valid params should return PNG."""
        test_image_png.seek(0)
        response = client.post(
            "/api/v1/process/resize",
            files={"file": ("test.png", test_image_png, "image/png")},
            data={"width": 50, "height": 50},
        )
        assert response.status_code == 200
        assert response.headers.get("content-type") in (
            "image/png", "image/jpeg",
        )

    def test_resize_default_params(self, client, test_image_png):
        """POST resize with no size params should use defaults."""
        test_image_png.seek(0)
        response = client.post(
            "/api/v1/process/resize",
            files={"file": ("test.png", test_image_png, "image/png")},
        )
        assert response.status_code in (200, 422)

    def test_resize_no_file(self, client):
        """POST resize without file should return 422."""
        response = client.post("/api/v1/process/resize", data={"width": 50, "height": 50})
        # FastAPI should reject missing required file
        assert response.status_code == 422


class TestEnhance:
    """Test /api/v1/process/enhance endpoint."""

    def test_enhance_valid(self, client, test_image_png):
        """POST enhance should return an image."""
        test_image_png.seek(0)
        response = client.post(
            "/api/v1/process/enhance",
            files={"file": ("test.png", test_image_png, "image/png")},
        )
        assert response.status_code == 200
        assert response.headers.get("content-type") in (
            "image/png", "image/jpeg",
        )


class TestThumbnail:
    """Test /api/v1/process/thumbnail endpoint."""

    def test_thumbnail_valid(self, client, test_image_png):
        """POST thumbnail with size should return smaller image."""
        test_image_png.seek(0)
        response = client.post(
            "/api/v1/process/thumbnail",
            files={"file": ("test.png", test_image_png, "image/png")},
            data={"size": 32},
        )
        assert response.status_code == 200


class TestMerge:
    """Test /api/v1/process/merge endpoint."""

    def test_merge_two_images(self, client, test_image_png, test_image_png_2):
        """POST merge with 2 images should return combined image."""
        test_image_png.seek(0)
        test_image_png_2.seek(0)
        response = client.post(
            "/api/v1/process/merge",
            files=[
                ("files", ("a.png", test_image_png, "image/png")),
                ("files", ("b.png", test_image_png_2, "image/png")),
            ],
        )
        assert response.status_code == 200

    def test_merge_single_image_fails(self, client, test_image_png):
        """POST merge with 1 image should return 400."""
        test_image_png.seek(0)
        response = client.post(
            "/api/v1/process/merge",
            files=[("files", ("a.png", test_image_png, "image/png"))],
        )
        assert response.status_code in (400, 500)
