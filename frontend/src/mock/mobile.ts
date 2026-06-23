// TODO: remove when backend #23 (T4.1.1.2) is completed
import type { TokenMobileResponse, ProiezioneScontoResponse } from "../types/api";
import type { Sessione } from "../types/models";

export const mockTokenDashboard: TokenMobileResponse = {
  saldo_token: 1240,
  media_30gg: 72.4,
  sconto_corrente: 0.1086, // 10.86%
  proiezione_sconto: 0.13,
};

export const mockProiezioneSconto: ProiezioneScontoResponse = {
  sconto_corrente: 0.1086,
  punteggio_medio_30gg: 72.4,
  sessioni_per_fascia_successiva: 3,
  sconto_proiettato: 0.13,
};

export const mockSessioni: Sessione[] = [
  {
    id: 101,
    robot_id: 2,
    utente_id: 1,
    ts_inizio: "2026-06-23T09:00:00Z",
    ts_fine: "2026-06-23T09:45:00Z",
    energia_wh: 12.4,
    W_cumulativo: 38900,
  },
  {
    id: 100,
    robot_id: 2,
    utente_id: 1,
    ts_inizio: "2026-06-21T14:00:00Z",
    ts_fine: "2026-06-21T14:50:00Z",
    energia_wh: 13.1,
    W_cumulativo: 38500,
  },
  {
    id: 99,
    robot_id: 2,
    utente_id: 1,
    ts_inizio: "2026-06-19T10:00:00Z",
    ts_fine: "2026-06-19T10:40:00Z",
    energia_wh: 11.8,
    W_cumulativo: 38000,
  },
];
