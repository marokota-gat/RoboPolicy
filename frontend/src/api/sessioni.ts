import { apiClient } from "./client";
import type {
  AvviaSessioneRequest,
  ChiudiSessioneResponse,
  SessioneDatiGrezziResponse,
  Paginated,
} from "../types/api";
import type { Sessione } from "../types/models";

export const sessioniApi = {
  avvia: (body: AvviaSessioneRequest) =>
    apiClient.post<Sessione>("/sessione/avvia", body).then((r) => r.data),

  chiudi: (sessioneId: number) =>
    apiClient.post<ChiudiSessioneResponse>("/sessione/chiudi", { sessione_id: sessioneId }).then((r) => r.data),

  getDatiGrezzi: (sessioneId: number) =>
    apiClient.get<SessioneDatiGrezziResponse>(`/sessioni/${sessioneId}/dati`).then((r) => r.data),

  listByUtente: (utenteId: number, page = 1, size = 20) =>
    apiClient
      .get<Paginated<Sessione>>(`/pazienti/${utenteId}/sessioni`, { params: { page, size } })
      .then((r) => r.data),
};
