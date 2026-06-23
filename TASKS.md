# Backlog di Sviluppo: Progetto RoboPolicy

Questo documento traccia la scomposizione delle Epic, Feature e User Story in task di sviluppo azionabili.

---

## Epic 1 — Monitoraggio e manutenzione predittiva del robot

### Feature 1.1 — Raccolta dei dati cinematici dei motori
*   **US 1.1.1 — Acquisizione real-time dei dati (coppia, velocità angolare, temperatura)**
    *   [ ] **Task 1.1.1.1 [Edge/Robot]:** Implementare connessione WebSocket/SDK Unitree per lettura stato dei 12 giunti.
    *   [ ] **Task 1.1.1.2 [Edge/Robot]:** Configurare il sampling rate a 20 Hz (50 ms).
    *   [ ] **Task 1.1.1.3 [DB]:** Creare schema database per persistenza serie temporali (sessioni e campioni aggregati).
    *   [ ] **Task 1.1.1.4 [Backend]:** Implementare endpoint di ricezione dati stream e aggregazione a fine sessione.
*   **US 1.1.2 — Validazione e scarto campioni anomali**
    *   [ ] **Task 1.1.2.1 [Backend]:** Implementare logica di validazione (scartare coppia > 50 N·m o temp > 100°C).
    *   [ ] **Task 1.1.2.2 [DB]:** Creare tabella di logging per anomalie hardware (`anomaly_logs`).
    *   [ ] **Task 1.1.2.3 [Backend]:** Salvare i record anomali esclusi dal calcolo (timestamp, giunto, valore).
*   **US 1.1.3 — Consultazione dati grezzi (Desktop)**
    *   [ ] **Task 1.1.3.1 [Frontend/B2B]:** Creare scheda "Dettaglio Sessione" con tabella campioni per giunto.
    *   [ ] **Task 1.1.3.2 [Backend]:** Implementare API GET per restituire i dati grezzi di una specifica sessione.
    *   [ ] **Task 1.1.3.3 [Frontend/B2B]:** Implementare funzionalità di export in CSV dei dati tabella.

### Feature 1.2 — Stima del consumo e dell’indice di usura
*   **US 1.2.1 — Calcolo energia e usura cumulativa**
    *   [ ] **Task 1.2.1.1 [Backend]:** Implementare algoritmo di calcolo energia `E_Wh` (integrazione potenze meccaniche).
    *   [ ] **Task 1.2.1.2 [Backend]:** Implementare algoritmo calcolo indice usura `W` con penalizzazione termica `f(T)`.
    *   [ ] **Task 1.2.1.3 [Backend]:** Aggiornare il controller di chiusura sessione per salvare `Wh` e aggiornare `W` totale del robot.
*   **US 1.2.2 — Grafico andamento indice usura (Desktop)**
    *   [ ] **Task 1.2.2.1 [Backend]:** Creare API per storico indice di usura aggregato per sessione/robot.
    *   [ ] **Task 1.2.2.2 [Frontend/B2B]:** Sviluppare componente grafico lineare (ex. Chart.js/Recharts) con tooltip (W, data, durata).
    *   [ ] **Task 1.2.2.3 [Frontend/B2B]:** Disegnare la linea di riferimento rossa per `W_soglia`.
*   **US 1.2.3 — Avviso pre-manutenzione (>80% soglia)**
    *   [ ] **Task 1.2.3.1 [Backend]:** Inserire check a fine calcolo sessione: se `W > 0,8 * W_soglia`, scatenare evento "pre-manutenzione".
    *   [ ] **Task 1.2.3.2 [Frontend/B2B]:** Implementare banner arancione e feed di notifica nella dashboard principale.

### Feature 1.3 — Manutenzione predittiva
*   **US 1.3.1 — Segnalazione superamento soglia (100%) e generazione tariffa**
    *   [ ] **Task 1.3.1.1 [Backend]:** Implementare check per superamento 100% soglia usura.
    *   [ ] **Task 1.3.1.2 [DB]:** Creare schema per "Manutenzioni Straordinarie" con stato `PENDING`.
    *   [ ] **Task 1.3.1.3 [Backend]:** Integrare notifica push/in-app per l'operatore desktop.
*   **US 1.3.2 — Approvazione/Rifiuto tariffa manutenzione**
    *   [ ] **Task 1.3.2.1 [Frontend/B2B]:** Creare UI per visualizzazione tariffe pending con azioni (Approva/Rifiuta).
    *   [ ] **Task 1.3.2.2 [Backend]:** Sviluppare API per transizione di stato (`PENDING` -> `FATTURATO` o `ANNULLATO` con log).
    *   [ ] **Task 1.3.2.3 [Backend]:** Integrare importo approvato nel motore di fatturazione del ciclo corrente.
