function cellColorClass(value: number | null, maxVal: number, isInconclusiveCol: boolean): string {
  if (value === null || Number.isNaN(value)) {
    return "bg-slate-100 text-slate-400";
  }
  const ratio = maxVal > 0 ? value / maxVal : 0;
  if (isInconclusiveCol) {
    if (ratio >= 0.5) return "bg-memsim-peach text-slate-900 font-semibold";
    if (ratio > 0) return "bg-memsim-peach/45 text-slate-900";
    return "bg-memsim-cream/60 text-slate-500";
  }
  if (ratio >= 0.7) return "bg-memsim-steel text-white font-semibold";
  if (ratio >= 0.35) return "bg-memsim-sky text-slate-900 font-medium";
  if (ratio > 0) return "bg-memsim-sky/35 text-slate-800";
  return "bg-white text-slate-400";
}

export function MatrixHeatmap({
  rows,
  indexKey,
  valueColumns,
  maxScale = 1,
  decimals = 2,
}: {
  rows: Array<Record<string, number | string | null>>;
  indexKey: string;
  valueColumns: string[];
  maxScale?: number;
  decimals?: number;
}) {
  if (rows.length === 0) {
    return <p className="py-4 text-center text-xs text-slate-500">No matrix data available.</p>;
  }

  return (
    <div className="overflow-x-auto rounded-xl border border-memsim-sky/50">
      <table className="min-w-full border-collapse text-center text-xs">
        <thead className="bg-memsim-cream text-slate-700">
          <tr>
            <th className="border-b border-r border-memsim-sky/40 px-3 py-2 text-left font-semibold">
              {indexKey}
            </th>
            {valueColumns.map((col) => (
              <th key={col} className="border-b border-memsim-sky/40 px-3 py-2 font-semibold">
                {col}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row, idx) => (
            <tr key={idx}>
              <td className="border-b border-r border-memsim-sky/40 bg-memsim-cream/40 px-3 py-2.5 text-left font-semibold text-slate-800">
                {String(row[indexKey] ?? "")}
              </td>
              {valueColumns.map((col) => {
                const raw = row[col];
                const num = typeof raw === "number" ? raw : null;
                const colorCls = cellColorClass(num, maxScale, col === "inconclusive");
                return (
                  <td
                    key={col}
                    className={`border-b border-memsim-sky/30 px-3 py-2.5 transition-colors ${colorCls}`}
                  >
                    {num === null ? "N/A" : decimals === 0 ? String(Math.round(num)) : num.toFixed(decimals)}
                  </td>
                );
              })}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
