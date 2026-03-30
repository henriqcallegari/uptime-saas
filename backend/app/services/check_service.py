import httpx
import time


async def check_http(url: str):
    start = time.time()

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get(url)

        response_time = round((time.time() - start) * 1000)

        if response.status_code < 400:
            return True, response_time
        else:
            return False, response_time

    except Exception:
        response_time = round((time.time() - start) * 1000)
        return False, response_time

