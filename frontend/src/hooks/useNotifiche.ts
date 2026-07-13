import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { notificheApi } from "../api/notifiche";
import type { NotifichePreferenze } from "../types/models";

const PREFS_KEY = ["notifiche", "preferenze"] as const;

export function useNotifichePreferenze() {
  return useQuery({
    queryKey: PREFS_KEY,
    queryFn: notificheApi.getPreferenze,
  });
}

export function useUpdateNotifichePreferenze() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (body: Omit<NotifichePreferenze, "utente_id">) =>
      notificheApi.putPreferenze(body),
    onSuccess: (data) => {
      qc.setQueryData(PREFS_KEY, data);
    },
  });
}

export function useSaveFcmToken() {
  return useMutation({
    mutationFn: (token: string) => notificheApi.saveFcmToken(token),
  });
}
