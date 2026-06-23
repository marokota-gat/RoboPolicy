import type { Robot } from "../../types/models";

const CONFIG: Record<Robot["stato"], { label: string; className: string }> = {
  disponibile: { label: "Disponibile", className: "bg-green-100 text-green-800" },
  in_uso: { label: "In uso", className: "bg-blue-100 text-blue-800" },
  manutenzione: { label: "Manutenzione", className: "bg-red-100 text-red-800" },
  inattivo: { label: "Inattivo", className: "bg-gray-100 text-gray-600" },
};

export function RobotStatusBadge({ stato }: { stato: Robot["stato"] }) {
  const { label, className } = CONFIG[stato];
  return (
    <span className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium ${className}`}>
      {label}
    </span>
  );
}
