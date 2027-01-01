from __future__ import annotations

import argparse
import hashlib
import logging
from itertools import pairwise
from math import isclose
from pathlib import Path
from typing import Annotated, Literal, Self

import numpy as np
from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.experiments import b234_heat_layer_adjoint_scout as b234
from ns_persistence.experiments import b235_separated_near_null_residual as b235
from ns_persistence.experiments import b237_vertical_grid_replay as b237
from ns_persistence.types import Sha256Digest

FiniteFloat = Annotated[float, Strict(), Field(allow_inf_nan=False)]
PositiveFloat = Annotated[float, Strict(), Field(gt=0.0, allow_inf_nan=False)]
NonnegativeFloat = Annotated[float, Strict(), Field(ge=0.0, allow_inf_nan=False)]
UnitInterval = Annotated[float, Strict(), Field(ge=0.0, le=1.0, allow_inf_nan=False)]
PositiveInteger = Annotated[int, Strict(), Field(gt=0)]

VERTICAL_GRID = b237.VERTICAL_GRID
HORIZONTAL_PADDING = b237.HORIZONTAL_PADDING
NYQUIST_EDGE_WIDTH = b237.NYQUIST_EDGE_WIDTH
FIXED_MAXIMUM_Y_FREQUENCY = b237.MAXIMUM_Y_FREQUENCY
Z_CUTOFFS = (64, 80, 96, 112, 128)
MAXIMUM_Z_FREQUENCY = Z_CUTOFFS[-1]
LOW_VECTOR_OVERLAP_DEFECT_THRESHOLD = 1e-2
COMMON_HIGH_OVERLAP_DEFECT_THRESHOLD = 5e-2
NESTED_FULL_OVERLAP_DEFECT_THRESHOLD = 1e-2
RETAINED_RELATIVE_DEFECT_THRESHOLD = 0.15
ADMITTED_SHELL_ENERGY_FRACTION_THRESHOLD = 1e-3
CANDIDATE_NORM_RELATIVE_CHANGE_THRESHOLD = 1e-2
HIGH_BLOCK_SOLVE_RESIDUAL_THRESHOLD = 1e-10
FINITE_TO_FFT_ACTION_DEFECT_THRESHOLD = 1e-8
FINAL_VERTICAL_RESIDUAL_RATIO_THRESHOLD = 0.75
FINAL_TOTAL_RESIDUAL_RATIO_THRESHOLD = 1.0
CANONICAL_B237_PAYLOAD_SHA256: Sha256Digest = (
    "d7456083cd5d80c06d0125da78d27cba1449e809bb94513778d7182046e071cd"
)
CANONICAL_B237_NY13_NZ64_ROW_SHA256: Sha256Digest = (
    "41be12fdb375ae23729ad96f5eef981601456c12b9449f24d23ecefa60e2a4bc"
)
VERDICT: Literal["RECONNAISSANCE_ONLY"] = "RECONNAISSANCE_ONLY"
LOGGER = logging.getLogger(__name__)
ROOT = Path(__file__).resolve().parents[3]
CANONICAL_B237_REPORT = (
    ROOT / "research" / "runs" / "b237-vertical-grid-replay" / "b237-report.json"
)


class _B238Model(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        validate_default=True,
        revalidate_instances="always",
    )


