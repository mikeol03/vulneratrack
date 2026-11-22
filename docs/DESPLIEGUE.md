# VulneraTrack — Implementación, despliegue y mantenimiento (v1.0.0)

## 1. Ambientes

```
 DEV (desarrollo)  ──push──▶  QA / TEST  ──aprobación──▶  PROD (producción)
 laptop del equipo           GitHub Actions + Docker      Render (nube) / servidor Linux
 SQLite, debug ON            BD nueva por ejecución       gunicorn, debug OFF, HTTPS
```

| Ambiente | Dónde corre | Base de datos | Configuración | Propósito |
|---|---|---|---|---|
| **DEV** | Computadora de cada integrante (Windows) | SQLite `vulneratrack.db` con datos demo | `.env` con `APP_ENV=development`, `FLASK_DEBUG=1` | Programar y probar cambios rápidamente |
| **QA / TEST** | GitHub Actions (Ubuntu) y contenedor Docker | SQLite en memoria (pytest) y BD nueva en el contenedor | `APP_ENV=testing` / `production` con claves de prueba | Verificar automáticamente cada cambio: lint, 50 pruebas, build y prueba de humo |
| **PROD** | Render (servicio web) o servidor Linux con Docker | SQLite (demo) o MySQL 8 | Variables de entorno de la plataforma, `APP_ENV=production` | Uso real por los usuarios finales |

## 2. Configuración separada del código

Nada sensible está escrito en el código. Todo se lee de variables de entorno (`config.py`):

| Variable | Ejemplo | ¿Secreta? |
|---|---|---|
| `APP_ENV` | `production` | No |
| `SECRET_KEY` | (generada) | **Sí** |
| `DATABASE_URL` | `mysql+pymysql://vt_user:****@host:3306/vulneratrack` | **Sí** (contiene usuario y contraseña) |
| `HOST`, `PORT` | `0.0.0.0`, `8000` | No |
| `FLASK_DEBUG` | `0` | No |
| `SESSION_COOKIE_SECURE` | `1` | No |
| `MAX_LOGIN_ATTEMPTS`, `LOCKOUT_MINUTES`, `SESSION_MINUTES`, `MAX_UPLOAD_MB` | `5`, `5`, `30`, `2` | No |
| `MYSQL_ROOT_PASSWORD`, `MYSQL_PASSWORD` (docker-compose) | — | **Sí** |
| `RENDER_DEPLOY_HOOK` (secreto de GitHub Actions) | URL privada | **Sí** |

- Plantilla versionada: `.env.example` (valores ficticios).
- Archivo real: `.env` → excluido por `.gitignore`.
- En la nube los secretos se capturan en el panel de la plataforma (Render → *Environment*) y en GitHub → *Settings → Secrets and variables → Actions*.

## 3. Flujo CI/CD

```
Desarrollador ─▶ git commit ─▶ git push ─▶ GitHub ─▶ [1] Lint ─▶ [2] Pruebas ─▶ [3] Build Docker
                                                                                  + prueba de humo
                                                                                  + artefacto .zip
                                                       ─▶ [4] Aprobación (environment production)
                                                       ─▶ [5] Despliegue (Deploy Hook Render) ─▶ verificación /health
                         git tag v1.0.0 ─▶ [6] GitHub Release con notas y paquete
```

| Actividad | Automatizada | Herramienta |
|---|---|---|
| Instalación de dependencias | Sí | `pip install -r requirements-dev.txt` |
| Análisis de código | Sí | `ruff` |
| Ejecución de pruebas | Sí | `pytest` (50 casos, Python 3.10 y 3.12) |
| Compilación / build | Sí | `docker build` |
| Prueba de humo | Sí | contenedor + `curl /health` |
| Generación de artefactos | Sí | `git archive` → `vulneratrack-1.0.0.zip`, reporte JUnit |
| Aprobación | Manual | *Required reviewers* del environment `production` |
| Despliegue | Sí | Deploy Hook de Render |
| Publicación de versión | Sí | GitHub Release al crear la etiqueta `v*.*.*` |

Archivo: `.github/workflows/ci-cd.yml`.

## 4. Despliegue

