"""
Simula una sessione paziente end-to-end contro il backend in esecuzione:
login → avvia sessione → stream frame 20 Hz dal simulatore edge → chiudi.

Uso (dentro il container backend):
    python scripts/simula_sessione.py --email paziente@test.it --password test1234 \
        --robot-id 2 --minuti 30

--minuti è la durata *simulata* (i frame vengono inviati senza attendere 50 ms
reali, quindi 30 minuti di dati si inviano in pochi secondi).
"""
import argparse
import asyncio
import json

import httpx
import websockets

from app.edge.simulator import SimulatorConfig, SimulatorState, generate_frame

API = "http://localhost:8000/api/v1"
WS = "ws://localhost:8000/api/v1"
SAMPLE_RATE_HZ = 20


async def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--email", default="paziente@test.it")
    p.add_argument("--password", default="test1234")
    p.add_argument("--robot-id", type=int, default=2)
    p.add_argument("--minuti", type=float, default=30.0)
    args = p.parse_args()

    async with httpx.AsyncClient(timeout=30) as client:
        r = await client.post(f"{API}/auth/token", data={"username": args.email, "password": args.password})
        r.raise_for_status()
        token = r.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        r = await client.post(f"{API}/sessione/avvia", json={"robot_id": args.robot_id}, headers=headers)
        r.raise_for_status()
        sessione_id = r.json()["id"]
        print(f"Sessione {sessione_id} avviata su robot {args.robot_id}")

        n_frames = int(args.minuti * 60 * SAMPLE_RATE_HZ)
        state = SimulatorState()
        cfg = SimulatorConfig()
        async with websockets.connect(f"{WS}/sessione/{sessione_id}/stream") as ws:
            for i in range(n_frames):
                frame = generate_frame(state, cfg)
                await ws.send(json.dumps({
                    "joints": [{"tau": s.tau, "omega": s.omega, "temp": s.temp} for s in frame]
                }))
                await ws.recv()
                if i % 2000 == 0:
                    print(f"  frame {i}/{n_frames}")

        r = await client.post(f"{API}/sessione/chiudi", params={"sessione_id": sessione_id}, headers=headers)
        r.raise_for_status()
        print("Sessione chiusa:", json.dumps(r.json(), indent=2))


if __name__ == "__main__":
    asyncio.run(main())