class B238Thresholds(_B238Model):
    low_vector_overlap_defect: PositiveFloat
    common_high_overlap_defect: PositiveFloat
    nested_full_overlap_defect: PositiveFloat
    retained_relative_defect: PositiveFloat
    admitted_shell_energy_fraction: PositiveFloat
    candidate_norm_relative_change: PositiveFloat
    high_block_solve_residual: PositiveFloat
    finite_to_fft_action_defect: PositiveFloat
    final_vertical_residual_ratio: PositiveFloat
    final_total_residual_ratio: PositiveFloat

    @model_validator(mode="after")
    def canonical_thresholds_hold(self: Self) -> Self:
        observed = (
            self.low_vector_overlap_defect,
            self.common_high_overlap_defect,
            self.nested_full_overlap_defect,
            self.retained_relative_defect,
            self.admitted_shell_energy_fraction,
            self.candidate_norm_relative_change,
            self.high_block_solve_residual,
            self.finite_to_fft_action_defect,
            self.final_vertical_residual_ratio,
            self.final_total_residual_ratio,
        )
        expected = (
            LOW_VECTOR_OVERLAP_DEFECT_THRESHOLD,
            COMMON_HIGH_OVERLAP_DEFECT_THRESHOLD,
            NESTED_FULL_OVERLAP_DEFECT_THRESHOLD,
            RETAINED_RELATIVE_DEFECT_THRESHOLD,
            ADMITTED_SHELL_ENERGY_FRACTION_THRESHOLD,
            CANDIDATE_NORM_RELATIVE_CHANGE_THRESHOLD,
            HIGH_BLOCK_SOLVE_RESIDUAL_THRESHOLD,
            FINITE_TO_FFT_ACTION_DEFECT_THRESHOLD,
            FINAL_VERTICAL_RESIDUAL_RATIO_THRESHOLD,
            FINAL_TOTAL_RESIDUAL_RATIO_THRESHOLD,
        )
        if observed != expected:
            raise ValueError("B238 requires the frozen pre-run coherence thresholds")
        return self


class B238Configuration(_B238Model):
    heat_time: PositiveFloat
    delta: PositiveFloat
    beta: PositiveFloat
    spectral_value: PositiveFloat
    phase_center: FiniteFloat
    sine_terms: PositiveInteger
    vertical_grid: PositiveInteger
    horizontal_padding: PositiveInteger
    nyquist_edge_width: PositiveInteger
    fixed_maximum_y_frequency: PositiveInteger
    z_cutoffs: tuple[
        PositiveInteger,
        PositiveInteger,
        PositiveInteger,
        PositiveInteger,
        PositiveInteger,
    ]
    thresholds: B238Thresholds

    @model_validator(mode="after")
    def canonical_contract_holds(self: Self) -> Self:
        observed_scalars = (
            self.heat_time,
            self.delta,
            self.beta,
            self.spectral_value,
            self.phase_center,
        )
        expected_scalars = (
            b234.HEAT_TIME,
            b234.DELTA,
            b234.BETA,
            b234.SPECTRAL_VALUE,
            b234.PHASE_CENTER,
        )
        if observed_scalars != expected_scalars:
            raise ValueError("B238 requires the canonical B234 heat-layer scaling")
        if self.sine_terms != b234.SINE_TERMS:
            raise ValueError("B238 requires the canonical B234 sine truncation")
        observed_ladder = (
            self.vertical_grid,
            self.horizontal_padding,
            self.nyquist_edge_width,
            self.fixed_maximum_y_frequency,
            self.z_cutoffs,
        )
        expected_ladder = (
            VERTICAL_GRID,
            HORIZONTAL_PADDING,
            NYQUIST_EDGE_WIDTH,
            FIXED_MAXIMUM_Y_FREQUENCY,
            Z_CUTOFFS,
        )
        if observed_ladder != expected_ladder:
            raise ValueError("B238 requires the canonical fixed-Ny vertical-cutoff ladder")
        return self


class ConsecutiveCutoffComparison(_B238Model):
    from_maximum_z_frequency: PositiveInteger
    to_maximum_z_frequency: PositiveInteger
    selected_parity_agrees: bool
    low_vector_absolute_overlap: UnitInterval
    common_high_vector_absolute_overlap: UnitInterval
    nested_full_candidate_absolute_overlap: UnitInterval
    optimal_phase_retained_relative_defect: NonnegativeFloat
    admitted_shell_energy_fraction: UnitInterval
    singular_value_relative_change: NonnegativeFloat
    candidate_norm_relative_change: NonnegativeFloat
    total_residual_relative_change: NonnegativeFloat
    horizontal_residual_relative_change: NonnegativeFloat
    vertical_residual_relative_change: NonnegativeFloat
    graph_exterior_operator_norm_relative_change: NonnegativeFloat
    cross_operator_norm_relative_change: NonnegativeFloat
    b233_defect_proxy_relative_change: NonnegativeFloat


