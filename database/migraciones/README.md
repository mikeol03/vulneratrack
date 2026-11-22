# Migraciones de base de datos

Convención: `V<versión>__<descripcion>.sql` y su reversión `V<versión>__rollback.sql`.
Cada migración registra su versión en la tabla `version_esquema`.

| Archivo | Para qué sirve |
|---|---|
| `../schema_mysql.sql` | Instalación **nueva**: crea la base completa de la v1.0.0 |
| `../seed_mysql.sql` | Datos iniciales de demostración |
| `V1.0.0__bitacora_y_fecha_cierre.sql` | Actualiza una base creada con el diseño original de 5 tablas |
| `V1.0.0__rollback.sql` | Deshace la migración anterior |

Con SQLite, `python seed.py` crea todas las tablas a partir de los modelos (`models.py`).

Procedimiento para una nueva versión:
1. Respaldar: `python scripts/respaldo.py`
2. Aplicar la migración en **QA**, ejecutar pruebas.
3. Aplicar en **Producción** y verificar `/health`.
4. Si algo falla: ejecutar el `rollback` o restaurar el respaldo (`python scripts/restaurar.py ...`).
