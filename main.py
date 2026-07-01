from fastapi import FastAPI, Request
from fastapi.responses import PlainTextResponse
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST
import time
import uuid
from collections import deque

app = FastAPI()

EMAIL = "24f3004086@ds.study.iitm.ac.in"

# remember startup time
start_time = time.time()

# store last 100 logs
logs = deque(maxlen=100)

# Prometheus counter
http_requests_total = Counter(
    "http_requests_total",
    "Total HTTP requests"
)


@app.middleware("http")
async def count_and_log(request: Request, call_next):

    # increment counter
    http_requests_total.inc()

    request_id = str(uuid.uuid4())

    log_entry = {
        "level": "INFO",
        "ts": time.time(),
        "path": request.url.path,
        "request_id": request_id
    }

    logs.append(log_entry)

    response = await call_next(request)

    return response


@app.get("/work")
def work(n: int):

    # pretend to do work
    for _ in range(n):
        pass

    return {
        "email": EMAIL,
        "done": n
    }


@app.get("/metrics")
def metrics():
    return PlainTextResponse(
        generate_latest().decode(),
        media_type=CONTENT_TYPE_LATEST
    )


@app.get("/healthz")
def health():

    uptime = time.time() - start_time

    return {
        "status": "ok",
        "uptime_s": uptime
    }


@app.get("/logs/tail")
def tail(limit: int = 10):

    return list(logs)[-limit:]