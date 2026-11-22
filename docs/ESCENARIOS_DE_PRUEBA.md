# VulneraTrack — Escenarios de prueba

Guía para ejecutar manualmente los casos de prueba. Todos están automatizados en `tests/test_casos_prueba.py` (`python -m pytest -v`).

**Antes de cada ronda:** `python seed.py --reset` y `python app.py`; abrir http://127.0.0.1:5000.

Usuarios: admin@vulneratrack.local / Admin123! · analista@vulneratrack.local / Analista123! · tecnico@vulneratrack.local / Tecnico123! · tecnico2@vulneratrack.local / Tecnico123! · ciso@vulneratrack.local / Ciso123! · auditor@vulneratrack.local / Auditor123!

## Funcionalidades y requerimientos

| ID | Funcionalidad | Requerimientos |
|---|---|---|
| F1 | Inicio de sesión | RF-01, RNF-01 |
| F2 | Inventario de activos | RF-02 |
| F3 | Ingesta de hallazgos y cálculo CVSS | RF-03, RF-04 |
| F4 | Ciclo de vida y asignación de tickets | RF-05, RF-06 |
| F5 | Dashboard de riesgo | RF-07 |
| F6 | Auditoría y reportes | RF-08, RF-09, RNF-04 |
| F7 | Gestión de usuarios | RF-01 |

## F1. Inicio de sesión (RF-01, RNF-01)

### CP-01 — Inicio de sesión con credenciales válidas

| Campo | Valor |
|---|---|
| Requerimiento | RF-01 |
| Tipo de escenario | Datos correctos |
| Precondiciones | Sin sesión iniciada; BD recién cargada con python seed.py --reset |
| Datos de entrada | Correo: admin@vulneratrack.local · Contraseña: Admin123! |
| Pasos | 1. Abrir http://127.0.0.1:5000/login<br>2. Capturar correo y contraseña<br>3. Pulsar «Iniciar Sesión» |
| Resultado esperado | Redirige al Dashboard General de Riesgo y se registra el evento «Inició sesión» en la bitácora. |
| Cómo verificar | Reportes → la primera fila es «Inició sesión» del usuario admin. |
| Resultado obtenido (1a ejecución) | Se mostró el Dashboard con los KPIs; la bitácora registró «Inició sesión». |
| Estado | **Aprobada** |

### CP-02 — Contraseña incorrecta

| Campo | Valor |
|---|---|
| Requerimiento | RF-01 / RNF-01 |
| Tipo de escenario | Datos incorrectos |
| Precondiciones | Sin sesión iniciada; BD recién cargada con python seed.py --reset |
| Datos de entrada | Correo: admin@vulneratrack.local · Contraseña: incorrecta |
| Pasos | 1. Abrir /login<br>2. Capturar el correo válido y una contraseña errónea<br>3. Pulsar «Iniciar Sesión» |
| Resultado esperado | Mensaje genérico «Usuario o contraseña inválidos.» (no revela cuál dato falló) y no se crea sesión. |
| Cómo verificar | Intentar abrir /dashboard: redirige al login. |
| Resultado obtenido (1a ejecución) | Se mostró «Usuario o contraseña inválidos.» y permaneció en el login (HTTP 401). |
| Estado | **Aprobada** |

### CP-03 — Campos obligatorios vacíos

| Campo | Valor |
|---|---|
| Requerimiento | RF-01 |
| Tipo de escenario | Datos incorrectos |
| Precondiciones | Sin sesión iniciada; BD recién cargada con python seed.py --reset |
| Datos de entrada | Correo y contraseña vacíos |
| Pasos | 1. Abrir /login<br>2. Dejar ambos campos vacíos<br>3. Pulsar «Iniciar Sesión» |
| Resultado esperado | Mensaje «Ingrese su correo electrónico y contraseña.» |
| Cómo verificar | Mensaje visible en rojo sobre el formulario. |
| Resultado obtenido (1a ejecución) | Se mostró el mensaje indicado (HTTP 400). |
| Estado | **Aprobada** |

### CP-04 — Correo con mayúsculas y espacios

| Campo | Valor |
|---|---|
| Requerimiento | RF-01 |
| Tipo de escenario | Condición especial |
| Precondiciones | Sin sesión iniciada; BD recién cargada con python seed.py --reset |
| Datos de entrada | Correo: «  ADMIN@VulneraTrack.LOCAL » · Contraseña: Admin123! |
| Pasos | 1. Abrir /login<br>2. Capturar el correo en mayúsculas (con espacios al inicio/fin) y la contraseña correcta<br>3. Pulsar «Iniciar Sesión» |
| Resultado esperado | Inicia sesión: el correo no distingue mayúsculas ni espacios accidentales. |
| Cómo verificar | Debe llegar al Dashboard. |
| Resultado obtenido (1a ejecución) | Se rechazó con «Usuario o contraseña inválidos.» aunque la contraseña era correcta. |
| Estado | **Fallida** |
| Resultado tras corrección (BUG-01) | Inicia sesión y redirige al Dashboard. |
| Estado tras corrección | **Aprobada** |

### CP-05 — Bloqueo tras 5 intentos fallidos

| Campo | Valor |
|---|---|
| Requerimiento | RNF-01 |
| Tipo de escenario | Límite |
| Precondiciones | Sin sesión iniciada; BD recién cargada con python seed.py --reset |
| Datos de entrada | analista@vulneratrack.local con contraseña «mala» ×5, luego Analista123! |
| Pasos | 1. Intentar 5 veces con contraseña errónea<br>2. Intentar una 6a vez con la contraseña correcta |
| Resultado esperado | La 6a vez se rechaza con «Cuenta bloqueada temporalmente…» (5 minutos). |
| Cómo verificar | Esperar 5 minutos o reiniciar el servidor para desbloquear. |
| Resultado obtenido (1a ejecución) | Se mostró el mensaje de bloqueo (HTTP 429). |
| Estado | **Aprobada** |


## F2. Inventario de activos (RF-02)

### CP-06 — Alta de activo con datos válidos

| Campo | Valor |
|---|---|
| Requerimiento | RF-02 |
| Tipo de escenario | Datos correctos |
| Precondiciones | Usuario autenticado como Administrador (admin@vulneratrack.local) y BD recién cargada con python seed.py --reset |
| Datos de entrada | Hostname: srv-dev-01 · IP: 192.168.1.80 · SO: Rocky Linux 9 · Criticidad: Media |
| Pasos | 1. Activos → «Registrar Nuevo Activo»<br>2. Capturar los datos<br>3. Pulsar «Guardar» |
| Resultado esperado | Mensaje «Activo A009 registrado correctamente.» y aparece en la tabla. |
| Cómo verificar | Tabla de activos y Reportes. |
| Resultado obtenido (1a ejecución) | Se registró como A009 y apareció en la tabla; bitácora: «Registró activo». |
| Estado | **Aprobada** |

