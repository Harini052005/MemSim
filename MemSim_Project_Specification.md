# MemSim — MCA Major Project Specification and AI-Agent Build Guide

**Working title:** MemSim: A Reproducible Computational Framework for Testing Competing Accounts of Working Memory–Long-Term Memory Interaction  
**Programme:** Master of Computer Applications (MCA)  
**Research area:** Computational Cognitive Science / Working Memory / Scientific Software  
**Primary deliverable:** Tested research software, reproducible computational experiments, and an evidence-based project report  
**Possible research output:** Conference/journal paper submission (venue and indexing must be verified at the time of submission)

> **Project status:** The project direction is selected, but the exact novelty claim, mathematical models, and empirical dataset suitability remain research questions to verify. Do not present them as established facts before the literature and data audits are complete.

---

# 1. Project overview

## 1.1 The idea in simple terms

Working memory (WM) is the limited-capacity system used to temporarily maintain and manipulate information. Long-term memory (LTM) stores knowledge and information over longer periods. Prior knowledge can improve performance on a working-memory task, but researchers may explain that improvement through different mechanisms.

MemSim will be a computational research toolkit for specifying, simulating, fitting, and comparing three candidate accounts:

1. **Boosting:** information in LTM strengthens or supports the representation maintained in WM.
2. **Chunking:** several elements are represented as a smaller number of meaningful units or chunks.
3. **Offloading:** information that would otherwise need active maintenance is supported by, or retrieved from, LTM, reducing the need to maintain it in WM.

These are theoretical accounts, not three universally agreed, mutually exclusive facts. Their definitions and mathematical operationalisations must be grounded in the relevant primary literature. Different tasks may support different mechanisms, and a model may combine mechanisms if the literature justifies it.

## 1.2 The central research idea

The project must go beyond implementing three models and displaying which one has the lowest fit error.

Its central question is:

**Under what task conditions and with what measurements can competing WM–LTM mechanisms be reliably distinguished from one another?**

For example, two models may produce similar accuracy in one task condition. Accuracy alone may therefore be insufficient to identify the process. MemSim will investigate whether additional conditions or measures—such as set size, familiarity, learned associations, reaction time, or a suitable neural measure—make the models' predictions more distinguishable.

The key computational contribution to investigate is **model and parameter recoverability, experimental distinguishability, and transparent uncertainty reporting**.

## 1.3 Intended users

- Cognitive psychology and cognitive neuroscience students/researchers.
- Researchers comparing computational explanations of memory-task performance.
- Students learning reproducible computational modelling.

MemSim is a research-support tool. It is not a diagnostic or clinical decision-making system.

---

# 2. Problem statement

Working-memory performance can be influenced by long-term knowledge, familiarity, learned associations, and grouping. Different theoretical mechanisms may explain similar observed performance. A model that fits a dataset best does not automatically prove that its proposed cognitive mechanism is true—especially if the models are difficult to distinguish, the data do not manipulate the relevant process, or the models differ in flexibility.

MemSim will provide a transparent and reproducible workflow to:

- define competing generative models using explicit assumptions;
- simulate trial-level data under known mechanisms;
- test whether the generating model and parameters can be recovered;
- identify experimental conditions where model predictions diverge or overlap;
- fit candidate models to suitable empirical data, where available;
- compare predictive performance and uncertainty; and
- report limitations when the evidence cannot distinguish the accounts.

**Do not claim that no comparable software or framework exists unless a documented search of academic literature, software repositories, and existing toolboxes supports that statement.**

---

# 3. Research questions

### Primary research question

**RQ1.** Under which combinations of task conditions and observed measures can boosting, chunking, and offloading accounts be distinguished reliably?

### Secondary research questions

**RQ2.** How accurately can MemSim recover the generating model and its parameters from simulated trial-level data?

**RQ3.** Do the candidate models differ in their predictions across set size, familiarity/LTM strength, and learned-association conditions?

**RQ4.** When suitable empirical data are available, which model provides the best out-of-sample predictive performance, and how uncertain is that comparison?

**RQ5.** Which experimental conditions or additional measurements would be most informative when two or more models make similar predictions?

Optional exploratory question:

