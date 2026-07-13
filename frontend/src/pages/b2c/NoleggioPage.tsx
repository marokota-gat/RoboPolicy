// T4.2.1.1 — FE B2C: vista "Il mio Noleggio" con contratto e transazioni
// T4.2.2.1 — FE B2C: bottone "Scarica Ricevuta" per pagamenti SETTLED
// TODO: replace CURRENT_POLIZZA_ID placeholder with auth context polizza_id
//       and CURRENT_PAZIENTE_ID with auth user.id once auth is wired
import { useState } from "react";
import { pagamentiApi } from "../../api/pagamenti";
import { useQuery } from "@tanstack/react-query";
import { usePolizze } from "../../hooks/usePolizze";
import { fmtDate, fmtEuro, fmtDateTime } from "../../lib/formatters";

const STATO_COLORS: Record<string, string> = {
  PENDING: "bg-yellow-100 text-yellow-800",
  AUTHORIZED: "bg-blue-100 text-blue-800",
  SETTLED: "bg-green-100 text-green-800",
  FAILED: "bg-red-100 text-red-800",
};

function useCurrentPagamenti(polizzaId: number) {
  return useQuery({
    queryKey: ["pagamenti", "polizza", polizzaId],
    queryFn: () => pagamentiApi.getByPolizza(polizzaId),
    enabled: polizzaId > 0,
  });
}

export function NoleggioPage() {
  const [downloadingId, setDownloadingId] = useState<number | null>(null);

  // TODO: use auth context to get the current user's polizza_id
  // Using first polizza from API as placeholder
  const { data: polizze } = usePolizze();
  const myPolizza = polizze?.items[0] ?? null;
  const { data: pagamenti, isLoading } = useCurrentPagamenti(myPolizza?.id ?? 0);

  const handleDownloadRicevuta = async (pagamentoId: number) => {
    setDownloadingId(pagamentoId);
    try {
      const blob = await pagamentiApi.downloadRicevuta(pagamentoId);
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `ricevuta-${pagamentoId}.pdf`;
      a.click();
      URL.revokeObjectURL(url);
    } finally {
      setDownloadingId(null);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 pb-8">
      <header className="bg-blue-600 px-4 pb-6 pt-12 text-white">
        <p className="text-sm font-medium text-blue-200">Contratto</p>
        <h1 className="mt-1 text-2xl font-bold">Il mio noleggio</h1>
      </header>

      <div className="-mt-4 space-y-4 px-4">
        {/* Riepilogo polizza */}
        {myPolizza && (
          <div className="rounded-2xl bg-white p-5 shadow-sm">
            <h2 className="mb-3 text-sm font-semibold text-gray-800">Dettaglio polizza</h2>
            <dl className="space-y-2">
              {[
                { label: "Tipologia", value: myPolizza.tipologia },
                { label: "Canone base", value: fmtEuro(myPolizza.canone_base) },
                { label: "Sconto attuale", value: `${(myPolizza.sconto_percentuale * 100).toFixed(0)}%` },
                { label: "Scadenza", value: fmtDate(myPolizza.data_scadenza) },
                { label: "Stato", value: myPolizza.stato },
              ].map(({ label, value }) => (
                <div key={label} className="flex justify-between">
                  <dt className="text-sm text-gray-500">{label}</dt>
                  <dd className="text-sm font-medium text-gray-800 capitalize">{value}</dd>
                </div>
              ))}
            </dl>
          </div>
        )}

        {/* Storico pagamenti */}
        <div className="rounded-2xl bg-white p-5 shadow-sm">
          <h2 className="mb-3 text-sm font-semibold text-gray-800">Storico pagamenti</h2>
          {isLoading && (
            <div className="space-y-2">
              {[...Array(3)].map((_, i) => (
                <div key={i} className="h-12 animate-pulse rounded-xl bg-gray-100" />
              ))}
            </div>
          )}
          {!isLoading && (pagamenti ?? []).length === 0 && (
            <p className="text-sm text-gray-400">Nessun pagamento trovato.</p>
          )}
          <div className="space-y-2">
            {(pagamenti ?? []).map((p) => (
              <div key={p.id} className="flex items-center justify-between rounded-xl border border-gray-100 px-4 py-3">
                <div>
                  <p className="text-sm font-medium text-gray-900">{fmtEuro(p.importo_centesimi / 100)}</p>
                  <p className="text-xs text-gray-500">{fmtDateTime(p.data_esecuzione)}</p>
                </div>
                <div className="flex items-center gap-2">
                  <span className={`rounded-full px-2 py-0.5 text-xs font-medium ${STATO_COLORS[p.stato] ?? "bg-gray-100 text-gray-700"}`}>
                    {p.stato}
                  </span>
                  {p.stato === "SETTLED" && (
                    <button
                      onClick={() => handleDownloadRicevuta(p.id)}
                      disabled={downloadingId === p.id}
                      className="rounded-lg border border-gray-200 px-3 py-1 text-xs font-medium text-gray-700 hover:bg-gray-50 disabled:opacity-50"
                    >
                      {downloadingId === p.id ? "..." : "Ricevuta"}
                    </button>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
