import { useQuery, useMutation } from "@tanstack/react-query";
import { sistemaApi, llmApi } from "../api/sistema";
import type { EntryLogFiltri, ConsiglioLLMRequest } from "../types/api";
import { STALE_HEALTH } from "../lib/constants";

export const sistemaKeys = {
  health: () => ["sistema", "health"] as const,
  audit: (f: EntryLogFiltri) => ["sistema", "audit", f] as const,
};

export function useSistemaHealth() {
  return useQuery({
    queryKey: sistemaKeys.health(),
    queryFn: sistemaApi.health,
    staleTime: STALE_HEALTH,
    refetchInterval: STALE_HEALTH,
  });
}

export function useEntryLog(filtri: EntryLogFiltri = {}) {
  return useQuery({
    queryKey: sistemaKeys.audit(filtri),
    queryFn: () => sistemaApi.getEntryLog(filtri),
  });
}

export function useChiediLLM() {
  return useMutation({
    mutationFn: (body: ConsiglioLLMRequest) => llmApi.chiedi(body),
  });
}
