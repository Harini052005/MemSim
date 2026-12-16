# Candidate Dataset Audit (`dataset_audit.md`)

> **Status:** Milestone 1 initial metadata audit completed (2026-12-16) from OpenNeuro dataset pages and associated metadata summaries. **Empirical dataset analysis remains gated** until a genuinely suitable dataset is identified and approved.

---

## 1. Audit Checklist
1. Exact task and experimental manipulations.
2. Whether familiarity, learned associations, or LTM support is actually measured/manipulated.
3. Available behavioural outcomes and trial-level variables.
4. EEG availability, channel layout, event markers, sampling rate, and preprocessing needs (if relevant).
5. Sample size and exclusion rules.
6. Licence, citation requirements, and reuse conditions.
7. Compatibility between the dataset and each candidate model's predictions.

---

## 2. Candidate Datasets from Initial Proposal

### Candidate A: OpenNeuro `ds006979`
- **Official Title:** *Examining Perceptual Grouping on Stages of Processing in Visual Working Memory: An ERP Study* (Ramzaoui & Beck, 2024, *Scientific Reports* Registered Report Stage I)
- **DOI / Licence:** `10.18112/openneuro.ds006979` | **CC0** (Public Domain)
- **Sample & Modality:** $N = 53$ participants; BIDS EEG (64-channel BioSemi ActiveTwo, 10–10 layout, 512 Hz) + behavioural responses in a **bilateral visual change-detection task**, with EEGLAB/ERPLAB derivatives.
- **LTM Manipulation Check:** **Does NOT manipulate pre-learned LTM associations or familiarity.** Instead, it manipulates **perceptual grouping** via colour repetition and spatial proximity.
- **Decision per Research Question:**
  - **RQ1 / RQ4 (Distinguishing LTM boosting vs. chunking vs. offloading):** **Unsuitable** — perceptual grouping by colour/proximity in a single trial does not operationalise pre-learned LTM support.
  - **Narrower behavioural/grouping benchmark (optional):** **Partially suitable** only as an unconfounded perceptual-grouping change-detection test if explicitly scoped away from LTM claims.

### Candidate B: OpenNeuro `ds008037`
- **Official Title:** *The neural dynamics of working memory and transcranial magnetic stimulation* (Biabani & Rogasch)
- **Licence:** **CC0** (Public Domain)
- **Sample & Modality:** $N = 123$ healthy adults; BIDS EEG, resting-state EEG, WM EEG, TMS-EEG, plus cognitive/behavioural tasks (Go/No-Go, Stop Signal, Backwards Digit Span, Symbol Search, Symmetry Span).
- **LTM Manipulation Check:** **Does NOT manipulate LTM familiarity or pre-learned associations.** Focuses on WM tasks and TMS-EEG neural dynamics.
- **Decision per Research Question:**
  - **RQ1 / RQ4 (Distinguishing LTM boosting vs. chunking vs. offloading):** **Unsuitable** — no LTM vs. novel manipulation exists in the paradigm.

---

## 3. Audit Decision & Milestone 1 Recommendation
- **Outcome:** Both initial proposal candidates (`ds006979`, `ds008037`) are **unsuitable** for directly testing LTM boosting vs. chunking vs. offloading without misrepresenting their experimental manipulations.
- **Recommended Path:**
  1. Build and validate the core **MemSim v1 synthetic benchmark** (Milestone 2–5) using trial conditions modeled after verified visual WM LTM-manipulation paradigms (e.g., mixed arrays of pre-learned vs. novel colour–object bindings across set sizes, following Rodríguez et al., 2026).
  2. Optionally audit publicly shared behavioural data from primary LTM–WM papers (e.g., OSF repositories accompanying Rodríguez et al., 2026 or Bartsch & Shepherdson, 2023) **only later** in Milestone 6 if licence, trial-level schema, and approval are confirmed.
