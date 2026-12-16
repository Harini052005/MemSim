# Mathematical Model Specification (`model_specification.md`)

> **Status:** Milestone 1 draft (2026-12-16) — **Awaiting Researcher Review & Approval.**
> Per `MemSim_Project_Specification.md` (Section 5.3 & Section 16.4 Milestone 1), **no equations may be implemented in `backend/src/memsim/models/` until the user reviews and approves this specification.**
>
> Theoretical mechanisms are grounded in the primary papers audited in `docs/literature_review.md`. Specific functional forms linking those mechanisms to trial-level $m$-AFC probabilities are explicitly marked below as **Project Operationalisations** for review.

---

## 1. Target Experimental Paradigm & Trial Schema

Per user decision **D-006 (Q-001)**, MemSim v1 models a **visual working memory $m$-alternative forced-choice ($m$-AFC) / change-detection task** (e.g., 3-AFC colour–object binding as in Rodríguez et al., 2026, or 2-AFC change detection).

### Trial-Level Observable Inputs (Trial $t$)
| Symbol | Domain | Meaning |
|---|---|---|
| $N_t$ | $\mathbb{Z}_{\ge 1}$ | Total memory array set size ($N_t = N_{t,\text{LTM}} + N_{t,\text{new}}$) |
| $N_{t,\text{LTM}}$ | $\mathbb{Z}_{\ge 0}$ | Number of array items with pre-learned LTM support |
| $N_{t,\text{new}}$ | $\mathbb{Z}_{\ge 0}$ | Number of novel array items ($N_t - N_{t,\text{LTM}}$) |
| $s_t$ | $[0, 1]$ | LTM strength / familiarity of LTM-supported items ($0$ = no LTM support, $1$ = strong pre-learned association) |
| $c_t$ | $\mathbb{Z}_{\ge 1}$ | Nominal chunk/group size for LTM-structured items ($c_t = 1$ for ungrouped single items; $c_t \ge 2$ for multi-element chunks/pairs) |
| $z_t$ | $\{\text{LTM}, \text{new}\}$ | Probed target type on trial $t$ |
| $m_t$ | $\mathbb{Z}_{\ge 2}$ | Number of response alternatives ($m_t = 2$ for 2-AFC; $m_t = 3$ for 3-AFC) |
| $y_t$ | $\{0, 1\}$ | Observed binary response ($1$ = correct, $0$ = incorrect) |

### Shared $m$-AFC Response Link & Bernoulli Likelihood
Across all three models, if the probed target has effective memory retrieval probability $P_{\text{mem},t} \in [0, 1]$ and otherwise the participant guesses uniformly among $m_t$ options:

$$p_t = \frac{1}{m_t} + \left(1 - \frac{1}{m_t}\right) P_{\text{mem},t}$$

The trial-level log-likelihood (clipped to $[\epsilon, 1 - \epsilon]$ with $\epsilon = 10^{-12}$ for numerical stability) is:

$$\ell_t = y_t \log(p_t) + (1 - y_t) \log(1 - p_t), \qquad \ell(\theta) = \sum_{t=1}^{T} \ell_t$$

---

## 2. Model Comparability & Complexity Budget

To avoid giving any candidate account unfair flexibility, **all three models use exactly 3 free parameters**:
1. $K \in [1.0, 8.0]$ — active WM slot capacity (items).
2. $q_0 \in [0.05, 0.99]$ — baseline retrieval fidelity for an item held in WM without LTM support.
3. One mechanism-specific LTM parameter in $[0.0, 1.0]$ ($\beta$, $\gamma$, or $\omega$).

When the mechanism-specific parameter equals $0$ (or $s_t = 0$), **all three models reduce identically** to the baseline noisy-slot WM model:

$$P_{\text{mem},t}^{\text{base}} = \min\!\left(1, \frac{K}{N_t}\right) \cdot q_0$$

---

## 3. Model 1 — Boosting (`BoostingModel`)

- **Theoretical sources:** Rodríguez, Shepherdson, & Bartsch (2026); Bartsch & Shepherdson (2023).
- **Core assumption:** LTM adds activation/strength to matching representations in WM **without reducing active WM storage load**.
- **Scope:** Binary trial accuracy in mixed or pure visual WM arrays; assumes no active load reduction and no spillover benefit to novel items.
- **Latent variables:**
  - Effective WM load: $N_{\text{eff},t} = N_t$
  - Slot maintenance probability: $w_t = \min\!\left(1, \frac{K}{N_t}\right)$
- **Parameters & bounds:**
  - $K \in [1.0, 8.0]$ (WM capacity)
  - $q_0 \in [0.05, 0.99]$ (baseline fidelity)
  - $\beta \in [0.0, 1.0]$ (LTM boosting gain)