**RQ6.** How do individual-difference parameters, such as WM capacity or strength of prior knowledge, change model predictions? Do not label a parameter change as an “aging effect” unless an appropriate age-related theory, sample, or dataset supports that interpretation.

---

# 4. Objectives

1. Conduct a focused literature review of WM–LTM interaction theories and existing computational tools.
2. Define operational, mathematically explicit versions of boosting, chunking, and offloading based on primary research.
3. Implement the models as comparable generative models with documented parameters and assumptions.
4. Build a trial-level simulator for behavioural outcomes.
5. Test parameter recovery and model recovery using synthetic data with known ground truth.
6. quantify where candidate models make distinguishable or overlapping predictions.
7. Implement model fitting and comparison with appropriate uncertainty and out-of-sample evaluation.
8. Evaluate the models on empirical data only when the task design and variables genuinely support the relevant theoretical comparison.
9. Build an interactive dashboard for simulations, comparisons, and reproducible reports.
10. Publish documentation, tests, configuration details, and reproducible analysis outputs.

---

# 5. Scientific foundations and modelling rules

## 5.1 Terms to define carefully

| Term | Working description | Required clarification from literature |
|---|---|---|
| Working memory (WM) | Temporary maintenance/manipulation of information | Which task and operational measure are being modelled? |
| Long-term memory (LTM) | Longer-term stored knowledge or learned information | How is LTM strength, familiarity, or association measured/manipulated? |
| Boosting | LTM supports or strengthens WM representations | What changes mathematically: precision, activation, probability of recall, or another quantity? |
| Chunking | Multiple elements are encoded/retrieved as fewer meaningful units | Is chunking defined as compression, grouping, or retrieval of learned chunks in the selected theory? |
| Offloading | Some information is supported by LTM rather than actively maintained in WM | What is the exact operational definition and how is it distinguished from chunking? |
| CDA | Contralateral delay activity, an EEG measure used in some visual WM paradigms | What does the selected study's CDA operationalisation support? It is not a direct readout of a unique cognitive mechanism. |

**Important:** Chunking and offloading can be defined differently across papers. Do not combine definitions from different theories without explaining the choice. Do not assume that chunking and offloading always predict the same neural signature.

## 5.2 Avoid simplistic neural assumptions

The initial proposal used simplified statements such as “boosting means CDA stays unchanged” and “chunking/offloading means CDA drops.” These must not be hard-coded as universal rules.

CDA is a neural measure whose interpretation depends on task design, electrode selection, preprocessing, time window, stimulus conditions, and the theoretical account. A CDA-like value generated by a simulation is **synthetic model output**, not EEG data and not a validated neural measurement.

For the core project:

- Build and validate behavioural generative models first.
- Add a neural observation model only if the literature supports a defensible mapping from model states to the specific neural measure.
- Label simulated neural values clearly as simulated.
- Never claim that simulated CDA proves a real neural mechanism.
- Treat empirical EEG analysis as a gated extension, not a prerequisite for a working MVP.

## 5.3 Formal model requirements

Before coding the three models, produce a model specification document containing, for each model:

- theoretical source(s) and exact definition;
- assumptions and scope;
- latent cognitive variables;
- parameters and permitted ranges;
- equations for trial-level predictions;
- likelihood for observed behavioural data;
- predicted effects of each experimental manipulation;
- identifiable and potentially non-identifiable parameters;
- falsifiable differences from the other candidate models.

The three models must be comparable. Avoid giving one model extra free parameters or flexibility without justification. Where complexity differs, document it and use appropriate model-comparison methods.

Do not invent equations simply to make the three models look different. If a defensible model cannot yet be specified from the literature, mark it as unresolved and continue the literature review rather than fabricating an implementation.

---

# 6. Proposed system scope

## 6.1 Minimum viable product (MVP)

The MVP should be achievable within an MCA project timeline and should work without EEG hardware or a newly collected participant sample.

1. Three literature-grounded behavioural generative models.
2. Trial-level synthetic data generation.
3. Parameter-recovery experiments.
4. Model-recovery experiments.
5. Model fitting and comparison.
6. Experimental-condition simulator showing where predictions overlap/diverge.
7. Streamlit dashboard.
8. Automated tests, documentation, and reproducible example analyses.

