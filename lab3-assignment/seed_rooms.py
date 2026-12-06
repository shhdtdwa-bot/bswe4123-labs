# seed_rooms.py
import httpx

BASE = "http://127.0.0.1:8000"
rooms = [
    {"id": "B101", "building": "B", "capacity": 30},
    {"id": "B205", "building": "B", "capacity": 50},
    {"id": "A300", "building": "A", "capacity": 120},
]

for r in rooms:
    resp = httpx.post(f"{BASE}/rooms", json=r)
    print(r["id"], "->", resp.status_code)