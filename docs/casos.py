"""Fuente única de los casos de prueba y defectos de VulneraTrack.

Se usa para generar docs/ESCENARIOS_DE_PRUEBA.md (python docs/casos.py) y el informe de la Tarea 7.
Los resultados "obtenidos" corresponden a la ejecución real del 21-nov-2026
(1a ejecución: docs/evidencias/ejecucion_1_antes_de_correcciones.txt;
 2a ejecución: docs/evidencias/ejecucion_2_despues_de_correcciones.txt).
"""

REQUERIMIENTOS = {
    "RF-01": "Autenticación de usuarios y control de acceso por rol (RBAC)",
    "RF-02": "Gestión del inventario de activos (alta, edición, eliminación y consulta)",
    "RF-03": "Ingesta de hallazgos por importación CSV/JSON y registro manual",
    "RF-04": "Cálculo automático de severidad CVSS v3 y validación del puntaje (0.0 - 10.0)",
    "RF-05": "Ciclo de vida de tickets de remediación con transiciones de estado validadas",
    "RF-06": "Asignación de técnico y fecha límite (SLA) a los tickets",
    "RF-07": "Dashboard con métricas de riesgo en tiempo real",
    "RF-08": "Registro automático de eventos de auditoría",
    "RF-09": "Generación y exportación de reportes en CSV y PDF",
    "RNF-01": "Seguridad: contraseñas cifradas, manejo seguro de errores de login, control de acceso",
    "RNF-04": "Trazabilidad: toda acción relevante queda registrada en la bitácora",
}

FUNCIONALIDADES = [
    ("F1", "Inicio de sesión", ["RF-01", "RNF-01"]),
    ("F2", "Inventario de activos", ["RF-02"]),
    ("F3", "Ingesta de hallazgos y cálculo CVSS", ["RF-03", "RF-04"]),
    ("F4", "Ciclo de vida y asignación de tickets", ["RF-05", "RF-06"]),
    ("F5", "Dashboard de riesgo", ["RF-07"]),
    ("F6", "Auditoría y reportes", ["RF-08", "RF-09", "RNF-04"]),
    ("F7", "Gestión de usuarios", ["RF-01"]),
]

A = "Usuario autenticado como Administrador (admin@vulneratrack.local) y BD recién cargada con python seed.py --reset"
AN = "Usuario autenticado como Analista (analista@vulneratrack.local) y BD recién cargada"
SIN = "Sin sesión iniciada; BD recién cargada con python seed.py --reset"