### CP-07 — Alta con IP duplicada

| Campo | Valor |
|---|---|
| Requerimiento | RF-02 |
| Tipo de escenario | Registro duplicado |
| Precondiciones | Usuario autenticado como Administrador (admin@vulneratrack.local) y BD recién cargada con python seed.py --reset |
| Datos de entrada | Hostname: srv-clon · IP: 192.168.1.10 (ya usada por srv-db-01) |
| Pasos | 1. Activos → «Registrar Nuevo Activo»<br>2. Capturar la IP existente<br>3. Pulsar «Guardar» |
| Resultado esperado | Se rechaza: «La dirección IP 192.168.1.10 ya está registrada para el activo A001 (srv-db-01).» |
| Cómo verificar | La tabla sigue con un solo activo con esa IP. |
| Resultado obtenido (1a ejecución) | Se mostró el mensaje y no se creó el activo. |
| Estado | **Aprobada** |

### CP-08 — IP con formato inválido

| Campo | Valor |
|---|---|
| Requerimiento | RF-02 |
| Tipo de escenario | Datos incorrectos |
| Precondiciones | Usuario autenticado como Administrador (admin@vulneratrack.local) y BD recién cargada con python seed.py --reset |
| Datos de entrada | IP: 192.168.1.300 |
| Pasos | 1. Registrar activo con la IP indicada |
| Resultado esperado | «La dirección IP '192.168.1.300' no tiene un formato válido.» |
| Cómo verificar | No se agrega fila. |
| Resultado obtenido (1a ejecución) | Se mostró el mensaje de formato inválido. |
| Estado | **Aprobada** |

### CP-09 — Hostname de longitud máxima

| Campo | Valor |
|---|---|
| Requerimiento | RF-02 |
| Tipo de escenario | Límite |
| Precondiciones | Usuario autenticado como Administrador (admin@vulneratrack.local) y BD recién cargada con python seed.py --reset |
| Datos de entrada | Hostname de 100 caracteres y luego de 101 caracteres |
| Pasos | 1. Registrar activo con hostname de 100 «h»<br>2. Registrar otro con 101 «h» y otra IP |
| Resultado esperado | 100 caracteres se acepta; 101 se rechaza con «no puede exceder 100 caracteres». |
| Cómo verificar | Tabla de activos. |
| Resultado obtenido (1a ejecución) | 100 aceptado; 101 rechazado con el mensaje indicado. |
| Estado | **Aprobada** |

### CP-10 — Búsqueda sin resultados

| Campo | Valor |
|---|---|
| Requerimiento | RF-02 |
| Tipo de escenario | Condición especial |
| Precondiciones | Usuario autenticado como Administrador (admin@vulneratrack.local) y BD recién cargada con python seed.py --reset |
| Datos de entrada | Texto de búsqueda: no-existe-xyz |
| Pasos | 1. Activos → escribir el texto en el buscador<br>2. Pulsar «Buscar» |
| Resultado esperado | Mensaje «No se encontraron activos que coincidan con “no-existe-xyz”.» |
| Cómo verificar | Contador «0 activo(s)». |
| Resultado obtenido (1a ejecución) | Se mostró el mensaje y 0 activos. |
| Estado | **Aprobada** |

### CP-11 — Técnico intenta crear/eliminar activos

| Campo | Valor |
|---|---|
| Requerimiento | RF-01 / RF-02 |
| Tipo de escenario | Usuario sin permisos |
| Precondiciones | Sesión como Técnico (tecnico@vulneratrack.local) |
| Datos de entrada | POST /activos/nuevo y POST /activos/4/eliminar |
| Pasos | 1. Iniciar sesión como Técnico<br>2. Verificar que no aparecen los botones de alta/edición<br>3. Abrir manualmente /activos/nuevo |
| Resultado esperado | Error 403 «No tiene permisos…»; el intento queda en bitácora como «Acceso denegado». |
| Cómo verificar | Reportes (como admin) → «Acceso denegado». |
| Resultado obtenido (1a ejecución) | HTTP 403 en ambas operaciones; el activo A004 no se eliminó. |
| Estado | **Aprobada** |

### CP-12 — Eliminar activo con tickets asociados

| Campo | Valor |
|---|---|
| Requerimiento | RF-02 |
| Tipo de escenario | Condición especial |
| Precondiciones | Usuario autenticado como Administrador (admin@vulneratrack.local) y BD recién cargada con python seed.py --reset |
| Datos de entrada | Activo A001 srv-db-01 (tiene tickets) |
| Pasos | 1. Activos → «Eliminar» en A001<br>2. Confirmar |
| Resultado esperado | Se impide: «No se puede eliminar A001: tiene N ticket(s)…» |
| Cómo verificar | A001 sigue en la tabla. |
| Resultado obtenido (1a ejecución) | Se mostró el mensaje y el activo permaneció. |
| Estado | **Aprobada** |

### CP-13 — Editar activo conservando su IP

| Campo | Valor |
|---|---|
| Requerimiento | RF-02 |
| Tipo de escenario | Datos correctos |
| Precondiciones | Usuario autenticado como Administrador (admin@vulneratrack.local) y BD recién cargada con python seed.py --reset |
| Datos de entrada | A002: SO → Windows Server 2022 (misma IP) |
| Pasos | 1. Activos → «Editar» en A002<br>2. Cambiar el SO<br>3. Guardar |
| Resultado esperado | Se actualiza sin marcar la IP como duplicada. |
| Cómo verificar | Tabla de activos. |
| Resultado obtenido (1a ejecución) | Actualizado correctamente. |
| Estado | **Aprobada** |


## F3. Ingesta de hallazgos y cálculo CVSS (RF-03, RF-04)

### CP-14 — Carga masiva CSV válida

