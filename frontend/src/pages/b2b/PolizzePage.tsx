// T2.1.1.2 — FE B2B: UI creazione e configurazione polizza
// T2.1.2.x — azioni Modifica ed Elimina per riga
import { useState } from "react";
import { CanoneCalcolatore } from "../../components/b2b/CanoneCalcolatore";
import { ModificaPolizzaModal } from "../../components/b2b/ModificaPolizzaModal";
import { fmtDate } from "../../lib/formatters";
import { usePolizze, useCreaPolizza, useModificaPolizza, useEliminaPolizza } from "../../hooks/usePolizze";
import type { Polizza, TipologiaPolizza } from "../../types/models";

const TIPOLOGIE: Array<{ value: TipologiaPolizza; label: string }> = [
  { value: "fissa", label: "Fissa" },
  { value: "variabile", label: "Variabile" },
  { value: "ibrida", label: "Ibrida" },
];

// ---- Sottocomponente riga con azioni ----
function PolizzaRow({ p }: { p: Polizza }) {
  const modificaMutation = useModificaPolizza(p.id);
  const eliminaMutation = useEliminaPolizza();

  const handleElimina = () => {
    if (!window.confirm(`Eliminare la polizza #${p.id}? L'operazione è reversibile (soft delete).`)) return;
    eliminaMutation.mutate(p.id);
  };

  const handleModifica = (patch: {
    tipologia?: TipologiaPolizza;
    canone_base?: number;
    data_scadenza?: string;
    motivazione: string;
  }) => {
    modificaMutation.mutate({ ...patch });
  };

  return (
    <tr className="hover:bg-gray-50">
      <td className="px-4 py-3 text-sm text-gray-500">#{p.id}</td>
      <td className="px-4 py-3 text-sm text-gray-700">#{p.utente_id}</td>
      <td className="px-4 py-3 text-sm text-gray-700">#{p.robot_id}</td>
      <td className="px-4 py-3 text-sm capitalize text-gray-700">{p.tipologia}</td>
      <td className="px-4 py-3 text-sm tabular-nums text-gray-700">€{p.canone_base}</td>
      <td className="px-4 py-3 text-sm text-green-700">{(p.sconto_percentuale * 100).toFixed(0)}%</td>
      <td className="px-4 py-3 text-sm text-gray-500">{fmtDate(p.data_scadenza)}</td>
      <td className="px-4 py-3">
        <span className={`inline-flex rounded-full px-2.5 py-0.5 text-xs font-medium ${
          p.stato === "attiva" ? "bg-green-100 text-green-800" : "bg-gray-100 text-gray-600"
        }`}>
          {p.stato}
        </span>
      </td>
      <td className="px-4 py-3">
        <div className="flex items-center gap-2">
          <ModificaPolizzaModal
            polizza={p}
            storico={[]}
            onModifica={handleModifica}
            isSubmitting={modificaMutation.isPending}
          />
          <button
            onClick={handleElimina}
            disabled={eliminaMutation.isPending}
            className="rounded-lg border border-red-200 bg-white px-3 py-1.5 text-sm font-medium text-red-600 hover:bg-red-50 disabled:opacity-50"
          >
            {eliminaMutation.isPending ? "…" : "Elimina"}
          </button>
        </div>
      </td>
    </tr>
  );
}

