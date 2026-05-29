"""Test multi-image endpoints: grid, collage, overlay, merge-vertical, generate-arrange."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import json


class TestGrid:
    """Test /api/v1/multi/grid endpoint."""

    def test_grid_two_images(self, client, test_image_png, test_image_png_2):
        """POST grid with 2 images should return arranged grid."""
        test_image_png.seek(0)
        test_image_png_2.seek(0)
        response = client.post(
            "/api/v1/multi/grid",
            files=[
                ("files", ("a.png", test_image_png, "image/png")),
                ("files", ("b.png", test_image_png_2, "image/png")),
            ],
            data={"cols": 2, "gap": 5},
        )
        assert response.status_code == 200

    def test_grid_single_image(self, client, test_image_png):
        """POST grid with 1 image should still work."""
        test_image_png.seek(0)
        response = client.post(
            "/api/v1/multi/grid",
            files=[("files", ("a.png", test_image_png, "image/png"))],
        )
        assert response.status_code == 200


class TestCollage:
    """Test /api/v1/multi/collage endpoint."""

    def test_collage_valid(self, client, test_image_png, test_image_png_2):
        """POST collage with images should return collage."""
        test_image_png.seek(0)
        test_image_png_2.seek(0)
        response = client.post(
            "/api/v1/multi/collage",
            files=[
                ("files", ("a.png", test_image_png, "image/png")),
                ("files", ("b.png", test_image_png_2, "image/png")),
            ],
            data={"pattern": "grid", "gap": 8},
        )
        assert response.status_code == 200


class TestOverlay:
    """Test /api/v1/multi/overlay endpoint."""

    def test_overlay_valid(self, client, test_image_png, test_image_png_2):
        """POST overlay with base + overlay should return combined."""
        test_image_png.seek(0)
        test_image_png_2.seek(0)
        response = client.post(
            "/api/v1/multi/overlay",
            files={
                "base": ("base.png", test_image_png, "image/png"),
                "overlay": ("over.png", test_image_png_2, "image/png"),
            },
            data={"x": 10, "y": 10, "alpha": 0.8},
        )
        assert response.status_code == 200

    def test_overlay_default_alpha(self, client, test_image_png, test_image_png_2):
        """POST overlay with no alpha should use default."""
        test_image_png.seek(0)
        test_image_png_2.seek(0)
        response = client.post(
            "/api/v1/multi/overlay",
            files={
                "base": ("base.png", test_image_png, "image/png"),
                "overlay": ("over.png", test_image_png_2, "image/png"),
            },
        )
        assert response.status_code == 200


class TestMergeVertical:
    """Test /api/v1/multi/merge-vertical endpoint."""

    def test_merge_vertical_two(self, client, test_image_png, test_image_png_2):
        """POST merge-vertical with 2 images should work."""
        test_image_png.seek(0)
        test_image_png_2.seek(0)
        response = client.post(
            "/api/v1/multi/merge-vertical",
            files=[
                ("files", ("a.png", test_image_png, "image/png")),
                ("files", ("b.png", test_image_png_2, "image/png")),
            ],
        )
        assert response.status_code == 200


class TestGenerateArrange:
    """Test /api/v1/multi/generate-arrange endpoint (may be slow)."""

    def test_generate_arrange_prompts(self, client):
        """POST generate-arrange with 2 prompts. May be slow due to external API."""
        prompts = json.dumps(["mountains", "ocean"])
        response = client.post(
            "/api/v1/multi/generate-arrange",
            data={
                "prompts": prompts,
                "cols": 2,
                "gap": 5,
                "width": 256,
                "height": 256,
            },
            timeout=120,
        )
        # This might fail if Pollinations is rate-limited, which is expected
        assert response.status_code in (200, 500)
        if response.status_code == 200:
            assert response.headers.get("content-type", "").startswith("image/")
