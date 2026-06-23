import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { robotsApi } from "../api/robots";
import type { FlottaFiltri, AssegnaRobotRequest } from "../types/api";
import { STALE_FLEET } from "../lib/constants";

export const robotKeys = {
  all: ["robots"] as const,
  flotta: (f: FlottaFiltri) => ["robots", "flotta", f] as const,
  disponibilita: () => ["robots", "disponibilita"] as const,
  usura: (robotId: number) => ["robots", robotId, "usura"] as const,
  comparazione: (strutturaId: number) => ["robots", "usura", "comparazione", strutturaId] as const,
};

export function useFlotta(filtri: FlottaFiltri = {}) {
  return useQuery({
    queryKey: robotKeys.flotta(filtri),
    queryFn: () => robotsApi.getFlotta(filtri),
    staleTime: STALE_FLEET,
  });
}

export function useDisponibilita() {
  return useQuery({
    queryKey: robotKeys.disponibilita(),
    queryFn: robotsApi.getDisponibilita,
    staleTime: STALE_FLEET,
  });
}

export function useStoricoUsura(robotId: number) {
  return useQuery({
    queryKey: robotKeys.usura(robotId),
    queryFn: () => robotsApi.getStoricоUsura(robotId),
    enabled: robotId > 0,
  });
}

export function useComparazioneUsura(strutturaId: number) {
  return useQuery({
    queryKey: robotKeys.comparazione(strutturaId),
    queryFn: () => robotsApi.getComparazioneUsura(strutturaId),
    enabled: strutturaId > 0,
  });
}

export function useAssegnaRobot() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (body: AssegnaRobotRequest) => robotsApi.assegna(body),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: robotKeys.all });
    },
  });
}
