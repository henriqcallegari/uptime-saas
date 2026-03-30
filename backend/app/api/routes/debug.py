from fastapi import APIRouter
from app.services.alert_service import send_telegram

router = APIRouter(prefix="/debug", tags=["Debug"])

@router.get("/test-alert")
async def test_alert():
    await send_telegram("🚀 Teste manual de alerta funcionando!")
    return {"status": "alerta enviado"}