| Campo | Valor |
|---|---|
| Requerimiento | RF-03 / RF-04 |
| Tipo de escenario | Datos correctos |
| Precondiciones | Usuario autenticado como Analista (analista@vulneratrack.local) y BD recién cargada |
| Datos de entrada | samples/hallazgos_validos.csv (4 filas) |
| Pasos | 1. Hallazgos → «Carga Masiva CSV/JSON»<br>2. Arrastrar o seleccionar el archivo<br>3. Pulsar «Procesar Archivo» |
| Resultado esperado | «4 de 4 hallazgos registrados, 0 rechazados»; CVE-2026-1111 (9.1) queda como Crítica; se crean 4 tickets Abierta. |
| Cómo verificar | Tablero de tickets y Dashboard. |
| Resultado obtenido (1a ejecución) | 4 registrados; severidades correctas; 4 tickets nuevos en la columna Abierta. |
| Estado | **Aprobada** |

### CP-15 — CSV con filas inválidas

| Campo | Valor |
|---|---|
| Requerimiento | RF-03 / RF-04 |
| Tipo de escenario | Datos incorrectos |
| Precondiciones | Usuario autenticado como Analista (analista@vulneratrack.local) y BD recién cargada |
| Datos de entrada | samples/hallazgos_con_errores.csv (1 válida + 6 inválidas) |
| Pasos | 1. Procesar el archivo como en CP-14 |
| Resultado esperado | «1 de 7 registrados, 6 rechazados» con el motivo por fila: CVSS 11.5 y -1 fuera de rango, «alto» no numérico, activo inexistente, CVE mal formado, título vacío. |
| Cómo verificar | Tabla «Motivo del rechazo». |
| Resultado obtenido (1a ejecución) | 1 registrado y 6 rechazados con el motivo correcto en cada fila. |
| Estado | **Aprobada** |

### CP-16 — Fronteras de severidad CVSS v3

| Campo | Valor |
|---|---|
| Requerimiento | RF-04 |
| Tipo de escenario | Límite |
| Precondiciones | Usuario autenticado como Analista (analista@vulneratrack.local) y BD recién cargada |
| Datos de entrada | samples/hallazgos_limites.csv: 0.0, 0.1, 3.9, 4.0, 6.9, 7.0, 8.9, 9.0, 10.0, 10.1 |
| Pasos | 1. Procesar el archivo<br>2. Revisar la tabla de vulnerabilidades recientes |
| Resultado esperado | 0.0 Ninguna · 0.1 y 3.9 Baja · 4.0 y 6.9 Media · 7.0 y 8.9 Alta · 9.0 y 10.0 Crítica · 10.1 rechazado. |
| Cómo verificar | Columna Severidad. |
| Resultado obtenido (1a ejecución) | 9 registrados con la severidad esperada; 10.1 rechazado. |
| Estado | **Aprobada** |

### CP-17 — Registro manual válido

| Campo | Valor |
|---|---|
| Requerimiento | RF-03 / RF-04 |
| Tipo de escenario | Datos correctos |
| Precondiciones | Usuario autenticado como Analista (analista@vulneratrack.local) y BD recién cargada |
| Datos de entrada | CVE-2026-7777 · CVSS 7.0 · activo srv-web-01 |
| Pasos | 1. Hallazgos → «Registro Manual»<br>2. Capturar datos<br>3. «Registrar hallazgo» |
| Resultado esperado | «…CVSS 7.0 → severidad Alta. Se creó el Ticket #N.» |
| Cómo verificar | Tablero de tickets. |
| Resultado obtenido (1a ejecución) | Registrado como Alta con ticket en Abierta. |
| Estado | **Aprobada** |

### CP-18 — Registro manual con CVSS 11

| Campo | Valor |
|---|---|
| Requerimiento | RF-04 |
| Tipo de escenario | Datos incorrectos |
| Precondiciones | Usuario autenticado como Analista (analista@vulneratrack.local) y BD recién cargada |
| Datos de entrada | CVE-2026-7778 · CVSS 11 |
| Pasos | 1. Registro Manual con CVSS 11<br>2. Enviar |
| Resultado esperado | «El puntaje CVSS 11 está fuera del rango permitido (0.0 a 10.0).» |
| Cómo verificar | No aparece en vulnerabilidades recientes. |
| Resultado obtenido (1a ejecución) | Rechazado con el mensaje indicado. |
| Estado | **Aprobada** |

### CP-19 — CVSS con más de un decimal

| Campo | Valor |
|---|---|
| Requerimiento | RF-04 |
| Tipo de escenario | Condición especial |
| Precondiciones | Usuario autenticado como Analista (analista@vulneratrack.local) y BD recién cargada |
| Datos de entrada | samples/hallazgos_decimales.csv: CVE-2026-7779 con CVSS 3.95 |
| Pasos | 1. Procesar el archivo en Carga Masiva |
| Resultado esperado | Se rechaza: CVSS v3 se expresa con un decimal. |
| Cómo verificar | Resultado de la carga. |
| Resultado obtenido (1a ejecución) | Se aceptó; se guardó como 4.0 (redondeo silencioso) con severidad Media, aunque 3.95 no es un puntaje CVSS válido. |
| Estado | **Fallida** |
| Resultado tras corrección (BUG-02) | Rechazado: «El puntaje CVSS 3.95 debe tener como máximo un decimal (CVSS v3, ej. 7.5).» |
| Estado tras corrección | **Aprobada** |

### CP-20 — Archivo con formato no soportado

| Campo | Valor |
|---|---|
| Requerimiento | RF-03 |
| Tipo de escenario | Datos incorrectos |
| Precondiciones | Usuario autenticado como Analista (analista@vulneratrack.local) y BD recién cargada |
| Datos de entrada | samples/archivo_no_soportado.txt |
| Pasos | 1. Procesar el archivo .txt |
| Resultado esperado | «Formato no soportado. Solo se aceptan archivos .csv o .json.» |
| Cómo verificar | Mensaje rojo. |
| Resultado obtenido (1a ejecución) | Rechazado con el mensaje. |
| Estado | **Aprobada** |

### CP-21 — Carga JSON

| Campo | Valor |
|---|---|
| Requerimiento | RF-03 |
| Tipo de escenario | Datos correctos |
| Precondiciones | Usuario autenticado como Analista (analista@vulneratrack.local) y BD recién cargada |
| Datos de entrada | samples/hallazgos.json (2 válidos —uno por hostname— y 1 con CVSS 15) |
| Pasos | 1. Procesar el archivo |
| Resultado esperado | «2 de 3 registrados, 1 rechazado». |
| Cómo verificar | Resultado de la carga. |
| Resultado obtenido (1a ejecución) | 2 registrados, 1 rechazado. |
| Estado | **Aprobada** |

### CP-22 — Hallazgo duplicado

