# Migration Queue

Models marked `# READY_FOR_MIGRATION` waiting for DevOps to run `alembic revision --autogenerate` + `alembic upgrade head`.

## Pending

_Nessuna migrazione in attesa._

## Applied

| Model | Migration | Applied |
|-------|-----------|---------|
| All initial models (Utente, Robot, Sessione, Polizza, Pagamento, Token, Manutenzione, AnomalyLog, PolizzaHistory, ScontoHistory, NotificaPreferenza, EntryLog) | 0001_initial_schema_all_models | 2026-06-23 |
| CampioneAggregato | 0002_campione_aggregato | 2026-06-23 |

## Notes

- Migration 0001 was hand-written from models (Docker not available at time of generation).
- Run `alembic upgrade head` inside the backend container after `docker compose up` to apply.
- Robot model has `struttura_nome` field and ORM relationships added by Backend engineer.
