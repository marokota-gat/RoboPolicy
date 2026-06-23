import { apiClient } from "./client";
import type {
  CreaPolizzaRequest,
  ModificaPolizzaRequest,
  CanonePreviewRequest,
  CanonePreviewResponse,
  Paginated,
} from "../types/api";
import type { Polizza, PolizzaHistoryEntry, ScontoHistoryEntry } from "../types/models";

export const polizzeApi = {
  crea: (body: CreaPolizzaRequest) =>
    apiClient.post<Polizza>("/polizze/crea", body).then((r) => r.data),

  get: (id: number) =>
    apiClient.get<Polizza>(`/polizza/${id}`).then((r) => r.data),

  modifica: (id: number, body: ModificaPolizzaRequest) =>
    apiClient.patch<Polizza>(`/polizze/${id}`, body).then((r) => r.data),

  getStorico: (id: number) =>
    apiClient.get<PolizzaHistoryEntry[]>(`/polizze/${id}/storico`).then((r) => r.data),

  getScontiStorico: (id: number) =>
    apiClient.get<ScontoHistoryEntry[]>(`/polizze/${id}/sconti`).then((r) => r.data),

  previewCanone: (body: CanonePreviewRequest) =>
    apiClient.post<CanonePreviewResponse>("/polizze/preview-canone", body).then((r) => r.data),

  list: (page = 1, size = 20) =>
    apiClient
      .get<Paginated<Polizza>>("/polizze", { params: { page, size } })
      .then((r) => r.data),
};
