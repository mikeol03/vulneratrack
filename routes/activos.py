from flask import Blueprint, flash, redirect, render_template, request, url_for
from sqlalchemy import or_

from models import CRITICIDADES, Activo, db
from security import permiso_requerido
from services import ValidacionError, registrar_evento, validar_activo

bp = Blueprint("activos", __name__, url_prefix="/activos")


@bp.route("/")
@permiso_requerido("activos.ver")
def lista():
    q = request.args.get("q", "").strip()
    consulta = Activo.query
    if q:
        patron = f"%{q}%"
        consulta = consulta.filter(
            or_(
                Activo.nombre_host.ilike(patron),
                Activo.direccion_ip.ilike(patron),
                Activo.sistema_operativo.ilike(patron),
                Activo.criticidad.ilike(patron),
            )
        )
    activos = consulta.order_by(Activo.id_activo).all()
    return render_template("activos/lista.html", activos=activos, q=q)


@bp.route("/nuevo", methods=["GET", "POST"])
@permiso_requerido("activos.editar")
def nuevo():
    if request.method == "POST":
        try:
            datos = validar_activo(request.form)
        except ValidacionError as e:
            flash(str(e), "danger")
            return render_template("activos/form.html", activo=None, form=request.form, criticidades=CRITICIDADES), 400
        activo = Activo(**datos)
        db.session.add(activo)
        db.session.flush()
        registrar_evento("Registró activo", f"{activo.codigo} {activo.nombre_host} ({activo.direccion_ip})", commit=False)
        db.session.commit()
        flash(f"Activo {activo.codigo} registrado correctamente.", "success")
        return redirect(url_for("activos.lista"))
    return render_template("activos/form.html", activo=None, form={}, criticidades=CRITICIDADES)


@bp.route("/<int:id_activo>/editar", methods=["GET", "POST"])
@permiso_requerido("activos.editar")
def editar(id_activo):
    activo = db.get_or_404(Activo, id_activo)
    if request.method == "POST":
        try:
            datos = validar_activo(request.form, activo_id=activo.id_activo)
        except ValidacionError as e:
            flash(str(e), "danger")
            return render_template("activos/form.html", activo=activo, form=request.form, criticidades=CRITICIDADES), 400
        for k, v in datos.items():
            setattr(activo, k, v)
        registrar_evento("Actualizó activo", f"{activo.codigo} {activo.nombre_host}", commit=False)
        db.session.commit()
        flash(f"Activo {activo.codigo} actualizado.", "success")
        return redirect(url_for("activos.lista"))
    return render_template("activos/form.html", activo=activo, form=activo.__dict__, criticidades=CRITICIDADES)


@bp.route("/<int:id_activo>/eliminar", methods=["POST"])
@permiso_requerido("activos.eliminar")
def eliminar(id_activo):
    activo = db.get_or_404(Activo, id_activo)
    if activo.tickets:
        flash(
            f"No se puede eliminar {activo.codigo}: tiene {len(activo.tickets)} ticket(s) de remediación asociados.",
            "danger",
        )
        return redirect(url_for("activos.lista"))
    codigo, host = activo.codigo, activo.nombre_host
    db.session.delete(activo)
    registrar_evento("Eliminó activo", f"{codigo} {host}", commit=False)
    db.session.commit()
    flash(f"Activo {codigo} eliminado.", "success")
    return redirect(url_for("activos.lista"))
