from __future__ import annotations

import json
from pathlib import Path

import pytest
from pydantic import TypeAdapter, ValidationError

from ns_persistence.experiments import centered_transfer_localization_scout as b192
from ns_persistence.experiments import centered_transfer_trajectory_scout as b196
from ns_persistence.experiments.genuine_3d_accumulated_action_search import etdrk2_step
from ns_persistence.spectral import SpectralOperators

type JsonObject = dict[str, object]

JSON_OBJECT_ADAPTER: TypeAdapter[JsonObject] = TypeAdapter(JsonObject)
ROOT = Path(__file__).resolve().parents[1]
PILOT = ROOT / "research/runs/b196-centered-transfer-trajectory-scout/b196-pilot.json"


def _short_config() -> b196.B196PilotConfig:
    return b196.B196PilotConfig(horizon=5.0e-5)


def test_b196_rejects_non_b182_normalization_and_non_nested_timesteps() -> None:
    with pytest.raises(ValueError, match="unit-viscosity"):
        b196.B196PilotConfig(viscosity=0.5)
    with pytest.raises(ValueError, match="side-length-2pi"):
        b196.B196PilotConfig(side_length=6.0)
    with pytest.raises(ValueError, match=r"lambda-1\.5"):
        b196.B196PilotConfig(localization=1.0)
    with pytest.raises(ValueError, match="two-to-one"):
        b196.B196PilotConfig(coarse_step_size=4.0e-6)


def test_cached_etdrk2_step_matches_b185_step() -> None:
    config = _short_config()
    operators = SpectralOperators(b196._spectral_config(config))
    state, _ = b192._ray_optimal_field(operators, config.localization, 1)
    nonlinear = operators.nonlinear_hat(state)

    cached = b196._etdrk2_step_with_cached_current_nonlinear(
        operators, state, config.coarse_step_size, nonlinear
    )
    established = etdrk2_step(operators, state, config.coarse_step_size)

    assert (cached == established).all()


def test_bounded_short_ladder_tracks_strict_dealiasing_and_temporal_replay() -> None:
    report = b196.run_b196_pilot(_short_config())

    assert report.coarse.step_count == 10
    assert report.fine.step_count == 20
    assert report.coarse.completed and report.fine.completed
    assert report.truth.numerical_reconnaissance_only
    assert report.truth.trajectory_limit_proved is False
    assert report.spatial_gate.n64_attempted is False
    assert report.coarse.maximum_audit.strict_mask_error == 0.0
    assert report.fine.maximum_audit.strict_mask_error == 0.0
    assert report.temporal_comparison.temporal_agreement
    assert report.temporal_comparison.identity_residual_reduces
    assert report.fine.samples[-1].r_flux > report.fine.samples[0].r_flux


def test_report_rejects_inconsistent_centered_diagnostic() -> None:
    report = b196.run_b196_pilot(_short_config())
    payload = JSON_OBJECT_ADAPTER.validate_json(report.model_dump_json())
    coarse = payload["coarse"]
    assert isinstance(coarse, dict)
    samples = coarse["samples"]
    assert isinstance(samples, list)
    initial = samples[0]
    assert isinstance(initial, dict)
    initial["r_flux"] = 0.0

    with pytest.raises(ValidationError, match="trajectory flux ratio drifted"):
        b196.B196PilotReport.model_validate_json(
            JSON_OBJECT_ADAPTER.dump_json(payload), strict=True
        )


@pytest.mark.parametrize(
    ("mutation", "message"),
    [
        ("cumulative_integral", "cumulative trapezoidal"),
        ("exact_log_change", "exact log-x"),
        ("identity_residual", "trapezoidal identity residual"),
    ],
)
def test_report_rejects_identity_evidence_mutations(mutation: str, message: str) -> None:
    report = b196.run_b196_pilot(_short_config())
    payload = JSON_OBJECT_ADAPTER.validate_json(report.model_dump_json())
    coarse = payload["coarse"]
    assert isinstance(coarse, dict)
    if mutation == "cumulative_integral":
        samples = coarse["samples"]
        assert isinstance(samples, list)
        intermediate = samples[1]
        assert isinstance(intermediate, dict)
        intermediate["trapezoidal_excess_integral"] = 0.0
    elif mutation == "exact_log_change":
        coarse["exact_log_x_change"] = 0.0
    else:
        assert mutation == "identity_residual"
        coarse["trapezoidal_identity_residual"] = 0.0

    with pytest.raises(ValidationError, match=message):
        b196.B196PilotReport.model_validate_json(
            JSON_OBJECT_ADAPTER.dump_json(payload), strict=True
        )


def test_temporal_comparison_rejects_consistent_identity_residual_nonreduction() -> None:
    report = b196.run_b196_pilot(_short_config())
    comparison = JSON_OBJECT_ADAPTER.validate_json(report.temporal_comparison.model_dump_json())
    assert isinstance(comparison, dict)
    comparison["fine_absolute_identity_residual"] = comparison["coarse_absolute_identity_residual"]
    comparison["identity_residual_reduction_ratio"] = 1.0

    with pytest.raises(ValidationError, match="identity residual did not strictly reduce"):
        b196.B196TemporalComparison.model_validate_json(
            JSON_OBJECT_ADAPTER.dump_json(comparison), strict=True
        )


def test_checked_in_default_pilot_replays_byte_for_byte() -> None:
    checked_in = b196.B196PilotReport.model_validate_json(PILOT.read_text(), strict=True)
    replay = b196.run_b196_pilot(checked_in.config)

    assert replay.model_dump_json(indent=2) + "\n" == PILOT.read_text()
    assert json.loads(PILOT.read_text())["truth"]["numerical_reconnaissance_only"] is True