class TruthBoundary(_B238Model):
    explicit_periodic_heat_kernel_profile_used: Literal[True]
    validated_b237_baseline_used: Literal[True]
    exact_b237_ny13_nz64_row_reproduced: Literal[True]
    fixed_ny_vertical_cutoff_ladder_used: Literal[True]
    one_maximum_assembly_and_principal_slicing_used: Literal[True]
    maximum_matrix_reused_without_copy: Literal[True]
    b235_reflection_and_residual_pipeline_reused: Literal[True]
    dimension_aware_mode_keyed_comparisons_used: Literal[True]
    finite_vertical_cutoff_coherence_only: Literal[True]
    binary64_used: Literal[True]
    exact_b218_compact_layer_used: Literal[False]
    b227_compact_layer_theorem_applied: Literal[False]
    outward_interval_arithmetic_used: Literal[False]
    infinite_fourier_tail_bound_certified: Literal[False]
    full_infinite_residual_certified: Literal[False]
    full_feshbach_residual_certified: Literal[False]
    normalized_infinite_sequence_constructed: Literal[False]
    current_adjoint_kernel_decided: Literal[False]
    external_source_compatibility_decided: Literal[False]
    stationary_root_constructed: Literal[False]
    trajectory_controlled: Literal[False]
    navier_stokes_regularity_proved: Literal[False]
    clay_problem_solved: Literal[False]
    literature_novelty_claimed: Literal[False]


class B238Payload(_B238Model):
    configuration: B238Configuration
    baseline_schema_version: Literal["b237-vertical-grid-replay-v1"]
    baseline_verdict: Literal["RECONNAISSANCE_ONLY"]
    baseline_payload_sha256: Sha256Digest
    baseline_ny13_nz64_row_sha256: Sha256Digest
    phase: b234.PhaseDiagnostics
    cutoffs: tuple[
        b235.CutoffResult,
        b235.CutoffResult,
        b235.CutoffResult,
        b235.CutoffResult,
        b235.CutoffResult,
    ]
    comparisons: tuple[
        ConsecutiveCutoffComparison,
        ConsecutiveCutoffComparison,
        ConsecutiveCutoffComparison,
        ConsecutiveCutoffComparison,
    ]
    exact_b237_baseline_reproduced: Literal[True]
    final_vertical_residual_to_baseline_ratio: NonnegativeFloat
    final_total_residual_to_baseline_ratio: NonnegativeFloat
    vertical_cutoff_coherence_passed: bool
    truth: TruthBoundary

    @model_validator(mode="after")
    def payload_reconstructs(self: Self) -> Self:
        if self.baseline_payload_sha256 != CANONICAL_B237_PAYLOAD_SHA256:
            raise ValueError("B238 requires the sealed canonical B237 payload")
        observed_cutoffs = tuple(
            (row.maximum_y_frequency, row.maximum_z_frequency) for row in self.cutoffs
        )
        if observed_cutoffs != canonical_cutoffs():
            raise ValueError("the B238 payload does not contain its canonical five rows")
        if any(
            row.residual.fft_vertical_grid != self.configuration.vertical_grid
            for row in self.cutoffs
        ):
            raise ValueError("the B238 rows do not use the canonical 8192-point FFT grid")
        if (
            self.baseline_ny13_nz64_row_sha256 != CANONICAL_B237_NY13_NZ64_ROW_SHA256
            or _row_digest(self.cutoffs[0]) != CANONICAL_B237_NY13_NZ64_ROW_SHA256
        ):
            raise ValueError("the B238 first row does not match the sealed B237 row digest")
        expected_comparisons = tuple(
            _cutoff_comparison(left, right) for left, right in pairwise(self.cutoffs)
        )
        if self.comparisons != expected_comparisons:
            raise ValueError("the B238 consecutive comparisons do not reconstruct")
        final_vertical_ratio, final_total_ratio = _final_residual_ratios(self.cutoffs)
        if not isclose(
            self.final_vertical_residual_to_baseline_ratio,
            final_vertical_ratio,
            rel_tol=5e-15,
            abs_tol=1e-30,
        ):
            raise ValueError("the B238 final vertical-residual ratio does not reconstruct")
        if not isclose(
            self.final_total_residual_to_baseline_ratio,
            final_total_ratio,
            rel_tol=5e-15,
            abs_tol=1e-30,
        ):
            raise ValueError("the B238 final total-residual ratio does not reconstruct")
        expected_pass = _coherence_gate_passes(
            self.configuration,
            self.cutoffs,
            self.comparisons,
            self.exact_b237_baseline_reproduced,
        )
        if self.vertical_cutoff_coherence_passed != expected_pass:
            raise ValueError("the B238 vertical-cutoff coherence verdict does not reconstruct")
        return self