*   **US 1.3.3 — Registrazione intervento manuale tecnico**
    *   [ ] **Task 1.3.3.1 [Frontend/B2B]:** Sviluppare form inserimento intervento (tipo, data, tecnico, note).
    *   [ ] **Task 1.3.3.2 [Backend]:** API per salvare intervento, ripristinare status robot a "Disponibile" e forzare `W = 0`.

---

## Epic 2 — Gestione delle polizze, degli sconti e dei pagamenti

### Feature 2.1 — Configurazione delle polizze
*   **US 2.1.1 — Creazione e tipologia polizza**
    *   [ ] **Task 2.1.1.1 [DB]:** Creazione tabella `Policies` (id, cliente, robot_id, tipo: fissa/variabile/ibrida, base_fee, dates).
    *   [ ] **Task 2.1.1.2 [Frontend/B2B]:** UI per selezione struttura, assegnazione tipo polizza e input parametri.
    *   [ ] **Task 2.1.1.3 [Backend]:** Endpoint POST `/polizze/crea` con validazione parametri contratto.
*   **US 2.1.2 — Anteprima canone stimato**
    *   [ ] **Task 2.1.2.1 [Frontend/B2B]:** Calcolatore lato client/backend per stima min-max basata su ore settimanali e sconto atteso.
*   **US 2.1.3 — Modifica polizza e tracciamento storico**
    *   [ ] **Task 2.1.3.1 [Backend]:** Creare tabella history per modifiche polizze (timestamp, autore, motivo, from, to).
    *   [ ] **Task 2.1.3.2 [Frontend/B2B]:** UI per variazione polizza (con modale di inserimento motivazione) e visualizzazione storico.

### Feature 2.2 — Calcolo dello sconto
*   **US 2.2.1 — Calcolo algoritmo sconto combinato**
    *   [ ] **Task 2.2.1.1 [Backend]:** Implementare script per recupero `sconto_token` (da calcolo LLM).
    *   [ ] **Task 2.2.1.2 [Backend]:** Sviluppare formula finale: `min(sconto_token + sconto_manutenzione, MAX_DISCOUNT)`.
*   **US 2.2.2 — Proiezione sconto (App Mobile Paziente)**
    *   [ ] **Task 2.2.2.1 [Backend]:** API per calcolare la proiezione: score attuale vs sessioni mancanti per scatto di fascia.
    *   [ ] **Task 2.2.2.2 [Frontend/B2C]:** Creare card UI nell'app mobile che mostri il messaggio dinamico ("con X sessioni raggiungi Y%").
*   **US 2.2.3 — Storico e audit sconti applicati**
    *   [ ] **Task 2.2.3.1 [DB/Backend]:** Tracciamento automatico di ogni variazione dello sconto (data, cause).
    *   [ ] **Task 2.2.3.2 [Frontend/B2B]:** Tabellare storico variazioni sconto nella scheda di dettaglio della singola polizza.

### Feature 2.3 — Pagamenti ricorrenti (Integrazione Nexi XPay)
*   **US 2.3.1 — Flusso di addebito automatico**
    *   [ ] **Task 2.3.1.1 [Backend]:** Integrare chiamata `POST /orders` SDK Nexi con payload `MIT_RECURRING`.
    *   [ ] **Task 2.3.1.2 [Backend/Webhook]:** Creare e validare endpoint `POST /webhook/nexi` per gestire stato `AUTHORIZED` e creare ricevuta.
*   **US 2.3.2 — Riepilogo pre-addebito per il paziente**
    *   [ ] **Task 2.3.2.1 [Backend]:** Generare logica per emissione documento provvisorio pre-fatturazione.
    *   [ ] **Task 2.3.2.2 [Frontend/B2C]:** Notifica push e UI di approvazione/review in-app prima del processamento.
*   **US 2.3.3 — Gestione fallimenti (Retry Pattern)**
    *   [ ] **Task 2.3.3.1 [DevOps/Backend]:** Worker/Cronjob per scansionare stati `FAILED`.
    *   [ ] **Task 2.3.3.2 [Backend]:** Logica di retry automatico (max 3 tentativi a 24h). Disattivazione automatica polizza post-3° fail.
*   **US 2.3.4 — Esportazione mensile pagamenti (Desktop)**
    *   [ ] **Task 2.3.4.1 [Backend]:** Generatore report formato CSV e PDF (con libreria es. ReportLab) dei pagamenti filtrabili per data/struttura.
    *   [ ] **Task 2.3.4.2 [Frontend/B2B]:** UI filtri + Bottone "Esporta Report Contabilità".

---

## Epic 3 — Applicativo desktop gestionale (B2B)

