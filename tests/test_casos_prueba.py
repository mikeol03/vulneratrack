"""Casos de prueba automatizados de VulneraTrack.

Cada prueba corresponde a un caso del documento docs/ESCENARIOS_DE_PRUEBA.md (CP-xx / NF-xx).
Ejecutar:  python -m pytest -v
"""
import io
import time
from datetime import date, datetime, timedelta

from conftest import login, sample
from models import Activo, AuditoriaTicket, Bitacora, TicketRemediacion, Usuario, Vulnerabilidad, db


def _ticket(estado):
    return TicketRemediacion.query.filter_by(estado=estado).order_by(TicketRemediacion.id_ticket).first()


def _subir(client, nombre_archivo, contenido=None):
    datos = contenido if contenido is not None else open(sample(nombre_archivo), "rb").read()
    return client.post(
        "/hallazgos/cargar",
        data={"archivo": (io.BytesIO(datos), nombre_archivo)},
        content_type="multipart/form-data",
    )


# =====================================================================
# F1. Inicio de sesión — RF-01 / RNF-01
# =====================================================================
def test_cp01_login_valido(client):
    """CP-01: credenciales válidas redirigen al Dashboard."""
    antes = Bitacora.query.filter_by(accion="Inició sesión").count()
    r = login(client, "Administrador")
    assert r.status_code == 302 and r.location.endswith("/dashboard")
    r = client.get("/dashboard")
    assert r.status_code == 200 and "Dashboard General de Riesgo" in r.text
    assert Bitacora.query.filter_by(accion="Inició sesión").count() == antes + 1


def test_cp02_login_password_incorrecta(client):
    """CP-02: contraseña incorrecta muestra mensaje genérico y no crea sesión."""
    r = login(client, "Administrador", password="Incorrecta1")
    assert r.status_code == 401
    assert "Usuario o contraseña inválidos." in r.text
    assert client.get("/dashboard").status_code == 302  # sigue sin sesión


def test_cp03_login_campos_vacios(client):
    """CP-03: campos obligatorios vacíos."""
    r = client.post("/login", data={"email": "", "password": ""})
    assert r.status_code == 400
    assert "Ingrese su correo electrónico y contraseña." in r.text


def test_cp04_login_correo_mayusculas(client):
    """CP-04 (condición especial): el correo no debe distinguir mayúsculas/minúsculas ni espacios."""
    r = login(client, "Administrador", email="  ADMIN@VulneraTrack.LOCAL ")
    assert r.status_code == 302 and r.location.endswith("/dashboard")


def test_cp05_bloqueo_por_intentos(client):
    """CP-05 (límite): tras 5 intentos fallidos la cuenta se bloquea temporalmente."""
    for _ in range(5):
        login(client, "Analista", password="mala")
    r = login(client, "Analista")  # contraseña correcta, pero bloqueada
    assert r.status_code == 429
    assert "bloqueada temporalmente" in r.text


# =====================================================================
# F2. Inventario de activos — RF-02
# =====================================================================
NUEVO = {"nombre_host": "srv-dev-01", "direccion_ip": "192.168.1.80", "sistema_operativo": "Rocky Linux 9", "criticidad": "Media"}


def test_cp06_alta_activo_valido(admin):
    """CP-06: alta de activo con datos válidos."""
    r = admin.post("/activos/nuevo", data=NUEVO, follow_redirects=True)
    assert r.status_code == 200 and "registrado correctamente" in r.text
    assert Activo.query.filter_by(direccion_ip="192.168.1.80").count() == 1
    assert Bitacora.query.filter_by(accion="Registró activo").count() == 1


def test_cp07_activo_ip_duplicada(admin):
    """CP-07: IP duplicada se rechaza con mensaje claro."""
    datos = dict(NUEVO, direccion_ip="192.168.1.10")
    r = admin.post("/activos/nuevo", data=datos)
    assert r.status_code == 400
    assert "La dirección IP 192.168.1.10 ya está registrada" in r.text
    assert Activo.query.filter_by(direccion_ip="192.168.1.10").count() == 1


