// TODO: remove when backend #13 (T3.3.1.1) is completed
import type { Paziente } from "../types/models";

export const mockPazienti: Paziente[] = [
  {
    id: 1,
    nome: "Marco",
    cognome: "Rossi",
    codice_fiscale: "RSSMRC80A01H501Z",
    email: "marco.rossi@email.it",
    telefono: "+39 340 1234567",
    struttura_id: 1,
    robot_id: 2,
    data_nascita: "1980-01-01",
    data_registrazione: "2025-03-15",
  },
  {
    id: 2,
    nome: "Giulia",
    cognome: "Bianchi",
    codice_fiscale: "BNCGLI90B41F205K",
    email: "giulia.bianchi@email.it",
    telefono: null,
    struttura_id: 2,
    robot_id: 5,
    data_nascita: "1990-02-01",
    data_registrazione: "2025-04-01",
  },
  {
    id: 3,
    nome: "Luca",
    cognome: "Ferrari",
    codice_fiscale: "FRRLCU75C03L219X",
    email: "luca.ferrari@email.it",
    telefono: "+39 320 9876543",
    struttura_id: 1,
    robot_id: null,
    data_nascita: "1975-03-03",
    data_registrazione: "2025-05-10",
  },
];
