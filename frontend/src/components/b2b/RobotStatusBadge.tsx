import type { Robot } from "../../types/models";

const CONFIG: Record<Robot["stato"], { label: string; className: string }> = {
  DISPONIBILE: { label: "Disponibile", className: "bg-green-100 text-green-800" },
  IN_USO: { label: "In uso", className: "bg-blue-100 text-blue-800" },
  MANUTENZIONE: { label: "Manutenzione", className: "bg-red-100 text-red-800" },
  DISMESSO: { label: "Dismesso", className: "bg-gray-100 text-gray-600" },
};

const FALLBACK = { label: "Sconosciuto", className: "bg-gray-100 text-gray-600" };

export function RobotStatusBadge({ stato }: { stato: Robot["stato"] }) {
  const { label, className } = CONFIG[stato] ?? FALLBACK;
  return (
    <span className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium ${className}`}>
      {label}
    </span>
  );
}