class B238VerticalCutoffReplayReport(_B238Model):
    schema_version: Literal["b238-vertical-cutoff-replay-v1"]
    verdict: Literal["RECONNAISSANCE_ONLY"]
    payload: B238Payload
    payload_sha256: Sha256Digest

    @model_validator(mode="after")
    def digest_reconstructs(self: Self) -> Self:
        observed = hashlib.sha256(self.payload.model_dump_json().encode()).hexdigest()
        if observed != self.payload_sha256:
            raise ValueError("the B238 reconnaissance digest does not reconstruct")
        return self


def canonical_thresholds() -> B238Thresholds:
    return B238Thresholds(
        low_vector_overlap_defect=LOW_VECTOR_OVERLAP_DEFECT_THRESHOLD,
        common_high_overlap_defect=COMMON_HIGH_OVERLAP_DEFECT_THRESHOLD,
        nested_full_overlap_defect=NESTED_FULL_OVERLAP_DEFECT_THRESHOLD,
        retained_relative_defect=RETAINED_RELATIVE_DEFECT_THRESHOLD,
        admitted_shell_energy_fraction=ADMITTED_SHELL_ENERGY_FRACTION_THRESHOLD,
        candidate_norm_relative_change=CANDIDATE_NORM_RELATIVE_CHANGE_THRESHOLD,
        high_block_solve_residual=HIGH_BLOCK_SOLVE_RESIDUAL_THRESHOLD,
        finite_to_fft_action_defect=FINITE_TO_FFT_ACTION_DEFECT_THRESHOLD,
        final_vertical_residual_ratio=FINAL_VERTICAL_RESIDUAL_RATIO_THRESHOLD,
        final_total_residual_ratio=FINAL_TOTAL_RESIDUAL_RATIO_THRESHOLD,
    )


def canonical_configuration() -> B238Configuration:
    return B238Configuration(
        heat_time=b234.HEAT_TIME,
        delta=b234.DELTA,
        beta=b234.BETA,
        spectral_value=b234.SPECTRAL_VALUE,
        phase_center=b234.PHASE_CENTER,
        sine_terms=b234.SINE_TERMS,
        vertical_grid=VERTICAL_GRID,
        horizontal_padding=HORIZONTAL_PADDING,
        nyquist_edge_width=NYQUIST_EDGE_WIDTH,
        fixed_maximum_y_frequency=FIXED_MAXIMUM_Y_FREQUENCY,
        z_cutoffs=Z_CUTOFFS,
        thresholds=canonical_thresholds(),
    )


