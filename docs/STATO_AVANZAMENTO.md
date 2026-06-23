# RoboPolicy — Stato Avanzamento

> Aggiornato dal Team Lead. Ultima modifica: 2026-06-23

## Legenda stati
- ⬜ BLOCCATA — dipendenze non soddisfatte
- 🟡 IN CORSO
- ✅ COMPLETATA
- 🔴 CRITICA / problema aperto

---

## Wave 0 — Scaffolding DevOps (sblocca tutto)

| Task | Responsabile | Stato | Note |
|------|-------------|-------|------|
| T0.1 Docker Compose (postgres, redis, backend, frontend) | devops | 🟡 IN CORSO | |
| T0.2 FastAPI skeleton + struttura directory | devops | 🟡 IN CORSO | |
| T0.3 React/Vite/TS skeleton + Tailwind + shadcn | devops | 🟡 IN CORSO | |
| T0.4 Alembic setup + migrazione base (6 entità core) | devops + backend | 🟡 IN CORSO | Backend definisce modelli, DevOps applica |
| T0.5 JWT auth skeleton (ruoli B2B/B2C) | backend | ⬜ BLOCCATA | attende T0.2 |
| T0.6 GitHub Actions CI (lint + test) | devops | 🟡 IN CORSO | |

---

## Epic 1 — Monitoraggio e manutenzione predittiva

| Task | Responsabile | Stato | Bloccata da |
|------|-------------|-------|-------------|
| T1.1.1.1 Edge simulator (12 giunti, valori anomali) | backend | ⬜ | T0.2, T0.4 |
| T1.1.1.2 Sampling rate 20 Hz | backend | ⬜ | T0.2 |
| T1.1.1.3 Schema DB sessioni/campioni | backend+devops | ⬜ | T0.4 |
| T1.1.1.4 Endpoint stream + aggregazione fine sessione | backend | ⬜ | T1.1.1.1+2+3 |
| T1.1.2.1 Validazione campioni (>50 N·m, >100°C) | backend | ⬜ | T1.1.1.1 |
| T1.1.2.2 Tabella anomaly_logs | backend+devops | ⬜ | T0.4 |
| T1.1.2.3 Salvataggio record anomali | backend | ⬜ | T1.1.2.1+2 |
| T1.1.3.1 FE: scheda "Dettaglio Sessione" | frontend | ⬜ | T1.1.3.2 |
| T1.1.3.2 API GET dati grezzi sessione | backend | ⬜ | T1.1.1.4 |
| T1.1.3.3 FE: export CSV dati tabella | frontend | ⬜ | T1.1.3.2 |
| T1.2.1.1 Algoritmo E_Wh | backend | ⬜ | T0.2 |
| T1.2.1.2 Algoritmo W (usura + f(T)) | backend | ⬜ | T0.2 |
| T1.2.1.3 Controller chiusura sessione (salva Wh+W) | backend | ⬜ | T1.2.1.1+2, T1.1.1.3 |
| T1.2.2.1 API storico indice usura | backend | ⬜ | T1.2.1.2+3 |
| T1.2.2.2 FE: grafico lineare W (Recharts) | frontend | ⬜ | T1.2.2.1 |
| T1.2.2.3 FE: linea rossa W_soglia | frontend | ⬜ | T1.2.2.1 |
| T1.2.3.1 Check 80% soglia → evento pre-manutenzione | backend | ⬜ | T1.2.1.2 |
| T1.2.3.2 FE: banner arancione pre-manutenzione | frontend | ⬜ | T1.2.3.1 |
| T1.3.1.1 Check 100% soglia usura | backend | ⬜ | T1.2.1.2 |
| T1.3.1.2 Schema DB Manutenzioni Straordinarie | backend+devops | ⬜ | T0.4 |
| T1.3.1.3 Push/in-app notification operatore | backend | ⬜ | T1.3.1.1+2 |
| T1.3.2.1 FE: UI approvazione/rifiuto tariffe | frontend | ⬜ | T1.3.2.2 |
| T1.3.2.2 API transizione stato PENDING→FATTURATO | backend | ⬜ | T1.3.1.2 |
| T1.3.2.3 Integrazione importo approvato in fatturazione | backend | ⬜ | T1.3.2.2 |
| T1.3.3.1 FE: form intervento manuale tecnico | frontend | ⬜ | T1.3.3.2 |
| T1.3.3.2 API salva intervento + reset W=0 | backend | ⬜ | T1.3.1.2 |

---

## Epic 2 — Polizze, Sconti, Pagamenti

