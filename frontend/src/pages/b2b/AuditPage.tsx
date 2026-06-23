// T5.2.3.2 — FE B2B: scheda DPO Audit con filtri ed export CSV
// TODO: replace mockEntryLog with useEntryLog(filtri) when backend #47/#63 exposes GET /sistema/audit
//       (backend #63 T5.2.3.1 EntryLog table completed — waiting on API endpoint from #47)
import { useState } from "react";
import { fmtDateTime } from "../../lib/formatters";
import type { EntryLog } from "../../types/models";
import type { EntryLogFiltri } from "../../types/api";

const mockEntryLog: EntryLog[] = [
  { id: 1, direzione: "OUTBOUND", payload: { userId: 1, sessionId: 101, ts: "2026-06-23T09:45:00Z" }, stato: "OK", ts: "2026-06-23T09:45:01Z", utente_id: 1 },
  { id: 2, direzione: "INBOUND", payload: { tipo: "sconto", valore: 0.12 }, stato: "OK", ts: "2026-06-23T08:00:00Z", utente_id: 1 },
  { id: 3, direzione: "OUTBOUND", payload: { userId: 2, sessionId: 99, ts: "2026-06-22T14:50:00Z" }, stato: "INVALID", ts: "2026-06-22T14:50:01Z", utente_id: 2 },
  { id: 4, direzione: "INBOUND", payload: { tipo: "sconto", valore: 0.08 }, stato: "ERROR", ts: "2026-06-21T10:00:00Z", utente_id: 2 },
];

const STATO_COLORS: Record<EntryLog["stato"], string> = {
  OK: "bg-green-100 text-green-800",
  INVALID: "bg-yellow-100 text-yellow-800",
  ERROR: "bg-red-100 text-red-800",
};

function downloadCsv(rows: EntryLog[]) {
  const header = "id,direzione,stato,utente_id,ts";
  const lines = rows.map((r) => `${r.id},${r.direzione},${r.stato},${r.utente_id ?? ""},${r.ts}`);
  const blob = new Blob([[header, ...lines].join("\n")], { type: "text/csv" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `audit-${new Date().toISOString().slice(0, 10)}.csv`;
  a.click();
  URL.revokeObjectURL(url);
}

export function AuditPage() {
  const [filtri, setFiltri] = useState<Pick<EntryLogFiltri, "direzione" | "stato" | "data_da" | "data_a">>({
    direzione: undefined,
    stato: undefined,
    data_da: "",
    data_a: "",
  });

  // TODO: const { data, isLoading } = useEntryLog(filtri);
  const rows = mockEntryLog.filter((r) => {
    if (filtri.direzione && r.direzione !== filtri.direzione) return false;
    if (filtri.stato && r.stato !== filtri.stato) return false;
    if (filtri.data_da && r.ts < filtri.data_da) return false;
    if (filtri.data_a && r.ts > filtri.data_a + "T23:59:59Z") return false;
    return true;
  });

  return (
    <div className="space-y-5 p-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold text-gray-900">Audit Log</h1>
          <p className="text-sm text-gray-500">Registro inbound/outbound per il DPO</p>
        </div>
        <button
          onClick={() => downloadCsv(rows)}
          className="rounded-lg border border-gray-300 bg-white px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50"
        >
          Esporta CSV
        </button>
      </div>

      {/* Filtri */}
      <div className="flex flex-wrap gap-3 rounded-xl bg-gray-50 p-4">
        <label className="flex flex-col gap-1">
          <span className="text-xs font-medium text-gray-600">Direzione</span>
          <select
            value={filtri.direzione ?? ""}
            onChange={(e) => setFiltri((f) => ({ ...f, direzione: (e.target.value as EntryLog["direzione"]) || undefined }))}
            className="rounded-md border border-gray-300 px-2.5 py-1.5 text-sm focus:border-primary focus:outline-none"
          >
            <option value="">Tutte</option>
            <option value="INBOUND">Inbound</option>
            <option value="OUTBOUND">Outbound</option>
          </select>
        </label>

        <label className="flex flex-col gap-1">
          <span className="text-xs font-medium text-gray-600">Stato</span>
          <select
            value={filtri.stato ?? ""}
            onChange={(e) => setFiltri((f) => ({ ...f, stato: (e.target.value as EntryLog["stato"]) || undefined }))}
            className="rounded-md border border-gray-300 px-2.5 py-1.5 text-sm focus:border-primary focus:outline-none"
          >
            <option value="">Tutti</option>
            <option value="OK">OK</option>
            <option value="INVALID">Invalid</option>
            <option value="ERROR">Error</option>
          </select>
        </label>

        <label className="flex flex-col gap-1">
          <span className="text-xs font-medium text-gray-600">Dal</span>
          <input
            type="date"
            value={filtri.data_da}
            onChange={(e) => setFiltri((f) => ({ ...f, data_da: e.target.value }))}
            className="rounded-md border border-gray-300 px-2.5 py-1.5 text-sm focus:border-primary focus:outline-none"
          />
        </label>

        <label className="flex flex-col gap-1">
          <span className="text-xs font-medium text-gray-600">Al</span>
          <input
            type="date"
            value={filtri.data_a}
            onChange={(e) => setFiltri((f) => ({ ...f, data_a: e.target.value }))}
            className="rounded-md border border-gray-300 px-2.5 py-1.5 text-sm focus:border-primary focus:outline-none"
          />
        </label>
      </div>

      <div className="overflow-hidden rounded-lg border border-gray-200 bg-white shadow-sm">
        <table className="min-w-full divide-y divide-gray-200">
          <thead className="bg-gray-50">
            <tr>
              {["ID", "Direzione", "Stato", "Utente", "Timestamp", "Payload"].map((h) => (
                <th key={h} className="px-4 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500">
                  {h}
                </th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-200">
            {rows.map((r) => (
              <tr key={r.id} className="hover:bg-gray-50">
                <td className="px-4 py-3 text-sm tabular-nums text-gray-500">#{r.id}</td>
                <td className="px-4 py-3">
                  <span className={`inline-flex rounded-full px-2 py-0.5 text-xs font-medium ${
                    r.direzione === "INBOUND" ? "bg-blue-100 text-blue-800" : "bg-purple-100 text-purple-800"
                  }`}>
                    {r.direzione}
                  </span>
                </td>
                <td className="px-4 py-3">
                  <span className={`inline-flex rounded-full px-2 py-0.5 text-xs font-medium ${STATO_COLORS[r.stato]}`}>
                    {r.stato}
                  </span>
                </td>
                <td className="px-4 py-3 text-sm text-gray-600">{r.utente_id ? `#${r.utente_id}` : "—"}</td>
                <td className="whitespace-nowrap px-4 py-3 text-sm text-gray-500">{fmtDateTime(r.ts)}</td>
                <td className="px-4 py-3">
                  <code className="rounded bg-gray-100 px-1.5 py-0.5 text-xs text-gray-700">
                    {JSON.stringify(r.payload).slice(0, 60)}…
                  </code>
                </td>
              </tr>
            ))}
            {rows.length === 0 && (
              <tr>
                <td colSpan={6} className="px-4 py-8 text-center text-sm text-gray-400">
                  Nessun record trovato con i filtri selezionati
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
