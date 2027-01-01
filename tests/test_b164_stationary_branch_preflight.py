from __future__ import annotations

import hashlib
from itertools import pairwise
from pathlib import Path
from typing import Annotated, Literal

import pytest
from pydantic import BaseModel, ConfigDict, Field, RootModel, Strict

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "research" / "runs" / "b164-stationary-branch"

FiniteFloat = Annotated[float, Strict(), Field(allow_inf_nan=False)]
PositiveCount = Annotated[int, Strict(), Field(ge=1)]
Bandwidth = Annotated[int, Strict(), Field(ge=1, le=8)]
Sha256Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]


class FrozenEvidence(BaseModel):
    # Result JSON retains timers and provenance beyond this focused gate. Full-byte hash locks
    # cover those fields while the strict partial models keep the mathematical contract explicit.
    model_config = ConfigDict(extra="ignore", frozen=True, strict=True)


class ParameterVector(RootModel[tuple[FiniteFloat, ...]]):
    model_config = ConfigDict(frozen=True, strict=True)


class CoordinateCensus(FrozenEvidence):
    active_b4_representatives: PositiveCount
    active_b4_real_coordinates: PositiveCount
    complete_b8_representatives: PositiveCount
    complete_b8_real_coordinates: PositiveCount


class OptimizationEvidence(FrozenEvidence):
    final_horizontal_residual: FiniteFloat
    final_log_theta: FiniteFloat
    final_theta: FiniteFloat
    final_new_b4_shell_energy_fraction: FiniteFloat
    substantive_iterations: PositiveCount
    termination: Literal["floating_armijo_plateau"]


class ShellResidual(FrozenEvidence):
    bandwidth: Bandwidth
    horizontal_residual: FiniteFloat
    raw_dual_residual: FiniteFloat


class MaximumCoordinate(FrozenEvidence):
    mode: tuple[int, int, int]
    component: int
    signed_value: FiniteFloat
    absolute_value: FiniteFloat


class CompleteB8Row(FrozenEvidence):
    grid_size: Literal[26, 32]
    representative_directions: PositiveCount
    real_directions: PositiveCount
    horizontal_complete_residual: FiniteFloat
    horizontal_native_b4_residual: FiniteFloat
    horizontal_outer_b5_b8_residual: FiniteFloat
    shell_residuals: tuple[ShellResidual, ...]
    weighted_maximum_coordinate: MaximumCoordinate


class DynamicEvidence(FrozenEvidence):
    initial_b: FiniteFloat
    maximum_b: FiniteFloat
    maximum_b_time: FiniteFloat
    relative_dynamic_lift: FiniteFloat
    b_one_crossed_in_samples: Literal[False]


class PreflightEvidence(FrozenEvidence):
    driver_sha256: Sha256Digest
    coordinate_census: CoordinateCensus
    optimization: OptimizationEvidence
    complete_b8: tuple[CompleteB8Row, CompleteB8Row]
    dynamic_eta_log_4_over_3: DynamicEvidence


class MetricShell(FrozenEvidence):
    bandwidth: Bandwidth
    raw_dual_residual: FiniteFloat
    quotient_dual_residual: FiniteFloat


class MetricEvidence(FrozenEvidence):
    raw_complete_dual_residual: FiniteFloat
    quotient_complete_dual_residual: FiniteFloat
    quotient_native_b4_residual: FiniteFloat
    quotient_outer_b5_b8_residual: FiniteFloat
    shells: tuple[MetricShell, ...]
    maximum_quotient_coordinate: MaximumCoordinate


class DualGridEvidence(FrozenEvidence):
    grid_size: Literal[26, 32]
    E_star: MetricEvidence
    X_star: MetricEvidence


class DualEvidence(FrozenEvidence):
    driver_sha256: Sha256Digest
    rows: tuple[DualGridEvidence, DualGridEvidence]


class LanczosEvidence(FrozenEvidence):
    finite_difference_step: FiniteFloat
    completed_steps: PositiveCount
    ritz_eigenvalues: tuple[FiniteFloat, ...]
    minimum_ritz_value: FiniteFloat
    maximum_ritz_value: FiniteFloat
    minimum_absolute_ritz_value: FiniteFloat
    sampled_absolute_condition_ratio: FiniteFloat


class RayleighEstimate(FrozenEvidence):
    step: FiniteFloat
    rayleigh: FiniteFloat