### Feature 3.1 — Gestione del parco robot
*   **US 3.1.1 — Lista flotta robot**
    *   [ ] **Task 3.1.1.1 [Backend]:** API GET flotta con filtri (stato, struttura).
    *   [ ] **Task 3.1.1.2 [Frontend/B2B]:** Interfaccia a griglia/lista con badge colorati per lo stato (Disponibile, Assegnato, Manutenzione).
*   **US 3.1.2 — Assegnazione robot a clinica**
    *   [ ] **Task 3.1.2.1 [Frontend/B2B]:** Modale di assegnazione (selezione struttura, data inizio, operatore).
    *   [ ] **Task 3.1.2.2 [Backend]:** Gestione transazionale (aggiorna stato robot a `ASSEGNATO`, crea record di Assegnazione).
*   **US 3.1.3 — Avviso stock critico**
    *   [ ] **Task 3.1.3.1 [Backend]:** API per estrarre percentuale di disponibilità globale del magazzino.
    *   [ ] **Task 3.1.3.2 [Frontend/B2B]:** UI Alert Box rosso visualizzato condizionalmente (es. disp. < 20%).

### Feature 3.2 — Monitoraggio stato di salute flotta
*   **US 3.2.1 — Scheda diagnostica individuale**
    *   [ ] **Task 3.2.1.1 [Frontend/B2B]:** Vista "Dettaglio Robot" con KPI: Usura, Temperatura media motori, storico ticket.
*   **US 3.2.2 — Comparazione usura robot (Grafico)**
    *   [ ] **Task 3.2.2.1 [Backend]:** API per aggregazione comparativa W index per gruppo di robot di una specifica struttura.
    *   [ ] **Task 3.2.2.2 [Frontend/B2B]:** Grafico a barre orizzontali. Colori dinamici (Arancione >80%, Rosso >100%).
*   **US 3.2.3 — Reportistica automatica settimanale**
    *   [ ] **Task 3.2.3.1 [DevOps/Backend]:** Cronjob schedulato lunedì mattina.
    *   [ ] **Task 3.2.3.2 [Backend]:** Motore di generazione PDF riepilogativo e integrazione con server SMTP o servizio e-mail (Sendgrid/SES).

### Feature 3.3 — Gestione anagrafica pazienti e contratti
*   **US 3.3.1 — CRUD Dati Pazienti**
    *   [ ] **Task 3.3.1.1 [DB/Backend]:** Modello entità Paziente e relative API REST (Create, Update, Get).
    *   [ ] **Task 3.3.1.2 [Frontend/B2B]:** Form anagrafica e gestione linking con Struttura, Robot e Polizza.
*   **US 3.3.2 — Ricerca istantanea (<200ms)**
    *   [ ] **Task 3.3.2.1 [Backend]:** Endpoint di ricerca globale ottimizzata (indici DB su Nome, CF).
    *   [ ] **Task 3.3.2.2 [Frontend/B2B]:** Search bar onnipresente con tendina dropdown per live-results.
*   **US 3.3.3 — Dashboard unificata paziente (Tabbed UI)**
    *   [ ] **Task 3.3.3.1 [Frontend/B2B]:** Sviluppare layout a schede (Sessioni, Token, Pagamenti, Polizza) per la view Paziente.
    *   [ ] **Task 3.3.3.2 [Backend]:** Endpoint aggregatore o implementazione di query ottimizzate per caricamento vista in < 1 sec.

---

## Epic 4 — Applicazione mobile per il paziente (B2C)

### Feature 4.1 — Visualizzazione token e sconti
*   **US 4.1.1 — Saldo Token e Sconto attuale**
    *   [ ] **Task 4.1.1.1 [Frontend/B2C]:** Home screen mobile: card "Token Raggiunti" e "Sconto Applicato".
    *   [ ] **Task 4.1.1.2 [Backend]:** Endpoint mobile-friendly per fetch rapido di saldo e medie a 30g.
*   **US 4.1.2 — Lista e dettaglio sessioni completate**
    *   [ ] **Task 4.1.2.1 [Frontend/B2C]:** Scroll list (ordinata x data invertita) e navigazione a pagina di "Dettaglio Sessione".
    *   [ ] **Task 4.1.2.2 [Frontend/B2C]:** Mostrare nel dettaglio: Wh, Tempo, Token, Giudizio verbale (ottimo/buono/sufficiente).
*   **US 4.1.3 — Condivisione Report al fisioterapista**
    *   [ ] **Task 4.1.3.1 [Backend]:** Generatore PDF e/o Magic Link Web temporaneo valido 7 giorni.
    *   [ ] **Task 4.1.3.2 [Frontend/B2C]:** Integrare "Native Share API" mobile per invio tramite app terze (WhatsApp, Mail).

