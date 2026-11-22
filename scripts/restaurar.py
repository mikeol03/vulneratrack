"""Restauración de un respaldo de VulneraTrack.

Uso:
    python scripts/restaurar.py backups/vulneratrack_20261122_180000.db
    python scripts/restaurar.py backups/vulneratrack_20261122_180000.sql

Detenga la aplicación antes de restaurar. Antes de sobrescribir, el script guarda una copia
de seguridad del estado actual (sufijo _antes_de_restaurar) por si necesita deshacer.
"""
import os
import shutil
import sqlite3
import subprocess
import sys
from datetime import datetime

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

from sqlalchemy.engine import make_url  # noqa: E402

from config import Config  # noqa: E402


def main():
    if len(sys.argv) != 2 or not os.path.isfile(sys.argv[1]):
        sys.exit(__doc__)
    archivo = sys.argv[1]
    url = make_url(Config.SQLALCHEMY_DATABASE_URI)
    marca = f"{datetime.now():%Y%m%d_%H%M%S}"

    if url.get_backend_name() == "sqlite":
        ruta = url.database
        if os.path.exists(ruta):
            copia = f"{ruta}.{marca}_antes_de_restaurar"
            shutil.copy2(ruta, copia)
            print(f"Copia del estado actual: {copia}")
        with sqlite3.connect(archivo) as origen, sqlite3.connect(ruta) as destino:
            origen.backup(destino)
    elif url.get_backend_name() == "mysql":
        entorno = dict(os.environ, MYSQL_PWD=url.password or "")
        base = ["-h", url.host or "localhost", "-P", str(url.port or 3306), "-u", url.username]
        os.makedirs(os.path.join(RAIZ, "backups"), exist_ok=True)
        with open(os.path.join(RAIZ, "backups", f"vulneratrack_{marca}_antes_de_restaurar.sql"), "wb") as f:
            subprocess.run(["mysqldump", "--single-transaction", *base, url.database], stdout=f, check=True, env=entorno)
        with open(archivo, "rb") as f:
            subprocess.run(["mysql", *base, url.database], stdin=f, check=True, env=entorno)
    else:
        sys.exit(f"Motor no soportado: {url.get_backend_name()}")
    print(f"Base de datos restaurada desde {archivo}. Inicie la aplicación y verifique /health.")


if __name__ == "__main__":
    main()
