\# Lab Assignment 2: A Campus Room Booking Service



\## API Design (Step 1)



| Operation | Method | URI | Request body | Success | Errors |

|---|---|---|---|---|---|

| List rooms | GET | `/rooms` | none | 200 | none |

| Create room | POST | `/rooms` | `id`, `building`, `capacity` | 201 | 422, 409 |

| Get one room | GET | `/rooms/{room\_id}` | none | 200 | 404 |

| Create booking | PUT | `/bookings/{booking\_id}` | `room\_id`, `date`, `start`, `end`, `purpose` | 201 (new), 200 (retry) | 422, 404, 409 |

| Get one booking | GET | `/bookings/{booking\_id}` | none | 200 | 404 |

| Cancel booking | DELETE | `/bookings/{booking\_id}` | none | 204 | 404 |



\## Client Script Output (Steps 3 and 4)



```

=== Rooms ===

1\. Create room                                -> 201 (expected 201) OK

2\. Create same room again                     -> 409 (expected 409) OK

3\. Create room with negative capacity         -> 422 (expected 422) OK

4\. List rooms                                 -> 200 (expected 200) OK

5\. Get existing room                          -> 200 (expected 200) OK

6\. Get unknown room                           -> 404 (expected 404) OK



=== Bookings ===

7\. Create booking 10-12                       -> 201 (expected 201) OK

8\. Overlapping booking 11-13                  -> 409 (expected 409) OK

9\. Adjacent booking 12-13                     -> 201 (expected 201) OK

10\. End before start (11 to 9)                -> 422 (expected 422) OK

11\. Booking for unknown room                  -> 404 (expected 404) OK

12\. Get existing booking                      -> 200 (expected 200) OK

13\. Get unknown booking                       -> 404 (expected 404) OK

14\. Cancel booking                            -> 204 (expected 204) OK

15\. Cancel unknown booking                    -> 404 (expected 404) OK



=== Step 4: safe retry ===

16\. First PUT bk-retry (new)                  -> 201 (expected 201) OK

17\. Same PUT again (retry)                    -> 200 (expected 200) OK

18\. Same id, different data                   -> 409 (expected 409) OK

19\. Booking still exists                      -> 200 (expected 200) OK

20\. Other id, same slot 14-16 (overlap)       -> 409 (expected 409) OK

```



\## Explanation (Step 4)



\### My design



I used PUT with an id chosen by the  client, so a retry sends the same id.



\### What the server does



\- New id: it saves the booking and returns 201.

\- Same id and same  data: it returns the existing booking and returns 200.

\- Same id but different data: it returns 409   because the id is already used.

\### Why this is safe



If the reply is lost and the app sends the same request again, the server returns the existing booking , so no second booking is created.

