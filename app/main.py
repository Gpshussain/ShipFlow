from fastapi import FastAPI, Request
from datetime import datetime, timezone
import time
import os

VERSION = os.getenv("APP_VERSION", "1.0.0")

app = FastAPI(
    title="ShipFlow",
    description="DevOps Service Health API",
    version=VERSION
)

start_time = time.monotonic()
request_count = 0


@app.middleware("http")
async def count_requests(request: Request, call_next):
    global request_count
    request_count += 1
    return await call_next(request)


@app.get("/")
def home():
    return {
        "application": "ShipFlow",
        "message": "Application is running",
        "version": VERSION
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "shipflow",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }


@app.get("/version")
def version():
    return {
        "version": VERSION,
        "environment": os.getenv("ENVIRONMENT", "development"),
        "commit_sha": os.getenv("COMMIT_SHA", "local")
    }


@app.get("/metrics")
def metrics():
    return {
        "uptime_seconds": round(
            time.monotonic() - start_time, 2
        ),
       "total_requests": request_count
    }