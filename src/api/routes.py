"""API Routes for AI Visual Design System."""
import os
import uuid
import time
import tempfile
from fastapi import APIRouter, UploadFile, File, Form, Query, HTTPException
from fastapi.responses import Response, JSONResponse
from src.services.ai_manager import AIManager
from src.services.image_processor import (
    resize_image,
    merge_images_horizontal,
    enhance_image,
    create_thumbnail,
    # Multi-image additions
    merge_images_vertical,
    create_grid,
    create_collage,
    overlay_image,
    # Style transfer additions
    extract_palette,
    apply_color_palette,
    match_color_distribution,
    apply_style_transfer,
)
from src.services.templates import TemplateEngine
from src.services.video_generator import video_generator

router = APIRouter(prefix="/api/v1")
ai = AIManager()
templates = TemplateEngine()


# ── Provider Status ──────────────────────────────────────
@router.get("/status")
async def get_status():
    return ai.get_all_status()


# ── Image Generation ────────────────────────────────────
@router.get("/generate/image")
async def generate_image(
    prompt: str,
    width: int = Query(default=1024, ge=256, le=2048),
    height: int = Query(default=1024, ge=256, le=2048),
    provider: str = Query(default="pollinations"),
    model: str = Query(default="flux"),
):
    """Generate image from text prompt."""
    try:
        image_bytes = await ai.generate_image(prompt, width, height, provider, model)
        if isinstance(image_bytes, dict) and "error" in image_bytes:
            return JSONResponse(content=image_bytes, status_code=503)
        return Response(content=image_bytes, media_type="image/png")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ── Image Processing ────────────────────────────────────
@router.post("/process/resize")
async def process_resize(
    file: UploadFile = File(...),
    width: int = Form(512),
    height: int = Form(512),
):
    """Resize uploaded image."""
    content = await file.read()
    result = resize_image(content, width, height)
    return Response(content=result, media_type="image/png")


@router.post("/process/enhance")
async def process_enhance(file: UploadFile = File(...)):
    """Enhance image quality (sharpness, contrast, color)."""
    content = await file.read()
    result = enhance_image(content)
    return Response(content=result, media_type="image/png")


@router.post("/process/merge")
async def process_merge(files: list[UploadFile] = File(...)):
    """Merge multiple images side by side."""
    if len(files) < 2:
        raise HTTPException(status_code=400, detail="Need at least 2 images")
    images = []
    for f in files:
        images.append(await f.read())
    result = merge_images_horizontal(images)
    return Response(content=result, media_type="image/png")


@router.post("/process/thumbnail")
async def process_thumbnail(
    file: UploadFile = File(...),
    size: int = Form(256),
):
    """Create thumbnail."""
    content = await file.read()
    result = create_thumbnail(content, (size, size))
    return Response(content=result, media_type="image/png")


# ── Multi-Image Operations ─────────────────────────────
@router.post("/multi/generate-arrange")
async def multi_generate_arrange(
    prompts: str = Form(...),
    cols: int = Form(2),
    gap: int = Form(10),
    layout: str = Form("grid"),
    width: int = Form(512),
    height: int = Form(512),
    provider: str = Form("pollinations"),
):
    """Generate multiple AI images from prompts and arrange them.
    
    prompts: JSON array of strings - each prompt generates one image.
    layout: grid, horizontal, vertical, mosaic, spotlight
    """
    import json
    try:
        prompt_list = json.loads(prompts)
        if not isinstance(prompt_list, list) or len(prompt_list) == 0:
            raise ValueError
    except (json.JSONDecodeError, ValueError):
        raise HTTPException(status_code=400, detail="prompts must be a non-empty JSON array of strings")
    
    if len(prompt_list) > 9:
        raise HTTPException(status_code=400, detail="Maximum 9 images per batch")
    
    # Generate all images concurrently
    import asyncio
    tasks = []
    for prompt in prompt_list:
        tasks.append(ai.generate_image(prompt, width, height, provider))
    
    images = await asyncio.gather(*tasks, return_exceptions=True)
    
    # Filter out errors
    valid_images = []
    for i, result in enumerate(images):
        if isinstance(result, Exception):
            continue
        if isinstance(result, dict) and "error" in result:
            continue
        valid_images.append(result)
    
    if not valid_images:
        raise HTTPException(status_code=500, detail="All image generations failed")
    
    # Arrange based on layout
    if layout == "horizontal":
        result = merge_images_horizontal(valid_images, gap)
    elif layout == "vertical":
        result = merge_images_vertical(valid_images, gap)
    elif layout == "mosaic":
        result = create_collage(valid_images, "mosaic", gap)
    elif layout == "spotlight":
        result = create_collage(valid_images, "spotlight", gap)
    else:
        result = create_grid(valid_images, cols, gap)
    
    return Response(content=result, media_type="image/png")