class RandomRayleigh(FrozenEvidence):
    direction_index: int
    estimates: tuple[RayleighEstimate, RayleighEstimate]


class HessianEvidence(FrozenEvidence):
    driver_sha256: Sha256Digest
    gauge_rank: PositiveCount
    ambient_dimension: PositiveCount
    sampled_quotient_dimension: PositiveCount
    center_X_star_quotient_residual: FiniteFloat
    lanczos: tuple[LanczosEvidence, LanczosEvidence]
    random_rayleighs: tuple[RandomRayleigh, ...]


class ResidualTrendRow(FrozenEvidence):
    active_bandwidth: Bandwidth
    complete_residual: FiniteFloat


class TailValue(FrozenEvidence):
    cutoff_K: PositiveCount
    q_c: FiniteFloat


class TailGate(FrozenEvidence):
    formula: Literal["q_c(K)=4*D*M_v/(3*S*K^2)"]
    sampled_multiplier_M_v: FiniteFloat
    multiplier_source: Literal["rounded_observational_N64_sample_not_rigorous_constant"]
    q_values_rigorous: Literal[False]
    values: tuple[TailValue, TailValue, TailValue]
    rigorous_inflation_applied: Literal[False]
    signed_collar_computed: Literal[False]


class NormalizedInvariants(FrozenEvidence):
    kinetic_energy: FiniteFloat
    enstrophy_E: FiniteFloat
    stretching_S: FiniteFloat
    dissipation_D: FiniteFloat
    log_theta: FiniteFloat
    theta: FiniteFloat


class SummaryEvidence(FrozenEvidence):
    schema_version: Literal["b164-stationary-branch-preflight-v1"]
    scope: Literal["floating_numerical_reconnaissance_no_proof"]
    recommendation: Literal["STOP"]
    certificate_proved: Literal[False]
    normalized_invariants: NormalizedInvariants
    complete_E_star_residual_trend: tuple[
        ResidualTrendRow,
        ResidualTrendRow,
        ResidualTrendRow,
        ResidualTrendRow,
    ]
    tail_gate: TailGate


def _read(name: str) -> str:
    return (EVIDENCE / name).read_text()


def _squared_norm(values: tuple[FiniteFloat, ...]) -> float:
    return sum(float(value) ** 2 for value in values)


def test_b164_frozen_json_parses_and_dual_norms_decompose() -> None:
    preflight = PreflightEvidence.model_validate_json(_read("b164-b4-preflight.json"), strict=True)
    dual = DualEvidence.model_validate_json(_read("b164-b8-dual-metrics.json"), strict=True)

    assert preflight.coordinate_census == CoordinateCensus(
        active_b4_representatives=364,
        active_b4_real_coordinates=1456,
        complete_b8_representatives=2456,
        complete_b8_real_coordinates=9824,
    )
    assert tuple(row.grid_size for row in dual.rows) == (26, 32)
    for row in dual.rows:
        for metric in (row.E_star, row.X_star):
            split = metric.quotient_native_b4_residual**2 + metric.quotient_outer_b5_b8_residual**2
            shell_sum = _squared_norm(
                tuple(shell.quotient_dual_residual for shell in metric.shells)
            )
            assert metric.quotient_complete_dual_residual**2 == pytest.approx(split, abs=1e-18)
            assert metric.quotient_complete_dual_residual**2 == pytest.approx(shell_sum, abs=1e-18)

    n26, n32 = dual.rows
    assert n26.E_star.quotient_complete_dual_residual == pytest.approx(
        n32.E_star.quotient_complete_dual_residual, abs=2e-15
    )
    assert n26.X_star.quotient_complete_dual_residual == pytest.approx(
        n32.X_star.quotient_complete_dual_residual, abs=2e-15
    )
    assert n26.E_star.maximum_quotient_coordinate.mode == (2, 2, 5)
    assert n26.X_star.maximum_quotient_coordinate.mode == (2, 2, 5)