def test_cp08_activo_ip_invalida(admin):
    """CP-08: IP con formato inválido."""
    r = admin.post("/activos/nuevo", data=dict(NUEVO, direccion_ip="192.168.1.300"))
    assert r.status_code == 400 and "no tiene un formato válido" in r.text


def test_cp09_hostname_longitud_maxima(admin):
    """CP-09 (límite): hostname de 100 caracteres se acepta; 101 se rechaza."""
    r = admin.post("/activos/nuevo", data=dict(NUEVO, nombre_host="h" * 100))
    assert r.status_code == 302
    r = admin.post("/activos/nuevo", data=dict(NUEVO, nombre_host="h" * 101, direccion_ip="192.168.1.81"))
    assert r.status_code == 400 and "no puede exceder 100 caracteres" in r.text


def test_cp10_busqueda_sin_resultados(admin):
    """CP-10: búsqueda sin coincidencias muestra mensaje."""
    r = admin.get("/activos/?q=no-existe-xyz")
    assert "No se encontraron activos" in r.text


def test_cp11_tecnico_sin_permiso_activos(client):
    """CP-11 (usuario sin permisos): un Técnico no puede crear ni eliminar activos."""
    login(client, "Tecnico")
    assert client.post("/activos/nuevo", data=NUEVO).status_code == 403
    assert client.post("/activos/4/eliminar").status_code == 403
    assert db.session.get(Activo, 4) is not None


def test_cp12_eliminar_activo_con_tickets(admin):
    """CP-12: no se elimina un activo con tickets asociados (integridad referencial)."""
    r = admin.post("/activos/1/eliminar", follow_redirects=True)
    assert "No se puede eliminar A001" in r.text
    assert db.session.get(Activo, 1) is not None


def test_cp13_editar_activo_misma_ip(admin):
    """CP-13: editar un activo conservando su propia IP no se considera duplicado."""
    r = admin.post(
        "/activos/2/editar",
        data={"nombre_host": "srv-web-01", "direccion_ip": "192.168.1.20", "sistema_operativo": "Windows Server 2022", "criticidad": "Alta"},
    )
    assert r.status_code == 302
    assert db.session.get(Activo, 2).sistema_operativo == "Windows Server 2022"


# =====================================================================
# F3. Ingesta de hallazgos y CVSS — RF-03 / RF-04
# =====================================================================
def test_cp14_carga_csv_valida(admin):
    """CP-14: CSV válido con 4 hallazgos crea 4 vulnerabilidades y 4 tickets."""
    antes = TicketRemediacion.query.count()
    r = _subir(admin, "hallazgos_validos.csv")
    assert "4 de 4 hallazgos registrados, 0 rechazados" in r.text
    assert TicketRemediacion.query.count() == antes + 4
    assert Vulnerabilidad.query.filter_by(codigo_cve="CVE-2026-1111").one().nivel_severidad == "Critica"


def test_cp15_carga_csv_con_errores(admin):
    """CP-15: CSV con filas inválidas: solo se registra la válida y se listan los motivos."""
    r = _subir(admin, "hallazgos_con_errores.csv")
    assert "1 de 7 hallazgos registrados, 6 rechazados" in r.text
    assert "fuera del rango permitido" in r.text
    assert "no es numérico" in r.text
    assert "no existe en el inventario" in r.text
    assert "formato CVE válido" in r.text
    assert Vulnerabilidad.query.filter_by(codigo_cve="CVE-2026-5552").first() is None


