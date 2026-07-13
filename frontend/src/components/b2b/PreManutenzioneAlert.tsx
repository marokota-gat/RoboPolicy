// T1.2.3.2 — FE B2B: banner arancione pre-manutenzione in dashboard
import type { Robot } from "../../types/models";

interface Props {
  robots: Robot[];
  sogliaPerc?: number; // default 80%
}

export function PreManutenzioneAlert({ robots, sogliaPerc = 80 }: Props) {
  const atRisk = robots.filter(
    (r) => (r.W_corrente / r.W_soglia) * 100 >= sogliaPerc && r.stato !== "MANUTENZIONE"
  );
  if (atRisk.length === 0) return null;

  return (
    <div className="flex items-start gap-3 rounded-xl border border-orange-200 bg-orange-50 px-4 py-3">
      <span className="mt-0.5 text-orange-500" aria-hidden>&#9888;</span>
      <div>
        <p className="text-sm font-semibold text-orange-800">
          Pre-manutenzione: {atRisk.length}{" "}
          {atRisk.length === 1 ? "robot vicino" : "robot vicini"} alla soglia
        </p>
        <ul className="mt-1 space-y-0.5">
          {atRisk.map((r) => {
            const pct = Math.round((r.W_corrente / r.W_soglia) * 100);
            return (
              <li key={r.id} className="text-xs text-orange-700">
                {r.numero_serie} — {r.modello}: {pct}% usura
              </li>
            );
          })}
        </ul>
      </div>
    </div>
  );
}
