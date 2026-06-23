# RoboPolicy — DevOps Runbook

## Avvio in sviluppo

```bash
cp .env.example .env
# Modifica .env con le credenziali reali (mai committare .env)
docker compose up --build
```

Servizi esposti in locale:
- Backend API: http://localhost:8000
- Frontend Vite: http://localhost:5173
- PostgreSQL: localhost:5432
- Redis: localhost:6379

## Migrazioni Alembic

Le migrazioni vengono generate a partire dai modelli SQLAlchemy del Backend.

**Protocollo handoff [DB]:**
1. Backend aggiunge `# READY_FOR_MIGRATION` nel file modello e scrive il nome in `backend/MIGRATION_QUEUE.md`
2. DevOps esegue:
   ```bash
   cd backend
   alembic revision --autogenerate -m "<nome_modello>"
   alembic upgrade head
   ```
3. DevOps rimuove l'entry da `MIGRATION_QUEUE.md` e marca il task [DB] completato

**Rollback ultima migrazione:**
```bash
alembic downgrade -1
```

**Vedere stato migrazioni:**
```bash
alembic current
alembic history --verbose
```

## Celery

Worker e beat girano come servizi Docker separati (`worker`, `beat`).

Code definite: `default`, `payments`, `notifications`.

Schedule configurato in `backend/app/workers/celery_app.py`:
- `retry-failed-payments`: ogni ora (T2.3.3)
- `weekly-report`: lunedì ore 08:00 (T3.2.3)
- `payment-reminder-3days`: ogni giorno ore 09:00 (T4.2.3)
- `inactivity-check`: ogni notte ore 02:00 (T4.3.3)

**Monitoraggio Celery in sviluppo:**
```bash
docker compose exec worker celery -A app.workers.celery_app inspect active
docker compose exec worker celery -A app.workers.celery_app inspect scheduled
```

## Redis Streams (Epic 5)

Stream keys:
- Outbound: `robopolicy:outbound`
- Inbound: `robopolicy:inbound`
- Consumer group: `robopolicy-workers`

**Monitoraggio:**
```bash
docker compose exec redis redis-cli XLEN robopolicy:outbound
docker compose exec redis redis-cli XINFO GROUPS robopolicy:outbound
```

## Build produzione

```bash
docker compose -f docker-compose.yml -f docker-compose.prod.yml up --build -d
```

## CI (GitHub Actions)

Pipeline in `.github/workflows/ci.yml`:
- Trigger: push e PR su `main`
- Job `backend`: ruff lint + pytest (con postgres e redis di servizio)
- Job `frontend`: eslint + vitest (parallelo)

## Segreti / variabili d'ambiente

Vedere `.env.example` per la lista completa. Mai committare:
- `.env`
- `firebase_credentials.json`
- Chiavi API Nexi reali

In produzione usare i secrets del sistema CI/CD (GitHub Secrets, Vault, ecc.).

## Troubleshooting

| Sintomo | Causa probabile | Soluzione |
|---------|----------------|-----------|
| `backend` non parte | postgres non ancora healthy | `docker compose up` attende healthcheck, aspettare |
| Alembic errore `Can't locate revision` | migrazione corrotta | `alembic stamp head` dopo fix manuale |
| Celery beat non schedula | redis non raggiungibile | verificare `CELERY_BROKER_URL` in `.env` |
| WeasyPrint errore librerie | deps sistema mancanti | ricostruire immagine `docker compose build backend` |
