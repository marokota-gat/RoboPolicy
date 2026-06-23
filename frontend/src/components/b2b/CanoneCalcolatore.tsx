// T2.1.2.1 — FE B2B: calcolatore canone stimato (client-side)
// Fully client-side: uses the formula from SPEC §5 — no API call needed for preview.
import { useState } from "react";
import { fmtEuro, fmtPercent } from "../../lib/formatters";
import { MAX_TOK, MAX_MAN, MAX_TOT } from "../../lib/constants";

interface Props {
  canoneBase?: number;
}

export function CanoneCalcolatore({ canoneBase: initialCanone = 0 }: Props) {
  const [canoneBase, setCanoneBase] = useState(initialCanone);
  const [media30gg, setMedia30gg] = useState(70);
  const [wCorrente, setWCorrente] = useState(0);
  const [wSoglia, setWSoglia] = useState(50000);

  const sTok = (media30gg / 100) * MAX_TOK;
  const sMan = Math.max(0, 1 - wCorrente / wSoglia) * MAX_MAN;
  const sTot = Math.min(sTok + sMan, MAX_TOT);
  const importoFinale = canoneBase * (1 - sTot);

  return (
    <div className="rounded-xl border border-gray-200 bg-white p-5 shadow-sm">
      <h3 className="mb-4 text-base font-semibold text-gray-900">Calcolatore canone stimato</h3>

      <div className="grid gap-4 sm:grid-cols-2">
        <label className="block">
          <span className="mb-1 block text-sm font-medium text-gray-700">Canone base (€)</span>
          <input
            type="number"
            min={0}
            step={10}
            value={canoneBase}
            onChange={(e) => setCanoneBase(Number(e.target.value))}
            className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
          />
        </label>

        <label className="block">
          <span className="mb-1 block text-sm font-medium text-gray-700">
            Media punteggio 30 gg (0–100)
          </span>
          <input
            type="number"
            min={0}
            max={100}
            value={media30gg}
            onChange={(e) => setMedia30gg(Number(e.target.value))}
            className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
          />
        </label>

        <label className="block">
          <span className="mb-1 block text-sm font-medium text-gray-700">W corrente (J)</span>
          <input
            type="number"
            min={0}
            value={wCorrente}
            onChange={(e) => setWCorrente(Number(e.target.value))}
            className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
          />
        </label>

        <label className="block">
          <span className="mb-1 block text-sm font-medium text-gray-700">W soglia (J)</span>
          <input
            type="number"
            min={1}
            value={wSoglia}
            onChange={(e) => setWSoglia(Number(e.target.value))}
            className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
          />
        </label>
      </div>

      <div className="mt-5 rounded-lg bg-gray-50 p-4">
        <div className="space-y-2 text-sm">
          <div className="flex justify-between">
            <span className="text-gray-600">Sconto token (s_tok)</span>
            <span className="font-medium text-gray-800">{fmtPercent(sTok)}</span>
          </div>
          <div className="flex justify-between">
            <span className="text-gray-600">Sconto usura (s_man)</span>
            <span className="font-medium text-gray-800">{fmtPercent(sMan)}</span>
          </div>
          <div className="flex justify-between">
            <span className="text-gray-600">Sconto totale (cap {fmtPercent(MAX_TOT)})</span>
            <span className="font-semibold text-blue-700">{fmtPercent(sTot)}</span>
          </div>
          <hr className="border-gray-200" />
          <div className="flex justify-between text-base">
            <span className="font-semibold text-gray-900">Importo stimato</span>
            <span className="text-xl font-bold text-blue-700">{fmtEuro(importoFinale)}</span>
          </div>
        </div>
      </div>
    </div>
  );
}
