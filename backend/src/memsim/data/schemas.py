"""Validated trial-dataset schemas, provenance metadata, and empirical audit gating."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any

import numpy as np
import pandas as pd

from memsim.models import validate_observed_responses, validate_trials

_VALID_SOURCE_TYPES = frozenset({"synthetic", "empirical"})
_VALID_AUDIT_STATUSES = frozenset({"synthetic_generated", "approved_in_audit", "unverified"})
_FORBIDDEN_PII_COLUMNS = frozenset(
    {"name", "full_name", "email", "phone", "address", "dob", "birth_date", "ssn"}
)

REQUIRED_TRIAL_COLUMNS = (
    "set_size",
    "n_ltm",
    "ltm_strength",
    "chunk_size",
    "probe_type",
    "n_alternatives",
)


@dataclass(frozen=True)
class DatasetProvenance:
    """Provenance and audit-gate record for a trial-level behavioural dataset."""

    dataset_id: str
    source_type: str
    citation: str
    licence: str
    audit_status: str
    notes: str = ""
    seed: int | None = None

    def __post_init__(self) -> None:
        self.validate()

    def validate(self) -> None:
        """Validate provenance fields and enforce the empirical audit gate."""
        if not self.dataset_id.strip():
            raise ValueError("dataset_id must be a non-empty string.")
        if self.source_type not in _VALID_SOURCE_TYPES:
            raise ValueError(
                f"source_type must be 'synthetic' or 'empirical', got {self.source_type!r}."
            )
        if self.audit_status not in _VALID_AUDIT_STATUSES:
            raise ValueError(
                f"audit_status must be one of {sorted(_VALID_AUDIT_STATUSES)}, got {self.audit_status!r}."
            )
        if not self.citation.strip():
            raise ValueError("citation must be provided (use 'MemSim synthetic' for simulated data).")
        if not self.licence.strip():
            raise ValueError("licence must be provided.")
        if self.source_type == "empirical" and self.audit_status != "approved_in_audit":
            raise ValueError(
                "Empirical datasets are gated: audit_status must be 'approved_in_audit' "
                "after verifying task/LTM suitability in docs/dataset_audit.md."
            )
        if self.source_type == "synthetic" and self.audit_status != "synthetic_generated":
            raise ValueError(
                "Synthetic datasets must carry audit_status='synthetic_generated'."
            )

    def to_dict(self) -> dict[str, Any]:
        """Serialize provenance metadata to a JSON-friendly dictionary."""
        return asdict(self)

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> DatasetProvenance:
        """Construct and validate DatasetProvenance from a dictionary."""
        required = {"dataset_id", "source_type", "citation", "licence", "audit_status"}
        missing = sorted(required - set(raw.keys()))
        if missing:
            raise ValueError(f"Provenance metadata missing required fields: {missing}.")
        return cls(
            dataset_id=str(raw["dataset_id"]),
            source_type=str(raw["source_type"]),
            citation=str(raw["citation"]),
            licence=str(raw["licence"]),
            audit_status=str(raw["audit_status"]),
            notes=str(raw.get("notes", "")),
            seed=None if raw.get("seed") is None else int(raw["seed"]),
        )


@dataclass(frozen=True)
class TrialDataset:
    """Validated trial-level behavioural dataset paired with provenance."""

    trials: pd.DataFrame
    observed: np.ndarray | None
    provenance: DatasetProvenance

    @property
    def is_synthetic(self) -> bool:
        """Return True when the dataset is synthetic."""
        return self.provenance.source_type == "synthetic"


def check_no_pii_columns(df: pd.DataFrame) -> None:
    """Reject DataFrames containing obvious personally identifiable columns."""
    lowered = {str(col).strip().lower(): col for col in df.columns}
    hits = sorted(set(lowered.keys()) & _FORBIDDEN_PII_COLUMNS)
    if hits:
        raise ValueError(
            f"Dataset contains forbidden PII column(s): {hits}. Only de-identified data are permitted."
        )


def validate_trial_dataset_frame(
    df: pd.DataFrame,
    require_observed: bool = True,
) -> tuple[pd.DataFrame, np.ndarray | None]:
    """Validate a trial-level DataFrame against MemSim's m-AFC schema and privacy rules."""
    if not isinstance(df, pd.DataFrame):
        raise TypeError("df must be a pandas.DataFrame.")
    check_no_pii_columns(df)

    vt = validate_trials(df)
    clean_df = pd.DataFrame(
        {
            "set_size": vt.set_size.astype(np.int64),
            "n_ltm": vt.n_ltm.astype(np.int64),
            "n_new": vt.n_new.astype(np.int64),
            "ltm_strength": vt.ltm_strength.astype(np.float64),
            "chunk_size": vt.chunk_size.astype(np.int64),
            "probe_type": np.where(vt.is_ltm_probe, "ltm", "new"),
            "n_alternatives": vt.n_alternatives.astype(np.int64),
        }
    )
    if "subject_id" in df.columns:
        clean_df.insert(0, "subject_id", df["subject_id"].astype(str).to_numpy())

    observed_arr: np.ndarray | None = None
    if "observed" in df.columns:
        observed_arr = validate_observed_responses(df["observed"], expected_length=vt.n_trials)
        clean_df["observed"] = observed_arr
    elif require_observed:
        raise ValueError("Dataset DataFrame missing required 'observed' accuracy column.")

    return clean_df, observed_arr
