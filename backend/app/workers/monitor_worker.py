import asyncio
from datetime import datetime

from app.core.database import SessionLocal
from app.models.monitor import Monitor
from app.models.check_log import CheckLog
from app.models.incident import Incident
from app.services.check_service import check_http


async def run_checks():
    await asyncio.sleep(5)

    while True:
        try:
            print("Running monitor checks...", flush=True)

            db = SessionLocal()
            monitors = db.query(Monitor).all()

            print(f"Total monitors: {len(monitors)}", flush=True)

            for monitor in monitors:
                try:
                    print("Checking:", monitor.url, flush=True)

                    is_up, response_time = await check_http(monitor.url)

                    ultimo_log = (
                        db.query(CheckLog)
                        .filter(CheckLog.monitor_id == monitor.id)
                        .order_by(CheckLog.checked_at.desc())
                        .first()
                    )

                    log = CheckLog(
                        monitor_id=monitor.id,
                        status=is_up,
                        response_time=response_time,
                        checked_at=datetime.utcnow(),
                    )

                    db.add(log)

                    # ===============================
                    # 🔴 INCIDENT LOGIC
                    # ===============================
                    if ultimo_log:

                        if ultimo_log.status and not is_up:
                            print("Incident started", flush=True)

                            novo_incidente = Incident(
                                monitor_id=monitor.id,
                                started_at=datetime.utcnow(),
                                resolved=False
                            )
                            db.add(novo_incidente)

                        if not ultimo_log.status and is_up:
                            print("Incident resolved", flush=True)

                            incidente_aberto = (
                                db.query(Incident)
                                .filter(Incident.monitor_id == monitor.id)
                                .filter(Incident.resolved == False)
                                .order_by(Incident.started_at.desc())
                                .first()
                            )

                            if incidente_aberto:
                                incidente_aberto.ended_at = datetime.utcnow()
                                incidente_aberto.resolved = True

                except Exception as e:
                    print(f"❌ Erro no monitor {monitor.url}: {e}", flush=True)

            db.commit()
            db.close()

        except Exception as e:
            print(f"🔥 ERRO GLOBAL NO WORKER: {e}", flush=True)

        # 🔥 IMPORTANTE: sempre dormir, mesmo com erro
        await asyncio.sleep(30)