@router.post("/multi/merge-vertical")
async def multi_merge_vertical(
    files: list[UploadFile] = File(...),
    gap: int = Form(10),
):
    """Merge multiple images stacked vertically."""
    if len(files) < 2:
        raise HTTPException(status_code=400, detail="Need at least 2 images")
    images = [await f.read() for f in files]
    result = merge_images_vertical(images, gap)
    return Response(content=result, media_type="image/png")


@router.post("/multi/grid")
async def multi_grid(
    files: list[UploadFile] = File(...),
    cols: int = Form(2),
    gap: int = Form(10),
    bg_color: str = Form("#ffffff"),
):
    """Arrange multiple images in a grid layout."""
    if not files:
        raise HTTPException(status_code=400, detail="Need at least 1 image")
    images = [await f.read() for f in files]
    result = create_grid(images, cols, gap, bg_color)
    return Response(content=result, media_type="image/png")


@router.post("/multi/collage")
async def multi_collage(
    files: list[UploadFile] = File(...),
    pattern: str = Form("grid"),
    gap: int = Form(8),
    bg_color: str = Form("#222222"),
):
    """Create artistic collage from multiple images.
    
    Patterns: grid, horizontal, vertical, random, mosaic, spotlight
    """
    if not files:
        raise HTTPException(status_code=400, detail="Need at least 1 image")
    images = [await f.read() for f in files]
    result = create_collage(images, pattern, gap, bg_color)
    return Response(content=result, media_type="image/png")


@router.post("/multi/overlay")
async def multi_overlay(
    base: UploadFile = File(...),
    overlay: UploadFile = File(...),
    x: int = Form(0),
    y: int = Form(0),
    alpha: float = Form(1.0),
    scale: float = Form(1.0),
):
    """Overlay one image on top of another."""
    base_bytes = await base.read()
    overlay_bytes = await overlay.read()
    result = overlay_image(base_bytes, overlay_bytes, x, y, alpha, scale)
    return Response(content=result, media_type="image/png")


# ── Style Transfer ─────────────────────────────────────
@router.post("/style/palette")
async def style_palette(
    file: UploadFile = File(...),
    num_colors: int = Form(5),
):
    """Extract dominant color palette from an image."""
    content = await file.read()
    palette = extract_palette(content, num_colors)
    return {"palette": palette}


@router.post("/style/apply-palette")
async def style_apply_palette(
    file: UploadFile = File(...),
    palette_json: str = Form(...),
):
    """Apply a color palette to an image (quantization)."""
    import json
    try:
        palette = json.loads(palette_json)
        if not isinstance(palette, list):
            raise ValueError
    except (json.JSONDecodeError, ValueError):
        raise HTTPException(status_code=400, detail="palette_json must be a JSON array of hex colors")
    content = await file.read()
    result = apply_color_palette(content, palette)
    return Response(content=result, media_type="image/png")


@router.post("/style/color-match")
async def style_color_match(
    target: UploadFile = File(...),
    reference: UploadFile = File(...),
):
    """Match color distribution of target image to reference image."""
    target_bytes = await target.read()
    ref_bytes = await reference.read()
    result = match_color_distribution(target_bytes, ref_bytes)
    return Response(content=result, media_type="image/png")


@router.post("/style/transfer")
async def style_transfer(
    content: UploadFile = File(...),
    style: UploadFile = File(...),
    method: str = Form("blend"),
    alpha: float = Form(0.5),
):
    """Apply style from one image to another.
    
    Methods:
    - blend: Simple alpha blend (fast)
    - palette: Extract style color palette + apply to content
    - histogram: Match content color distribution to style
    - artistic: Blend + enhance (combination)
    """
    content_bytes = await content.read()
    style_bytes = await style.read()
    result = apply_style_transfer(content_bytes, style_bytes, method, alpha)
    return Response(content=result, media_type="image/png")


# ── Design Templates ────────────────────────────────────
@router.post("/design/promo")
async def design_promo(
    background: UploadFile = File(...),
    headline: str = Form(...),
    subtext: str = Form(default=""),
    cta_text: str = Form(default=""),
    width: int = Form(1200),
    height: int = Form(630),
):
    """Create a promo banner with text overlay."""
    bg_bytes = await background.read()
    result = templates.promo_banner(bg_bytes, headline, subtext, cta_text, width, height)
    return Response(content=result, media_type="image/png")


@router.post("/design/menu")
async def design_menu(
    title: str = Form("Menu"),
    items_json: str = Form(...),
):
    """Create a restaurant menu layout.
    items_json: JSON array of {name, price, description}
    """
    import json
    try:
        items = json.loads(items_json)
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid JSON for items")
    result = templates.menu_layout(items, title)
    return Response(content=result, media_type="image/png")


