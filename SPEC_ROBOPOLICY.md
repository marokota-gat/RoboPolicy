# RoboPolicy — Specifica Tecnica

> Estratta dalla tesi "Makhota_Yaroslav_Tesi_last_v.docx" (cap. 3-4) e allineata al backlog (tasks.md). Riferimento condiviso per il Team Lead e i tre teammate (Backend, Frontend, DevOps). Distilla gli elementi implementabili, non sostituisce la tesi completa.

## 1. Obiettivo del sistema

RoboPolicy gestisce il ciclo economico di robot assistivi quadrupedi (Unitree Go2) a noleggio presso strutture sanitarie, cliniche di riabilitazione e palestre wellness. Combina monitoraggio IoT in tempo reale, manutenzione predittiva, un sistema di sconti gamificato basato su token (aderenza terapeutica misurata da un LLM esterno) e pagamenti ricorrenti via Nexi XPay.

## 2. Architettura (tesi §4.1)

Tre livelli (stack tecnologico dettagliato in §10):

- **Edge**: SDK ufficiale Unitree (Python, `unitree_sdk2_python`), lettura dei 12 giunti a 20 Hz via subscriber, trasmissione al backend via WebSocket. Non essendoci hardware reale disponibile, va costruito un **simulatore** che generi dati realistici (coppia, velocità angolare, temperatura per giunto), inclusi valori anomali per testare la validazione/scarto campioni. Il modulo edge è un sottopacchetto Python di proprietà del Backend Engineer, non un componente separato.
- **Backend**: FastAPI (Python) + PostgreSQL, con job asincroni (Celery + Redis) per cronjob e retry.
- **Pagamenti**: Nexi XPay, ambiente sandbox (RV2).
- **Sistema esterno**: agente proattivo / Vector DB, raggiunto tramite un layer di integrazione dedicato (mai accoppiamento diretto, RV5) — implementato come coda Redis Streams + worker, con uno stub/mock dell'agente esterno per i test.

Due superfici applicative:

- **Web gestionale B2B** (operatore di noleggio). *Nota: la tesi la chiama "applicativo desktop" nelle Epic ma la descrive come interfaccia web in §3.4 — si assume una SPA web; da validare con il relatore/committente se serve davvero un eseguibile desktop.*
- **App mobile B2C** (paziente), "funzionalmente rappresentativa" (RV6): PWA installabile basata sullo stesso stack della web app B2B, con notifiche push via FCM.

## 3. Modello dati — 6 entità (tesi §3.3)

| Entità | Attributi principali |
|---|---|
| Robot | id, modello, numero_serie, data_acquisizione, W_soglia |
| Sessione | id, robot_id, utente_id, ts_inizio, ts_fine, energia_wh, W_cumulativo |
| Polizza | id, utente_id, robot_id, tipologia (fissa/variabile/ibrida), canone_base, sconto_percentuale, data_inizio, data_scadenza |
| Pagamento | id, polizza_id, importo_centesimi, nexi_payment_id, stato (PENDING/AUTHORIZED/SETTLED/FAILED), data_esecuzione |
| Token | id, utente_id, data, punteggio_giornaliero (0–100), sconto_percentuale |
| Manutenzione | id, sessione_id, indice_usura_rilevato, importo, stato (PENDING/FATTURATO) |

Tabelle di supporto previste dal backlog: `anomaly_logs` (US1.1.2), storico modifiche polizza (US2.1.3), storico variazioni sconto (US2.2.3), `EntryLog` per l'audit Epic 5 (US5.2.3), preferenze notifiche utente (US4.3.2).

I modelli SQLAlchemy (sorgente di verità dello schema) sono di proprietà del Backend Engineer; il DevOps Engineer genera e applica le migrazioni Alembic a partire da quei modelli — vedi §10.

## 4. API REST principali (tesi §4.1)

- `POST /sessione/avvia` — apre una sessione e avvia la raccolta dati
- `POST /sessione/chiudi` — chiude la sessione, calcola energia e W, verifica soglia
- `GET /polizza/{id}` — restituisce configurazione e sconto corrente
- `POST /sconto/applica` — riceve il valore di sconto dall'LLM esterno
- `POST /pagamento/avvia` — crea l'ordine su Nexi XPay
- `POST /webhook/nexi` — riceve gli aggiornamenti di stato pagamento

Endpoint aggiuntivi richiesti dal backlog (elenco indicativo, il Backend Engineer li definisce nel dettaglio): CRUD robot/pazienti/polizze, ricerca pazienti, export CSV/PDF pagamenti e report settimanale, proxy verso l'agente esterno (Q/A), audit log Epic 5.

## 5. Algoritmi core (tesi §3.5)

Potenza istantanea (12 giunti): `P(t) = Σ τᵢ(t)·ωᵢ(t)` [W]

Energia (campionamento 20 Hz, Ts = 50 ms): `E = Σ P(k·Ts)·Ts` [J] → `E_Wh = E / 3600`

Indice di usura: `W = Σᵢ Σₖ |τᵢ|·|ωᵢ|·Ts·f(Tᵢ)`, fattore termico f(T): 1,00 se T<60°C, 1,25 se 60–80°C, 1,75 se T≥80°C

Sconto token: `s_tok = (μ₃₀ / 100) · MAX_tok` (μ₃₀ = media punteggio LLM ultimi 30 giorni)

