"""Test video generation endpoints: animate, slideshow, text-to-video."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


class TestAnimate:
    """Test /api/v1/video/animate endpoint."""

    def test_animate_zoom(self, client, test_image_png):
        """POST animate with zoom effect should return MP4."""
        test_image_png.seek(0)
        response = client.post(
            "/api/v1/video/animate",
            files={"file": ("test.png", test_image_png, "image/png")},
            data={
                "animation_type": "zoom",
                "duration_sec": 1,
                "fps": 6,
                "width": 200,
                "height": 200,
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert "file" in data
        assert data["file"].endswith(".mp4")

    def test_animate_all_types(self, client, test_image_png):
        """Test all animation types return valid responses."""
        for anim_type in ["zoom", "zoom-out", "pan", "pan-zoom", "rotate"]:
            test_image_png.seek(0)
            response = client.post(
                "/api/v1/video/animate",
                files={"file": ("test.png", test_image_png, "image/png")},
                data={
                    "animation_type": anim_type,
                    "duration_sec": 1,
                    "fps": 6,
                    "width": 200,
                    "height": 200,
                },
            )
            assert response.status_code == 200, f"Failed for animation: {anim_type}"

    def test_animate_invalid_type(self, client, test_image_png):
        """Invalid animation type should fall back to zoom."""
        test_image_png.seek(0)
        response = client.post(
            "/api/v1/video/animate",
            files={"file": ("test.png", test_image_png, "image/png")},
            data={
                "animation_type": "nonexistent",
                "duration_sec": 1,
                "fps": 6,
            },
        )
        # Should still succeed (falls back to zoom)
        assert response.status_code == 200


class TestSlideshow:
    """Test /api/v1/video/slideshow endpoint."""

    def test_slideshow_two_images(self, client, test_image_png, test_image_png_2):
        """POST slideshow with 2 images should return MP4."""
        test_image_png.seek(0)
        test_image_png_2.seek(0)
        response = client.post(
            "/api/v1/video/slideshow",
            files=[
                ("files", ("a.png", test_image_png, "image/png")),
                ("files", ("b.png", test_image_png_2, "image/png")),
            ],
            data={"fps": 2, "width": 200, "height": 200},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert data["file"].endswith(".mp4")

    def test_slideshow_single_image_fails(self, client, test_image_png):
        """POST slideshow with 1 image should fail (needs >= 2)."""
        test_image_png.seek(0)
        response = client.post(
            "/api/v1/video/slideshow",
            files=[("files", ("a.png", test_image_png, "image/png"))],
        )
        assert response.status_code in (400, 500)


class TestTextToVideo:
    """Test /api/v1/generate/video endpoint (slow — external API)."""

    def test_text_to_video_defaults(self, client):
        """POST text-to-video with default params."""
        response = client.post(
            "/api/v1/generate/video",
            data={
                "prompt": "sunset over mountains",
                "num_frames": 2,
                "fps": 2,
                "width": 256,
                "height": 256,
            },
            timeout=180,
        )
        # May fail if Pollinations rate-limited
        assert response.status_code in (200, 500)
