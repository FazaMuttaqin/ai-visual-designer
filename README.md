# 🎨 AI Visual Design System

**AI-powered design generator** — bikin desain promosi, menu restoran, web mockup, dan video promosi **100% GRATIS** tanpa credit card.

> 🚀 Powered by [Pollinations.ai](https://pollinations.ai) (no API key needed) + [HuggingFace](https://huggingface.co) free tier

---

## ✨ Features

### 🖼️ AI Image Generation
- Generate gambar dari text prompt — FLUX, SDXL via **Pollinations.ai** (FREE, no key)
- Fallback otomatis ke **HuggingFace** (free token)

### 🎯 Design Templates
| Template | Deskripsi | Endpoint |
|----------|-----------|----------|
| 📢 **Promo Banner** | Banner promosi + CTA button + overlay teks | `/api/v1/design/promo` |
| 📖 **Menu Layout** | Layout menu restoran auto-format | `/api/v1/design/menu` |
| 🌐 **Web Mockup** | Website mockup landing page (6 tema warna) | `/api/v1/design/web-mockup` |

### ⚙️ Image Processing
| Fitur | Deskripsi |
|-------|-----------|
| 📐 **Resize** | Ubah ukuran gambar |
| ✨ **Enhance** | Auto-kontras + sharpening |
| 📦 **Thumbnail** | Buat thumbnail ukuran tertentu |
| ⬅️ **Merge** | Gabung gambar horizontal |

### 🧩 Multi-Image
| Fitur | Deskripsi |
|-------|-----------|
| 🔲 **Grid** | Susun gambar dalam grid |
| 🎨 **Collage** | Collage artistik (6 pattern) |
| ⬅️ **Merge Vertical** | Gabung gambar vertikal |
| 🔝 **Overlay** | Tumpuk gambar + kontrol alpha |
| 🤖 **Generate + Arrange** | Generate AI images + auto-layout |

### 🎨 Style Transfer
| Fitur | Deskripsi |
|-------|-----------|
| 🎨 **Extract Palette** | Ekstrak 5-6 warna dominan |
| 🖌️ **Apply Palette** | Terapkan palet warna |
| ♻️ **Color Match** | Samakan distribusi warna |
| 🔀 **Style Transfer** | 4 metode: blend, palette, histogram, artistic |

### 🎬 Video Maker
| Fitur | Deskripsi |
|-------|-----------|
| 🖼️➡️🎬 **Image Animation** | Single image → video (zoom/pan/rotate) |
| 📸 **Slideshow** | Multiple images → slideshow video |
| 🤖 **Text to Video** | AI frames + FFmpeg compilation |

---

## 🚀 Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. (Optional) Setup HuggingFace token
cp .env.example .env
# Edit .env — tambahkan HF token dari huggingface.co/settings/tokens

# 3. Run server
python -m uvicorn src.main:app --reload --host 0.0.0.0 --port 8000

# 4. Buka dashboard
# 🌐 http://localhost:8000
# 📚 http://localhost:8000/docs (Swagger API)
```

---

## 📋 Full API Reference

### 🖼️ Image Generation
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/generate/image` | Generate image from prompt |

### 🎨 Design Templates
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/design/promo` | Create promo banner |
| POST | `/api/v1/design/menu` | Create menu layout |
| GET | `/api/v1/design/web-mockup` | Create web mockup |

### ⚙️ Image Processing
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/process/resize` | Resize image |
| POST | `/api/v1/process/enhance` | Enhance image |
| POST | `/api/v1/process/merge` | Merge images horizontal |
| POST | `/api/v1/process/thumbnail` | Create thumbnail |

### 🧩 Multi-Image
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/multi/grid` | Arrange in grid |
| POST | `/api/v1/multi/collage` | Create artistic collage |
| POST | `/api/v1/multi/overlay` | Overlay an image |
| POST | `/api/v1/multi/merge-vertical` | Merge images vertical |
| POST | `/api/v1/multi/generate-arrange` | Generate AI + auto-arrange |

### 🎨 Style Transfer
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/style/palette` | Extract color palette |
| POST | `/api/v1/style/apply-palette` | Apply color palette |
| POST | `/api/v1/style/color-match` | Match colors to reference |
| POST | `/api/v1/style/transfer` | Style transfer (4 methods) |

### 🎬 Video
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/generate/video` | Text-to-video (AI frames) |
| POST | `/api/v1/video/animate` | Single image animation |
| POST | `/api/v1/video/slideshow` | Multi-image slideshow |
| POST | `/api/v1/video/promo` | Promo video from slides |

---

## 🏗️ Project Structure

```
ai-visual-designer/
├── src/
│   ├── main.py                   # FastAPI app + dashboard route
│   ├── templates/
│   │   └── dashboard.html         # Web UI dashboard
│   ├── api/
│   │   └── routes.py             # All REST endpoints (22)
│   └── services/
│       ├── ai_manager.py         # Provider router (Pollinations↔HF)
│       ├── pollinations.py       # Pollinations.ai integration
│       ├── huggingface.py        # HuggingFace API integration
│       ├── image_processor.py    # PIL processing pipeline
│       ├── templates.py          # Design template engine
│       └── video_generator.py    # FFmpeg video generator
├── tests/
│   ├── conftest.py               # Test fixtures
│   ├── test_health.py            # 4 tests
│   ├── test_design.py            # 8 tests
│   ├── test_process.py           # 7 tests
│   ├── test_multi.py             # 7 tests
│   ├── test_style.py             # 8 tests
│   └── test_video.py             # 6 tests
├── uploads/                      # Upload temp directory
├── output/                       # Generated files
├── requirements.txt
├── .env.example
└── README.md
```

---

## 🧪 Running Tests

```bash
# Semua test (40 tests)
python -m pytest tests/ -v

# Per kategori
python -m pytest tests/test_health.py -v   # Health
python -m pytest tests/test_design.py -v   # Templates
python -m pytest tests/test_process.py -v  # Processing
python -m pytest tests/test_multi.py -v    # Multi-image
python -m pytest tests/test_style.py -v    # Style
python -m pytest tests/test_video.py -v    # Video
```

---

## 💰 Free Providers

### Pollinations.ai 🥇 (Default)
- ✅ 100% FREE, no API key required
- ✅ Supports FLUX, SDXL models
- ⚠️ Max 1 concurrent request per IP
- URL: https://pollinations.ai

### HuggingFace 🥈 (Fallback)
- ✅ Free tier available
- ✅ Need token: huggingface.co/settings/tokens
- ⚠️ Rate limited (free tier)
- Models: Automatic selection

---

## 🌐 Access Points

| URL | Description |
|-----|-------------|
| `http://localhost:8000/` | **Web UI Dashboard** 🖥️ |
| `http://localhost:8000/docs` | **Swagger API Docs** 📚 |
| `http://localhost:8000/health` | Health check |
| `http://localhost:8000/output/` | Generated files gallery |

---

## 🔧 Tech Stack

- **Python 3.13** — Runtime
- **FastAPI 0.115** — Web framework
- **Pillow 11.3** — Image processing
- **Uvicorn 0.34** — ASGI server
- **FFmpeg 7.1** — Video generation
- **Jinja2** — Dashboard templates
- **Pollinations.ai** — Free AI image provider
- **pytest 9.0 + httpx** — Testing stack

---

## 📄 License

MIT
