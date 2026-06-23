import { apiClient } from "./client";
import type { AvviaPagamentoRequest, ReportPagamentiFiltri } from "../types/api";
import type { Pagamento } from "../types/models";

export const pagamentiApi = {
  avvia: (body: AvviaPagamentoRequest) =>
    apiClient.post<Pagamento>("/pagamento/avvia", body).then((r) => r.data),

  getByPolizza: (polizzaId: number) =>
    apiClient.get<Pagamento[]>(`/polizze/${polizzaId}/pagamenti`).then((r) => r.data),

  downloadRicevuta: (pagamentoId: number) =>
    apiClient
      .get(`/pagamenti/${pagamentoId}/ricevuta`, { responseType: "blob" })
      .then((r) => r.data as Blob),

  exportReport: (filtri: ReportPagamentiFiltri) =>
    apiClient
      .get("/pagamenti/report", { params: filtri, responseType: "blob" })
      .then((r) => r.data as Blob),
};
