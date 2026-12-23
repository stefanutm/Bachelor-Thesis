# Bachelor Thesis Dataset Generator

Reproducible synthetic datasets for cybersecurity ML experiments and the economic impact of security incidents. The project creates fictional records only; it does not generate packets, contact systems, or perform security actions.

## Quick start

Requires Python 3.10+ and the standard library.

```bash
python -m thesis_ml --output datasets/synthetic --rows 500 --seed 42
```

The command writes `events.csv`, `manifest.json`, and `report.json`. Optional Parquet output requires `pip install -e ".[parquet]"`; charts require `pip install -e ".[reports]"`.

## What's included

- Seeded generators for network flows, authentication, endpoint telemetry, IDS alerts, firewall decisions, incident costs, security budgets, business continuity, and fictional transactions.
- A shared event envelope (`event_id`, UTC `timestamp`, `source`, `event_type`, `severity`, `features`, `label`, `scenario_id`).
- Feature extraction that excludes identifiers, labels, and scenario metadata from model inputs.
- Dataset validation, deterministic train/test splitting by scenario, CSV/JSON/optional Parquet export, SHA-256 manifest, and a summary report.
- Explicitly illustrative economic calculations for incident cost, ALE, and ROSI.
- An experimental from-scratch TinyCyber language model and an Actions workflow that exports a quantized GGUF artifact.

## Reproducibility and methodology

Pass the same seed, row count, and configuration to reproduce the same generated records and file hashes. Synthetic labels are assigned from the scenario template at generation time, not inferred from model features. Scenario identifiers are retained for grouped splitting and must not be used as predictors. Do not mix synthetic, lab-collected, and public data without retaining provenance.

The generator uses bounded, fictional IPv4 ranges and pseudonymous account IDs. Malicious-simulated records describe abstract scenarios and indicators; they do not contain payloads or operational instructions. Economics parameters are assumptions for experiments, not observed market statistics or financial advice.

## Package layout

```text
thesis_ml/
  generators/       synthetic network, authentication, endpoint, IDS, firewall
  processing/       cleaning, labels, and source merging
  ml/               feature extraction, category encoding, normalization
  validation/       schema quality, leakage, and scenario splitting
  economics/        economic generators and incident/ALE/ROSI formulas
  reporting/        statistics, charts, and CSV/JSON/Parquet export
  cli.py            reproducible end-to-end command
configs/dataset_config.json
docs/architecture.md
docs/research_context.md
docs/tinycyber_model.md
```

Each directory owns one research concern. The current package provides dataset generation and preparation; trained ML models and lab product adapters are planned extensions and are not represented by placeholder modules.

## Schema and leakage rules

`features` is a flat mapping of generated predictors. `event_id`, `timestamp`, `source`, `event_type`, `severity`, `label`, and `scenario_id` are metadata and are not model inputs by default. The economic generators also emit named numeric features in `features`; all currency amounts use EUR. Validation checks required fields, unique IDs, valid labels, finite numeric values, duplicate rows, and class distribution.

This is a research scaffold. Validate the assumptions and label definitions against the thesis methodology before drawing conclusions. A synthetic benchmark does not establish performance on real SOC, AD, Wazuh, OPNsense, or Suricata data.

## TinyCyber GGUF prototype

The model starts from random weights and trains on synthetic event text only. Its build runs on GitHub Actions because the local workstation's current Python runtime is 32-bit. See [the model notes](docs/tinycyber_model.md). The `.gguf` binary is a temporary workflow artifact, not source-controlled data, and the model is not suitable for operational triage.

## License

See repository license information. No external dataset is bundled.
