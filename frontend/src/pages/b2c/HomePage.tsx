// T4.1.1.1 — FE B2C: home screen mobile (Token + Sconto corrente)
import { useTokenDashboard } from "../../hooks/useMobile";
import { MAX_TOK, MAX_TOT } from "../../lib/constants";

function scontoColor(pct: number): string {
  if (pct >= 0.20) return "text-green-600";
  if (pct >= 0.10) return "text-orange-500";
  return "text-gray-500";
}

function scontoBg(pct: number): string {
  if (pct >= 0.20) return "bg-green-500";
  if (pct >= 0.10) return "bg-orange-400";
  return "bg-gray-400";
}

function giorniInattivo(ultimaSessione?: string): number | null {
  if (!ultimaSessione) return null;
  const ms = Date.now() - new Date(ultimaSessione).getTime();
  return Math.floor(ms / (1000 * 60 * 60 * 24));
}

function HomeSkeleton() {
  return (
    <div className="min-h-screen bg-gray-50 pb-8">
      <div className="bg-blue-600 px-4 pb-8 pt-12">
        <div className="h-5 w-24 animate-pulse rounded bg-blue-400" />
        <div className="mt-2 h-8 w-40 animate-pulse rounded bg-blue-400" />
      </div>
      <div className="-mt-4 space-y-3 px-4">
        {[...Array(3)].map((_, i) => (
          <div key={i} className="h-28 animate-pulse rounded-2xl bg-gray-200" />
        ))}
      </div>
    </div>
  );
}

export function HomePage() {
  const { data, isLoading } = useTokenDashboard();
  if (isLoading || !data) return <HomeSkeleton />;

  // Compute s_tok/s_man client-side if backend doesn't send them yet
  const sTok = data.s_tok ?? (data.media_30gg / 100) * MAX_TOK;
  const sMan = data.s_man ?? Math.max(0, data.sconto_corrente - sTok);
  const scontoTot = Math.min(sTok + sMan, MAX_TOT);
  const scontoPercent = Math.round(scontoTot * 100);

  const giorni = giorniInattivo(data.ultima_sessione);
  const inattivo = giorni !== null && giorni > 2;

  return (
    <div className="min-h-screen bg-gray-50 pb-8">
      <header className="bg-blue-600 px-4 pb-8 pt-12 text-white">
        <p className="text-sm font-medium text-blue-200">Benvenuto</p>
        <h1 className="mt-1 text-2xl font-bold">La mia salute</h1>
      </header>

      <div className="-mt-4 space-y-3 px-4">

        {/* Card Token */}
        <div className="rounded-2xl bg-white p-5 shadow-sm">
          <p className="text-sm font-medium text-gray-500">Token raggiunti oggi</p>
          <p className="mt-1 text-4xl font-bold text-gray-900">
            {data.saldo_token.toLocaleString("it-IT")}
          </p>
          <div className="mt-3">
            <div className="mb-1 flex justify-between text-xs text-gray-400">
              <span>Media 30gg: {data.media_30gg.toFixed(1)}</span>
              <span>{Math.round((data.media_30gg / 100) * 100)}%</span>
            </div>
            <div className="h-2 overflow-hidden rounded-full bg-gray-100">
              <div
                className="h-full rounded-full bg-blue-500 transition-all"
                style={{ width: `${Math.min(data.media_30gg, 100)}%` }}
              />
            </div>
          </div>
        </div>

        {/* Card Sconto */}
        <div className="rounded-2xl bg-white p-5 shadow-sm">
          <p className="text-sm font-medium text-gray-500">Sconto applicato</p>
          <p className={`mt-1 text-4xl font-bold ${scontoColor(scontoTot)}`}>
            {scontoPercent}%
          </p>
          <div className="mt-3 h-2 overflow-hidden rounded-full bg-gray-100">
            <div
              className={`h-full rounded-full transition-all ${scontoBg(scontoTot)}`}
              style={{ width: `${Math.min((scontoTot / MAX_TOT) * 100, 100)}%` }}
            />
          </div>
          <div className="mt-3 grid grid-cols-2 gap-2 text-xs">
            <div className="rounded-lg bg-gray-50 px-3 py-2">
              <p className="text-gray-400">s_tok (sessioni)</p>
              <p className="mt-0.5 font-semibold text-gray-700">{Math.round(sTok * 100)}%</p>
            </div>
            <div className="rounded-lg bg-gray-50 px-3 py-2">
              <p className="text-gray-400">s_man (usura virtuosa)</p>
              <p className="mt-0.5 font-semibold text-gray-700">{Math.round(sMan * 100)}%</p>
            </div>
          </div>
        </div>

        {/* Card Prossima sessione / Inattività */}
        {inattivo ? (
          <div className="rounded-2xl border border-orange-200 bg-orange-50 p-5">
            <p className="text-sm font-semibold text-orange-800">
              Sono passati {giorni} giorni dalla tua ultima sessione
            </p>
            <p className="mt-1 text-xs text-orange-600">
              Riprendere le sessioni ti aiuta a mantenere lo sconto attuale.
            </p>
          </div>
        ) : (
          <div className="rounded-2xl bg-white p-5 shadow-sm">
            <p className="text-sm font-medium text-gray-500">Prossima sessione</p>
            <p className="mt-1 text-base font-semibold text-gray-800">
              {giorni === 0
                ? "Ottimo! Hai gia avuto una sessione oggi."
                : giorni === 1
                ? "Ultima sessione ieri — continua cosi!"
                : "Prenota la tua prossima sessione di terapia."}
            </p>
            <p className="mt-1 text-xs text-gray-400">
              Proiezione sconto: {Math.round(data.proiezione_sconto * 100)}% se mantieni la frequenza
            </p>
          </div>
        )}

        {/* Accesso rapido */}
        <div className="grid grid-cols-2 gap-3 pt-1">
          {[
            { label: "Le mie sessioni", href: "/sessioni" },
            { label: "Il mio noleggio", href: "/noleggio" },
            { label: "Proiezione sconto", href: "/noleggio" },
            { label: "Consigli medico", href: "/consigli" },
          ].map((item) => (
            <a
              key={item.label}
              href={item.href}
              className="flex min-h-[44px] items-center justify-center rounded-xl bg-white px-4 py-3 text-center text-sm font-medium text-gray-800 shadow-sm hover:bg-gray-50 active:bg-gray-100"
            >
              {item.label}
            </a>
          ))}
        </div>
      </div>
    </div>
  );
}
