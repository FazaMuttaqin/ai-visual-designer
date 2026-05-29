"""Image processing utilities — multi-image, collage, grid, style transfer, color palette."""
from PIL import Image, ImageFilter, ImageEnhance, ImageStat, ImageChops
import io
import math
import random
from collections import Counter


# ── BASIC OPERATIONS ─────────────────────────────────────

def resize_image(image_bytes: bytes, width: int, height: int) -> bytes:
    """Resize image to target dimensions."""
    img = Image.open(io.BytesIO(image_bytes))
    img = img.resize((width, height), Image.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def enhance_image(image_bytes: bytes, sharpness: float = 1.5, contrast: float = 1.2, color: float = 1.1) -> bytes:
    """Enhance image quality — sharpness, contrast, color."""
    img = Image.open(io.BytesIO(image_bytes))
    img = ImageEnhance.Sharpness(img).enhance(sharpness)
    img = ImageEnhance.Contrast(img).enhance(contrast)
    img = ImageEnhance.Color(img).enhance(color)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def create_thumbnail(image_bytes: bytes, size: tuple = (256, 256)) -> bytes:
    """Create thumbnail from image."""
    img = Image.open(io.BytesIO(image_bytes))
    img.thumbnail(size, Image.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


# ── MULTI-IMAGE: MERGE & GRID ────────────────────────────

def merge_images_horizontal(images: list[bytes], gap: int = 10) -> bytes:
    """Merge multiple images side by side."""
    pil_images = [_to_pil(img) for img in images]
    min_height = min(img.height for img in pil_images)
    resized = []
    for img in pil_images:
        ratio = min_height / img.height
        new_w = int(img.width * ratio)
        resized.append(img.resize((new_w, min_height), Image.LANCZOS))

    total_w = sum(img.width for img in resized) + gap * (len(resized) - 1)
    canvas = Image.new("RGB", (total_w, min_height), (255, 255, 255))
    x = 0
    for img in resized:
        canvas.paste(img, (x, 0))
        x += img.width + gap

    return _to_bytes(canvas)


def merge_images_vertical(images: list[bytes], gap: int = 10) -> bytes:
    """Merge multiple images stacked vertically."""
    pil_images = [_to_pil(img) for img in images]
    min_width = min(img.width for img in pil_images)
    resized = []
    for img in pil_images:
        ratio = min_width / img.width
        new_h = int(img.height * ratio)
        resized.append(img.resize((min_width, new_h), Image.LANCZOS))

    total_h = sum(img.height for img in resized) + gap * (len(resized) - 1)
    canvas = Image.new("RGB", (min_width, total_h), (255, 255, 255))
    y = 0
    for img in resized:
        canvas.paste(img, (0, y))
        y += img.height + gap

    return _to_bytes(canvas)


def create_grid(images: list[bytes], cols: int = 2, gap: int = 10, bg_color: str = "#ffffff") -> bytes:
    """Arrange multiple images in a grid layout.
    
    Images are auto-sized to fit within the grid cells.
    """
    if not images:
        raise ValueError("At least one image required")
    
    pil_images = [_to_pil(img) for img in images]
    n = len(pil_images)
    rows = math.ceil(n / cols)

    # Calculate cell size (max width/height per cell)
    cell_w = max(img.width for img in pil_images)
    cell_h = max(img.height for img in pil_images)

    # Resize all images to fit cell while maintaining aspect ratio
    resized = []
    for img in pil_images:
        img.thumbnail((cell_w, cell_h), Image.LANCZOS)
        resized.append(img)

    grid_w = cols * cell_w + (cols - 1) * gap
    grid_h = rows * cell_h + (rows - 1) * gap
    canvas = Image.new("RGB", (grid_w, grid_h), bg_color)

    for i, img in enumerate(resized):
        r = i // cols
        c = i % cols
        x = c * (cell_w + gap) + (cell_w - img.width) // 2
        y = r * (cell_h + gap) + (cell_h - img.height) // 2
        canvas.paste(img, (x, y))

    return _to_bytes(canvas)


def create_collage(
    images: list[bytes],
    pattern: str = "grid",
    gap: int = 8,
    bg_color: str = "#222222",
) -> bytes:
    """Create artistic collage from multiple images.
    
    Patterns: grid, horizontal, vertical, random, mosaic, spotlight
    """
    if not images:
        raise ValueError("At least one image required")
    
    pil_images = [_to_pil(img) for img in images]
    n = len(pil_images)
    
    if pattern == "horizontal":
        return merge_images_horizontal(images, gap)
    elif pattern == "vertical":
        return merge_images_vertical(images, gap)
    elif pattern == "grid":
        cols = min(3, n) if n >= 3 else n
        return create_grid(images, cols, gap, bg_color)
    elif pattern == "mosaic":
        return _collage_mosaic(pil_images, gap, bg_color)
    elif pattern == "spotlight":
        return _collage_spotlight(pil_images, bg_color)
    else:  # "random" - random collage layout
        return create_grid(images, max(2, n // 2), gap, bg_color)


def _collage_mosaic(pil_images: list[Image.Image], gap: int, bg_color: str) -> bytes:
    """Create mosaic-style collage with varying image sizes."""
    n = len(pil_images)
    if n == 0:
        raise ValueError("No images")
    
    # Layout: first image takes 2x2 area, rest fill
    total_w = 800
    total_h = 600
    
    canvas = Image.new("RGB", (total_w, total_h), bg_color)
    
    if n == 1:
        img = pil_images[0].copy()
        img.thumbnail((total_w - gap * 2, total_h - gap * 2), Image.LANCZOS)
        x = (total_w - img.width) // 2
        y = (total_h - img.height) // 2
        canvas.paste(img, (x, y))
        return _to_bytes(canvas)
    
    # Primary image (larger, left/top)
    primary = pil_images[0].copy()
    pw = int(total_w * 0.6) - gap
    ph = total_h - gap * 2
    primary.thumbnail((pw, ph), Image.LANCZOS)
    px = gap
    py = gap + (ph - primary.height) // 2
    canvas.paste(primary, (px, py))
    
    # Secondary images (right side, stacked)
    rest = pil_images[1:]
    sx = int(total_w * 0.6) + gap
    sw = total_w - sx - gap
    sh = (total_h - gap * (len(rest) + 1)) // max(len(rest), 1)
    
    for i, img in enumerate(rest):
        copy = img.copy()
        copy.thumbnail((sw, sh), Image.LANCZOS)
        sy = gap + i * (sh + gap) + (sh - copy.height) // 2
        canvas.paste(copy, (sx + (sw - copy.width) // 2, sy))
    
    return _to_bytes(canvas)


def _collage_spotlight(pil_images: list[Image.Image], bg_color: str) -> bytes:
    """Create a spotlight collage: main image large in center, smaller images around."""
    n = len(pil_images)
    total_w = 800
    total_h = 600
    
    canvas = Image.new("RGB", (total_w, total_h), bg_color)
    
    if n == 1:
        img = pil_images[0].copy()
        img.thumbnail((total_w - 40, total_h - 40), Image.LANCZOS)
        x = (total_w - img.width) // 2
        y = (total_h - img.height) // 2
        canvas.paste(img, (x, y))
        return _to_bytes(canvas)

    # Main image in center
    main = pil_images[0].copy()
    mw = int(total_w * 0.5)
    mh = int(total_h * 0.6)
    main.thumbnail((mw, mh), Image.LANCZOS)
    mx = (total_w - main.width) // 2
    my = (total_h - main.height) // 2
    canvas.paste(main, (mx, my))
    
    # Thumbnail images around the edges
    rest = pil_images[1:]
    side_positions = [
        (20, 20), (total_w - 130, 20),
        (20, total_h - 130), (total_w - 130, total_h - 130),
    ]
    
    for i, img in enumerate(rest):
        if i >= 4:
            break
        copy = img.copy()
        copy.thumbnail((110, 110), Image.LANCZOS)
        px, py = side_positions[i]
        # White border/background
        canvas.paste(Image.new("RGB", (120, 120), "#444444"), (px - 5, py - 5))
        canvas.paste(copy, (px + 5, py + 5))
    
    return _to_bytes(canvas)


def overlay_image(
    base_bytes: bytes,
    overlay_bytes: bytes,
    x: int = 0,
    y: int = 0,
    alpha: float = 1.0,
    scale: float = 1.0,
) -> bytes:
    """Overlay one image on top of another at specified position.
    
    Supports: position control, alpha/transparency, scaling.
    """
    base = _to_pil(base_bytes).convert("RGBA")
    overlay = _to_pil(overlay_bytes).convert("RGBA")
    
    # Scale overlay if needed
    if scale != 1.0:
        new_w = int(overlay.width * scale)
        new_h = int(overlay.height * scale)
        overlay = overlay.resize((new_w, new_h), Image.LANCZOS)
    
    # Apply alpha
    if alpha < 1.0:
        r, g, b, a = overlay.split()
        a = a.point(lambda p: int(p * alpha))
        overlay = Image.merge("RGBA", (r, g, b, a))
    
    # Paste with transparency
    base.paste(overlay, (x, y), overlay)
    
    return _to_bytes(base.convert("RGB"))


# ── STYLE TRANSFER ───────────────────────────────────────

def extract_palette(image_bytes: bytes, num_colors: int = 5) -> list[dict]:
    """Extract dominant colors from image.
    
    Returns list of {rgb: tuple, hex: str, count: int} sorted by frequency.
    """
    img = _to_pil(image_bytes).convert("RGB")
    
    # Resize for performance
    img_small = img.copy()
    img_small.thumbnail((100, 100), Image.LANCZOS)
    
    pixels = list(img_small.getdata())
    
    # Quantize colors (reduce bit depth for grouping)
    quantized = []
    for r, g, b in pixels:
        qr = (r // 32) * 32
        qg = (g // 32) * 32
        qb = (b // 32) * 32
        quantized.append((qr, qg, qb))
    
    # Count most common
    counter = Counter(quantized)
    most_common = counter.most_common(num_colors)
    
    palette = []
    for (r, g, b), count in most_common:
        palette.append({
            "rgb": (r, g, b),
            "hex": f"#{r:02x}{g:02x}{b:02x}",
            "count": count,
        })
    
    return palette


def apply_color_palette(image_bytes: bytes, palette: list[str] | None = None) -> bytes:
    """Apply a color palette to the image (color quantization).
    
    palette: list of hex colors like ["#ff0000", "#00ff00", "#0000ff"]
    If palette is None, auto-generate a 5-color palette.
    """
    img = _to_pil(image_bytes).convert("RGB")
    
    if palette is None:
        # Default: nice complementary palette
        palette = ["#1a73e8", "#0d47a1", "#00bcd4", "#ffffff", "#1a1a2e"]
    
    # Convert hex colors to RGB tuples
    palette_rgb = []
    for hex_color in palette:
        hex_color = hex_color.lstrip("#")
        r = int(hex_color[0:2], 16)
        g = int(hex_color[2:4], 16)
        b = int(hex_color[4:6], 16)
        palette_rgb.append((r, g, b))
    
    # Quantize image to palette colors
    img_pixels = img.load()
    w, h = img.size
    
    result = Image.new("RGB", (w, h))
    result_pixels = result.load()
    
    for x in range(w):
        for y in range(h):
            pr, pg, pb = img_pixels[x, y]
            # Find closest palette color
            min_dist = float("inf")
            best = palette_rgb[0]
            for cr, cg, cb in palette_rgb:
                dist = (pr - cr) ** 2 + (pg - cg) ** 2 + (pb - cb) ** 2
                if dist < min_dist:
                    min_dist = dist
                    best = (cr, cg, cb)
            result_pixels[x, y] = best
    
    return _to_bytes(result)


def match_color_distribution(target_bytes: bytes, reference_bytes: bytes) -> bytes:
    """Match the color distribution of target image to reference image.
    
    Uses histogram matching per RGB channel — makes colors of target
    resemble those of the reference.
    """
    target = _to_pil(target_bytes).convert("RGB")
    reference = _to_pil(reference_bytes).convert("RGB")
    
    # Resize reference for speed
    reference.thumbnail((256, 256), Image.LANCZOS)
    
    # Split channels
    t_r, t_g, t_b = target.split()
    r_r, r_g, r_b = reference.split()
    
    # Apply histogram matching per channel
    matched_r = _match_histogram(t_r, r_r)
    matched_g = _match_histogram(t_g, r_g)
    matched_b = _match_histogram(t_b, r_b)
    
    result = Image.merge("RGB", (matched_r, matched_g, matched_b))
    return _to_bytes(result)


def _match_histogram(source: Image.Image, reference: Image.Image) -> Image.Image:
    """Match histogram of source to reference."""
    src_arr = list(source.getdata())
    ref_arr = list(reference.getdata())
    
    # Calculate CDFs
    src_hist = [0] * 256
    ref_hist = [0] * 256
    
    for v in src_arr:
        src_hist[v] += 1
    for v in ref_arr:
        ref_hist[v] += 1
    
    src_cdf = _cdf(src_hist)
    ref_cdf = _cdf(ref_hist)
    
    # Build lookup table
    lut = []
    for src_val in range(256):
        # Find ref value with closest CDF
        closest = 0
        min_diff = float("inf")
        for ref_val in range(256):
            diff = abs(src_cdf[src_val] - ref_cdf[ref_val])
            if diff < min_diff:
                min_diff = diff
                closest = ref_val
        lut.append(closest)
    
    # Apply LUT
    result = source.point(lambda v: lut[v])
    return result


def _cdf(hist: list[int]) -> list[float]:
    """Calculate cumulative distribution function."""
    total = sum(hist)
    if total == 0:
        return [0.0] * 256
    cdf = []
    cumulative = 0
    for v in hist:
        cumulative += v
        cdf.append(cumulative / total)
    return cdf


def apply_style_transfer(
    content_bytes: bytes,
    style_bytes: bytes,
    method: str = "blend",
    alpha: float = 0.5,
) -> bytes:
    """Apply style from one image to another.
    
    Methods:
    - blend: Simple alpha blend (fast)
    - palette: Extract style color palette + apply to content
    - histogram: Match content color distribution to style
    - artistic: Blend + enhance (combination)
    """
    if method == "blend":
        content = _to_pil(content_bytes).convert("RGB")
        style = _to_pil(style_bytes).convert("RGB")
        style = style.resize(content.size, Image.LANCZOS)
        blended = Image.blend(content, style, alpha)
        return _to_bytes(blended)
    
    elif method == "palette":
        # Extract palette from style, apply to content
        palette = extract_palette(style_bytes, num_colors=6)
        hex_colors = [c["hex"] for c in palette]
        return apply_color_palette(content_bytes, hex_colors)
    
    elif method == "histogram":
        return match_color_distribution(content_bytes, style_bytes)
    
    elif method == "artistic":
        # Combination: palette + blend + enhance
        content = _to_pil(content_bytes).convert("RGB")
        style = _to_pil(style_bytes).convert("RGB")
        style = style.resize(content.size, Image.LANCZOS)
        
        # 1. Blend
        blended = Image.blend(content, style, 0.3)
        
        # 2. Enhance
        enhanced = ImageEnhance.Contrast(blended).enhance(1.2)
        enhanced = ImageEnhance.Color(enhanced).enhance(1.3)
        
        return _to_bytes(enhanced)
    
    else:
        raise ValueError(f"Unknown style transfer method: {method}")


# ── HELPERS ──────────────────────────────────────────────

def _to_pil(image_bytes: bytes) -> Image.Image:
    """Convert bytes to PIL Image."""
    return Image.open(io.BytesIO(image_bytes))


def _to_bytes(img: Image.Image, fmt: str = "PNG") -> bytes:
    """Convert PIL Image to bytes."""
    buf = io.BytesIO()
    img.save(buf, format=fmt)
    return buf.getvalue()
