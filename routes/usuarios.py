import re

from flask import Blueprint, flash, g, redirect, render_template, request, url_for

from models import ROLES, Usuario, db
from security import permiso_requerido
from services import registrar_evento

bp = Blueprint("usuarios", __name__, url_prefix="/usuarios")

EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[a-zA-Z]{2,}$")


@bp.route("/", methods=["GET", "POST"])
@permiso_requerido("usuarios.gestionar")
def lista():
    if request.method == "POST":
        nombre = request.form.get("nombre_completo", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        rol = request.form.get("rol", "")
        error = None
        if not nombre or not email or not password:
            error = "Nombre, correo y contraseña son obligatorios."
        elif not EMAIL_REGEX.match(email):
            error = "El correo electrónico no tiene un formato válido."
        elif len(password) < 8:
            error = "La contraseña debe tener al menos 8 caracteres."
        elif rol not in ROLES:
            error = "Seleccione un rol válido."
        elif Usuario.query.filter_by(email=email).first():
            error = f"Ya existe un usuario registrado con el correo {email}."
        if error:
            flash(error, "danger")
            return render_template("usuarios/lista.html", usuarios=_todos(), roles=ROLES, form=request.form), 400
        u = Usuario(nombre_completo=nombre, email=email, rol=rol)
        u.set_password(password)
        db.session.add(u)
        registrar_evento("Registró usuario", f"{email} ({rol})", commit=False)
        db.session.commit()
        flash(f"Usuario {email} creado con rol {rol}.", "success")
        return redirect(url_for("usuarios.lista"))
    return render_template("usuarios/lista.html", usuarios=_todos(), roles=ROLES, form={})


@bp.route("/<int:id_usuario>/eliminar", methods=["POST"])
@permiso_requerido("usuarios.gestionar")
def eliminar(id_usuario):
    u = db.get_or_404(Usuario, id_usuario)
    if u.id_usuario == g.usuario.id_usuario:
        flash("No puede eliminar su propia cuenta.", "danger")
        return redirect(url_for("usuarios.lista"))
    from models import AuditoriaTicket

    if AuditoriaTicket.query.filter_by(id_usuario=u.id_usuario).first():
        flash(
            f"No se puede eliminar a {u.email}: tiene registros en la auditoría de tickets. "
            "Por trazabilidad (RNF-04) el historial debe conservarse.",
            "danger",
        )
        return redirect(url_for("usuarios.lista"))
    email = u.email
    db.session.delete(u)
    registrar_evento("Eliminó usuario", email, commit=False)
    db.session.commit()
    flash(f"Usuario {email} eliminado.", "success")
    return redirect(url_for("usuarios.lista"))


def _todos():
    return Usuario.query.order_by(Usuario.id_usuario).all()
