// Core entity types aligned to SQLAlchemy models in SPEC_ROBOPOLICY.md §3

export type RobotStatus = "DISPONIBILE" | "IN_USO" | "MANUTENZIONE" | "DISMESSO";

export interface Robot {
  id: number;
  modello: string;
  numero_serie: string;
  data_acquisizione: string; // ISO date string
  W_soglia: number;
  stato: RobotStatus;
  struttura_id: number | null;
  struttura_nome: string | null;
  W_corrente: number;
}

export interface Sessione {
  id: number;
  robot_id: number;
  utente_id: number;
  ts_inizio: string; // ISO datetime
  ts_fine: string | null;
  energia_wh: number | null;
  W_cumulativo: number | null;
}

export type TipologiaPolizza = "fissa" | "variabile" | "ibrida";
export type StatoPolizza = "attiva" | "sospesa" | "scaduta" | "annullata";

export interface Polizza {
  id: number;
  utente_id: number;
  robot_id: number;
  tipologia: TipologiaPolizza;
  canone_base: number; // in euro (float)
  sconto_percentuale: number; // 0.0 – 1.0
  data_inizio: string; // ISO date
  data_scadenza: string; // ISO date
  stato: StatoPolizza;
}

export type StatoPagamento = "PENDING" | "AUTHORIZED" | "SETTLED" | "FAILED";

export interface Pagamento {
  id: number;
  polizza_id: number;
  importo_centesimi: number;
  nexi_payment_id: string | null;
  stato: StatoPagamento;
  data_esecuzione: string; // ISO datetime
}

export interface Token {
  id: number;
  utente_id: number;
  data: string; // ISO date
  punteggio_giornaliero: number; // 0–100
  sconto_percentuale: number; // 0.0 – MAX_tok
}

export type StatoManutenzione = "PENDING" | "FATTURATO" | "ANNULLATO";

export interface Manutenzione {
  id: number;
  sessione_id: number;
  robot_id: number;
  indice_usura_rilevato: number;
  importo: number; // in euro
  stato: StatoManutenzione;
  data_apertura: string; // ISO datetime
}

// Auxiliary tables (spec §3 — tabelle di supporto)

export interface AnomalyLog {
  id: number;
  sessione_id: number;
  robot_id: number;
  giunto_index: number; // 0–11
  torque_nm: number | null;
  temperatura_c: number | null;
  ts: string; // ISO datetime
  motivo: "TORQUE_EXCEEDED" | "TEMP_EXCEEDED";
}

export interface PolizzaHistoryEntry {
  id: number;
  polizza_id: number;
  campo_modificato: string;
  valore_precedente: string;
  valore_nuovo: string;
  ts: string;
  operatore_id: number;
  motivazione: string;
}

export type CausaSconto = "token_update" | "sessione_chiusa" | "intervento_tecnico";

export interface ScontoHistoryEntry {
  id: number;
  polizza_id: number;
  sconto_tok: number;
  sconto_man: number;
  sconto_tot: number;
  ts: string;
  causa?: CausaSconto;
}

export interface EntryLog {
  id: number;
  direzione: "INBOUND" | "OUTBOUND";
  payload: Record<string, unknown>;
  stato: "OK" | "INVALID" | "ERROR";
  ts: string;
  utente_id: number | null;
}

export interface NotifichePreferenze {
  utente_id: number;
  push_preavviso_addebito: boolean;
  push_conferma_pagamento: boolean;
  push_inattivita: boolean;
}

// Paziente (utente B2C)
export interface Paziente {
  id: number;
  nome: string;
  cognome: string;
  codice_fiscale: string | null;
  email: string;
  telefono?: string | null;
  struttura_id: number | null;
  struttura_nome?: string | null;
  robot_id?: number | null;
  data_nascita?: string | null;
  created_at?: string | null;
}

export interface Struttura {
  id: number;
  nome: string;
  indirizzo: string;
  referente: string | null;
}
