from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session
from sqlalchemy import func, Integer
from datetime import datetime, timedelta

from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from app.core.database import get_db
from app.models.monitor import Monitor
from app.models.project import Project
from app.models.check_log import CheckLog
from app.models.incident import Incident

templates = Jinja2Templates(directory="app/templates")

# ✅ PREFIXO ADICIONADO
router = APIRouter(prefix="/status", tags=["Public"])


@router.get("/{token}", response_class=HTMLResponse)
def public_status_page(token: str, request: Request, db: Session = Depends(get_db)):

    # 🔥 AGORA BUSCA PROJETO (CORRETO)
    projeto = db.query(Project).filter(Project.public_token == token).first()

    if not projeto:
        return HTMLResponse("Página não encontrada", status_code=404)

    lista_monitores = (
        db.query(Monitor)
        .filter(Monitor.project_id == projeto.id)
        .all()
    )

    monitores_processados = []

    for m in lista_monitores:

        # ==========================
        # 📊 Estatísticas gerais
        # ==========================
        stats = (
            db.query(
                func.count(CheckLog.id).label("total"),
                func.sum(CheckLog.status.cast(Integer)).label("success"),
                func.avg(CheckLog.response_time).label("avg")
            )
            .filter(CheckLog.monitor_id == m.id)
            .first()
        )

        total = stats.total or 0
        success = stats.success or 0
        avg = stats.avg or 0

        uptime = round((success / total) * 100, 2) if total else 0
        status_atual = success > 0 and total > 0

        # ==========================
        # 📜 Timeline 24h
        # ==========================
        agora = datetime.utcnow()
        inicio_periodo = agora - timedelta(hours=24)

        logs = (
            db.query(CheckLog)
            .filter(CheckLog.monitor_id == m.id)
            .filter(CheckLog.checked_at >= inicio_periodo)
            .order_by(CheckLog.checked_at.asc())
            .all()
        )

        blocos = []
        intervalo = timedelta(minutes=5)

        for i in range(288):
            bloco_inicio = inicio_periodo + i * intervalo
            bloco_fim = bloco_inicio + intervalo

            checks_bloco = [
                log.status for log in logs
                if bloco_inicio <= log.checked_at < bloco_fim
            ]

            if not checks_bloco:
                blocos.append("none")
            elif all(checks_bloco):
                blocos.append("up")
            else:
                blocos.append("down")

        # ==========================
        # 📆 SLA MENSAL
        # ==========================
        inicio_mes = datetime(agora.year, agora.month, 1)

        incidentes_mes = (
            db.query(Incident)
            .filter(Incident.monitor_id == m.id)
            .filter(Incident.started_at >= inicio_mes)
            .all()
        )

        downtime_total = timedelta()

        for inc in incidentes_mes:
            if inc.ended_at:
                downtime_total += (inc.ended_at - inc.started_at)
            else:
                downtime_total += (agora - inc.started_at)

        tempo_total_mes = agora - inicio_mes

        if tempo_total_mes.total_seconds() > 0:
            sla = round(
                ((tempo_total_mes - downtime_total).total_seconds()
                 / tempo_total_mes.total_seconds()) * 100,
                4
            )
        else:
            sla = 100.0

        # ==========================
        # 📜 Incidentes reais
        # ==========================
        incidentes = (
            db.query(Incident)
            .filter(Incident.monitor_id == m.id)
            .order_by(Incident.started_at.desc())
            .limit(5)
            .all()
        )

        monitores_processados.append({
            "name": m.name,
            "url": m.url,
            "uptime": uptime,
            "response": int(avg),
            "status": status_atual,
            "timeline": blocos,
            "incidentes": incidentes,
            "sla": sla
        })

    return templates.TemplateResponse(
        "public_status.html",
        {
            "request": request,
            "monitores": monitores_processados
        }
    )