| Campo | Valor |
|---|---|
| Requerimiento | RF-03 |
| Tipo de escenario | Registro duplicado |
| Precondiciones | Usuario autenticado como Analista (analista@vulneratrack.local) y BD recién cargada |
| Datos de entrada | samples/hallazgos_validos.csv cargado dos veces |
| Pasos | 1. Procesar el archivo<br>2. Procesarlo de nuevo |
| Resultado esperado | 2a carga: «0 de 4 registrados, 4 rechazados» (ya existe ticket activo). |
| Cómo verificar | No se duplican tarjetas. |
| Resultado obtenido (1a ejecución) | Los 4 rechazados por ticket activo existente. |
| Estado | **Aprobada** |

### CP-41 — CVSS con valor especial «NaN»

| Campo | Valor |
|---|---|
| Requerimiento | RF-04 |
| Tipo de escenario | Condición especial |
| Precondiciones | Usuario autenticado como Analista (analista@vulneratrack.local) y BD recién cargada |
| Datos de entrada | CSV con puntaje_cvss = NaN |
| Pasos | 1. Crear un CSV con una fila cuyo CVSS sea NaN<br>2. Procesarlo |
| Resultado esperado | La fila se rechaza como no numérica y la página responde normalmente. |
| Cómo verificar | Resultado de la carga. |
| Resultado obtenido (1a ejecución) | Error 500 (decimal.InvalidOperation): la aplicación se cae al comparar NaN. |
| Estado | **Fallida** |
| Resultado tras corrección (BUG-07) | Rechazado: «El puntaje CVSS 'NaN' no es numérico.» |
| Estado tras corrección | **Aprobada** |


## F4. Ciclo de vida y asignación de tickets (RF-05, RF-06)

### CP-23 — Transición válida Abierta → En Análisis

| Campo | Valor |
|---|---|
| Requerimiento | RF-05 / RF-08 |
| Tipo de escenario | Datos correctos |
| Precondiciones | Usuario autenticado como Administrador (admin@vulneratrack.local) y BD recién cargada con python seed.py --reset |
| Datos de entrada | Ticket #001 (Abierta) → En Análisis |
| Pasos | 1. Tickets → abrir Ticket #001<br>2. Nuevo estado: En Análisis<br>3. «Aplicar cambio» |
| Resultado esperado | «Ticket #1: Abierta → En Analisis.»; el historial muestra el cambio con usuario y hora. |
| Cómo verificar | Historial del ticket y Reportes. |
| Resultado obtenido (1a ejecución) | Estado cambiado; historial y bitácora actualizados. |
| Estado | **Aprobada** |

### CP-24 — Transición ilegal Abierta → Verificada

| Campo | Valor |
|---|---|
| Requerimiento | RF-05 |
| Tipo de escenario | Datos incorrectos |
| Precondiciones | Usuario autenticado como Administrador (admin@vulneratrack.local) y BD recién cargada con python seed.py --reset |
| Datos de entrada | Ticket #002 (Abierta) → Verificada |
| Pasos | 1. Abrir Ticket #002<br>2. Elegir «Verificada (no permitido)»<br>3. «Aplicar cambio» |
| Resultado esperado | «Transición no permitida: 'Abierta' → 'Verificada'. Transiciones válidas: En Analisis.»; el estado no cambia. |
| Cómo verificar | Estado del ticket. |
| Resultado obtenido (1a ejecución) | Rechazada con el mensaje; sigue Abierta; bitácora: «Transición rechazada». |
| Estado | **Aprobada** |

### CP-25 — En Remediación sin técnico asignado

| Campo | Valor |
|---|---|
| Requerimiento | RF-05 / RF-06 |
| Tipo de escenario | Condición especial |
| Precondiciones | Usuario autenticado como Administrador (admin@vulneratrack.local) y BD recién cargada con python seed.py --reset |
| Datos de entrada | Ticket #004 (En Análisis, sin técnico) → En Remediación |
| Pasos | 1. Abrir Ticket #004<br>2. Elegir En Remediación<br>3. Aplicar |
| Resultado esperado | «Debe asignar un técnico antes de pasar el ticket a 'En Remediación'.» |
| Cómo verificar | Estado sin cambio. |
| Resultado obtenido (1a ejecución) | Rechazada con el mensaje. |
| Estado | **Aprobada** |

### CP-26 — Técnico mueve ticket de otro técnico

| Campo | Valor |
|---|---|
| Requerimiento | RF-01 / RF-05 |
| Tipo de escenario | Usuario sin permisos |
| Precondiciones | Sesión como tecnico@vulneratrack.local (Carlos Cardoso) |
| Datos de entrada | Ticket #007 (asignado a María López) → Mitigada |
| Pasos | 1. Abrir /tickets/7<br>2. Elegir Mitigada<br>3. Aplicar |
| Resultado esperado | «Solo puede cambiar el estado de los tickets asignados a usted.» |
| Cómo verificar | Estado del ticket. |
| Resultado obtenido (1a ejecución) | Rechazado; el ticket sigue En Remediación. |
| Estado | **Aprobada** |

### CP-27 — Técnico mitiga su propio ticket

| Campo | Valor |
|---|---|
| Requerimiento | RF-05 |
| Tipo de escenario | Datos correctos |
| Precondiciones | Sesión como tecnico@vulneratrack.local |
| Datos de entrada | Ticket #006 → Mitigada, nota «Parche aplicado» |
| Pasos | 1. Tablero → «Cambiar a Mitigada →» en Ticket #006 |
| Resultado esperado | El ticket pasa a la columna Mitigada. |
| Cómo verificar | Tablero. |
| Resultado obtenido (1a ejecución) | Movido a Mitigada. |
| Estado | **Aprobada** |

### CP-28 — Asignar técnico y fecha límite

| Campo | Valor |
|---|---|
| Requerimiento | RF-06 |
| Tipo de escenario | Datos correctos |
| Precondiciones | Usuario autenticado como Administrador (admin@vulneratrack.local) y BD recién cargada con python seed.py --reset |
| Datos de entrada | Ticket #004 · Técnico Carlos Cardoso · fecha = hoy + 5 días |
| Pasos | 1. Abrir Ticket #004<br>2. Elegir técnico y fecha<br>3. «Guardar asignación» |
| Resultado esperado | «Ticket #4 asignado a Carlos Cardoso.» y la fecha se guarda. |
| Cómo verificar | Detalle del ticket. |
| Resultado obtenido (1a ejecución) | Asignado con la fecha indicada. |
| Estado | **Aprobada** |

### CP-29 — Fecha límite anterior a hoy