## 6.2 Optional extensions — only after the MVP works

- Empirical behavioural dataset analysis.
- EEG/CDA preprocessing and analysis using MNE-Python, if a suitable dataset is verified.
- A small browser-based behavioural experiment, subject to institutional ethics approval and informed consent.
- Bayesian estimation using PyMC.
- Individual-difference modelling.
- A more advanced neural observation model, if theoretically justified.

## 6.3 Explicitly out of scope for the first version

- Clinical diagnosis or treatment recommendations.
- Claims that the system identifies a person's true cognitive mechanism from a single task.
- A large deep-learning model merely to make the project appear more advanced.
- LSTM/recurrent neural-network baselines unless they answer a defined research question.
- An aging study without an appropriate age sample or validated theoretical basis.
- A React + separate backend architecture unless the simpler Streamlit implementation proves insufficient.

**Scope rule:** A complete, tested, scientifically defensible MVP is more valuable than several unfinished advanced modules.

---

# 7. System architecture

## 7.1 Recommended technology stack

| Layer | Recommended technology | Purpose |
|---|---|---|
| Core language | Python | Scientific modelling and analysis |
| Numerical computation | NumPy, SciPy | Simulation, likelihoods, optimisation |
| Data handling | pandas | Trial-level datasets and summaries |
| Model fitting | SciPy initially; PyMC if justified | Parameter estimation |
| Model evaluation | scikit-learn utilities where appropriate; custom validated metrics | Cross-validation and predictive evaluation |
| EEG extension | MNE-Python | EEG preprocessing and ERP/CDA analysis, if applicable |
| Dashboard | Streamlit | Interactive research interface |
| Visualisation | Matplotlib / Plotly | Model predictions and diagnostics |
| Testing | pytest | Unit, integration, and regression tests |
| Reproducibility | Git, pinned dependencies, configuration files, random seeds | Traceable experiments |
| Packaging | pyproject.toml | Installable Python project |


**Recommended initial architecture:** Python package + Streamlit dashboard in one repository. Do not introduce a separate React/Node backend unless a concrete requirement emerges.

## 7.2 High-level data flow

```text
Literature-grounded model specifications
                  |
                  v
           Model library
                  |
          +-------+-------+
          |               |
          v               v
     Simulator       Empirical data
          |          (only if suitable)
          v               |
   Synthetic trials       v
          |         Data validation /
          |         preprocessing
          +-------+-------+
                  |
                  v
          Model fitting engine
                  |
                  v
       Recovery and comparison
                  |
                  v
     Predictive checks / uncertainty
                  |
                  v
       Streamlit research dashboard
                  |
                  v
       Reproducible tables and figures
```

## 7.3 Suggested repository structure

```text
memsim/
├── README.md
├── pyproject.toml
├── requirements.txt
├── .gitignore
├── configs/
│   ├── default.yaml
│   └── experiments/
├── docs/
│   ├── literature_review.md
│   ├── model_specification.md
│   ├── dataset_audit.md
│   ├── methodology.md
│   └── decisions_log.md
├── src/
│   └── memsim/
│       ├── __init__.py
│       ├── models/
│       │   ├── base.py
│       │   ├── boosting.py
│       │   ├── chunking.py
│       │   └── offloading.py
│       ├── simulation/
│       │   ├── simulator.py
│       │   └── design_sweep.py
│       ├── fitting/
│       │   ├── likelihoods.py
│       │   ├── optimise.py
│       │   └── comparison.py
│       ├── recovery/
│       │   ├── parameter_recovery.py
│       │   └── model_recovery.py
│       ├── evaluation/
│       │   ├── predictive_checks.py
│       │   └── metrics.py
│       ├── data/
│       │   ├── schemas.py
│       │   └── loaders.py
│       └── reporting/
│           └── figures.py
├── app/
│   └── streamlit_app.py
├── tests/
│   ├── test_models.py
│   ├── test_simulation.py
│   ├── test_likelihoods.py
│   ├── test_recovery.py
│   └── test_data_validation.py
├── examples/
│   └── basic_model_recovery.py
├── data/
│   ├── README.md
│   └── .gitkeep
└── outputs/
    └── .gitkeep
```

