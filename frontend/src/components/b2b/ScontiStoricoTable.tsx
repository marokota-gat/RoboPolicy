// T2.2.3.2 — tabella storico variazioni sconto in dettaglio polizza
import type { ScontoHistoryEntry } from "../../types/models";
import { fmtDateTime, fmtPercent } from "../../lib/formatters";

interface Props {
  storico: ScontoHistoryEntry[];
}

export function ScontiStoricoTable({ storico }: Props) {
  if (storico.length === 0) {
    return <p className="text-sm text-gray-400">Nessuna variazione sconto registrata.</p>;
  }

  return (
    <div className="overflow-hidden rounded-lg border border-gray-200">
      <table className="min-w-full divide-y divide-gray-200">
        <thead className="bg-gray-50">
          <tr>
            {["Data", "Sconto token", "Sconto usura", "Sconto totale"].map((h) => (
              <th key={h} className="px-4 py-2.5 text-left text-xs font-medium uppercase tracking-wider text-gray-500">
                {h}
              </th>
            ))}
          </tr>
        </thead>
        <tbody className="divide-y divide-gray-200 bg-white">
          {storico.map((entry, i) => {
            const prev = storico[i + 1];
            const changed = prev && entry.sconto_tot !== prev.sconto_tot;
            return (
              <tr key={entry.id} className={changed ? "bg-yellow-50" : ""}>
                <td className="whitespace-nowrap px-4 py-2.5 text-xs text-gray-500">{fmtDateTime(entry.ts)}</td>
                <td className="px-4 py-2.5 text-sm text-gray-700">{fmtPercent(entry.sconto_tok)}</td>
                <td className="px-4 py-2.5 text-sm text-gray-700">{fmtPercent(entry.sconto_man)}</td>
                <td className="px-4 py-2.5 text-sm font-semibold text-blue-700">{fmtPercent(entry.sconto_tot)}</td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
