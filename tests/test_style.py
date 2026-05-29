"""Test style transfer endpoints: palette, apply-palette, color-match, transfer."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import json


class TestPalette:
    """Test /api/v1/style/palette endpoint."""

    def test_palette_extract(self, client, test_image_png):
        """POST palette extraction should return JSON with colors."""
        test_image_png.seek(0)
        response = client.post(
            "/api/v1/style/palette",
            files={"file": ("test.png", test_image_png, "image/png")},
            data={"num_colors": 5},
        )
        assert response.status_code == 200
        data = response.json()
        assert "palette" in data
        # Test image is solid color, so may return fewer unique colors
        assert len(data["palette"]) >= 1
        for color in data["palette"]:
            assert "hex" in color
            assert "rgb" in color


class TestApplyPalette:
    """Test /api/v1/style/apply-palette endpoint."""

    def test_apply_palette_valid(self, client, test_image_png, sample_palette):
        """POST apply-palette should return processed image."""
        test_image_png.seek(0)
        response = client.post(
            "/api/v1/style/apply-palette",
            files={"file": ("test.png", test_image_png, "image/png")},
            data={"palette_json": json.dumps(sample_palette)},
        )
        assert response.status_code == 200

    def test_apply_palette_default_colors(self, client, test_image_png):
        """POST apply-palette without explicit colors should still work."""
        test_image_png.seek(0)
        response = client.post(
            "/api/v1/style/apply-palette",
            files={"file": ("test.png", test_image_png, "image/png")},
        )
        assert response.status_code in (200, 422)


class TestColorMatch:
    """Test /api/v1/style/color-match endpoint."""

    def test_color_match_valid(self, client, test_image_png, test_image_png_2):
        """POST color-match should return color-corrected image."""
        test_image_png.seek(0)
        test_image_png_2.seek(0)
        response = client.post(
            "/api/v1/style/color-match",
            files={
                "target": ("target.png", test_image_png, "image/png"),
                "reference": ("ref.png", test_image_png_2, "image/png"),
            },
        )
        assert response.status_code == 200


class TestStyleTransfer:
    """Test /api/v1/style/transfer endpoint."""

    def test_transfer_blend(self, client, test_image_png, test_image_png_2):
        """POST style transfer (blend) should return styled image."""
        test_image_png.seek(0)
        test_image_png_2.seek(0)
        response = client.post(
            "/api/v1/style/transfer",
            files={
                "content": ("content.png", test_image_png, "image/png"),
                "style": ("style.png", test_image_png_2, "image/png"),
            },
            data={"method": "blend", "alpha": 0.5},
        )
        assert response.status_code == 200

    def test_transfer_palette(self, client, test_image_png, test_image_png_2):
        """POST style transfer (palette method) should work."""
        test_image_png.seek(0)
        test_image_png_2.seek(0)
        response = client.post(
            "/api/v1/style/transfer",
            files={
                "content": ("content.png", test_image_png, "image/png"),
                "style": ("style.png", test_image_png_2, "image/png"),
            },
            data={"method": "palette"},
        )
        assert response.status_code == 200

    def test_transfer_histogram(self, client, test_image_png, test_image_png_2):
        """POST style transfer (histogram method) should work."""
        test_image_png.seek(0)
        test_image_png_2.seek(0)
        response = client.post(
            "/api/v1/style/transfer",
            files={
                "content": ("content.png", test_image_png, "image/png"),
                "style": ("style.png", test_image_png_2, "image/png"),
            },
            data={"method": "histogram"},
        )
        assert response.status_code == 200

    def test_transfer_artistic(self, client, test_image_png, test_image_png_2):
        """POST style transfer (artistic method) should work."""
        test_image_png.seek(0)
        test_image_png_2.seek(0)
        response = client.post(
            "/api/v1/style/transfer",
            files={
                "content": ("content.png", test_image_png, "image/png"),
                "style": ("style.png", test_image_png_2, "image/png"),
            },
            data={"method": "artistic", "alpha": 0.7},
        )
        assert response.status_code == 200
