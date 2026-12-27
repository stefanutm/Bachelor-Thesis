# TinyCyber Research Pipeline

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.6%2B-EE4C2C?logo=pytorch&logoColor=white)](https://pytorch.org/)
[![License](https://img.shields.io/badge/License-TBD-lightgrey.svg)]()

A reproducible research codebase for generating, validating, processing, and exporting synthetic cybersecurity and economic-impact datasets, with an experimental from-scratch language model named **TinyCyber**.

The repository supports empirical experiments for the research project *“Impactul tehnologiilor inteligente asupra securității digitale”*. It is designed to make synthetic data generation traceable and repeatable, and to keep dataset preparation separate from model evaluation.

> **Research prototype:** All generated events are fictional and synthetic. TinyCyber is an educational experiment trained on a narrow synthetic corpus. It is not a production cybersecurity product and must not be used for incident response or operational security decisions.

## Project overview

The codebase contains two closely related parts:

1. **Dataset pipeline** — seeded generators for synthetic network, authentication, endpoint, IDS, firewall, transaction, security-budget, business-continuity, and financial-impact events.
2. **TinyCyber** — an experimental causal language model initialized with random weights, paired with a tokenizer trained from scratch and a reproducible synthetic corpus.

The model is not a fine-tune of an existing foundation model. The repository includes configuration and training scripts; model weights are produced as build artifacts rather than committed to Git.

## Features

### Synthetic dataset generation

- Reproducible generation using a configurable random seed.
- Shared event structure across multiple synthetic telemetry sources.
- Configurable row count, start timestamp, source selection, and export formats.
- Deterministic merging and chronological ordering of generated events.
- Dataset validation before export.
- CSV and JSON output, with optional Parquet support.
- Dataset reports and SHA-256 manifests for provenance and integrity.

### Research data domains

| Domain | Synthetic records |
| --- | --- |
| Network | Network-flow summaries and connection events |
| Authentication | Authentication activity |
| Endpoint | Endpoint telemetry |
| Detection | IDS alerts |
| Firewall | Firewall decisions and connection metadata |
| Economics | Financial impact, security budgets, business continuity, and transaction events |

### Dataset quality and ML preparation

The package includes validation and preparation utilities intended to support controlled experiments:

- Schema and timestamp checks.
- Duplicate event identifier checks.
- Finite numeric-value checks.
- Feature-leakage checks.
- Scenario-grouped data splitting.
- Feature flattening and categorical encoding.
- Numeric-value imputation and normalization fitted on training data.

For evaluation, split by `scenario_id` before fitting preprocessing steps. Keep identifiers, labels, timestamps, and scenario metadata out of model predictors.

### TinyCyber model experiment

The repository includes an experimental, decoder-only causal language model:

| Property | Configuration |
| --- | --- |
| Model name | TinyCyber-120M |
| Initialization | Random weights; trained from scratch |
| Tokenizer | Byte-level BPE, trained from scratch |
| Vocabulary size | 2,048 |
| Context length | 128 tokens |
| Hidden size | 896 |
| Transformer layers | 12 |
| Attention heads | 14 |
| Intermediate size | 2,432 |
| Training seed | 42 |
| Training steps | 2,000 (configurable) |
| Training framework | PyTorch + Hugging Face Transformers |

The model configuration is stored in `configs/tinycyber_120m_model.json`. These are configured hyperparameters, not a guarantee of achieved model quality. The actual parameter count is recorded in `training_metadata.json` after training.

## Repository structure

```text
.
├── .github/
│   └── workflows/             # Automated model build workflow
├── bash/
│   ├── docker.sh
│   └── verify_instance.sh
├── configs/
│   ├── dataset_config.json    # Synthetic dataset generation settings
│   ├── tinycyber_model.json
│   ├── tinycyber_120m_model.json
│   └── tinycyber_label.gbnf
├── docs/
│   ├── architecture.md
│   ├── research_context.md
│   └── tinycyber_model.md
├── scripts/
│   ├── infer_tinycyber_dataset.py
│   └── train_tinycyber_from_scratch.py
├── thesis_ml/
│   ├── economics/
│   ├── generators/
│   ├── integrations/
│   ├── ml/
│   ├── processing/
│   ├── reporting/
│   └── validation/
├── tests/
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml
├── requirements.txt
└── requirements-llm.txt
```

## Getting started

### Requirements

- Python 3.10 or newer.
- pip and a virtual environment.
- Optional: NVIDIA GPU and a compatible PyTorch/CUDA installation for model training.
- Optional: `pyarrow` for Parquet export.
- Optional: `matplotlib` for report visualizations.

### 1. Clone the repository

```bash
git clone https://github.com/stefanutm/tinycber.git
cd tinycber
```

### 2. Create an environment

Linux / macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
```

Windows PowerShell:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
```

### 3. Install dependencies

For the dataset pipeline and its supporting tools:

```bash
pip install -e .
pip install -r requirements.txt
```

For the TinyCyber training and inference scripts:

```bash
pip install -r requirements-llm.txt
```

Install a PyTorch build compatible with your operating system and hardware. For NVIDIA GPUs, follow the current [official PyTorch installation selector](https://pytorch.org/get-started/locally/) to choose the appropriate CUDA build.

## Generate a synthetic dataset

The default configuration is `configs/dataset_config.json`.

Run the pipeline:

```bash
python -m thesis_ml
```

Or use the installed command:

```bash
thesis-dataset
```

By default, the pipeline generates approximately 500 events using seed `42`, across the configured event sources, and writes CSV and JSON exports to:

```text
datasets/synthetic/
```

### Customize generation

Generate 2,000 rows with a chosen seed:

```bash
python -m thesis_ml --rows 2000 --seed 123 --output datasets/experiment-01
```

Select particular sources:

```bash
python -m thesis_ml \
  --rows 1000 \
  --sources network auth endpoint ids firewall \
  --formats json csv \
  --output datasets/security-events
```

Use Parquet when the optional dependency is installed:

```bash
pip install pyarrow
python -m thesis_ml --formats parquet json
```

Available source names:

```text
network
auth
endpoint
ids
firewall
financial_impact
security_budget
business_continuity
transaction
```

The CLI validates the merged events before exporting them. It prints a JSON summary containing the output location, row count, label counts, and manifest information.

## Train TinyCyber

The training script reads the canonical JSON dataset export. If the selected dataset file does not exist, it generates and validates a synthetic dataset using the model configuration.

Example:

```bash
python scripts/train_tinycyber_from_scratch.py \
  --config configs/tinycyber_120m_model.json \
  --dataset datasets/synthetic/events.json \
  --output artifacts/tinycyber-120m
```

For a short smoke run, override the configured training steps:

```bash
python scripts/train_tinycyber_from_scratch.py \
  --config configs/tinycyber_120m_model.json \
  --max-steps 10 \
  --output artifacts/tinycyber-smoke
```

The output directory contains the Hugging Face model checkpoint, tokenizer files, and `training_metadata.json`. Metadata records information such as the random seed, dataset hash, training row count, label distribution, tokenizer vocabulary size, and training device.

Training from scratch can be computationally expensive. Start with a short smoke run and a small dataset before attempting the full configured run.

## Inference and dataset evaluation

The repository also provides a script to score a canonical JSON or CSV dataset using a converted GGUF model through `llama.cpp`.

Example:

```bash
python scripts/infer_tinycyber_dataset.py \
  --dataset datasets/synthetic/events.json \
  --model artifacts/TinyCyber-120M-Q4_K_M.gguf \
  --llama-cli llama.cpp/build/bin/llama-cli \
  --limit 25 \
  --output reports/tinycyber-predictions.json
```

On Windows, use the path to `llama-cli.exe`. The `--limit` option is useful for an initial smoke test; omit it to process the full dataset.

When reference labels are available, the evaluation report can include accuracy, macro-F1, per-class scores, and a confusion matrix. These metrics measure agreement with synthetic scenario labels only. They are not evidence of performance on real-world security telemetry.

See [docs/tinycyber_model.md](docs/tinycyber_model.md) for the model workflow, artifact notes, and evaluation caveats.

## Docker

A Dockerfile and Compose configuration are provided for a GPU-oriented JupyterLab environment.

Build and start the service:

```bash
docker compose up --build
```

The Compose configuration requests NVIDIA GPU access and exposes JupyterLab on port `8888`. It mounts local `data`, `models`, `experiments`, and `outputs` directories into the container.

Make sure Docker, the NVIDIA Container Toolkit, and a compatible host GPU driver are installed before using the GPU configuration. Configure authentication and network access appropriately before exposing JupyterLab beyond a trusted local environment.

## Testing

Run the test suite with:

```bash
pip install -r requirements-dev.txt
pytest
```

The repository also includes `pytest.ini` for test configuration.

## Reproducibility and data provenance

For repeatable experiments, record and preserve:

- Dataset generation seed and configuration.
- Selected generator sources and row count.
- Dataset schema/version and generation timestamp.
- Scenario identifiers and source metadata.
- SHA-256 hashes from the generated manifest.
- Model configuration, training seed, and training metadata.
- Train/test split strategy and preprocessing parameters.

Keep synthetic, lab-collected, and public datasets in separate provenance groups. Do not mix real incident evidence into synthetic samples without appropriate legal, privacy, and research review.

## Scope and limitations

- The event generators produce abstract fictional records; they do not collect telemetry from live Wazuh, Suricata, OPNsense, Windows, or Linux systems.
- No live lab collector or external threat-intelligence integration is currently implemented.
- TinyCyber is trained on a narrow synthetic corpus and may learn artifacts of the data-generation templates.
- The model is not a malware analyst, intrusion detector, incident-response assistant, or operational decision-maker.
- Synthetic evaluation metrics must not be presented as real-world detection performance.
- Generated economic values are illustrative research data, not financial advice or audited loss estimates.

## Documentation

- [Architecture](docs/architecture.md)
- [Research context and data provenance](docs/research_context.md)
- [TinyCyber model and evaluation workflow](docs/tinycyber_model.md)

## License

No license has been specified in this repository yet. Unless a license is added, standard copyright restrictions apply and reuse is not automatically granted.

## Author

**Ștefănuț M.**  
GitHub: [@stefanutm](https://github.com/stefanutm)

---

This repository is a research and educational project. Contributions, issue reports, and suggestions are welcome.