Do not commit restricted, sensitive, or large raw datasets to Git. Document how to obtain data and reproduce preprocessing instead.

---

# 8. Core computational methodology

## 8.1 Stage A — literature and software audit

Before implementing models:

1. Search peer-reviewed papers and preprints for the three mechanisms and their operational definitions.
2. Identify the primary papers behind each model account.
3. Search for existing computational implementations, packages, and benchmark frameworks.
4. Record each paper's task, sample, manipulations, dependent measures, conclusions, and limitations.
5. Compare the proposed MemSim contribution against existing tools and recent work.
6. Maintain a novelty matrix with columns: existing work, what it already does, what MemSim proposes, evidence of difference, and unresolved overlap.

Do not write “first,” “novel,” “no existing tool,” or “state of the art” unless the search supports the exact wording. Distinguish peer-reviewed papers from preprints and software repositories.

## 8.2 Stage B — model specification

Create and review `docs/model_specification.md` before implementation.

Each model must expose a consistent interface, for example:

- parameter definitions and bounds;
- method to calculate trial-level predicted outcomes;
- method to calculate likelihood of observed outcomes;
- method to simulate trial-level observations;
- method to validate parameter inputs.

The exact interface may be refined during implementation, but all models must support the same evaluation pipeline.

## 8.3 Stage C — simulation

Generate synthetic trial-level datasets with known generating model and known parameter values.

Experimental factors may include, where supported by the theory:

- set size / memory load;
- familiarity or LTM strength;
- learned association condition;
- stimulus condition;
- participant-level capacity or precision differences.

Use reproducible random seeds. Store the generating model, parameters, configuration, and seed with each simulated dataset.

## 8.4 Stage D — parameter recovery

Parameter recovery asks whether a model-fitting procedure can estimate known parameter values when data are generated from that model.

Evaluate:

- bias;
- variance / uncertainty;
- correlation between true and estimated values;
- recovery across sample sizes and task conditions;
- parameter trade-offs and correlations;
- convergence and failure rates.

Do not report only a single successful example. Run repeated simulations and report distributions.

## 8.5 Stage E — model recovery

Model recovery asks whether the analysis pipeline can identify which candidate model generated the data.

For each generating model:

1. Simulate datasets over a defined grid of conditions and sample sizes.
2. Fit every candidate model to each dataset.
3. Select or weight models using predeclared criteria.
4. Build a model-confusion matrix.
5. Report correct recovery, misclassification, and inconclusive cases.
6. Investigate which conditions improve or worsen recovery.

A model that cannot be recovered reliably under a condition should not be presented as distinguishable under that condition.

## 8.6 Stage F — experimental distinguishability

This is a key proposed contribution.

For a defined grid of experimental conditions:

1. Simulate predictions from all candidate models.
2. Quantify the differences and overlap in their predicted observable outcomes.
3. Identify conditions where model predictions are similar.
4. Identify conditions where predictions separate.
5. Test whether adding another behavioural measure or a justified neural measure improves recovery.
6. Report the assumptions and limits of the design search.

Do not call a condition “optimal” unless the optimisation criterion is explicitly defined and tested. A condition that separates model predictions in simulation is a candidate for future experiments, not proof that the mechanism occurs in humans.

## 8.7 Stage G — model fitting and comparison

Potential methods include maximum-likelihood estimation and Bayesian estimation. Choose methods based on the likelihood and model structure; do not implement every method just to increase the technology list.

Use a defensible combination of:

- parameter estimation diagnostics;
- likelihood-based comparison where assumptions are met;
- AIC/BIC where appropriate;
- cross-validation or held-out predictive log-likelihood;
- posterior predictive checks for Bayesian models;
- uncertainty intervals and convergence diagnostics.

AIC/BIC alone is not sufficient evidence of a cognitive mechanism. Model comparison must account for model flexibility, data structure, and predictive performance.

## 8.8 Stage H — empirical dataset analysis (gated)

A dataset may be used only after a dataset audit confirms:

- the actual task and experimental manipulations;
- whether familiarity, learned associations, or LTM support is measured/manipulated;
- available behavioural outcomes and trial-level information;
- EEG availability, channel layout, event markers, sampling rate, and preprocessing needs, if relevant;
- sample size and exclusions;
- licence, citation, and reuse conditions;
- compatibility between the dataset and each model's predictions.

