from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"

import numpy as np
import pytest
from pydantic import TypeAdapter, ValidationError

from ns_persistence.experiments import compensated_stress_inequality_scout as b212

type JsonObject = dict[str, object]

JSON_OBJECT_ADAPTER: TypeAdapter[JsonObject] = TypeAdapter(JsonObject)
ROOT = Path(__file__).resolve().parents[1]
PILOT = ROOT / "research/runs/b212-compensated-stress-inequality-scout/b212-pilot.json"
PILOT_SHA256 = "5e7d5de2154a386bd6c037efba39cb74f5400d4d359af6b012a6902d6a09359f"
H2_PILOT = ROOT / "research/runs/b212-compensated-stress-inequality-scout/b212-h2-pilot.json"
TARGETED = ROOT / "research/runs/b212-compensated-stress-inequality-scout/b212-h1-targeted.json"
H2_TARGETED = ROOT / "research/runs/b212-compensated-stress-inequality-scout/b212-h2-targeted.json"


def _short_config(workers: int = 1) -> b212.B212PilotConfig:
    return b212.B212PilotConfig(
        xi_values=(1,),
        eta_values=(0, 2),
        vertical_cutoffs=(4, 6),
        logarithmic_scale_samples=17,
        refinement_steps=8,
        random_samples=8,
        workers=workers,
    )


def test_block_matrices_enforce_divergence_and_full_output_band() -> None:
    matrices = b212.build_block_matrices(xi=1, eta=2, vertical_cutoff=5)

    assert matrices.operator.shape == (30, 22)
    assert matrices.reynolds.shape == (22, 22)
    assert matrices.gram.shape == (22, 22)
    assert matrices.maximum_divergence_error < 2.0e-15
    assert matrices.reynolds_hermitian_error < 2.0e-15
    assert matrices.gram_hermitian_error < 2.0e-15
    assert np.linalg.eigvalsh(matrices.gram)[0] > 0.0


def test_generalized_scale_witness_matches_independent_direct_recomputation() -> None:
    observation = b212.scan_block(
        b212.B212BlockRequest(
            xi=1,
            eta=2,
            vertical_cutoff=6,
            logarithmic_scale_samples=17,
            refinement_steps=8,
            random_samples=8,
            seed=212_102_006,
        )
    )

    assert observation.numerical_kernel_dimension == 0
    assert observation.optimized_lower_ratio > 0.0
    assert observation.operator_upper_ratio >= observation.optimized_lower_ratio
    assert observation.direct_ratio == pytest.approx(
        observation.optimized_lower_ratio,
        rel=2.0e-10,
        abs=2.0e-12,
    )
    assert observation.maximum_operator_recomputation_error < 2.0e-13
    assert observation.maximum_stress_recomputation_error < 2.0e-13
    assert observation.random_lower_ratio <= observation.optimized_lower_ratio


def test_h2_output_weight_suppresses_the_h1_critical_layer_witness() -> None:
    common = {
        "xi": 1,
        "eta": 0,
        "vertical_cutoff": 16,
        "logarithmic_scale_samples": 17,
        "refinement_steps": 8,
        "random_samples": 8,
        "seed": 212_001_016,
    }

    h1 = b212.scan_block(b212.B212BlockRequest.model_validate(common, strict=True))
    h2 = b212.scan_block(
        b212.B212BlockRequest.model_validate({**common, "output_sobolev_index": 2}, strict=True)
    )

    assert h1.output_sobolev_index == 1
    assert h2.output_sobolev_index == 2
    assert h2.optimized_lower_ratio < h1.optimized_lower_ratio


def test_targeted_report_localizes_and_physically_replays_a_small_witness() -> None:
    request = b212.B212BlockRequest(
        xi=1,
        eta=0,
        vertical_cutoff=16,
        output_sobolev_index=1,
        logarithmic_scale_samples=17,
        refinement_steps=8,
        random_samples=8,
        seed=212_001_016,
    )

    report = b212.run_b212_targeted_refinement(
        b212.B212TargetedConfig(requests=(request,), physical_grid_oversampling=16)
    )
    localization = report.observations[0].localization

    assert localization.poloidal_l2_fraction > 1.0 - 1.0e-12
    assert localization.physical_stress_relative_error < 2.0e-12
    assert localization.physical_l2_parseval_error < 2.0e-12
    assert localization.physical_output_hs_parseval_error < 2.0e-12
    assert report.scaling is None


def test_serial_and_threaded_small_ladders_are_deterministic() -> None:
    serial = b212.run_b212_pilot(_short_config(workers=1)).model_dump()
    threaded = b212.run_b212_pilot(_short_config(workers=2)).model_dump()
    threaded["config"]["workers"] = 1

    assert serial == threaded


