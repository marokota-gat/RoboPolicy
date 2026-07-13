// T3.3.2.2 — FE B2B: search bar onnipresente con live dropdown
import { useState, useRef, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { Search } from "lucide-react";
import { useSearchPazienti } from "../../hooks/usePazienti";

export function SearchDropdown() {
  const [q, setQ] = useState("");
  const [open, setOpen] = useState(false);
  const navigate = useNavigate();
  const ref = useRef<HTMLDivElement>(null);

  const { data, isFetching } = useSearchPazienti(q);

  useEffect(() => {
    const handler = (e: MouseEvent) => {
      if (ref.current && !ref.current.contains(e.target as Node)) {
        setOpen(false);
      }
    };
    document.addEventListener("mousedown", handler);
    return () => document.removeEventListener("mousedown", handler);
  }, []);

  const handleSelect = (id: number) => {
    navigate(`/b2b/pazienti/${id}`);
    setQ("");
    setOpen(false);
  };

  return (
    <div ref={ref} className="relative flex-1 max-w-sm">
      <Search size={15} className="absolute left-2.5 top-1/2 -translate-y-1/2 text-gray-400" />
      <input
        type="search"
        value={q}
        onChange={(e) => {
          setQ(e.target.value);
          setOpen(true);
        }}
        onFocus={() => q.length >= 2 && setOpen(true)}
        placeholder="Cerca paziente, robot..."
        className="w-full rounded-md border border-gray-200 bg-gray-50 py-1.5 pl-8 pr-3 text-sm placeholder:text-gray-400 focus:border-primary focus:bg-white focus:outline-none focus:ring-1 focus:ring-primary"
      />

      {open && q.trim().length >= 2 && (
        <div className="absolute left-0 top-full z-50 mt-1 w-full rounded-xl border border-gray-200 bg-white shadow-lg">
          {isFetching && (
            <div className="px-4 py-3 text-xs text-gray-400">Ricerca in corso...</div>
          )}
          {!isFetching && (data ?? []).length === 0 && (
            <div className="px-4 py-3 text-xs text-gray-400">Nessun risultato</div>
          )}
          {(data ?? []).map((p) => (
            <button
              key={p.id}
              onClick={() => handleSelect(p.id)}
              className="flex w-full items-start gap-3 px-4 py-2.5 text-left hover:bg-gray-50 first:rounded-t-xl last:rounded-b-xl"
            >
              <div>
                <p className="text-sm font-medium text-gray-900">
                  {p.nome} {p.cognome}
                </p>
                <p className="text-xs text-gray-500 font-mono">{p.codice_fiscale}</p>
                {p.struttura && (
                  <p className="text-xs text-gray-400">{p.struttura}</p>
                )}
              </div>
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