A dataset involving visual working memory or CDA is not automatically a dataset that tests LTM boosting, chunking, and offloading. If it does not manipulate or measure the theoretical mechanism, use it only for the narrower analysis it supports and state the limitation.

### Candidate datasets from the initial proposal

The initial proposal listed OpenNeuro `ds006979` and `ds008037`. Treat both as **candidates requiring independent verification**, not confirmed suitable datasets. Do not hard-code their sample sizes, task descriptions, or suitability into the application until the official dataset metadata and relevant paper have been checked.

Create `docs/dataset_audit.md` with the audit evidence and a clear decision: suitable, partially suitable, or unsuitable for each research question.

If no suitable public dataset is available, the project can still deliver a valid computational benchmark using synthetic data. A small original behavioural experiment is optional and requires institutional approval, informed consent, and a feasible protocol.

---

# 9. Evaluation plan and success criteria

## 9.1 Scientific evaluation

- Models have explicit, literature-supported assumptions and equations.
- Synthetic data can be generated reproducibly.
- Parameter recovery is evaluated over repeated simulations.
- Model recovery is evaluated for every generating model.
- Confusion matrices and inconclusive outcomes are reported.
- Experimental-condition comparisons are reproducible.
- Empirical analysis is limited to claims supported by the dataset.
- Limitations and alternative explanations are reported.

## 9.2 Software evaluation

- Each model passes unit tests.
- Input validation rejects invalid parameters and malformed data.
- Same configuration and seed reproduce the same simulation.
- Fitting failures and non-convergence are logged, not hidden.
- Dashboard values are generated from the tested core package.
- The project can be installed and run using documented commands.
- A new user can reproduce at least one example from the README.

## 9.3 Minimum acceptance criteria

The MVP is considered complete when:

1. All three model implementations follow the same documented interface.
2. Each model can simulate trial-level behavioural data.
3. Each model can be fitted using the selected estimation method.
4. Parameter-recovery experiments run end-to-end.
5. Model-recovery experiments produce a confusion matrix.
6. The system identifies at least one condition where models are difficult to distinguish, if supported by the specified models.
7. The dashboard displays simulation settings, model predictions, comparison results, and uncertainty/diagnostics.
8. Automated tests pass and the reproduction guide works.

Do not set arbitrary target percentages for model recovery before pilot simulations. Establish realistic thresholds after checking the model and task design, and report the actual results transparently.

---

# 10. Dashboard requirements

The Streamlit application should contain these pages or sections:

### 10.1 Overview
- Project purpose and explanation of the three accounts.
- Clear distinction between simulated and empirical data.
- Current analysis status and limitations.

### 10.2 Model simulator
- Select a model.
- Set supported parameters and task conditions.
- Generate reproducible synthetic trial data.
- Plot predicted behavioural outcomes.

### 10.3 Model comparison
- Fit candidate models to a selected dataset.
- Display fit and predictive metrics.
- Display uncertainty and diagnostic warnings.
- Mark results as inconclusive when evidence is insufficient.

### 10.4 Recovery analysis
- Run or load parameter-recovery experiments.
- Run or load model-recovery experiments.
- Display parameter-recovery plots and model-confusion matrices.

### 10.5 Experimental design explorer
- Compare model predictions across task conditions.
- Highlight overlap and separation.
- Explain that simulated distinguishability is not empirical proof.

### 10.6 Data and reproducibility
- Show dataset source, citation, licence, and preprocessing description.
- Show configuration, random seed, software version, and analysis settings.
- Provide exportable tables/figures and a run summary.

---

# 11. Ethical, privacy, and scientific integrity requirements

- Use public, de-identified data in accordance with the dataset licence and terms.
- Do not attempt re-identification.
- Obtain institutional ethics approval before recruiting participants or collecting new human data.
- Use informed consent and age-appropriate safeguards where required.
- Do not collect unnecessary personal information.
- Do not make clinical, diagnostic, or individual psychological claims.
- Do not fabricate participant data, EEG results, citations, performance values, or experimental findings.
- Label synthetic data, simulated neural signals, and empirical observations separately.
- Record failed analyses and exclusions transparently.
- Preserve original dataset provenance and preprocessing decisions.

