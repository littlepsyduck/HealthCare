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
    print("RabbitMQ EventBus config initialized for Prescription/Cart")
except ImportError as e:
    print(f"Failed to initialize EventBus: {e}")

app = FastAPI(title="Prescription/Cart Service", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def on_startup():
    print("Initializing Database...")
    init_db()
    print("Starting Prescription Service...")

@app.on_event("shutdown")
def on_shutdown():
    try:
        from shared_ddd.event_bus import EventBusFactory
        EventBusFactory.cleanup()
    except ImportError:
        pass
    print("Shutting down...")

app.include_router(router, prefix="/api/cart", tags=["cart"])

@app.get("/health")
def health_check():
    return {"status": "ok", "service": "prescription-service"}

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)
