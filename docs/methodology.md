# Computational Methodology (`methodology.md`)

> **Status:** Template created in Milestone 0. Details will be filled progressively as each milestone is designed and approved.

---

## 1. Workflow Overview
1. **Stage A:** Literature & existing-software audit (`docs/literature_review.md`).
2. **Stage B:** Literature-grounded model specification (`docs/model_specification.md`).
3. **Stage C:** Reproducible trial-level simulation using `numpy.random.Generator` and explicit YAML configs.
4. **Stage D:** Parameter recovery across repeated simulations (bias, variance, correlation, trade-offs, convergence/failure rates).
5. **Stage E:** Model recovery across generating models and conditions (confusion matrices, misclassification, inconclusive cases).
6. **Stage F:** Experimental distinguishability sweep across task conditions using a declared quantitative criterion.
7. **Stage G:** Model fitting & comparison (likelihood-based / cross-validated metrics, uncertainty intervals, diagnostics).
8. **Stage H (Gated):** Empirical dataset analysis only if approved in `docs/dataset_audit.md`.

---

## 2. Parameter Estimation & Model Comparison Criteria
- **Selected estimation method(s):** *TBD in Milestone 2/4*
- **Model selection & uncertainty criteria:** *TBD (must not rely on AIC/BIC alone)*
- **Inconclusive outcome definition:** *TBD (established after pilot simulations, not arbitrary thresholds)*

---

## 3. Distinguishability Criterion
- **Condition grid:** *TBD in Milestone 5*
- **Quantitative separation metric:** *TBD (explicitly defined and tested; avoid unsupported "optimal design" claims)*

---

## 4. Reproducibility & Verification Protocol
- Fixed seeds stored per experiment run (`numpy.random.Generator`).
- Exact software versions, configuration YAML, and git-tracked scripts for every reported figure/table.
- Automated `pytest` coverage for bounds, likelihoods, simulation determinism, and fitting edge cases.