---

# 12. Risks and mitigation

| Risk | Mitigation |
|---|---|
| The three accounts are defined differently across papers | Select and justify precise operational definitions; document alternatives |
| Candidate models are not mathematically distinguishable | Report non-identifiability; revise task conditions or narrow claims |
| Models differ unfairly in complexity | Use comparable assumptions where possible; document parameter counts and flexibility |
| CDA does not map uniquely to a mechanism | Keep EEG optional; avoid universal CDA signatures |
| Candidate datasets do not manipulate LTM support | Use only for supported analyses; seek a better dataset or rely on synthetic benchmark |
| Novelty overlaps with recent work | Maintain a literature/software novelty matrix and narrow the contribution |
| Bayesian fitting is too time-consuming | Start with a validated simpler estimator; add Bayesian inference only if needed |
| Project scope becomes too large | Complete the MVP before optional EEG, participant study, or advanced models |
| Dashboard hides scientific limitations | Display warnings, uncertainty, data provenance, and inconclusive outcomes |

---

# 13. Suggested 18-week project plan

| Weeks | Work | Deliverable |
|---|---|---|
| 1–2 | Literature review, existing-tool audit, novelty matrix | Related-work and novelty documents |
| 3–4 | Operational definitions, equations, likelihoods, model review | Approved model specification |
| 5–7 | Implement models and simulator with tests | Working core package |
| 8–9 | Parameter recovery and diagnostics | Recovery report |
| 10–11 | Model recovery and distinguishability experiments | Confusion matrices and design results |
| 12–13 | Empirical dataset audit; optional supported analysis | Dataset decision and analysis |
| 14–15 | Streamlit dashboard and reproducibility workflow | Integrated application |
| 16 | Testing, documentation, limitations | Release candidate |
| 17–18 | Report, paper draft, viva preparation | Final submission package |

The plan prioritises the MVP. If time is limited, omit the optional participant study and EEG extension before reducing model validation.

---

# 14. Expected deliverables

1. **MemSim Python package** containing the three documented model implementations.
2. **Simulation and fitting pipeline** with reproducible configuration.
3. **Parameter- and model-recovery experiments** with generated reports.
4. **Experimental distinguishability analysis** with documented assumptions.
5. **Streamlit dashboard** connected to the tested core package.
6. **Documentation**: installation, model assumptions, data provenance, usage, limitations.
7. **MCA project report and viva presentation.**
8. **Research manuscript draft**, if results and novelty review justify submission.

A paper submission is an intended outcome, not a guaranteed acceptance or indexing result. Verify the target venue's current scope, peer-review process, and Scopus coverage using authoritative sources before submission.

---

# 15. Paper structure

1. Abstract
2. Introduction and research problem
3. Related work and theoretical definitions
4. Model specifications
5. Simulation and recovery methodology
6. Experimental distinguishability analysis
7. Empirical data analysis, if suitable
8. Results
9. Discussion, limitations, and future work
10. Reproducibility and code availability
11. Conclusion

The paper must report actual methods and results. Do not write results or conclusions before the experiments have been run.

---

# 16. Instructions for AI coding agents

This section is the working build contract for Cursor, Claude Code, Codex, GitHub Copilot, or another repository-aware coding agent. Use this file as the project specification. The agent must not treat an unverified proposal statement as scientific fact.

## 16.1 Primary agent role

Act as a **senior scientific software engineer working with a computational cognitive science researcher**. Your job is to help build MemSim as a reliable, understandable, testable research application—not merely a visually attractive demo.

You must balance:
- scientific correctness;
- transparent assumptions;
- maintainable software architecture;
- reproducibility;
- beginner-friendly explanations;
- project scope and delivery time.

## 16.2 Non-negotiable rules

