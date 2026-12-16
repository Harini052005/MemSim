import { useState } from "react";

export interface LineSeries {
  id: string;
  label: string;
  strokeClass: string;
  fillClass: string;
  dashed?: boolean;
  points: Array<{ x: number; y: number }>;
}

export function AccuracyLineChart({
  series,
  xLabel = "Memory Array Set Size (N)",
  yLabel = "Accuracy",
}: {
  series: LineSeries[];
  xLabel?: string;
  yLabel?: string;
}) {
  const [hovered, setHovered] = useState<{ label: string; x: number; y: number } | null>(null);

  const width = 560;
  const height = 270;
  const pad = { top: 20, right: 24, bottom: 44, left: 50 };
  const plotW = width - pad.left - pad.right;
  const plotH = height - pad.top - pad.bottom;

  const allX = series.flatMap((s) => s.points.map((p) => p.x));
  const minX = allX.length ? Math.min(...allX) : 2;
  const maxX = allX.length ? Math.max(...allX) : 8;
  const xSpan = Math.max(1, maxX - minX);

  const toSvgX = (x: number) => pad.left + ((x - minX) / xSpan) * plotW;
  const toSvgY = (y: number) => pad.top + (1 - Math.max(0, Math.min(1, y))) * plotH;

  const uniqueX = Array.from(new Set(allX)).sort((a, b) => a - b);
  const yTicks = [0.0, 0.25, 0.5, 0.75, 1.0];

  return (
    <div className="space-y-3">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex flex-wrap gap-3">
          {series.map((s) => (
            <span key={s.id} className="inline-flex items-center gap-1.5 text-xs text-slate-700">
              <span className={`h-2.5 w-2.5 rounded-full ${s.fillClass}`} />
              {s.label}
            </span>
          ))}
        </div>
        <div className="h-5 text-xs font-medium text-memsim-steel">
          {hovered ? `${hovered.label}: N=${hovered.x}, acc=${hovered.y.toFixed(3)}` : "Hover points to inspect"}
        </div>
      </div>

      <svg
        viewBox={`0 0 ${width} ${height}`}
        className="w-full rounded-xl border border-memsim-sky/40 bg-white"
        role="img"
        aria-label={yLabel}
      >
        {yTicks.map((tick) => {
          const yPos = toSvgY(tick);
          return (
            <g key={tick}>
              <line
                x1={pad.left}
                y1={yPos}
                x2={width - pad.right}
                y2={yPos}
                className="stroke-slate-200"
                strokeDasharray="4 4"
              />
              <text
                x={pad.left - 8}
                y={yPos + 4}
                textAnchor="end"
                className="fill-slate-500 text-[10px]"
              >
                {tick.toFixed(2)}
              </text>
            </g>
          );
        })}

        {uniqueX.map((tick) => {
          const xPos = toSvgX(tick);
          return (
            <text
              key={tick}
              x={xPos}
              y={height - 18}
              textAnchor="middle"
              className="fill-slate-600 text-[10px]"
            >
              {tick}
            </text>
          );
        })}

        <text
          x={pad.left + plotW / 2}
          y={height - 4}
          textAnchor="middle"
          className="fill-slate-600 text-[11px] font-semibold"
        >
          {xLabel}
        </text>

        {series.map((s) => {
          const sorted = [...s.points].sort((a, b) => a.x - b.x);
          if (sorted.length === 0) return null;
          const d = sorted
            .map((p, idx) => `${idx === 0 ? "M" : "L"} ${toSvgX(p.x).toFixed(1)} ${toSvgY(p.y).toFixed(1)}`)
            .join(" ");

          return (
            <g key={s.id}>
              <path
                d={d}
                fill="none"
                strokeWidth={2.5}
                strokeDasharray={s.dashed ? "6 4" : undefined}
                className={`${s.strokeClass} transition-all duration-300`}
              />
              {sorted.map((p) => (
                <circle
                  key={`${s.id}-${p.x}`}
                  cx={toSvgX(p.x)}
                  cy={toSvgY(p.y)}
                  r={4.5}
                  className={`${s.fillClass} cursor-pointer stroke-white transition-transform duration-150 hover:scale-125`}
                  strokeWidth={1.5}
                  onMouseEnter={() => setHovered({ label: s.label, x: p.x, y: p.y })}
                  onMouseLeave={() => setHovered(null)}
                />
              ))}
            </g>
          );
        })}
      </svg>
    </div>
  );
}
