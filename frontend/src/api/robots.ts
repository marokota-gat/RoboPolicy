import { apiClient } from "./client";
import type {
  FlottaFiltri,
  FlottaResponse,
  MagazzinoDisponibilitaResponse,
  AssegnaRobotRequest,
  ComparazioneUsuraResponse,
  StoricоUsuraResponse,
} from "../types/api";
import type { Robot } from "../types/models";

export const robotsApi = {
  getFlotta: (filtri: FlottaFiltri = {}) =>
    apiClient.get<FlottaResponse>("/robots", { params: filtri }).then((r) => r.data),

  getDisponibilita: () =>
    apiClient.get<MagazzinoDisponibilitaResponse>("/robots/disponibilita").then((r) => r.data),

  assegna: ({ robot_id, struttura_id }: AssegnaRobotRequest) =>
    apiClient.post<Robot>(`/robots/${robot_id}/assegna`, { struttura_id }).then((r) => r.data),

  getStoricоUsura: (robotId: number) =>
    apiClient.get<StoricоUsuraResponse>(`/robots/${robotId}/usura`).then((r) => r.data),

  getComparazioneUsura: (strutturaId: number) =>
    apiClient
      .get<ComparazioneUsuraResponse>("/robots/usura/comparazione", { params: { struttura_id: strutturaId } })
      .then((r) => r.data),
};
