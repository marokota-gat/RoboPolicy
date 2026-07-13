// T1.3.2.1 — FE B2B: UI approvazione/rifiuto tariffe manutenzione pending
// T1.3.3.1 — FE B2B: form inserimento intervento manuale tecnico
import { useState } from "react";
import { useManutenzioni, useTransizioneManutenzione, useRegistraIntervento } from "../../hooks/useManutenzioni";
import { fmtDateTime, fmtEuro } from "../../lib/formatters";

export function ManutenzioniPage() {
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({ robot_id: "", descrizione: "", importo: "" });

  const { data: pending, isLoading } = useManutenzioni("PENDING");
  const transizione = useTransizioneManutenzione();
  const registra = useRegistraIntervento();

  const handleTransizione = (id: number, stato: "FATTURATO" | "ANNULLATO", importo?: number) => {
    transizione.mutate({ id, body: { stato, importo_approvato: importo } });
  };

  const handleIntervento = (e: React.FormEvent) => {
    e.preventDefault();
    registra.mutate(
      {
        robot_id: Number(form.robot_id),
        descrizione: form.descrizione,
        importo: Number(form.importo),
      },
      {
        onSuccess: () => {
          setForm({ robot_id: "", descrizione: "", importo: "" });
          setShowForm(false);
        },
      }
    );
  };

  return (
    <div className="space-y-6 p-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-semibold text-gray-900">Manutenzioni</h1>
        <button
          onClick={() => setShowForm((v) => !v)}
          className="rounded-lg bg-primary px-4 py-2 text-sm font-medium text-white hover:bg-primary/90"
        >
          {showForm ? "Annulla" : "+ Intervento tecnico"}
        </button>
      </div>

      {showForm && (
        <div className="rounded-xl border border-gray-200 bg-white p-6 shadow-sm">
          <h2 className="mb-4 text-base font-semibold text-gray-900">Registra intervento tecnico</h2>
          {registra.isError && (
            <div className="mb-3 rounded-lg bg-red-50 px-4 py-2 text-sm text-red-700">
              Errore durante il salvataggio. Riprova.
            </div>
          )}
          <form onSubmit={handleIntervento} className="grid gap-4 sm:grid-cols-2">
            <label className="block">
              <span className="mb-1 block text-sm font-medium text-gray-700">ID Robot</span>
              <input
                required
                type="number"
                value={form.robot_id}
                onChange={(e) => setForm((f) => ({ ...f, robot_id: e.target.value }))}
                className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary"
              />
            </label>
            <label className="block">
              <span className="mb-1 block text-sm font-medium text-gray-700">Importo (€)</span>
              <input
                required
                type="number"
                min={0}
                step={0.01}
                value={form.importo}
                onChange={(e) => setForm((f) => ({ ...f, importo: e.target.value }))}
                className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary"
              />
            </label>
            <label className="block sm:col-span-2">
              <span className="mb-1 block text-sm font-medium text-gray-700">Descrizione intervento</span>
              <textarea
                required
                rows={3}
                value={form.descrizione}
                onChange={(e) => setForm((f) => ({ ...f, descrizione: e.target.value }))}
                className="w-full resize-none rounded-md border border-gray-300 px-3 py-2 text-sm focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary"
              />
            </label>
            <div className="sm:col-span-2">
              <button
                type="submit"
                disabled={registra.isPending}
                className="w-full rounded-lg bg-primary py-2.5 text-sm font-medium text-white hover:bg-primary/90 disabled:opacity-50"
              >
                {registra.isPending ? "Salvataggio..." : "Registra intervento"}
              </button>
            </div>
          </form>
        </div>
      )}

      <div>
        <h2 className="mb-3 text-base font-semibold text-gray-800">In attesa di approvazione</h2>
        {isLoading && (
          <div className="space-y-2">
            {[...Array(3)].map((_, i) => (
              <div key={i} className="h-16 animate-pulse rounded-xl bg-gray-100" />
            ))}
          </div>
        )}
        {!isLoading && (pending ?? []).length === 0 && (
          <p className="text-sm text-gray-400">Nessuna manutenzione in attesa.</p>
        )}
        <div className="space-y-3">
          {(pending ?? []).map((m) => (
            <div
              key={m.id}
              className="flex items-center justify-between rounded-xl border border-orange-100 bg-orange-50 px-4 py-3"
            >
              <div>
                <p className="text-sm font-medium text-gray-900">
                  Robot #{m.robot_id} — {fmtEuro(m.importo)}
                </p>
                <p className="text-xs text-gray-500">
                  Usura rilevata: {m.indice_usura_rilevato.toLocaleString("it-IT")} · {fmtDateTime(m.data_apertura)}
                </p>
              </div>
              <div className="flex gap-2">
                <button
                  onClick={() => handleTransizione(m.id, "ANNULLATO")}
                  disabled={transizione.isPending}
                  className="rounded-lg border border-gray-300 bg-white px-3 py-1.5 text-xs font-medium text-gray-700 hover:bg-gray-50 disabled:opacity-50"
                >
                  Rifiuta
                </button>
                <button
                  onClick={() => handleTransizione(m.id, "FATTURATO", m.importo)}
                  disabled={transizione.isPending}
                  className="rounded-lg bg-primary px-3 py-1.5 text-xs font-medium text-white hover:bg-primary/90 disabled:opacity-50"
                >
                  Approva
                </button>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
