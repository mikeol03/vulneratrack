# VulneraTrack — Versión 1.0.0

**Fecha de liberación:** 22 de noviembre de 2026 · **Etiqueta Git:** `v1.0.0`

Primera versión estable del sistema web de gestión y mitigación de vulnerabilidades.

## Funcionalidades incluidas
- Inicio de sesión seguro con 5 roles (Administrador, Analista, Técnico, CISO, Auditor).
- Inventario de activos (alta, edición, baja y búsqueda) con validación de IP.
- Carga masiva de hallazgos (CSV/JSON) y registro manual con cálculo automático de severidad CVSS v3.
- Tickets de remediación con tablero Kanban, flujo de estados validado, técnico asignado y SLA.
- Dashboard de riesgo en tiempo real (abiertas, críticas, MTTR, top de activos).
- Bitácora de auditoría y reportes en CSV, PDF y vista imprimible.
- Administración de usuarios.

## Correcciones (resultado de la etapa de pruebas)
- Validación de correo sin distinguir mayúsculas ni espacios (BUG-01).
- Rechazo de CVSS con más de un decimal y de valores NaN (BUG-02, BUG-07).
- Validación de fecha límite no anterior a hoy (BUG-03).
- Filtro de reportes incluye el día final (BUG-04).
- Eliminación de usuarios con historial sin error 500 (BUG-05).
- Protección contra redirección abierta en el login (BUG-06).

## Preparación para despliegue
- Configuración separada del código mediante variables de entorno (`.env.example`).
- Servidor de producción WSGI (gunicorn / waitress), contenedor Docker y `docker-compose` con MySQL 8.
- Pipeline CI/CD en GitHub Actions: análisis de código, 50 pruebas automatizadas, build y prueba de humo.
- Endpoint de salud `/health` que reporta versión, ambiente y estado de la base de datos.
- Scripts de respaldo/restauración y migraciones versionadas de la base de datos.

## Requisitos
Python 3.10+ · SQLite (incluido) o MySQL 8 · navegador moderno.

## Problemas conocidos
- En el plan gratuito de Render el disco es efímero: la BD SQLite de demostración se reinicia en cada despliegue.
- El bloqueo por intentos fallidos se guarda en memoria del proceso: se reinicia al reiniciar el servidor (por eso gunicorn corre con 1 proceso y 4 hilos).
