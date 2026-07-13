// T4.1.2.1 — FE B2C: lista sessioni completate (scroll list)
// T4.1.2.2 — FE B2C: dettaglio sessione (Wh, Tempo, Token, Giudizio verbale)
// TODO: replace useSessioniMe with useSessioniUtente(authUser.id) once auth context is wired
import { useState } from "react";
import { useSessioniMe } from "../../hooks/useSessioni";
import { fmtDate, fmtDateTime, fmtWh, fmtDurata } from "../../lib/formatters";
import type { Sessione } from "../../types/models";

function durataMs(s: Sessione): number {
  if (!s.ts_fine) return 0;
  return new Date(s.ts_fine).getTime() - new Date(s.ts_inizio).getTime();
}

function giudizio(wh: number | null): { label: string; color: string } {
  if (wh === null) return { label: "N/D", color: "text-gray-400" };
  if (wh >= 13) return { label: "Eccellente", color: "text-green-600" };
  if (wh >= 11) return { label: "Buono", color: "text-blue-600" };
  if (wh >= 8) return { label: "Sufficiente", color: "text-yellow-600" };
  return { label: "Basso", color: "text-red-500" };
}

function SessionCard({
  sessione,
  selected,
  onSelect,
}: {
  sessione: Sessione;
  selected: boolean;
  onSelect: () => void;
}) {
  const { label, color } = giudizio(sessione.energia_wh);
  const ms = durataMs(sessione);

  return (
    <button
      onClick={onSelect}
      className={`w-full rounded-2xl bg-white p-4 text-left shadow-sm transition-shadow ${
        selected ? "ring-2 ring-blue-500" : "hover:shadow-md"
      }`}
    >
      <div className="flex items-start justify-between">
        <div>
          <p className="text-sm font-semibold text-gray-900">{fmtDate(sessione.ts_inizio)}</p>
          <p className="mt-0.5 text-xs text-gray-500">
            Robot #{sessione.robot_id} · {ms > 0 && sessione.ts_fine ? fmtDurata(sessione.ts_inizio, sessione.ts_fine) : "in corso"}
          </p>
        </div>
        <span className={`text-sm font-medium ${color}`}>{label}</span>
      </div>
      <div className="mt-2 flex gap-4">
        <span className="text-xs text-gray-500">
          Energia: <span className="font-medium text-gray-800">{sessione.energia_wh !== null ? fmtWh(sessione.energia_wh) : "—"}</span>
        </span>
      </div>
    </button>
  );
}

// T4.1.3.2 — FE B2C: Native Share API per condivisione report fisioterapista
async function shareSessione(sessioneId: number) {
  const shareData = {
    title: `Report sessione #${sessioneId} — RoboPolicy`,
    text: "Ecco il report della mia sessione di riabilitazione.",
    // TODO: replace with real magic link from backend #53 GET /sessioni/:id/pdf-link
    url: `${window.location.origin}/sessioni/${sessioneId}/report`,
  };
  if (navigator.share && navigator.canShare?.(shareData)) {
    await navigator.share(shareData);
  } else {
    await navigator.clipboard.writeText(shareData.url);
    alert("Link copiato negli appunti!");
  }
}

function SessionDetail({ sessione }: { sessione: Sessione }) {
  const { label, color } = giudizio(sessione.energia_wh);
  const ms = durataMs(sessione);

  return (
    <div className="rounded-2xl bg-white p-5 shadow-sm">
      <div className="mb-4 flex items-center justify-between">
        <h2 className="text-base font-semibold text-gray-900">
          Dettaglio sessione #{sessione.id}
        </h2>
        <button
          onClick={() => shareSessione(sessione.id)}
          className="rounded-lg border border-gray-200 px-3 py-1.5 text-xs font-medium text-gray-600 hover:bg-gray-50"
        >
          Condividi
        </button>
      </div>
      <dl className="space-y-3">
        <div className="flex justify-between">
          <dt className="text-sm text-gray-500">Inizio</dt>
          <dd className="text-sm font-medium text-gray-800">{fmtDateTime(sessione.ts_inizio)}</dd>
        </div>
        <div className="flex justify-between">
          <dt className="text-sm text-gray-500">Fine</dt>
          <dd className="text-sm font-medium text-gray-800">
            {sessione.ts_fine ? fmtDateTime(sessione.ts_fine) : "—"}
          </dd>
        </div>
        <div className="flex justify-between">
          <dt className="text-sm text-gray-500">Durata</dt>
          <dd className="text-sm font-medium text-gray-800">
            {ms > 0 && sessione.ts_fine ? fmtDurata(sessione.ts_inizio, sessione.ts_fine) : "—"}
          </dd>
        </div>
        <div className="flex justify-between">
          <dt className="text-sm text-gray-500">Energia</dt>
          <dd className="text-sm font-medium text-gray-800">
            {sessione.energia_wh !== null ? fmtWh(sessione.energia_wh) : "—"}
          </dd>
        </div>
        <div className="flex justify-between">
          <dt className="text-sm text-gray-500">Usura robot</dt>
          <dd className="text-sm font-medium text-gray-800">
            {sessione.W_cumulativo !== null ? sessione.W_cumulativo.toLocaleString("it-IT") : "—"}
          </dd>
        </div>
        <div className="flex justify-between border-t border-gray-100 pt-3">
          <dt className="text-sm font-semibold text-gray-700">Giudizio</dt>
          <dd className={`text-sm font-bold ${color}`}>{label}</dd>
        </div>
      </dl>
    </div>
  );
}

export function SessioniPage() {
  const [selectedId, setSelectedId] = useState<number | null>(null);
  const { data, isLoading } = useSessioniMe();
  const sessioni = (data?.items ?? []).filter((s) => s.ts_fine !== null);
  const selected = sessioni.find((s) => s.id === selectedId) ?? null;

  return (
    <div className="min-h-screen bg-gray-50 pb-8">
      <header className="bg-blue-600 px-4 pb-6 pt-12 text-white">
        <p className="text-sm font-medium text-blue-200">Storico</p>
        <h1 className="mt-1 text-2xl font-bold">Le mie sessioni</h1>
      </header>

      <div className="-mt-4 space-y-3 px-4">
        {isLoading && (
          <div className="space-y-2 pt-2">
            {[...Array(3)].map((_, i) => (
              <div key={i} className="h-20 animate-pulse rounded-2xl bg-gray-200" />
            ))}
          </div>
        )}
        {!isLoading && sessioni.length === 0 && (
          <p className="py-8 text-center text-sm text-gray-400">Nessuna sessione completata</p>
        )}
        {sessioni.map((s) => (
          <SessionCard
            key={s.id}
            sessione={s}
            selected={selectedId === s.id}
            onSelect={() => setSelectedId(selectedId === s.id ? null : s.id)}
          />
        ))}

        {selected && (
          <div className="mt-2">
            <SessionDetail sessione={selected} />
          </div>
        )}
      </div>
    </div>
  );
}