def canonical_cutoffs() -> tuple[
    tuple[int, int],
    tuple[int, int],
    tuple[int, int],
    tuple[int, int],
    tuple[int, int],
]:
    return (
        (FIXED_MAXIMUM_Y_FREQUENCY, Z_CUTOFFS[0]),
        (FIXED_MAXIMUM_Y_FREQUENCY, Z_CUTOFFS[1]),
        (FIXED_MAXIMUM_Y_FREQUENCY, Z_CUTOFFS[2]),
        (FIXED_MAXIMUM_Y_FREQUENCY, Z_CUTOFFS[3]),
        (FIXED_MAXIMUM_Y_FREQUENCY, Z_CUTOFFS[4]),
    )


def _coefficient_map(
    coefficients: tuple[b235.FourierCoefficient, ...],
) -> dict[b235.PlanarMode, complex]:
    return {
        (coefficient.y_frequency, coefficient.z_frequency): complex(
            coefficient.real,
            coefficient.imaginary,
        )
        for coefficient in coefficients
    }


def _candidate_maps(
    row: b235.CutoffResult,
) -> tuple[
    dict[b235.PlanarMode, complex],
    dict[b235.PlanarMode, complex],
    dict[b235.PlanarMode, complex],
]:
    low = _coefficient_map(row.candidate.low_coefficients)
    high = _coefficient_map(row.candidate.high_coefficients)
    return low, high, low | high


def _values_on_modes(
    coefficients: dict[b235.PlanarMode, complex],
    modes: tuple[b235.PlanarMode, ...],
) -> b235.ComplexVector:
    return np.array([coefficients[mode] for mode in modes], dtype=np.complex128)


def _absolute_overlap(left: b235.ComplexVector, right: b235.ComplexVector) -> float:
    left_norm = float(np.linalg.norm(left))
    right_norm = float(np.linalg.norm(right))
    if left_norm == 0.0 or right_norm == 0.0:
        return 1.0 if left_norm == right_norm else 0.0
    overlap = float(abs(np.vdot(left, right)) / (left_norm * right_norm))
    return min(overlap, 1.0)


def _optimal_phase_retained_relative_defect(
    left: b235.ComplexVector,
    retained_right: b235.ComplexVector,
) -> float:
    left_norm = float(np.linalg.norm(left))
    if left_norm == 0.0:
        return 0.0 if float(np.linalg.norm(retained_right)) == 0.0 else float("inf")
    inner_product = np.vdot(left, retained_right)
    phase = 1.0 + 0.0j
    if abs(inner_product) > 0.0:
        phase = np.conjugate(inner_product) / abs(inner_product)
    return float(np.linalg.norm(phase * retained_right - left) / left_norm)


def _relative_change(current: float, previous: float) -> float:
    denominator = max(abs(previous), np.finfo(float).tiny)
    return abs(current - previous) / denominator


