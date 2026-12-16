import type { ModelSpec } from "../types/memsim";
import type { PageId } from "../components/layout/AppShell";
import { AlertBanner, Badge, Card, PrimaryButton, StatTile } from "../components/ui/Primitives";

const ACCOUNT_DETAILS: Record<string, { mechanism: string; keyPrediction: string }> = {
  boosting: {
    mechanism: "LTM strengthens active WM retrieval fidelity without reducing active WM slot load.",
    keyPrediction: "Improves LTM-supported items only; zero spillover benefit to novel items on mixed trials.",
  },
  chunking: {
    mechanism: "Multi-element LTM groups (chunk_size >= 2) compress active WM load while pointers remain in WM.",
    keyPrediction: "Frees WM capacity for novel items when chunk_size >= 2, yet still degrades under severe overload.",
  },
  offloading: {
    mechanism: "LTM-supported items bypass active WM maintenance into a passive-yet-accessible LTM state.",
    keyPrediction: "Frees full WM slots even when chunk_size = 1 and buffers LTM items against high set size.",
  },
};

export function OverviewPage({
  models,
  onNavigate,
}: {
  models: ModelSpec[];
  onNavigate: (page: PageId) => void;
}) {
  return (
    <div className="space-y-5">
      <Card
        title="MemSim: Testing Competing WM–LTM Accounts"
        subtitle="Primary v1 paradigm: Visual working memory m-AFC / colour–object binding"
        badge={<Badge variant="primary">Equal 3-Parameter Budget</Badge>}
      >
        <p className="text-sm leading-relaxed text-slate-700">
          Prior knowledge in Long-Term Memory (LTM) improves Working Memory (WM) performance, but
          different mechanisms can yield overlapping accuracy under standard task conditions. MemSim
          investigates <strong>when boosting, chunking, and offloading can be reliably distinguished</strong>{" "}
          using parameter recovery, model recovery, and experimental condition sweeps.
        </p>

        <div className="mt-4 grid gap-3 sm:grid-cols-3">
          <StatTile label="Candidate Accounts" value="3 Models" hint="3 free parameters each" />
          <StatTile label="Primary Paradigm" value="m-AFC VWM" hint="2-AFC / 3-AFC binding" />
          <StatTile
            label="Empirical Status"
            value="Synthetic MVP"
            hint="ds006979 & ds008037 audited unsuitable"
            accent
          />
        </div>

        <div className="mt-4 flex flex-wrap gap-2.5">
          <PrimaryButton onClick={() => onNavigate("simulator")}>Launch Model Simulator</PrimaryButton>
          <PrimaryButton variant="secondary" onClick={() => onNavigate("explorer")}>
            Explore Distinguishability
          </PrimaryButton>
          <PrimaryButton variant="peach" onClick={() => onNavigate("recovery")}>
            Run Recovery Matrix
          </PrimaryButton>
        </div>
      </Card>

      <div className="grid gap-4 md:grid-cols-3">
        {models.map((model) => {
          const info = ACCOUNT_DETAILS[model.name];
          return (
            <Card
              key={model.name}
              title={model.name.charAt(0).toUpperCase() + model.name.slice(1)}
              badge={<Badge variant="neutral">{model.parameters.length} params</Badge>}
            >
              <p className="text-xs leading-relaxed text-slate-700">{info?.mechanism}</p>
              <p className="mt-2 rounded-lg bg-memsim-cream/80 p-2.5 text-xs text-slate-700">
                <strong>Falsifiable signature:</strong> {info?.keyPrediction}
              </p>
              <div className="mt-3 space-y-1.5 border-t border-memsim-cream pt-3">
                {model.parameters.map((param) => (
                  <div key={param.name} className="flex items-center justify-between text-xs">
                    <span className="font-mono text-slate-700">{param.name}</span>
                    <span className="text-slate-500">
                      [{param.lower}, {param.upper}]
                    </span>
                  </div>
                ))}
              </div>
            </Card>
          );
        })}
      </div>

      <AlertBanner
        variant="info"
        title="Synthetic vs. Empirical Scope & Limitations"
        message="All simulations, recovery confusion matrices, and distinguishability sweeps in v1 are synthetic model outputs generated from the approved mathematical specifications. Public OpenNeuro candidates ds006979 and ds008037 were audited and excluded because neither manipulates pre-learned LTM associations."
      />
    </div>
  );
}
