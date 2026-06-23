// T3.3.1.2 — FE B2B: form anagrafica paziente + linking struttura/robot/polizza
// TODO: replace mockPazienti with usePazienti() and useCreaPaziente()
//       when backend #13 (T3.3.1.1 — CRUD pazienti) is completed
import { useState } from "react";
import { mockPazienti } from "../../mock/pazienti";
import { fmtDate } from "../../lib/formatters";

export function PazientiPage() {
  const [showForm, setShowForm] = useState(false);
  const [q, setQ] = useState("");
  const [form, setForm] = useState({
    nome: "",
    cognome: "",
    codice_fiscale: "",
    email: "",
    telefono: "",
    struttura_id: "",
    robot_id: "",
    data_nascita: "",
  });

  const handleChange = (field: keyof typeof form, value: string) => {
    setForm((prev) => ({ ...prev, [field]: value }));
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    // TODO: creaPaziente.mutate(form)
    alert("Form mock — backend non ancora disponibile");
    setShowForm(false);
  };

  const pazienti = q
    ? mockPazienti.filter(
        (p) =>
          `${p.nome} ${p.cognome}`.toLowerCase().includes(q.toLowerCase()) ||
          p.codice_fiscale.toLowerCase().includes(q.toLowerCase())
      )
    : mockPazienti;

  return (
    <div className="space-y-6 p-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-semibold text-gray-900">Pazienti</h1>
        <button
          onClick={() => setShowForm((v) => !v)}
          className="rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700"
        >
          {showForm ? "Annulla" : "+ Nuovo paziente"}
        </button>
      </div>

      <input
        type="search"
        placeholder="Cerca per nome o codice fiscale..."
        value={q}
        onChange={(e) => setQ(e.target.value)}
        className="w-full max-w-md rounded-lg border border-gray-300 px-4 py-2 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
      />

      {showForm && (
        <div className="rounded-xl border border-gray-200 bg-white p-6 shadow-sm">
          <h2 className="mb-4 text-base font-semibold text-gray-900">Registra nuovo paziente</h2>
          <form onSubmit={handleSubmit} className="grid gap-4 sm:grid-cols-2">
            {(
              [
                { field: "nome", label: "Nome", type: "text" },
                { field: "cognome", label: "Cognome", type: "text" },
                { field: "codice_fiscale", label: "Codice Fiscale", type: "text" },
                { field: "email", label: "Email", type: "email" },
                { field: "telefono", label: "Telefono", type: "tel" },
                { field: "data_nascita", label: "Data di nascita", type: "date" },
                { field: "struttura_id", label: "ID Struttura", type: "number" },
                { field: "robot_id", label: "ID Robot (opzionale)", type: "number" },
              ] as const
            ).map(({ field, label, type }) => (
              <label key={field} className="block">
                <span className="mb-1 block text-sm font-medium text-gray-700">{label}</span>
                <input
                  type={type}
                  value={form[field]}
                  onChange={(e) => handleChange(field, e.target.value)}
                  required={field !== "telefono" && field !== "robot_id"}
                  className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500"
                />
              </label>
            ))}

            <div className="sm:col-span-2">
              <button
                type="submit"
                className="w-full rounded-lg bg-blue-600 py-2.5 text-sm font-medium text-white hover:bg-blue-700"
              >
                Salva paziente
              </button>
            </div>
          </form>
        </div>
      )}

      <div className="overflow-hidden rounded-lg border border-gray-200 bg-white shadow-sm">
        <table className="min-w-full divide-y divide-gray-200">
          <thead className="bg-gray-50">
            <tr>
              {["Nome", "Codice Fiscale", "Email", "Struttura", "Robot", "Registrato"].map((h) => (
                <th
                  key={h}
                  className="px-4 py-3 text-left text-xs font-medium uppercase tracking-wider text-gray-500"
                >
                  {h}
                </th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-200">
            {pazienti.map((p) => (
              <tr key={p.id} className="cursor-pointer hover:bg-gray-50">
                <td className="whitespace-nowrap px-4 py-3 text-sm font-medium text-gray-900">
                  {p.nome} {p.cognome}
                </td>
                <td className="whitespace-nowrap px-4 py-3 font-mono text-sm text-gray-600">
                  {p.codice_fiscale}
                </td>
                <td className="whitespace-nowrap px-4 py-3 text-sm text-gray-600">{p.email}</td>
                <td className="whitespace-nowrap px-4 py-3 text-sm text-gray-500">
                  {p.struttura_id ? `#${p.struttura_id}` : "—"}
                </td>
                <td className="whitespace-nowrap px-4 py-3 text-sm text-gray-500">
                  {p.robot_id ? `#${p.robot_id}` : "—"}
                </td>
                <td className="whitespace-nowrap px-4 py-3 text-sm text-gray-400">
                  {fmtDate(p.data_registrazione)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
