# Migration Queue

Models marked `# READY_FOR_MIGRATION` waiting for DevOps to run `alembic revision --autogenerate` + `alembic upgrade head`.

## Pending

| Model | Task | File |
|-------|------|------|
| Utente | T0.4 / T3.3.1.1 | app/models/user.py |
| AnomalyLog | T1.1.2.2 | app/models/anomaly_log.py |
| Manutenzione | T1.3.1.2 | app/models/manutenzione.py |
| PolizzaHistory | T2.1.3.1 | app/models/polizza_history.py |
| ScontoHistory | T2.2.3.1 | app/models/sconto_history.py |
| NotificaPreferenza | T4.3.2.2 | app/models/notifica_preferenza.py |
| EntryLog | T5.2.3.1 | app/models/entry_log.py |

## Notes

- Robot, Sessione, Polizza, Pagamento, Token were created by DevOps in T0.4 (already queued)
- All new models import from `app.database.Base` — consistent with existing models
- Robot model updated to add `struttura_nome` field and ORM relationships
- Sessione, Polizza, Pagamento, Token models updated to add ORM `relationship()` entries
