# try_exam.py
import httpx

exam = {
    "id": "ex-1",
    "course": "BSWE4123",
    "date": "2026-12-20",
    "start": 9,
    "end": 11,
    "students": 40,
}

r = httpx.post("http://127.0.0.1:8200/exams", json=exam, timeout=10)
print(r.status_code, r.json())