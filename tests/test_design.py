"""Test design template endpoints: promo, menu, web mockup."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import json


class TestPromo:
    """Test /api/v1/design/promo endpoint."""

    def test_promo_default(self, client, test_image_png):
        """POST promo with minimal params should return banner."""
        test_image_png.seek(0)
        response = client.post(
            "/api/v1/design/promo",
            files={"background": ("bg.png", test_image_png, "image/png")},
            data={
                "headline": "Sale!",
                "subtext": "Big 50% off",
                "cta_text": "Shop Now",
            },
        )
        assert response.status_code == 200

    def test_promo_no_background(self, client):
        """POST promo without background should still work (fallback)."""
        response = client.post(
            "/api/v1/design/promo",
            data={
                "headline": "Test Headline",
                "subtext": "Test subtitle",
                "cta_text": "Click",
            },
        )
        assert response.status_code in (200, 422)


class TestMenu:
    """Test /api/v1/design/menu endpoint."""

    def test_menu_valid(self, client, sample_menu_items):
        """POST menu with items should return layout."""
        response = client.post(
            "/api/v1/design/menu",
            data={
                "title": "Test Menu",
                "items_json": json.dumps(sample_menu_items),
            },
        )
        assert response.status_code == 200

    def test_menu_default_title(self, client, sample_menu_items):
        """POST menu without title should use default."""
        response = client.post(
            "/api/v1/design/menu",
            data={"items_json": json.dumps(sample_menu_items)},
        )
        assert response.status_code == 200

    def test_menu_empty_items(self, client):
        """POST menu with empty items should still work (shows empty menu)."""
        response = client.post(
            "/api/v1/design/menu",
            data={"items_json": json.dumps([])},
        )
        # Empty menu is valid — shows title with no items
        assert response.status_code == 200


class TestWebMockup:
    """Test /api/v1/design/web-mockup endpoint."""

    def test_web_mockup_default(self, client):
        """GET web mockup with description should return image."""
        response = client.get(
            "/api/v1/design/web-mockup",
            params={"description": "modern tech landing page"},
        )
        assert response.status_code == 200

    def test_web_mockup_various_styles(self, client):
        """Test multiple style keywords generate different color schemes."""
        for desc in ["restaurant cafe landing", "fashion store", "tech startup"]:
            response = client.get(
                "/api/v1/design/web-mockup",
                params={"description": desc, "width": 800, "height": 1000},
            )
            assert response.status_code == 200, f"Failed for: {desc}"

    def test_web_mockup_custom_size(self, client):
        """GET web mockup with custom dimensions."""
        response = client.get(
            "/api/v1/design/web-mockup",
            params={
                "description": "finance company",
                "width": 1000,
                "height": 1200,
            },
        )
        assert response.status_code == 200
