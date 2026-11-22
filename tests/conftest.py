import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import security  # noqa: E402
import seed  # noqa: E402
from app import create_app  # noqa: E402
from config import TestConfig  # noqa: E402
from models import db  # noqa: E402

SAMPLES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "samples")

CREDENCIALES = {u[3] if u[3] != "Tecnico" or "tecnico@" in u[1] else "Tecnico2": (u[1], u[2]) for u in seed.USUARIOS}


@pytest.fixture()
def app():
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()
        seed.cargar()
        security._intentos_fallidos.clear()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


def login(client, rol="Administrador", password=None, email=None):
    e, p = CREDENCIALES[rol]
    return client.post("/login", data={"email": email or e, "password": password or p})


@pytest.fixture()
def admin(client):
    login(client, "Administrador")
    return client


def sample(nombre):
    return os.path.join(SAMPLES, nombre)
