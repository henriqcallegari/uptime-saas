import asyncio
from fastapi import FastAPI

from app.workers.monitor_worker import run_checks
from app.core.init_db import init_db
from app.api.routes.auth import router as auth_router
from app.api.routes.projects import router as project_router
from app.api.routes.monitors import router as monitor_router
from app.api.routes import public
from app.api.routes.debug import router as debug_router  # 👈 NOVO

app = FastAPI(title="Uptime SaaS API")


@app.on_event("startup")
async def startup_event():
    print("🔥 STARTUP EXECUTANDO")

    init_db()

    asyncio.create_task(run_checks())


app.include_router(auth_router)
app.include_router(project_router)
app.include_router(monitor_router)
app.include_router(public.router)
app.include_router(debug_router)  # 👈 NOVO


@app.get("/")
def health():
    return {"status": "ok"}