def _cutoff_comparison(
    left: b235.CutoffResult,
    right: b235.CutoffResult,
) -> ConsecutiveCutoffComparison:
    left_low, left_high, left_full = _candidate_maps(left)
    right_low, right_high, right_full = _candidate_maps(right)
    low_modes = tuple(sorted(left_low))
    if set(low_modes) != set(right_low):
        raise ValueError("the B238 low-mode censuses do not agree")
    common_high_modes = tuple(sorted(set(left_high) & set(right_high)))
    if set(common_high_modes) != set(left_high):
        raise ValueError("the B238 high-mode censuses are not nested")
    retained_modes = tuple(sorted(left_full))
    if not set(retained_modes) <= set(right_full):
        raise ValueError("the B238 full candidate censuses are not nested")
    left_low_values = _values_on_modes(left_low, low_modes)
    right_low_values = _values_on_modes(right_low, low_modes)
    left_high_values = _values_on_modes(left_high, common_high_modes)
    right_high_values = _values_on_modes(right_high, common_high_modes)
    left_retained_values = _values_on_modes(left_full, retained_modes)
    right_retained_values = _values_on_modes(right_full, retained_modes)
    admitted_modes = tuple(sorted(set(right_full) - set(left_full)))
    admitted_values = _values_on_modes(right_full, admitted_modes)
    right_full_values = _values_on_modes(right_full, tuple(sorted(right_full)))
    right_energy = max(float(np.linalg.norm(right_full_values) ** 2), np.finfo(float).tiny)
    admitted_energy_fraction = float(np.linalg.norm(admitted_values) ** 2 / right_energy)
    return ConsecutiveCutoffComparison(
        from_maximum_z_frequency=left.maximum_z_frequency,
        to_maximum_z_frequency=right.maximum_z_frequency,
        selected_parity_agrees=(
            left.reflection.selected_parity == right.reflection.selected_parity
        ),
        low_vector_absolute_overlap=_absolute_overlap(left_low_values, right_low_values),
        common_high_vector_absolute_overlap=_absolute_overlap(
            left_high_values,
            right_high_values,
        ),
        nested_full_candidate_absolute_overlap=_absolute_overlap(
            left_retained_values,
            right_retained_values,
        ),
        optimal_phase_retained_relative_defect=_optimal_phase_retained_relative_defect(
            left_retained_values,
            right_retained_values,
        ),
        admitted_shell_energy_fraction=admitted_energy_fraction,
        singular_value_relative_change=_relative_change(
            right.reflection.selected_smallest_singular_value,
            left.reflection.selected_smallest_singular_value,
        ),
        candidate_norm_relative_change=_relative_change(
            right.candidate.total_norm,
            left.candidate.total_norm,
        ),
        total_residual_relative_change=_relative_change(
            right.residual.fft_resolved_total_normalized_residual,
            left.residual.fft_resolved_total_normalized_residual,
        ),
        horizontal_residual_relative_change=_relative_change(
            right.residual.horizontal_exterior_normalized_residual,
            left.residual.horizontal_exterior_normalized_residual,
        ),
        vertical_residual_relative_change=_relative_change(
            right.residual.vertical_exterior_normalized_residual,
            left.residual.vertical_exterior_normalized_residual,
        ),
        graph_exterior_operator_norm_relative_change=_relative_change(
            right.residual.graph_exterior_operator_norm,
            left.residual.graph_exterior_operator_norm,
        ),
        cross_operator_norm_relative_change=_relative_change(
            right.residual.fft_resolved_cross_operator_norm,
            left.residual.fft_resolved_cross_operator_norm,
        ),
        b233_defect_proxy_relative_change=_relative_change(
            right.residual.fft_resolved_b233_defect_proxy,
            left.residual.fft_resolved_b233_defect_proxy,
        ),
    )


def _final_residual_ratios(
    rows: tuple[
        b235.CutoffResult,
        b235.CutoffResult,
        b235.CutoffResult,
        b235.CutoffResult,
        b235.CutoffResult,
    ],
) -> tuple[float, float]:
    baseline = rows[0].residual
    final = rows[-1].residual
    vertical_ratio = final.vertical_exterior_normalized_residual / max(
        baseline.vertical_exterior_normalized_residual,
        np.finfo(float).tiny,
    )
    total_ratio = final.fft_resolved_total_normalized_residual / max(
        baseline.fft_resolved_total_normalized_residual,
        np.finfo(float).tiny,
    )
    return vertical_ratio, total_ratio


