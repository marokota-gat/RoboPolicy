// T2.2.2.2 — FE B2C: card proiezione sconto dinamica
import { useProiezioneSconto } from "../../hooks/useMobile";
import { fmtPercent } from "../../lib/formatters";

export function ProiezioneScontoCard() {
  const { data, isLoading } = useProiezioneSconto();

  if (isLoading) {
    return <div className="h-28 animate-pulse rounded-2xl bg-gray-200" />;
  }
  if (!data) return null;

  return (
    <div className="rounded-2xl bg-white p-5 shadow-sm">
      <p className="text-sm font-medium text-gray-500">Proiezione sconto</p>
      <div className="mt-2 flex items-baseline gap-2">
        <span className="text-3xl font-bold text-gray-900">
          {fmtPercent(data.sconto_proiettato)}
        </span>
        <span className="text-sm text-gray-400">
          (attuale: {fmtPercent(data.sconto_corrente)})
        </span>
      </div>
      {data.sessioni_per_fascia_successiva > 0 && (
        <p className="mt-2 text-xs text-blue-600">
          Ancora {data.sessioni_per_fascia_successiva} session
          {data.sessioni_per_fascia_successiva === 1 ? "e" : "i"} per la fascia successiva
        </p>
      )}
      <div className="mt-3 h-2 overflow-hidden rounded-full bg-gray-100">
        <div
          className="h-full rounded-full bg-blue-500 transition-all"
          style={{ width: `${Math.min((data.sconto_proiettato / 0.2) * 100, 100)}%` }}
        />
      </div>
    </div>
  );
}
