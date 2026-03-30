import httpx
from datetime import datetime
from app.core import config

async def send_telegram(message: str):
    if not config.TELEGRAM_BOT_TOKEN or not config.TELEGRAM_CHAT_ID:
        return  # evita erro se não configurado

    url = f"https://api.telegram.org/bot{config.TELEGRAM_BOT_TOKEN}/sendMessage"

    async with httpx.AsyncClient() as client:
        await client.post(url, json={
            "chat_id": config.TELEGRAM_CHAT_ID,
            "text": message
        })


async def send_down_alert(monitor):
    message = (
        f"🚨 {monitor.name} caiu!\n"
        f"URL: {monitor.url}\n"
        f"Hora: {datetime.utcnow().strftime('%d/%m %H:%M:%S UTC')}"
    )
    await send_telegram(message)


async def send_recovery_alert(monitor, duration_seconds):
    message = (
        f"✅ {monitor.name} recuperado!\n"
        f"URL: {monitor.url}\n"
        f"Downtime: {duration_seconds}s"
    )
    await send_telegram(message)
