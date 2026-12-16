# MemSim Data Directory

Do **not** commit restricted, sensitive, or large raw datasets to Git.

1. Any candidate public dataset (e.g., OpenNeuro `ds006979` or `ds008037`) must first be audited and approved in `docs/dataset_audit.md`.
2. Keep raw downloaded files unchanged under `backend/data/raw/` (git-ignored).
3. Store derived/preprocessed outputs under `backend/data/processed/` (git-ignored) alongside reproducible preprocessing configurations.
4. Document dataset source, licence, citation, and retrieval instructions here once approved.
