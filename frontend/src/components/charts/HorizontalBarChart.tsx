export function HorizontalBarChart({
  items,
}: {
  items: Array<{
    label: string;
    value: number;
    status: string;
  }>;
}) {
  if (items.length === 0) {
    return <p className="py-4 text-center text-xs text-slate-500">No conditions to plot.</p>;
  }

  const maxVal = Math.max(0.05, ...items.map((item) => item.value));
  const rowH = 28;
  const width = 560;
  const leftW = 225;
  const rightPad = 52;
  const barAreaW = width - leftW - rightPad;
  const height = items.length * rowH + 24;

  return (
    <svg
      viewBox={`0 0 ${width} ${height}`}
      className="w-full rounded-xl border border-memsim-sky/40 bg-white"
      role="img"
      aria-label="Minimum pairwise Bernoulli JSD across experimental conditions"
    >
      {items.map((item, idx) => {
        const y = idx * rowH + 10;
        const barW = Math.max(2, (item.value / maxVal) * barAreaW);
        const fillCls =
          item.status === "all_models_separable" ? "fill-memsim-steel" : "fill-memsim-peach";

        return (
          <g key={`${item.label}-${idx}`}>
            <text
              x={leftW - 8}
              y={y + 14}
              textAnchor="end"
              className="fill-slate-700 text-[10px] font-medium"
            >
              {item.label}
            </text>
            <rect
              x={leftW}
              y={y + 3}
              width={barW}
              height={16}
              rx={4}
              className={`${fillCls} transition-all duration-300`}
            />
            <text
              x={leftW + barW + 6}
              y={y + 14}
              className="fill-slate-700 text-[10px] font-semibold"
            >
              {item.value.toFixed(4)}
            </text>
          </g>
        );
      })}
    </svg>
  );
}
