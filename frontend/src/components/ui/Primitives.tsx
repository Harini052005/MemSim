import type { ReactNode } from "react";
import { AlertTriangle, CheckCircle2, Info, Loader2 } from "lucide-react";

export function Card({
  title,
  subtitle,
  badge,
  children,
  className = "",
}: {
  title?: string;
  subtitle?: string;
  badge?: ReactNode;
  children: ReactNode;
  className?: string;
}) {
  return (
    <section
      className={`rounded-2xl border border-memsim-sky/60 bg-white/95 p-5 shadow-sm transition-all duration-200 hover:shadow-md ${className}`}
    >
      {(title || subtitle || badge) && (
        <header className="mb-4 flex flex-wrap items-start justify-between gap-3 border-b border-memsim-cream pb-3">
          <div>
            {title && <h2 className="text-base font-semibold text-slate-800">{title}</h2>}
            {subtitle && <p className="mt-0.5 text-xs text-slate-500">{subtitle}</p>}
          </div>
          {badge && <div className="shrink-0">{badge}</div>}
        </header>
      )}
      {children}
    </section>
  );
}

type BadgeVariant = "synthetic" | "primary" | "warning" | "neutral";

const BADGE_CLASSES: Record<BadgeVariant, string> = {
  synthetic: "bg-memsim-sky/35 text-slate-800 border-memsim-sky",
  primary: "bg-memsim-steel/15 text-memsim-steel border-memsim-steel/40",
  warning: "bg-memsim-peach/45 text-slate-900 border-memsim-peach",
  neutral: "bg-memsim-cream text-slate-700 border-slate-300",
};

export function Badge({
  children,
  variant = "neutral",
}: {
  children: ReactNode;
  variant?: BadgeVariant;
}) {
  return (
    <span
      className={`inline-flex items-center gap-1 rounded-full border px-2.5 py-0.5 text-xs font-medium ${BADGE_CLASSES[variant]}`}
    >
      {children}
    </span>
  );
}

type AlertVariant = "info" | "warning" | "error" | "success";

const ALERT_CLASSES: Record<AlertVariant, string> = {
  info: "border-memsim-sky bg-memsim-sky/20 text-slate-800",
  warning: "border-memsim-peach bg-memsim-peach/30 text-slate-900",
  error: "border-red-300 bg-red-50 text-red-900",
  success: "border-memsim-steel bg-memsim-steel/15 text-slate-900",
};

export function AlertBanner({
  title,
  message,
  variant = "info",
  action,
}: {
  title: string;
  message: ReactNode;
  variant?: AlertVariant;
  action?: ReactNode;
}) {
  const Icon =
    variant === "warning" || variant === "error"
      ? AlertTriangle
      : variant === "success"
      ? CheckCircle2
      : Info;

  return (
    <div
      className={`animate-fade-slide flex flex-wrap items-start justify-between gap-3 rounded-xl border p-4 ${ALERT_CLASSES[variant]}`}
    >
      <div className="flex items-start gap-3">
        <Icon className="mt-0.5 h-5 w-5 shrink-0" />
        <div>
          <p className="text-sm font-semibold">{title}</p>
          <div className="mt-1 text-xs leading-relaxed opacity-90">{message}</div>
        </div>
      </div>
      {action && <div className="shrink-0">{action}</div>}
    </div>
  );
}

export function StatTile({
  label,
  value,
  hint,
  accent = false,
}: {
  label: string;
  value: string;
  hint?: string;
  accent?: boolean;
}) {
  return (
    <div
      className={`rounded-xl border p-3.5 transition-transform duration-200 hover:-translate-y-0.5 ${
        accent
          ? "border-memsim-peach bg-memsim-peach/25"
          : "border-memsim-sky/60 bg-memsim-cream/60"
      }`}
    >
      <p className="text-xs font-medium text-slate-600">{label}</p>
      <p className="mt-1 text-xl font-bold tracking-tight text-slate-900">{value}</p>
      {hint && <p className="mt-0.5 text-[11px] text-slate-500">{hint}</p>}
    </div>
  );
}