- **Project operationalisation equations (awaiting approval):**
  $$q_t = \begin{cases} q_0 + \beta s_t (1 - q_0), & \text{if } z_t = \text{LTM} \\ q_0, & \text{if } z_t = \text{new} \end{cases}$$
  $$P_{\text{mem},t} = w_t \cdot q_t$$
- **Predicted effects of manipulations:**
  - Increasing $s_t$ improves $z_t = \text{LTM}$ accuracy, with **zero effect** on $z_t = \text{new}$ accuracy (no spillover).
  - Increasing $N_t > K$ degrades **both** $z_t = \text{LTM}$ and $z_t = \text{new}$ items proportionally via $w_t$.
  - Varying $c_t$ has **no effect**.
- **Identifiable vs. non-identifiable parameters:**
  - If only $z_t = \text{LTM}$ and a single $s_t$ are tested at $N_t \le K$, $q_0$ and $\beta$ are non-identifiable (they combine into one fidelity value). Including both $z_t = \text{LTM}$ and $z_t = \text{new}$ trials separates $q_0$ from $\beta$; varying $N_t > K$ identifies $K$.
- **Falsifiable differences from Chunking & Offloading:** Predicts no spillover benefit to $z_t = \text{new}$ items when $N_{t,\text{LTM}}$ increases at fixed $N_t > K$.

---

## 4. Model 2 — Chunking (`ChunkingModel`)

- **Theoretical sources:** Thalmann, Souza, & Oberauer (2019); Nassar, Helmers, & Frank (2018); Ngiam, Brissenden, & Awh (2019).
- **Core assumption:** Pre-learned multi-element LTM associations compress $c_t$ elements into fewer active WM pointers, **reducing effective WM load** and freeing capacity for concurrent novel items, while chunk pointers remain subject to WM capacity $K$.
- **Scope:** Requires multi-element chunk structure ($c_t \ge 2$) for compression; when $c_t = 1$, no compression occurs. *(Note: Nassar et al., 2018 also describe a precision-vs.-capacity trade-off in continuous feature space; in v1 discrete $m$-AFC accuracy, we test whether LTM chunk support boosts chunk retrieval while compressing load, and explicitly document the no-precision-loss simplification for v1.)*
- **Latent variables:**
  - Effective WM load:
    $$N_{\text{eff},t} = \max\!\left(1,\; N_{t,\text{new}} + N_{t,\text{LTM}}\left(1 - \gamma s_t \left(1 - \frac{1}{c_t}\right)\right)\right)$$
  - Slot maintenance probability:
    $$w_t = \min\!\left(1, \frac{K}{N_{\text{eff},t}}\right)$$
- **Parameters & bounds:**
  - $K \in [1.0, 8.0]$ (WM capacity)
  - $q_0 \in [0.05, 0.99]$ (baseline fidelity)
  - $\gamma \in [0.0, 1.0]$ (chunk compression / LTM chunk-retrieval factor)
- **Project operationalisation equations (awaiting approval):**
  $$q_t = \begin{cases} q_0 + \gamma s_t (1 - q_0), & \text{if } z_t = \text{LTM} \\ q_0, & \text{if } z_t = \text{new} \end{cases}$$
  $$P_{\text{mem},t} = w_t \cdot q_t$$
- **Predicted effects of manipulations:**
  - When $c_t \ge 2$ and $N_t > K$, increasing $N_{t,\text{LTM}}$ lowers $N_{\text{eff},t}$, producing **positive spillover** to $z_t = \text{new}$ items.
  - Because chunk pointers still reside in WM ($w_t$), $z_t = \text{LTM}$ accuracy **still degrades** once $N_{\text{eff},t} > K$.
  - When $c_t = 1$, Chunking reduces mathematically to Boosting ($N_{\text{eff},t} = N_t$).
- **Identifiable vs. non-identifiable parameters:**
  - Without trials where $c_t \ge 2$ and $N_t > K$, $\gamma$ reflects only LTM-item enhancement (conflating Chunking with Boosting). Varying $c_t$ and $N_t > K$ with novel probes identifies $K$, $q_0$, and $\gamma$.
- **Falsifiable differences from Boosting & Offloading:**
  - Differs from **Boosting** via spillover to novel items when $c_t \ge 2$ and $N_t > K$.
  - Differs from **Offloading** in two ways: (1) compression depends on chunk size $c_t$, and (2) LTM items remain bounded by WM capacity $w_t$ under heavy overload ($N_{\text{eff},t} > K$).

---

## 5. Model 3 — Offloading (`OffloadingModel`)