1. **Read before coding.** Inspect the repository and this specification before proposing or changing files.
2. **Do not invent science.** Never invent citations, equations, dataset properties, participant counts, EEG channels, task details, or research findings.
3. **Cite model origins.** Every scientific model assumption must be traceable to a paper or explicitly labelled as a project assumption awaiting validation.
4. **No premature CDA mapping.** Do not assume boosting, chunking, or offloading has a fixed universal CDA signature. Do not generate “CDA” values and present them as real EEG.
5. **No fake results.** Do not hard-code example scores as research results. Label mock data and illustrative plots clearly.
6. **Do not overclaim novelty.** Use “proposed contribution” until the literature and software audit supports a stronger claim.
7. **No unnecessary ML.** Do not add LSTM, deep learning, or classifiers unless they answer a specific research question and can be validated.
8. **Preserve the MVP.** Do not add optional EEG, user recruitment, authentication, cloud deployment, or a separate frontend/backend without approval.
9. **Test every scientific function.** Add tests for equations, parameter bounds, likelihoods, simulation reproducibility, and fitting behaviour.
10. **Explain changes.** Before each implementation phase, explain what will be built, why, which files will change, and how it will be tested.
11. **Small increments.** Implement one module or milestone at a time. Do not generate the entire project in one unreviewed code dump.
12. **Ask when a scientific decision is unresolved.** Do not silently choose a theoretical definition or data interpretation.
13. **Keep a decision log.** Record assumptions, decisions, alternatives, and unresolved questions in `docs/decisions_log.md`.
14. **Respect data licences and privacy.** Do not download or commit data without checking terms; do not expose participant-level data in screenshots or logs.
15. **Do not claim completion without evidence.** Report the exact tests run and their outcomes.

## 16.3 Required agent workflow

For each task, follow this cycle:

### Step 1 — Understand
- Read the relevant specification and existing code.
- Restate the requested task in your own words.
- Identify scientific assumptions and dependencies.
- Identify any missing information.

### Step 2 — Plan
- Propose a small implementation plan.
- List files to create or modify.
- Define acceptance criteria.
- Identify tests.

### Step 3 — Implement
- Write readable, modular Python.
- Use type hints and docstrings for public functions.
- Keep scientific calculations separate from Streamlit UI code.
- Use configuration files for experiment settings.
- Use deterministic random seeds where reproducibility is expected.
- Avoid hidden global state.

### Step 4 — Verify
- Run relevant unit and integration tests.
- Check edge cases and invalid inputs.
- Verify output shapes, ranges, and numerical stability.
- Confirm reproducibility using the same configuration and seed.
- Do not suppress warnings or fitting failures without explanation.

### Step 5 — Explain
At the end of each task, report:
- what changed;
- why it changed;
- files created/modified;
- commands run;
- tests passed/failed;
- known limitations;
- the next smallest recommended task.

## 16.4 Required development milestones

**Milestone 0 — Repository and research audit**
- Inspect existing repository.
- Create project skeleton only after agreeing on structure.
- Create literature review, model specification, dataset audit, and decision-log templates.
- Do not implement theoretical equations yet.

**Milestone 1 — Scientific model specification**
- Help translate primary papers into explicit assumptions and equations.
- Compare definitions of boosting, chunking, and offloading.
- Identify observable predictions and possible confounds.
- Stop for researcher review before implementing equations.

**Milestone 2 — Core model interface**
- Implement a shared base interface and parameter validation.
- Add unit tests for each model's input/output contract.
- Do not fill models with arbitrary placeholder equations.

**Milestone 3 — Behavioural simulator**
- Implement trial-level simulation from the approved model specifications.
- Record model identity, parameters, task conditions, and random seed.
- Add tests for reproducibility and expected qualitative behaviour.

**Milestone 4 — Parameter and model recovery**
- Implement repeated recovery experiments.
- Produce recovery plots, bias summaries, and confusion matrices.
- Record fitting failures and inconclusive outcomes.

**Milestone 5 — Experimental distinguishability**
- Sweep approved experimental conditions.
- Compare model predictions using a declared quantitative criterion.
- Explain limitations of the criterion and avoid unsupported “optimal design” claims.

**Milestone 6 — Empirical data pipeline**
- Proceed only after a dataset audit is approved.
- Validate schema and event coding before preprocessing.
- Keep raw data unchanged; save preprocessing configuration and derived outputs separately.
- Add EEG/CDA only if the dataset and model specification support it.

**Milestone 7 — Dashboard**
- Build the dashboard around tested package functions.
- Separate simulated and empirical data visually and textually.
- Show configuration, uncertainty, warnings, and provenance.