| Campo | Valor |
|---|---|
| Requerimiento | RF-06 |
| Tipo de escenario | Límite |
| Precondiciones | Usuario autenticado como Administrador (admin@vulneratrack.local) y BD recién cargada con python seed.py --reset |
| Datos de entrada | Ticket #004 · fecha límite = ayer |
| Pasos | 1. Abrir Ticket #004<br>2. Elegir técnico y la fecha de ayer<br>3. «Guardar asignación» |
| Resultado esperado | Se rechaza: la fecha límite (SLA) no puede estar en el pasado. |
| Cómo verificar | Detalle del ticket. |
| Resultado obtenido (1a ejecución) | Se aceptó y el ticket quedó vencido desde su asignación. |
| Estado | **Fallida** |
| Resultado tras corrección (BUG-03) | Rechazado: «La fecha límite no puede ser anterior a la fecha actual.» |
| Estado tras corrección | **Aprobada** |

### CP-30 — Aceptar riesgo sin justificación

| Campo | Valor |
|---|---|
| Requerimiento | RF-05 |
| Tipo de escenario | Campo obligatorio vacío |
| Precondiciones | Sesión como CISO (ciso@vulneratrack.local) |
| Datos de entrada | Ticket #004 → Riesgo Aceptado, notas vacías y luego con texto |
| Pasos | 1. Abrir Ticket #004<br>2. Elegir Riesgo Aceptado sin notas → Aplicar<br>3. Repetir escribiendo una justificación |
| Resultado esperado | Sin notas: «Debe justificar…». Con notas: pasa a Riesgo Aceptado. |
| Cómo verificar | Estado e historial. |
| Resultado obtenido (1a ejecución) | Comportamiento esperado en ambos intentos. |
| Estado | **Aprobada** |


## F5. Dashboard de riesgo (RF-07)

### CP-31 — Dashboard refleja nuevos hallazgos

| Campo | Valor |
|---|---|
| Requerimiento | RF-07 |
| Tipo de escenario | Datos correctos |
| Precondiciones | Usuario autenticado como Analista (analista@vulneratrack.local) y BD recién cargada |
| Datos de entrada | Carga de samples/hallazgos_validos.csv |
| Pasos | 1. Anotar «Vulnerabilidades abiertas» del Dashboard<br>2. Cargar el CSV<br>3. Volver al Dashboard |
| Resultado esperado | El contador aumenta en 4 y la gráfica de severidad se actualiza. |
| Cómo verificar | KPIs y /api/metricas. |
| Resultado obtenido (1a ejecución) | Aumentó de 10 a 14; distribución actualizada. |
| Estado | **Aprobada** |


## F6. Auditoría y reportes (RF-08, RF-09, RNF-04)

### CP-32 — Exportar bitácora a CSV

| Campo | Valor |
|---|---|
| Requerimiento | RF-09 / RNF-04 |
| Tipo de escenario | Datos correctos |
| Precondiciones | Usuario autenticado como Administrador (admin@vulneratrack.local) y BD recién cargada con python seed.py --reset |
| Datos de entrada | Alta de un activo y luego «Exportar a CSV» con el rango por defecto (últimos 30 días hasta hoy) |
| Pasos | 1. Registrar un activo<br>2. Reportes → «Exportar a CSV»<br>3. Abrir el archivo en Excel |
| Resultado esperado | El CSV incluye encabezados y el evento «Registró activo» de hoy. |
| Cómo verificar | Abrir el CSV. |
| Resultado obtenido (1a ejecución) | El CSV se descargó pero NO incluía ningún evento de hoy (ni el alta del activo ni el login). |
| Estado | **Fallida** |
| Resultado tras corrección (BUG-04) | El CSV incluye los eventos de hoy. |
| Estado tras corrección | **Aprobada** |

### CP-33 — Exportar bitácora a PDF

| Campo | Valor |
|---|---|
| Requerimiento | RF-09 |
| Tipo de escenario | Datos correctos |
| Precondiciones | Usuario autenticado como Administrador (admin@vulneratrack.local) y BD recién cargada con python seed.py --reset |
| Datos de entrada | Reportes → «Exportar a PDF» |
| Pasos | 1. Pulsar «Exportar a PDF»<br>2. Abrir el archivo |
| Resultado esperado | Se descarga un PDF válido con la tabla de bitácora; se registra «Exportó reporte PDF». |
| Cómo verificar | Abrir el PDF. |
| Resultado obtenido (1a ejecución) | PDF válido descargado y evento registrado. |
| Estado | **Aprobada** |

### CP-34 — Filtro Desde = Hasta = hoy

| Campo | Valor |
|---|---|
| Requerimiento | RF-08 / RF-09 |
| Tipo de escenario | Límite |
| Precondiciones | Usuario autenticado como Administrador (admin@vulneratrack.local) y BD recién cargada con python seed.py --reset |
| Datos de entrada | Desde: hoy · Hasta: hoy |
| Pasos | 1. Reportes → capturar la fecha de hoy en ambos filtros<br>2. «Aplicar filtros» |
| Resultado esperado | Se listan los eventos de hoy (al menos el inicio de sesión recién hecho). |
| Cómo verificar | Tabla de bitácora. |
| Resultado obtenido (1a ejecución) | «No hay eventos registrados en el rango seleccionado.» (0 eventos), aunque existían eventos de ese día. |
| Estado | **Fallida** |
| Resultado tras corrección (BUG-04) | Se listan los eventos del día. |
| Estado tras corrección | **Aprobada** |

### CP-35 — Rango de fechas invertido

| Campo | Valor |
|---|---|
| Requerimiento | RF-09 |
| Tipo de escenario | Datos incorrectos |
| Precondiciones | Usuario autenticado como Administrador (admin@vulneratrack.local) y BD recién cargada con python seed.py --reset |
| Datos de entrada | Desde: 2026-11-30 · Hasta: 2026-11-01 |
| Pasos | 1. Capturar el rango<br>2. Aplicar filtros |
| Resultado esperado | «La fecha 'Desde' no puede ser posterior a la fecha 'Hasta'.» |
| Cómo verificar | Mensaje rojo. |
| Resultado obtenido (1a ejecución) | Mensaje mostrado. |
| Estado | **Aprobada** |

### CP-36 — Rango sin resultados

| Campo | Valor |
|---|---|
| Requerimiento | RF-09 |
| Tipo de escenario | Búsqueda sin resultados |
| Precondiciones | Usuario autenticado como Administrador (admin@vulneratrack.local) y BD recién cargada con python seed.py --reset |
| Datos de entrada | Desde: 2020-01-01 · Hasta: 2020-01-31 |
| Pasos | 1. Capturar el rango<br>2. Aplicar filtros |
| Resultado esperado | «No hay eventos registrados en el rango seleccionado.» |
| Cómo verificar | Tabla vacía. |
| Resultado obtenido (1a ejecución) | Mensaje mostrado. |
| Estado | **Aprobada** |

