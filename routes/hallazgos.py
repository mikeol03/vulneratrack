import json

from flask import Blueprint, flash, g, redirect, render_template, request, url_for

from models import Activo, Vulnerabilidad, db
from security import permiso_requerido
from services import ValidacionError, procesar_archivo, registrar_evento, registrar_hallazgo

bp = Blueprint("hallazgos", __name__, url_prefix="/hallazgos")


@bp.route("/", methods=["GET"])
@permiso_requerido("hallazgos.registrar")
def index():
    activos = Activo.query.order_by(Activo.nombre_host).all()
    recientes = Vulnerabilidad.query.order_by(Vulnerabilidad.id_vulnerabilidad.desc()).limit(10).all()
    return render_template("hallazgos/index.html", activos=activos, recientes=recientes, tab=request.args.get("tab", "carga"))


@bp.route("/cargar", methods=["POST"])
@permiso_requerido("hallazgos.registrar")
def cargar():
    archivo = request.files.get("archivo")
    if not archivo or not archivo.filename:
        flash("Seleccione un archivo CSV o JSON para procesar.", "danger")
        return redirect(url_for("hallazgos.index"))
    try:
        resultado = procesar_archivo(archivo.filename, archivo.read(), g.usuario)
    except (ValidacionError, json.JSONDecodeError, UnicodeDecodeError) as e:
        db.session.rollback()
        flash(f"No se pudo procesar el archivo: {e}", "danger")
        return redirect(url_for("hallazgos.index"))
    categoria = "success" if not resultado["errores"] else ("warning" if resultado["creados"] else "danger")
    flash(
        f"Archivo procesado: {resultado['creados']} de {resultado['total']} hallazgos registrados, "
        f"{len(resultado['errores'])} rechazados.",
        categoria,
    )
    activos = Activo.query.order_by(Activo.nombre_host).all()
    recientes = Vulnerabilidad.query.order_by(Vulnerabilidad.id_vulnerabilidad.desc()).limit(10).all()
    return render_template(
        "hallazgos/index.html", activos=activos, recientes=recientes, resultado=resultado, archivo=archivo.filename, tab="carga"
    )


@bp.route("/manual", methods=["POST"])
@permiso_requerido("hallazgos.registrar")
def manual():
    try:
        ticket = registrar_hallazgo(request.form, g.usuario)
        registrar_evento(
            "Registró hallazgo",
            f"{ticket.vulnerabilidad.codigo_cve} en {ticket.activo.nombre_host} (Ticket #{ticket.id_ticket})",
            commit=False,
        )
        db.session.commit()
    except ValidacionError as e:
        db.session.rollback()
        flash(str(e), "danger")
        activos = Activo.query.order_by(Activo.nombre_host).all()
        recientes = Vulnerabilidad.query.order_by(Vulnerabilidad.id_vulnerabilidad.desc()).limit(10).all()
        return render_template(
            "hallazgos/index.html", activos=activos, recientes=recientes, form=request.form, tab="manual"
        ), 400
    v = ticket.vulnerabilidad
    flash(
        f"Hallazgo {v.codigo_cve} registrado (CVSS {v.puntaje_cvss} → severidad {v.nivel_severidad}). "
        f"Se creó el Ticket #{ticket.id_ticket}.",
        "success",
    )
    return redirect(url_for("hallazgos.index", tab="manual"))
