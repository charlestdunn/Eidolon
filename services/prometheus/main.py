from fastapi import FastAPI
from loguru import logger
import asyncio, json
from shared.envelope import Envelope
from shared.config import NATS_URL, SERVICE_NAME, PORT
import nats

app = FastAPI(title="Prometheus")

@app.on_event("startup")
async def startup():
    app.state.nc = await nats.connect(NATS_URL)
    logger.info(f"PROMETHEUS connected to NATS at {NATS_URL}")

    async def handle_intent(msg):
        env = json.loads(msg.data.decode())
        corr_id = env.get("corr_id")
        logger.info(f"[Hermes→Prometheus] intent corr_id={corr_id}")
        # Synthesize a trivial plan
        plan_payload = {
            "steps": [
                {"tool":"summarize", "args":{"source":"mnemosyne.kb:cyber_notes"}},
                {"tool":"report", "args":{"channel":"hermes"}}
            ],
            "data_access": ["kb://org/cyber"],
            "risk_flags": []
        }
        plan_env = Envelope(source="prometheus", corr_id=corr_id, type="plan", payload=plan_payload)
        await app.state.nc.publish("prometheus.plan", json.dumps(plan_env.model_dump()).encode())
        logger.info(f"[Prometheus] Published plan corr_id={corr_id}")

    await app.state.nc.subscribe("hermes.intent", cb=handle_intent)

@app.on_event("shutdown")
async def shutdown():
    await app.state.nc.drain()

@app.get("/health")
async def health():
    return {"ok": True}
