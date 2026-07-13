// T2.3.4.2 — FE B2B: UI filtri + bottone "Esporta Report Contabilità"
import { useState } from "react";
import { pagamentiApi } from "../../api/pagamenti";

export function ReportPage() {
  const [form, setForm] = useState({
    struttura_id: "",
    data_da: "",
    data_a: "",
    formato: "csv" as "csv" | "pdf",
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleExport = async () => {
    setLoading(true);
    setError(null);
    try {
      const blob = await pagamentiApi.exportReport({
        struttura_id: form.struttura_id ? Number(form.struttura_id) : undefined,
        data_da: form.data_da || undefined,
        data_a: form.data_a || undefined,
        formato: form.formato,
      });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `report-pagamenti-${new Date().toISOString().slice(0, 10)}.${form.formato}`;
      a.click();
      URL.revokeObjectURL(url);
    } catch {
      setError("Errore durante l'export del report. Riprova.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6 p-6">
      <h1 className="text-2xl font-semibold text-gray-900">Report Pagamenti</h1>

      <div className="rounded-xl border border-gray-200 bg-white p-6 shadow-sm">
        <h2 className="mb-4 text-base font-semibold text-gray-900">Filtri export</h2>

        <div className="grid gap-4 sm:grid-cols-2">
          <label className="block">
            <span className="mb-1 block text-sm font-medium text-gray-700">ID Struttura</span>
            <input
              type="number"
              value={form.struttura_id}
              onChange={(e) => setForm((f) => ({ ...f, struttura_id: e.target.value }))}
              placeholder="Tutte le strutture"
              className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary"
            />
          </label>

          <label className="block">
            <span className="mb-1 block text-sm font-medium text-gray-700">Formato</span>
            <select
              value={form.formato}
              onChange={(e) => setForm((f) => ({ ...f, formato: e.target.value as "csv" | "pdf" }))}
              className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary"
            >
              <option value="csv">CSV</option>
              <option value="pdf">PDF</option>
            </select>
          </label>

          <label className="block">
            <span className="mb-1 block text-sm font-medium text-gray-700">Dal</span>
            <input
              type="date"
              value={form.data_da}
              onChange={(e) => setForm((f) => ({ ...f, data_da: e.target.value }))}
              className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary"
            />
          </label>

          <label className="block">
            <span className="mb-1 block text-sm font-medium text-gray-700">Al</span>
            <input
              type="date"
              value={form.data_a}
              onChange={(e) => setForm((f) => ({ ...f, data_a: e.target.value }))}
              className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary"
            />
          </label>
        </div>

        {error && (
          <p className="mt-3 text-sm text-red-600">{error}</p>
        )}

        <button
          onClick={handleExport}
          disabled={loading}
          className="mt-5 w-full rounded-lg bg-primary py-2.5 text-sm font-semibold text-white hover:bg-primary/90 disabled:opacity-50 sm:w-auto sm:px-8"
        >
          {loading ? "Generazione..." : `Esporta Report (${form.formato.toUpperCase()})`}
        </button>
      </div>
    </div>
  );
}
