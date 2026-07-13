// T1.1.3.1 — FE B2B: scheda "Dettaglio Sessione" con tabella campioni per giunto
// T1.1.3.3 — FE B2B: export CSV dati tabella sessione
import { useParams } from "react-router-dom";
import { useSessioneDatiGrezzi } from "../../hooks/useSessioni";
import { fmtDateTime } from "../../lib/formatters";

function downloadCsv(giunti: NonNullable<ReturnType<typeof useSessioneDatiGrezzi>["data"]>["giunti"], sessioneId: number) {
  const header = "giunto,torque_medio_nm,velocita_media_rad_s,temperatura_media_c,W_contributo";
  const lines = giunti.map(
    (g) =>
      `${g.index},${g.torque_medio_nm.toFixed(3)},${g.velocita_media_rad_s.toFixed(3)},${g.temperatura_media_c.toFixed(1)},${g.W_contributo.toFixed(2)}`
  );
  const blob = new Blob([[header, ...lines].join("\n")], { type: "text/csv" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `sessione-${sessioneId}-giunti.csv`;
  a.click();
  URL.revokeObjectURL(url);
}

export function DettaglioSessionePage() {
  const { id } = useParams<{ id: string }>();
  const sessioneId = Number(id ?? 0);
  const { data, isLoading, isError } = useSessioneDatiGrezzi(sessioneId);

  return (
    <div className="space-y-5 p-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold text-gray-900">Dettaglio Sessione #{sessioneId}</h1>
          <p className="text-sm text-gray-500">Dati aggregati per giunto</p>
        </div>
        {data && (
          <button
            onClick={() => downloadCsv(data.giunti, sessioneId)}
            className="rounded-lg border border-gray-300 bg-white px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50"
          >
            Esporta CSV
          </button>
        )}
      </div>

      {isLoading && (
        <div className="space-y-2">
          {[...Array(5)].map((_, i) => (
            <div key={i} className="h-10 animate-pulse rounded bg-gray-100" />
          ))}
        </div>
      )}

      {isError && (
        <p className="text-sm text-red-600">Errore nel caricamento dei dati sessione.</p>
      )}

      {data && (
        <>
          {data.anomalie.length > 0 && (
            <div className="rounded-xl border border-red-200 bg-red-50 px-4 py-3">
              <p className="text-sm font-semibold text-red-800">
                {data.anomalie.length} anomali{data.anomalie.length === 1 ? "a" : "e"} rilevat{data.anomalie.length === 1 ? "a" : "e"} durante questa sessione
              </p>
              <ul className="mt-1 space-y-0.5">
                {data.anomalie.map((a) => (
                  <li key={a.id} className="text-xs text-red-700">
                    Giunto {a.giunto_index} — {a.motivo} alle {fmtDateTime(a.ts)}
                    {a.torque_nm !== null && ` (torque: ${a.torque_nm} N·m)`}
                    {a.temperatura_c !== null && ` (temp: ${a.temperatura_c}°C)`}
                  </li>
                ))}
              </ul>
            </div>
          )}

          <div className="overflow-hidden rounded-lg border border-gray-200 bg-white shadow-sm">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gray-50">
                <tr>
                  {["Giunto", "Torque medio (N·m)", "Velocità media (rad/s)", "Temp. media (°C)", "Contributo W"].map(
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
                {data.giunti.map((g) => (
                  <tr key={g.index} className="hover:bg-gray-50">
                    <td className="whitespace-nowrap px-4 py-3 text-sm font-medium text-gray-900">
                      #{g.index}
                    </td>
                    <td className="whitespace-nowrap px-4 py-3 text-sm tabular-nums text-gray-700">
                      {g.torque_medio_nm.toFixed(2)}
                    </td>
                    <td className="whitespace-nowrap px-4 py-3 text-sm tabular-nums text-gray-700">
                      {g.velocita_media_rad_s.toFixed(3)}
                    </td>
                    <td className={`whitespace-nowrap px-4 py-3 text-sm tabular-nums ${
                      g.temperatura_media_c > 80 ? "text-red-600 font-medium" : "text-gray-700"
                    }`}>
                      {g.temperatura_media_c.toFixed(1)}
                    </td>
                    <td className="whitespace-nowrap px-4 py-3 text-sm tabular-nums text-gray-700">
                      {g.W_contributo.toFixed(2)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}
    </div>
  );
}
