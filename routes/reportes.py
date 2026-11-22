import csv
import io
from datetime import datetime, timedelta

from flask import Blueprint, Response, flash, redirect, render_template, request, url_for

from models import Bitacora, TicketRemediacion
from security import permiso_requerido
from services import ValidacionError, registrar_evento

bp = Blueprint("reportes", __name__, url_prefix="/reportes")


def _rango():
    """Lee 'desde' y 'hasta' (AAAA-MM-DD). Ambos inclusivos. Por defecto últimos 30 días."""
    hoy = datetime.utcnow().date()
    try:
        desde = datetime.strptime(request.args.get("desde") or str(hoy - timedelta(days=30)), "%Y-%m-%d")
        hasta = datetime.strptime(request.args.get("hasta") or str(hoy), "%Y-%m-%d")
    except ValueError:
        raise ValidacionError("Las fechas deben tener formato AAAA-MM-DD.")
    if desde > hasta:
        raise ValidacionError("La fecha 'Desde' no puede ser posterior a la fecha 'Hasta'.")
    return desde, hasta


def _fin_dia(hasta):
    """'Hasta' es inclusivo: se toma hasta el inicio del día siguiente (exclusivo)."""
    return hasta + timedelta(days=1)


def _eventos(desde, hasta):
    consulta = Bitacora.query.filter(Bitacora.fecha_registro >= desde, Bitacora.fecha_registro < _fin_dia(hasta))
    texto = request.args.get("q", "").strip()
    if texto:
        p = f"%{texto}%"
        consulta = consulta.filter(
            Bitacora.usuario_txt.ilike(p) | Bitacora.accion.ilike(p) | Bitacora.detalle.ilike(p)
        )
    return consulta.order_by(Bitacora.fecha_registro.desc()).all()


def _tickets():
    return TicketRemediacion.query.order_by(TicketRemediacion.id_ticket).all()


@bp.route("/")
@permiso_requerido("reportes.ver")
def index():
    try:
        desde, hasta = _rango()
    except ValidacionError as e:
        flash(str(e), "danger")
        return redirect(url_for("reportes.index"))
    eventos = _eventos(desde, hasta)
    registrar_evento("Consultó reporte", f"Bitácora {desde:%Y-%m-%d} a {hasta:%Y-%m-%d}")
    return render_template(
        "reportes/index.html", eventos=eventos, desde=desde.date(), hasta=hasta.date(), q=request.args.get("q", "")
    )


@bp.route("/exportar/<formato>")
@permiso_requerido("reportes.ver")
def exportar(formato):
    tipo = request.args.get("tipo", "bitacora")
    try:
        desde, hasta = _rango()
    except ValidacionError as e:
        flash(str(e), "danger")
        return redirect(url_for("reportes.index"))

    if tipo == "tickets":
        encabezados = ["Ticket", "CVE", "Severidad", "CVSS", "Activo", "IP", "Estado", "Técnico", "Creación", "Límite"]
        filas = [
            [
                f"#{t.id_ticket}",
                t.vulnerabilidad.codigo_cve,
                t.vulnerabilidad.nivel_severidad,
                str(t.vulnerabilidad.puntaje_cvss),
                t.activo.nombre_host,
                t.activo.direccion_ip,
                t.estado,
                t.tecnico.nombre_completo if t.tecnico else "Sin asignar",
                t.fecha_creacion.strftime("%Y-%m-%d"),
                str(t.fecha_limite or ""),
            ]
            for t in _tickets()
        ]
        titulo = "Reporte de riesgo - Tickets de remediación"
    else:
        encabezados = ["Timestamp (UTC)", "Usuario", "Acción realizada", "IP de origen", "Detalle"]
        filas = [
            [e.fecha_registro.strftime("%Y-%m-%d %H:%M:%S"), e.usuario_txt, e.accion, e.ip_origen or "", e.detalle or ""]
            for e in _eventos(desde, hasta)
        ]
        titulo = f"Bitácora de auditoría {desde:%Y-%m-%d} a {hasta:%Y-%m-%d}"

    nombre = f"vulneratrack_{tipo}_{datetime.utcnow():%Y%m%d_%H%M%S}"
    if formato == "csv":
        registrar_evento("Exportó reporte CSV", titulo)
        buf = io.StringIO()
        w = csv.writer(buf)
        w.writerow(encabezados)
        w.writerows(filas)
        return Response(
            "﻿" + buf.getvalue(),
            mimetype="text/csv; charset=utf-8",
            headers={"Content-Disposition": f"attachment; filename={nombre}.csv"},
        )
    if formato == "pdf":
        registrar_evento("Exportó reporte PDF", titulo)
        return Response(
            _pdf(titulo, encabezados, filas),
            mimetype="application/pdf",
            headers={"Content-Disposition": f"attachment; filename={nombre}.pdf"},
        )
    if formato == "imprimir":
        return render_template("reportes/imprimir.html", titulo=titulo, encabezados=encabezados, filas=filas)
    flash("Formato de exportación no soportado.", "danger")
    return redirect(url_for("reportes.index"))


def _pdf(titulo, encabezados, filas) -> bytes:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import landscape, letter
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib.units import cm
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=landscape(letter), leftMargin=1.5 * cm, rightMargin=1.5 * cm, topMargin=1.5 * cm)
    estilos = getSampleStyleSheet()
    celda = estilos["BodyText"]
    celda.fontSize = 8
    celda.leading = 10
    contenido = [
        Paragraph("<b>VulneraTrack</b> — " + titulo, estilos["Title"]),
        Paragraph(f"Generado: {datetime.utcnow():%Y-%m-%d %H:%M:%S} UTC · Registros: {len(filas)}", estilos["Normal"]),
        Spacer(1, 12),
    ]
    datos = [encabezados] + [[Paragraph(str(c), celda) for c in f] for f in filas]
    tabla = Table(datos, repeatRows=1)
    tabla.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#5b3fd6")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTSIZE", (0, 0), (-1, 0), 9),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#999999")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f1eefc")]),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]
        )
    )
    contenido.append(tabla)
    doc.build(contenido)
    return buf.getvalue()
