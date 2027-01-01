from __future__ import annotations

import json
from pathlib import Path

import pytest
from pydantic import TypeAdapter, ValidationError

from ns_persistence.experiments.centered_transfer_localization_scout import (
    B192PilotConfig,
    B192PilotReport,
    run_b192_pilot,
)

type JsonObject = dict[str, object]

JSON_OBJECT_ADAPTER: TypeAdapter[JsonObject] = TypeAdapter(JsonObject)
ROOT = Path(__file__).resolve().parents[1]
PILOT = ROOT / "research/runs/b192-centered-transfer-localization-scout/b192-pilot.json"


def _config(workers: int = 1) -> B192PilotConfig:
    return B192PilotConfig(grid_sizes=(12, 18, 24), localizations=(1.0, 1.5), workers=workers)


def test_b192_ladder_is_observational_and_directly_recomputed() -> None:
    report = run_b192_pilot(_config())

    assert report.truth.numerical_reconnaissance_only
    assert report.truth.flux_inequality_proved is False
    assert report.summary.gate == "converged_one_peak_R_flux>=2"
    assert report.image_tail_check.passed
    assert all(row.audit.strict_mask_error == 0.0 for row in report.rows)
    assert all(row.independent_recomputation_error == 0.0 for row in report.rows)


def test_b182_normalization_rejects_viscosity_and_side_length_drift() -> None:
    with pytest.raises(ValueError, match="unit-viscosity"):
        B192PilotConfig(viscosity=0.5)
    with pytest.raises(ValueError, match="side-length-2pi"):
        B192PilotConfig(side_length=2.0 * 3.0)


def test_serial_and_parallel_replay_are_identical() -> None:
    serial = run_b192_pilot(_config(workers=1))
    parallel = run_b192_pilot(_config(workers=2))

    serial_payload = serial.model_dump()
    parallel_payload = parallel.model_dump()
    parallel_payload["config"]["workers"] = 1
    assert serial_payload == parallel_payload


def test_report_rejects_stale_or_inconsistent_diagnostics() -> None:
    payload = JSON_OBJECT_ADAPTER.validate_json(run_b192_pilot(_config()).model_dump_json())
    rows = payload["rows"]
    assert isinstance(rows, list)
    first = rows[0]
    assert isinstance(first, dict)
    diagnostics = first["diagnostics"]
    assert isinstance(diagnostics, dict)
    diagnostics["r_flux"] = 0.0
    with pytest.raises(ValidationError, match="centered flux ratio drifted"):
        B192PilotReport.model_validate_json(JSON_OBJECT_ADAPTER.dump_json(payload), strict=True)

    payload = JSON_OBJECT_ADAPTER.validate_json(run_b192_pilot(_config()).model_dump_json())
    image_tail = payload["image_tail_check"]
    assert isinstance(image_tail, dict)
    image_tail["passed"] = False
    with pytest.raises(ValidationError, match="image-tail check flag drifted"):
        B192PilotReport.model_validate_json(JSON_OBJECT_ADAPTER.dump_json(payload), strict=True)


def test_checked_in_pilot_replays_byte_for_byte() -> None:
    checked_in = B192PilotReport.model_validate_json(PILOT.read_text(), strict=True)
    replay = run_b192_pilot(checked_in.config)

    assert replay.model_dump_json(indent=2) + "\n" == PILOT.read_text()
    assert json.loads(PILOT.read_text())["truth"]["numerical_reconnaissance_only"] is True