- **Theoretical sources:** Bartsch & Shepherdson (2023); Yılmaz, Ataseven, Kruijne, Akyürek, & Günseli (2026).
- **Core assumption:** LTM-supported items can be offloaded into a passive, LTM-accessible state, **bypassing active WM storage completely** (requiring $0$ active WM slots for offloaded items) and freeing capacity $K$ for remaining active items.
- **Scope:** Applicable regardless of multi-item chunk size $c_t$ (single studied items or bindings can be offloaded).
- **Latent variables:**
  - Active WM load (non-offloaded items):
    $$N_{\text{active},t} = N_{t,\text{new}} + (1 - \omega s_t) N_{t,\text{LTM}}$$
  - Slot maintenance probability for items remaining in active WM:
    $$w_t = \min\!\left(1, \frac{K}{\max(1, N_{\text{active},t})}\right)$$
- **Parameters & bounds:**
  - $K \in [1.0, 8.0]$ (WM capacity)
  - $q_0 \in [0.05, 0.99]$ (baseline fidelity)
  - $\omega \in [0.0, 1.0]$ (offloading & LTM-retrieval probability)
- **Project operationalisation equations (awaiting approval):**
  - If $z_t = \text{new}$, the item must be maintained in active WM:
    $$P_{\text{mem},t} = w_t \cdot q_0$$
  - If $z_t = \text{LTM}$, with probability $\omega s_t$ it is successfully offloaded/retrieved from LTM (bypassing WM capacity $w_t$), and with probability $(1 - \omega s_t)$ it relies on active WM:
    $$P_{\text{mem},t} = \omega s_t + (1 - \omega s_t) \cdot w_t \cdot q_0$$
- **Predicted effects of manipulations:**
  - Increasing $N_{t,\text{LTM}}$ produces **strong spillover** to $z_t = \text{new}$ items **even when $c_t = 1$**.
  - Offloaded LTM items are **buffered against WM overload** ($N_t \gg K$), showing flatter set-size slopes on $z_t = \text{LTM}$ trials than Boosting or Chunking.
  - Varying $c_t$ has **no effect**.
- **Identifiable vs. non-identifiable parameters:**
  - If $N_t \le K$ and $z_t = \text{new}$ is omitted, $\omega$ and $q_0$ trade off identically to Boosting. High-load mixed trials ($N_t > K$, both $z_t = \text{LTM}$ and $z_t = \text{new}$) are required to separate $\omega$ from $K$ and $q_0$.
- **Falsifiable differences from Boosting & Chunking:**
  - Differs from **Boosting** via strong capacity spillover to $z_t = \text{new}$ items and load-buffered $z_t = \text{LTM}$ accuracy at $N_t > K$.
  - Differs from **Chunking** by acting even when $c_t = 1$ and buffering $z_t = \text{LTM}$ accuracy when $N_{\text{eff},t} > K$.

---

## 6. Known Overlap & Distinguishability Risks (To Test in Milestones 4–5)

| Condition | Expected Model Behaviour | Risk of Inconclusive Recovery |
|---|---|---|
| Low set size ($N_t \le K$) | $w_t = 1$ in all three models; all three reduce to $q_{\text{LTM}} > q_{\text{new}}$. | **High overlap** — accuracy alone cannot separate Boosting, Chunking, and Offloading at $N_t \le K$. |
| Single-item studied ($c_t = 1$), $N_t > K$ | Chunking collapses to Boosting; Offloading separates via novel-item spillover and flatter LTM slope. | Boosting vs. Chunking are **mathematically indistinguishable** when $c_t = 1$. |
| Multi-item chunks ($c_t \ge 2$), moderate overload ($K < N_t \le c_t K$) | Both Chunking and Offloading show novel-item spillover and improved LTM accuracy. | Moderate confusion between Chunking and Offloading unless high-load ($N_{\text{eff},t} > K$) or $c_t$ manipulations are included. |

---

## 7. Review Questions for Researcher Approval

Before implementing these equations in Milestone 2:
1. Do you approve this **3-parameter-per-model $m$-AFC formulation** for `BoostingModel`, `ChunkingModel`, and `OffloadingModel`?
2. Notice in `ChunkingModel` that chunked items use $q_t = q_0 + \gamma s_t(1 - q_0)$ (no precision loss). Should v1 keep that simple 3-parameter form, or do you want a variant where chunking imposes a compression penalty (at the risk of lower LTM-item accuracy than Boosting)?
3. Are the parameter bounds ($K \in [1, 8]$, $q_0 \in [0.05, 0.99]$, $\beta, \gamma, \omega \in [0, 1]$) appropriate for your planned simulations?