### CP-37 — Técnico intenta ver reportes

| Campo | Valor |
|---|---|
| Requerimiento | RF-01 / RF-08 |
| Tipo de escenario | Usuario sin permisos |
| Precondiciones | Sesión como Técnico |
| Datos de entrada | GET /reportes/ y /reportes/exportar/csv |
| Pasos | 1. Abrir manualmente /reportes/ |
| Resultado esperado | Error 403 y evento «Acceso denegado» en bitácora. |
| Cómo verificar | Reportes (como admin). |
| Resultado obtenido (1a ejecución) | HTTP 403 y 2 eventos «Acceso denegado». |
| Estado | **Aprobada** |


## F7. Gestión de usuarios (RF-01)

### CP-38 — Usuario con correo duplicado

| Campo | Valor |
|---|---|
| Requerimiento | RF-01 |
| Tipo de escenario | Registro duplicado |
| Precondiciones | Usuario autenticado como Administrador (admin@vulneratrack.local) y BD recién cargada con python seed.py --reset |
| Datos de entrada | Correo: ANALISTA@vulneratrack.local (ya existe en minúsculas) |
| Pasos | 1. Usuarios → capturar datos<br>2. «Crear usuario» |
| Resultado esperado | «Ya existe un usuario registrado con el correo analista@vulneratrack.local.» |
| Cómo verificar | Tabla de usuarios. |
| Resultado obtenido (1a ejecución) | Rechazado con el mensaje. |
| Estado | **Aprobada** |

### CP-39 — Correo con formato incorrecto

| Campo | Valor |
|---|---|
| Requerimiento | RF-01 |
| Tipo de escenario | Datos incorrectos |
| Precondiciones | Usuario autenticado como Administrador (admin@vulneratrack.local) y BD recién cargada con python seed.py --reset |
| Datos de entrada | Correo: correo-sin-arroba |
| Pasos | 1. Usuarios → capturar datos<br>2. «Crear usuario» |
| Resultado esperado | «El correo electrónico no tiene un formato válido.» |
| Cómo verificar | Tabla de usuarios. |
| Resultado obtenido (1a ejecución) | Rechazado con el mensaje. |
| Estado | **Aprobada** |

### CP-40 — Eliminar usuario con historial de auditoría

| Campo | Valor |
|---|---|
| Requerimiento | RF-01 / RNF-04 |
| Tipo de escenario | Condición especial |
| Precondiciones | Usuario autenticado como Administrador (admin@vulneratrack.local) y BD recién cargada con python seed.py --reset |
| Datos de entrada | Usuario tecnico2@vulneratrack.local (aparece en auditoría de tickets) |
| Pasos | 1. Usuarios → «Eliminar» en tecnico2<br>2. Confirmar |
| Resultado esperado | Mensaje claro que impide la eliminación para conservar la trazabilidad (sin error del servidor). |
| Cómo verificar | El usuario sigue en la tabla. |
| Resultado obtenido (1a ejecución) | Error 500 — sqlalchemy.exc.IntegrityError: FOREIGN KEY constraint failed. |
| Estado | **Fallida** |
| Resultado tras corrección (BUG-05) | «No se puede eliminar a tecnico2@…: tiene registros en la auditoría de tickets…» |
| Estado tras corrección | **Aprobada** |

## Pruebas no funcionales

| ID | Aspecto | Qué se evaluó | Esperado | Resultado | Estado |
|---|---|---|---|---|---|
| NF-01 | Seguridad básica — almacenamiento de contraseñas | Se revisó la columna password_hash de los 6 usuarios en la BD. | Ninguna contraseña en texto plano; hash con algoritmo seguro. | Todas usan scrypt (werkzeug) con sal; ninguna contiene la contraseña original. | Aprobada |
| NF-02 | Validación de acceso a funciones restringidas | Sin sesión se abrieron 7 rutas internas (/dashboard, /activos/, /hallazgos/, /tickets/, /reportes/, /usuarios/, /api/metricas). Con rol Técnico se probaron rutas de Administrador (CP-11, CP-37). | Sin sesión: redirección al login. Sin permiso: HTTP 403 y evento en bitácora. | Las 7 rutas redirigen al login; las rutas restringidas devuelven 403 y quedan auditadas. | Aprobada |
| NF-03 | Seguridad básica — protección CSRF | Se envió un POST al login sin el token CSRF. | Solicitud rechazada (HTTP 400). | HTTP 400 «Token CSRF inválido o ausente». | Aprobada |
| NF-04 | Seguridad básica — redirección abierta | Se inició sesión con /login?next=https://sitio-malicioso.example. | Tras el login se redirige solo a rutas internas. | 1a ejecución: redirigió al sitio externo (Location: https://sitio-malicioso.example) → BUG-06. Tras la corrección redirige a /dashboard. | Fallida → Aprobada tras corrección |
| NF-05 | Rendimiento básico | Se cargaron 300 activos y 1 500 tickets adicionales y se midió el tiempo de respuesta del servidor. | Cada página responde en menos de 1.5 s. | Dashboard 33 ms · /api/metricas 7 ms · Activos 91 ms · Tablero de tickets 100 ms. | Aprobada |
| NF-06 | Usabilidad / diseño responsivo | Se abrió la aplicación en Google Chrome con ventana de 1366×800 y con vista móvil de 390×844 (tamaño de iPhone 12–14). | La interfaz se adapta sin desbordes; menú y KPIs legibles. | En móvil el menú lateral pasa a barra superior y los KPIs a una columna; todo es legible y usable. | Aprobada |

## Defectos encontrados

### BUG-01: El login distingue mayúsculas y espacios en el correo

- **Caso:** CP-04 · **Severidad:** Media · **Estado:** Corregido
- **Descripción:** Un usuario que escribe su correo con mayúsculas o con un espacio accidental no puede entrar aunque la contraseña sea correcta.
- **Pasos:** Abrir /login → Correo «ADMIN@vulneratrack.local», contraseña «Admin123!» → Iniciar sesión
- **Esperado:** Inicio de sesión exitoso.
- **Obtenido:** «Usuario o contraseña inválidos.»
- **Causa:** routes/auth.py comparaba el correo tal como se capturó, sin normalizarlo.
- **Corrección:** Se normaliza con .strip().lower() antes de buscar al usuario y de contar los intentos fallidos.
- **Commit:** `fix: normalizar correo (minúsculas y sin espacios) en inicio de sesión (BUG-01)`