def test_cp16_limites_cvss(admin):
    """CP-16 (límite): fronteras CVSS v3 0.0/0.1/3.9/4.0/6.9/7.0/8.9/9.0/10.0 y 10.1."""
    r = _subir(admin, "hallazgos_limites.csv")
    assert "9 de 10 hallazgos registrados, 1 rechazados" in r.text
    esperado = {
        "CVE-2026-6001": "Ninguna", "CVE-2026-6002": "Baja", "CVE-2026-6003": "Baja", "CVE-2026-6004": "Media",
        "CVE-2026-6005": "Media", "CVE-2026-6006": "Alta", "CVE-2026-6007": "Alta", "CVE-2026-6008": "Critica",
        "CVE-2026-6009": "Critica",
    }
    for cve, sev in esperado.items():
        assert Vulnerabilidad.query.filter_by(codigo_cve=cve).one().nivel_severidad == sev, cve
    assert Vulnerabilidad.query.filter_by(codigo_cve="CVE-2026-6010").first() is None


def test_cp17_registro_manual_valido(admin):
    """CP-17: registro manual con CVSS 7.0 → severidad Alta y ticket Abierta."""
    r = admin.post("/hallazgos/manual", data={
        "codigo_cve": "CVE-2026-7777", "titulo": "Prueba manual", "puntaje_cvss": "7.0", "direccion_ip": "192.168.1.20"},
        follow_redirects=True)
    assert "severidad Alta" in r.text
    v = Vulnerabilidad.query.filter_by(codigo_cve="CVE-2026-7777").one()
    assert v.tickets[0].estado == "Abierta"


def test_cp18_registro_manual_cvss_fuera_rango(admin):
    """CP-18: CVSS 11 en registro manual se rechaza."""
    r = admin.post("/hallazgos/manual", data={
        "codigo_cve": "CVE-2026-7778", "titulo": "Fuera de rango", "puntaje_cvss": "11", "direccion_ip": "192.168.1.20"})
    assert r.status_code == 400 and "fuera del rango permitido (0.0 a 10.0)" in r.text
    assert Vulnerabilidad.query.filter_by(codigo_cve="CVE-2026-7778").first() is None


def test_cp19_cvss_mas_de_un_decimal(admin):
    """CP-19 (condición especial): CVSS v3 usa un solo decimal; 3.95 debe rechazarse."""
    r = admin.post("/hallazgos/manual", data={
        "codigo_cve": "CVE-2026-7779", "titulo": "Dos decimales", "puntaje_cvss": "3.95", "direccion_ip": "192.168.1.20"})
    assert r.status_code == 400
    assert Vulnerabilidad.query.filter_by(codigo_cve="CVE-2026-7779").first() is None


def test_cp20_archivo_no_soportado(admin):
    """CP-20: un .txt se rechaza sin registrar nada."""
    r = _subir(admin, "archivo_no_soportado.txt")
    r = admin.get("/hallazgos/")
    assert "Formato no soportado" in r.text


def test_cp21_carga_json(admin):
    """CP-21: JSON con 2 válidos (uno por hostname) y 1 inválido."""
    r = _subir(admin, "hallazgos.json")
    assert "2 de 3 hallazgos registrados, 1 rechazados" in r.text


def test_cp22_hallazgo_duplicado(admin):
    """CP-22: el mismo CVE en el mismo activo con ticket activo no se duplica."""
    _subir(admin, "hallazgos_validos.csv")
    r = _subir(admin, "hallazgos_validos.csv")
    assert "0 de 4 hallazgos registrados, 4 rechazados" in r.text


# =====================================================================
# F4. Ciclo de vida de tickets y asignación — RF-05 / RF-06
# =====================================================================
def test_cp23_transicion_valida(admin):
    """CP-23: Abierta → En Analisis es válida y queda en auditoría."""
    t = _ticket("Abierta")
    r = admin.post(f"/tickets/{t.id_ticket}/estado", data={"estado": "En Analisis"}, follow_redirects=True)
    assert "Abierta → En Analisis" in r.text
    assert db.session.get(TicketRemediacion, t.id_ticket).estado == "En Analisis"
    aud = AuditoriaTicket.query.filter_by(id_ticket=t.id_ticket, estado_nuevo="En Analisis").one()
    assert aud.estado_anterior == "Abierta"


