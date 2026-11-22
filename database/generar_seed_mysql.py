"""Genera database/seed_mysql.sql a partir de los datos semilla de seed.py.

Uso: python database/generar_seed_mysql.py
(Crea una BD SQLite temporal en memoria, carga la semilla y la vuelca como INSERTs para MySQL.)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import inspect  # noqa: E402

from app import create_app  # noqa: E402
from config import TestConfig  # noqa: E402
from models import db  # noqa: E402
import seed  # noqa: E402

TABLAS = ["usuarios", "activos", "vulnerabilidades", "tickets_remediacion", "auditoria_tickets", "bitacora_eventos"]


def literal(v):
    if v is None:
        return "NULL"
    if isinstance(v, (int, float)):
        return str(v)
    return "'" + str(v).replace("\\", "\\\\").replace("'", "''") + "'"


def main():
    app = create_app(TestConfig)
    salida = os.path.join(os.path.dirname(os.path.abspath(__file__)), "seed_mysql.sql")
    with app.app_context():
        db.create_all()
        seed.cargar()
        lineas = [
            "-- VulneraTrack — datos semilla para MySQL (generado por generar_seed_mysql.py)",
            "-- Contraseñas (hash werkzeug/scrypt): ver README. Ej.: admin@vulneratrack.local / Admin123!",
            "USE vulneratrack;",
            "SET FOREIGN_KEY_CHECKS = 0;",
        ]
        for t in TABLAS:
            lineas.append(f"TRUNCATE TABLE {t};")
        lineas.append("SET FOREIGN_KEY_CHECKS = 1;\n")
        insp = inspect(db.engine)
        with db.engine.connect() as con:
            for t in TABLAS:
                cols = [c["name"] for c in insp.get_columns(t)]
                filas = con.exec_driver_sql(f"SELECT {', '.join(cols)} FROM {t}").fetchall()
                lineas.append(f"-- {t} ({len(filas)} filas)")
                for f in filas:
                    lineas.append(f"INSERT INTO {t} ({', '.join(cols)}) VALUES ({', '.join(literal(v) for v in f)});")
                lineas.append("")
    with open(salida, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lineas))
    print("Generado:", salida)


if __name__ == "__main__":
    main()