### Opción A — Render (nube, recomendado para la demostración)
1. Subir el repositorio a GitHub.
2. Render → **New → Blueprint** → seleccionar el repositorio (lee `render.yaml`).
3. Esperar el build; Render genera `SECRET_KEY` y ejecuta `python seed.py && gunicorn wsgi:app ...`.
4. Abrir `https://<servicio>.onrender.com/health` y comprobar `"version": "1.0.0"`.
5. (CI/CD) Render → *Settings → Deploy Hook* → copiar la URL → GitHub → secreto `RENDER_DEPLOY_HOOK`.

### Opción B — Servidor Linux / máquina virtual con Docker
```bash
git clone https://github.com/USUARIO/vulneratrack.git && cd vulneratrack
git checkout v1.0.0
cp .env.example .env          # editar SECRET_KEY, MYSQL_ROOT_PASSWORD, MYSQL_PASSWORD
docker compose up -d --build
curl http://localhost:8000/health
```

### Opción C — Servidor Linux sin Docker
```bash
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
export APP_ENV=production SECRET_KEY=$(python -c "import secrets;print(secrets.token_hex(32))")
python seed.py
gunicorn wsgi:app --bind 0.0.0.0:8000 --workers 1 --threads 4
```

## 5. Respaldo y recuperación

| Qué | Cómo | Frecuencia | Retención |
|---|---|---|---|
| Base de datos | `python scripts/respaldo.py --conservar 14` (SQLite: API de respaldo; MySQL: `mysqldump`) | Diario + antes de cada despliegue | 14 diarios + 1 por versión |
| Archivos cargados por usuarios | La app procesa los CSV/JSON en memoria y guarda los datos en la BD; no hay archivos en disco. Si en el futuro se guardan, respaldar la carpeta con la misma rutina | — | — |
| Configuración | `.env` / variables de la plataforma guardadas en un gestor de contraseñas del equipo (no en Git). `render.yaml`, `docker-compose.yml` y `.env.example` están en Git | Cada cambio | Historial de Git |
| Código | Repositorio GitHub + etiquetas de versión (`v1.0.0`) + GitHub Release | Cada commit | Permanente |

Regla 3-2-1: 3 copias, 2 medios distintos, 1 fuera del servidor (p. ej. Google Drive del equipo).

**Restaurar:** detener la app → `python scripts/restaurar.py backups/<archivo>` → iniciar → verificar `/health` y login.

## 6. Rollback (¿qué hacemos si la nueva versión falla?)

1. **Detectar:** `/health` no responde, la prueba de humo falla o los usuarios reportan errores críticos.
2. **Decidir (≤ 15 min):** si no hay corrección inmediata, se regresa a la versión anterior.
3. **Regresar el código:**
   - Render: *Events* → despliegue anterior → **Rollback**.
   - Docker: `git checkout v<anterior> && docker compose up -d --build`.
   - Git: `git revert <commit>` y push (vuelve a pasar por CI/CD).
4. **Regresar la BD (si hubo migración):** ejecutar `database/migraciones/V<x>__rollback.sql` o restaurar el respaldo tomado antes del despliegue.
5. **Verificar:** `/health` muestra la versión anterior, login y dashboard funcionan.
6. **Documentar:** registrar el incidente en un *issue* de GitHub, corregir en DEV y volver a liberar como `v1.0.1`.

## 7. Mantenimiento

| Tipo | Ejemplo en VulneraTrack |
|---|---|
| **Correctivo** | El contador de intentos fallidos de login se pierde al reiniciar el servidor; guardarlo en la base de datos y liberarlo como parche `v1.0.1` (como ya se hizo con BUG-01…BUG-07). |
| **Adaptativo** | Migrar de SQLite a MySQL 8.4 / PostgreSQL en producción, o actualizar a Python 3.13 y Flask 4 cuando el proveedor deje de soportar las versiones actuales. |
| **Perfectivo** | Agregar notificaciones por correo cuando un ticket crítico esté por vencer su SLA, o importar directamente reportes XML de Nessus/OpenVAS. |
| **Preventivo** | Revisar mensualmente dependencias vulnerables (`pip-audit` / Dependabot), reemplazar `datetime.utcnow()` (obsoleto en Python 3.12) y probar la restauración de respaldos cada mes. |

Versionado: `MAYOR.MENOR.PARCHE` — correcciones → PARCHE, funciones nuevas compatibles → MENOR, cambios incompatibles → MAYOR.
