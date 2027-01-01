from __future__ import annotations

import json
from pathlib import Path

import pytest
from pydantic import TypeAdapter, ValidationError

from ns_persistence.experiments import centered_transfer_n80_refinement_scout as b200

type JsonObject = dict[str, object]

JSON_OBJECT_ADAPTER: TypeAdapter[JsonObject] = TypeAdapter(JsonObject)
ROOT = Path(__file__).resolve().parents[1]
PILOT = ROOT / "research/runs/b200-centered-transfer-n80-refinement-scout/b200-pilot.json"


def _short_config() -> b200.B200PilotConfig:
    return b200.B200PilotConfig(horizon=1.0e-5)


def test_b200_rejects_nonpacket_normalization_and_mismatched_steps() -> None:
    with pytest.raises(ValueError, match="pinned B197 packet seed"):
        b200.B200PilotConfig(seed=200_000)
    with pytest.raises(ValueError, match=r"lambda-1\.5"):
        b200.B200PilotConfig(localization=1.0)
    with pytest.raises(ValueError, match="unit-viscosity"):
        b200.B200PilotConfig(viscosity=0.5)
    with pytest.raises(ValueError, match="matched N64-fine"):
        b200.B200PilotConfig(n64_fine_step_size=6.25e-7)
    with pytest.raises(ValueError, match="two-to-one"):
        b200.B200PilotConfig(n80_fine_step_size=5.0e-7)
    with pytest.raises(ValueError, match="5-percent"):
        b200.B200PilotConfig(spatial_relative_tolerance=0.1)
    with pytest.raises(ValueError, match="1-percent"):
        b200.B200PilotConfig(edge_enstrophy_fraction_tolerance=0.02)


def test_short_ladder_reconstructs_n80_cfl_temporal_and_edge_evidence() -> None:
    report = b200.run_b200_pilot(_short_config())

    assert report.n64_fine.integration.step_count == 8
    assert report.n80_coarse.integration.step_count == 8
    assert report.n80_fine.integration.step_count == 16
    assert report.n80_coarse.outer_axial_shells == (25, 26)
    assert report.n80_fine.edge_band_axis_minimum == 25
    assert report.cfl_gate.n80_coarse_preflight_safe
    assert report.cfl_gate.n80_fine_preflight_safe
    assert report.cfl_gate.n80_coarse_safe
    assert report.cfl_gate.n80_fine_safe
    assert report.n80_temporal_comparison.identity_residual_reduces
    assert report.truth.numerical_reconnaissance_only
    assert report.truth.spatial_convergence_proved is False
    assert report.n80_fine.integration.maximum_audit.strict_mask_error == 0.0


def test_pinned_b197_provenance_rejects_a_mutated_baseline(tmp_path: Path) -> None:
    provenance = b200._load_b197_provenance()
    mutated_pilot = tmp_path / "b197-pilot.json"
    mutated_pilot.write_bytes(b200.B197_PILOT_PATH.read_bytes() + b" ")

    with pytest.raises(ValueError, match="B197 pilot digest drifted"):
        b200.verify_b197_provenance(provenance, mutated_pilot)


@pytest.mark.parametrize(
    ("mutation", "message"),
    [
        ("cumulative", "cumulative trapezoidal"),
        ("log_change", "exact log-x"),
        ("residual", "trapezoidal identity residual"),
        ("edge_shells", "final two strictly retained axial shells"),
        ("spatial_gate", "overall spatial gate"),
    ],
)
def test_b200_rejects_cumulative_and_cross_resolution_evidence_mutations(
    mutation: str, message: str
) -> None:
    report = b200.run_b200_pilot(_short_config())
    payload = JSON_OBJECT_ADAPTER.validate_json(report.model_dump_json())
    if mutation == "cumulative":
        n80_fine = payload["n80_fine"]
        assert isinstance(n80_fine, dict)
        integration = n80_fine["integration"]
        assert isinstance(integration, dict)
        samples = integration["samples"]
        assert isinstance(samples, list)
        sample = samples[1]
        assert isinstance(sample, dict)
        sample["trapezoidal_excess_integral"] = 0.0
    elif mutation == "log_change":
        n80_fine = payload["n80_fine"]
        assert isinstance(n80_fine, dict)
        integration = n80_fine["integration"]
        assert isinstance(integration, dict)
        integration["exact_log_x_change"] = 0.0
    elif mutation == "residual":
        n80_fine = payload["n80_fine"]
        assert isinstance(n80_fine, dict)
        integration = n80_fine["integration"]
        assert isinstance(integration, dict)
        integration["trapezoidal_identity_residual"] = 0.0
    elif mutation == "edge_shells":
        n80_fine = payload["n80_fine"]
        assert isinstance(n80_fine, dict)
        n80_fine["outer_axial_shells"] = [24, 25]
    else:
        assert mutation == "spatial_gate"
        spatial_gate = payload["spatial_gate"]
        assert isinstance(spatial_gate, dict)
        spatial_gate["spatial_gate_passed"] = not spatial_gate["spatial_gate_passed"]

    with pytest.raises(ValidationError, match=message):
        b200.B200PilotReport.model_validate_json(
            JSON_OBJECT_ADAPTER.dump_json(payload), strict=True
        )


def test_checked_in_default_pilot_replays_byte_for_byte() -> None:
    checked_in = b200.B200PilotReport.model_validate_json(PILOT.read_text(), strict=True)
    assert checked_in.b197_provenance is not None
    b200.verify_b197_provenance(checked_in.b197_provenance, b200.B197_PILOT_PATH)

    replay = b200.run_b200_pilot(checked_in.config)

    assert replay.model_dump_json(indent=2) + "\n" == PILOT.read_text()
    assert json.loads(PILOT.read_text())["truth"]["numerical_reconnaissance_only"] is True
