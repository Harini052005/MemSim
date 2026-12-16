import { useState } from "react";

export function RecoveryScatterChart({
  title,
  points,
  pearsonR,
  rmse,
}: {
  title: string;
  points: Array<{ trueVal: number; estVal: number }>;
  pearsonR: number | null;
  rmse: number;
}) {
  const [hovered, setHovered] = useState<{ trueVal: number; estVal: number } | null>(null);

  const size = 250;
  const pad = 34;
  const span = size - 2 * pad;

  const allVals = points.flatMap((p) => [p.trueVal, p.estVal]);
  const minVal = allVals.length ? Math.min(...allVals) : 0;
  const maxVal = allVals.length ? Math.max(...allVals) : 1;
  const range = Math.max(1e-6, maxVal - minVal);

  const toX = (v: number) => pad + ((v - minVal) / range) * span;
  const toY = (v: number) => pad + (1 - (v - minVal) / range) * span;

  return (
    <div className="rounded-xl border border-memsim-sky/50 bg-memsim-cream/35 p-3">
      <div className="mb-2 flex items-center justify-between gap-2">
        <p className="text-xs font-semibold text-slate-800">{title}</p>
        <span className="text-[11px] text-slate-600">
          r={pearsonR === null ? "N/A" : pearsonR.toFixed(2)} | RMSE={rmse.toFixed(3)}
        </span>
      </div>

      <svg
        viewBox={`0 0 ${size} ${size}`}
        className="w-full rounded-lg border border-memsim-sky/40 bg-white"
        role="img"
        aria-label={title}
      >
        <line
          x1={pad}
          y1={size - pad}
          x2={size - pad}
          y2={pad}
          className="stroke-memsim-peach"
          strokeWidth={2}
          strokeDasharray="5 4"
        />

        <text x={size / 2} y={size - 8} textAnchor="middle" className="fill-slate-500 text-[10px]">
          True ({minVal.toFixed(2)} to {maxVal.toFixed(2)})
        </text>

        {points.map((p, idx) => (
          <circle
            key={idx}
            cx={toX(p.trueVal)}
            cy={toY(p.estVal)}
            r={4.2}
            className="cursor-pointer fill-memsim-steel stroke-slate-800 opacity-85 transition-transform duration-150 hover:scale-125"
            strokeWidth={1}
            onMouseEnter={() => setHovered(p)}
            onMouseLeave={() => setHovered(null)}
          />
        ))}
      </svg>

      <p className="mt-1.5 h-4 text-[11px] text-slate-600">
        {hovered
          ? `True: ${hovered.trueVal.toFixed(3)}, Estimated: ${hovered.estVal.toFixed(3)}`
          : "Dashed peach line indicates ideal y = x recovery."}
      </p>
    </div>
  );
}
