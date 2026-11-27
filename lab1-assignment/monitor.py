# monitor.py
import asyncio
import time
from datetime import datetime

import httpx

SERVICES = {
    "8001": "http://127.0.0.1:8001/health",
    "8002": "http://127.0.0.1:8002/health",
    "8003": "http://127.0.0.1:8003/health",
}

CHECK_INTERVAL = 2.0     # seconds between rounds
TIMEOUT = 1.5            # max wait for a reply
SLOW_THRESHOLD = 0.5     # more than 500 ms = SLOW
FAILS_BEFORE_DOWN = 3    # consecutive failures before DOWN

# consecutive failure counter per service
fail_counts = {name: 0 for name in SERVICES}


async def check(client: httpx.AsyncClient, name: str, url: str) -> str:
    start = time.perf_counter()
    try:
        response = await client.get(url, timeout=TIMEOUT)
        elapsed = time.perf_counter() - start
        ok = response.status_code == 200
    except httpx.HTTPError:
        ok = False

    if not ok:
        fail_counts[name] += 1
        if fail_counts[name] >= FAILS_BEFORE_DOWN:
            return f"{name}: DOWN"
        return f"{name}: MISSED ({fail_counts[name]}/{FAILS_BEFORE_DOWN})"

    # success: reset the counter
    fail_counts[name] = 0
    ms = elapsed * 1000
    if elapsed > SLOW_THRESHOLD:
        return f"{name}: SLOW ({ms:.0f} ms)"
    return f"{name}: UP ({ms:.0f} ms)"


async def main():
    async with httpx.AsyncClient() as client:
        while True:
            round_start = time.perf_counter()

            results = await asyncio.gather(
                *(check(client, n, u) for n, u in SERVICES.items())
            )

            timestamp = datetime.now().strftime("%H:%M:%S")
            print(f"[{timestamp}] " + " | ".join(results), flush=True)

            elapsed = time.perf_counter() - round_start
            await asyncio.sleep(max(0, CHECK_INTERVAL - elapsed))


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nMonitor stopped.")