# Cada caso: id, f, rf, nombre, tipo, pre, entrada, pasos, esperado, obtenido1, estado1, (obtenido2, estado2) | None, bug, evidencia, verificacion
CASOS = [
    # ---------------- F1 ----------------
    dict(id="CP-01", f="F1", rf="RF-01", nombre="Inicio de sesión con credenciales válidas", tipo="Datos correctos",
         pre=SIN, entrada="Correo: admin@vulneratrack.local · Contraseña: Admin123!",
         pasos=["Abrir http://127.0.0.1:5000/login", "Capturar correo y contraseña", "Pulsar «Iniciar Sesión»"],
         esperado="Redirige al Dashboard General de Riesgo y se registra el evento «Inició sesión» en la bitácora.",
         obtenido1="Se mostró el Dashboard con los KPIs; la bitácora registró «Inició sesión».", estado1="Aprobada",
         evidencia="CP-01_login_valido_dashboard.png", verificacion="Reportes → la primera fila es «Inició sesión» del usuario admin."),
    dict(id="CP-02", f="F1", rf="RF-01 / RNF-01", nombre="Contraseña incorrecta", tipo="Datos incorrectos",
         pre=SIN, entrada="Correo: admin@vulneratrack.local · Contraseña: incorrecta",
         pasos=["Abrir /login", "Capturar el correo válido y una contraseña errónea", "Pulsar «Iniciar Sesión»"],
         esperado="Mensaje genérico «Usuario o contraseña inválidos.» (no revela cuál dato falló) y no se crea sesión.",
         obtenido1="Se mostró «Usuario o contraseña inválidos.» y permaneció en el login (HTTP 401).", estado1="Aprobada",
         evidencia="CP-02_login_invalido.png", verificacion="Intentar abrir /dashboard: redirige al login."),
    dict(id="CP-03", f="F1", rf="RF-01", nombre="Campos obligatorios vacíos", tipo="Datos incorrectos",
         pre=SIN, entrada="Correo y contraseña vacíos",
         pasos=["Abrir /login", "Dejar ambos campos vacíos", "Pulsar «Iniciar Sesión»"],
         esperado="Mensaje «Ingrese su correo electrónico y contraseña.»",
         obtenido1="Se mostró el mensaje indicado (HTTP 400).", estado1="Aprobada", evidencia="", verificacion="Mensaje visible en rojo sobre el formulario."),
    dict(id="CP-04", f="F1", rf="RF-01", nombre="Correo con mayúsculas y espacios", tipo="Condición especial",
         pre=SIN, entrada="Correo: «  ADMIN@VulneraTrack.LOCAL » · Contraseña: Admin123!",
         pasos=["Abrir /login", "Capturar el correo en mayúsculas (con espacios al inicio/fin) y la contraseña correcta", "Pulsar «Iniciar Sesión»"],
         esperado="Inicia sesión: el correo no distingue mayúsculas ni espacios accidentales.",
         obtenido1="Se rechazó con «Usuario o contraseña inválidos.» aunque la contraseña era correcta.", estado1="Fallida",
         obtenido2="Inicia sesión y redirige al Dashboard.", estado2="Aprobada", bug="BUG-01",
         evidencia="BUG-01_antes_login_mayusculas.png", verificacion="Debe llegar al Dashboard."),
    dict(id="CP-05", f="F1", rf="RNF-01", nombre="Bloqueo tras 5 intentos fallidos", tipo="Límite",
         pre=SIN, entrada="analista@vulneratrack.local con contraseña «mala» ×5, luego Analista123!",
         pasos=["Intentar 5 veces con contraseña errónea", "Intentar una 6a vez con la contraseña correcta"],
         esperado="La 6a vez se rechaza con «Cuenta bloqueada temporalmente…» (5 minutos).",
         obtenido1="Se mostró el mensaje de bloqueo (HTTP 429).", estado1="Aprobada", evidencia="", verificacion="Esperar 5 minutos o reiniciar el servidor para desbloquear."),
    # ---------------- F2 ----------------
    dict(id="CP-06", f="F2", rf="RF-02", nombre="Alta de activo con datos válidos", tipo="Datos correctos",
         pre=A, entrada="Hostname: srv-dev-01 · IP: 192.168.1.80 · SO: Rocky Linux 9 · Criticidad: Media",
         pasos=["Activos → «Registrar Nuevo Activo»", "Capturar los datos", "Pulsar «Guardar»"],
         esperado="Mensaje «Activo A009 registrado correctamente.» y aparece en la tabla.",
         obtenido1="Se registró como A009 y apareció en la tabla; bitácora: «Registró activo».", estado1="Aprobada",
         evidencia="CP-06_alta_activo.png", verificacion="Tabla de activos y Reportes."),
    dict(id="CP-07", f="F2", rf="RF-02", nombre="Alta con IP duplicada", tipo="Registro duplicado",
         pre=A, entrada="Hostname: srv-clon · IP: 192.168.1.10 (ya usada por srv-db-01)",
         pasos=["Activos → «Registrar Nuevo Activo»", "Capturar la IP existente", "Pulsar «Guardar»"],
         esperado="Se rechaza: «La dirección IP 192.168.1.10 ya está registrada para el activo A001 (srv-db-01).»",
         obtenido1="Se mostró el mensaje y no se creó el activo.", estado1="Aprobada", evidencia="CP-07_ip_duplicada.png",
         verificacion="La tabla sigue con un solo activo con esa IP."),
    dict(id="CP-08", f="F2", rf="RF-02", nombre="IP con formato inválido", tipo="Datos incorrectos",
         pre=A, entrada="IP: 192.168.1.300", pasos=["Registrar activo con la IP indicada"],
         esperado="«La dirección IP '192.168.1.300' no tiene un formato válido.»",
         obtenido1="Se mostró el mensaje de formato inválido.", estado1="Aprobada", evidencia="", verificacion="No se agrega fila."),
    dict(id="CP-09", f="F2", rf="RF-02", nombre="Hostname de longitud máxima", tipo="Límite",
         pre=A, entrada="Hostname de 100 caracteres y luego de 101 caracteres",
         pasos=["Registrar activo con hostname de 100 «h»", "Registrar otro con 101 «h» y otra IP"],
         esperado="100 caracteres se acepta; 101 se rechaza con «no puede exceder 100 caracteres».",
         obtenido1="100 aceptado; 101 rechazado con el mensaje indicado.", estado1="Aprobada", evidencia="", verificacion="Tabla de activos."),
    dict(id="CP-10", f="F2", rf="RF-02", nombre="Búsqueda sin resultados", tipo="Condición especial",
         pre=A, entrada="Texto de búsqueda: no-existe-xyz", pasos=["Activos → escribir el texto en el buscador", "Pulsar «Buscar»"],
         esperado="Mensaje «No se encontraron activos que coincidan con “no-existe-xyz”.»",
         obtenido1="Se mostró el mensaje y 0 activos.", estado1="Aprobada", evidencia="CP-10_busqueda_sin_resultados.png", verificacion="Contador «0 activo(s)»."),
    dict(id="CP-11", f="F2", rf="RF-01 / RF-02", nombre="Técnico intenta crear/eliminar activos", tipo="Usuario sin permisos",
         pre="Sesión como Técnico (tecnico@vulneratrack.local)", entrada="POST /activos/nuevo y POST /activos/4/eliminar",
         pasos=["Iniciar sesión como Técnico", "Verificar que no aparecen los botones de alta/edición", "Abrir manualmente /activos/nuevo"],
         esperado="Error 403 «No tiene permisos…»; el intento queda en bitácora como «Acceso denegado».",
         obtenido1="HTTP 403 en ambas operaciones; el activo A004 no se eliminó.", estado1="Aprobada", evidencia="", verificacion="Reportes (como admin) → «Acceso denegado»."),
    dict(id="CP-12", f="F2", rf="RF-02", nombre="Eliminar activo con tickets asociados", tipo="Condición especial",
         pre=A, entrada="Activo A001 srv-db-01 (tiene tickets)", pasos=["Activos → «Eliminar» en A001", "Confirmar"],
         esperado="Se impide: «No se puede eliminar A001: tiene N ticket(s)…»",
         obtenido1="Se mostró el mensaje y el activo permaneció.", estado1="Aprobada", evidencia="", verificacion="A001 sigue en la tabla."),
    dict(id="CP-13", f="F2", rf="RF-02", nombre="Editar activo conservando su IP", tipo="Datos correctos",
         pre=A, entrada="A002: SO → Windows Server 2022 (misma IP)", pasos=["Activos → «Editar» en A002", "Cambiar el SO", "Guardar"],
         esperado="Se actualiza sin marcar la IP como duplicada.", obtenido1="Actualizado correctamente.", estado1="Aprobada", evidencia="", verificacion="Tabla de activos."),
    # ---------------- F3 ----------------
    dict(id="CP-14", f="F3", rf="RF-03 / RF-04", nombre="Carga masiva CSV válida", tipo="Datos correctos",
         pre=AN, entrada="samples/hallazgos_validos.csv (4 filas)",
         pasos=["Hallazgos → «Carga Masiva CSV/JSON»", "Arrastrar o seleccionar el archivo", "Pulsar «Procesar Archivo»"],
         esperado="«4 de 4 hallazgos registrados, 0 rechazados»; CVE-2026-1111 (9.1) queda como Crítica; se crean 4 tickets Abierta.",
         obtenido1="4 registrados; severidades correctas; 4 tickets nuevos en la columna Abierta.", estado1="Aprobada", evidencia="", verificacion="Tablero de tickets y Dashboard."),
    dict(id="CP-15", f="F3", rf="RF-03 / RF-04", nombre="CSV con filas inválidas", tipo="Datos incorrectos",
         pre=AN, entrada="samples/hallazgos_con_errores.csv (1 válida + 6 inválidas)", pasos=["Procesar el archivo como en CP-14"],
         esperado="«1 de 7 registrados, 6 rechazados» con el motivo por fila: CVSS 11.5 y -1 fuera de rango, «alto» no numérico, activo inexistente, CVE mal formado, título vacío.",
         obtenido1="1 registrado y 6 rechazados con el motivo correcto en cada fila.", estado1="Aprobada", evidencia="CP-15_csv_con_errores.png", verificacion="Tabla «Motivo del rechazo»."),
    dict(id="CP-16", f="F3", rf="RF-04", nombre="Fronteras de severidad CVSS v3", tipo="Límite",
         pre=AN, entrada="samples/hallazgos_limites.csv: 0.0, 0.1, 3.9, 4.0, 6.9, 7.0, 8.9, 9.0, 10.0, 10.1",
         pasos=["Procesar el archivo", "Revisar la tabla de vulnerabilidades recientes"],
         esperado="0.0 Ninguna · 0.1 y 3.9 Baja · 4.0 y 6.9 Media · 7.0 y 8.9 Alta · 9.0 y 10.0 Crítica · 10.1 rechazado.",
         obtenido1="9 registrados con la severidad esperada; 10.1 rechazado.", estado1="Aprobada", evidencia="CP-16_limites_cvss.png", verificacion="Columna Severidad."),
    dict(id="CP-17", f="F3", rf="RF-03 / RF-04", nombre="Registro manual válido", tipo="Datos correctos",
         pre=AN, entrada="CVE-2026-7777 · CVSS 7.0 · activo srv-web-01", pasos=["Hallazgos → «Registro Manual»", "Capturar datos", "«Registrar hallazgo»"],
         esperado="«…CVSS 7.0 → severidad Alta. Se creó el Ticket #N.»", obtenido1="Registrado como Alta con ticket en Abierta.", estado1="Aprobada", evidencia="", verificacion="Tablero de tickets."),
    dict(id="CP-18", f="F3", rf="RF-04", nombre="Registro manual con CVSS 11", tipo="Datos incorrectos",
         pre=AN, entrada="CVE-2026-7778 · CVSS 11", pasos=["Registro Manual con CVSS 11", "Enviar"],
         esperado="«El puntaje CVSS 11 está fuera del rango permitido (0.0 a 10.0).»", obtenido1="Rechazado con el mensaje indicado.", estado1="Aprobada",
         evidencia="CP-18_cvss_fuera_rango.png", verificacion="No aparece en vulnerabilidades recientes."),
    dict(id="CP-19", f="F3", rf="RF-04", nombre="CVSS con más de un decimal", tipo="Condición especial",
         pre=AN, entrada="samples/hallazgos_decimales.csv: CVE-2026-7779 con CVSS 3.95",
         pasos=["Procesar el archivo en Carga Masiva"],
         esperado="Se rechaza: CVSS v3 se expresa con un decimal.",
         obtenido1="Se aceptó; se guardó como 4.0 (redondeo silencioso) con severidad Media, aunque 3.95 no es un puntaje CVSS válido.", estado1="Fallida",
         obtenido2="Rechazado: «El puntaje CVSS 3.95 debe tener como máximo un decimal (CVSS v3, ej. 7.5).»", estado2="Aprobada", bug="BUG-02",
         evidencia="BUG-02_antes_cvss_dos_decimales.png", verificacion="Resultado de la carga."),
    dict(id="CP-20", f="F3", rf="RF-03", nombre="Archivo con formato no soportado", tipo="Datos incorrectos",
         pre=AN, entrada="samples/archivo_no_soportado.txt", pasos=["Procesar el archivo .txt"],
         esperado="«Formato no soportado. Solo se aceptan archivos .csv o .json.»", obtenido1="Rechazado con el mensaje.", estado1="Aprobada", evidencia="", verificacion="Mensaje rojo."),
    dict(id="CP-21", f="F3", rf="RF-03", nombre="Carga JSON", tipo="Datos correctos",
         pre=AN, entrada="samples/hallazgos.json (2 válidos —uno por hostname— y 1 con CVSS 15)", pasos=["Procesar el archivo"],
         esperado="«2 de 3 registrados, 1 rechazado».", obtenido1="2 registrados, 1 rechazado.", estado1="Aprobada", evidencia="", verificacion="Resultado de la carga."),
    dict(id="CP-22", f="F3", rf="RF-03", nombre="Hallazgo duplicado", tipo="Registro duplicado",
         pre=AN, entrada="samples/hallazgos_validos.csv cargado dos veces", pasos=["Procesar el archivo", "Procesarlo de nuevo"],
         esperado="2a carga: «0 de 4 registrados, 4 rechazados» (ya existe ticket activo).", obtenido1="Los 4 rechazados por ticket activo existente.", estado1="Aprobada", evidencia="", verificacion="No se duplican tarjetas."),
    dict(id="CP-41", f="F3", rf="RF-04", nombre="CVSS con valor especial «NaN»", tipo="Condición especial",
         pre=AN, entrada="CSV con puntaje_cvss = NaN", pasos=["Crear un CSV con una fila cuyo CVSS sea NaN", "Procesarlo"],
         esperado="La fila se rechaza como no numérica y la página responde normalmente.",
         obtenido1="Error 500 (decimal.InvalidOperation): la aplicación se cae al comparar NaN.", estado1="Fallida",
         obtenido2="Rechazado: «El puntaje CVSS 'NaN' no es numérico.»", estado2="Aprobada", bug="BUG-07", evidencia="", verificacion="Resultado de la carga."),
    # ---------------- F4 ----------------
    dict(id="CP-23", f="F4", rf="RF-05 / RF-08", nombre="Transición válida Abierta → En Análisis", tipo="Datos correctos",
         pre=A, entrada="Ticket #001 (Abierta) → En Análisis", pasos=["Tickets → abrir Ticket #001", "Nuevo estado: En Análisis", "«Aplicar cambio»"],
         esperado="«Ticket #1: Abierta → En Analisis.»; el historial muestra el cambio con usuario y hora.",
         obtenido1="Estado cambiado; historial y bitácora actualizados.", estado1="Aprobada", evidencia="CP-23_transicion_valida.png", verificacion="Historial del ticket y Reportes."),
    dict(id="CP-24", f="F4", rf="RF-05", nombre="Transición ilegal Abierta → Verificada", tipo="Datos incorrectos",
         pre=A, entrada="Ticket #002 (Abierta) → Verificada", pasos=["Abrir Ticket #002", "Elegir «Verificada (no permitido)»", "«Aplicar cambio»"],
         esperado="«Transición no permitida: 'Abierta' → 'Verificada'. Transiciones válidas: En Analisis.»; el estado no cambia.",
         obtenido1="Rechazada con el mensaje; sigue Abierta; bitácora: «Transición rechazada».", estado1="Aprobada", evidencia="CP-24_transicion_ilegal.png", verificacion="Estado del ticket."),
    dict(id="CP-25", f="F4", rf="RF-05 / RF-06", nombre="En Remediación sin técnico asignado", tipo="Condición especial",
         pre=A, entrada="Ticket #004 (En Análisis, sin técnico) → En Remediación", pasos=["Abrir Ticket #004", "Elegir En Remediación", "Aplicar"],
         esperado="«Debe asignar un técnico antes de pasar el ticket a 'En Remediación'.»", obtenido1="Rechazada con el mensaje.", estado1="Aprobada", evidencia="", verificacion="Estado sin cambio."),
    dict(id="CP-26", f="F4", rf="RF-01 / RF-05", nombre="Técnico mueve ticket de otro técnico", tipo="Usuario sin permisos",
         pre="Sesión como tecnico@vulneratrack.local (Carlos Cardoso)", entrada="Ticket #007 (asignado a María López) → Mitigada",
         pasos=["Abrir /tickets/7", "Elegir Mitigada", "Aplicar"],
         esperado="«Solo puede cambiar el estado de los tickets asignados a usted.»", obtenido1="Rechazado; el ticket sigue En Remediación.", estado1="Aprobada", evidencia="", verificacion="Estado del ticket."),
    dict(id="CP-27", f="F4", rf="RF-05", nombre="Técnico mitiga su propio ticket", tipo="Datos correctos",
         pre="Sesión como tecnico@vulneratrack.local", entrada="Ticket #006 → Mitigada, nota «Parche aplicado»", pasos=["Tablero → «Cambiar a Mitigada →» en Ticket #006"],
         esperado="El ticket pasa a la columna Mitigada.", obtenido1="Movido a Mitigada.", estado1="Aprobada", evidencia="", verificacion="Tablero."),
    dict(id="CP-28", f="F4", rf="RF-06", nombre="Asignar técnico y fecha límite", tipo="Datos correctos",
         pre=A, entrada="Ticket #004 · Técnico Carlos Cardoso · fecha = hoy + 5 días", pasos=["Abrir Ticket #004", "Elegir técnico y fecha", "«Guardar asignación»"],
         esperado="«Ticket #4 asignado a Carlos Cardoso.» y la fecha se guarda.", obtenido1="Asignado con la fecha indicada.", estado1="Aprobada", evidencia="", verificacion="Detalle del ticket."),
    dict(id="CP-29", f="F4", rf="RF-06", nombre="Fecha límite anterior a hoy", tipo="Límite",
         pre=A, entrada="Ticket #004 · fecha límite = ayer", pasos=["Abrir Ticket #004", "Elegir técnico y la fecha de ayer", "«Guardar asignación»"],
         esperado="Se rechaza: la fecha límite (SLA) no puede estar en el pasado.",
         obtenido1="Se aceptó y el ticket quedó vencido desde su asignación.", estado1="Fallida",
         obtenido2="Rechazado: «La fecha límite no puede ser anterior a la fecha actual.»", estado2="Aprobada", bug="BUG-03",
         evidencia="BUG-03_antes_fecha_limite_pasada.png", verificacion="Detalle del ticket."),
    dict(id="CP-30", f="F4", rf="RF-05", nombre="Aceptar riesgo sin justificación", tipo="Campo obligatorio vacío",
         pre="Sesión como CISO (ciso@vulneratrack.local)", entrada="Ticket #004 → Riesgo Aceptado, notas vacías y luego con texto",
         pasos=["Abrir Ticket #004", "Elegir Riesgo Aceptado sin notas → Aplicar", "Repetir escribiendo una justificación"],
         esperado="Sin notas: «Debe justificar…». Con notas: pasa a Riesgo Aceptado.", obtenido1="Comportamiento esperado en ambos intentos.", estado1="Aprobada", evidencia="", verificacion="Estado e historial."),
    # ---------------- F5 ----------------
    dict(id="CP-31", f="F5", rf="RF-07", nombre="Dashboard refleja nuevos hallazgos", tipo="Datos correctos",
         pre=AN, entrada="Carga de samples/hallazgos_validos.csv", pasos=["Anotar «Vulnerabilidades abiertas» del Dashboard", "Cargar el CSV", "Volver al Dashboard"],
         esperado="El contador aumenta en 4 y la gráfica de severidad se actualiza.", obtenido1="Aumentó de 10 a 14; distribución actualizada.", estado1="Aprobada",
         evidencia="CP-31_dashboard_actualizado.png", verificacion="KPIs y /api/metricas."),
    # ---------------- F6 ----------------
    dict(id="CP-32", f="F6", rf="RF-09 / RNF-04", nombre="Exportar bitácora a CSV", tipo="Datos correctos",
         pre=A, entrada="Alta de un activo y luego «Exportar a CSV» con el rango por defecto (últimos 30 días hasta hoy)",
         pasos=["Registrar un activo", "Reportes → «Exportar a CSV»", "Abrir el archivo en Excel"],
         esperado="El CSV incluye encabezados y el evento «Registró activo» de hoy.",
         obtenido1="El CSV se descargó pero NO incluía ningún evento de hoy (ni el alta del activo ni el login).", estado1="Fallida",
         obtenido2="El CSV incluye los eventos de hoy.", estado2="Aprobada", bug="BUG-04", evidencia="", verificacion="Abrir el CSV."),
    dict(id="CP-33", f="F6", rf="RF-09", nombre="Exportar bitácora a PDF", tipo="Datos correctos",
         pre=A, entrada="Reportes → «Exportar a PDF»", pasos=["Pulsar «Exportar a PDF»", "Abrir el archivo"],
         esperado="Se descarga un PDF válido con la tabla de bitácora; se registra «Exportó reporte PDF».", obtenido1="PDF válido descargado y evento registrado.", estado1="Aprobada", evidencia="", verificacion="Abrir el PDF."),
    dict(id="CP-34", f="F6", rf="RF-08 / RF-09", nombre="Filtro Desde = Hasta = hoy", tipo="Límite",
         pre=A, entrada="Desde: hoy · Hasta: hoy", pasos=["Reportes → capturar la fecha de hoy en ambos filtros", "«Aplicar filtros»"],
         esperado="Se listan los eventos de hoy (al menos el inicio de sesión recién hecho).",
         obtenido1="«No hay eventos registrados en el rango seleccionado.» (0 eventos), aunque existían eventos de ese día.", estado1="Fallida",
         obtenido2="Se listan los eventos del día.", estado2="Aprobada", bug="BUG-04", evidencia="BUG-04_antes_filtro_mismo_dia.png", verificacion="Tabla de bitácora."),
    dict(id="CP-35", f="F6", rf="RF-09", nombre="Rango de fechas invertido", tipo="Datos incorrectos",
         pre=A, entrada="Desde: 2026-11-30 · Hasta: 2026-11-01", pasos=["Capturar el rango", "Aplicar filtros"],
         esperado="«La fecha 'Desde' no puede ser posterior a la fecha 'Hasta'.»", obtenido1="Mensaje mostrado.", estado1="Aprobada", evidencia="", verificacion="Mensaje rojo."),
    dict(id="CP-36", f="F6", rf="RF-09", nombre="Rango sin resultados", tipo="Búsqueda sin resultados",
         pre=A, entrada="Desde: 2020-01-01 · Hasta: 2020-01-31", pasos=["Capturar el rango", "Aplicar filtros"],
         esperado="«No hay eventos registrados en el rango seleccionado.»", obtenido1="Mensaje mostrado.", estado1="Aprobada", evidencia="", verificacion="Tabla vacía."),
    dict(id="CP-37", f="F6", rf="RF-01 / RF-08", nombre="Técnico intenta ver reportes", tipo="Usuario sin permisos",
         pre="Sesión como Técnico", entrada="GET /reportes/ y /reportes/exportar/csv", pasos=["Abrir manualmente /reportes/"],
         esperado="Error 403 y evento «Acceso denegado» en bitácora.", obtenido1="HTTP 403 y 2 eventos «Acceso denegado».", estado1="Aprobada", evidencia="CP-37_tecnico_sin_permiso.png", verificacion="Reportes (como admin)."),
    # ---------------- F7 ----------------
    dict(id="CP-38", f="F7", rf="RF-01", nombre="Usuario con correo duplicado", tipo="Registro duplicado",
         pre=A, entrada="Correo: ANALISTA@vulneratrack.local (ya existe en minúsculas)", pasos=["Usuarios → capturar datos", "«Crear usuario»"],
         esperado="«Ya existe un usuario registrado con el correo analista@vulneratrack.local.»", obtenido1="Rechazado con el mensaje.", estado1="Aprobada", evidencia="", verificacion="Tabla de usuarios."),
    dict(id="CP-39", f="F7", rf="RF-01", nombre="Correo con formato incorrecto", tipo="Datos incorrectos",
         pre=A, entrada="Correo: correo-sin-arroba", pasos=["Usuarios → capturar datos", "«Crear usuario»"],
         esperado="«El correo electrónico no tiene un formato válido.»", obtenido1="Rechazado con el mensaje.", estado1="Aprobada", evidencia="", verificacion="Tabla de usuarios."),
    dict(id="CP-40", f="F7", rf="RF-01 / RNF-04", nombre="Eliminar usuario con historial de auditoría", tipo="Condición especial",
         pre=A, entrada="Usuario tecnico2@vulneratrack.local (aparece en auditoría de tickets)", pasos=["Usuarios → «Eliminar» en tecnico2", "Confirmar"],
         esperado="Mensaje claro que impide la eliminación para conservar la trazabilidad (sin error del servidor).",
         obtenido1="Error 500 — sqlalchemy.exc.IntegrityError: FOREIGN KEY constraint failed.", estado1="Fallida",
         obtenido2="«No se puede eliminar a tecnico2@…: tiene registros en la auditoría de tickets…»", estado2="Aprobada", bug="BUG-05",
         evidencia="BUG-05_antes_eliminar_usuario.png", verificacion="El usuario sigue en la tabla."),
]

