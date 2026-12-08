# Graduate Matrimony

Production-oriented **FastAPI** backend and **React** frontend for a curated matrimony platform for verified degree holders, with coordinator-led verification and introductions (mentor / bureau workflow).

## Architecture

```mermaid
flowchart TB
  subgraph clients [Clients]
    Web[Web / Mobile]
    Coord[Coordinator dashboard]
  end

  subgraph api [FastAPI]
    R[Routers /api/v1]
    S[Service layer]
    R --> S
  end

  subgraph data [Data]
    PG[(PostgreSQL)]
    Redis[(Redis - OTP)]
    FS[Local / S3 uploads]
  end

  Web --> R
  Coord --> R
  S --> PG
  S --> Redis
  S --> FS
```

| Layer | Responsibility |
|--------|----------------|
| `app/api/v1/endpoints` | HTTP contracts, auth deps |
| `app/services` | Business rules (verification, matching) |
| `app/db/models` | SQLAlchemy 2.0 domain models |
| `app/infrastructure` | Redis, file storage |
| `alembic` | Schema migrations |

## Roles

- **member** — creates profile, uploads education proof, expresses interest
- **family** — linked by member with limited visibility
- **coordinator** — reviews degrees, internal notes, introductions (Baba / bureau)
- **admin** — full coordinator powers

## Quick start (local)

```bash
cp .env.example .env
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"

# Postgres + Redis (Docker)
docker compose up -d db redis
alembic upgrade head

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Open **http://localhost:8000/docs** for OpenAPI.

### React frontend

```bash
cd frontend
npm install
npm run dev
```

Open **http://localhost:5173**. Vite proxies `/api` to the backend on port 8000.

For production builds, set `VITE_API_BASE_URL` to your API origin (e.g. `https://api.example.com`) and run `npm run build`.

### Phone OTP (development)

`OTP_DEV_MODE=true` returns the OTP in the API response and logs it. Wire `app/services/otp.py:send_otp_sms` to MSG91 / Twilio for production.

### Promote a coordinator

```bash
python scripts/bootstrap_admin.py --phone "+919999999999" --role coordinator
```

## Production deployment

```bash
docker compose up -d migrate api
```

- Run migrations via the `migrate` service before traffic hits `api`.
- Set strong `SECRET_KEY`, `OTP_DEV_MODE=false`, and real SMS credentials.
- Point `UPLOAD_DIR` to a persistent volume or replace `app/services/storage.py` with S3.

## Core API flows

1. `POST /api/v1/auth/otp/request` → `POST /api/v1/auth/otp/verify`
2. `POST /api/v1/profiles` → `POST /api/v1/education/me` → `POST /api/v1/profiles/me/submit-verification`
3. Coordinator: `GET /api/v1/education/pending` → `POST /api/v1/education/{id}/review`
4. Member: `GET /api/v1/profiles/browse` → `POST /api/v1/matching/interests`
5. Coordinator: `POST /api/v1/matching/introductions`

## Tests

```bash
pytest
```

## License

Private — for Abhishek / bureau pilot use.