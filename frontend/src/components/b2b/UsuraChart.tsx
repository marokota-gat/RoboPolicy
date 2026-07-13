// T1.2.2.2 — FE B2B: grafico andamento indice usura (Recharts line chart)
// T1.2.2.3 — FE B2B: linea rossa di riferimento W_soglia
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ReferenceLine,
  ResponsiveContainer,
  Legend,
} from "recharts";
import { fmtDate } from "../../lib/formatters";
import type { StoricоUsuraPoint } from "../../types/api";

interface Props {
  storico: StoricоUsuraPoint[];
  W_soglia: number;
  robotId: number;
}

export function UsuraChart({ storico, W_soglia, robotId }: Props) {
  const data = storico.map((p) => ({
    data: fmtDate(p.ts_fine),
    W: p.W_cumulativo,
    sessione_id: p.sessione_id,
  }));

  return (
    <div className="rounded-xl border border-gray-200 bg-white p-5 shadow-sm">
      <h3 className="mb-4 text-sm font-semibold text-gray-800">
        Indice usura — Robot #{robotId}
      </h3>
      <ResponsiveContainer width="100%" height={280}>
        <LineChart data={data} margin={{ top: 8, right: 16, left: 0, bottom: 0 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
          <XAxis
            dataKey="data"
            tick={{ fontSize: 11, fill: "#9ca3af" }}
            tickLine={false}
          />
          <YAxis
            tick={{ fontSize: 11, fill: "#9ca3af" }}
            tickLine={false}
            axisLine={false}
            tickFormatter={(v) => v.toLocaleString("it-IT")}
          />
          <Tooltip
            formatter={(value: number) => [value.toLocaleString("it-IT"), "W cumulativo"]}
            labelStyle={{ fontSize: 12 }}
            contentStyle={{ borderRadius: 8, border: "1px solid #e5e7eb", fontSize: 12 }}
          />
          <Legend wrapperStyle={{ fontSize: 12 }} />
          <ReferenceLine
            y={W_soglia}
            stroke="#ef4444"
            strokeDasharray="6 3"
            label={{ value: `Soglia (${W_soglia.toLocaleString("it-IT")})`, fill: "#ef4444", fontSize: 11, position: "insideTopRight" }}
          />
          <Line
            type="monotone"
            dataKey="W"
            name="W cumulativo"
            stroke="#3b82f6"
            strokeWidth={2}
            dot={{ r: 3, fill: "#3b82f6" }}
            activeDot={{ r: 5 }}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