**Milestone 8 — Release and report**
- Run the complete test suite.
- Verify installation from a clean environment.
- Reproduce at least one analysis using documented commands.
- Generate figures and tables from scripts, not manually altered values.
- Prepare technical documentation and limitations.

## 16.5 Coding standards

- Use Python 3.11 or a compatible version selected at project setup; pin and document the actual version.
- Prefer small functions with one clear responsibility.
- Use NumPy arrays or pandas DataFrames with documented shapes and columns.
- Validate inputs at module boundaries.
- Use `numpy.random.Generator` rather than uncontrolled global random state.
- Avoid hard-coded absolute paths.
- Keep raw, processed, and output data in separate locations.
- Use structured logging for long-running simulations.
- Add docstrings that explain scientific meaning, units, and assumptions—not just syntax.
- Use meaningful variable names; define symbols in the model documentation.
- Do not use a machine-learning model as a substitute for a specified cognitive process model.

## 16.6 Definition of done for every feature

A feature is complete only when:
- its purpose and assumptions are documented;
- implementation is integrated into the correct module;
- unit tests cover normal and invalid cases;
- output is reproducible where applicable;
- no fabricated or misleading output is shown;
- the README or relevant documentation is updated;
- the agent reports verification evidence.

---

# 17. Master prompt for starting an AI coding agent

Copy the following prompt into your repository-aware AI coding agent after placing this document at the repository root as `MemSim_Project_Specification.md`.

```text
You are the senior scientific software engineer for my MCA final-year project, MemSim.

First, read the complete file `MemSim_Project_Specification.md` and inspect the current repository. Treat that file as the project requirements and scientific guardrail.

PROJECT PURPOSE
MemSim is a reproducible computational framework for specifying, simulating, fitting, and comparing boosting, chunking, and offloading accounts of working-memory–long-term-memory interaction. Its key proposed contribution is to investigate model/parameter recovery and the experimental conditions under which these candidate mechanisms can or cannot be distinguished.

IMPORTANT SCIENTIFIC RULES
- Do not invent theoretical equations, references, dataset metadata, sample sizes, EEG details, or results.
- Do not assume a universal CDA signature for any mechanism.
- A simulated neural marker is not real EEG.
- Do not claim novelty or that this is the first framework without a documented literature and software audit.
- Distinguish peer-reviewed studies, preprints, project assumptions, synthetic data, and empirical observations.
- If a theoretical definition or dataset suitability is unclear, stop and ask me rather than silently guessing.
- Do not add deep learning, LSTM, a React frontend, or optional EEG/participant-study features unless the MVP is complete and I approve the extension.

WORKING STYLE
I am an MCA student. Explain technical decisions in clear, beginner-friendly language, including why a module is needed and how it connects to the research question. Do not overwhelm me with a huge code dump. Work milestone by milestone.

FOR EVERY TASK
1. Inspect the relevant files.
2. Explain your understanding and list unresolved questions.
3. Propose a small plan and files to change.
4. Wait for approval when the task involves a scientific assumption, model equation, dataset choice, or scope expansion.
5. Implement only the approved scope.
6. Add or update tests.
7. Run the relevant tests and report exact results.
8. Explain the changes, limitations, and next task.

START NOW
Do not write the complete application immediately. Begin with Milestone 0:
- inspect the repository;
- summarise its current state;
- identify missing project documents;
- propose a clean repository structure;
- create no scientific model equations yet.

Then give me the Milestone 0 plan and wait for my confirmation.
```

---

# 18. First tasks for the researcher

Before asking an AI agent to implement the models:

- [ ] Confirm the project title with the project guide.
- [ ] Complete the literature and existing-tool audit.
- [ ] Create the novelty matrix.
- [ ] Select and document the exact theoretical definition of each account.
- [ ] Approve the mathematical model specification.
- [ ] Audit candidate datasets before selecting one.
- [ ] Freeze the MVP scope and timeline.
- [ ] Start implementation milestone by milestone.

**Final guiding principle:** MemSim should not simply produce a winning model. It should also reveal when the available data are insufficient to tell the candidate explanations apart. A transparent “inconclusive” result is a valid and scientifically useful outcome.