### BUG-02: Se aceptan puntajes CVSS con más de un decimal y se redondean en silencio

- **Caso:** CP-19 · **Severidad:** Media · **Estado:** Corregido
- **Descripción:** Un CVSS de 3.95 se acepta y la BD lo guarda como 4.0, alterando el dato del escáner sin avisar.
- **Pasos:** Hallazgos → Carga Masiva → Procesar samples/hallazgos_decimales.csv (CVSS 3.95)
- **Esperado:** Fila rechazada por formato CVSS inválido.
- **Obtenido:** «1 de 1 registrados»; se muestra CVSS 4.0, severidad Media.
- **Causa:** parse_cvss() solo validaba el rango 0–10, no la precisión.
- **Corrección:** Se rechaza cualquier valor con más de un decimal (as_tuple().exponent < -1).
- **Commit:** `fix: rechazar CVSS con más de un decimal para evitar redondeo silencioso (BUG-02)`

### BUG-03: Se permite asignar una fecha límite en el pasado

- **Caso:** CP-29 · **Severidad:** Baja · **Estado:** Corregido
- **Descripción:** Al asignar un técnico se puede elegir una fecha anterior a hoy y el ticket nace vencido, lo que distorsiona el SLA.
- **Pasos:** Abrir el Ticket #004 → Elegir técnico y la fecha de ayer → Guardar asignación
- **Esperado:** Mensaje de validación.
- **Obtenido:** «Ticket #4 asignado…» con la fecha de ayer.
- **Causa:** _parse_fecha() solo validaba el formato.
- **Corrección:** Se rechaza una fecha menor que date.today().
- **Commit:** `fix: validar que la fecha límite del ticket no sea anterior a hoy (BUG-03)`

### BUG-04: El filtro de reportes excluye los eventos del día «Hasta»

- **Caso:** CP-34, CP-32 · **Severidad:** Alta · **Estado:** Corregido
- **Descripción:** El reporte y las exportaciones CSV/PDF omiten todo lo ocurrido en la fecha final. Con el rango por defecto (hasta hoy) nunca aparecen los eventos del día, así que el reporte de auditoría queda incompleto.
- **Pasos:** Iniciar sesión como admin → Reportes → Desde = hoy, Hasta = hoy → Aplicar filtros
- **Esperado:** Se listan los eventos de hoy.
- **Obtenido:** «No hay eventos registrados en el rango seleccionado.»
- **Causa:** Se comparaba fecha_registro <= 'hasta 00:00:00', lo que deja fuera el resto del día.
- **Corrección:** Se usa fecha_registro < hasta + 1 día.
- **Commit:** `fix: incluir los eventos del día 'Hasta' en filtros y exportaciones de bitácora (BUG-04)`

### BUG-05: Error 500 al eliminar un usuario con historial de auditoría

- **Caso:** CP-40 · **Severidad:** Alta · **Estado:** Corregido
- **Descripción:** Eliminar un usuario que participó en cambios de estado provoca una excepción no controlada de integridad referencial.
- **Pasos:** Usuarios → «Eliminar» en tecnico2@vulneratrack.local → Confirmar
- **Esperado:** Mensaje claro; el historial se conserva.
- **Obtenido:** HTTP 500 — IntegrityError: FOREIGN KEY constraint failed.
- **Causa:** La ruta borraba el usuario sin revisar las referencias en auditoria_tickets.
- **Corrección:** Antes de borrar se valida si el usuario tiene registros de auditoría y, de ser así, se muestra un mensaje y se cancela.
- **Commit:** `fix: evitar error 500 al eliminar usuarios con historial de auditoría (BUG-05)`

### BUG-06: Redirección abierta en el parámetro next del login

