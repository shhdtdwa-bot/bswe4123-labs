# test_bookings.py
import httpx

BASE = "http://127.0.0.1:8000"
DAY = "2026-12-01"

client = httpx.Client(base_url=BASE)


def show(label: str, response: httpx.Response, expected: int):
    mark = "OK" if response.status_code == expected else "UNEXPECTED"
    print(f"{label:<45} -> {response.status_code} (expected {expected}) {mark}")


def booking(room_id="B205", start=10, end=12, purpose="Study group"):
    return {
        "room_id": room_id,
        "date": DAY,
        "start": start,
        "end": end,
        "purpose": purpose,
    }


print("=== Rooms ===")
room = {"id": "B205", "building": "B", "capacity": 20}
show("1. Create room", client.post("/rooms", json=room), 201)
show("2. Create same room again", client.post("/rooms", json=room), 409)
show("3. Create room with negative capacity",
     client.post("/rooms", json={"id": "B300", "building": "B", "capacity": -5}), 422)
show("4. List rooms", client.get("/rooms"), 200)
show("5. Get existing room", client.get("/rooms/B205"), 200)
show("6. Get unknown room", client.get("/rooms/Z999"), 404)

print("\n=== Bookings ===")
show("7. Create booking 10-12", client.put("/bookings/bk-1", json=booking(start=10, end=12)), 201)
show("8. Overlapping booking 11-13", client.put("/bookings/bk-2", json=booking(start=11, end=13)), 409)
show("9. Adjacent booking 12-13", client.put("/bookings/bk-3", json=booking(start=12, end=13)), 201)
show("10. End before start (11 to 9)", client.put("/bookings/bk-4", json=booking(start=11, end=9)), 422)
show("11. Booking for unknown room",
     client.put("/bookings/bk-5", json=booking(room_id="Z999")), 404)
show("12. Get existing booking", client.get("/bookings/bk-1"), 200)
show("13. Get unknown booking", client.get("/bookings/nope"), 404)
show("14. Cancel booking", client.delete("/bookings/bk-3"), 204)
show("15. Cancel unknown booking", client.delete("/bookings/nope"), 404)

print("\n=== Step 4: safe retry ===")
retry = booking(start=14, end=16, purpose="Retry demo")
show("16. First PUT bk-retry (new)", client.put("/bookings/bk-retry", json=retry), 201)
show("17. Same PUT again (retry)", client.put("/bookings/bk-retry", json=retry), 200)
show("18. Same id, different data",
     client.put("/bookings/bk-retry", json=booking(start=17, end=18)), 409)
show("19. Booking still exists", client.get("/bookings/bk-retry"), 200)

# Prove that the retry did not create a second booking:
# a different id for the same slot must now be rejected as overlapping.
show("20. Other id, same slot 14-16 (overlap)",
     client.put("/bookings/bk-other", json=retry), 409)