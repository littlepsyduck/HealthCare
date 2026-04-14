import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from infrastructure.db import init_db
from interfaces.routes import router

try:
    from shared_ddd.event_bus import EventBusFactory, EventBusConfig
    event_bus_config = EventBusConfig(
        rabbitmq_url=os.environ.get("RABBITMQ_URL", "amqp://guest:guest@rabbitmq:5672/"),
        exchange_name="healthcare_events"
    )
    EventBusFactory.initialize(event_bus_config)
except ImportError as e:
    print(f"Failed to initialize EventBus: {e}")

app = FastAPI(title="Medical Review Service", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def on_startup():
    init_db()

@app.on_event("shutdown")
def on_shutdown():
    try:
        from shared_ddd.event_bus import EventBusFactory
        EventBusFactory.cleanup()
    except ImportError:
        pass

app.include_router(router, prefix="/api/reviews", tags=["reviews"])

@app.get("/health")
def health_check():
    return {"status": "ok", "service": "medical-review-service"}

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)
