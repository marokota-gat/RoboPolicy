// T3.1.1.2 — FE B2B: griglia flotta robot con badge stati
// TODO: replace mockRobots / mockDisponibilita with useFlotta() + useDisponibilita()
//       when backend #21 (T3.1.1.1 — API GET flotta) is completed
import { useState } from "react";
import { RobotStatusBadge } from "../../components/b2b/RobotStatusBadge";
import { StockCriticalAlert } from "../../components/b2b/StockCriticalAlert";
import { mockRobots, mockDisponibilita } from "../../mock/robots";
import { STOCK_CRITICAL_THRESHOLD } from "../../lib/constants";
import type { Robot } from "../../types/models";

const STATUS_OPTIONS: Array<{ value: Robot["stato"] | ""; label: string }> = [
  { value: "", label: "Tutti" },
  { value: "disponibile", label: "Disponibili" },
  { value: "in_uso", label: "In uso" },
  { value: "manutenzione", label: "Manutenzione" },
  { value: "inattivo", label: "Inattivi" },
];

export function FleetPage() {
  const [filtroStato, setFiltroStato] = useState<Robot["stato"] | "">("");

  // TODO: swap with const { data, isLoading } = useFlotta({ stato: filtroStato || undefined });
  const robots = filtroStato
    ? mockRobots.filter((r) => r.stato === filtroStato)
    : mockRobots;
  const disponibilita = mockDisponibilita;
  const isCritical = disponibilita.percentuale / 100 < STOCK_CRITICAL_THRESHOLD;

  return (
    <div className="space-y-4 p-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-semibold text-gray-900">Parco Robot</h1>
        <span className="text-sm text-gray-500">
          {disponibilita.disponibili} / {disponibilita.totali} disponibili
        </span>
      </div>

      {isCritical && (
        <StockCriticalAlert percentuale={disponibilita.percentuale} />
      )}

      <div className="flex gap-2">
        {STATUS_OPTIONS.map((opt) => (
          <button
            key={opt.value}
            onClick={() => setFiltroStato(opt.value as Robot["stato"] | "")}
            className={`rounded-full border px-3 py-1 text-sm font-medium transition-colors ${
              filtroStato === opt.value
                ? "border-blue-600 bg-blue-600 text-white"
                : "border-gray-300 bg-white text-gray-700 hover:border-blue-400"
            }`}
          >
            {opt.label}
          </button>
        ))}
      </div>

      <div className="overflow-hidden rounded-lg border border-gray-200 bg-white shadow-sm">
        <table className="min-w-full divide-y divide-gray-200">
          <thead className="bg-gray-50">
            <tr>
              {["N. Serie", "Modello", "Stato", "W corrente", "W soglia", "% usura", "Struttura"].map(
                (h) => (
                  <th
                    key={h}
                    className="px-4 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500"
                  >
                    {h}
                  </th>
                )
              )}
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-200">
            {robots.map((robot) => {
              const pct = Math.round((robot.W_corrente / robot.W_soglia) * 100);
              return (
                <tr key={robot.id} className="hover:bg-gray-50">
                  <td className="whitespace-nowrap px-4 py-3 text-sm font-mono text-gray-900">
                    {robot.numero_serie}
                  </td>
                  <td className="whitespace-nowrap px-4 py-3 text-sm text-gray-700">
                    {robot.modello}
                  </td>
                  <td className="whitespace-nowrap px-4 py-3">
                    <RobotStatusBadge stato={robot.stato} />
                  </td>
                  <td className="whitespace-nowrap px-4 py-3 text-sm tabular-nums text-gray-700">
                    {robot.W_corrente.toLocaleString("it-IT")}
                  </td>
                  <td className="whitespace-nowrap px-4 py-3 text-sm tabular-nums text-gray-500">
                    {robot.W_soglia.toLocaleString("it-IT")}
                  </td>
                  <td className="whitespace-nowrap px-4 py-3">
                    <div className="flex items-center gap-2">
                      <div className="h-2 w-24 overflow-hidden rounded-full bg-gray-200">
                        <div
                          className={`h-full rounded-full ${
                            pct >= 100
                              ? "bg-red-500"
                              : pct >= 80
                              ? "bg-orange-400"
                              : "bg-green-500"
                          }`}
                          style={{ width: `${Math.min(pct, 100)}%` }}
                        />
                      </div>
                      <span
                        className={`text-xs font-medium ${
                          pct >= 100
                            ? "text-red-600"
                            : pct >= 80
                            ? "text-orange-500"
                            : "text-gray-600"
                        }`}
                      >
                        {pct}%
                      </span>
                    </div>
                  </td>
                  <td className="whitespace-nowrap px-4 py-3 text-sm text-gray-500">
                    {robot.struttura_id ? `Struttura #${robot.struttura_id}` : "—"}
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
