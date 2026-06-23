// T4.3.2.1 — FE B2C: schermata impostazioni notifiche con toggle
// TODO: replace local state with real fetch/mutation when backend exposes GET+PATCH /utenti/me/preferenze
//       (backend #57 T4.3.2.2 schema completed — waiting on API endpoint)
import { useState } from "react";
import type { NotifichePreferenze } from "../../types/models";

const INITIAL_PREFS: Omit<NotifichePreferenze, "utente_id"> = {
  push_preavviso_addebito: true,
  push_conferma_pagamento: true,
  push_inattivita: false,
};

const LABELS: Record<keyof Omit<NotifichePreferenze, "utente_id">, { title: string; sub: string }> = {
  push_preavviso_addebito: {
    title: "Preavviso addebito",
    sub: "Ricevi una notifica 3 giorni prima dell'addebito mensile",
  },
  push_conferma_pagamento: {
    title: "Conferma pagamento",
    sub: "Ricevi una notifica quando il pagamento viene processato",
  },
  push_inattivita: {
    title: "Promemoria inattivita",
    sub: "Ricevi un promemoria se non effettui sessioni per piu di 3 giorni",
  },
};

function Toggle({ checked, onChange }: { checked: boolean; onChange: (v: boolean) => void }) {
  return (
    <button
      type="button"
      role="switch"
      aria-checked={checked}
      onClick={() => onChange(!checked)}
      className={`relative inline-flex h-6 w-11 shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors focus:outline-none focus:ring-2 focus:ring-primary focus:ring-offset-2 ${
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

export function ImpostazioniPage() {
  const [prefs, setPrefs] = useState(INITIAL_PREFS);
  const [saved, setSaved] = useState(false);

  const handleToggle = (key: keyof typeof prefs, value: boolean) => {
    setPrefs((p) => ({ ...p, [key]: value }));
    setSaved(false);
  };

  const handleSave = () => {
    // TODO: PATCH /utenti/me/preferenze con prefs
    setSaved(true);
    setTimeout(() => setSaved(false), 2500);
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white px-4 pb-4 pt-12 shadow-sm">
        <h1 className="text-xl font-bold text-gray-900">Impostazioni notifiche</h1>
        <p className="mt-0.5 text-sm text-gray-500">Scegli quali notifiche ricevere</p>
      </header>

      <div className="space-y-1 px-4 py-4">
        {(Object.keys(prefs) as (keyof typeof prefs)[]).map((key) => (
          <div
            key={key}
            className="flex min-h-[56px] items-center justify-between gap-4 rounded-xl bg-white px-4 py-3 shadow-sm"
          >
            <div className="min-w-0">
              <p className="text-sm font-medium text-gray-900">{LABELS[key].title}</p>
              <p className="text-xs text-gray-500">{LABELS[key].sub}</p>
            </div>
            <Toggle checked={prefs[key]} onChange={(v) => handleToggle(key, v)} />
          </div>
        ))}
      </div>

      <div className="px-4 pt-2">
        <button
          onClick={handleSave}
          className="w-full rounded-xl bg-primary py-3 text-sm font-semibold text-white hover:bg-primary/90 active:bg-primary/80"
        >
          {saved ? "Salvato" : "Salva preferenze"}
        </button>
      </div>
    </div>
  );
}
