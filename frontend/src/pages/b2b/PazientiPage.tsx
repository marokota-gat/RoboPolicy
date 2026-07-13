// T3.3.1.2 — FE B2B: form anagrafica paziente + linking struttura/robot/polizza
import { useState } from "react";
import { usePazienti, useCreaPaziente } from "../../hooks/usePazienti";
import { fmtDate } from "../../lib/formatters";
import type { CreaPazienteRequest } from "../../types/api";

const EMPTY_FORM: Omit<CreaPazienteRequest, "struttura_id" | "robot_id"> & {
  struttura_id: string;
  robot_id: string;
} = {
  nome: "",
  cognome: "",
  codice_fiscale: "",
  email: "",
  telefono: "",
  struttura_id: "",
  robot_id: "",
  data_nascita: "",
};

const FIELDS = [
  { field: "nome", label: "Nome", type: "text", required: true },
  { field: "cognome", label: "Cognome", type: "text", required: true },
  { field: "codice_fiscale", label: "Codice Fiscale", type: "text", required: true },
  { field: "email", label: "Email", type: "email", required: true },
  { field: "telefono", label: "Telefono", type: "tel", required: false },
  { field: "data_nascita", label: "Data di nascita", type: "date", required: false },
  { field: "struttura_id", label: "ID Struttura", type: "number", required: false },
  { field: "robot_id", label: "ID Robot (opzionale)", type: "number", required: false },
] as const;

export function PazientiPage() {
  const [showForm, setShowForm] = useState(false);
  const [q, setQ] = useState("");
  const [page] = useState(1);
  const [form, setForm] = useState({ ...EMPTY_FORM });

  const { data, isLoading, isError } = usePazienti(page);
  const creaMutation = useCreaPaziente();

  const handleChange = (field: keyof typeof form, value: string) => {
    setForm((prev) => ({ ...prev, [field]: value }));
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    creaMutation.mutate(
      {
        nome: form.nome,
        cognome: form.cognome,
        codice_fiscale: form.codice_fiscale,
        email: form.email,
        telefono: form.telefono || undefined,
        struttura_id: form.struttura_id ? Number(form.struttura_id) : undefined,
        robot_id: form.robot_id ? Number(form.robot_id) : undefined,
        data_nascita: form.data_nascita || undefined,
      },
      {
        onSuccess: () => {
          setForm({ ...EMPTY_FORM });
          setShowForm(false);
        },
      }
    );
  };

  const pazienti = data?.items ?? [];
  const filtered = q
    ? pazienti.filter(
        (p) =>
          `${p.nome} ${p.cognome}`.toLowerCase().includes(q.toLowerCase()) ||
          (p.codice_fiscale ?? "").toLowerCase().includes(q.toLowerCase())
      )
    : pazienti;

  return (
    <div className="space-y-6 p-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-semibold text-gray-900">Pazienti</h1>
        <button
          onClick={() => setShowForm((v) => !v)}
          className="rounded-lg bg-primary px-4 py-2 text-sm font-medium text-white hover:bg-primary/90"
        >
          {showForm ? "Annulla" : "+ Nuovo paziente"}
        </button>
      </div>

      <input
        type="search"
        placeholder="Cerca per nome o codice fiscale..."
        value={q}
        onChange={(e) => setQ(e.target.value)}
        className="w-full max-w-md rounded-lg border border-gray-300 px-4 py-2 text-sm focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary"
      />

      {showForm && (
        <div className="rounded-xl border border-gray-200 bg-white p-6 shadow-sm">
          <h2 className="mb-4 text-base font-semibold text-gray-900">Registra nuovo paziente</h2>
          {creaMutation.isError && (
            <div className="mb-3 rounded-lg bg-red-50 px-4 py-2 text-sm text-red-700">
              Errore durante il salvataggio. Riprova.
            </div>
          )}
          <form onSubmit={handleSubmit} className="grid gap-4 sm:grid-cols-2">
            {FIELDS.map(({ field, label, type, required }) => (
              <label key={field} className="block">
                <span className="mb-1 block text-sm font-medium text-gray-700">{label}</span>
                <input
                  type={type}
                  value={form[field as keyof typeof form]}
                  onChange={(e) => handleChange(field as keyof typeof form, e.target.value)}
                  required={required}
                  className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary"
                />
              </label>
            ))}
            <div className="sm:col-span-2">
              <button
                type="submit"
                disabled={creaMutation.isPending}
                className="w-full rounded-lg bg-primary py-2.5 text-sm font-medium text-white hover:bg-primary/90 disabled:opacity-50"
              >
                {creaMutation.isPending ? "Salvataggio..." : "Salva paziente"}
              </button>
            </div>
          </form>
        </div>
      )}

      <div className="overflow-hidden rounded-lg border border-gray-200 bg-white shadow-sm">
        {isLoading ? (
          <div className="space-y-2 p-4">
            {[...Array(4)].map((_, i) => (
              <div key={i} className="h-10 animate-pulse rounded bg-gray-100" />
            ))}
          </div>
        ) : isError ? (
          <p className="p-6 text-sm text-red-600">Errore nel caricamento dei pazienti.</p>
        ) : (
          <table className="min-w-full divide-y divide-gray-200">
            <thead className="bg-gray-50">
              <tr>
                {["Nome", "Codice Fiscale", "Email", "Struttura", "Robot", "Registrato"].map((h) => (
                  <th key={h} className="px-4 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500">
                    {h}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-200">
              {filtered.map((p) => (
                <tr key={p.id} className="cursor-pointer hover:bg-gray-50">
                  <td className="whitespace-nowrap px-4 py-3 text-sm font-medium text-gray-900">
                    {p.nome} {p.cognome}
                  </td>
                  <td className="whitespace-nowrap px-4 py-3 font-mono text-sm text-gray-600">{p.codice_fiscale}</td>
                  <td className="whitespace-nowrap px-4 py-3 text-sm text-gray-600">{p.email}</td>
                  <td className="whitespace-nowrap px-4 py-3 text-sm text-gray-500">
                    {p.struttura_nome ?? (p.struttura_id ? `#${p.struttura_id}` : "—")}
                  </td>
                  <td className="whitespace-nowrap px-4 py-3 text-sm text-gray-500">
                    {p.robot_id ? `#${p.robot_id}` : "—"}
                  </td>
                  <td className="whitespace-nowrap px-4 py-3 text-sm text-gray-400">{p.created_at ? fmtDate(p.created_at) : "—"}</td>
                </tr>
              ))}
              {filtered.length === 0 && (
                <tr>
                  <td colSpan={6} className="px-4 py-8 text-center text-sm text-gray-400">
                    Nessun paziente trovato
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}
