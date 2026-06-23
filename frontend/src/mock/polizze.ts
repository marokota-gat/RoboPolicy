// TODO: remove when backend #20 (T2.1.1.3) is completed
import type { Polizza } from "../types/models";

export const mockPolizze: Polizza[] = [
  {
    id: 1,
    utente_id: 1,
    robot_id: 2,
    tipologia: "ibrida",
    canone_base: 500,
    sconto_percentuale: 0.12,
    data_inizio: "2025-03-15",
    data_scadenza: "2026-03-15",
    stato: "attiva",
  },
  {
    id: 2,
    utente_id: 2,
    robot_id: 5,
    tipologia: "fissa",
    canone_base: 400,
    sconto_percentuale: 0.05,
    data_inizio: "2025-04-01",
    data_scadenza: "2026-04-01",
    stato: "attiva",
  },
];

export const mockCanonePreview = {
  canone_base: 500,
  sconto_tok: 0.09,
  sconto_man: 0.05,
  sconto_tot: 0.14,
  importo_finale: 430,
};
