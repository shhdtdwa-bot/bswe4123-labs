# room_service.py
import os
import time
from datetime import date as Date
from typing import Optional

from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel, Field, model_validator

app = FastAPI()

rooms = {}      # room_id -> room data
bookings = {}   # booking_id -> booking data

# Artificial delay in seconds (used for the step 4 experiments)
DELAY = float(os.getenv("ROOM_DELAY", "0"))

# Preload rooms so a restarted service is usable immediately
if os.getenv("PRELOAD_ROOMS", "1") == "1":
    for _r in (
        {"id": "B101", "building": "B", "capacity": 30},
        {"id": "B205", "building": "B", "capacity": 50},
        {"id": "A300", "building": "A", "capacity": 120},
    ):
        rooms[_r["id"]] = _r


class Room(BaseModel):
    id: str = Field(min_length=1)
    building: str = Field(min_length=1)
    capacity: int = Field(gt=0)


class Booking(BaseModel):
    room_id: str = Field(min_length=1)
    date: Date
    start: int = Field(ge=8, le=20)
    end: int = Field(ge=8, le=20)
    purpose: str = Field(min_length=1)

    @model_validator(mode="after")
    def check_hours(self):
        if self.end <= self.start:
            raise ValueError("end must be after start")
        return self


# ---------- Rooms ----------

@app.post("/rooms", status_code=201)
def create_room(room: Room):
    if room.id in rooms:
        raise HTTPException(status_code=409, detail="Room already exists")
    rooms[room.id] = room.model_dump()
    return rooms[room.id]


@app.get("/rooms")
def list_rooms():
    time.sleep(DELAY)
    return list(rooms.values())


@app.get("/rooms/{room_id}")
def get_room(room_id: str):
    if room_id not in rooms:
        raise HTTPException(status_code=404, detail="Room not found")
    return rooms[room_id]


# ---------- Bookings ----------

def find_overlap(new: Booking, ignore_id: Optional[str] = None):
    for b_id, b in bookings.items():
        if b_id == ignore_id:
            continue
        if b["room_id"] == new.room_id and b["date"] == new.date.isoformat():
            if new.start < b["end"] and new.end > b["start"]:
                return b_id
    return None


@app.get("/bookings")
def list_bookings():
    time.sleep(DELAY)
    return list(bookings.values())


@app.put("/bookings/{booking_id}", status_code=201)
def create_booking(booking_id: str, booking: Booking, response: Response):
    new_data = {
        "id": booking_id,
        "room_id": booking.room_id,
        "date": booking.date.isoformat(),
        "start": booking.start,
        "end": booking.end,
        "purpose": booking.purpose,
    }

    # Same id already exists
    if booking_id in bookings:
        if bookings[booking_id] == new_data:
            response.status_code = 200   # retry: nothing new created
            return bookings[booking_id]
        raise HTTPException(
            status_code=409,
            detail="Booking id already used for a different booking",
        )

    if booking.room_id not in rooms:
        raise HTTPException(status_code=404, detail="Room not found")
    if find_overlap(booking):
        raise HTTPException(status_code=409, detail="Booking overlaps an existing one")

    bookings[booking_id] = new_data
    return new_data


@app.get("/bookings/{booking_id}")
def get_booking(booking_id: str):
    if booking_id not in bookings:
        raise HTTPException(status_code=404, detail="Booking not found")
    return bookings[booking_id]


@app.delete("/bookings/{booking_id}", status_code=204)
def cancel_booking(booking_id: str):
    if booking_id not in bookings:
        raise HTTPException(status_code=404, detail="Booking not found")
    del bookings[booking_id]
    return Response(status_code=204)