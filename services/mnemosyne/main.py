from fastapi import FastAPI
from loguru import logger
import asyncio, json
from shared.envelope import Envelope
from shared.config import NATS_URL
import nats

app = FastAPI(title="Mnemosyne")

@app.on_event("startup")
async def startup():
    app.state.nc = await nats.connect(NATS_URL)
    logger.info(f"Mnemosyne connected to NATS at {NATS_URL}")

    async def handle_decision(msg):
        env = json.loads(msg.data.decode())
        corr_id = env.get("corr_id")
        logger.info(f"[Aegis→Mnemosyne] decision corr_id={corr_id}")
        # Return mock context
        context = {
            "kb_hits": [
                {"id":"kb-1201","snippet":"Zero trust segmentation improves lateral movement resistance."},
                {"id":"kb-882","snippet":"2023 CTTX lessons: clarify inject timelines."}
            ]
        }
        ctx_env = Envelope(source="mnemosyne", corr_id=corr_id, type="context", payload=context)
        await app.state.nc.publish("mnemosyne.context", json.dumps(ctx_env.model_dump()).encode())
        logger.info(f"[Mnemosyne] Published context corr_id={corr_id}")

    await app.state.nc.subscribe("aegis.decision", cb=handle_decision)

@app.on_event("shutdown")
async def shutdown():
    await app.state.nc.drain()

@app.get("/health")
async def health():
    return {"ok": True}
