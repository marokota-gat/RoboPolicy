// T3.1.2.1 — FE B2B: modale di assegnazione robot a clinica
import { useState } from "react";
import { useAssegnaRobot } from "../../hooks/useRobots";

interface Props {
  robotId: number;
  robotSeriale: string;
  onClose: () => void;
}

export function AssegnaRobotModal({ robotId, robotSeriale, onClose }: Props) {
  const [strutturaId, setStrutturaId] = useState("");
  const mutation = useAssegnaRobot();

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    mutation.mutate(
      { robot_id: robotId, struttura_id: Number(strutturaId) },
      { onSuccess: onClose }
    );
  };

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4"
      onClick={(e) => e.target === e.currentTarget && onClose()}
    >
      <div className="w-full max-w-sm rounded-2xl bg-white p-6 shadow-xl">
        <h2 className="mb-1 text-base font-semibold text-gray-900">Assegna robot a struttura</h2>
        <p className="mb-4 text-sm text-gray-500">Robot: {robotSeriale}</p>

        {mutation.isError && (
          <div className="mb-3 rounded-lg bg-red-50 px-4 py-2 text-sm text-red-700">
            Errore durante l&apos;assegnazione. Riprova.
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          <label className="block">
            <span className="mb-1 block text-sm font-medium text-gray-700">ID Struttura</span>
            <input
              required
              type="number"
              min={1}
              value={strutturaId}
              onChange={(e) => setStrutturaId(e.target.value)}
              placeholder="es. 3"
              className="w-full rounded-md border border-gray-300 px-3 py-2 text-sm focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary"
            />
          </label>

          <div className="flex gap-3">
            <button
              type="button"
              onClick={onClose}
              className="flex-1 rounded-lg border border-gray-300 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50"
            >
              Annulla
            </button>
            <button
              type="submit"
              disabled={mutation.isPending}
              className="flex-1 rounded-lg bg-primary py-2 text-sm font-medium text-white hover:bg-primary/90 disabled:opacity-50"
            >
              {mutation.isPending ? "Salvataggio..." : "Assegna"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
