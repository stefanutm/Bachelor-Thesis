# Research context and lab data sources

This document records the parts of the earlier [Sanctuary thesis-infrastructure inventory](https://github.com/stefanutm/sanctuary/commit/e4a5cd4f722fec9601d12b7346a1f455111ab533) that help explain the dataset project. It is a sanitized summary, not a copy of the infrastructure configuration.

## Research scope

The thesis studies the impact of intelligent technologies on digital security. This repository supports the empirical data and evaluation workflow: create reproducible synthetic records, normalize them to a common schema, prepare model features, validate the dataset, and estimate illustrative economic impact.

The lab inventory describes these relevant telemetry domains:

| Lab source | Useful event family here | Integration status |
| --- | --- | --- |
| Wazuh | security alerts and endpoint events | No live collector; synthetic envelope only |
| Suricata | IDS alerts and network flow summaries | Synthetic generator only |
| OPNsense | firewall decisions and connection metadata | Synthetic generator only |
| Windows / Active Directory | authentication and endpoint telemetry | Synthetic generator only |

This mapping is a target for future read-only adapters. No collector or live integration is implemented in this package today. The generators do not connect to lab services.

## Data provenance rules

- Keep synthetic, lab-collected, and public data in separate provenance groups.
- Store source, schema version, generation seed, scenario ID, and file hashes with each dataset release.
- Pseudonymize user and host identifiers before any future lab export; exclude credentials, raw personal data, and secrets.
- Keep scenario labels and source metadata out of model predictors, and split by scenario before fitting preprocessing parameters.
- Treat real incident indicators as a separately governed external dataset. Do not mix them into synthetic examples or publish them as thesis samples without a documented legal and privacy review.

## What was deliberately not copied

The source repository also contains environment-specific Terraform and Ansible, CTF material, and third-party incident investigations with real evidence and indicators. Those files do not implement this repository's dataset pipeline. Copying them would add unrelated operational details or contaminate synthetic data with case-specific observations. The concise source mapping above preserves the research context without importing those artifacts.
