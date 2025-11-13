from fastapi import FastAPI, HTTPException
from loguru import logger
import asyncio, json, uuid, os
from pydantic import BaseModel
from shared.envelope import Envelope
from shared.config import NATS_URL, SERVICE_NAME, PORT
import nats

HERMES_INTENT_SUBJECT = "hermes.intent"
HERMES_OUTBOX = "hermes.out"

app = FastAPI(title="Hermes")

class IngestReq(BaseModel):
    utterance: str
    mode_hint: str | None = None

@app.on_event("startup")
async def startup():
    app.state.nc = await nats.connect(NATS_URL)
    logger.info(f"HERMES connected to NATS at {NATS_URL}")
    # Listen for final audits to collect and expose status if needed
    async def handle_athena(msg):
        data = json.loads(msg.data.decode())
        logger.info(f"[Athena→Hermes] corr_id={data.get('corr_id')} type={data.get('type')}")
    await app.state.nc.subscribe("athena.audit", cb=handle_athena)

@app.on_event("shutdown")
async def shutdown():
    await app.state.nc.drain()

@app.post("/ingest")
async def ingest(req: IngestReq):
    corr_id = str(uuid.uuid4())
    env = Envelope(
        source="hermes",
        corr_id=corr_id,
        type="intent",
        payload={
            "utterance": req.utterance,
            "mode_hint": req.mode_hint or "reflection",
            "confidence": 0.9
        }
    )
    await app.state.nc.publish(HERMES_INTENT_SUBJECT, json.dumps(env.model_dump()).encode())
    logger.info(f"[Hermes] Published intent corr_id={corr_id}")
    return {"status": "accepted", "corr_id": corr_id, "next": "await audit on athena.audit"}

@app.get("/health")
async def health():
    return {"ok": True}
