"""Punto de entrada WSGI para producción.

    gunicorn wsgi:app --bind 0.0.0.0:8000      # Linux / Docker / Render
    waitress-serve --port=8000 wsgi:app        # Windows
"""
from app import create_app

app = create_app()
