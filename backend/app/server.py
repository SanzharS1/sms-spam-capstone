"""Run:  uvicorn backend.app.server:app"""
from backend.app.main import create_app

app = create_app()
