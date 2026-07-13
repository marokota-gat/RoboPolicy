// T3.2.1.1 — FE B2B: scheda diagnostica robot con KPI
// T3.2.2.2 — FE B2B: grafico barre orizzontali comparazione usura robot
// T1.2.2.2 / T1.2.2.3 — grafico usura per robot con soglia
import { useState } from "react";
import { useParams } from "react-router-dom";
import { useStoricoUsura, useComparazioneUsura } from "../../hooks/useRobots";
import { UsuraChart } from "../../components/b2b/UsuraChart";

function ComparazioneBar({ label, pct, highlight }: { label: string; pct: number; highlight?: boolean }) {
  return (
    <div className="flex items-center gap-3">
      <span className="w-24 shrink-0 text-right text-xs text-gray-500 font-mono">{label}</span>
      <div className="flex-1 overflow-hidden rounded-full bg-gray-100 h-4">
        <div
          className={`h-full rounded-full transition-all ${
            pct >= 100 ? "bg-red-500" : pct >= 80 ? "bg-orange-400" : "bg-blue-500"
          } ${highlight ? "ring-2 ring-offset-1 ring-blue-400" : ""}`}
          style={{ width: `${Math.min(pct, 100)}%` }}
        />
      </div>
      <span className={`w-12 text-right text-xs font-medium tabular-nums ${
        pct >= 100 ? "text-red-600" : pct >= 80 ? "text-orange-500" : "text-gray-700"
      }`}>
        {pct.toFixed(0)}%
      </span>
    </div>
  );
}

export function DiagnosticaRobotPage() {
  const { id } = useParams<{ id: string }>();
  const robotId = Number(id ?? 0);

  // For comparazione, we need struttura_id — placeholder until robot detail endpoint is available
  const [strutturaId] = useState(1);

  const { data: usura, isLoading: usuraLoading, isError: usuraError } = useStoricoUsura(robotId);
  const { data: comparazione } = useComparazioneUsura(strutturaId);

  const robot = comparazione?.find((r) => r.robot_id === robotId);

  return (
    <div className="space-y-5 p-6">
      <h1 className="text-2xl font-semibold text-gray-900">
        Diagnostica Robot #{robotId}
      </h1>

      {robot && (
        <div className="grid grid-cols-3 gap-4">
          {[
            { label: "N. serie", value: robot.numero_serie },
            { label: "W corrente", value: robot.W_corrente.toLocaleString("it-IT") },
            { label: "% usura", value: `${robot.percentuale_usura.toFixed(0)}%` },
          ].map(({ label, value }) => (
            <div key={label} className="rounded-xl border border-gray-200 bg-white p-4 shadow-sm">
              <p className="text-xs text-gray-500">{label}</p>
              <p className="mt-1 text-xl font-bold text-gray-900">{value}</p>
            </div>
          ))}
        </div>
      )}

      {usuraLoading && (
        <div className="h-64 animate-pulse rounded-xl bg-gray-100" />
      )}
      {usuraError && (
        <p className="text-sm text-red-600">Errore nel caricamento dello storico usura.</p>
      )}
      {usura && usura.storico.length > 0 && (
        <UsuraChart storico={usura.storico} W_soglia={usura.W_soglia} robotId={robotId} />
      )}

      {comparazione && comparazione.length > 0 && (
        <div className="rounded-xl border border-gray-200 bg-white p-5 shadow-sm">
          <h3 className="mb-4 text-sm font-semibold text-gray-800">Comparazione usura — Struttura #{strutturaId}</h3>
          <div className="space-y-2.5">
            {comparazione
              .slice()
              .sort((a, b) => b.percentuale_usura - a.percentuale_usura)
              .map((r) => (
                <ComparazioneBar
                  key={r.robot_id}
                  label={r.numero_serie}
                  pct={r.percentuale_usura}
                  highlight={r.robot_id === robotId}
                />
              ))}
          </div>
        </div>
      )}
    </div>
  );
}
