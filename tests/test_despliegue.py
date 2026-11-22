"""Pruebas de preparación para despliegue (Tarea 8)."""
import os

import pytest

import config


def test_DEP01_health_reporta_version_y_bd(client):
    r = client.get("/health")
    assert r.status_code == 200
    datos = r.get_json()
    assert datos["status"] == "ok"
    assert datos["base_datos"] == "ok"
    assert datos["version"] == config.APP_VERSION == "1.0.0"


def test_DEP02_produccion_exige_secret_key(monkeypatch):
    monkeypatch.delenv("SECRET_KEY", raising=False)
    with pytest.raises(RuntimeError):
        config.config_por_ambiente("production")


def test_DEP03_produccion_desactiva_debug(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "x" * 32)
    clase = config.config_por_ambiente("production")
    assert clase.DEBUG is False
    assert clase.SESSION_COOKIE_SECURE is True


def test_DEP04_no_hay_secretos_en_el_codigo():
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    prohibidos = ["cambie-esta-clave-en-produccion", "IDENTIFIED BY 'vt_pass'"]
    for carpeta, _, archivos in os.walk(raiz):
        if any(p in carpeta for p in (".git", "venv", "__pycache__", "docs")):
            continue
        for nombre in archivos:
            if nombre.endswith((".py", ".sql", ".yml", ".yaml", ".toml")) and nombre != "test_despliegue.py":
                texto = open(os.path.join(carpeta, nombre), encoding="utf-8", errors="ignore").read()
                for p in prohibidos:
                    assert p not in texto, f"{p!r} encontrado en {nombre}"
