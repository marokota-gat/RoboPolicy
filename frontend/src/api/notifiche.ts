import { apiClient } from "./client";
import type { NotifichePreferenze } from "../types/models";

export const notificheApi = {
  getPreferenze: () =>
    apiClient.get<NotifichePreferenze>("/pazienti/me/notifiche-preferenze").then((r) => r.data),

  putPreferenze: (body: Omit<NotifichePreferenze, "utente_id">) =>
    apiClient.put<NotifichePreferenze>("/pazienti/me/notifiche-preferenze", body).then((r) => r.data),

  saveFcmToken: (token: string) =>
    apiClient.post("/pazienti/me/fcm-token", { token }).then((r) => r.data),
};
