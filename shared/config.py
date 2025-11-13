import os

NATS_URL = os.environ.get("NATS_URL", "nats://localhost:4222")
SERVICE_NAME = os.environ.get("SERVICE_NAME", "agent")
PORT = int(os.environ.get("PORT", "8000"))
