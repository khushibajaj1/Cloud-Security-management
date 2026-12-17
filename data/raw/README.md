# Synthetic data (generated)

These three files are created by `python run_all.py` (script: `src/generate_data.py`) with a fixed random seed, so you get identical files on every run.

| File | Rows | Contents |
|---|---|---|
| `accounts.csv` | 24 | Cloud accounts across AWS, Azure and GCP (environment, owning team) |
| `rules.csv` | 28 | Misconfiguration types (severity, category, indicative ISO 27001:2022 Annex A control) |
| `findings.csv` | 1,520 | Individual findings: account, rule, resource, dates, status, owner, exposure flags |

The data is **synthetic**: no real organisation, account or resource is involved.
