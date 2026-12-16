"""Dataset schema validation and gated loading utilities."""

from __future__ import annotations

from .loaders import (
    default_metadata_path,
    load_simulation_as_dataset,
    load_trial_dataset_csv,
    save_trial_dataset,
)
from .schemas import (
    REQUIRED_TRIAL_COLUMNS,
    DatasetProvenance,
    TrialDataset,
    check_no_pii_columns,
    validate_trial_dataset_frame,
)

__all__ = [
    "DatasetProvenance",
    "REQUIRED_TRIAL_COLUMNS",
    "TrialDataset",
    "check_no_pii_columns",
    "default_metadata_path",
    "load_simulation_as_dataset",
    "load_trial_dataset_csv",
    "save_trial_dataset",
    "validate_trial_dataset_frame",
]
