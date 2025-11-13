# Project Eidolon — Codespaces Starter (Five-Agent Mesh)

This starter repo spins up the **Eidolon** prototype stack in *GitHub Codespaces* (or any Docker host) using **Docker Compose** and **NATS** for the event bus.

Agents:
- **hermes** — input/orchestration, simple `/ingest` API
- **prometheus** — planning/synthesis (stubbed)
- **aegis** — policy decisions (allow/deny, stubbed)
- **mnemosyne** — memory/context (mock kb hits)
- **athena** — audit/QA (scores + notes)

## Quick Start (GitHub Codespaces — iPad friendly)

1. **Create a new repository** and upload these files, or unzip this package and push it.
2. In GitHub, click **Code → Create codespace on main**.
3. Wait for the **Dev Container** to finish building (it enables Docker-in-Docker).
4. Open a terminal in Codespaces:
   ```bash
   docker compose up --build -d
   docker compose ps
   ```
5. Verify health:
   - Hermes: `curl -s http://localhost:8001/health`
   - NATS console: open forwarded port **8222** to see NATS server info.

6. **Run a demo intent** (Hermes → Prometheus → Aegis → Mnemosyne → Athena):
   ```bash
   curl -X POST http://localhost:8001/ingest      -H "Content-Type: application/json"      -d '{"utterance":"Summarize my cybersecurity notes for the CTTX", "mode_hint":"execution"}'
   ```
   Expected output:
   ```json
   {"status":"accepted","corr_id":"<uuid>","next":"await audit on athena.audit"}
   ```

7. **Watch logs** in another terminal:
   ```bash
   docker compose logs -f hermes prometheus aegis mnemosyne athena
   ```

You will see the message traverse the subjects:
- `hermes.intent` → `prometheus.plan` → `aegis.decision` → `mnemosyne.context` → `athena.audit`

Hermes listens to `athena.audit` and logs the final audit for the correlation ID.

## Local Dev (Non-Codespaces)

Requires **Docker Desktop** or a Linux host with Docker:
```bash
docker compose up --build -d
curl -X POST http://localhost:8001/ingest -H "Content-Type: application/json" -d '{"utterance":"hello", "mode_hint":"reflection"}'
docker compose logs -f
```

## Project Layout

```
.
├─ .devcontainer/
│  └─ devcontainer.json
├─ docker-compose.yml
├─ shared/
│  ├─ envelope.py
│  └─ config.py
└─ services/
   ├─ hermes/
   │  ├─ Dockerfile
   │  ├─ requirements.txt
   │  └─ main.py
   ├─ prometheus/
   ├─ aegis/
   ├─ mnemosyne/
   └─ athena/
```

## What This Proves

- Event-driven **neural choreography** with five agents.
- Minimal **I/O contracts** via a shared `Envelope`.
- **Trust boundary** stubs: all inter-agent comms are through NATS.
- **Feedback loop**: Athena audit lands back for Hermes visibility.

## Next Iterations

- Add **policy conditions** in Aegis and enforce masking.
- Implement **vector search** in Mnemosyne (Qdrant) and real context.
- Introduce **mode FSM** in Hermes with sentiment detection.
- Add a **Next.js dashboard** to visualize flows and audits.
- Sign envelopes and write audit trails to an append-only store.

---

**Troubleshooting**

- If `docker compose` fails inside Codespaces, ensure the Dev Container reloaded successfully and the **Docker-in-Docker** feature is enabled.
- Restart stack: `docker compose down -v && docker compose up --build -d`.
- Check NATS health: open the forwarded **8222** port in the Codespace UI.
