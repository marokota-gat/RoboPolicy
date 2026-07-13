// T2.2.3.2 — tabella storico variazioni sconto in dettaglio polizza
import { LineChart, Line, Tooltip, ResponsiveContainer } from "recharts";
import type { ScontoHistoryEntry, CausaSconto } from "../../types/models";
import { fmtDateTime, fmtPercent } from "../../lib/formatters";

const CAUSA_CONFIG: Record<CausaSconto, { label: string; cls: string }> = {
  token_update:      { label: "Aggiornamento token", cls: "bg-blue-100 text-blue-800" },
  sessione_chiusa:   { label: "Sessione completata", cls: "bg-green-100 text-green-800" },
  intervento_tecnico:{ label: "Intervento tecnico",  cls: "bg-orange-100 text-orange-800" },
};

function CausaBadge({ causa }: { causa?: CausaSconto }) {
  if (!causa) return <span className="text-xs text-gray-400">—</span>;
  const { label, cls } = CAUSA_CONFIG[causa];
  return (
    <span className={`inline-flex rounded-full px-2 py-0.5 text-xs font-medium ${cls}`}>
      {label}
    </span>
  );
}

function delta(curr: number, prev: number | undefined): string {
  if (prev === undefined) return fmtPercent(curr);
  const d = curr - prev;
  const sign = d >= 0 ? "+" : "";
  return `${fmtPercent(prev)} → ${fmtPercent(curr)} (${sign}${(d * 100).toFixed(1)}%)`;
}

interface Props {
  storico: ScontoHistoryEntry[];
}

export function ScontiStoricoTable({ storico }: Props) {
  if (storico.length === 0) {
    return <p className="text-sm text-gray-400">Nessuna variazione sconto registrata.</p>;
  }

  // Sparkline data — cronologico (più vecchio prima)
  const sparkData = [...storico].reverse().map((e) => ({ s_tot: +(e.sconto_tot * 100).toFixed(1) }));

  return (
    <div className="space-y-4">
      {/* Sparkline */}
      <div className="rounded-xl border border-gray-200 bg-white p-4">
        <p className="mb-2 text-xs font-medium text-gray-500">Andamento sconto totale</p>
        <ResponsiveContainer width="100%" height={60}>
          <LineChart data={sparkData}>
            <Line
              type="monotone"
              dataKey="s_tot"
              stroke="#3b82f6"
              strokeWidth={2}
              dot={false}
            />
            <Tooltip
              formatter={(v: number) => [`${v}%`, "s_tot"]}
              contentStyle={{ fontSize: 11, borderRadius: 6, border: "1px solid #e5e7eb" }}
            />
          </LineChart>
        </ResponsiveContainer>
      </div>

      {/* Tabella */}
      <div className="overflow-x-auto rounded-lg border border-gray-200">
        <table className="min-w-full divide-y divide-gray-200">
          <thead className="bg-gray-50">
            <tr>
              {["Data", "s_tok (prec → nuovo)", "s_man (prec → nuovo)", "s_tot", "Causa"].map((h) => (
                <th key={h} className="px-4 py-2.5 text-left text-xs font-medium uppercase tracking-wider text-gray-500 whitespace-nowrap">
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
                  <td className="whitespace-nowrap px-4 py-2.5 text-xs text-gray-500">
                    {fmtDateTime(entry.ts)}
                  </td>
                  <td className="px-4 py-2.5 text-xs text-gray-700">
                    {delta(entry.sconto_tok, prev?.sconto_tok)}
                  </td>
                  <td className="px-4 py-2.5 text-xs text-gray-700">
                    {delta(entry.sconto_man, prev?.sconto_man)}
                  </td>
                  <td className="px-4 py-2.5 text-sm font-semibold text-blue-700">
                    {fmtPercent(entry.sconto_tot)}
                  </td>
                  <td className="px-4 py-2.5">
                    <CausaBadge causa={entry.causa} />
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}
