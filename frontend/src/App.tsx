import { useCallback, useEffect, useState } from "react";
import { memsimApi } from "./api/client";
import type { HealthResponse, ModelSpec, TrialRow } from "./types/memsim";
import { AppShell, type PageId } from "./components/layout/AppShell";
import { OverviewPage } from "./pages/OverviewPage";
import { SimulatorPage } from "./pages/SimulatorPage";
import { ComparisonPage } from "./pages/ComparisonPage";
import { RecoveryPage } from "./pages/RecoveryPage";
import { DesignExplorerPage } from "./pages/DesignExplorerPage";
import { ReproducibilityPage } from "./pages/ReproducibilityPage";

export function App() {
  const [activePage, setActivePage] = useState<PageId>("overview");
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [models, setModels] = useState<ModelSpec[]>([]);
  const [healthError, setHealthError] = useState<string | null>(null);
  const [importedTrials, setImportedTrials] = useState<TrialRow[] | null>(null);
  const [importedSourceLabel, setImportedSourceLabel] = useState<string | null>(null);

  const loadBackendMetadata = useCallback(async () => {
    try {
      const [h, m] = await Promise.all([memsimApi.getHealth(), memsimApi.getModels()]);
      setHealth(h);
      setModels(m.models);
      setHealthError(null);
    } catch (err) {
      setHealth(null);
      setHealthError(err instanceof Error ? err.message : "Network error");
    }
  }, []);

  useEffect(() => {
    void loadBackendMetadata();
  }, [loadBackendMetadata]);

  const handleSendTrialsToCompare = (trials: TrialRow[], label: string) => {
    setImportedTrials(trials);
    setImportedSourceLabel(label);
    setActivePage("comparison");
  };

  return (
    <AppShell
      activePage={activePage}
      onSelectPage={setActivePage}
      health={health}
      healthError={healthError}
      onRetryHealth={loadBackendMetadata}
    >
      {activePage === "overview" && (
        <OverviewPage models={models} onNavigate={setActivePage} />
      )}
      {activePage === "simulator" && (
        <SimulatorPage
          models={models}
          onSendTrialsToCompare={handleSendTrialsToCompare}
        />
      )}
      {activePage === "comparison" && (
        <ComparisonPage
          importedTrials={importedTrials}
          importedSourceLabel={importedSourceLabel}
        />
      )}
      {activePage === "recovery" && <RecoveryPage />}
      {activePage === "explorer" && <DesignExplorerPage />}
      {activePage === "reproducibility" && <ReproducibilityPage />}
    </AppShell>
  );
}

export default App;
