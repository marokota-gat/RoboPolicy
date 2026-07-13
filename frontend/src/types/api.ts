// API response/request shapes for each endpoint (SPEC §4 + backlog)

import type {
  Robot,
  Sessione,
  Polizza,
  Pagamento,
  Token,
  Manutenzione,
  AnomalyLog,
  PolizzaHistoryEntry,
  ScontoHistoryEntry,
  EntryLog,
  Paziente,
  Struttura,
  TipologiaPolizza,
  StatoPolizza,
} from "./models";

// ---- Pagination wrapper used by list endpoints ----
export interface Paginated<T> {
  items: T[];
  total: number;
  page: number;
  size: number;
}

// ---- Fleet (Epic 3, T3.1.1.1) ----
export interface FlottaFiltri {
  stato?: Robot["stato"];
  struttura_id?: number;
  page?: number;
  size?: number;
}

export type FlottaResponse = Robot[];

// Percentage availability (T3.1.3.1)
export interface MagazzinoDisponibilitaResponse {
  disponibili: number;
  totali: number;
  percentuale: number; // 0–100
}

// Robot assignment (T3.1.2.2)
export interface AssegnaRobotRequest {
  robot_id: number;
  struttura_id: number;
}

// ---- Sessions ----
export interface AvviaSessioneRequest {
  robot_id: number;
  utente_id: number;
}

export interface ChiudiSessioneResponse {
  sessione: Sessione;
  energia_wh: number;
  W_aggiornato: number;
  soglia_superata: boolean;
}

export interface SessioneDatiGrezziResponse {
  sessione_id: number;
  giunti: {
    index: number;
    torque_medio_nm: number;
    velocita_media_rad_s: number;
    temperatura_media_c: number;
    W_contributo: number;
  }[];
  anomalie: AnomalyLog[];
}

// ---- Usura (Epic 1) ----
export interface StoricоUsuraPoint {
  sessione_id: number;
  ts_fine: string;
  W_cumulativo: number;
}

export interface StoricоUsuraResponse {
  robot_id: number;
  W_soglia: number;
  storico: StoricоUsuraPoint[];
}

export interface ComparazioneUsuraItem {
  robot_id: number;
  numero_serie: string;
  W_corrente: number;
  W_soglia: number;
  percentuale_usura: number; // 0–100
}

export type ComparazioneUsuraResponse = ComparazioneUsuraItem[];

// ---- Manutenzioni ----
export interface ManutenzioneTransizioneRequest {
  stato: "FATTURATO" | "ANNULLATO";
  importo_approvato?: number;
}

export interface InterventoTecnicoRequest {
  robot_id: number;
  descrizione: string;
  importo: number;
}

// ---- Polizze (Epic 2) ----
export interface CreaPolizzaRequest {
  utente_id: number;
  robot_id: number;
  tipologia: TipologiaPolizza;
  canone_base: number;
  data_inizio: string;
  data_scadenza: string;
}

export interface ModificaPolizzaRequest {
  tipologia?: TipologiaPolizza;
  canone_base?: number;
  data_scadenza?: string;
  stato?: StatoPolizza;
  motivazione: string;
}

export interface CanonePreviewRequest {
  canone_base: number;
  sconto_tok: number;
  sconto_man: number;
}

export interface CanonePreviewResponse {
  canone_base: number;
  sconto_tok: number;
  sconto_man: number;
  sconto_tot: number;
  importo_finale: number;
}

// ---- Sconti ----
export interface ProiezioneScontoResponse {
  sconto_corrente: number;
  punteggio_medio_30gg: number;
  sessioni_per_fascia_successiva: number;
  sconto_proiettato: number;
}

// ---- Pagamenti ----
export interface AvviaPagamentoRequest {
  polizza_id: number;
}

export interface ReportPagamentiFiltri {
  struttura_id?: number;
  data_da?: string;
  data_a?: string;
  formato?: "csv" | "pdf";
}

// ---- Pazienti (Epic 3) ----
export interface CreaPazienteRequest {
  nome: string;
  cognome: string;
  codice_fiscale: string;
  email: string;
  telefono?: string;
  struttura_id?: number;
  robot_id?: number;
  data_nascita?: string;
}

export interface PazienteAggregato {
  paziente: Paziente;
  polizza: Polizza | null;
  sessioni: Pick<Sessione, "id" | "ts_inizio" | "ts_fine" | "energia_wh" | "W_cumulativo">[];
  pagamenti: Pagamento[];
  token_summary: {
    saldo_corrente: number;
    media_30gg: number;
    sconto_corrente: number;
  };
}

export interface RicercaPazienteResult {
  id: number;
  nome: string;
  cognome: string;
  codice_fiscale: string;
  struttura: string | null;
}

// ---- B2C Mobile (Epic 4) ----
export interface TokenMobileResponse {
  saldo_token: number;
  media_30gg: number;
  sconto_corrente: number; // 0.0 – MAX_tot
  proiezione_sconto: number;
  s_tok?: number; // componente sconto token
  s_man?: number; // componente sconto manutenzione virtuosa
  ultima_sessione?: string; // ISO datetime dell'ultima sessione completata
}

// ---- System / sysadmin (Epic 5) ----
export interface SistemaHealthResponse {
  redis_ok: boolean;
  latenza_ms: number;
  messaggi_in_coda: number;
  allarme_coda: boolean; // true se > 100
}

export interface EntryLogFiltri {
  direzione?: EntryLog["direzione"];
  stato?: EntryLog["stato"];
  data_da?: string;
  data_a?: string;
  utente_id?: number;
  page?: number;
  size?: number;
}

export type EntryLogResponse = Paginated<EntryLog>;

// ---- LLM / Consigli (Epic 5, T5.2.2.1) ----
export interface ConsiglioLLMRequest {
  domanda: string;
}

export interface ConsiglioLLMResponse {
  risposta: string;
  fonti: { titolo: string; url: string }[];
  ts: string;
}

// ---- Re-exports for convenience ----
export type {
  Robot,
  Sessione,
  Polizza,
  Pagamento,
  Token,
  Manutenzione,
  AnomalyLog,
  PolizzaHistoryEntry,
  ScontoHistoryEntry,
  EntryLog,
  Paziente,
  Struttura,
};