### Feature 4.2 — Stato del noleggio e dei pagamenti
*   **US 4.2.1 — Storico contrattuale**
    *   [ ] **Task 4.2.1.1 [Frontend/B2C]:** Vista "Il mio Noleggio" con i termini del contratto e feed transazioni storiche.
*   **US 4.2.2 — Ricevute PDF (Scarico)**
    *   [ ] **Task 4.2.2.1 [Frontend/B2C]:** Visualizzazione bottone condizionale "Scarica Ricevuta" per stati `SETTLED`.
    *   [ ] **Task 4.2.2.2 [Backend]:** API download stream PDF per il file fattura.
*   **US 4.2.3 — Preavviso addebito (3 giorni prima)**
    *   [ ] **Task 4.2.3.1 [DevOps/Backend]:** Cronjob per verificare `scadenza_polizza - 3 days`.
    *   [ ] **Task 4.2.3.2 [Backend]:** Integrazione Firebase Cloud Messaging (FCM) o similiare per trigger push notification "Tra 3 giorni verranno addebitati X€".

### Feature 4.3 — Notifiche e promemoria
*   **US 4.3.1 — Notifiche Operative (Conferme Pag.)**
    *   [ ] **Task 4.3.1.1 [Backend]:** Trigger push notifica al completamento positivo (`AUTHORIZED`) di un `webhook/nexi`.
*   **US 4.3.2 — Personalizzazione (Impostazioni)**
    *   [ ] **Task 4.3.2.1 [Frontend/B2C]:** Schermata impostazioni con Toggles per Categoria (Attività, Pagamenti, Promemoria).
    *   [ ] **Task 4.3.2.2 [DB/Backend]:** Estensione schema utente/patient per salvataggio preferenze opt-in/opt-out notifiche.
*   **US 4.3.3 — Motivazionali Inattività (>3 Giorni)**
    *   [ ] **Task 4.3.3.1 [Backend]:** Script notturno controllo inattività (ultima_sessione > 3 giorni).
    *   [ ] **Task 4.3.3.2 [Backend]:** Calcolo testo dinamico push notification e invio via FCM rispettando le impostazioni (US 4.3.2).

---

## Epic 5 — Integrazione con il sistema esterno (agente proattivo / Vector DB)

### Feature 5.1 — Persistenza e layer di integrazione dei dati
*   **US 5.1.1 — Schema relazionale e DB Staging**
    *   [ ] **Task 5.1.1.1 [DB]:** Isolamento layer integrazione (creazione DB di staging / code di replica).
    *   [ ] **Task 5.1.1.2 [Backend]:** Logica di scrittura simultanea su DB principale e replication log verso sistema di staging.
*   **US 5.1.2 — Monitoring delle code e dashboard sysadmin**
    *   [ ] **Task 5.1.2.1 [Backend]:** Implementare health check e conteggio messaggi nella message queue (es. RabbitMQ, Redis o DB queue).
    *   [ ] **Task 5.1.2.2 [Frontend/B2B]:** Creare widget sysadmin in dashboard con indicatori ping (verde/rosso) e allarme (> 100 coda).
*   **US 5.1.3 — Validazione Payload pre-invio vector DB**
    *   [ ] **Task 5.1.3.1 [Backend]:** Creare schema JSON Validator robusto (richiesti `userId`, `sessionId`, `timestamp` etc).
    *   [ ] **Task 5.1.3.2 [DB/Backend]:** Tracciamento errori di validazione nel Log con flag `INVALID` bloccante per l'invio.

### Feature 5.2 — Scambio dati con il Vector DB
*   **US 5.2.1 — Outbound: Inoltro dati ADL (Activity of Daily Living)**
    *   [ ] **Task 5.2.1.1 [Backend]:** Sviluppare Worker Asincrono per prelievo da coda staging e POST verso webhook/API dell'Agente Esterno.
*   **US 5.2.2 — Inbound/View: Risposte Agente Proattivo (Mobile)**
    *   [ ] **Task 5.2.2.1 [Backend]:** Endpoint API proxy o fetch server-side per recuperare QA e suggerimenti dal LLM esterno (Patient Diary).
    *   [ ] **Task 5.2.2.2 [Frontend/B2C]:** Integrare UI view "Consigli medico virtuale" renderizzando i Q/A forniti comprensivi di fonti citate.
*   **US 5.2.3 — Audit Log Privacy & Security**
    *   [ ] **Task 5.2.3.1 [DB/Backend]:** Strutturare tabella `EntryLog` globale su ogni stream inbound/outbound.
    *   [ ] **Task 5.2.3.2 [Frontend/B2B]:** Sviluppare scheda di Audit Data Protection con filtri per DPO e pulsante estrazione export `.csv`.