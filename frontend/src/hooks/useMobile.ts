import { useQuery } from "@tanstack/react-query";
import { mobileApi } from "../api/sistema";
import { STALE_TOKEN_DASHBOARD } from "../lib/constants";

export const mobileKeys = {
  tokenDashboard: () => ["mobile", "token"] as const,
  proiezioneSconto: () => ["mobile", "sconto", "proiezione"] as const,
};

export function useTokenDashboard() {
  return useQuery({
    queryKey: mobileKeys.tokenDashboard(),
    queryFn: mobileApi.getTokenDashboard,
    staleTime: STALE_TOKEN_DASHBOARD,
  });
}

export function useProiezioneSconto() {
  return useQuery({
    queryKey: mobileKeys.proiezioneSconto(),
    queryFn: mobileApi.getProiezioneSconto,
    staleTime: STALE_TOKEN_DASHBOARD,
  });
}
