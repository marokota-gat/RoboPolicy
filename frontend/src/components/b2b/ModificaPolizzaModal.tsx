// T2.1.3.2 — UI modifica polizza con modale motivazione + storico
import { useState } from "react";
import type { Polizza, TipologiaPolizza } from "../../types/models";
import type { PolizzaHistoryEntry } from "../../types/models";
import { fmtDateTime } from "../../lib/formatters";

interface Props {
  polizza: Polizza;
  storico: PolizzaHistoryEntry[];
  onModifica: (patch: { tipologia?: TipologiaPolizza; canone_base?: number; data_scadenza?: string; motivazione: string }) => void;
  isSubmitting?: boolean;
}

const TIPOLOGIE: TipologiaPolizza[] = ["fissa", "variabile", "ibrida"];

export function ModificaPolizzaModal({ polizza, storico, onModifica, isSubmitting }: Props) {
  const [open, setOpen] = useState(false);
  const [form, setForm] = useState({
    tipologia: polizza.tipologia,
    canone_base: String(polizza.canone_base),
    data_scadenza: polizza.data_scadenza,
    motivazione: "",
  });

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (form.motivazione.trim().length < 10) return;
    onModifica({
      tipologia: form.tipologia !== polizza.tipologia ? form.tipologia : undefined,
      canone_base: Number(form.canone_base) !== polizza.canone_base ? Number(form.canone_base) : undefined,
      data_scadenza: form.data_scadenza !== polizza.data_scadenza ? form.data_scadenza : undefined,
      motivazione: form.motivazione,
    });
    setOpen(false);
  };

  return (
    <div className="space-y-4">
      <button
        onClick={() => setOpen(true)}
        className="rounded-lg border border-gray-300 bg-white px-3 py-1.5 text-sm font-medium text-gray-700 hover:bg-gray-50"
      >
        Modifica polizza
      </button>

      {open && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40">
          <div className="w-full max-w-md rounded-xl bg-white p-6 shadow-xl">
            <h3 className="mb-4 text-base font-semibold text-gray-900">Modifica polizza #{polizza.id}</h3>
            <form onSubmit={handleSubmit} className="space-y-4">
              <label className="block">
                <span className="mb-1 block text-sm font-medium text-gray-700">Tipologia</span>
                <select
                  value={form.tipologia}
                  onChange={(e) => setForm((f) => ({ ...f, tipologia: e.target.value as TipologiaPolizza }))}
                  className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary"
                >
                  {TIPOLOGIE.map((t) => <option key={t} value={t}>{t}</option>)}
                </select>
              </label>

              <label className="block">
                <span className="mb-1 block text-sm font-medium text-gray-700">Canone base (€)</span>
                <input
                  type="number"
                  min={0}
                  step={10}
                  value={form.canone_base}
                  onChange={(e) => setForm((f) => ({ ...f, canone_base: e.target.value }))}
                  className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary"
                />
              </label>

              <label className="block">
                <span className="mb-1 block text-sm font-medium text-gray-700">Data scadenza</span>
                <input
                  type="date"
                  value={form.data_scadenza}
                  onChange={(e) => setForm((f) => ({ ...f, data_scadenza: e.target.value }))}
                  className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary"
                />
              </label>

              <label className="block">
                <span className="mb-1 block text-sm font-medium text-gray-700">
                  Motivazione <span className="text-red-500">*</span>
                </span>
                <textarea
                  required
                  minLength={10}
                  rows={3}
                  value={form.motivazione}
                  onChange={(e) => setForm((f) => ({ ...f, motivazione: e.target.value }))}
                  placeholder="Indica il motivo della modifica (min. 10 caratteri)..."
                  className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary"
                />
                {form.motivazione.length > 0 && form.motivazione.trim().length < 10 && (
                  <p className="mt-1 text-xs text-red-500">Minimo 10 caratteri richiesti.</p>
                )}
              </label>

              <div className="flex gap-2 pt-1">
                <button
                  type="button"
                  onClick={() => setOpen(false)}
                  className="flex-1 rounded-lg border border-gray-300 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50"
                >
                  Annulla
                </button>
                <button
                  type="submit"
                  disabled={isSubmitting}
                  className="flex-1 rounded-lg bg-primary py-2 text-sm font-medium text-white hover:bg-primary/90 disabled:opacity-50"
                >
                  {isSubmitting ? "Salvataggio..." : "Salva modifiche"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Storico modifiche */}
      {storico.length > 0 && (
        <div>
          <h4 className="mb-2 text-sm font-semibold text-gray-700">Storico modifiche</h4>
          <div className="overflow-hidden rounded-lg border border-gray-200">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gray-50">
                <tr>
                  {["Data", "Autore", "Campo", "Precedente", "Nuovo", "Motivazione"].map((h) => (
                    <th key={h} className="px-3 py-2 text-left text-xs font-medium uppercase tracking-wider text-gray-500">
                      {h}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-200 bg-white">
                {storico.map((entry) => (
                  <tr key={entry.id}>
                    <td className="whitespace-nowrap px-3 py-2 text-xs text-gray-500">{fmtDateTime(entry.ts)}</td>
                    <td className="px-3 py-2 text-xs text-gray-500">#{entry.operatore_id}</td>
                    <td className="px-3 py-2 text-xs font-medium text-gray-700">{entry.campo_modificato}</td>
                    <td className="px-3 py-2 text-xs text-gray-500 line-through">{entry.valore_precedente}</td>
                    <td className="px-3 py-2 text-xs text-gray-800">{entry.valore_nuovo}</td>
                    <td className="px-3 py-2 text-xs text-gray-500">{entry.motivazione}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
