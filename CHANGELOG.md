# Historial de versiones

Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) y
[Versionado Semántico](https://semver.org/lang/es/) (`MAYOR.MENOR.PARCHE`).

## [1.0.0] — 2026-11-22

Primera versión estable para despliegue. Ver `docs/RELEASE_NOTES.md`.

### Agregado
- Inicio de sesión con RBAC (5 roles), bloqueo tras 5 intentos, sesión de 30 min y CSRF (RF-01, RNF-01).
- Inventario de activos con validación de IP (RF-02).
- Ingesta de hallazgos CSV/JSON y registro manual con severidad CVSS v3 automática (RF-03, RF-04).
- Tickets de remediación: tablero Kanban, transiciones validadas, técnico, fecha límite/SLA (RF-05, RF-06).
- Dashboard de riesgo con KPIs y gráficas (RF-07).
- Bitácora de auditoría y reportes CSV/PDF/imprimible (RF-08, RF-09, RNF-04).
- Gestión de usuarios (Administrador).
- **Despliegue:** configuración por variables de entorno (`.env.example`), `wsgi.py` (gunicorn/waitress),
  `Dockerfile`, `docker-compose.yml` (app + MySQL), `render.yaml`, endpoint `/health`.
- **CI/CD:** GitHub Actions (`.github/workflows/ci-cd.yml`): lint, 50 pruebas, build Docker,
  prueba de humo, despliegue con aprobación y GitHub Release por etiqueta.
- **Operación:** `scripts/respaldo.py` y `scripts/restaurar.py`; migraciones en `database/migraciones/`.
- Versión visible en la interfaz y en `/health` (archivo `VERSION`).

### Corregido
- BUG-01 Login distinguía mayúsculas/espacios en el correo.
- BUG-02 CVSS con más de un decimal se redondeaba en silencio.
- BUG-03 Se permitía fecha límite en el pasado.
- BUG-04 El filtro de reportes excluía el día «Hasta».
- BUG-05 Error 500 al eliminar usuario con historial.
- BUG-06 Redirección abierta en el parámetro `next`.
- BUG-07 CVSS «NaN» provocaba error 500.

### Seguridad
- Se eliminó la clave `SECRET_KEY` y la contraseña de MySQL escritas en el código; ahora se leen del entorno.
- Producción exige `SECRET_KEY`, desactiva `debug` y usa cookies `Secure`.
