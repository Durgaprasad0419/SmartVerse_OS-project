# SmartVerse OS Backend

Phase 1 backend foundation for SmartVerse OS.

## Stack

- FastAPI
- PostgreSQL
- SQLAlchemy 2.x
- Alembic
- JWT authentication foundation
- Role-based access control foundation
- EMQX/MQTT configuration foundation

## Local Development

1. Copy `.env.example` to `.env`.
2. Start PostgreSQL and EMQX with Docker Compose.
3. Run Alembic migrations.
4. Start the FastAPI app.

```powershell
docker compose up -d postgres emqx
alembic upgrade head
uvicorn app.main:app --reload
```

## Folder Layout

```text
backend/
├── alembic/
│   ├── versions/
│   ├── env.py
│   └── script.py.mako
├── app/
│   ├── api/
│   ├── core/
│   ├── db/
│   ├── models/
│   ├── schemas/
│   └── services/
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
└── alembic.ini
```