| Task | Responsabile | Stato | Bloccata da |
|------|-------------|-------|-------------|
| T2.1.1.1 DB tabella Policies | backend+devops | ⬜ | T0.4 |
| T2.1.1.2 FE: UI creazione polizza | frontend | ⬜ | T2.1.1.3 |
| T2.1.1.3 POST /polizze/crea | backend | ⬜ | T2.1.1.1 |
| T2.1.2.1 FE: calcolatore canone stimato | frontend | ⬜ | T2.1.1.3 |
| T2.1.3.1 DB+BE: tabella history modifiche polizza | backend+devops | ⬜ | T2.1.1.1 |
| T2.1.3.2 FE: UI modifica polizza + storico | frontend | ⬜ | T2.1.3.1 |
| T2.2.1.1 Script recupero sconto_token da LLM | backend | ⬜ | T0.4 |
| T2.2.1.2 Formula sconto combinato min(tok+man, MAX) | backend | ⬜ | T2.2.1.1, T1.2.1.2 |
| T2.2.2.1 API proiezione sconto (sessioni mancanti) | backend | ⬜ | T2.2.1.2 |
| T2.2.2.2 FE B2C: card sconto dinamica | frontend | ⬜ | T2.2.2.1 |
| T2.2.3.1 DB+BE: storico variazioni sconto | backend+devops | ⬜ | T2.2.1.2 |
| T2.2.3.2 FE: tabella storico sconti (dettaglio polizza) | frontend | ⬜ | T2.2.3.1 |
| T2.3.1.1 Integrazione Nexi POST /orders (MIT_RECURRING) | backend | ⬜ | T2.2.1.2, T2.1.1.3 |
| T2.3.1.2 Webhook POST /webhook/nexi + ricevuta | backend | ⬜ | T2.3.1.1 |
| T2.3.2.1 Documento pre-fatturazione | backend | ⬜ | T2.3.1.1 |
| T2.3.2.2 FE B2C: push + UI approvazione pre-addebito | frontend | ⬜ | T2.3.2.1 |
| T2.3.3.1 DevOps: Celery worker + beat infra (retry) | devops | ⬜ | T0.1 |
| T2.3.3.2 BE: logica retry (max 3, 24h, disattiva polizza) | backend | ⬜ | T2.3.3.1, T2.3.1.1 |
| T2.3.4.1 Generatore CSV+PDF pagamenti filtrabili | backend | ⬜ | T2.3.1.2 |
| T2.3.4.2 FE: filtri + bottone "Esporta Report" | frontend | ⬜ | T2.3.4.1 |

---

## Epic 3 — Gestionale B2B

| Task | Responsabile | Stato | Bloccata da |
|------|-------------|-------|-------------|
| T3.1.1.1 API GET flotta con filtri | backend | ⬜ | T0.4 |
| T3.1.1.2 FE: griglia flotta con badge stati | frontend | ⬜ | T3.1.1.1 |
| T3.1.2.1 FE: modale assegnazione robot | frontend | ⬜ | T3.1.2.2 |
| T3.1.2.2 BE: assegnazione transazionale robot→clinica | backend | ⬜ | T3.1.1.1 |
| T3.1.3.1 API % disponibilità magazzino | backend | ⬜ | T3.1.1.1 |
| T3.1.3.2 FE: alert box rosso stock critico (<20%) | frontend | ⬜ | T3.1.3.1 |
| T3.2.1.1 FE: scheda diagnostica robot (KPI) | frontend | ⬜ | T3.2.2.1, T1.1.1.4 |
| T3.2.2.1 API comparazione W per gruppo robot | backend | ⬜ | T1.2.1.2, T3.3.1.1 |
| T3.2.2.2 FE: grafico barre orizzontali (colori dinamici) | frontend | ⬜ | T3.2.2.1 |
| T3.2.3.1 DevOps: cronjob Celery report settimanale | devops | ⬜ | T2.3.3.1 |
| T3.2.3.2 BE: PDF riepilogativo + invio email (Sendgrid) | backend | ⬜ | T3.2.3.1, T3.2.2.1 |
| T3.3.1.1 DB+BE: modello Paziente + CRUD API | backend+devops | ⬜ | T0.4 |
| T3.3.1.2 FE: form anagrafica + linking struttura/robot | frontend | ⬜ | T3.3.1.1 |
| T3.3.2.1 BE: search endpoint ottimizzata (indici su CF/Nome) | backend | ⬜ | T3.3.1.1 |
| T3.3.2.2 FE: search bar con live dropdown | frontend | ⬜ | T3.3.2.1 |
| T3.3.3.1 FE: layout tabbed paziente (Sessioni/Token/Pag/Polizza) | frontend | ⬜ | T3.3.3.2 |
| T3.3.3.2 BE: aggregator endpoint paziente (<1s) | backend | ⬜ | T3.3.1.1, T2.1.1.3 |

