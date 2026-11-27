\# Lab Assignment 1: Is the Service Up, Slow or Down?



\## Monitor Output (Step 3)



```

\[14:26:25] 8001: UP (71 ms) | 8002: UP (27 ms) | 8003: UP (18 ms)

\[14:26:27] 8001: UP (19 ms) | 8002: UP (16 ms) | 8003: UP (13 ms)

...

\[14:27:25] 8001: UP (26 ms) | 8002: UP (23 ms) | 8003: UP (21 ms)

\[14:27:28] 8001: UP (25 ms) | 8002: UP (18 ms) | 8003: DOWN

\[14:27:30] 8001: UP (23 ms) | 8002: UP (23 ms) | 8003: DOWN

\[14:27:32] 8001: UP (30 ms) | 8002: UP (27 ms) | 8003: SLOW (843 ms)

\[14:27:34] 8001: UP (21 ms) | 8002: UP (21 ms) | 8003: SLOW (823 ms)

...

\[14:30:18] 8001: UP (27 ms) | 8002: UP (21 ms) | 8003: SLOW (818 ms)

\[14:30:21] 8001: UP (26 ms) | 8002: DOWN | 8003: SLOW (820 ms)

\[14:30:22] 8001: UP (22 ms) | 8002: SLOW (533 ms) | 8003: SLOW (819 ms)

\[14:30:24] 8001: UP (20 ms) | 8002: UP (21 ms) | 8003: SLOW (820 ms)

...

\[14:31:10] 8001: UP (11 ms) | 8002: UP (7 ms) | 8003: SLOW (811 ms)

```



\## Explanation (Step 3)



\### Change 1: 8003 became DOWN



At 14:27:28 the monitor showed DOWN for 8003 because I stopped it with Ctrl+C, so there was no response.



\### Change 2: 8003 became SLOW



From 14:27:32 the monitor showed SLOW (about 820 ms) for 8003 because I added a delay. It was not DOWN because the service still answered before the timeout.



\### Change 3: 8002 became DOWN, then came back



At 14:30:21 the monitor showed DOWN for 8002 because I stopped it with Ctrl+C. After I started it again, the monitor showed UP again.





\## Monitor Output (Step 4)



```

\[10:42:41] 8001: UP (25 ms) | 8002: UP (19 ms) | 8003: SLOW (825 ms)

\[10:42:44] 8001: UP (26 ms) | 8002: MISSED (1/3) | 8003: SLOW (834 ms)

\[10:42:46] 8001: UP (27 ms) | 8002: MISSED (2/3) | 8003: SLOW (818 ms)

\[10:42:48] 8001: UP (21 ms) | 8002: DOWN | 8003: SLOW (819 ms)

...

\[10:44:42] 8001: UP (21 ms) | 8002: DOWN | 8003: SLOW (816 ms)

\[10:44:44] 8001: UP (14 ms) | 8002: SLOW (1036 ms) | 8003: SLOW (822 ms)

\[10:44:46] 8001: UP (18 ms) | 8002: UP (19 ms) | 8003: SLOW (825 ms)

```