def test_direct_sum_bound_is_the_maximum_component_bound() -> None:
    component_data = (
        (2.0, 1.0, 4.0),
        (-3.0, 9.0, 1.0),
    )
    component_ratios = tuple(
        abs(stress) / np.sqrt(l2_squared * h1_squared)
        for stress, l2_squared, h1_squared in component_data
    )
    combined_ratio = abs(sum(row[0] for row in component_data)) / np.sqrt(
        sum(row[1] for row in component_data) * sum(row[2] for row in component_data)
    )

    assert combined_ratio <= max(component_ratios)


def test_config_rejects_unordered_schedules_and_unbounded_work() -> None:
    with pytest.raises(ValueError, match="strictly increasing"):
        b212.B212PilotConfig(xi_values=(2, 1))
    with pytest.raises(ValueError, match="strictly increasing"):
        b212.B212PilotConfig(vertical_cutoffs=(8, 8))
    with pytest.raises(ValueError, match="odd"):
        b212.B212PilotConfig(logarithmic_scale_samples=16)
    with pytest.raises(ValueError, match="work budget"):
        b212.B212PilotConfig(vertical_cutoffs=(8, 256))


@pytest.mark.parametrize(
    ("mutation", "message"),
    [
        ("ratio", "optimized ratio drifted"),
        ("direct", "direct ratio drifted"),
        ("sum", "direct-sum conclusion drifted"),
        ("truth", "Input should be False"),
    ],
)
def test_checked_in_pilot_rejects_hostile_mutations(mutation: str, message: str) -> None:
    payload = JSON_OBJECT_ADAPTER.validate_json(PILOT.read_text())
    observations = payload["observations"]
    assert isinstance(observations, list)
    first = observations[0]
    assert isinstance(first, dict)
    if mutation == "ratio":
        optimized_ratio = first["optimized_lower_ratio"]
        assert isinstance(optimized_ratio, float)
        first["optimized_lower_ratio"] = optimized_ratio / 2.0
    elif mutation == "direct":
        direct_ratio = first["direct_ratio"]
        assert isinstance(direct_ratio, float)
        first["direct_ratio"] = direct_ratio / 2.0
    elif mutation == "sum":
        direct_sum = payload["direct_sum"]
        assert isinstance(direct_sum, dict)
        maximum_ratio = direct_sum["maximum_scanned_block_lower_ratio"]
        assert isinstance(maximum_ratio, float)
        direct_sum["maximum_scanned_block_lower_ratio"] = maximum_ratio / 2.0
    else:
        assert mutation == "truth"
        truth = payload["truth"]
        assert isinstance(truth, dict)
        truth["uniform_compensated_stress_inequality_proved"] = True

    with pytest.raises(ValidationError, match=message):
        b212.B212PilotReport.model_validate_json(
            JSON_OBJECT_ADAPTER.dump_json(payload), strict=True
        )


def test_checked_in_pilot_has_expected_digest_and_validates_strictly() -> None:
    checked_in = b212.B212PilotReport.model_validate_json(PILOT.read_text(), strict=True)

    assert hashlib.sha256(PILOT.read_bytes()).hexdigest() == PILOT_SHA256
    assert len(checked_in.observations) == 105
    assert json.loads(PILOT.read_text())["truth"]["numerical_reconnaissance_only"] is True


def test_checked_in_h2_pilot_has_the_same_truth_boundary() -> None:
    checked_in = b212.B212PilotReport.model_validate_json(H2_PILOT.read_text(), strict=True)

    assert checked_in.config.output_sobolev_index == 2
    assert checked_in.summary.maximum_final_step_growth_factor < 1.004
    assert checked_in.summary.ladders_with_tail_growth_signal == 0
    assert checked_in.truth.uniform_compensated_stress_inequality_proved is False
    assert checked_in.truth.global_regularity_proved is False


def test_checked_in_targeted_ladder_reconstructs_its_scaling_comparison() -> None:
    checked_in = b212.B212TargetedReport.model_validate_json(TARGETED.read_text(), strict=True)

    assert checked_in.scaling is not None
    assert checked_in.scaling.vertical_cutoffs[-2:] == (256, 512)
    assert checked_in.observations[-1].block.optimized_lower_ratio > 1.25
    assert checked_in.observations[-1].localization.physical_stress_relative_error < 2.0e-12
    assert checked_in.truth.uniform_compensated_stress_inequality_proved is False


def test_checked_in_h2_targeted_ladder_extends_the_stabilization_signal() -> None:
    checked_in = b212.B212TargetedReport.model_validate_json(H2_TARGETED.read_text(), strict=True)

    ratios = tuple(row.block.optimized_lower_ratio for row in checked_in.observations)
    assert checked_in.config.requests[-1].output_sobolev_index == 2
    assert checked_in.observations[-1].block.vertical_cutoff == 512
    assert ratios[-1] / ratios[-2] < 1.002
    assert checked_in.truth.uniform_compensated_stress_inequality_proved is False
