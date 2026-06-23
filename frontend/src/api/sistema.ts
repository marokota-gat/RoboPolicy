import { apiClient } from "./client";
import type {
  SistemaHealthResponse,
  EntryLogFiltri,
  EntryLogResponse,
  ConsiglioLLMRequest,
  ConsiglioLLMResponse,
  TokenMobileResponse,
  ProiezioneScontoResponse,
} from "../types/api";

export const sistemaApi = {
  health: () =>
    apiClient.get<SistemaHealthResponse>("/sistema/health").then((r) => r.data),

  getEntryLog: (filtri: EntryLogFiltri = {}) =>
    apiClient.get<EntryLogResponse>("/sistema/audit", { params: filtri }).then((r) => r.data),

  exportAuditCsv: (filtri: Omit<EntryLogFiltri, "page" | "size">) =>
    apiClient
      .get("/sistema/audit/export", { params: filtri, responseType: "blob" })
      .then((r) => r.data as Blob),
};

export const llmApi = {
  chiedi: (body: ConsiglioLLMRequest) =>
    apiClient.post<ConsiglioLLMResponse>("/llm/chiedi", body).then((r) => r.data),
};

// B2C mobile
export const mobileApi = {
  getTokenDashboard: () =>
    apiClient.get<TokenMobileResponse>("/mobile/token").then((r) => r.data),

  getProiezioneSconto: () =>
    apiClient.get<ProiezioneScontoResponse>("/sconto/proiezione").then((r) => r.data),

  applicaSconto: (valore: number) =>
    apiClient.post("/sconto/applica", { valore }).then((r) => r.data),
};