def _coherence_gate_passes(
    configuration: B238Configuration,
    rows: tuple[
        b235.CutoffResult,
        b235.CutoffResult,
        b235.CutoffResult,
        b235.CutoffResult,
        b235.CutoffResult,
    ],
    comparisons: tuple[
        ConsecutiveCutoffComparison,
        ConsecutiveCutoffComparison,
        ConsecutiveCutoffComparison,
        ConsecutiveCutoffComparison,
    ],
    exact_baseline_reproduced: bool,
) -> bool:
    thresholds = configuration.thresholds
    row_reliability = all(
        row.high_block_solve_relative_residual < thresholds.high_block_solve_residual
        and row.residual.finite_to_fft_action_relative_defect
        < thresholds.finite_to_fft_action_defect
        for row in rows
    )
    comparison_coherence = all(
        row.selected_parity_agrees
        and 1.0 - row.low_vector_absolute_overlap < thresholds.low_vector_overlap_defect
        and 1.0 - row.common_high_vector_absolute_overlap < thresholds.common_high_overlap_defect
        and 1.0 - row.nested_full_candidate_absolute_overlap < thresholds.nested_full_overlap_defect
        and row.optimal_phase_retained_relative_defect < thresholds.retained_relative_defect
        and row.admitted_shell_energy_fraction < thresholds.admitted_shell_energy_fraction
        and row.candidate_norm_relative_change < thresholds.candidate_norm_relative_change
        for row in comparisons
    )
    final_vertical_ratio, final_total_ratio = _final_residual_ratios(rows)
    return (
        exact_baseline_reproduced
        and row_reliability
        and comparison_coherence
        and final_vertical_ratio < thresholds.final_vertical_residual_ratio
        and final_total_ratio < thresholds.final_total_residual_ratio
    )


def _row_digest(row: b235.CutoffResult) -> Sha256Digest:
    return hashlib.sha256(row.model_dump_json().encode()).hexdigest()


def _maximum_or_principal_compression(
    maximum_assembly: b234._MatrixAssembly,
    cutoff: b234.CutoffSpec,
) -> b235.MatrixCompression:
    if (
        cutoff.maximum_y_frequency == FIXED_MAXIMUM_Y_FREQUENCY
        and cutoff.maximum_z_frequency == MAXIMUM_Z_FREQUENCY
    ):
        return b235.MatrixCompression(
            modes=maximum_assembly.modes,
            matrix=maximum_assembly.matrix,
        )
    return b235.slice_principal_compression(
        maximum_assembly.modes,
        maximum_assembly.matrix,
        cutoff,
    )


def _baseline_row(
    baseline: b237.B237VerticalGridReplayReport,
) -> b235.CutoffResult:
    matches = tuple(
        comparison.replay
        for comparison in baseline.payload.cutoffs
        if (
            comparison.maximum_y_frequency,
            comparison.maximum_z_frequency,
        )
        == (FIXED_MAXIMUM_Y_FREQUENCY, Z_CUTOFFS[0])
    )
    if len(matches) != 1:
        raise ValueError("the validated B237 report does not contain one Ny=13, Nz=64 row")
    return matches[0]


