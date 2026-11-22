from datetime import date, datetime

from flask import Blueprint, flash, g, redirect, render_template, request, url_for

from models import ESTADOS, Activo, TicketRemediacion, Usuario, Vulnerabilidad, db
from security import permiso_requerido
from services import TRANSICIONES, ValidacionError, cambiar_estado, crear_ticket, registrar_evento

bp = Blueprint("tickets", __name__, url_prefix="/tickets")


def _tecnicos():
    return Usuario.query.filter_by(rol="Tecnico").order_by(Usuario.nombre_completo).all()


@bp.route("/")
@permiso_requerido("tickets.ver")
def tablero():
    consulta = TicketRemediacion.query
    if request.args.get("mios") == "1":
        consulta = consulta.filter_by(id_tecnico_asignado=g.usuario.id_usuario)
    tickets = consulta.order_by(TicketRemediacion.id_ticket).all()
    columnas = {e: [t for t in tickets if t.estado == e] for e in ESTADOS}
    return render_template(
        "tickets/tablero.html", columnas=columnas, transiciones=TRANSICIONES, hoy=date.today()
    )


@bp.route("/nuevo", methods=["GET", "POST"])
@permiso_requerido("tickets.gestionar")
def nuevo():
    activos = Activo.query.order_by(Activo.nombre_host).all()
    vulns = Vulnerabilidad.query.order_by(Vulnerabilidad.codigo_cve).all()
    if request.method == "POST":
        try:
            activo = db.session.get(Activo, request.form.get("id_activo", type=int) or 0)
            vuln = db.session.get(Vulnerabilidad, request.form.get("id_vulnerabilidad", type=int) or 0)
            if not activo or not vuln:
                raise ValidacionError("Seleccione un activo y una vulnerabilidad existentes.")
            tecnico_id = request.form.get("id_tecnico_asignado", type=int) or None
            fecha_limite = _parse_fecha(request.form.get("fecha_limite"))
            ticket = crear_ticket(activo, vuln, g.usuario, tecnico_id, fecha_limite, notas="Ticket creado manualmente")
            registrar_evento("Creó ticket", f"Ticket #{ticket.id_ticket} {vuln.codigo_cve} en {activo.nombre_host}", commit=False)
            db.session.commit()
        except ValidacionError as e:
            db.session.rollback()
            flash(str(e), "danger")
            return render_template("tickets/nuevo.html", activos=activos, vulns=vulns, tecnicos=_tecnicos()), 400
        flash(f"Ticket #{ticket.id_ticket} creado.", "success")
        return redirect(url_for("tickets.tablero"))
    return render_template("tickets/nuevo.html", activos=activos, vulns=vulns, tecnicos=_tecnicos())


@bp.route("/<int:id_ticket>")
@permiso_requerido("tickets.ver")
def detalle(id_ticket):
    ticket = db.get_or_404(TicketRemediacion, id_ticket)
    return render_template(
        "tickets/detalle.html",
        t=ticket,
        estados=ESTADOS,
        transiciones=TRANSICIONES,
        tecnicos=_tecnicos(),
        hoy=date.today(),
    )


@bp.route("/<int:id_ticket>/estado", methods=["POST"])
@permiso_requerido("tickets.cambiar_estado")
def estado(id_ticket):
    ticket = db.get_or_404(TicketRemediacion, id_ticket)
    nuevo = request.form.get("estado", "")
    notas = request.form.get("notas", "")
    try:
        anterior = ticket.estado
        cambiar_estado(ticket, nuevo, g.usuario, notas)
        flash(f"Ticket #{ticket.id_ticket}: {anterior} → {nuevo}.", "success")
    except ValidacionError as e:
        db.session.rollback()
        registrar_evento("Transición rechazada", f"Ticket #{ticket.id_ticket}: {ticket.estado} → {nuevo}")
        flash(str(e), "danger")
    return redirect(request.form.get("volver") or url_for("tickets.detalle", id_ticket=id_ticket))


@bp.route("/<int:id_ticket>/asignar", methods=["POST"])
@permiso_requerido("tickets.gestionar")
def asignar(id_ticket):
    ticket = db.get_or_404(TicketRemediacion, id_ticket)
    try:
        tecnico_id = request.form.get("id_tecnico_asignado", type=int)
        tecnico = db.session.get(Usuario, tecnico_id or 0)
        if not tecnico or tecnico.rol != "Tecnico":
            raise ValidacionError("Seleccione un usuario con rol Técnico.")
        fecha = _parse_fecha(request.form.get("fecha_limite"))
        ticket.id_tecnico_asignado = tecnico.id_usuario
        if fecha:
            ticket.fecha_limite = fecha
        registrar_evento(
            "Asignó técnico",
            f"Ticket #{ticket.id_ticket} → {tecnico.nombre_completo} (límite {ticket.fecha_limite})",
            commit=False,
        )
        db.session.commit()
        flash(f"Ticket #{ticket.id_ticket} asignado a {tecnico.nombre_completo}.", "success")
    except ValidacionError as e:
        db.session.rollback()
        flash(str(e), "danger")
    return redirect(url_for("tickets.detalle", id_ticket=id_ticket))


def _parse_fecha(valor):
    if not valor:
        return None
    try:
        fecha = datetime.strptime(valor, "%Y-%m-%d").date()
    except ValueError:
        raise ValidacionError("La fecha límite no tiene un formato válido (AAAA-MM-DD).")
    if fecha < date.today():
        raise ValidacionError("La fecha límite no puede ser anterior a la fecha actual.")
    return fecha
