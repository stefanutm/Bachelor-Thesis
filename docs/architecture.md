# Architecture

The repository is a small research pipeline for generating and checking synthetic cybersecurity and economic-impact datasets. Modules are grouped by their responsibility so experiments can use the pieces independently.

```text
CLI → generators → processing → validation → ML preparation → reporting/export
                      ↘ economics generators and metrics ↗
```

## Package responsibilities

- `thesis_ml.generators`: seeded event generators for network flows, authentication, endpoint telemetry, IDS alerts, and firewall decisions.
- `thesis_ml.economics`: synthetic financial impact, security budget, business continuity, and transaction events, plus incident cost, ALE, and ROSI formulas.
- `thesis_ml.processing`: label sampling, basic cleaning, and deterministic merging of event sources.
- `thesis_ml.validation`: common schema and timestamp checks, duplicate IDs, finite numeric values, feature-leakage checks, and scenario-grouped splitting.
- `thesis_ml.ml`: feature flattening, train-fitted categorical encoding, missing numeric value imputation, and train-fitted normalization.
- `thesis_ml.reporting`: summary statistics, optional class-distribution chart, CSV/JSON/optional Parquet export, and SHA-256 manifest generation.
- `thesis_ml.cli`: command-line orchestration; `python -m thesis_ml` is the supported entry point.

## Event flow

Generators return the shared event envelope. The CLI assigns one seeded RNG across selected sources, merges and sorts events, validates the combined output, then exports the dataset, report, and manifest. The same seed, source list, row count, start time, and software version produce the same event records. File hashes cover exported data and report files; the manifest does not hash itself.

For evaluation, split by `scenario_id` before fitting encoders, imputers, or normalization parameters. Apply the train-fitted parameters to the held-out partition. Keep identifiers, labels, timestamps, and scenario IDs out of model predictors.

## Scope

The synthetic generators do not connect to Wazuh, Suricata, OPNsense, Windows, or Linux systems. They emit abstract, fictional records. Model training, lab adapters, external threat-intelligence clients, and optical side-channel tooling are not part of this package yet.