def test_cp24_transicion_ilegal(admin):
    """CP-24: Abierta → Verificada se rechaza y el estado no cambia."""
    t = _ticket("Abierta")
    r = admin.post(f"/tickets/{t.id_ticket}/estado", data={"estado": "Verificada"}, follow_redirects=True)
    assert "Transición no permitida" in r.text
    assert db.session.get(TicketRemediacion, t.id_ticket).estado == "Abierta"
    assert Bitacora.query.filter_by(accion="Transición rechazada").count() == 1


def test_cp25_remediacion_sin_tecnico(admin):
    """CP-25: no se puede pasar a En Remediacion sin técnico asignado."""
    t = _ticket("En Analisis")
    r = admin.post(f"/tickets/{t.id_ticket}/estado", data={"estado": "En Remediacion"}, follow_redirects=True)
    assert "Debe asignar un técnico" in r.text


def test_cp26_tecnico_ticket_ajeno(client):
    """CP-26 (sin permisos): un Técnico no puede mover un ticket asignado a otro técnico."""
    login(client, "Tecnico")  # Carlos Cardoso
    t = TicketRemediacion.query.filter_by(estado="En Remediacion").filter(
        TicketRemediacion.tecnico.has(email="tecnico2@vulneratrack.local")).first()
    r = client.post(f"/tickets/{t.id_ticket}/estado", data={"estado": "Mitigada"}, follow_redirects=True)
    assert "Solo puede cambiar el estado de los tickets asignados a usted" in r.text
    assert db.session.get(TicketRemediacion, t.id_ticket).estado == "En Remediacion"


def test_cp27_tecnico_mitiga_su_ticket(client):
    """CP-27: el Técnico asignado marca su ticket como Mitigada."""
    login(client, "Tecnico")
    t = TicketRemediacion.query.filter_by(estado="En Remediacion").filter(
        TicketRemediacion.tecnico.has(email="tecnico@vulneratrack.local")).first()
    client.post(f"/tickets/{t.id_ticket}/estado", data={"estado": "Mitigada", "notas": "Parche aplicado"})
    assert db.session.get(TicketRemediacion, t.id_ticket).estado == "Mitigada"


def test_cp28_asignar_tecnico_y_fecha(admin):
    """CP-28: asignar técnico con fecha límite futura."""
    t = _ticket("En Analisis")
    tec = Usuario.query.filter_by(email="tecnico@vulneratrack.local").one()
    fecha = (date.today() + timedelta(days=5)).isoformat()
    r = admin.post(f"/tickets/{t.id_ticket}/asignar", data={"id_tecnico_asignado": tec.id_usuario, "fecha_limite": fecha}, follow_redirects=True)
    assert "asignado a Carlos Cardoso" in r.text
    t = db.session.get(TicketRemediacion, t.id_ticket)
    assert t.id_tecnico_asignado == tec.id_usuario and t.fecha_limite.isoformat() == fecha


def test_cp29_fecha_limite_pasada(admin):
    """CP-29 (límite): una fecha límite anterior a hoy debe rechazarse."""
    t = _ticket("En Analisis")
    tec = Usuario.query.filter_by(email="tecnico@vulneratrack.local").one()
    ayer = (date.today() - timedelta(days=1)).isoformat()
    r = admin.post(f"/tickets/{t.id_ticket}/asignar", data={"id_tecnico_asignado": tec.id_usuario, "fecha_limite": ayer}, follow_redirects=True)
    assert "no puede ser anterior" in r.text
    assert db.session.get(TicketRemediacion, t.id_ticket).fecha_limite.isoformat() != ayer