export function PrimaryButton({
  children,
  onClick,
  loading = false,
  disabled = false,
  type = "button",
  variant = "primary",
}: {
  children: ReactNode;
  onClick?: () => void;
  loading?: boolean;
  disabled?: boolean;
  type?: "button" | "submit";
  variant?: "primary" | "secondary" | "peach";
}) {
  const palette =
    variant === "peach"
      ? "bg-memsim-peach text-slate-900 hover:bg-memsim-peach/80 border-memsim-peach"
      : variant === "secondary"
      ? "bg-white text-slate-800 hover:bg-memsim-cream border-memsim-sky"
      : "bg-memsim-steel text-white hover:bg-memsim-steel/90 border-memsim-steel";

  return (
    <button
      type={type}
      onClick={onClick}
      disabled={disabled || loading}
      className={`inline-flex cursor-pointer items-center justify-center gap-2 rounded-xl border px-4 py-2 text-sm font-semibold shadow-xs transition-all duration-150 active:scale-[0.98] disabled:cursor-not-allowed disabled:opacity-50 ${palette}`}
    >
      {loading && <Loader2 className="h-4 w-4 animate-spin" />}
      {children}
    </button>
  );
}

export function SliderControl({
  label,
  value,
  min,
  max,
  step = 0.05,
  description,
  onChange,
}: {
  label: string;
  value: number;
  min: number;
  max: number;
  step?: number;
  description?: string;
  onChange: (next: number) => void;
}) {
  return (
    <div className="rounded-xl border border-memsim-sky/40 bg-memsim-cream/40 p-3">
      <div className="flex items-center justify-between gap-2">
        <label className="text-xs font-semibold text-slate-700">{label}</label>
        <span className="rounded-md bg-white px-2 py-0.5 font-mono text-xs font-semibold text-memsim-steel shadow-2xs">
          {value.toFixed(2)}
        </span>
      </div>
      <input
        type="range"
        min={min}
        max={max}
        step={step}
        value={value}
        onChange={(e) => onChange(parseFloat(e.target.value))}
        className="mt-2 h-2 w-full cursor-pointer accent-memsim-steel"
      />
      <div className="mt-1 flex justify-between text-[11px] text-slate-400">
        <span>{min}</span>
        <span>{max}</span>
      </div>
      {description && <p className="mt-1 text-[11px] text-slate-500">{description}</p>}
    </div>
  );
}

export function DataTable({
  columns,
  rows,
  emptyLabel = "No rows to display.",
}: {
  columns: Array<{ key: string; label: string; format?: (value: unknown, row: Record<string, unknown>) => ReactNode }>;
  rows: Array<Record<string, unknown>>;
  emptyLabel?: string;
}) {
  if (rows.length === 0) {
    return <p className="py-6 text-center text-xs text-slate-500">{emptyLabel}</p>;
  }

  return (
    <div className="overflow-x-auto rounded-xl border border-memsim-sky/50">
      <table className="min-w-full divide-y divide-memsim-sky/40 text-left text-xs">
        <thead className="bg-memsim-cream/90 text-slate-700">
          <tr>
            {columns.map((col) => (
              <th key={col.key} className="whitespace-nowrap px-3 py-2.5 font-semibold">
                {col.label}
              </th>
            ))}
          </tr>
        </thead>
        <tbody className="divide-y divide-memsim-cream bg-white">
          {rows.map((row, idx) => (
            <tr key={idx} className="transition-colors hover:bg-memsim-sky/10">
              {columns.map((col) => {
                const raw = row[col.key];
                const rendered = col.format
                  ? col.format(raw, row)
                  : raw === null || raw === undefined
                  ? "N/A"
                  : typeof raw === "number"
                  ? Number.isInteger(raw)
                    ? String(raw)
                    : raw.toFixed(4)
                  : String(raw);
                return (
                  <td key={col.key} className="whitespace-nowrap px-3 py-2 text-slate-700">
                    {rendered}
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