NO_FUNCIONALES = [
    dict(id="NF-01", rf="RNF-01", aspecto="Seguridad básica — almacenamiento de contraseñas",
         evaluo="Se revisó la columna password_hash de los 6 usuarios en la BD.",
         esperado="Ninguna contraseña en texto plano; hash con algoritmo seguro.",
         resultado="Todas usan scrypt (werkzeug) con sal; ninguna contiene la contraseña original.", estado="Aprobada"),
    dict(id="NF-02", rf="RNF-01", aspecto="Validación de acceso a funciones restringidas",
         evaluo="Sin sesión se abrieron 7 rutas internas (/dashboard, /activos/, /hallazgos/, /tickets/, /reportes/, /usuarios/, /api/metricas). Con rol Técnico se probaron rutas de Administrador (CP-11, CP-37).",
         esperado="Sin sesión: redirección al login. Sin permiso: HTTP 403 y evento en bitácora.",
         resultado="Las 7 rutas redirigen al login; las rutas restringidas devuelven 403 y quedan auditadas.", estado="Aprobada"),
    dict(id="NF-03", rf="RNF-01", aspecto="Seguridad básica — protección CSRF",
         evaluo="Se envió un POST al login sin el token CSRF.", esperado="Solicitud rechazada (HTTP 400).",
         resultado="HTTP 400 «Token CSRF inválido o ausente».", estado="Aprobada"),
    dict(id="NF-04", rf="RNF-01", aspecto="Seguridad básica — redirección abierta",
         evaluo="Se inició sesión con /login?next=https://sitio-malicioso.example.",
         esperado="Tras el login se redirige solo a rutas internas.",
         resultado="1a ejecución: redirigió al sitio externo (Location: https://sitio-malicioso.example) → BUG-06. Tras la corrección redirige a /dashboard.",
         estado="Fallida → Aprobada tras corrección"),
    dict(id="NF-05", rf="RNF (rendimiento)", aspecto="Rendimiento básico",
         evaluo="Se cargaron 300 activos y 1 500 tickets adicionales y se midió el tiempo de respuesta del servidor.",
         esperado="Cada página responde en menos de 1.5 s.",
         resultado="Dashboard 33 ms · /api/metricas 7 ms · Activos 91 ms · Tablero de tickets 100 ms.", estado="Aprobada"),
    dict(id="NF-06", rf="RNF (usabilidad)", aspecto="Usabilidad / diseño responsivo",
         evaluo="Se abrió la aplicación en Google Chrome con ventana de 1366×800 y con vista móvil de 390×844 (tamaño de iPhone 12–14).",
         esperado="La interfaz se adapta sin desbordes; menú y KPIs legibles.",
         resultado="En móvil el menú lateral pasa a barra superior y los KPIs a una columna; todo es legible y usable.", estado="Aprobada"),
]

