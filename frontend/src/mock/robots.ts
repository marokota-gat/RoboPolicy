// TODO: remove when backend #21 (T3.1.1.1) is completed
import type { Robot } from "../types/models";

export const mockRobots: Robot[] = [
  {
    id: 1,
    modello: "Unitree Go2",
    numero_serie: "UG2-001",
    data_acquisizione: "2025-01-10",
    W_soglia: 50000,
    stato: "disponibile",
    struttura_id: null,
    W_corrente: 12400,
  },
  {
    id: 2,
    modello: "Unitree Go2",
    numero_serie: "UG2-002",
    data_acquisizione: "2025-01-10",
    W_soglia: 50000,
    stato: "in_uso",
    struttura_id: 1,
    W_corrente: 38900,
  },
  {
    id: 3,
    modello: "Unitree Go2",
    numero_serie: "UG2-003",
    data_acquisizione: "2025-02-15",
    W_soglia: 50000,
    stato: "manutenzione",
    struttura_id: null,
    W_corrente: 50200,
  },
  {
    id: 4,
    modello: "Unitree Go2",
    numero_serie: "UG2-004",
    data_acquisizione: "2025-03-01",
    W_soglia: 50000,
    stato: "disponibile",
    struttura_id: null,
    W_corrente: 5100,
  },
  {
    id: 5,
    modello: "Unitree Go2",
    numero_serie: "UG2-005",
    data_acquisizione: "2025-03-01",
    W_soglia: 50000,
    stato: "in_uso",
    struttura_id: 2,
    W_corrente: 41000,
  },
];

export const mockDisponibilita = {
  disponibili: 2,
  totali: 5,
  percentuale: 40,
};