export function PolizzePage() {
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({
    utente_id: "",
    robot_id: "",
    tipologia: "ibrida" as TipologiaPolizza,
    canone_base: "",
    data_inizio: "",
    data_scadenza: "",
  });

  const { data, isLoading, isError } = usePolizze();
  const creaMutation = useCreaPolizza();

  const handleChange = (field: keyof typeof form, value: string) => {
    setForm((prev) => ({ ...prev, [field]: value }));
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    creaMutation.mutate(
      {
        utente_id: Number(form.utente_id),
        robot_id: Number(form.robot_id),
        tipologia: form.tipologia,
        canone_base: Number(form.canone_base),
        data_inizio: form.data_inizio,
        data_scadenza: form.data_scadenza,
      },
      { onSuccess: () => setShowForm(false) }
    );
  };

  return (
    <div className="space-y-6 p-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-semibold text-gray-900">Polizze</h1>
        <button
          onClick={() => setShowForm((v) => !v)}
          className="rounded-lg bg-primary px-4 py-2 text-sm font-medium text-white hover:bg-primary/90"
        >
          {showForm ? "Annulla" : "+ Nuova polizza"}
        </button>
      </div>

      {showForm && (
        <div className="rounded-xl border border-gray-200 bg-white p-6 shadow-sm">
          <h2 className="mb-4 text-base font-semibold text-gray-900">Crea nuova polizza</h2>
          <form onSubmit={handleSubmit} className="grid gap-4 sm:grid-cols-2">
            <label className="block">
              <span className="mb-1 block text-sm font-medium text-gray-700">ID Paziente</span>
              <input
                required
                type="number"
                value={form.utente_id}
                onChange={(e) => handleChange("utente_id", e.target.value)}
                className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary"
                placeholder="es. 1"
              />
            </label>

            <label className="block">
              <span className="mb-1 block text-sm font-medium text-gray-700">ID Robot</span>
              <input
                required
                type="number"
                value={form.robot_id}
                onChange={(e) => handleChange("robot_id", e.target.value)}
                className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary"
                placeholder="es. 2"
              />
            </label>

            <label className="block">
              <span className="mb-1 block text-sm font-medium text-gray-700">Tipologia</span>
              <select
                value={form.tipologia}
                onChange={(e) => handleChange("tipologia", e.target.value)}
                className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary"
              >
                {TIPOLOGIE.map((t) => (
                  <option key={t.value} value={t.value}>
                    {t.label}
                  </option>
                ))}
              </select>
            </label>

            <label className="block">
              <span className="mb-1 block text-sm font-medium text-gray-700">Canone base (€)</span>
              <input
                required
                type="number"
                min={0}
                step={10}
                value={form.canone_base}
                onChange={(e) => handleChange("canone_base", e.target.value)}
                className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary"
              />
            </label>

            <label className="block">
              <span className="mb-1 block text-sm font-medium text-gray-700">Data inizio</span>
              <input
                required
                type="date"
                value={form.data_inizio}
                onChange={(e) => handleChange("data_inizio", e.target.value)}
                className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary"
              />
            </label>

            <label className="block">
              <span className="mb-1 block text-sm font-medium text-gray-700">Data scadenza</span>
              <input
                required
                type="date"
                value={form.data_scadenza}
                onChange={(e) => handleChange("data_scadenza", e.target.value)}
                className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary"
              />
            </label>

            <div className="sm:col-span-2">
              <CanoneCalcolatore canoneBase={Number(form.canone_base) || 0} />
            </div>

            <div className="sm:col-span-2">
              <button
                type="submit"
                disabled={creaMutation.isPending}
                className="w-full rounded-lg bg-primary py-2.5 text-sm font-medium text-white hover:bg-primary/90 disabled:opacity-50"
              >
                {creaMutation.isPending ? "Salvataggio..." : "Crea polizza"}
              </button>
            </div>
          </form>
        </div>
      )}

      <div className="overflow-hidden rounded-lg border border-gray-200 bg-white shadow-sm">
        {isLoading ? (
          <div className="space-y-2 p-4">
            {[...Array(3)].map((_, i) => (
              <div key={i} className="h-10 animate-pulse rounded bg-gray-100" />
            ))}
          </div>
        ) : isError ? (
          <p className="p-6 text-sm text-red-600">Errore nel caricamento delle polizze.</p>
        ) : (
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                {["ID", "Paziente", "Robot", "Tipologia", "Canone base", "Sconto", "Scadenza", "Stato", "Azioni"].map((h) => (
                  <th key={h} className="px-4 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500">
                    {h}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-200">
              {(data?.items ?? []).length === 0 ? (
                <tr>
                  <td colSpan={9} className="px-4 py-8 text-center text-sm text-gray-400">
                    Nessuna polizza presente.
                  </td>
                </tr>
              ) : (
                (data?.items ?? []).map((p) => <PolizzaRow key={p.id} p={p} />)
              )}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}
