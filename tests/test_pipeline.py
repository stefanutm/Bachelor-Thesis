from datetime import datetime, timezone
import csv
import json
import random

import pytest

from thesis_ml.dataset import export, merge
from thesis_ml.economics.metrics import ale, incident_cost, rosi
from thesis_ml.economics import generators as economics
from thesis_ml.generators import (
    auth_generator,
    firewall_generator,
    ids_generator,
    network_generator,
    system_generator,
)
from thesis_ml.preprocessing.feature_engineering import apply_one_hot, model_rows, numeric_encoding
from thesis_ml.preprocessing.normalization import (
    apply_standardizer,
    fit_standardizer,
    impute_numeric,
)
from thesis_ml.validation.dataset_validator import split_by_scenario, validate


START = datetime(2025, 1, 1, tzinfo=timezone.utc)
GENERATORS = [
    network_generator.generate,
    auth_generator.generate,
    system_generator.generate,
    ids_generator.generate,
    firewall_generator.generate,
    economics.financial_impact,
    economics.security_budget,
    economics.business_continuity,
    economics.transactions,
]


@pytest.mark.parametrize("generator", GENERATORS)
def test_generators_are_reproducible_and_match_schema(generator):
    first = generator(12, random.Random(17), START)
    second = generator(12, random.Random(17), START)

    assert first == second
    assert len(first) == 12
    assert validate(first)["valid"]


def test_generator_merge_and_scenario_split_keep_groups_intact():
    parts = [generator(12, random.Random(index), START) for index, generator in enumerate(GENERATORS)]
    events = merge(*parts)
    train, test = split_by_scenario(events, test_fraction=0.25, seed=3)

    assert set(row["scenario_id"] for row in train).isdisjoint(
        set(row["scenario_id"] for row in test)
    )
    assert len(train) + len(test) == len(events)


def test_validator_detects_duplicate_ids_and_leaking_features():
    event = {
        "event_id": "same-id", "timestamp": "2025-01-01T00:00:00Z",
        "source": "test", "event_type": "test", "severity": "low",
        "features": {"event_id": "leak"}, "label": "benign", "scenario_id": "s-1",
    }
    result = validate([event, dict(event)])

    assert not result["valid"]
    assert result["duplicate_event_ids"] == 1
    assert any("leakage" in issue for issue in result["issues"])


def test_model_features_exclude_event_envelope_and_one_hot_is_stable():
    events = [{
        "event_id": "e1", "timestamp": "t", "source": "s", "event_type": "network",
        "severity": "low", "scenario_id": "scenario-a", "label": "benign",
        "features": {"protocol": "TCP", "bytes": 20},
    }]
    rows = model_rows(events)
    encoded, category_map = numeric_encoding(rows)
    unseen = apply_one_hot([{"protocol": "SCTP", "bytes": 10}], category_map)

    assert set(rows[0]) == {"protocol", "bytes", "label"}
    assert encoded[0]["protocol__TCP"] == 1
    assert encoded[0]["bytes"] == 20
    assert all(value == 0 for key, value in unseen[0].items() if key.startswith("protocol__"))


def test_preprocessing_fits_statistics_on_training_rows_only():
    train = [{"value": 1.0}, {"value": 3.0}]
    params = fit_standardizer(train)
    transformed_test = apply_standardizer([{"value": 100.0}], params)
    imputed, fills = impute_numeric([{"value": 2.0}, {"value": None}])

    assert params["value"]["mean"] == 2.0
    assert transformed_test[0]["value"] == 98.0
    assert fills["value"] == 2.0
    assert imputed[1]["value"] == 2.0


def test_economic_formulas():
    assert incident_cost(10, 20, 30, 40) == 100
    assert ale(1000, 2) == 2000
    assert rosi(10000, 4000, 2000) == 200
    with pytest.raises(ValueError):
        rosi(100, 50, 0)


def test_export_writes_dataset_report_and_hash_manifest(tmp_path):
    events = network_generator.generate(5, random.Random(9), START)
    manifest = export(events, tmp_path, formats=("csv", "json"), seed=9)

    assert len(list(csv.DictReader((tmp_path / "events.csv").open(encoding="utf-8-sig")))) == 5
    assert len(json.loads((tmp_path / "events.json").read_text(encoding="utf-8"))) == 5
    assert (tmp_path / "report.json").exists()
    assert manifest["files"]["events.csv"]["sha256"]
    assert json.loads((tmp_path / "manifest.json").read_text(encoding="utf-8"))["seed"] == 9