def run_b238_vertical_cutoff_replay(
    configuration: B238Configuration,
    baseline_report: b237.B237VerticalGridReplayReport,
) -> B238VerticalCutoffReplayReport:
    baseline = b237.B237VerticalGridReplayReport.model_validate(
        baseline_report,
        strict=True,
    )
    if baseline.payload_sha256 != CANONICAL_B237_PAYLOAD_SHA256:
        raise ValueError("B238 requires the sealed canonical B237 payload")
    sealed_baseline_row = _baseline_row(baseline)
    profile_configuration = b234.deep_configuration()
    profile = b234._profile_samples(profile_configuration, configuration.vertical_grid)
    maximum_cutoff = b234.CutoffSpec(
        maximum_y_frequency=FIXED_MAXIMUM_Y_FREQUENCY,
        maximum_z_frequency=MAXIMUM_Z_FREQUENCY,
    )
    maximum_assembly = b234._assemble_adjoint_matrix(
        profile_configuration,
        profile,
        maximum_cutoff,
    )
    rows: list[b235.CutoffResult] = []
    for maximum_y, maximum_z in canonical_cutoffs():
        cutoff = b234.CutoffSpec(
            maximum_y_frequency=maximum_y,
            maximum_z_frequency=maximum_z,
        )
        compression = _maximum_or_principal_compression(maximum_assembly, cutoff)
        rows.append(
            b235._cutoff_result(
                configuration,
                profile.coefficients,
                compression,
                cutoff,
            )
        )
        del compression
    cutoff_rows = (rows[0], rows[1], rows[2], rows[3], rows[4])
    if cutoff_rows[0] != sealed_baseline_row:
        raise ArithmeticError("the B238 Ny=13, Nz=64 row does not exactly replay B237")
    comparisons = tuple(_cutoff_comparison(left, right) for left, right in pairwise(cutoff_rows))
    comparison_rows = (comparisons[0], comparisons[1], comparisons[2], comparisons[3])
    final_vertical_ratio, final_total_ratio = _final_residual_ratios(cutoff_rows)
    payload = B238Payload(
        configuration=configuration,
        baseline_schema_version=baseline.schema_version,
        baseline_verdict=baseline.verdict,
        baseline_payload_sha256=baseline.payload_sha256,
        baseline_ny13_nz64_row_sha256=_row_digest(sealed_baseline_row),
        phase=b234.phase_diagnostics(profile_configuration),
        cutoffs=cutoff_rows,
        comparisons=comparison_rows,
        exact_b237_baseline_reproduced=True,
        final_vertical_residual_to_baseline_ratio=final_vertical_ratio,
        final_total_residual_to_baseline_ratio=final_total_ratio,
        vertical_cutoff_coherence_passed=_coherence_gate_passes(
            configuration,
            cutoff_rows,
            comparison_rows,
            True,
        ),
        truth=TruthBoundary(
            explicit_periodic_heat_kernel_profile_used=True,
            validated_b237_baseline_used=True,
            exact_b237_ny13_nz64_row_reproduced=True,
            fixed_ny_vertical_cutoff_ladder_used=True,
            one_maximum_assembly_and_principal_slicing_used=True,
            maximum_matrix_reused_without_copy=True,
            b235_reflection_and_residual_pipeline_reused=True,
            dimension_aware_mode_keyed_comparisons_used=True,
            finite_vertical_cutoff_coherence_only=True,
            binary64_used=True,
            exact_b218_compact_layer_used=False,
            b227_compact_layer_theorem_applied=False,
            outward_interval_arithmetic_used=False,
            infinite_fourier_tail_bound_certified=False,
            full_infinite_residual_certified=False,
            full_feshbach_residual_certified=False,
            normalized_infinite_sequence_constructed=False,
            current_adjoint_kernel_decided=False,
            external_source_compatibility_decided=False,
            stationary_root_constructed=False,
            trajectory_controlled=False,
            navier_stokes_regularity_proved=False,
            clay_problem_solved=False,
            literature_novelty_claimed=False,
        ),
    )
    digest = hashlib.sha256(payload.model_dump_json().encode()).hexdigest()
    return B238VerticalCutoffReplayReport(
        schema_version="b238-vertical-cutoff-replay-v1",
        verdict=VERDICT,
        payload=payload,
        payload_sha256=digest,
    )


def run_canonical_b238_vertical_cutoff_replay(
    baseline_report: b237.B237VerticalGridReplayReport,
) -> B238VerticalCutoffReplayReport:
    return run_b238_vertical_cutoff_replay(canonical_configuration(), baseline_report)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run the binary64 B238 fixed-Ny vertical-cutoff replay."
    )
    parser.add_argument("output", type=Path)
    arguments = parser.parse_args()
    baseline = b237.B237VerticalGridReplayReport.model_validate_json(
        CANONICAL_B237_REPORT.read_text(encoding="utf-8"),
        strict=True,
    )
    report = run_canonical_b238_vertical_cutoff_replay(baseline)
    arguments.output.parent.mkdir(parents=True, exist_ok=True)
    arguments.output.write_text(report.model_dump_json(indent=2) + "\n", encoding="utf-8")
    LOGGER.info("wrote B238 replay=%s digest=%s", arguments.output, report.payload_sha256)


if __name__ == "__main__":
    main()
