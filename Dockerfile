# VulneraTrack — imagen de contenedor para QA / Producción
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    APP_ENV=production \
    PORT=8000

WORKDIR /app

# Dependencias primero (aprovecha la caché de capas)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Código de la aplicación
COPY . .

# Usuario sin privilegios
RUN useradd --create-home vt && mkdir -p /app/data && chown -R vt:vt /app
USER vt

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
  CMD python -c "import os,urllib.request; urllib.request.urlopen('http://127.0.0.1:%s/health' % os.environ.get('PORT','8000'))" || exit 1

# Crea las tablas (y datos demo si la BD está vacía) y arranca gunicorn
CMD ["sh", "-c", "python seed.py && exec gunicorn wsgi:app --bind 0.0.0.0:${PORT} --workers 1 --threads 4 --access-logfile -"]
