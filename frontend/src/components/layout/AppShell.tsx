import { useState, type ReactNode } from "react";
import {
  Activity,
  BarChart3,
  Compass,
  Database,
  GitCompare,
  Layers,
  Menu,
  RefreshCw,
  X,
} from "lucide-react";
import type { HealthResponse } from "../../types/memsim";
import { AlertBanner, Badge, PrimaryButton } from "../ui/Primitives";

export type PageId =
  | "overview"
  | "simulator"
  | "comparison"
  | "recovery"
  | "explorer"
  | "reproducibility";

const NAV_ITEMS: Array<{ id: PageId; label: string; icon: typeof Layers; subtitle: string }> = [
  { id: "overview", label: "Overview", icon: Layers, subtitle: "Framework & 3 accounts" },
  { id: "simulator", label: "Model Simulator", icon: Activity, subtitle: "Synthetic trial curves" },
  { id: "comparison", label: "Model Comparison", icon: GitCompare, subtitle: "AIC/BIC, CV & warnings" },
  { id: "recovery", label: "Recovery Analysis", icon: BarChart3, subtitle: "Bias & confusion matrix" },
  { id: "explorer", label: "Design Explorer", icon: Compass, subtitle: "Overlap vs. separation" },
  { id: "reproducibility", label: "Data & Reproducibility", icon: Database, subtitle: "Provenance & exports" },
];

export function AppShell({
  activePage,
  onSelectPage,
  health,
  healthError,
  onRetryHealth,
  children,
}: {
  activePage: PageId;
  onSelectPage: (page: PageId) => void;
  health: HealthResponse | null;
  healthError: string | null;
  onRetryHealth: () => void;
  children: ReactNode;
}) {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  const currentNav = NAV_ITEMS.find((item) => item.id === activePage) ?? NAV_ITEMS[0];

  const renderNavList = () => (
    <nav className="space-y-1.5" aria-label="Primary Navigation">
      {NAV_ITEMS.map((item) => {
        const Icon = item.icon;
        const active = item.id === activePage;
        return (
          <button
            key={item.id}
            type="button"
            onClick={() => {
              onSelectPage(item.id);
              setMobileMenuOpen(false);
            }}
            className={`flex w-full cursor-pointer items-center gap-3 rounded-xl px-3 py-2.5 text-left transition-all duration-150 ${
              active
                ? "bg-memsim-steel text-white shadow-xs"
                : "text-slate-700 hover:bg-memsim-sky/25"
            }`}
          >
            <Icon className={`h-4 w-4 shrink-0 ${active ? "text-white" : "text-memsim-steel"}`} />
            <div className="min-w-0">
              <p className="truncate text-sm font-semibold">{item.label}</p>
              <p className={`truncate text-[11px] ${active ? "text-white/80" : "text-slate-500"}`}>
                {item.subtitle}
              </p>
            </div>
          </button>
        );
      })}
    </nav>
  );

  return (
    <div className="min-h-screen bg-memsim-cream text-slate-800">
      <div className="mx-auto flex max-w-7xl flex-col lg:flex-row">
        {/* Desktop Sidebar */}
        <aside className="hidden w-72 shrink-0 border-r border-memsim-sky/50 bg-white/85 p-5 lg:block lg:min-h-screen">
          <div className="mb-6 flex items-center gap-3 border-b border-memsim-cream pb-4">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-memsim-steel font-bold text-white shadow-xs">
              M
            </div>
            <div>
              <h1 className="text-lg font-bold tracking-tight text-slate-900">MemSim</h1>
              <p className="text-[11px] text-slate-500">WM–LTM Model Benchmark</p>
            </div>
          </div>

          {renderNavList()}

          <div className="mt-8 rounded-xl border border-memsim-peach/70 bg-memsim-peach/20 p-3.5 text-xs text-slate-700">
            <p className="font-semibold text-slate-900">Scientific Guardrail</p>
            <p className="mt-1 leading-relaxed">
              Synthetic outputs evaluate mathematical identifiability only. Inconclusive results are
              valid scientific outcomes.
            </p>
          </div>
        </aside>

        {/* Mobile Drawer */}
        {mobileMenuOpen && (
          <div className="fixed inset-0 z-50 flex lg:hidden">
            <div
              className="fixed inset-0 bg-slate-900/40 backdrop-blur-xs"
              onClick={() => setMobileMenuOpen(false)}
            />
            <div className="relative z-10 w-72 bg-white p-5 shadow-xl">
              <div className="mb-4 flex items-center justify-between border-b border-memsim-cream pb-3">
                <span className="text-base font-bold text-slate-900">MemSim Navigation</span>
                <button
                  type="button"
                  onClick={() => setMobileMenuOpen(false)}
                  className="cursor-pointer rounded-lg p-1 text-slate-600 hover:bg-memsim-cream"
                  aria-label="Close navigation"
                >
                  <X className="h-5 w-5" />
                </button>
              </div>
              {renderNavList()}
            </div>
          </div>
        )}

        {/* Main Workspace */}
        <div className="flex min-w-0 flex-1 flex-col">
          <header className="sticky top-0 z-30 border-b border-memsim-sky/50 bg-memsim-cream/90 px-4 py-3.5 backdrop-blur-md sm:px-6">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div className="flex items-center gap-3">
                <button
                  type="button"
                  onClick={() => setMobileMenuOpen(true)}
                  className="cursor-pointer rounded-lg border border-memsim-sky bg-white p-2 text-slate-700 lg:hidden"
                  aria-label="Open navigation"
                >
                  <Menu className="h-4 w-4" />
                </button>
                <div>
                  <h2 className="text-lg font-bold text-slate-900">{currentNav.label}</h2>
                  <p className="text-xs text-slate-600">{currentNav.subtitle}</p>
                </div>
              </div>

              <div className="flex flex-wrap items-center gap-2">
                <Badge variant="synthetic">Synthetic Benchmark Mode</Badge>
                {health ? (
                  <Badge variant="primary">API Connected (v{health.memsim_version})</Badge>
                ) : (
                  <Badge variant="warning">API Offline</Badge>
                )}
              </div>
            </div>
          </header>

          <main className="flex-1 space-y-5 p-4 sm:p-6">
            {healthError && (
              <AlertBanner
                variant="warning"
                title="FastAPI Backend Unreachable"
                message={
                  <span>
                    Could not reach the frozen backend ({healthError}). Start it from{" "}
                    <code className="rounded bg-white/80 px-1.5 py-0.5 font-mono text-[11px]">
                      MemSim/backend
                    </code>{" "}
                    with{" "}
                    <code className="rounded bg-white/80 px-1.5 py-0.5 font-mono text-[11px]">
                      uvicorn memsim.api.app:app --reload --port 8000
                    </code>
                    . MemSim never displays fabricated placeholder results when offline.
                  </span>
                }
                action={
                  <PrimaryButton variant="secondary" onClick={onRetryHealth}>
                    <RefreshCw className="h-3.5 w-3.5" /> Retry
                  </PrimaryButton>
                }
              />
            )}

            <div key={activePage} className="animate-fade-slide space-y-5">
              {children}
            </div>
          </main>
        </div>
      </div>
    </div>
  );
}
