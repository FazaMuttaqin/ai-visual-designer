"""Design template system — promo, menu, web mockup layouts."""
from PIL import Image, ImageDraw, ImageFont
import io
import random


def _get_fonts():
    """Try to load fonts, fallback to default."""
    try:
        return {
            "h1": ImageFont.truetype("/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf", 32),
            "h2": ImageFont.truetype("/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf", 24),
            "h3": ImageFont.truetype("/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf", 18),
            "body": ImageFont.truetype("/usr/share/fonts/dejavu/DejaVuSans.ttf", 14),
            "small": ImageFont.truetype("/usr/share/fonts/dejavu/DejaVuSans.ttf", 11),
        }
    except (OSError, IOError):
        default = ImageFont.load_default()
        return {"h1": default, "h2": default, "h3": default, "body": default, "small": default}


def _get_color_scheme(description: str) -> dict:
    """Pick color scheme based on description keywords."""
    desc = description.lower()
    schemes = {
        "tech": {"primary": "#1a73e8", "secondary": "#0d47a1", "accent": "#00bcd4", "bg": "#f5f8ff", "card": "#ffffff", "text": "#1a1a2e", "text_secondary": "#666"},
        "food": {"primary": "#ff6f00", "secondary": "#e65100", "accent": "#ffab00", "bg": "#fff8f0", "card": "#ffffff", "text": "#3e2723", "text_secondary": "#8d6e63"},
        "fashion": {"primary": "#d81b60", "secondary": "#880e4f", "accent": "#f06292", "bg": "#fef4f7", "card": "#ffffff", "text": "#2c1a20", "text_secondary": "#888"},
        "creative": {"primary": "#7c4dff", "secondary": "#4a148c", "accent": "#e040fb", "bg": "#f5f0ff", "card": "#ffffff", "text": "#1a1a2e", "text_secondary": "#666"},
        "finance": {"primary": "#1b5e20", "secondary": "#0d3b0f", "accent": "#ffd600", "bg": "#f4f9f4", "card": "#ffffff", "text": "#1a1a2e", "text_secondary": "#666"},
        "cafe": {"primary": "#5d4037", "secondary": "#3e2723", "accent": "#ffb74d", "bg": "#faf5ef", "card": "#ffffff", "text": "#2c1a20", "text_secondary": "#8d6e63"},
    }
    for keyword, scheme in schemes.items():
        if keyword in desc:
            return scheme
    return {"primary": "#1a73e8", "secondary": "#0d47a1", "accent": "#00bcd4", "bg": "#f5f8ff", "card": "#ffffff", "text": "#1a1a2e", "text_secondary": "#666"}


def _draw_rounded_rect(draw, xy, radius, fill=None, outline=None, width=1):
    """Draw a rounded rectangle."""
    x1, y1, x2, y2 = xy
    draw.rounded_rectangle([x1, y1, x2, y2], radius=radius, fill=fill, outline=outline, width=width)


def _draw_gradient(draw, rect, color_top, color_bottom):
    """Simple gradient using horizontal lines."""
    x1, y1, x2, y2 = rect
    h = y2 - y1
    for y in range(y1, y2):
        ratio = (y - y1) / h
        r = int(color_top[0] * (1 - ratio) + color_bottom[0] * ratio)
        g = int(color_top[1] * (1 - ratio) + color_bottom[1] * ratio)
        b = int(color_top[2] * (1 - ratio) + color_bottom[2] * ratio)
        draw.line([(x1, y), (x2, y)], fill=(r, g, b))


def _draw_mockup_browser_bar(draw, width):
    """Draw browser-style top bar (window controls + URL bar)."""
    # Window controls
    for i, color in enumerate(("#ff5f57", "#ffbd2e", "#28c840")):
        cx = 20 + i * 20
        draw.ellipse([cx, 15, cx + 12, 27], fill=color)
    # URL bar
    _draw_rounded_rect(draw, [50, 12, width - 20, 30], radius=6, fill="#f0f0f0")


