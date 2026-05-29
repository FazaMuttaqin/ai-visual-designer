"""Main FastAPI application for AI Visual Design System."""
import os
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from src.api.routes import router

load_dotenv()

app = FastAPI(
    title="AI Visual Design System",
    description="AI-powered image & video generation for promo, menu, web design & more",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static & output directories
os.makedirs("output", exist_ok=True)
os.makedirs("uploads", exist_ok=True)
app.mount("/output", StaticFiles(directory="output"), name="output")
app.mount("/static", StaticFiles(directory="static"), name="static")

# Jinja2 templates
templates = Jinja2Templates(directory="src/templates")

# Register API routes
app.include_router(router)


@app.get("/")
async def dashboard(request: Request):
    return templates.TemplateResponse(request, "dashboard.html")


@app.get("/health")
async def health():
    return {"status": "ok", "providers": ["pollinations.ai", "huggingface"]}
