# wrddra-backend

FastAPI + SQLite + Qiskit (QAOA) backend for **wrddra**, a global news translator.
Frontend: [Nurv3-27/wrddra](https://github.com/Nurv3-27/wrddra) *(placeholder link)*

## Architecture (Day 1)
- `app/main.py` – FastAPI app, CORS, lifespan seeding, routes
- `app/database.py` – SQLite (`wrddra.db`), UPSERT on `url`
- `app/models.py` – Pydantic v2 camelCase schemas
- `app/seed.py` – 6 sample articles (NHK World, Le Monde, DW, The National, Folha, The Hindu)
- `app/quantum/verify_qiskit.py` – Qiskit QUBO→Ising→QAOAAnsatz sanity check

No live news/translation APIs or full QAOA solver yet.

## Endpoints
- `GET /api/health`
- `GET /api/feed?country=&lang=&mode=standard|qaoa`
- `POST /api/sync/seed`

## Setup (Windows)
```powershell
py -3 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe app\quantum\verify_qiskit.py
.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```
