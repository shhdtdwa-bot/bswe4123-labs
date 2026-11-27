# service.py
import os
import sys
import time
import asyncio

import uvicorn
from fastapi import FastAPI

app = FastAPI()

# وقت تشغيل الخدمة، منحسب منه كم صار لها شغّالة
START_TIME = time.time()

# تأخير اختياري: منستعمله لاحقاً لنخلّي خدمة بطيئة
HEALTH_DELAY = float(os.getenv("HEALTH_DELAY", "0"))


@app.get("/health")
async def health():
    if HEALTH_DELAY > 0:
        await asyncio.sleep(HEALTH_DELAY)
    return {
        "status": "ok",
        "uptime_seconds": round(time.time() - START_TIME, 2),
    }


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8001
    uvicorn.run(app, host="127.0.0.1", port=port)
