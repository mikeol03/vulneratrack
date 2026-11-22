from datetime import datetime

from flask import Blueprint, jsonify, render_template
from sqlalchemy import func

from models import ESTADOS, ESTADOS_CERRADOS, Activo, TicketRemediacion, Vulnerabilidad, db
from security import permiso_requerido

bp = Blueprint("dashboard", __name__)


def calcular_metricas() -> dict:
    """RF-07: métricas en tiempo real calculadas directamente sobre la BD."""
    abiertos_q = TicketRemediacion.query.filter(TicketRemediacion.estado.notin_(ESTADOS_CERRADOS))
    abiertas = abiertos_q.count()
    cerradas = TicketRemediacion.query.filter(TicketRemediacion.estado.in_(ESTADOS_CERRADOS)).count()
    criticas = (
        abiertos_q.join(Vulnerabilidad).filter(Vulnerabilidad.nivel_severidad == "Critica").count()
    )

    # Distribución por severidad de los tickets abiertos
    dist_rows = (
        db.session.query(Vulnerabilidad.nivel_severidad, func.count(TicketRemediacion.id_ticket))
        .join(TicketRemediacion)
        .filter(TicketRemediacion.estado.notin_(ESTADOS_CERRADOS))
        .group_by(Vulnerabilidad.nivel_severidad)
        .all()
    )
    dist = {"Critica": 0, "Alta": 0, "Media": 0, "Baja": 0}
    for sev, n in dist_rows:
        if sev in dist:
            dist[sev] = n

    # Top 5 activos con más tickets abiertos
    top = (
        db.session.query(Activo.nombre_host, func.count(TicketRemediacion.id_ticket).label("n"))
        .join(TicketRemediacion)
        .filter(TicketRemediacion.estado.notin_(ESTADOS_CERRADOS))
        .group_by(Activo.id_activo, Activo.nombre_host)
        .order_by(func.count(TicketRemediacion.id_ticket).desc(), Activo.nombre_host)
        .limit(5)
        .all()
    )

    # MTTR: promedio (horas) entre creación y cierre de tickets cerrados
    cerrados = TicketRemediacion.query.filter(TicketRemediacion.fecha_cierre.isnot(None)).all()
    horas = [(t.fecha_cierre - t.fecha_creacion).total_seconds() / 3600 for t in cerrados]
    mttr = round(sum(horas) / len(horas), 1) if horas else 0.0

    por_estado = dict(
        db.session.query(TicketRemediacion.estado, func.count(TicketRemediacion.id_ticket))
        .group_by(TicketRemediacion.estado)
        .all()
    )
    vencidos = abiertos_q.filter(TicketRemediacion.fecha_limite < datetime.utcnow().date()).count()

    return {
        "abiertas": abiertas,
        "cerradas": cerradas,
        "criticas": criticas,
        "mttr_horas": mttr,
        "activos": Activo.query.count(),
        "vencidos": vencidos,
        "distribucion": dist,
        "top_activos": [{"host": h, "total": n} for h, n in top],
        "por_estado": {e: por_estado.get(e, 0) for e in ESTADOS},
        "actualizado": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC"),
    }


@bp.route("/dashboard")
@permiso_requerido("dashboard.ver")
def index():
    return render_template("dashboard.html", m=calcular_metricas())


@bp.route("/api/metricas")
@permiso_requerido("dashboard.ver")
def api_metricas():
    return jsonify(calcular_metricas())
