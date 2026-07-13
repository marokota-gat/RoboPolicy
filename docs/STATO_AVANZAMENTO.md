# RoboPolicy — Stato Avanzamento

> Aggiornato dal Team Lead. Ultima modifica: 2026-06-23

## ✅ PROGETTO COMPLETATO AL 100% — 2026-06-23

| Fase | Task | Stato |
|------|------|-------|
| Wave 0 — Scaffolding DevOps | 10/10 | ✅ |
| Backend (Epic 1-5) | 53/53 | ✅ |
| DevOps (migrazioni + infra) | 5/5 | ✅ |
| Frontend B2B + B2C (Epic 1-5) | 32/32 | ✅ |
| **TOTALE** | **95/95** | ✅ |

---

## Deliverable completati

### Backend (FastAPI + PostgreSQL + Celery + Redis)
- Edge simulator 12 giunti a 20 Hz con anomalie
- Algoritmi E_Wh, W usura con f(T), sconto combinato min(s_tok+s_man, 0.40)
- CRUD completo: Robot, Sessione, Polizza, Pagamento, Token, Manutenzione, Paziente
- Integrazione Nexi XPay sandbox (MIT_RECURRING + webhook idempotente)
- FCM push notifications (pre-addebito, conferma pagamento, inattività)
- WeasyPrint PDF: ricevute, report settimanale, magic link sessione
- Celery Beat: 4 cronjob (report lunedì, preavviso -3gg, inattività notturna, retry pagamenti)
- Redis Streams: layer integrazione agente esterno LLM con dual-write
- JWT auth con ruoli operatore B2B / paziente B2C

### Frontend (React 18 + TypeScript + Vite + Recharts + PWA)

**B2B Gestionale:**
- FleetPage: griglia flotta con badge stati, filtri, banner pre-manutenzione, alert stock critico
- DiagnosticaRobotPage: KPI, grafico lineare usura (Recharts + ReferenceLine soglia), grafico barre comparazione
- ManutenzioniPage: approvazione/rifiuto tariffe PENDING + form intervento tecnico
- PazienteDettaglioPage: 4 tab (Sessioni/Token/Pagamenti/Polizza)
- PazientiPage: form anagrafica + search bar live dropdown (debounce 2 char)
- PolizzePage: creazione/modifica polizza + calcolatore canone + storico variazioni sconto
- DettaglioSessionePage: tabella campioni per giunto + export CSV
- ReportPage: filtri struttura/periodo/formato + export CSV/PDF
- AssegnaRobotModal, PreManutenzioneAlert
- AdminPage: widget sysadmin stato sistema (auto-refresh)
- DPO Audit: filtri + export CSV

**B2C PWA (paziente):**
- HomePage: token + sconto corrente (live API)
- SessioniPage: scroll list + inline detail (Wh, durata, usura, giudizio verbale) + Native Share API
- ConsigliPage: Q&A medico virtuale LLM con fonti citate
- NoleggioPage: polizza riepilogo + storico pagamenti + download ricevuta PDF
- ProiezioneScontoCard: proiezione sconto dinamica
- ImpostazioniNotifiche: toggle FCM per categoria

### DevOps
- Docker Compose: postgres:16, redis:7, backend, frontend
- Alembic migrations: 0001 (12 modelli core) + 0002 (campioni_aggregati)
- GitHub Actions CI: lint + test backend + frontend in parallelo
- Celery worker + beat configurato con 4 schedule

---

## Punto aperto (backlog futuro)

- **GET /mobile/pre-addebito**: il backend genera il documento pre-fatturazione (#49 ✅) ma non espone un endpoint GET mobile dedicato. PreAddebitoPage B2C usa mock. Da valutare se aggiungere l'endpoint in un secondo sprint.
