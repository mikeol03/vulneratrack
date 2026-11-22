from flask import Blueprint, flash, g, redirect, render_template, request, session, url_for

from models import Usuario
from security import esta_bloqueado, limpiar_fallos, login_required, registrar_fallo
from services import registrar_evento

bp = Blueprint("auth", __name__)

MSG_INVALIDO = "Usuario o contraseña inválidos."


@bp.route("/")
def index():
    return redirect(url_for("dashboard.index") if g.usuario else url_for("auth.login"))


@bp.route("/login", methods=["GET", "POST"])
def login():
    if g.usuario:
        return redirect(url_for("dashboard.index"))
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not email or not password:
            flash("Ingrese su correo electrónico y contraseña.", "danger")
            return render_template("login.html", email=email), 400

        bloqueo = esta_bloqueado(email)
        if bloqueo:
            flash("Cuenta bloqueada temporalmente por intentos fallidos. Intente más tarde.", "danger")
            return render_template("login.html", email=email), 429

        usuario = Usuario.query.filter_by(email=email).first()
        if usuario is None or not usuario.check_password(password):
            registrar_fallo(email)
            registrar_evento("Intento de inicio de sesión fallido", f"Correo: {email[:80]}", usuario_txt="anónimo")
            flash(MSG_INVALIDO, "danger")
            return render_template("login.html", email=email), 401

        limpiar_fallos(email)
        session.clear()
        session.permanent = True
        session["user_id"] = usuario.id_usuario
        registrar_evento("Inició sesión", "Acceso al sistema", usuario=usuario)
        return redirect(_destino_seguro(request.args.get("next")))
    return render_template("login.html")


def _destino_seguro(destino):
    """Evita redirección abierta: solo se aceptan rutas internas relativas (ej. /tickets/)."""
    if destino and destino.startswith("/") and not destino.startswith("//") and "\\" not in destino:
        return destino
    return url_for("dashboard.index")


@bp.route("/logout", methods=["POST"])
@login_required
def logout():
    registrar_evento("Cerró sesión", "Salida del sistema")
    session.clear()
    flash("Sesión cerrada correctamente.", "success")
    return redirect(url_for("auth.login"))


@bp.route("/recuperar", methods=["GET", "POST"])
def recuperar():
    if request.method == "POST":
        email = request.form.get("email", "")[:120]
        registrar_evento("Solicitó recuperación de contraseña", f"Correo: {email}", usuario_txt="anónimo")
        # Mensaje neutro: no revela si el correo existe (evita enumeración de usuarios).
        flash(
            "Si el correo está registrado, el Administrador recibirá su solicitud para restablecer la contraseña.",
            "info",
        )
        return redirect(url_for("auth.login"))
    return render_template("recuperar.html")
