# exam_service.py
import logging
import os
import time
from datetime import date as Date

import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, model_validator

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger("scheduler")

app = FastAPI()

# ---------- Settings (all from environment variables) ----------
ROOM_SERVICE_URL = os.getenv("ROOM_SERVICE_URL", "http://127.0.0.1:8000")
TIMEOUT = float(os.getenv("TIMEOUT", "2.0"))
MAX_RETRIES = int(os.getenv("MAX_RETRIES", "3"))
BACKOFF_BASE = 0.5   # waits: 0.5, 1, 2, ...


class Exam(BaseModel):
    id: str = Field(min_length=1)
    course: str = Field(min_length=1)
    date: Date
    start: int = Field(ge=8, le=20)
    end: int = Field(ge=8, le=20)
    students: int = Field(gt=0)

    @model_validator(mode="after")
    def check_hours(self):
        if self.end <= self.start:
            raise ValueError("end must be after start")
        return self


class Unreachable(Exception):
    pass


def call_with_retry(client: httpx.Client, method: str, url: str, **kwargs):
    """Retry on timeout, connection error or 5xx. Never retry 404 or 409."""
    for attempt in range(MAX_RETRIES + 1):
        try:
            resp = client.request(method, url, **kwargs)
            if resp.status_code < 500:
                return resp          # includes 404 and 409: returned, not retried
            reason = f"HTTP {resp.status_code}"
        except httpx.HTTPError as e:
            reason = type(e).__name__

        if attempt == MAX_RETRIES:
            log.info("%s %s failed (%s): giving up", method, url, reason)
            raise Unreachable(reason)

        wait = BACKOFF_BASE * (2 ** attempt)
        log.info("%s %s failed (%s): retry %d/%d in %.1fs",
                 method, url, reason, attempt + 1, MAX_RETRIES, wait)
        time.sleep(wait)


def is_busy(room_id: str, exam: Exam, all_bookings: list) -> bool:
    for b in all_bookings:
        if b["room_id"] == room_id and b["date"] == exam.date.isoformat():
            if exam.start < b["end"] and exam.end > b["start"]:
                return True
    return False


@app.get("/config")
def get_config():
    return {
        "room_service_url": ROOM_SERVICE_URL,
        "timeout": TIMEOUT,
        "max_retries": MAX_RETRIES,
    }


@app.post("/exams", status_code=201)
def create_exam(exam: Exam):
    try:
        with httpx.Client(base_url=ROOM_SERVICE_URL, timeout=TIMEOUT) as client:
            rooms = call_with_retry(client, "GET", "/rooms").json()
            all_bookings = call_with_retry(client, "GET", "/bookings").json()

            candidates = [
                r for r in rooms
                if r["capacity"] >= exam.students
                and not is_busy(r["id"], exam, all_bookings)
            ]
            if not candidates:
                raise HTTPException(status_code=409, detail="No free room is large enough")

            room = min(candidates, key=lambda r: r["capacity"])

            resp = call_with_retry(
                client, "PUT", f"/bookings/{exam.id}",
                json={
                    "room_id": room["id"],
                    "date": exam.date.isoformat(),
                    "start": exam.start,
                    "end": exam.end,
                    "purpose": f"Exam {exam.course}",
                },
            )
            if resp.status_code not in (200, 201):
                raise HTTPException(status_code=409, detail="Could not book the room")
    except Unreachable:
        raise HTTPException(status_code=503, detail="Room Booking Service unreachable")

    return {"exam_id": exam.id, "room": room["id"], "capacity": room["capacity"]}