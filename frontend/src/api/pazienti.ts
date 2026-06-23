import { apiClient } from "./client";
import type {
  CreaPazienteRequest,
  PazienteAggregato,
  RicercaPazienteResult,
  Paginated,
} from "../types/api";
import type { Paziente } from "../types/models";

export const pazientiApi = {
  search: (q: string) =>
    apiClient
      .get<RicercaPazienteResult[]>("/pazienti/search", { params: { q } })
      .then((r) => r.data),

  list: (page = 1, size = 20) =>
    apiClient
      .get<Paginated<Paziente>>("/pazienti", { params: { page, size } })
      .then((r) => r.data),

  get: (id: number) =>
    apiClient.get<Paziente>(`/pazienti/${id}`).then((r) => r.data),

  getAggregato: (id: number) =>
    apiClient.get<PazienteAggregato>(`/pazienti/${id}/aggregato`).then((r) => r.data),

  crea: (body: CreaPazienteRequest) =>
    apiClient.post<Paziente>("/pazienti", body).then((r) => r.data),

  aggiorna: (id: number, body: Partial<CreaPazienteRequest>) =>
    apiClient.patch<Paziente>(`/pazienti/${id}`, body).then((r) => r.data),
};
