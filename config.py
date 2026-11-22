"""Configuración de VulneraTrack.

Toda la configuración sensible o que cambia entre ambientes (DEV, QA, PROD) se lee de
VARIABLES DE ENTORNO. En desarrollo pueden definirse en un archivo `.env` (copie
`.env.example` a `.env`); ese archivo está en .gitignore y NUNCA se sube al repositorio.

Variables principales (ver .env.example):
    APP_ENV        development | testing | production
    SECRET_KEY     clave para firmar la sesión (obligatoria en production)
    DATABASE_URL   sqlite:///ruta.db  o  mysql+pymysql://usuario:password@host:3306/vulneratrack
    HOST / PORT    dirección y puerto del servidor
"""
import os
import secrets
from datetime import timedelta

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

# Carga opcional de .env (python-dotenv). Si la librería no está, se usan las variables del sistema.
try:
    from dotenv import load_dotenv

    load_dotenv(os.path.join(BASE_DIR, ".env"))
except ImportError:  # pragma: no cover
    pass


def _bool(nombre: str, defecto: bool = False) -> bool:
    valor = os.environ.get(nombre)
    if valor is None:
        return defecto
    return valor.strip().lower() in ("1", "true", "yes", "si", "sí", "on")


def _leer_version() -> str:
    try:
        with open(os.path.join(BASE_DIR, "VERSION"), encoding="utf-8") as f:
            return f.read().strip()
    except OSError:
        return "0.0.0"


APP_VERSION = _leer_version()


class Config:
    APP_ENV = os.environ.get("APP_ENV", "development")
    APP_VERSION = APP_VERSION
    # Si no se define SECRET_KEY se genera una aleatoria (las sesiones se pierden al reiniciar).
    SECRET_KEY = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", "sqlite:///" + os.path.join(BASE_DIR, "vulneratrack.db")
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True}
    HOST = os.environ.get("HOST", "127.0.0.1")
    PORT = int(os.environ.get("PORT", "5000"))
    DEBUG = _bool("FLASK_DEBUG", False)
    MAX_CONTENT_LENGTH = int(os.environ.get("MAX_UPLOAD_MB", "2")) * 1024 * 1024  # archivos de ingesta
    PERMANENT_SESSION_LIFETIME = timedelta(minutes=int(os.environ.get("SESSION_MINUTES", "30")))
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = _bool("SESSION_COOKIE_SECURE", False)
    # Muestra las credenciales de demostración en la pantalla de login.
    MOSTRAR_CREDENCIALES_DEMO = _bool("MOSTRAR_CREDENCIALES_DEMO", True)
    # Bloqueo temporal tras intentos fallidos de login (RNF-01)
    MAX_LOGIN_ATTEMPTS = int(os.environ.get("MAX_LOGIN_ATTEMPTS", "5"))
    LOCKOUT_MINUTES = int(os.environ.get("LOCKOUT_MINUTES", "5"))
    # SLA por severidad (días) para la fecha límite sugerida de los tickets (RF-06)
    SLA_DIAS = {"Critica": 3, "Alta": 7, "Media": 30, "Baja": 90}


class DevelopmentConfig(Config):
    DEBUG = _bool("FLASK_DEBUG", True)


class ProductionConfig(Config):
    DEBUG = False
    SESSION_COOKIE_SECURE = _bool("SESSION_COOKIE_SECURE", True)
    MOSTRAR_CREDENCIALES_DEMO = _bool("MOSTRAR_CREDENCIALES_DEMO", False)


class TestConfig(Config):
    TESTING = True
    APP_ENV = "testing"
    SECRET_KEY = "clave-solo-para-pruebas"
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SQLALCHEMY_ENGINE_OPTIONS = {}
    WTF_CSRF_ENABLED = False


def config_por_ambiente(nombre=None):
    """Devuelve la clase de configuración según APP_ENV."""
    nombre = (nombre or os.environ.get("APP_ENV", "development")).lower()
    if nombre in ("production", "prod"):
        if not os.environ.get("SECRET_KEY"):
            raise RuntimeError("En producción debe definir la variable de entorno SECRET_KEY.")
        return ProductionConfig
    if nombre in ("testing", "test", "qa"):
        # QA usa la configuración normal (BD propia vía DATABASE_URL), no la de pytest.
        return Config if nombre == "qa" else TestConfig
    return DevelopmentConfig
