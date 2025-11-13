from fastapi import FastAPI
from loguru import logger
import asyncio, json, time
from shared.envelope import Envelope
from shared.config import NATS_URL
import nats

app = FastAPI(title="Athena")

@app.on_event("startup")
async def startup():
    app.state.nc = await nats.connect(NATS_URL)
    logger.info(f"Athena connected to NATS at {NATS_URL}")

    async def handle_context(msg):
        env = json.loads(msg.data.decode())
        corr_id = env.get("corr_id")
        logger.info(f"[Mnemosyne→Athena] context corr_id={corr_id}")
        report = {
            "scores": {"policy":0.98,"factuality":0.94,"helpfulness":0.90},
            "notes": ["Plan acceptable. Use updated 2024 template next iteration."]
        }
        audit_env = Envelope(source="athena", corr_id=corr_id, type="audit_report", payload=report)
        await app.state.nc.publish("athena.audit", json.dumps(audit_env.model_dump()).encode())
        logger.info(f"[Athena] Published audit corr_id={corr_id}")

    await app.state.nc.subscribe("mnemosyne.context", cb=handle_context)

@app.on_event("shutdown")
async def shutdown():
    await app.state.nc.drain()

@app.get("/health")
async def health():
    return {"ok": True}
