import { apiClient } from "./client";
import type { ManutenzioneTransizioneRequest, InterventoTecnicoRequest } from "../types/api";
import type { Manutenzione } from "../types/models";

export const manutenzioniApi = {
  list: (stato?: Manutenzione["stato"]) =>
    apiClient
      .get<Manutenzione[]>("/manutenzioni", { params: stato ? { stato } : {} })
      .then((r) => r.data),

  aggiornaStato: (id: number, body: ManutenzioneTransizioneRequest) =>
    apiClient.patch<Manutenzione>(`/manutenzioni/${id}/stato`, body).then((r) => r.data),

  registraIntervento: (manutenzioneId: number, body: InterventoTecnicoRequest) =>
    apiClient.post<Manutenzione>(`/manutenzioni/${manutenzioneId}/intervento`, body).then((r) => r.data),
};