@router.get("/design/web-mockup")
async def design_web_mockup(
    description: str = Query(default="modern tech startup landing page"),
    page_type: str = Query(default="landing-page"),
    width: int = Query(default=1200, ge=800, le=1920),
    height: int = Query(default=1600, ge=800, le=2000),
):
    """Generate a website mockup from description. 
    
    Auto-detects: color scheme, company name, headline, layout
    based on keywords in the description.
    
    Page types: landing-page, portfolio, e-commerce, blog
    Color themes: tech, food, fashion, creative, finance, cafe
    """
    try:
        result = templates.web_mockup(description, page_type, width, height)
        return Response(content=result, media_type="image/png")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ── Video Generation ───────────────────────────────────
@router.post("/generate/video")
async def generate_video(
    prompt: str = Form(...),
    num_frames: int = Form(8),
    fps: int = Form(4),
    width: int = Form(512),
    height: int = Form(512),
    model: str = Form("flux"),
    provider: str = Form("pollinations"),
):
    """Generate short video from text prompt.
    
    Generates N frames with seed variations via Pollinations.ai
    and compiles into MP4 using FFmpeg.
    """
    try:
        output_path = await video_generator.text_to_video(
            prompt=prompt,
            num_frames=num_frames,
            fps=fps,
            width=width,
            height=height,
            model=model,
            provider=provider,
        )
        filename = os.path.basename(output_path)
        return {"status": "ok", "file": filename, "url": f"/output/{filename}"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/video/slideshow")
async def video_slideshow(
    files: list[UploadFile] = File(...),
    fps: int = Form(2),
    width: int = Form(1024),
    height: int = Form(1024),
):
    """Create video slideshow from uploaded images."""
    if len(files) < 2:
        raise HTTPException(status_code=400, detail="Need at least 2 images")
    
    temp_dir = tempfile.mkdtemp()
    image_paths = []
    
    try:
        for i, f in enumerate(files):
            content = await f.read()
            path = os.path.join(temp_dir, f"slide_{i:04d}.png")
            with open(path, "wb") as fh:
                fh.write(content)
            image_paths.append(path)
        
        output_path = video_generator.images_to_video(
            image_paths=image_paths,
            fps=fps,
            width=width,
            height=height,
        )
        filename = os.path.basename(output_path)
        return {"status": "ok", "file": filename, "url": f"/output/{filename}"}
    finally:
        import shutil
        shutil.rmtree(temp_dir, ignore_errors=True)


@router.post("/video/animate")
async def video_animate(
    file: UploadFile = File(...),
    animation_type: str = Form("zoom"),
    duration_sec: float = Form(3.0),
    fps: int = Form(24),
    width: int = Form(1024),
    height: int = Form(1024),
):
    """Animate a single image (Ken Burns effect).
    
    Animation types: zoom, pan, pan-zoom, rotate
    """
    content = await file.read()
    temp_path = "/tmp/_anim_input.png"
    with open(temp_path, "wb") as f:
        f.write(content)
    
    try:
        output_path = video_generator.image_animation(
            image_path=temp_path,
            animation_type=animation_type,
            duration_sec=duration_sec,
            fps=fps,
            width=width,
            height=height,
        )
        filename = os.path.basename(output_path)
        return {"status": "ok", "file": filename, "url": f"/output/{filename}"}
    finally:
        try:
            os.remove(temp_path)
        except OSError:
            pass


@router.post("/video/promo")
async def video_promo(
    slides_json: str = Form(...),
    fps: int = Form(2),
    width: int = Form(1024),
    height: int = Form(1024),
):
    """Create promo video from a sequence of slides.
    
    slides_json: JSON array of {"image": "filename (from uploads)", "text": "headline"}
    Images must already exist in the uploads directory.
    """
    import json
    try:
        slides_data = json.loads(slides_json)
        if not isinstance(slides_data, list) or len(slides_data) == 0:
            raise ValueError
    except (json.JSONDecodeError, ValueError):
        raise HTTPException(status_code=400, detail="slides_json must be a non-empty JSON array")
    
    # Build slides with resolved paths
    slides = []
    for slide in slides_data:
        img_file = slide.get("image", "")
        img_path = os.path.join("uploads", img_file) if img_file else None
        slides.append({
            "image": img_path if img_path and os.path.exists(img_path) else None,
            "text": slide.get("text", ""),
        })
    
    try:
        output_path = video_generator.create_promo_video(
            slides=slides,
            fps=fps,
            width=width,
            height=height,
        )
        filename = os.path.basename(output_path)
        return {"status": "ok", "file": filename, "url": f"/output/{filename}"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/video/output/{filename}")
async def get_video(filename: str):
    """Download a generated video file."""
    filepath = os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
        "output",
        filename,
    )
    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail="File not found")
    # Ensure serving a video file
    if not filename.endswith((".mp4", ".webm", ".mov", ".avi", ".gif")):
        raise HTTPException(status_code=400, detail="Invalid video file")
    
    from fastapi.responses import FileResponse
    return FileResponse(filepath, media_type="video/mp4", filename=filename)