DEFECTOS = [
    dict(id="BUG-01", caso="CP-04", sev="Media", titulo="El login distingue mayúsculas y espacios en el correo",
         desc="Un usuario que escribe su correo con mayúsculas o con un espacio accidental no puede entrar aunque la contraseña sea correcta.",
         pasos=["Abrir /login", "Correo «ADMIN@vulneratrack.local», contraseña «Admin123!»", "Iniciar sesión"],
         esperado="Inicio de sesión exitoso.", obtenido="«Usuario o contraseña inválidos.»",
         causa="routes/auth.py comparaba el correo tal como se capturó, sin normalizarlo.",
         correccion="Se normaliza con .strip().lower() antes de buscar al usuario y de contar los intentos fallidos.",
         commit="fix: normalizar correo (minúsculas y sin espacios) en inicio de sesión (BUG-01)", estado="Corregido"),
    dict(id="BUG-02", caso="CP-19", sev="Media", titulo="Se aceptan puntajes CVSS con más de un decimal y se redondean en silencio",
         desc="Un CVSS de 3.95 se acepta y la BD lo guarda como 4.0, alterando el dato del escáner sin avisar.",
         pasos=["Hallazgos → Carga Masiva", "Procesar samples/hallazgos_decimales.csv (CVSS 3.95)"],
         esperado="Fila rechazada por formato CVSS inválido.", obtenido="«1 de 1 registrados»; se muestra CVSS 4.0, severidad Media.",
         causa="parse_cvss() solo validaba el rango 0–10, no la precisión.",
         correccion="Se rechaza cualquier valor con más de un decimal (as_tuple().exponent < -1).",
         commit="fix: rechazar CVSS con más de un decimal para evitar redondeo silencioso (BUG-02)", estado="Corregido"),
    dict(id="BUG-03", caso="CP-29", sev="Baja", titulo="Se permite asignar una fecha límite en el pasado",
         desc="Al asignar un técnico se puede elegir una fecha anterior a hoy y el ticket nace vencido, lo que distorsiona el SLA.",
         pasos=["Abrir el Ticket #004", "Elegir técnico y la fecha de ayer", "Guardar asignación"],
         esperado="Mensaje de validación.", obtenido="«Ticket #4 asignado…» con la fecha de ayer.",
         causa="_parse_fecha() solo validaba el formato.",
         correccion="Se rechaza una fecha menor que date.today().",
         commit="fix: validar que la fecha límite del ticket no sea anterior a hoy (BUG-03)", estado="Corregido"),
    dict(id="BUG-04", caso="CP-34, CP-32", sev="Alta", titulo="El filtro de reportes excluye los eventos del día «Hasta»",
         desc="El reporte y las exportaciones CSV/PDF omiten todo lo ocurrido en la fecha final. Con el rango por defecto (hasta hoy) nunca aparecen los eventos del día, así que el reporte de auditoría queda incompleto.",
         pasos=["Iniciar sesión como admin", "Reportes → Desde = hoy, Hasta = hoy", "Aplicar filtros"],
         esperado="Se listan los eventos de hoy.", obtenido="«No hay eventos registrados en el rango seleccionado.»",
         causa="Se comparaba fecha_registro <= 'hasta 00:00:00', lo que deja fuera el resto del día.",
         correccion="Se usa fecha_registro < hasta + 1 día.",
         commit="fix: incluir los eventos del día 'Hasta' en filtros y exportaciones de bitácora (BUG-04)", estado="Corregido"),
    dict(id="BUG-05", caso="CP-40", sev="Alta", titulo="Error 500 al eliminar un usuario con historial de auditoría",
         desc="Eliminar un usuario que participó en cambios de estado provoca una excepción no controlada de integridad referencial.",
         pasos=["Usuarios → «Eliminar» en tecnico2@vulneratrack.local", "Confirmar"],
         esperado="Mensaje claro; el historial se conserva.", obtenido="HTTP 500 — IntegrityError: FOREIGN KEY constraint failed.",
         causa="La ruta borraba el usuario sin revisar las referencias en auditoria_tickets.",
         correccion="Antes de borrar se valida si el usuario tiene registros de auditoría y, de ser así, se muestra un mensaje y se cancela.",
         commit="fix: evitar error 500 al eliminar usuarios con historial de auditoría (BUG-05)", estado="Corregido"),
    dict(id="BUG-06", caso="NF-04", sev="Alta", titulo="Redirección abierta en el parámetro next del login",
         desc="Un enlace como /login?next=https://sitio-malicioso.example envía al usuario a un sitio externo después de autenticarse; se puede usar para phishing.",
         pasos=["Abrir /login?next=https://sitio-malicioso.example", "Iniciar sesión con credenciales válidas"],
         esperado="Redirección al Dashboard.", obtenido="HTTP 302 con Location: https://sitio-malicioso.example",
         causa="Se redirigía al valor de next sin validarlo.",
         correccion="Solo se aceptan rutas internas que empiecen con «/» (no «//» ni «\\»).",
         commit="fix: impedir redirección abierta en el parámetro next del login (BUG-06)", estado="Corregido"),
    dict(id="BUG-07", caso="CP-41", sev="Media", titulo="Un CVSS «NaN» en el CSV provoca error 500",
         desc="La comparación de un Decimal NaN lanza InvalidOperation y la carga completa falla.",
         pasos=["Crear un CSV con puntaje_cvss = NaN", "Procesarlo en Carga Masiva"],
         esperado="Fila rechazada como no numérica.", obtenido="HTTP 500 (decimal.InvalidOperation).",
         causa="parse_cvss() no descartaba valores no finitos.",
         correccion="Se rechazan valores no finitos con is_finite() (mismo commit que BUG-02).",
         commit="fix: rechazar CVSS con más de un decimal para evitar redondeo silencioso (BUG-02)", estado="Corregido"),
]


