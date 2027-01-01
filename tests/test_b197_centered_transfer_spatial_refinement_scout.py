from __future__ import annotations

import json
from pathlib import Path

import pytest
from pydantic import TypeAdapter, ValidationError

from ns_persistence.experiments import centered_transfer_spatial_refinement_scout as b197

type JsonObject = dict[str, object]

JSON_OBJECT_ADAPTER: TypeAdapter[JsonObject] = TypeAdapter(JsonObject)
ROOT = Path(__file__).resolve().parents[1]
PILOT = ROOT / "research/runs/b197-centered-transfer-spatial-refinement-scout/b197-pilot.json"


def _short_config() -> b197.B197PilotConfig:
    return b197.B197PilotConfig(horizon=1.0e-5)


def test_b197_rejects_nonpacket_normalization_and_mismatched_steps() -> None:
    with pytest.raises(ValueError, match=r"lambda-1\.5"):
        b197.B197PilotConfig(localization=1.0)
    with pytest.raises(ValueError, match="unit-viscosity"):
        b197.B197PilotConfig(viscosity=0.5)
    with pytest.raises(ValueError, match="matched N48-fine"):
        b197.B197PilotConfig(n48_fine_step_size=1.25e-6)
    with pytest.raises(ValueError, match="two-to-one"):
        b197.B197PilotConfig(n64_fine_step_size=1.0e-6)
    with pytest.raises(ValueError, match="5-percent"):
        b197.B197PilotConfig(spatial_relative_tolerance=0.1)
    with pytest.raises(ValueError, match="1-percent"):
        b197.B197PilotConfig(edge_enstrophy_fraction_tolerance=0.02)


def test_short_ladder_reconstructs_n64_cfl_temporal_and_edge_evidence() -> None:
    report = b197.run_b197_pilot(_short_config())

    assert report.n48_fine.integration.step_count == 4
    assert report.n64_coarse.integration.step_count == 4
    assert report.n64_fine.integration.step_count == 8
    assert report.n48_fine.edge_band_axis_minimum == 14
    assert report.n64_coarse.edge_band_axis_minimum == 20
    assert report.n64_fine.edge_band_axis_minimum == 20
    assert report.cfl_gate.n64_coarse_safe
    assert report.cfl_gate.n64_fine_safe
    assert report.n64_temporal_comparison.identity_residual_reduces
    assert report.truth.numerical_reconnaissance_only
    assert report.truth.spatial_convergence_proved is False
    assert report.n64_fine.integration.maximum_audit.strict_mask_error == 0.0


def test_pinned_b196_provenance_rejects_a_mutated_baseline(tmp_path: Path) -> None:
    provenance = b197._load_b196_provenance()
    mutated_pilot = tmp_path / "b196-pilot.json"
    mutated_pilot.write_bytes(b197.B196_PILOT_PATH.read_bytes() + b" ")

    with pytest.raises(ValueError, match="B196 pilot digest drifted"):
        b197.verify_b196_provenance(provenance, mutated_pilot)


@pytest.mark.parametrize(
    ("mutation", "message"),
    [
        ("cumulative", "cumulative trapezoidal"),
        ("log_change", "exact log-x"),
        ("residual", "trapezoidal identity residual"),
        ("spatial_gate", "overall spatial gate"),
    ],
)
def test_b197_rejects_cumulative_and_cross_resolution_evidence_mutations(
    mutation: str, message: str
) -> None:
    report = b197.run_b197_pilot(_short_config())
    payload = JSON_OBJECT_ADAPTER.validate_json(report.model_dump_json())
    if mutation == "cumulative":
        n64_fine = payload["n64_fine"]
        assert isinstance(n64_fine, dict)
        integration = n64_fine["integration"]
        assert isinstance(integration, dict)
        samples = integration["samples"]
        assert isinstance(samples, list)
        sample = samples[1]
        assert isinstance(sample, dict)
        sample["trapezoidal_excess_integral"] = 0.0
    elif mutation == "log_change":
        n64_fine = payload["n64_fine"]
        assert isinstance(n64_fine, dict)
        integration = n64_fine["integration"]
        assert isinstance(integration, dict)
        integration["exact_log_x_change"] = 0.0
    elif mutation == "residual":
        n64_fine = payload["n64_fine"]
        assert isinstance(n64_fine, dict)
        integration = n64_fine["integration"]
        assert isinstance(integration, dict)
        integration["trapezoidal_identity_residual"] = 0.0
    else:
        assert mutation == "spatial_gate"
        spatial_gate = payload["spatial_gate"]
        assert isinstance(spatial_gate, dict)
        spatial_gate["spatial_gate_passed"] = not spatial_gate["spatial_gate_passed"]

    with pytest.raises(ValidationError, match=message):
        b197.B197PilotReport.model_validate_json(
            JSON_OBJECT_ADAPTER.dump_json(payload), strict=True
        )


def test_checked_in_default_pilot_replays_byte_for_byte() -> None:
    checked_in = b197.B197PilotReport.model_validate_json(PILOT.read_text(), strict=True)
    replay = b197.run_b197_pilot(checked_in.config)

    assert replay.model_dump_json(indent=2) + "\n" == PILOT.read_text()
    assert json.loads(PILOT.read_text())["truth"]["numerical_reconnaissance_only"] is True
