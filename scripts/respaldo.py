"""Respaldo de la base de datos de VulneraTrack.

Uso:
    python scripts/respaldo.py                 # crea backups/vulneratrack_AAAAMMDD_HHMMSS.(db|sql)
    python scripts/respaldo.py --conservar 14  # además borra respaldos antiguos (deja los 14 más recientes)

- SQLite: copia consistente con la API de respaldo de sqlite3 (funciona con la app en marcha).
- MySQL : ejecuta mysqldump (debe estar instalado y en el PATH).
La conexión se toma de DATABASE_URL (o de .env), igual que la aplicación.
"""
import argparse
import glob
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

DESTINO = os.path.join(RAIZ, "backups")


def respaldar_sqlite(ruta_bd: str, destino: str) -> str:
    if not os.path.exists(ruta_bd):
        sys.exit(f"No existe la base de datos {ruta_bd}")
    salida = os.path.join(destino, f"vulneratrack_{datetime.now():%Y%m%d_%H%M%S}.db")
    with sqlite3.connect(ruta_bd) as origen, sqlite3.connect(salida) as copia:
        origen.backup(copia)
    return salida


def respaldar_mysql(url, destino: str) -> str:
    if not shutil.which("mysqldump"):
        sys.exit("mysqldump no está instalado o no está en el PATH.")
    salida = os.path.join(destino, f"vulneratrack_{datetime.now():%Y%m%d_%H%M%S}.sql")
    cmd = [
        "mysqldump", "--single-transaction", "--routines", "--triggers",
        "-h", url.host or "localhost", "-P", str(url.port or 3306), "-u", url.username, url.database,
    ]
    entorno = dict(os.environ, MYSQL_PWD=url.password or "")  # evita mostrar la contraseña en la línea de comandos
    with open(salida, "wb") as f:
        subprocess.run(cmd, stdout=f, check=True, env=entorno)
    return salida


def rotar(destino: str, conservar: int) -> None:
    archivos = sorted(glob.glob(os.path.join(destino, "vulneratrack_*")), reverse=True)
    for viejo in archivos[conservar:]:
        os.remove(viejo)
        print(f"  eliminado respaldo antiguo: {os.path.basename(viejo)}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--destino", default=DESTINO)
    ap.add_argument("--conservar", type=int, default=0, help="número de respaldos a conservar (0 = todos)")
    args = ap.parse_args()
    os.makedirs(args.destino, exist_ok=True)

    url = make_url(Config.SQLALCHEMY_DATABASE_URI)
    if url.get_backend_name() == "sqlite":
        salida = respaldar_sqlite(url.database, args.destino)
    elif url.get_backend_name() == "mysql":
        salida = respaldar_mysql(url, args.destino)
    else:
        sys.exit(f"Motor no soportado: {url.get_backend_name()}")
    print(f"Respaldo creado: {salida} ({os.path.getsize(salida):,} bytes)")
    if args.conservar:
        rotar(args.destino, args.conservar)


if __name__ == "__main__":
    main()
