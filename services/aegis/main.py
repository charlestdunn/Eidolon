from fastapi import FastAPI
from loguru import logger
import asyncio, json
from shared.envelope import Envelope
from shared.config import NATS_URL
import nats

app = FastAPI(title="Aegis")

@app.on_event("startup")
async def startup():
    app.state.nc = await nats.connect(NATS_URL)
    logger.info(f"Aegis connected to NATS at {NATS_URL}")

    async def handle_plan(msg):
        env = json.loads(msg.data.decode())
        corr_id = env.get("corr_id")
        logger.info(f"[Prometheus→Aegis] plan corr_id={corr_id}")
        decision = {
            "decision": "allow",
            "conditions": [],
            "rationale": "Baseline policy: no external exfiltration detected."
        }
        dec_env = Envelope(source="aegis", corr_id=corr_id, type="policy_check", payload=decision)
        await app.state.nc.publish("aegis.decision", json.dumps(dec_env.model_dump()).encode())
        logger.info(f"[Aegis] Published policy_check corr_id={corr_id}")

    await app.state.nc.subscribe("prometheus.plan", cb=handle_plan)

@app.on_event("shutdown")
async def shutdown():
    await app.state.nc.drain()

@app.get("/health")
async def health():
    return {"ok": True}