- **Caso:** NF-04 · **Severidad:** Alta · **Estado:** Corregido
- **Descripción:** Un enlace como /login?next=https://sitio-malicioso.example envía al usuario a un sitio externo después de autenticarse; se puede usar para phishing.
- **Pasos:** Abrir /login?next=https://sitio-malicioso.example → Iniciar sesión con credenciales válidas
- **Esperado:** Redirección al Dashboard.
- **Obtenido:** HTTP 302 con Location: https://sitio-malicioso.example
- **Causa:** Se redirigía al valor de next sin validarlo.
- **Corrección:** Solo se aceptan rutas internas que empiecen con «/» (no «//» ni «\»).
- **Commit:** `fix: impedir redirección abierta en el parámetro next del login (BUG-06)`

### BUG-07: Un CVSS «NaN» en el CSV provoca error 500

- **Caso:** CP-41 · **Severidad:** Media · **Estado:** Corregido
- **Descripción:** La comparación de un Decimal NaN lanza InvalidOperation y la carga completa falla.
- **Pasos:** Crear un CSV con puntaje_cvss = NaN → Procesarlo en Carga Masiva
- **Esperado:** Fila rechazada como no numérica.
- **Obtenido:** HTTP 500 (decimal.InvalidOperation).
- **Causa:** parse_cvss() no descartaba valores no finitos.
- **Corrección:** Se rechazan valores no finitos con is_finite() (mismo commit que BUG-02).
- **Commit:** `fix: rechazar CVSS con más de un decimal para evitar redondeo silencioso (BUG-02)`

## Matriz de trazabilidad

| Requerimiento | Caso | Resultado 1a ejecución | Resultado final |
|---|---|---|---|
| RF-01 Autenticación de usuarios y control de acceso por rol (RBAC) | CP-01 | Aprobada | Aprobada |
| RF-01 Autenticación de usuarios y control de acceso por rol (RBAC) | CP-02 | Aprobada | Aprobada |
| RF-01 Autenticación de usuarios y control de acceso por rol (RBAC) | CP-03 | Aprobada | Aprobada |
| RF-01 Autenticación de usuarios y control de acceso por rol (RBAC) | CP-04 | Fallida | Aprobada |
| RF-01 Autenticación de usuarios y control de acceso por rol (RBAC) | CP-11 | Aprobada | Aprobada |
| RF-01 Autenticación de usuarios y control de acceso por rol (RBAC) | CP-26 | Aprobada | Aprobada |
| RF-01 Autenticación de usuarios y control de acceso por rol (RBAC) | CP-37 | Aprobada | Aprobada |
| RF-01 Autenticación de usuarios y control de acceso por rol (RBAC) | CP-38 | Aprobada | Aprobada |
| RF-01 Autenticación de usuarios y control de acceso por rol (RBAC) | CP-39 | Aprobada | Aprobada |
| RF-01 Autenticación de usuarios y control de acceso por rol (RBAC) | CP-40 | Fallida | Aprobada |
| RF-02 Gestión del inventario de activos (alta, edición, eliminación y consulta) | CP-06 | Aprobada | Aprobada |
| RF-02 Gestión del inventario de activos (alta, edición, eliminación y consulta) | CP-07 | Aprobada | Aprobada |
| RF-02 Gestión del inventario de activos (alta, edición, eliminación y consulta) | CP-08 | Aprobada | Aprobada |
| RF-02 Gestión del inventario de activos (alta, edición, eliminación y consulta) | CP-09 | Aprobada | Aprobada |
| RF-02 Gestión del inventario de activos (alta, edición, eliminación y consulta) | CP-10 | Aprobada | Aprobada |
| RF-02 Gestión del inventario de activos (alta, edición, eliminación y consulta) | CP-11 | Aprobada | Aprobada |
| RF-02 Gestión del inventario de activos (alta, edición, eliminación y consulta) | CP-12 | Aprobada | Aprobada |
| RF-02 Gestión del inventario de activos (alta, edición, eliminación y consulta) | CP-13 | Aprobada | Aprobada |
| RF-03 Ingesta de hallazgos por importación CSV/JSON y registro manual | CP-14 | Aprobada | Aprobada |
| RF-03 Ingesta de hallazgos por importación CSV/JSON y registro manual | CP-15 | Aprobada | Aprobada |
| RF-03 Ingesta de hallazgos por importación CSV/JSON y registro manual | CP-17 | Aprobada | Aprobada |
| RF-03 Ingesta de hallazgos por importación CSV/JSON y registro manual | CP-20 | Aprobada | Aprobada |
| RF-03 Ingesta de hallazgos por importación CSV/JSON y registro manual | CP-21 | Aprobada | Aprobada |
| RF-03 Ingesta de hallazgos por importación CSV/JSON y registro manual | CP-22 | Aprobada | Aprobada |
| RF-04 Cálculo automático de severidad CVSS v3 y validación del puntaje (0.0 - 10.0) | CP-14 | Aprobada | Aprobada |
| RF-04 Cálculo automático de severidad CVSS v3 y validación del puntaje (0.0 - 10.0) | CP-15 | Aprobada | Aprobada |
| RF-04 Cálculo automático de severidad CVSS v3 y validación del puntaje (0.0 - 10.0) | CP-16 | Aprobada | Aprobada |
| RF-04 Cálculo automático de severidad CVSS v3 y validación del puntaje (0.0 - 10.0) | CP-17 | Aprobada | Aprobada |
| RF-04 Cálculo automático de severidad CVSS v3 y validación del puntaje (0.0 - 10.0) | CP-18 | Aprobada | Aprobada |
| RF-04 Cálculo automático de severidad CVSS v3 y validación del puntaje (0.0 - 10.0) | CP-19 | Fallida | Aprobada |
| RF-04 Cálculo automático de severidad CVSS v3 y validación del puntaje (0.0 - 10.0) | CP-41 | Fallida | Aprobada |
| RF-05 Ciclo de vida de tickets de remediación con transiciones de estado validadas | CP-23 | Aprobada | Aprobada |
| RF-05 Ciclo de vida de tickets de remediación con transiciones de estado validadas | CP-24 | Aprobada | Aprobada |
| RF-05 Ciclo de vida de tickets de remediación con transiciones de estado validadas | CP-25 | Aprobada | Aprobada |
| RF-05 Ciclo de vida de tickets de remediación con transiciones de estado validadas | CP-26 | Aprobada | Aprobada |
| RF-05 Ciclo de vida de tickets de remediación con transiciones de estado validadas | CP-27 | Aprobada | Aprobada |
| RF-05 Ciclo de vida de tickets de remediación con transiciones de estado validadas | CP-30 | Aprobada | Aprobada |
| RF-06 Asignación de técnico y fecha límite (SLA) a los tickets | CP-25 | Aprobada | Aprobada |
| RF-06 Asignación de técnico y fecha límite (SLA) a los tickets | CP-28 | Aprobada | Aprobada |
| RF-06 Asignación de técnico y fecha límite (SLA) a los tickets | CP-29 | Fallida | Aprobada |
| RF-07 Dashboard con métricas de riesgo en tiempo real | CP-31 | Aprobada | Aprobada |
| RF-08 Registro automático de eventos de auditoría | CP-23 | Aprobada | Aprobada |
| RF-08 Registro automático de eventos de auditoría | CP-34 | Fallida | Aprobada |
| RF-08 Registro automático de eventos de auditoría | CP-37 | Aprobada | Aprobada |
| RF-09 Generación y exportación de reportes en CSV y PDF | CP-32 | Fallida | Aprobada |
| RF-09 Generación y exportación de reportes en CSV y PDF | CP-33 | Aprobada | Aprobada |
| RF-09 Generación y exportación de reportes en CSV y PDF | CP-34 | Fallida | Aprobada |
| RF-09 Generación y exportación de reportes en CSV y PDF | CP-35 | Aprobada | Aprobada |
| RF-09 Generación y exportación de reportes en CSV y PDF | CP-36 | Aprobada | Aprobada |
| RNF-01 Seguridad: contraseñas cifradas, manejo seguro de errores de login, control de acceso | CP-02 | Aprobada | Aprobada |
| RNF-01 Seguridad: contraseñas cifradas, manejo seguro de errores de login, control de acceso | CP-05 | Aprobada | Aprobada |
| RNF-01 Seguridad: contraseñas cifradas, manejo seguro de errores de login, control de acceso | NF-01 | Aprobada | Aprobada |
| RNF-01 Seguridad: contraseñas cifradas, manejo seguro de errores de login, control de acceso | NF-02 | Aprobada | Aprobada |
| RNF-01 Seguridad: contraseñas cifradas, manejo seguro de errores de login, control de acceso | NF-03 | Aprobada | Aprobada |
| RNF-01 Seguridad: contraseñas cifradas, manejo seguro de errores de login, control de acceso | NF-04 | Fallida | Aprobada |
| RNF-04 Trazabilidad: toda acción relevante queda registrada en la bitácora | CP-32 | Fallida | Aprobada |
| RNF-04 Trazabilidad: toda acción relevante queda registrada en la bitácora | CP-40 | Fallida | Aprobada |
