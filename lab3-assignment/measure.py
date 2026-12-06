# measure.py
import sys
import time
import httpx

exam_id = sys.argv[1]   # a new id for each experiment

exam = {
    "id": exam_id,
    "course": "BSWE4123",
    "date": "2026-12-22",
    "start": 9,
    "end": 11,
    "students": 40,
}

start = time.perf_counter()
r = httpx.post("http://127.0.0.1:8200/exams", json=exam, timeout=120)
elapsed = time.perf_counter() - start
print(f"{exam_id}: status={r.status_code} time={elapsed:.1f}s")