Sconto usura virtuosa: `s_man = max(0, 1 − W/W_sog) · MAX_man`

Sconto totale: `s_tot = min(s_tok + s_man, MAX_tot)`

Importo finale: `importo_finale = canone_base · (1 − s_tot)`

## 6. Requisiti non funzionali (RNF1–7)

1. Persistenza: tutti i dati operativi su DB relazionale; eventuale layer di staging per il sistema esterno
2. Prestazioni: latenza campione motori <5 ms; calcolo usura+sconto fine sessione <10 ms
3. Scalabilità: fino a 10 robot simultanei senza degrado percepibile
4. Sicurezza/privacy: GDPR, cifratura in transito, RBAC (operatore B2B vs paziente B2C) — JWT, vedi §10
5. Affidabilità pagamenti: transazioni Nexi idempotenti, gestione webhook duplicati/fuori ordine
6. Usabilità: B2C semplice, B2B denso di informazioni
7. Interoperabilità: scambio dati col sistema esterno via REST/JSON, disaccoppiato

## 7. Vincoli progettuali (RV1–6)

1. Prototipo, max 10 robot
2. Nexi XPay in sandbox
3. Dati robot solo via SDK ufficiale Unitree
4. Calcolo sconto token delegato all'LLM esterno (il sistema riceve solo il valore numerico)
5. Persistenza DB obbligatoria, integrazione esterna disaccoppiata via layer dedicato
6. App mobile B2C rappresentativa, non necessariamente completa

## 8. Mappatura Epic → competenza

| Epic | Competenza primaria | Note |
|---|---|---|
| Epic 1 — Monitoraggio e manutenzione predittiva | Backend | grafici usura → Frontend |
| Epic 2 — Polizze, sconti, pagamenti | Backend (core + Nexi + Celery) | UI configurazione/sconti → Frontend |
| Epic 3 — Gestionale B2B | Frontend | richiede API di supporto dal Backend |
| Epic 4 — Mobile B2C | Frontend (PWA) | richiede API token/polizze/pagamenti |
| Epic 5 — Integrazione esterna / Vector DB | Backend | dashboard stato → Frontend; coda Redis/CI → DevOps |

Scaffolding, containerizzazione, migrazioni, CI: **DevOps**, trasversale e bloccante all'inizio per Backend e Frontend.

## 9. Target di performance (tesi §4.3)

Campionamento motori: <5 ms. Calcolo usura/sconto fine sessione (~72.000 campioni aggregati): <10 ms. Query lettura polizza: <20 ms. Risposta API Nexi sandbox: 200–500 ms (accettabile, flusso asincrono).

## 10. Stack tecnologico

**Backend**
Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2.0 (modelli = sorgente di verità dello schema) + Alembic per le migrazioni. WebSocket nativo di FastAPI/Starlette per l'ingestion dei dati motori. Auth JWT (`fastapi-users` o `python-jose`) con due ruoli: operatore (B2B) e paziente (B2C).

**Job asincroni e code**
Celery + Redis come broker, per: retry pagamenti falliti (US2.3.3), report settimanale (US3.2.3), preavviso addebito (US4.2.3), controllo inattività (US4.3.3). Lo stesso Redis è usato come coda (Redis Streams) per il layer di integrazione verso il sistema esterno (Epic 5), con un worker dedicato e uno stub dell'agente esterno per i test — niente RabbitMQ o Kafka, non giustificati alla scala di un prototipo a 10 robot.

**Database**
PostgreSQL 16. Nessuna estensione time-series: i campioni motori sono persistiti in forma aggregata per sessione, non come serie temporale grezza continua.

**Generazione documenti**
WeasyPrint (HTML→PDF via template) per ricevute, report settimanale, report progresso paziente. CSV con il modulo standard `csv`.

**Notifiche push**
Firebase Cloud Messaging (FCM), sia per la PWA (Web Push) sia come canale unico per tutte le notifiche mobile.

**Frontend B2B e B2C**
Un solo stack condiviso: React 18 + TypeScript + Vite, TanStack Query (data fetching/cache), Tailwind CSS + shadcn/ui, React Router, Recharts per i grafici. Il B2C è una PWA (manifest + service worker) costruita sullo stesso codebase/stack del B2B, non un progetto React Native separato — coerente con RV6 ("rappresentativa, non necessariamente complessa").

**DevOps**
Docker Compose con servizi: postgres, redis, backend (FastAPI + Celery worker/beat), frontend. GitHub Actions per CI (lint + test). Il container backend include le dipendenze di sistema richieste da WeasyPrint (cairo, pango, gdk-pixbuf).

**Testing**
Backend: pytest + pytest-asyncio + httpx (TestClient di FastAPI). Frontend: Vitest + React Testing Library.

**Mapping tag del backlog → stack**

| Tag in tasks.md | Componente | Note |
|---|---|---|
| [Edge/Robot] | Backend | sottopacchetto del backend, non un servizio separato |
| [Backend] | Backend | FastAPI, algoritmi, integrazioni |
| [DB] | Backend + DevOps | Backend definisce il modello SQLAlchemy, DevOps genera/applica la migrazione Alembic corrispondente |
| [DevOps/Backend] | DevOps + Backend | DevOps allestisce l'infrastruttura Celery (worker, beat, broker); Backend scrive la logica applicativa del task |
| [Frontend/B2B] | Frontend | web gestionale |
| [Frontend/B2C] | Frontend | PWA paziente |