def test_b164_complete_residual_declines_but_tail_gate_forces_stop() -> None:
    summary = SummaryEvidence.model_validate_json(_read("b164-summary.json"), strict=True)
    residuals = tuple(row.complete_residual for row in summary.complete_E_star_residual_trend)
    assert all(left > right for left, right in pairwise(residuals))
    assert residuals == pytest.approx(
        (3.394997953281811, 0.6389711377771883, 0.07836373692239479, 0.008275848435533521)
    )

    invariants = summary.normalized_invariants
    tail = summary.tail_gate
    for row in tail.values:
        reconstructed = (
            4.0
            * invariants.dissipation_D
            * tail.sampled_multiplier_M_v
            / (3.0 * invariants.stretching_S * row.cutoff_K**2)
        )
        assert row.q_c == pytest.approx(reconstructed, rel=1e-15)
    assert tail.values[0].cutoff_K == 5
    assert tail.values[0].q_c > 1.0
    assert tail.values[1].q_c < 1.0
    assert tail.values[2].q_c < 1.0
    assert summary.recommendation == "STOP"
    assert not summary.certificate_proved
    assert not tail.q_values_rigorous
    assert not tail.rigorous_inflation_applied
    assert not tail.signed_collar_computed


def test_b164_sampled_hessian_is_negative_without_claiming_invertibility() -> None:
    hessian = HessianEvidence.model_validate_json(_read("b164-hessian-pilot.json"), strict=True)
    assert (hessian.ambient_dimension, hessian.gauge_rank, hessian.sampled_quotient_dimension) == (
        1456,
        4,
        1452,
    )
    assert tuple(row.finite_difference_step for row in hessian.lanczos) == (0.0001, 0.00005)
    assert all(row.completed_steps == 5 for row in hessian.lanczos)
    assert all(value < 0.0 for row in hessian.lanczos for value in row.ritz_eigenvalues)
    assert all(row.maximum_ritz_value < -1.0 for row in hessian.lanczos)
    assert all(row.minimum_absolute_ritz_value > 1.0 for row in hessian.lanczos)

    coarse, fine = hessian.lanczos
    assert coarse.minimum_ritz_value == pytest.approx(fine.minimum_ritz_value, abs=1e-8)
    assert coarse.maximum_ritz_value == pytest.approx(fine.maximum_ritz_value, abs=1e-8)
    assert coarse.sampled_absolute_condition_ratio == pytest.approx(
        fine.sampled_absolute_condition_ratio, abs=1e-7
    )
    assert len(hessian.random_rayleighs) == 8
    for row in hessian.random_rayleighs:
        first, second = row.estimates
        assert first.rayleigh < 0.0
        assert second.rayleigh < 0.0
        assert first.rayleigh == pytest.approx(second.rayleigh, abs=3e-7)


def test_b164_frozen_hashes_and_dynamic_no_contact_are_stable() -> None:
    expected = {
        "b163-b3-parameters.json": (
            "a11059c74a5c8e9fd5bb2258dba6167a8462ecae35146c436d5a845af79dc796"
        ),
        "b164-b4-parameters.json": (
            "57e08396ed052402ad2fd2141e90dfe249217136eaa51bd74080ac533a0f0f7b"
        ),
        "b164-b4-preflight.json": (
            "080519ba449f5d357e02dceb11f5837692afdd98f6adc055223beb5188022f1c"
        ),
        "b164-b8-dual-metrics.json": (
            "a25fb03e56ad5489871dcc9ff57c4b8f494ebb966e4a2d533e98360ffa79f9b3"
        ),
        "b164-hessian-pilot.json": (
            "d08f01db303137fab009b885c162b226223be05b99ee02a19262993c9453f299"
        ),
    }
    for name, digest in expected.items():
        assert hashlib.sha256((EVIDENCE / name).read_bytes()).hexdigest() == digest

    b3 = ParameterVector.model_validate_json(_read("b163-b3-parameters.json"), strict=True).root
    b4 = ParameterVector.model_validate_json(_read("b164-b4-parameters.json"), strict=True).root
    assert len(b3) == 684
    assert len(b4) == 1456
    assert sum(float(value) ** 2 for value in b3) == pytest.approx(1.0, abs=5e-16)
    assert sum(float(value) ** 2 for value in b4) == pytest.approx(1.0, abs=5e-16)

    preflight = PreflightEvidence.model_validate_json(_read("b164-b4-preflight.json"), strict=True)
    assert preflight.dynamic_eta_log_4_over_3.maximum_b_time == 0.0
    assert preflight.dynamic_eta_log_4_over_3.relative_dynamic_lift == 0.0
    assert not preflight.dynamic_eta_log_4_over_3.b_one_crossed_in_samples
