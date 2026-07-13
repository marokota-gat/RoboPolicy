// T5.1.2.2 — FE B2B: widget sysadmin con indicatori stato sistema
import { useSistemaHealth } from "../../hooks/useSistema";

function StatusDot({ ok }: { ok: boolean }) {
  return (
    <span
      className={`inline-block h-2.5 w-2.5 rounded-full ${ok ? "bg-green-500" : "bg-red-500"}`}
      aria-label={ok ? "OK" : "Errore"}
    />
  );
}

export function AdminPage() {
  const { data, isLoading, isError, dataUpdatedAt } = useSistemaHealth();

  return (
    <div className="space-y-6 p-6">
      <h1 className="text-2xl font-semibold text-gray-900">Admin — Stato sistema</h1>

      <div className="rounded-xl border border-gray-200 bg-white p-6 shadow-sm">
        <div className="mb-4 flex items-center justify-between">
          <h2 className="text-base font-semibold text-gray-900">Sistema Health</h2>
          {dataUpdatedAt > 0 && (
            <span className="text-xs text-gray-400">
              Aggiornato: {new Date(dataUpdatedAt).toLocaleTimeString("it-IT")}
            </span>
          )}
        </div>

        {isLoading && (
          <div className="space-y-3">
            {[...Array(3)].map((_, i) => (
              <div key={i} className="h-8 animate-pulse rounded bg-gray-100" />
            ))}
          </div>
        )}

        {isError && (
          <p className="text-sm text-red-600">Impossibile raggiungere il backend.</p>
        )}

        {data && (
          <dl className="space-y-4">
            <div className="flex items-center justify-between border-b border-gray-100 pb-3">
              <dt className="text-sm text-gray-600">Redis</dt>
              <dd className="flex items-center gap-2">
                <StatusDot ok={data.redis_ok} />
                <span className={`text-sm font-medium ${data.redis_ok ? "text-green-700" : "text-red-700"}`}>
                  {data.redis_ok ? "Connesso" : "Disconnesso"}
                </span>
              </dd>
            </div>

            <div className="flex items-center justify-between border-b border-gray-100 pb-3">
              <dt className="text-sm text-gray-600">Latenza API</dt>
              <dd className={`text-sm font-medium tabular-nums ${data.latenza_ms > 500 ? "text-orange-600" : "text-gray-800"}`}>
                {data.latenza_ms} ms
              </dd>
            </div>

            <div className="flex items-center justify-between border-b border-gray-100 pb-3">
              <dt className="text-sm text-gray-600">Messaggi in coda (Vector DB)</dt>
              <dd className="flex items-center gap-2">
                <span className={`text-sm font-medium tabular-nums ${data.messaggi_in_coda > 100 ? "text-red-700" : "text-gray-800"}`}>
                  {data.messaggi_in_coda.toLocaleString("it-IT")}
                </span>
                {data.allarme_coda && (
                  <span className="rounded-full bg-red-100 px-2 py-0.5 text-xs font-medium text-red-700">
                    ALLARME
                  </span>
                )}
              </dd>
            </div>

            <div className="flex items-center justify-between">
              <dt className="text-sm text-gray-600">Stato generale</dt>
              <dd className="flex items-center gap-2">
                <StatusDot ok={data.redis_ok && !data.allarme_coda} />
                <span className={`text-sm font-medium ${data.redis_ok && !data.allarme_coda ? "text-green-700" : "text-orange-700"}`}>
                  {data.redis_ok && !data.allarme_coda ? "Operativo" : "Attenzione richiesta"}
                </span>
              </dd>
            </div>
          </dl>
        )}
      </div>
    </div>
  );
}
