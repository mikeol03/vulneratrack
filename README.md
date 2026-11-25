# VulneraTrack

[![CI/CD](https://github.com/mikeol03/vulneratrack/actions/workflows/ci-cd.yml/badge.svg)](https://github.com/mikeol03/vulneratrack/actions/workflows/ci-cd.yml)
![Versión](https://img.shields.io/badge/versi%C3%B3n-1.0.0-8b6cff)

Sistema web de gestión y mitigación de vulnerabilidades en infraestructura tecnológica.
Proyecto de **Ingeniería de Software — UAEM, FCAeI**.

**Versión actual: 1.0.0** (archivo `VERSION`, etiqueta Git `v1.0.0`) · [Notas de versión](docs/RELEASE_NOTES.md) · [Historial](CHANGELOG.md) · [Despliegue, respaldo y mantenimiento](docs/DESPLIEGUE.md)

Stack: **Python 3.10+ · Flask 3 · SQLAlchemy 2 · SQLite (por defecto) o MySQL 8 · gunicorn/waitress · Docker · GitHub Actions · HTML/CSS/JS sin dependencias externas · ReportLab (PDF)**.

---

## 1. Funcionalidades

| Módulo | Requerimientos | Qué hace |
|---|---|---|
| Inicio de sesión y RBAC | RF-01, RNF-01 | Login con contraseñas hasheadas (werkzeug/scrypt), mensaje genérico de error, bloqueo tras 5 intentos fallidos, sesión de 30 min, protección CSRF, permisos por rol |
| Inventario de activos | RF-02 | Alta, edición, eliminación y búsqueda; valida IP (formato y duplicado) |
| Ingesta de hallazgos | RF-03, RF-04 | Carga masiva CSV/JSON (arrastrar y soltar) y registro manual; severidad CVSS v3 automática; rechaza puntajes fuera de 0.0–10.0 |
| Tickets de remediación | RF-05, RF-06 | Tablero Kanban, transiciones validadas, asignación de técnico, fecha límite / SLA |
| Dashboard | RF-07 | KPIs en tiempo real (abiertas, críticas, MTTR, activos), distribución CVSS, top 5 activos, abiertas vs. cerradas; se refresca cada 30 s |
| Auditoría y reportes | RF-08, RF-09, RNF-04 | Bitácora automática de cada acción, filtros por fecha, exportación CSV, PDF y vista imprimible |
| mikeol03s | RF-01 | Alta/baja de mikeol03s por el Administrador |

### Roles y permisos

| Permiso | Administrador | Analista | Técnico | CISO | Auditor |
|---|:-:|:-:|:-:|:-:|:-:|
| Ver dashboard, activos y tickets | ✔ | ✔ | ✔ | ✔ | ✔ |
| Crear / editar activos | ✔ | ✔ | | | |
| Eliminar activos | ✔ | | | | |
| Registrar hallazgos | ✔ | ✔ | | | |
| Crear tickets, asignar técnico | ✔ | ✔ | | | |
| Cambiar estado de tickets | ✔ | ✔ | solo sus tickets: En Remediación → Mitigada | solo → Riesgo Aceptado | |
| Reportes y bitácora | ✔ | ✔ | | ✔ | ✔ |
| Gestionar mikeol03s | ✔ | | | | |

### Flujo de estados de un ticket

```
Abierta → En Analisis → En Remediacion → Mitigada → Verificada
                     ↘ Riesgo Aceptado          ↘ (reabrir) En Remediacion
```
Reglas: para pasar a *En Remediación* debe haber técnico asignado; *Riesgo Aceptado* requiere justificación y rol Administrador o CISO; *Verificada* solo Analista o Administrador.

---

## 2. Instalación y ejecución

### 2.1 Software requerido

| Software | Versión | Para qué |
|---|---|---|
| Python | 3.10, 3.11, 3.12 o 3.13 (probado en 3.12 y 3.13) | Ejecutar la aplicación |
| pip | incluido con Python | Instalar dependencias |
| Git | 2.x | Descargar el repositorio |
| MySQL | 8.0 / 8.4 (opcional) | Base de datos de producción; si no, SQLite (incluido en Python) |
| Docker Desktop | 24+ (opcional) | Ejecutar en contenedor |

Dependencias de Python (se instalan solas con pip): ver `requirements.txt` (ejecución) y `requirements-dev.txt` (pruebas y lint).

### 2.2 Pasos (SQLite, la opción más rápida)

**Windows (PowerShell o CMD)**
```bat
git clone https://github.com/mikeol03/vulneratrack.git
cd vulneratrack
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python seed.py --reset
python app.py
```

**Linux / macOS**
```bash
git clone https://github.com/mikeol03/vulneratrack.git
cd vulneratrack
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python seed.py --reset
python app.py
```

Abra **http://127.0.0.1:5000** en el navegador. Salud del sistema: **http://127.0.0.1:5000/health**.

`python seed.py --reset` borra y vuelve a crear la base `vulneratrack.db` con datos de prueba. `python seed.py` (sin `--reset`) solo crea las tablas y carga datos si la base está vacía.

### 2.3 Variables de entorno

Copie `.env.example` a `.env` y ajuste. **El archivo `.env` nunca se sube a Git.**

| Variable | Por defecto | Descripción |
|---|---|---|
| `APP_ENV` | `development` | `development`, `qa` o `production` |
| `SECRET_KEY` | aleatoria | Firma de la sesión. **Obligatoria en producción** (`python -c "import secrets; print(secrets.token_hex(32))"`) |
| `DATABASE_URL` | SQLite `vulneratrack.db` | Cadena de conexión; MySQL: `mysql+pymysql://vt_user:PASSWORD@localhost:3306/vulneratrack` |
| `HOST` / `PORT` | `127.0.0.1` / `5000` | Dirección y puerto |
| `FLASK_DEBUG` | `1` en desarrollo | Nunca `1` en producción |
| `SESSION_COOKIE_SECURE` | `0` (`1` en producción) | Cookie solo por HTTPS |
| `SESSION_MINUTES`, `MAX_LOGIN_ATTEMPTS`, `LOCKOUT_MINUTES`, `MAX_UPLOAD_MB` | `30`, `5`, `5`, `2` | Parámetros de seguridad |
| `MOSTRAR_CREDENCIALES_DEMO` | `1` (`0` en producción) | Muestra el mikeol03 demo en el login |

### 2.4 Ejecución en modo producción

```bash
# Linux
APP_ENV=production SECRET_KEY=... gunicorn wsgi:app --bind 0.0.0.0:8000 --workers 1 --threads 4
# Windows
set APP_ENV=production
set SECRET_KEY=...
waitress-serve --port=8000 wsgi:app
# Docker (app + MySQL 8)
docker compose up -d --build
```

### 2.5 mikeol03s de prueba (solo datos de demostración)

| Rol | Correo | Contraseña |
|---|---|---|
| Administrador | admin@vulneratrack.local | Admin123! |
| Analista | analista@vulneratrack.local | Analista123! |
| Técnico (Carlos Cardoso) | tecnico@vulneratrack.local | Tecnico123! |
| Técnico (María López) | tecnico2@vulneratrack.local | Tecnico123! |
| CISO | ciso@vulneratrack.local | Ciso123! |
| Auditor | auditor@vulneratrack.local | Auditor123! |

> Son cuentas ficticias de demostración que crea `seed.py`. En una instalación real cambie estas contraseñas o elimine las cuentas desde el módulo de mikeol03s.

Datos semilla: 8 activos, 12 vulnerabilidades, 14 tickets en todos los estados con su historial de auditoría y 5 eventos de bitácora.

---

## 3. Ejecución con MySQL 8 (opcional)

1. Edite `database/schema_mysql.sql` y reemplace `CAMBIAR_ESTA_PASSWORD` por una contraseña segura (no la suba a Git). Luego cree la base, tablas, índices y el mikeol03 `vt_user`:
   ```bash
   mysql -u root -p < database/schema_mysql.sql
   ```
2. Cargue los datos semilla, con **una** de estas dos opciones:
   - Script SQL: `mysql -u root -p vulneratrack < database/seed_mysql.sql`
   - O desde Python (fechas relativas a hoy, recomendado):
     ```bash
     # Windows:  set DATABASE_URL=mysql+pymysql://root:SU_PASSWORD@localhost:3306/vulneratrack
     export DATABASE_URL="mysql+pymysql://root:SU_PASSWORD@localhost:3306/vulneratrack"
     python seed.py --reset
     ```
3. Arranque la app apuntando a MySQL:
   ```bash
   export DATABASE_URL="mysql+pymysql://vt_user:SU_PASSWORD@localhost:3306/vulneratrack"   # o póngala en .env
   python app.py
   ```

Para regenerar `seed_mysql.sql` después de cambiar `seed.py`: `python database/generar_seed_mysql.py`.

Migraciones para bases existentes: `database/migraciones/` (ver su README).

---

## 4. Pruebas automatizadas

```bash
pip install -r requirements-dev.txt
python -m pytest -v
ruff check . --select E9,F      # análisis estático (igual que en CI)
```
50 casos: CP-01 a CP-41 funcionales y NF-01 a NF-05 no funcionales en `tests/test_casos_prueba.py`, más DEP-01 a DEP-04 de preparación para despliegue en `tests/test_despliegue.py`. Usan una base SQLite en memoria, así que no tocan `vulneratrack.db`.

La guía de pruebas manuales paso a paso está en **`docs/ESCENARIOS_DE_PRUEBA.md`**. Los archivos de ejemplo para la ingesta están en `samples/`:

| Archivo | Uso |
|---|---|
| `hallazgos_validos.csv` | 4 hallazgos correctos |
| `hallazgos_con_errores.csv` | 1 válido + 6 inválidos (CVSS > 10, negativo, texto, activo inexistente, CVE mal formado, título vacío) |
| `hallazgos_limites.csv` | fronteras CVSS 0.0 / 0.1 / 3.9 / 4.0 / 6.9 / 7.0 / 8.9 / 9.0 / 10.0 / 10.1 |
| `hallazgos_decimales.csv` | CVSS 3.95 (más de un decimal) |
| `hallazgos.json` | formato JSON, búsqueda por hostname e IP |
| `archivo_no_soportado.txt` | formato no permitido |

---

## 5. CI/CD, despliegue y operación

- **Pipeline:** `.github/workflows/ci-cd.yml` → lint → pruebas (Py 3.10/3.12) → build Docker + prueba de humo → aprobación → despliegue a Render → Release en etiquetas `v*`.
- **Despliegue:** `render.yaml` (Render), `Dockerfile` y `docker-compose.yml` (servidor Linux / VM).
- **Respaldo:** `python scripts/respaldo.py --conservar 14` · **Restaurar:** `python scripts/restaurar.py backups/<archivo>`.
- **Ambientes, rollback y mantenimiento:** [`docs/DESPLIEGUE.md`](docs/DESPLIEGUE.md).

## 6. Estructura

```
vulneratrack/
├── app.py                 # fábrica Flask, filtros, manejadores de error, /health
├── wsgi.py                # entrada para gunicorn / waitress (producción)
├── config.py              # configuración por variables de entorno (DEV/QA/PROD)
├── VERSION                # versión liberada (1.0.0)
├── .env.example           # plantilla de variables de entorno (sin secretos)
├── models.py              # tablas ORM
├── services.py            # reglas de negocio: CVSS, transiciones, ingesta, bitácora
├── security.py            # login, RBAC, CSRF, bloqueo de intentos
├── seed.py                # creación de BD + datos semilla
├── routes/                # auth, dashboard, activos, hallazgos, tickets, reportes, mikeol03s
├── templates/             # vistas HTML (Jinja2)
├── static/css, static/js  # tema oscuro morado/azul, gráficas SVG
├── database/              # schema_mysql.sql, seed_mysql.sql, migraciones/
├── scripts/               # respaldo.py, restaurar.py
├── samples/               # archivos CSV/JSON de prueba
├── tests/                 # pytest (50 casos)
├── Dockerfile, docker-compose.yml, render.yaml
├── .github/workflows/     # pipeline CI/CD
└── docs/                  # despliegue, notas de versión, escenarios de prueba, evidencias, informes
```

## 7. Nota sobre la base de datos

Además de las cinco tablas de la arquitectura, se agregó `bitacora_eventos` (y la columna `fecha_cierre` en `tickets_remediacion`). `auditoria_tickets` solo guarda los cambios de estado; la bitácora general registra inicios de sesión, altas, ediciones, exportaciones y accesos denegados, que es lo que muestra el Módulo de Auditoría. `fecha_cierre` se usa para calcular el MTTR.
