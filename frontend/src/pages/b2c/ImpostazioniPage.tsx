// T4.3.2.1 — FE B2C: schermata impostazioni notifiche con toggle
import { useEffect, useRef, useState } from "react";
import { useNotifichePreferenze, useUpdateNotifichePreferenze } from "../../hooks/useNotifiche";
import type { NotifichePreferenze } from "../../types/models";

type PrefsKey = keyof Omit<NotifichePreferenze, "utente_id">;

const TOGGLE_CONFIG: { key: PrefsKey; title: string; sub: string }[] = [
  {
    key: "push_inattivita",
    title: "Attivita e sessioni",
    sub: "Promemoria se non effettui sessioni per piu di 3 giorni",
  },
  {
    key: "push_conferma_pagamento",
    title: "Pagamenti e fatture",
    sub: "Conferma pagamento processato e disponibilita ricevuta",
  },
  {
    key: "push_preavviso_addebito",
    title: "Promemoria e motivazione",
    sub: "Preavviso addebito mensile e consigli personalizzati",
  },
];

function Toggle({ checked, onChange, disabled }: { checked: boolean; onChange: (v: boolean) => void; disabled?: boolean }) {
  return (
    <button
      type="button"
      role="switch"
      aria-checked={checked}
      disabled={disabled}
      onClick={() => onChange(!checked)}
      className={`relative inline-flex h-6 w-11 shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors focus:outline-none focus:ring-2 focus:ring-primary focus:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50 ${
        checked ? "bg-primary" : "bg-gray-200"
      }`}
    >
      <span
        className={`pointer-events-none inline-block h-5 w-5 rounded-full bg-white shadow ring-0 transition-transform ${
          checked ? "translate-x-5" : "translate-x-0"
        }`}
      />
    </button>
  );
}

function Toast({ show }: { show: boolean }) {
  return (
    <div
      className={`fixed bottom-20 left-1/2 z-50 -translate-x-1/2 rounded-xl bg-gray-900 px-5 py-2.5 text-sm font-medium text-white shadow-lg transition-all duration-300 ${
        show ? "opacity-100 translate-y-0" : "opacity-0 translate-y-2 pointer-events-none"
      }`}
    >
      Impostazioni salvate
    </div>
  );
}

export function ImpostazioniPage() {
  const { data: serverPrefs, isLoading } = useNotifichePreferenze();
  const updateMutation = useUpdateNotifichePreferenze();

  const [localPrefs, setLocalPrefs] = useState<Omit<NotifichePreferenze, "utente_id">>({
    push_preavviso_addebito: true,
    push_conferma_pagamento: true,
    push_inattivita: false,
  });
  const [toast, setToast] = useState(false);
  const [pushStatus, setPushStatus] = useState<NotificationPermission | "unsupported">("default");
  const debounceRef = useRef<ReturnType<typeof setTimeout> | null>(null);

  // Sync local state from server on first load
  useEffect(() => {
    if (serverPrefs) {
      setLocalPrefs({
        push_preavviso_addebito: serverPrefs.push_preavviso_addebito,
        push_conferma_pagamento: serverPrefs.push_conferma_pagamento,
        push_inattivita: serverPrefs.push_inattivita,
      });
    }
  }, [serverPrefs]);

  // Check current push permission on mount
  useEffect(() => {
    if (!("Notification" in window)) {
      setPushStatus("unsupported");
    } else {
      setPushStatus(Notification.permission);
    }
  }, []);

  const showToast = () => {
    setToast(true);
    setTimeout(() => setToast(false), 2000);
  };

  const handleToggle = (key: PrefsKey, value: boolean) => {
    const next = { ...localPrefs, [key]: value };
    setLocalPrefs(next);

    if (debounceRef.current) clearTimeout(debounceRef.current);
    debounceRef.current = setTimeout(() => {
      updateMutation.mutate(next, { onSuccess: showToast });
    }, 500);
  };

  const handleRequestPush = async () => {
    if (!("Notification" in window)) return;
    const permission = await Notification.requestPermission();
    setPushStatus(permission);
    if (permission === "granted") {
      // TODO: retrieve real FCM token via firebase/app + getToken() and save it
      // saveFcmToken.mutate(fcmToken);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 pb-8">
      <header className="bg-white px-4 pb-4 pt-12 shadow-sm">
        <h1 className="text-xl font-bold text-gray-900">Impostazioni</h1>
        <p className="mt-0.5 text-sm text-gray-500">Gestisci le tue preferenze di notifica</p>
      </header>

      <div className="px-4 pt-4 space-y-5">

        {/* Toggle notifiche */}
        <div>
          <p className="mb-2 px-1 text-xs font-semibold uppercase tracking-wider text-gray-400">
            Notifiche
          </p>
          <div className="space-y-1">
            {TOGGLE_CONFIG.map(({ key, title, sub }) => (
              <div
                key={key}
                className="flex min-h-[56px] items-center justify-between gap-4 rounded-xl bg-white px-4 py-3 shadow-sm"
              >
                <div className="min-w-0">
                  <p className="text-sm font-medium text-gray-900">{title}</p>
                  <p className="text-xs text-gray-500">{sub}</p>
                </div>
                <Toggle
                  checked={localPrefs[key]}
                  onChange={(v) => handleToggle(key, v)}
                  disabled={isLoading || updateMutation.isPending}
                />
              </div>
            ))}
          </div>
        </div>

        {/* Sezione push browser */}
        <div>
          <p className="mb-2 px-1 text-xs font-semibold uppercase tracking-wider text-gray-400">
            Notifiche push
          </p>
          <div className="rounded-xl bg-white px-4 py-4 shadow-sm">
            {pushStatus === "unsupported" && (
              <p className="text-sm text-gray-400">
                Il tuo browser non supporta le notifiche push.
              </p>
            )}
            {pushStatus === "granted" && (
              <p className="text-sm text-green-700 font-medium">
                Notifiche push attive su questo dispositivo.
              </p>
            )}
            {pushStatus === "denied" && (
              <p className="text-sm text-red-600">
                Notifiche bloccate. Abilita i permessi nelle impostazioni del browser.
              </p>
            )}
            {pushStatus === "default" && (
              <div className="flex items-center justify-between gap-4">
                <p className="text-sm text-gray-700">
                  Attiva le notifiche push per ricevere aggiornamenti in tempo reale.
                </p>
                <button
                  onClick={handleRequestPush}
                  className="shrink-0 rounded-lg bg-primary px-4 py-2 text-sm font-medium text-white hover:bg-primary/90"
                >
                  Attiva
                </button>
              </div>
            )}
          </div>
        </div>
      </div>

      <Toast show={toast} />
    </div>
  );
}
