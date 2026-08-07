"""Minimal FastAPI wrapper exposing one endpoint protected by a
selectable rate-limiting algorithm.

Run:
    uvicorn rate_limit_lab.api:app --reload

Try it:
    for i in $(seq 1 15); do curl -s -o /dev/null -w "%{http_code}\\n" \\
        "http://127.0.0.1:8000/ping?algorithm=token_bucket"; done

Each algorithm gets one shared limiter instance (keyed by name), so the
limit applies across all callers hitting the API concurrently - there's no
per-client/auth scoping here, that's explicitly out of scope. Limiters use
the real system clock (time.time()) instead of simulated timestamps, since
these are live, real-time requests.
"""

import time

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import JSONResponse

from rate_limit_lab.algorithms import LeakyBucket, RateLimiter, SlidingWindow, TokenBucket

app = FastAPI(title="Rate Limit Lab")

BURST_CAPACITY = 10
STEADY_RATE = 5.0  # requests per second

_LIMITERS: dict[str, RateLimiter] = {
    "token_bucket": TokenBucket(capacity=BURST_CAPACITY, refill_rate=STEADY_RATE),
    "leaky_bucket": LeakyBucket(capacity=BURST_CAPACITY, leak_rate=STEADY_RATE),
    "sliding_window": SlidingWindow(
        limit=BURST_CAPACITY, window_size=BURST_CAPACITY / STEADY_RATE
    ),
}


@app.get("/ping")
def ping(
    algorithm: str = Query(
        "token_bucket",
        description="Which rate limiter to enforce.",
        pattern="^(token_bucket|leaky_bucket|sliding_window)$",
    ),
):
    limiter = _LIMITERS[algorithm]

    if not limiter.allow(time.time()):
        raise HTTPException(status_code=429, detail=f"rate limit exceeded for '{algorithm}'")

    return JSONResponse({"status": "ok", "algorithm": algorithm})
