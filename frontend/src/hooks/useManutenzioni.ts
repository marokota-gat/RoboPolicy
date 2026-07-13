import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { manutenzioniApi } from "../api/manutenzioni";
import type { ManutenzioneTransizioneRequest, InterventoTecnicoRequest } from "../types/api";
import type { Manutenzione } from "../types/models";

export const manutenzioniKeys = {
  all: ["manutenzioni"] as const,
  byStato: (stato?: Manutenzione["stato"]) => ["manutenzioni", stato ?? "all"] as const,
};

export function useManutenzioni(stato?: Manutenzione["stato"]) {
  return useQuery({
    queryKey: manutenzioniKeys.byStato(stato),
    queryFn: () => manutenzioniApi.list(stato),
  });
}

export function useAggiornaManutenzioneStato() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ id, body }: { id: number; body: ManutenzioneTransizioneRequest }) =>
      manutenzioniApi.aggiornaStato(id, body),
    onSuccess: () => qc.invalidateQueries({ queryKey: manutenzioniKeys.all }),
  });
}

/** @deprecated alias per retrocompatibilità interna — usa useAggiornaManutenzioneStato */
export const useTransizioneManutenzione = useAggiornaManutenzioneStato;

export function useRegistraIntervento() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ manutenzioneId, body }: { manutenzioneId: number; body: InterventoTecnicoRequest }) =>
      manutenzioniApi.registraIntervento(manutenzioneId, body),
    onSuccess: () => qc.invalidateQueries({ queryKey: manutenzioniKeys.all }),
  });
}
