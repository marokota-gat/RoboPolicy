// T5.2.2.2 — FE B2C: UI "Consigli medico virtuale" con Q/A e fonti citate
import { useState } from "react";
import { useChiediLLM } from "../../hooks/useSistema";
import { fmtDateTime } from "../../lib/formatters";

export function ConsigliPage() {
  const [domanda, setDomanda] = useState("");
  const { mutate, data, isPending, isError, reset } = useChiediLLM();

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!domanda.trim()) return;
    mutate({ domanda: domanda.trim() });
  };

  return (
    <div className="min-h-screen bg-gray-50 pb-8">
      <header className="bg-blue-600 px-4 pb-6 pt-12 text-white">
        <p className="text-sm font-medium text-blue-200">AI</p>
        <h1 className="mt-1 text-2xl font-bold">Consigli medico virtuale</h1>
      </header>

      <div className="-mt-4 space-y-4 px-4">
        <form onSubmit={handleSubmit} className="rounded-2xl bg-white p-5 shadow-sm">
          <label className="block">
            <span className="mb-2 block text-sm font-medium text-gray-700">
              Fai una domanda al medico virtuale
            </span>
            <textarea
              value={domanda}
              onChange={(e) => {
                setDomanda(e.target.value);
                if (data) reset();
              }}
              rows={3}
              placeholder="Es. Come posso migliorare i miei progressi nella terapia?"
              className="w-full rounded-xl border border-gray-200 px-4 py-3 text-sm placeholder:text-gray-400 focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500 resize-none"
            />
          </label>
          <button
            type="submit"
            disabled={isPending || !domanda.trim()}
            className="mt-3 w-full rounded-xl bg-blue-600 py-3 text-sm font-semibold text-white hover:bg-blue-700 disabled:opacity-50"
          >
            {isPending ? "Elaborazione..." : "Invia domanda"}
          </button>
        </form>

        {isError && (
          <div className="rounded-2xl border border-red-200 bg-red-50 p-4">
            <p className="text-sm text-red-700">
              Impossibile ottenere una risposta. Riprova tra qualche momento.
            </p>
          </div>
        )}

        {data && (
          <div className="rounded-2xl bg-white p-5 shadow-sm">
            <div className="mb-3 flex items-center justify-between">
              <p className="text-xs font-medium text-blue-600">Medico virtuale</p>
              <p className="text-xs text-gray-400">{fmtDateTime(data.ts)}</p>
            </div>
            <p className="text-sm leading-relaxed text-gray-800">{data.risposta}</p>

            {data.fonti.length > 0 && (
              <div className="mt-4 border-t border-gray-100 pt-3">
                <p className="mb-2 text-xs font-semibold text-gray-500 uppercase tracking-wider">
                  Fonti
                </p>
                <ul className="space-y-1.5">
                  {data.fonti.map((f, i) => (
                    <li key={i}>
                      <a
                        href={f.url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="text-xs text-blue-600 underline underline-offset-2 hover:text-blue-800"
                      >
                        {f.titolo}
                      </a>
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
