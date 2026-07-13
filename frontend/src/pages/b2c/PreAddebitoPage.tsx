// T2.3.2.2 — FE B2C: push + UI approvazione/review pre-addebito
// TODO: Replace mock data with GET /mobile/pre-addebito when backend endpoint is added
// (backend #49 generates the document — dedicated mobile GET endpoint pending)
import { fmtEuro, fmtDate } from "../../lib/formatters";

interface PreAddebitoInfo {
  polizza_id: number;
  canone_base: number;
  sconto_percentuale: number;
  importo_finale: number;
  data_addebito: string;
  tipologia: string;
}

const mockPreAddebito: PreAddebitoInfo = {
  polizza_id: 1,
  canone_base: 299,
  sconto_percentuale: 0.1086,
  importo_finale: 266.43,
  data_addebito: "2026-06-26",
  tipologia: "ibrida",
};

export function PreAddebitoPage() {
  const info = mockPreAddebito;

  return (
    <div className="min-h-screen bg-gray-50 pb-8">
      <header className="bg-blue-600 px-4 pb-6 pt-12 text-white">
        <p className="text-sm font-medium text-blue-200">Prossimo addebito</p>
        <h1 className="mt-1 text-2xl font-bold">Riepilogo pre-addebito</h1>
      </header>

      <div className="-mt-4 space-y-4 px-4">
        <div className="rounded-2xl bg-white p-5 shadow-sm">
          <div className="mb-4 flex items-center gap-3 rounded-xl bg-orange-50 px-4 py-3">
            <span className="text-orange-500 text-lg" aria-hidden>&#9888;</span>
            <p className="text-sm text-orange-800 font-medium">
              Addebito previsto il {fmtDate(info.data_addebito)}
            </p>
          </div>

          <dl className="space-y-3">
            <div className="flex justify-between border-b border-gray-100 pb-2">
              <dt className="text-sm text-gray-500">Tipologia polizza</dt>
              <dd className="text-sm font-medium text-gray-800 capitalize">{info.tipologia}</dd>
            </div>
            <div className="flex justify-between border-b border-gray-100 pb-2">
              <dt className="text-sm text-gray-500">Canone base</dt>
              <dd className="text-sm font-medium text-gray-800">{fmtEuro(info.canone_base)}</dd>
            </div>
            <div className="flex justify-between border-b border-gray-100 pb-2">
              <dt className="text-sm text-gray-500">Sconto applicato</dt>
              <dd className="text-sm font-medium text-green-700">
                -{(info.sconto_percentuale * 100).toFixed(1)}%
              </dd>
            </div>
            <div className="flex justify-between pt-1">
              <dt className="text-base font-semibold text-gray-900">Importo finale</dt>
              <dd className="text-base font-bold text-gray-900">{fmtEuro(info.importo_finale)}</dd>
            </div>
          </dl>
        </div>

        <p className="px-1 text-xs text-gray-400 text-center">
          L&apos;addebito verrà eseguito automaticamente sul metodo di pagamento registrato. Per modifiche contatta la struttura.
        </p>
      </div>
    </div>
  );
}