def generar_markdown(ruta):
    L = ["# VulneraTrack — Escenarios de prueba", "",
         "Guía para ejecutar manualmente los casos de prueba. Todos están automatizados en `tests/test_casos_prueba.py` (`python -m pytest -v`).", "",
         "**Antes de cada ronda:** `python seed.py --reset` y `python app.py`; abrir http://127.0.0.1:5000.", "",
         "Usuarios: admin@vulneratrack.local / Admin123! · analista@vulneratrack.local / Analista123! · tecnico@vulneratrack.local / Tecnico123! · tecnico2@vulneratrack.local / Tecnico123! · ciso@vulneratrack.local / Ciso123! · auditor@vulneratrack.local / Auditor123!", "",
         "## Funcionalidades y requerimientos", "", "| ID | Funcionalidad | Requerimientos |", "|---|---|---|"]
    for f, n, rfs in FUNCIONALIDADES:
        L.append(f"| {f} | {n} | {', '.join(rfs)} |")
    for f, n, rfs in FUNCIONALIDADES:
        L += ["", f"## {f}. {n} ({', '.join(rfs)})", ""]
        for c in [c for c in CASOS if c["f"] == f]:
            L += [f"### {c['id']} — {c['nombre']}", "",
                  "| Campo | Valor |", "|---|---|",
                  f"| Requerimiento | {c['rf']} |", f"| Tipo de escenario | {c['tipo']} |",
                  f"| Precondiciones | {c['pre']} |", f"| Datos de entrada | {c['entrada']} |",
                  f"| Pasos | {'<br>'.join(f'{i}. {p}' for i, p in enumerate(c['pasos'], 1))} |",
                  f"| Resultado esperado | {c['esperado']} |", f"| Cómo verificar | {c['verificacion']} |",
                  f"| Resultado obtenido (1a ejecución) | {c['obtenido1']} |", f"| Estado | **{c['estado1']}** |"]
            if c.get("obtenido2"):
                L += [f"| Resultado tras corrección ({c['bug']}) | {c['obtenido2']} |", f"| Estado tras corrección | **{c['estado2']}** |"]
            L.append("")
    L += ["## Pruebas no funcionales", "", "| ID | Aspecto | Qué se evaluó | Esperado | Resultado | Estado |", "|---|---|---|---|---|---|"]
    for n in NO_FUNCIONALES:
        L.append(f"| {n['id']} | {n['aspecto']} | {n['evaluo']} | {n['esperado']} | {n['resultado']} | {n['estado']} |")
    L += ["", "## Defectos encontrados", ""]
    for d in DEFECTOS:
        L += [f"### {d['id']}: {d['titulo']}", "", f"- **Caso:** {d['caso']} · **Severidad:** {d['sev']} · **Estado:** {d['estado']}",
              f"- **Descripción:** {d['desc']}", f"- **Pasos:** {' → '.join(d['pasos'])}",
              f"- **Esperado:** {d['esperado']}", f"- **Obtenido:** {d['obtenido']}", f"- **Causa:** {d['causa']}",
              f"- **Corrección:** {d['correccion']}", f"- **Commit:** `{d['commit']}`", ""]
    L += ["## Matriz de trazabilidad", "", "| Requerimiento | Caso | Resultado 1a ejecución | Resultado final |", "|---|---|---|---|"]
    for rf, desc in REQUERIMIENTOS.items():
        for c in CASOS:
            if rf in c["rf"]:
                L.append(f"| {rf} {desc} | {c['id']} | {c['estado1']} | {c.get('estado2', c['estado1'])} |")
        for n in NO_FUNCIONALES:
            if rf == n["rf"]:
                L.append(f"| {rf} {desc} | {n['id']} | {n['estado'].split(' →')[0]} | Aprobada |")
    with open(ruta, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")


if __name__ == "__main__":
    import os
    destino = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ESCENARIOS_DE_PRUEBA.md")
    generar_markdown(destino)
    print("Generado", destino, len(CASOS), "casos")
