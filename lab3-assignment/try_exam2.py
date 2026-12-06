# try_exam2.py
import time
import httpx

exam = {
    "id": "ex-retry-1",
    "course": "BSWE4123",
    "date": "2026-12-21",
    "start": 9,
    "end": 11,
    "students": 40,
}

start = time.perf_counter()
r = httpx.post("http://127.0.0.1:8200/exams", json=exam, timeout=30)
print(r.status_code, r.json(), f"({time.perf_counter() - start:.1f}s)")