---

## Epic 4 — App Mobile B2C

| Task | Responsabile | Stato | Bloccata da |
|------|-------------|-------|-------------|
| T4.1.1.1 FE B2C: home screen (Token + Sconto) | frontend | ⬜ | T4.1.1.2 |
| T4.1.1.2 BE: API mobile token/media 30gg | backend | ⬜ | T0.4 |
| T4.1.2.1 FE B2C: lista sessioni (ordine inverso) | frontend | ⬜ | T1.1.1.4 |
| T4.1.2.2 FE B2C: dettaglio sessione (Wh, Tempo, Token) | frontend | ⬜ | T1.1.1.4 |
| T4.1.3.1 BE: generatore PDF + magic link (7 gg) | backend | ⬜ | T1.1.1.4 |
| T4.1.3.2 FE B2C: Native Share API | frontend | ⬜ | T4.1.3.1 |
| T4.2.1.1 FE B2C: vista "Il mio Noleggio" | frontend | ⬜ | T2.1.1.3, T2.3.1.2 |
| T4.2.2.1 FE B2C: bottone "Scarica Ricevuta" (SETTLED) | frontend | ⬜ | T4.2.2.2 |
| T4.2.2.2 BE: API download stream PDF ricevuta | backend | ⬜ | T2.3.1.2 |
| T4.2.3.1 DevOps: cronjob preavviso addebito (-3gg) | devops | ⬜ | T2.3.3.1 |
| T4.2.3.2 BE: FCM push "Tra 3 giorni addebito X€" | backend | ⬜ | T4.2.3.1 |
| T4.3.1.1 BE: push trigger conferma pagamento | backend | ⬜ | T2.3.1.2 |
| T4.3.2.1 FE B2C: schermata impostazioni notifiche | frontend | ⬜ | T4.3.2.2 |
| T4.3.2.2 DB+BE: estensione schema utente (prefs notifiche) | backend+devops | ⬜ | T3.3.1.1 |
| T4.3.3.1 BE: script notturno inattività (>3gg) | backend | ⬜ | T4.3.2.2, T1.1.1.4 |
| T4.3.3.2 BE: testo push dinamico FCM (rispetta opt-out) | backend | ⬜ | T4.3.3.1 |

---

## Epic 5 — Integrazione esterna (Vector DB / Agente proattivo)

| Task | Responsabile | Stato | Bloccata da |
|------|-------------|-------|-------------|
| T5.1.1.1 DevOps: Redis Streams + layer staging DB | devops | ⬜ | T0.1 |
| T5.1.1.2 BE: dual-write (DB principale + replication log) | backend | ⬜ | T5.1.1.1 |
| T5.1.2.1 BE: health check + conteggio messaggi in coda | backend | ⬜ | T5.1.1.1 |
| T5.1.2.2 FE: widget sysadmin (ping verde/rosso, allarme >100) | frontend | ⬜ | T5.1.2.1 |
| T5.1.3.1 BE: JSON validator schema (userId, sessionId, ts) | backend | ⬜ | T5.1.1.1 |
| T5.1.3.2 DB+BE: tracciamento errori validazione (flag INVALID) | backend+devops | ⬜ | T5.1.3.1, T5.1.1.1 |
| T5.2.1.1 BE: worker asincrono outbound → webhook agente esterno | backend | ⬜ | T5.1.1.2, T5.1.3.2 |
| T5.2.2.1 BE: proxy endpoint LLM (Q/A paziente) | backend | ⬜ | T0.2 |
| T5.2.2.2 FE B2C: UI "Consigli medico virtuale" (Q/A + fonti) | frontend | ⬜ | T5.2.2.1 |
| T5.2.3.1 DB+BE: tabella EntryLog (audit inbound/outbound) | backend+devops | ⬜ | T5.1.1.1 |
| T5.2.3.2 FE: scheda DPO audit con filtri + export CSV | frontend | ⬜ | T5.2.3.1 |

---

## Punti di coordinamento critici

1. **Handoff [DB]** — Backend segnala modello pronto → DevOps applica migrazione → Backend prosegue con endpoint. Segnale: commento `# READY_FOR_MIGRATION` nel file del modello.
2. **Celery infra** (T2.3.3.1) — DevOps deve consegnare worker+beat prima che Backend scriva task asincroni.
3. **Edge simulator** — Priorità massima in Wave 1, sblocca l'intera catena sessioni/usura.
4. **Nexi webhook** (T2.3.1.2) — Hub critico: sblocca push pagamento, PDF ricevute, report, vista storico B2C.
