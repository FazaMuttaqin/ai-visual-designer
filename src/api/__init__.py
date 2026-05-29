"""Register all API routes."""
from fastapi import FastAPI
from src.api.routes import router

def register_routes(app: FastAPI):
    app.include_router(router)