class TemplateEngine:
    """Generate design layouts with text overlays and compositions."""

    @staticmethod
    def promo_banner(
        background_bytes: bytes,
        headline: str,
        subtext: str = "",
        cta_text: str = "",
        width: int = 1200,
        height: int = 630,
    ) -> bytes:
        """Create a promo/social media banner."""
        img = Image.open(io.BytesIO(background_bytes)).convert("RGB")
        img = img.resize((width, height), Image.LANCZOS)

        draw = ImageDraw.Draw(img)

        # Dark overlay for text readability
        overlay = Image.new("RGBA", (width, height), (0, 0, 0, 120))
        img.paste(Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB"))

        draw = ImageDraw.Draw(img)

        # Draw headline (centered)
        try:
            font_h = ImageFont.truetype("/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf", 48)
            font_s = ImageFont.truetype("/usr/share/fonts/dejavu/DejaVuSans.ttf", 24)
            font_c = ImageFont.truetype("/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf", 28)
        except (OSError, IOError):
            font_h = font_s = font_c = ImageFont.load_default()

        # Headline
        bbox_h = draw.textbbox((0, 0), headline, font=font_h)
        tw = bbox_h[2] - bbox_h[0]
        x = (width - tw) // 2
        draw.text((x, height // 3), headline, fill="white", font=font_h)

        # Subtext
        if subtext:
            bbox_s = draw.textbbox((0, 0), subtext, font=font_s)
            sw = bbox_s[2] - bbox_s[0]
            sx = (width - sw) // 2
            draw.text((sx, height // 2), subtext, fill="#cccccc", font=font_s)

        # CTA button (simple rectangle + text)
        if cta_text:
            btn_w, btn_h = 200, 50
            bx = (width - btn_w) // 2
            by = int(height * 0.65)
            draw.rounded_rectangle(
                [bx, by, bx + btn_w, by + btn_h],
                radius=10,
                fill="#FF5722",
            )
            bbox_c = draw.textbbox((0, 0), cta_text, font=font_c)
            cw = bbox_c[2] - bbox_c[0]
            ch = bbox_c[3] - bbox_c[1]
            draw.text(
                (bx + (btn_w - cw) // 2, by + (btn_h - ch) // 2),
                cta_text,
                fill="white",
                font=font_c,
            )

        buf = io.BytesIO()
        img.save(buf, format="PNG")
        return buf.getvalue()

    @staticmethod
    def menu_layout(
        items: list[dict],
        title: str = "Menu",
        width: int = 800,
        height: int = 1200,
    ) -> bytes:
        """Create a restaurant menu layout.
        
        items: [{"name": "...", "price": "...", "description": "..."}]
        """
        img = Image.new("RGB", (width, height), "#1a1a2e")
        draw = ImageDraw.Draw(img)

        try:
            font_title = ImageFont.truetype("/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf", 42)
            font_name = ImageFont.truetype("/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf", 22)
            font_desc = ImageFont.truetype("/usr/share/fonts/dejavu/DejaVuSans.ttf", 16)
            font_price = ImageFont.truetype("/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf", 20)
        except (OSError, IOError):
            font_title = font_name = font_desc = font_price = ImageFont.load_default()

        # Title
        bbox = draw.textbbox((0, 0), title, font=font_title)
        tw = bbox[2] - bbox[0]
        draw.text(((width - tw) // 2, 40), title, fill="#e94560", font=font_title)

        # Divider
        draw.line([(50, 110), (width - 50, 110)], fill="#e94560", width=2)

        y = 140
        for item in items:
            name = item.get("name", "")
            price = item.get("price", "")
            desc = item.get("description", "")

            # Name + price on same line
            draw.text((60, y), name, fill="white", font=font_name)
            bbox_p = draw.textbbox((0, 0), price, font=font_price)
            pw = bbox_p[2] - bbox_p[0]
            draw.text((width - 60 - pw, y), price, fill="#e94560", font=font_price)

            y += 35
            if desc:
                draw.text((60, y), desc, fill="#aaaaaa", font=font_desc)
                y += 25

            y += 30
            draw.line([(60, y), (width - 60, y)], fill="#333355", width=1)
            y += 20

        buf = io.BytesIO()
        img.save(buf, format="PNG")
        return buf.getvalue()

    @staticmethod
    def web_mockup(
        description: str = "modern tech startup landing page",
        page_type: str = "landing-page",
        width: int = 1200,
        height: int = 1600,
    ) -> bytes:
        """Generate a realistic website mockup image from description.
        
        Supports page types: landing-page, portfolio, e-commerce, blog
        Color schemes auto-detected from description keywords.
        """
        fonts = _get_fonts()
        scheme = _get_color_scheme(description)
        
        img = Image.new("RGB", (width, height), scheme["bg"])
        draw = ImageDraw.Draw(img)

        # Parse description for context
        desc_lower = description.lower()
        company = "MyBrand"
        if "cafe" in desc_lower or "coffee" in desc_lower or "restaurant" in desc_lower:
            company = "Cafe & Co"
        elif "studio" in desc_lower or "creative" in desc_lower:
            company = "Creative Studio"
        elif "shop" in desc_lower or "store" in desc_lower or "ecommerce" in desc_lower:
            company = "Online Store"
        elif "blog" in desc_lower:
            company = "My Blog"
        elif "portfolio" in desc_lower:
            company = "Portfolio"

        # ── NAVBAR ──────────────────────────────────────
        # Gradient background
        _draw_gradient(draw, [0, 0, width, 64], (45, 45, 55), (30, 30, 40))
        # Logo
        _draw_rounded_rect(draw, [30, 17, 90, 47], radius=6, fill=scheme["primary"])
        draw.text((36, 23), "M", fill="white", font=fonts["h3"])
        draw.text((96, 24), company, fill="white", font=fonts["body"])
        # Nav links
        nav_items = ["Home", "About", "Services", "Contact"]
        nx = width - 200
        for item in nav_items:
            draw.text((nx, 24), item, fill="#cccccc", font=fonts["small"])
            nx += 60

        # ── HERO SECTION ─────────────────────────────────
        hero_top = 64
        hero_h = 380
        hero_bottom = hero_top + hero_h
        
        # Gradient hero bg
        c_primary = tuple(int(scheme["primary"][i:i+2], 16) for i in (1, 3, 5))
        c_secondary = tuple(int(scheme["secondary"][i:i+2], 16) for i in (1, 3, 5))
        _draw_gradient(draw, [0, hero_top, width, hero_bottom], c_primary, c_secondary)

        # Hero headline
        headline = ""
        if "landing" in desc_lower:
            headline = "Build Something Amazing"
        elif "portfolio" in desc_lower:
            headline = "My Creative Portfolio"
        elif "shop" in desc_lower or "store" in desc_lower:
            headline = "Discover Our Collection"
        elif "blog" in desc_lower:
            headline = "Latest Stories & Insights"
        elif "restaurant" in desc_lower or "cafe" in desc_lower:
            headline = "Taste the Difference"
        elif "app" in desc_lower:
            headline = "Your Next Favorite App"
        elif "agency" in desc_lower:
            headline = "We Create Digital Excellence"
        else:
            headline = "Welcome to Our Website"

        # Center hero text
        bbox_hl = draw.textbbox((0, 0), headline, font=fonts["h1"])
        hw = bbox_hl[2] - bbox_hl[0]
        draw.text(((width - hw) // 2, hero_top + 80), headline, fill="white", font=fonts["h1"])

        # Hero subtext
        subtext = "We deliver innovative solutions tailored for your business needs. Let's build the future together."
        bbox_st = draw.textbbox((0, 0), subtext, font=fonts["body"])
        sw = bbox_st[2] - bbox_st[0]
        draw.text(((width - sw) // 2, hero_top + 140), subtext, fill=(255, 255, 255, 217), font=fonts["body"])

        # CTA Button
        btn_w, btn_h = 160, 44
        bx = (width - btn_w) // 2
        by = hero_top + 200
        _draw_rounded_rect(draw, [bx, by, bx + btn_w, by + btn_h], radius=22, fill=scheme["accent"])
        draw.text((bx + 40, by + 12), "Get Started", fill="white", font=fonts["body"])

        # Hero mockup image placeholder (right side)
        mock_w, mock_h = 220, 160
        mx = width - 260
        my = hero_top + 80
        _draw_rounded_rect(draw, [mx, my, mx + mock_w, my + mock_h], radius=12, fill=(255, 255, 255, 38))
        # Device mockup lines
        for i, ly in enumerate(range(my + 20, my + mock_h - 20, 25)):
            lw = mock_w - 60 if i % 2 == 0 else mock_w - 100
            draw.line([(mx + 30, ly), (mx + 30 + lw, ly)], fill=(255, 255, 255, 64), width=4)

        # ── FEATURES / CARDS SECTION ────────────────────
        card_y = hero_bottom + 50
        draw.text((width // 2 - 80, card_y), "Our Features", fill=scheme["text"], font=fonts["h2"])
        # underline
        draw.line([(width // 2 - 30, card_y + 35), (width // 2 + 30, card_y + 35)], fill=scheme["primary"], width=3)

        card_y += 60
        cards_data = [
            ("Design", "Beautiful & modern user interfaces crafted with care"),
            ("Speed", "Lightning-fast performance optimized for everyone"),
            ("Security", "Enterprise-grade security protecting your data"),
            ("Support", "24/7 dedicated support team ready to help"),
        ]

        card_w = 240
        card_h = 180
        gap = 40
        total_cards_w = card_w * len(cards_data) + gap * (len(cards_data) - 1)
        start_x = (width - total_cards_w) // 2

        for i, (title, desc) in enumerate(cards_data):
            cx = start_x + i * (card_w + gap)
            # Card shadow
            _draw_rounded_rect(draw, [cx + 3, card_y + 3, cx + card_w + 3, card_y + card_h + 3], radius=10, fill="#e8e8e8")
            # Card body
            _draw_rounded_rect(draw, [cx, card_y, cx + card_w, card_y + card_h], radius=10, fill=scheme["card"])
            # Icon placeholder
            icon_size = 36
            ix = cx + (card_w - icon_size) // 2
            _draw_rounded_rect(draw, [ix, card_y + 20, ix + icon_size, card_y + 20 + icon_size], radius=8, fill=scheme["primary"])
            # Card title
            draw.text((cx + 20, card_y + 70), title, fill=scheme["text"], font=fonts["h3"])
            # Card description
            words = desc.split()
            lines = []
            line = ""
            for w in words:
                test = line + " " + w
                if len(test) > 22:
                    lines.append(line)
                    line = w
                else:
                    line = test
            lines.append(line)
            for li, line in enumerate(lines):
                draw.text((cx + 20, card_y + 100 + li * 20), line, fill=scheme["text_secondary"], font=fonts["small"])

        # ── STATS / TESTIMONIAL SECTION ─────────────────
        stats_y = card_y + card_h + 60
        _draw_gradient(draw, [0, stats_y, width, stats_y + 120], c_primary, c_secondary)

        stats = [
            ("500+", "Projects Done"),
            ("99.9%", "Uptime"),
            ("10K+", "Happy Users"),
            ("4.9★", "Rating"),
        ]
        stat_w = 200
        total_stat_w = stat_w * len(stats)
        ssx = (width - total_stat_w) // 2
        for i, (num, label) in enumerate(stats):
            sx = ssx + i * stat_w
            draw.text((sx + 30, stats_y + 20), num, fill="white", font=fonts["h1"])
            draw.text((sx + 30, stats_y + 70), label, fill=(255, 255, 255, 191), font=fonts["small"])

        # ── FOOTER ───────────────────────────────────────
        footer_y = stats_y + 120
        draw.rectangle([0, footer_y, width, height], fill=(30, 30, 40))
        
        # Footer columns
        foot_data = [
            ("Product", ["Features", "Pricing", "FAQ", "Changelog"]),
            ("Company", ["About", "Blog", "Careers", "Press"]),
            ("Legal", ["Privacy", "Terms", "Security", "Cookies"]),
        ]
        for fi, (col_title, col_items) in enumerate(foot_data):
            fx = 100 + fi * 250
            draw.text((fx, footer_y + 30), col_title, fill="white", font=fonts["h3"])
            for li, item in enumerate(col_items):
                draw.text((fx, footer_y + 60 + li * 22), item, fill="#888888", font=fonts["small"])

        # Copyright
        draw.text((width // 2 - 80, height - 40), "© 2026 Company. All rights reserved.", fill="#666666", font=fonts["small"])

        buf = io.BytesIO()
        img.save(buf, format="PNG")
        return buf.getvalue()
