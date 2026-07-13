// T3.3.3.1 — FE B2B: layout a schede paziente (Sessioni/Token/Pagamenti/Polizza)
import { useState } from "react";
import { useParams } from "react-router-dom";
import { usePazienteAggregato } from "../../hooks/usePazienti";
import { fmtDate, fmtDateTime, fmtEuro, fmtPercent, fmtWh } from "../../lib/formatters";

type TabId = "sessioni" | "token" | "pagamenti" | "polizza";
const TABS: { id: TabId; label: string }[] = [
  { id: "sessioni", label: "Sessioni" },
  { id: "token", label: "Token" },
  { id: "pagamenti", label: "Pagamenti" },
  { id: "polizza", label: "Polizza" },
];

const STATO_PAG_COLORS: Record<string, string> = {
  PENDING: "bg-yellow-100 text-yellow-800",
  AUTHORIZED: "bg-blue-100 text-blue-800",
  SETTLED: "bg-green-100 text-green-800",
  FAILED: "bg-red-100 text-red-800",
};

export function PazienteDettaglioPage() {
  const { id } = useParams<{ id: string }>();
  const pazienteId = Number(id ?? 0);
  const [tab, setTab] = useState<TabId>("sessioni");

  const { data, isLoading, isError } = usePazienteAggregato(pazienteId);

  if (isLoading) {
    return (
      <div className="p-6 space-y-4">
        <div className="h-8 w-48 animate-pulse rounded bg-gray-200" />
        <div className="h-64 animate-pulse rounded-xl bg-gray-100" />
      </div>
    );
  }
  if (isError || !data) {
    return <p className="p-6 text-sm text-red-600">Errore nel caricamento del paziente.</p>;
  }

  const { paziente, polizza, sessioni, pagamenti, token_summary } = data;

  return (
    <div className="space-y-5 p-6">
      <div>
        <h1 className="text-2xl font-semibold text-gray-900">
          {paziente.nome} {paziente.cognome}
        </h1>
        <p className="text-sm text-gray-500 font-mono">{paziente.codice_fiscale}</p>
        <p className="text-sm text-gray-500">{paziente.email}</p>
      </div>

      {/* Tab bar */}
      <div className="flex gap-1 rounded-xl bg-gray-100 p-1">
        {TABS.map((t) => (
          <button
            key={t.id}
            onClick={() => setTab(t.id)}
            className={`flex-1 rounded-lg py-2 text-sm font-medium transition-colors ${
              tab === t.id
                ? "bg-white text-gray-900 shadow-sm"
                : "text-gray-500 hover:text-gray-700"
            }`}
          >
            {t.label}
          </button>
        ))}
      </div>

      {/* Sessioni tab */}
      {tab === "sessioni" && (
        <div className="overflow-hidden rounded-lg border border-gray-200 bg-white shadow-sm">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                {["ID", "Inizio", "Fine", "Energia", "W cum."].map((h) => (
                  <th key={h} className="px-4 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500">{h}</th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-200">
              {sessioni.map((s) => (
                <tr key={s.id} className="hover:bg-gray-50">
                  <td className="px-4 py-3 text-sm text-gray-500">#{s.id}</td>
                  <td className="whitespace-nowrap px-4 py-3 text-sm text-gray-700">{fmtDateTime(s.ts_inizio)}</td>
                  <td className="whitespace-nowrap px-4 py-3 text-sm text-gray-500">{s.ts_fine ? fmtDateTime(s.ts_fine) : "—"}</td>
                  <td className="px-4 py-3 text-sm tabular-nums text-gray-700">{s.energia_wh !== null ? fmtWh(s.energia_wh) : "—"}</td>
                  <td className="px-4 py-3 text-sm tabular-nums text-gray-500">{s.W_cumulativo?.toLocaleString("it-IT") ?? "—"}</td>
                </tr>
              ))}
              {sessioni.length === 0 && (
                <tr><td colSpan={5} className="px-4 py-6 text-center text-sm text-gray-400">Nessuna sessione</td></tr>
              )}
            </tbody>
          </table>
        </div>
      )}

      {/* Token tab */}
      {tab === "token" && (
        <div className="grid grid-cols-3 gap-4">
          {[
            { label: "Saldo token", value: token_summary.saldo_corrente.toLocaleString("it-IT") },
            { label: "Media 30gg", value: token_summary.media_30gg.toFixed(1) },
            { label: "Sconto corrente", value: fmtPercent(token_summary.sconto_corrente) },
          ].map(({ label, value }) => (
            <div key={label} className="rounded-xl border border-gray-200 bg-white p-4 shadow-sm">
              <p className="text-xs text-gray-500">{label}</p>
              <p className="mt-1 text-xl font-bold text-gray-900">{value}</p>
            </div>
          ))}
        </div>
      )}

      {/* Pagamenti tab */}
      {tab === "pagamenti" && (
        <div className="overflow-hidden rounded-lg border border-gray-200 bg-white shadow-sm">
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                {["ID", "Importo", "Stato", "Data"].map((h) => (
                  <th key={h} className="px-4 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500">{h}</th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-200">
              {pagamenti.map((p) => (
                <tr key={p.id} className="hover:bg-gray-50">
                  <td className="px-4 py-3 text-sm text-gray-500">#{p.id}</td>
                  <td className="px-4 py-3 text-sm tabular-nums text-gray-700">{fmtEuro(p.importo_centesimi / 100)}</td>
                  <td className="px-4 py-3">
                    <span className={`inline-flex rounded-full px-2 py-0.5 text-xs font-medium ${STATO_PAG_COLORS[p.stato] ?? "bg-gray-100 text-gray-700"}`}>
                      {p.stato}
                    </span>
                  </td>
                  <td className="whitespace-nowrap px-4 py-3 text-sm text-gray-500">{fmtDateTime(p.data_esecuzione)}</td>
                </tr>
              ))}
              {pagamenti.length === 0 && (
                <tr><td colSpan={4} className="px-4 py-6 text-center text-sm text-gray-400">Nessun pagamento</td></tr>
              )}
            </tbody>
          </table>
        </div>
      )}

      {/* Polizza tab */}
      {tab === "polizza" && (
        <div className="rounded-xl border border-gray-200 bg-white p-5 shadow-sm">
          {!polizza ? (
            <p className="text-sm text-gray-400">Nessuna polizza attiva.</p>
          ) : (
            <dl className="space-y-3">
              {[
                { label: "ID Polizza", value: `#${polizza.id}` },
                { label: "Tipologia", value: polizza.tipologia },
                { label: "Canone base", value: fmtEuro(polizza.canone_base) },
                { label: "Sconto", value: fmtPercent(polizza.sconto_percentuale) },
                { label: "Scadenza", value: fmtDate(polizza.data_scadenza) },
                { label: "Stato", value: polizza.stato },
              ].map(({ label, value }) => (
                <div key={label} className="flex justify-between border-b border-gray-100 pb-2 last:border-0 last:pb-0">
                  <dt className="text-sm text-gray-500">{label}</dt>
                  <dd className="text-sm font-medium text-gray-800 capitalize">{value}</dd>
                </div>
              ))}
            </dl>
          )}
        </div>
      )}
    </div>
  );
}
