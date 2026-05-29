"""Video generation service — FFmpeg-based video from images and templates.

Strategy:
- Pollinations.ai has 1 concurrent request limit, so use sequential generation
- Primary: Generate 1 AI image → animate with Ken Burns/zoom effects
- Slideshow: User-uploaded images → video with transitions
- Template animation: Generate multiple frames using our design templates
  (promo banners, menu layouts, web mockups) → compile with FFmpeg
"""
import asyncio
import os
import subprocess
import tempfile
import uuid
import random


class VideoGenerator:
    """Generate videos from images using Pollinations + FFmpeg."""

    OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "output")

    def __init__(self):
        os.makedirs(self.OUTPUT_DIR, exist_ok=True)

    async def text_to_video(
        self,
        prompt: str,
        num_frames: int = 8,
        fps: int = 4,
        width: int = 512,
        height: int = 512,
        model: str = "flux",
        provider: str = "pollinations",
    ) -> str:
        """Generate video from text prompt.
        
        Strategy: Generate frames SEQUENTIALLY (to respect Pollinations rate limits),
        with slight prompt variation for each frame. Falls back to single-image
        animation if <2 valid frames.
        
        Returns: absolute path to generated MP4 file.
        """
        from src.services.pollinations import PollinationsProvider
        pollinations = PollinationsProvider()

        temp_dir = tempfile.mkdtemp()
        frame_paths = []

        try:
            base_seed = random.randint(0, 999999)

            # Sequential generation with delay — respects Pollinations rate limit
            for i in range(min(num_frames, 8)):  # max 8 frames
                seed = base_seed + i
                frame_prompt = prompt
                if i > 0:
                    # Add slight variation for each frame
                    variations = [
                        ", dramatic lighting",
                        ", cinematic shot",
                        ", detailed view",
                        ", close up angle",
                        "",  # original
                        ", wide perspective",
                        ", artistic style",
                        "",  # original again
                    ]
                    var = variations[i % len(variations)]
                    frame_prompt = f"{prompt}{var}"

                try:
                    img_bytes = await pollinations.generate(
                        prompt=frame_prompt,
                        width=width,
                        height=height,
                        seed=seed,
                        model=model,
                    )
                    if isinstance(img_bytes, bytes) and len(img_bytes) > 100:
                        frame_path = os.path.join(temp_dir, f"frame_{i:04d}.png")
                        with open(frame_path, "wb") as f:
                            f.write(img_bytes)
                        frame_paths.append(frame_path)
                except Exception:
                    pass

                await asyncio.sleep(3)  # delay between frames

            # If < 2 valid frames, fallback to single-image animation
            if len(frame_paths) < 2 and len(frame_paths) == 1:
                return self.image_animation(
                    image_path=frame_paths[0],
                    animation_type="zoom",
                    duration_sec=3.0,
                    fps=12,
                    width=width,
                    height=height,
                )

            if len(frame_paths) < 2:
                raise Exception("Could not generate enough frames. Try a different prompt.")

            # Compile frames with FFmpeg
            output_filename = f"video_{uuid.uuid4().hex[:8]}.mp4"
            output_path = os.path.join(self.OUTPUT_DIR, output_filename)

            framerate = max(1, min(fps, 30))

            cmd = [
                "ffmpeg", "-y",
                "-framerate", str(framerate),
                "-pattern_type", "glob",
                "-i", os.path.join(temp_dir, "frame_*.png"),
                "-c:v", "libx264",
                "-pix_fmt", "yuv420p",
                "-preset", "medium",
                "-crf", "23",
                "-vf", f"scale={width}:{height}:force_original_aspect_ratio=decrease,pad={width}:{height}:(ow-iw)/2:(oh-ih)/2",
                output_path,
            ]

            result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
            if result.returncode != 0:
                raise Exception(f"FFmpeg error: {result.stderr[:500]}")

            return output_path

        finally:
            for p in frame_paths:
                try:
                    os.remove(p)
                except OSError:
                    pass
            try:
                os.rmdir(temp_dir)
            except OSError:
                pass

    def images_to_video(
        self,
        image_paths: list[str],
        fps: int = 2,
        transition: str = "fade",
        width: int = 1024,
        height: int = 1024,
    ) -> str:
        """Create video from uploaded image files using frame duplication."""
        if len(image_paths) < 2:
            raise ValueError("Need at least 2 images for a video")

        output_filename = f"video_{uuid.uuid4().hex[:8]}.mp4"
        output_path = os.path.join(self.OUTPUT_DIR, output_filename)

        temp_dir = tempfile.mkdtemp()

        try:
            # Duplicate each image to create enough frames for desired duration
            frames_per_image = max(1, int(fps))  # 1 second per image at given fps
            frame_idx = 0
            
            for img_path in image_paths:
                for _ in range(frames_per_image):
                    dest = os.path.join(temp_dir, f"frame_{frame_idx:06d}.png")
                    subprocess.run(["cp", img_path, dest], capture_output=True)
                    frame_idx += 1

            # Compile frames into video
            cmd = [
                "ffmpeg", "-y",
                "-framerate", str(fps),
                "-pattern_type", "glob",
                "-i", os.path.join(temp_dir, "*.png"),
                "-c:v", "libx264",
                "-pix_fmt", "yuv420p",
                "-preset", "medium",
                "-crf", "23",
                "-vf", f"scale={width}:{height}:force_original_aspect_ratio=decrease,pad={width}:{height}:(ow-iw)/2:(oh-ih)/2",
                output_path,
            ]

            result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
            if result.returncode != 0:
                raise Exception(f"FFmpeg error: {result.stderr[:500]}")

            return output_path

        finally:
            import shutil
            shutil.rmtree(temp_dir, ignore_errors=True)

    def image_animation(
        self,
        image_path: str,
        animation_type: str = "zoom",
        duration_sec: float = 3.0,
        fps: int = 24,
        width: int = 1024,
        height: int = 1024,
    ) -> str:
        """Create animated video from a single image (Ken Burns effect).
        
        animation_type: zoom, pan, pan-zoom, rotate, zoom-out
        """
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Image not found: {image_path}")

        output_filename = f"video_{uuid.uuid4().hex[:8]}.mp4"
        output_path = os.path.join(self.OUTPUT_DIR, output_filename)

        d = int(fps * duration_sec)
        s = f"{width}x{height}"

        # Zoompan formula: start at 1.0, zoom in to 1.5x
        zoompan_z = "'if(lte(zoom,1.0),1.5,zoom-0.01)'"

        vf_map = {
            "zoom": f"zoompan=z={zoompan_z}:d={d}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={s},fps={fps}",
            "pan": f"zoompan=z=1.5:d={d}:x='iw/2-(iw/zoom/2)':y='on*(ih-ih/zoom)/{d}':s={s},fps={fps}",
            "pan-zoom": f"zoompan=z='if(lte(zoom,1.0),1.5,zoom-0.008)':d={d}:x='on*(iw-iw/zoom)/({d}*2)':y='on*(ih-ih/zoom)/({d}*2)':s={s},fps={fps}",
            "rotate": f"zoompan=z=1.0:d={d}:s={s},fps={fps},rotate='PI/180*0.5*t':fillcolor=black:c=white",
            "zoom-out": f"zoompan=z='if(gte(zoom,1.0),1.0,zoom+0.01)':d={d}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={s},fps={fps}",
        }

        vf = vf_map.get(animation_type, vf_map["zoom"])

        cmd = [
            "ffmpeg", "-y",
            "-loop", "1", "-i", image_path,
            "-c:v", "libx264",
            "-t", str(duration_sec),
            "-pix_fmt", "yuv420p",
            "-preset", "medium",
            "-crf", "23",
            "-vf", vf,
            output_path,
        ]

        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        if result.returncode != 0:
            raise Exception(f"FFmpeg error: {result.stderr[:500]}")

        return output_path

    def create_promo_video(
        self,
        slides: list[dict],
        fps: int = 2,
        width: int = 1024,
        height: int = 1024,
    ) -> str:
        """Create promo video from a series of image slides."""
        images = []
        for slide in slides:
            img = slide.get("image")
            if img and os.path.exists(img):
                images.append(img)

        if len(images) < 2:
            raise ValueError("Need at least 2 valid slide images")

        return self.images_to_video(images, fps=fps, width=width, height=height)


# Singleton
video_generator = VideoGenerator()
