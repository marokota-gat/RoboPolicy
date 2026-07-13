import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { polizzeApi } from "../api/polizze";
import type { CreaPolizzaRequest, ModificaPolizzaRequest, CanonePreviewRequest } from "../types/api";

export const polizzaKeys = {
  all: ["polizze"] as const,
  list: (page: number) => ["polizze", "list", page] as const,
  detail: (id: number) => ["polizze", id] as const,
  storico: (id: number) => ["polizze", id, "storico"] as const,
  scontiStorico: (id: number) => ["polizze", id, "sconti"] as const,
};

export function usePolizze(page = 1) {
  return useQuery({
    queryKey: polizzaKeys.list(page),
    queryFn: () => polizzeApi.list(page),
  });
}

export function usePolizza(id: number) {
  return useQuery({
    queryKey: polizzaKeys.detail(id),
    queryFn: () => polizzeApi.get(id),
    enabled: id > 0,
  });
}

export function usePolizzaStotico(id: number) {
  return useQuery({
    queryKey: polizzaKeys.storico(id),
    queryFn: () => polizzeApi.getStorico(id),
    enabled: id > 0,
  });
}

export function useScontiStorico(polizzaId: number) {
  return useQuery({
    queryKey: polizzaKeys.scontiStorico(polizzaId),
    queryFn: () => polizzeApi.getScontiStorico(polizzaId),
    enabled: polizzaId > 0,
  });
}

export function usePreviewCanone() {
  return useMutation({
    mutationFn: (body: CanonePreviewRequest) => polizzeApi.previewCanone(body),
  });
}

export function useCreaPolizza() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (body: CreaPolizzaRequest) => polizzeApi.crea(body),
    onSuccess: () => qc.invalidateQueries({ queryKey: polizzaKeys.all }),
  });
}

export function useModificaPolizza(id: number) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (body: ModificaPolizzaRequest) => polizzeApi.modifica(id, body),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: polizzaKeys.detail(id) });
      qc.invalidateQueries({ queryKey: polizzaKeys.storico(id) });
      qc.invalidateQueries({ queryKey: polizzaKeys.all });
    },
  });
}

export function useEliminaPolizza() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: number) => polizzeApi.elimina(id),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: polizzaKeys.all });
    },
  });
}