def test_cp30_riesgo_aceptado_sin_justificacion(client):
    """CP-30: aceptar riesgo requiere justificación (CISO)."""
    login(client, "CISO")
    t = _ticket("En Analisis")
    r = client.post(f"/tickets/{t.id_ticket}/estado", data={"estado": "Riesgo Aceptado", "notas": ""}, follow_redirects=True)
    assert "Debe justificar" in r.text
    r = client.post(f"/tickets/{t.id_ticket}/estado", data={"estado": "Riesgo Aceptado", "notas": "Sistema legado, se retira en Q1"}, follow_redirects=True)
    assert db.session.get(TicketRemediacion, t.id_ticket).estado == "Riesgo Aceptado"


# =====================================================================
# F5. Dashboard — RF-07
# =====================================================================
def test_cp31_dashboard_refleja_cambios(admin):
    """CP-31: el contador de abiertas aumenta al registrar un hallazgo."""
    antes = admin.get("/api/metricas").json["abiertas"]
    _subir(admin, "hallazgos_validos.csv")
    despues = admin.get("/api/metricas").json
    assert despues["abiertas"] == antes + 4
    assert sum(despues["distribucion"].values()) == despues["abiertas"] - 0  # todas las abiertas tienen severidad


# =====================================================================
# F6. Auditoría y reportes — RF-08 / RF-09 / RNF-04
# =====================================================================
def test_cp32_exportar_csv(admin):
    """CP-32: exportar bitácora a CSV."""
    admin.post("/activos/nuevo", data=NUEVO)
    r = admin.get("/reportes/exportar/csv")
    assert r.status_code == 200 and r.mimetype == "text/csv"
    texto = r.data.decode("utf-8-sig")
    assert texto.splitlines()[0].startswith("Timestamp (UTC),Usuario,Acción realizada")
    assert "Registró activo" in texto


def test_cp33_exportar_pdf(admin):
    """CP-33: exportar bitácora a PDF válido."""
    r = admin.get("/reportes/exportar/pdf")
    assert r.status_code == 200 and r.mimetype == "application/pdf" and r.data[:4] == b"%PDF"
    assert Bitacora.query.filter_by(accion="Exportó reporte PDF").count() == 1


def test_cp34_filtro_mismo_dia(admin):
    """CP-34 (límite): filtrar Desde = Hasta = hoy debe mostrar los eventos de hoy."""
    hoy = datetime.utcnow().date().isoformat()
    r = admin.get(f"/reportes/?desde={hoy}&hasta={hoy}")
    assert "Inició sesión" in r.text  # el login de este mismo día


def test_cp35_rango_invertido(admin):
    """CP-35: rango con Desde > Hasta muestra mensaje de validación."""
    r = admin.get("/reportes/?desde=2026-11-30&hasta=2026-11-01", follow_redirects=True)
    assert "no puede ser posterior" in r.text


def test_cp36_rango_sin_resultados(admin):
    """CP-36: rango sin eventos muestra mensaje de tabla vacía."""
    r = admin.get("/reportes/?desde=2020-01-01&hasta=2020-01-31")
    assert "No hay eventos registrados en el rango seleccionado" in r.text


def test_cp37_tecnico_sin_acceso_reportes(client):
    """CP-37 (sin permisos): un Técnico no puede ver ni exportar reportes; el intento se audita."""
    login(client, "Tecnico")
    assert client.get("/reportes/").status_code == 403
    assert client.get("/reportes/exportar/csv").status_code == 403
    assert Bitacora.query.filter_by(accion="Acceso denegado").count() == 2


# =====================================================================
# F7. Gestión de usuarios — RF-01
# =====================================================================
def test_cp38_usuario_correo_duplicado(admin):
    """CP-38: no se permiten dos usuarios con el mismo correo (incluso en mayúsculas)."""
    r = admin.post("/usuarios/", data={"nombre_completo": "Otro", "email": "ANALISTA@vulneratrack.local", "password": "Segura123", "rol": "Analista"})
    assert r.status_code == 400 and "Ya existe un usuario" in r.text


