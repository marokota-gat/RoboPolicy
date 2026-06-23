import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { pazientiApi } from "../api/pazienti";
import type { CreaPazienteRequest } from "../types/api";

export const pazienteKeys = {
  all: ["pazienti"] as const,
  list: (page: number) => ["pazienti", "list", page] as const,
  detail: (id: number) => ["pazienti", id] as const,
  aggregato: (id: number) => ["pazienti", id, "aggregato"] as const,
  search: (q: string) => ["pazienti", "search", q] as const,
};

export function usePazienti(page = 1) {
  return useQuery({
    queryKey: pazienteKeys.list(page),
    queryFn: () => pazientiApi.list(page),
  });
}

export function usePaziente(id: number) {
  return useQuery({
    queryKey: pazienteKeys.detail(id),
    queryFn: () => pazientiApi.get(id),
    enabled: id > 0,
  });
}

export function usePazienteAggregato(id: number) {
  return useQuery({
    queryKey: pazienteKeys.aggregato(id),
    queryFn: () => pazientiApi.getAggregato(id),
    enabled: id > 0,
  });
}

export function useSearchPazienti(q: string) {
  return useQuery({
    queryKey: pazienteKeys.search(q),
    queryFn: () => pazientiApi.search(q),
    enabled: q.trim().length >= 2,
    staleTime: 10_000,
  });
}

export function useCreaPaziente() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (body: CreaPazienteRequest) => pazientiApi.crea(body),
    onSuccess: () => qc.invalidateQueries({ queryKey: pazienteKeys.all }),
  });
}

export function useAggiornaPaziente(id: number) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (body: Partial<CreaPazienteRequest>) => pazientiApi.aggiorna(id, body),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: pazienteKeys.detail(id) });
      qc.invalidateQueries({ queryKey: pazienteKeys.aggregato(id) });
    },
  });
}
