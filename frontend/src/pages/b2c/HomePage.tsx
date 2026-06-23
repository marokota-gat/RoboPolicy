// T4.1.1.1 — FE B2C: home screen mobile (Token + Sconto corrente)
// TODO: replace mockTokenDashboard with useTokenDashboard()
//       when backend #23 (T4.1.1.2 — API mobile token/media 30gg) is completed
import { mockTokenDashboard } from "../../mock/mobile";
import { fmtPercent } from "../../lib/formatters";

function StatCard({
  label,
  value,
  sub,
  highlight = false,
}: {
  label: string;
  value: string;
  sub?: string;
  highlight?: boolean;
}) {
  return (
    <div
      className={`rounded-2xl p-5 ${
        highlight ? "bg-blue-600 text-white" : "bg-white text-gray-900"
      } shadow-sm`}
    >
      <p className={`text-sm font-medium ${highlight ? "text-blue-100" : "text-gray-500"}`}>
        {label}
      </p>
      <p className={`mt-1 text-3xl font-bold ${highlight ? "text-white" : "text-gray-900"}`}>
        {value}
      </p>
      {sub && (
        <p className={`mt-1 text-xs ${highlight ? "text-blue-200" : "text-gray-400"}`}>{sub}</p>
      )}
    </div>
  );
}

export function HomePage() {
  // TODO: const { data, isLoading } = useTokenDashboard();
  // TODO: if (isLoading) return <HomeSkeleton />;
  const data = mockTokenDashboard;

  return (
    <div className="min-h-screen bg-gray-50 pb-8">
      <header className="bg-blue-600 px-4 pb-6 pt-12 text-white">
        <p className="text-sm font-medium text-blue-200">Benvenuto</p>
        <h1 className="mt-1 text-2xl font-bold">La mia salute</h1>
      </header>

      <div className="-mt-4 space-y-3 px-4">
        <StatCard
          label="Saldo Token"
          value={data.saldo_token.toLocaleString("it-IT")}
          sub="token accumulati"
          highlight
        />
        <div className="grid grid-cols-2 gap-3">
          <StatCard
            label="Media 30 giorni"
            value={data.media_30gg.toFixed(1)}
            sub="punteggio medio"
          />
          <StatCard
            label="Sconto attuale"
            value={fmtPercent(data.sconto_corrente)}
            sub="sul canone mensile"
          />
        </div>
        <StatCard
          label="Proiezione sconto"
          value={fmtPercent(data.proiezione_sconto)}
          sub="se mantieni la frequenza attuale"
        />
      </div>

      <div className="mt-6 px-4">
        <h2 className="mb-3 text-base font-semibold text-gray-800">Accesso rapido</h2>
        <div className="grid grid-cols-2 gap-3">
          {[
            { label: "Le mie sessioni", href: "/sessioni" },
            { label: "Il mio noleggio", href: "/noleggio" },
            { label: "Storico sconti", href: "/sconto" },
            { label: "Consigli medico", href: "/consigli" },
          ].map((item) => (
            <a
              key={item.href}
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
