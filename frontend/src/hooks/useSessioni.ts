// T4.1.2.1 / T4.1.2.2 — B2C sessioni hooks
import { useQuery } from "@tanstack/react-query";
import { sessioniApi } from "../api/sessioni";
import { STALE_TOKEN_DASHBOARD } from "../lib/constants";

export const sessioniKeys = {
  byUtente: (utenteId: number, page: number) => ["sessioni", utenteId, page] as const,
  datiGrezzi: (sessioneId: number) => ["sessioni", "dati", sessioneId] as const,
};

export function useSessioniUtente(utenteId: number, page = 1) {
  return useQuery({
    queryKey: sessioniKeys.byUtente(utenteId, page),
    queryFn: () => sessioniApi.listByUtente(utenteId, page),
    staleTime: STALE_TOKEN_DASHBOARD,
    enabled: utenteId > 0,
  });
}

// B2C: usa GET /sessioni?paziente_id con identity dal JWT lato backend
// TODO: quando auth context è disponibile, passare il vero paziente_id invece di usare endpoint /me
export function useSessioniMe(page = 1) {
  return useQuery({
    queryKey: ["sessioni", "me", page] as const,
    queryFn: () => sessioniApi.listCurrent(page),
    staleTime: STALE_TOKEN_DASHBOARD,
  });
}

export function useSessioneDatiGrezzi(sessioneId: number) {
  return useQuery({
    queryKey: sessioniKeys.datiGrezzi(sessioneId),
    queryFn: () => sessioniApi.getDatiGrezzi(sessioneId),
    staleTime: STALE_TOKEN_DASHBOARD,
    enabled: sessioneId > 0,
  });
}