def test_cp39_usuario_correo_invalido(admin):
    """CP-39: correo con formato incorrecto."""
    r = admin.post("/usuarios/", data={"nombre_completo": "Otro", "email": "correo-sin-arroba", "password": "Segura123", "rol": "Analista"})
    assert r.status_code == 400 and "formato válido" in r.text


def test_cp40_eliminar_usuario_con_historial(admin):
    """CP-40: eliminar un técnico con historial no debe provocar error 500."""
    tec = Usuario.query.filter_by(email="tecnico@vulneratrack.local").one()
    r = admin.post(f"/usuarios/{tec.id_usuario}/eliminar", follow_redirects=True)
    assert r.status_code == 200
    assert "No se puede eliminar" in r.text or "eliminado" in r.text


# =====================================================================
# Pruebas no funcionales
# =====================================================================
def test_nf01_passwords_hasheadas(app):
    """NF-01 (seguridad): ninguna contraseña se guarda en texto plano."""
    import seed
    planas = {u[2] for u in seed.USUARIOS}
    for u in Usuario.query.all():
        assert u.password_hash.startswith(("scrypt:", "pbkdf2:"))
        assert all(p not in u.password_hash for p in planas)


def test_nf02_rutas_protegidas_sin_sesion(client):
    """NF-02 (seguridad): toda ruta interna redirige al login sin sesión."""
    for ruta in ["/dashboard", "/activos/", "/hallazgos/", "/tickets/", "/reportes/", "/usuarios/", "/api/metricas"]:
        r = client.get(ruta)
        assert r.status_code == 302 and "/login" in r.location, ruta


def test_nf03_csrf(app, client):
    """NF-03 (seguridad): un POST sin token CSRF es rechazado."""
    app.config["WTF_CSRF_ENABLED"] = True
    r = client.post("/login", data={"email": "admin@vulneratrack.local", "password": "Admin123!"})
    assert r.status_code == 400


def test_nf04_redireccion_abierta(client):
    """NF-04 (seguridad): el parámetro next no debe redirigir a sitios externos."""
    r = client.post("/login?next=https://sitio-malicioso.com", data={"email": "admin@vulneratrack.local", "password": "Admin123!"})
    assert r.status_code == 302
    assert "sitio-malicioso.com" not in r.location


def test_nf05_rendimiento_basico(admin):
    """NF-05 (rendimiento): Dashboard y tablero responden en < 1.5 s con 300 activos y 1 500 tickets."""
    vulns = Vulnerabilidad.query.all()
    for i in range(300):
        db.session.add(Activo(nombre_host=f"carga-{i}", direccion_ip=f"10.10.{i // 250}.{i % 250 + 1}", sistema_operativo="Linux", criticidad="Media"))
    db.session.flush()
    activos = Activo.query.filter(Activo.nombre_host.like("carga-%")).all()
    for i in range(1500):
        db.session.add(TicketRemediacion(id_activo=activos[i % 300].id_activo, id_vulnerabilidad=vulns[i % len(vulns)].id_vulnerabilidad, estado="Abierta"))
    db.session.commit()
    for ruta in ["/dashboard", "/api/metricas", "/activos/", "/tickets/"]:
        t0 = time.perf_counter()
        r = admin.get(ruta)
        dt = time.perf_counter() - t0
        print(f"{ruta}: {dt * 1000:.0f} ms")
        assert r.status_code == 200 and dt < 1.5, (ruta, dt)


def test_cp41_cvss_valor_especial_nan(admin):
    """CP-41 (condición especial): un CVSS 'NaN' en el CSV debe rechazarse sin error 500."""
    datos = b"codigo_cve,titulo,descripcion,puntaje_cvss,direccion_ip\nCVE-2026-7780,Valor NaN,,NaN,192.168.1.20\n"
    r = _subir(admin, "nan.csv", datos)
    assert r.status_code == 200
    assert "0 de 1 hallazgos registrados, 1 rechazados" in r.text
