### Why the booking request is safe to retry

The exam id is used as the booking id, so if the request is sent again, the booking service returns the existing booking.

## Timeout experiments (Step 4)

| # | ROOM_DELAY | TIMEOUT | MAX_RETRIES | Status | Time |
|---|---|---|---|---|---|
| 1 | 0 | 2.0 | 3 | 201 | 0.4s |
| 2 | 1.0 | 2.0 | 3 | 201 | 2.3s |
| 3 | 3.0 | 1.0 | 3 | 503 | 8.0s |

### The trade-off I see

A short timeout detects failures quickly, but it treats a slow but healthy service as failed.

A long timeout tolerates slow responses, but waits longer when the service is really down.