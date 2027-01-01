from __future__ import annotations

import argparse
import hashlib
import logging
from fractions import Fraction
from itertools import pairwise
from math import isclose
from pathlib import Path
from typing import Annotated, Literal, Self

import numpy as np
from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.certification import b227_point_layer_resonance as b227
from ns_persistence.certification import b239_analytic_vertical_tail as b239
from ns_persistence.experiments import b234_heat_layer_adjoint_scout as b234
from ns_persistence.experiments import b235_separated_near_null_residual as b235
from ns_persistence.experiments import b238_vertical_cutoff_replay as b238
from ns_persistence.types import Sha256Digest

FiniteFloat = Annotated[float, Strict(), Field(allow_inf_nan=False)]
PositiveFloat = Annotated[float, Strict(), Field(gt=0.0, allow_inf_nan=False)]
NonnegativeFloat = Annotated[float, Strict(), Field(ge=0.0, allow_inf_nan=False)]
UnitInterval = Annotated[float, Strict(), Field(ge=0.0, le=1.0, allow_inf_nan=False)]
PositiveInteger = Annotated[int, Strict(), Field(gt=0)]

VERTICAL_GRID: Literal[8192] = 8192
HORIZONTAL_PADDING: Literal[3] = 3
NYQUIST_EDGE_WIDTH: Literal[64] = 64
FIXED_MAXIMUM_Z_FREQUENCY: Literal[128] = 128
Y_CUTOFFS: tuple[Literal[13], Literal[15], Literal[17]] = (13, 15, 17)
MAXIMUM_Y_FREQUENCY: Literal[17] = 17

MINIMUM_SELECTED_SINGULAR_GAP_RATIO = 5.0
LOW_VECTOR_OVERLAP_DEFECT_THRESHOLD = 1e-3
COMMON_HIGH_OVERLAP_DEFECT_THRESHOLD = 1e-2
NESTED_FULL_OVERLAP_DEFECT_THRESHOLD = 1e-3
RETAINED_RELATIVE_DEFECT_THRESHOLD = 0.05
ADMITTED_SHELL_ENERGY_FRACTION_THRESHOLD = 5e-4
CANDIDATE_NORM_RELATIVE_CHANGE_THRESHOLD = 5e-3
HIGH_BLOCK_SOLVE_RESIDUAL_THRESHOLD = 1e-10
FINITE_TO_FFT_ACTION_DEFECT_THRESHOLD = 1e-8
NYQUIST_EDGE_ENERGY_FRACTION_THRESHOLD = 1e-20
CONSECUTIVE_HORIZONTAL_RESIDUAL_RATIO_THRESHOLD = 0.95
CONSECUTIVE_TOTAL_RESIDUAL_RATIO_THRESHOLD = 0.95
FINAL_HORIZONTAL_RESIDUAL_RATIO_THRESHOLD = 0.85
FINAL_VERTICAL_RESIDUAL_RATIO_THRESHOLD = 2.0
FINAL_TOTAL_RESIDUAL_RATIO_THRESHOLD = 0.85
FINAL_VERTICAL_TO_TOTAL_RATIO_THRESHOLD = 0.25
ANALYTIC_VERTICAL_TAIL_UPPER = Fraction(1, 10**152)

CANONICAL_B238_PAYLOAD_SHA256: Sha256Digest = (
    "d7ed40ffa514764be0bd0a43dfd39066d1a8483336ccc0fd0364239f832e39f8"
)
CANONICAL_B238_NY13_NZ128_ROW_SHA256: Sha256Digest = (
    "434be704ffa62a54fc236507224fd439ce0de8faf7a2395a851caab099a9879a"
)
VERDICT: Literal["RECONNAISSANCE_ONLY"] = "RECONNAISSANCE_ONLY"
LOGGER = logging.getLogger(__name__)
ROOT = Path(__file__).resolve().parents[3]
CANONICAL_B238_REPORT = (
    ROOT / "research" / "runs" / "b238-vertical-cutoff-replay" / "b238-report.json"
)


def _fraction_digest(value: Fraction) -> Sha256Digest:
    canonical = f"{value.numerator}/{value.denominator}".encode()
    return hashlib.sha256(canonical).hexdigest()


class _B240Model(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        validate_default=True,
        revalidate_instances="always",
    )


class B240Thresholds(_B240Model):
    minimum_selected_singular_gap_ratio: PositiveFloat
    low_vector_overlap_defect: PositiveFloat
    common_high_overlap_defect: PositiveFloat
    nested_full_overlap_defect: PositiveFloat
    retained_relative_defect: PositiveFloat
    admitted_shell_energy_fraction: PositiveFloat
    candidate_norm_relative_change: PositiveFloat
    high_block_solve_residual: PositiveFloat
    finite_to_fft_action_defect: PositiveFloat
    nyquist_edge_energy_fraction: PositiveFloat
    consecutive_horizontal_residual_ratio: PositiveFloat
    consecutive_total_residual_ratio: PositiveFloat
    final_horizontal_residual_ratio: PositiveFloat
    final_vertical_residual_ratio: PositiveFloat
    final_total_residual_ratio: PositiveFloat
    final_vertical_to_total_ratio: PositiveFloat

    @model_validator(mode="after")
    def canonical_thresholds_hold(self: Self) -> Self:
        observed = (
            self.minimum_selected_singular_gap_ratio,
            self.low_vector_overlap_defect,
            self.common_high_overlap_defect,
            self.nested_full_overlap_defect,
            self.retained_relative_defect,
            self.admitted_shell_energy_fraction,
            self.candidate_norm_relative_change,
            self.high_block_solve_residual,
            self.finite_to_fft_action_defect,
            self.nyquist_edge_energy_fraction,
            self.consecutive_horizontal_residual_ratio,
            self.consecutive_total_residual_ratio,
            self.final_horizontal_residual_ratio,
            self.final_vertical_residual_ratio,
            self.final_total_residual_ratio,
            self.final_vertical_to_total_ratio,
        )
        expected = (
            MINIMUM_SELECTED_SINGULAR_GAP_RATIO,
            LOW_VECTOR_OVERLAP_DEFECT_THRESHOLD,
            COMMON_HIGH_OVERLAP_DEFECT_THRESHOLD,
            NESTED_FULL_OVERLAP_DEFECT_THRESHOLD,
            RETAINED_RELATIVE_DEFECT_THRESHOLD,
            ADMITTED_SHELL_ENERGY_FRACTION_THRESHOLD,
            CANDIDATE_NORM_RELATIVE_CHANGE_THRESHOLD,
            HIGH_BLOCK_SOLVE_RESIDUAL_THRESHOLD,
            FINITE_TO_FFT_ACTION_DEFECT_THRESHOLD,
            NYQUIST_EDGE_ENERGY_FRACTION_THRESHOLD,
            CONSECUTIVE_HORIZONTAL_RESIDUAL_RATIO_THRESHOLD,
            CONSECUTIVE_TOTAL_RESIDUAL_RATIO_THRESHOLD,
            FINAL_HORIZONTAL_RESIDUAL_RATIO_THRESHOLD,
            FINAL_VERTICAL_RESIDUAL_RATIO_THRESHOLD,
            FINAL_TOTAL_RESIDUAL_RATIO_THRESHOLD,
            FINAL_VERTICAL_TO_TOTAL_RATIO_THRESHOLD,
        )
        if observed != expected:
            raise ValueError("B240 requires the frozen pre-run thresholds")
        return self


class B240Configuration(_B240Model):
    heat_time: PositiveFloat
    delta: PositiveFloat
    beta: PositiveFloat
    spectral_value: PositiveFloat
    phase_center: FiniteFloat
    sine_terms: PositiveInteger
    vertical_grid: Literal[8192]
    horizontal_padding: Literal[3]
    nyquist_edge_width: Literal[64]
    fixed_maximum_z_frequency: Literal[128]
    y_cutoffs: tuple[Literal[13], Literal[15], Literal[17]]
    thresholds: B240Thresholds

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
            raise ValueError("B240 requires the canonical B234 heat-layer scaling")
        if self.sine_terms != b234.SINE_TERMS:
            raise ValueError("B240 requires the canonical B234 sine truncation")
        observed_ladder = (
            self.vertical_grid,
            self.horizontal_padding,
            self.nyquist_edge_width,
            self.fixed_maximum_z_frequency,
            self.y_cutoffs,
        )
        expected_ladder = (
            VERTICAL_GRID,
            HORIZONTAL_PADDING,
            NYQUIST_EDGE_WIDTH,
            FIXED_MAXIMUM_Z_FREQUENCY,
            Y_CUTOFFS,
        )
        if observed_ladder != expected_ladder:
            raise ValueError("B240 requires the canonical fixed-Nz horizontal ladder")
        return self


class ConsecutiveHorizontalComparison(_B240Model):
    from_maximum_y_frequency: PositiveInteger
    to_maximum_y_frequency: PositiveInteger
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
    total_residual_ratio: PositiveFloat
    horizontal_residual_ratio: PositiveFloat
    graph_exterior_operator_norm_relative_change: NonnegativeFloat
    cross_operator_norm_relative_change: NonnegativeFloat
    b233_defect_proxy_relative_change: NonnegativeFloat


class TruthBoundary(_B240Model):
    explicit_periodic_heat_kernel_profile_used: Literal[True]
    validated_b238_baseline_used: Literal[True]
    exact_b238_ny13_nz128_row_reproduced: Literal[True]
    fixed_nz_horizontal_cutoff_ladder_used: Literal[True]
    one_maximum_assembly_and_principal_slicing_used: Literal[True]
    maximum_matrix_reused_without_copy: Literal[True]
    b235_reflection_and_residual_pipeline_reused: Literal[True]
    dimension_aware_mode_keyed_comparisons_used: Literal[True]
    finite_horizontal_cutoff_coherence_only: Literal[True]
    pilot_informed_thresholds_frozen_before_canonical_replay: Literal[True]
    binary64_used: Literal[True]
    b239_tail_theorem_silently_extended_to_larger_ny: Literal[False]
    b239_rational_tail_formula_recomputed_at_ny17: Literal[True]
    outward_interval_arithmetic_used: Literal[False]
    infinite_fourier_tail_bound_for_every_b240_row_certified: Literal[True]
    full_infinite_residual_certified: Literal[False]
    normalized_cofinal_sequence_constructed: Literal[False]
    current_adjoint_kernel_decided: Literal[False]
    external_source_compatibility_decided: Literal[False]
    stationary_root_constructed: Literal[False]
    trajectory_controlled: Literal[False]
    navier_stokes_regularity_proved: Literal[False]
    clay_problem_solved: Literal[False]
    literature_novelty_claimed: Literal[False]


class B240Payload(_B240Model):
    configuration: B240Configuration
    baseline_schema_version: Literal["b238-vertical-cutoff-replay-v1"]
    baseline_verdict: Literal["RECONNAISSANCE_ONLY"]
    baseline_payload_sha256: Sha256Digest
    baseline_ny13_nz128_row_sha256: Sha256Digest
    phase: b234.PhaseDiagnostics
    cutoffs: tuple[b235.CutoffResult, b235.CutoffResult, b235.CutoffResult]
    comparisons: tuple[ConsecutiveHorizontalComparison, ConsecutiveHorizontalComparison]
    exact_b238_baseline_reproduced: Literal[True]
    maximum_cutoff_analytic_vertical_tail_sha256: Sha256Digest
    analytic_vertical_tail_upper: b227.ExactRational
    final_horizontal_residual_to_baseline_ratio: NonnegativeFloat
    final_vertical_residual_to_baseline_ratio: NonnegativeFloat
    final_total_residual_to_baseline_ratio: NonnegativeFloat
    final_vertical_to_total_residual_ratio: NonnegativeFloat
    horizontal_cutoff_coherence_passed: bool
    truth: TruthBoundary

    @model_validator(mode="after")
    def payload_reconstructs(self: Self) -> Self:
        if self.baseline_payload_sha256 != CANONICAL_B238_PAYLOAD_SHA256:
            raise ValueError("B240 requires the sealed canonical B238 payload")
        observed_cutoffs = tuple(
            (row.maximum_y_frequency, row.maximum_z_frequency) for row in self.cutoffs
        )
        if observed_cutoffs != canonical_cutoffs():
            raise ValueError("the B240 payload does not contain its canonical rows")
        if any(
            row.residual.fft_vertical_grid != self.configuration.vertical_grid
            for row in self.cutoffs
        ):
            raise ValueError("the B240 rows do not use the canonical 8192-point FFT grid")
        if (
            self.baseline_ny13_nz128_row_sha256 != CANONICAL_B238_NY13_NZ128_ROW_SHA256
            or _row_digest(self.cutoffs[0]) != CANONICAL_B238_NY13_NZ128_ROW_SHA256
        ):
            raise ValueError("the B240 first row does not match the sealed B238 row")
        maximum_tail = b239.normalized_vertical_tail_upper_for(MAXIMUM_Y_FREQUENCY)
        if self.maximum_cutoff_analytic_vertical_tail_sha256 != _fraction_digest(maximum_tail):
            raise ValueError("the B240 maximum analytic-tail digest does not reconstruct")
        if self.analytic_vertical_tail_upper.as_fraction() != ANALYTIC_VERTICAL_TAIL_UPPER:
            raise ValueError("the B240 analytic-tail cap drifted")
        if maximum_tail >= ANALYTIC_VERTICAL_TAIL_UPPER:
            raise ValueError("the B240 analytic vertical-tail gate did not close")
        expected_comparisons = tuple(
            _cutoff_comparison(left, right) for left, right in pairwise(self.cutoffs)
        )
        if self.comparisons != expected_comparisons:
            raise ValueError("the B240 consecutive comparisons do not reconstruct")
        horizontal_ratio, vertical_ratio, total_ratio, vertical_share = _final_residual_ratios(
            self.cutoffs
        )
        observed_ratios = (
            self.final_horizontal_residual_to_baseline_ratio,
            self.final_vertical_residual_to_baseline_ratio,
            self.final_total_residual_to_baseline_ratio,
            self.final_vertical_to_total_residual_ratio,
        )
        expected_ratios = (horizontal_ratio, vertical_ratio, total_ratio, vertical_share)
        if any(
            not isclose(observed, expected, rel_tol=5e-15, abs_tol=1e-30)
            for observed, expected in zip(observed_ratios, expected_ratios, strict=True)
        ):
            raise ValueError("the B240 final residual ratios do not reconstruct")
        expected_pass = _coherence_gate_passes(
            self.configuration,
            self.cutoffs,
            self.comparisons,
            self.exact_b238_baseline_reproduced,
        )
        if self.horizontal_cutoff_coherence_passed != expected_pass:
            raise ValueError("the B240 horizontal-cutoff verdict does not reconstruct")
        return self


class B240HorizontalCutoffReplayReport(_B240Model):
    schema_version: Literal["b240-horizontal-cutoff-replay-v1"]
    verdict: Literal["RECONNAISSANCE_ONLY"]
    payload: B240Payload
    payload_sha256: Sha256Digest

    @model_validator(mode="after")
    def digest_reconstructs(self: Self) -> Self:
        observed = hashlib.sha256(self.payload.model_dump_json().encode()).hexdigest()
        if observed != self.payload_sha256:
            raise ValueError("the B240 reconnaissance digest does not reconstruct")
        return self


def canonical_thresholds() -> B240Thresholds:
    return B240Thresholds(
        minimum_selected_singular_gap_ratio=MINIMUM_SELECTED_SINGULAR_GAP_RATIO,
        low_vector_overlap_defect=LOW_VECTOR_OVERLAP_DEFECT_THRESHOLD,
        common_high_overlap_defect=COMMON_HIGH_OVERLAP_DEFECT_THRESHOLD,
        nested_full_overlap_defect=NESTED_FULL_OVERLAP_DEFECT_THRESHOLD,
        retained_relative_defect=RETAINED_RELATIVE_DEFECT_THRESHOLD,
        admitted_shell_energy_fraction=ADMITTED_SHELL_ENERGY_FRACTION_THRESHOLD,
        candidate_norm_relative_change=CANDIDATE_NORM_RELATIVE_CHANGE_THRESHOLD,
        high_block_solve_residual=HIGH_BLOCK_SOLVE_RESIDUAL_THRESHOLD,
        finite_to_fft_action_defect=FINITE_TO_FFT_ACTION_DEFECT_THRESHOLD,
        nyquist_edge_energy_fraction=NYQUIST_EDGE_ENERGY_FRACTION_THRESHOLD,
        consecutive_horizontal_residual_ratio=CONSECUTIVE_HORIZONTAL_RESIDUAL_RATIO_THRESHOLD,
        consecutive_total_residual_ratio=CONSECUTIVE_TOTAL_RESIDUAL_RATIO_THRESHOLD,
        final_horizontal_residual_ratio=FINAL_HORIZONTAL_RESIDUAL_RATIO_THRESHOLD,
        final_vertical_residual_ratio=FINAL_VERTICAL_RESIDUAL_RATIO_THRESHOLD,
        final_total_residual_ratio=FINAL_TOTAL_RESIDUAL_RATIO_THRESHOLD,
        final_vertical_to_total_ratio=FINAL_VERTICAL_TO_TOTAL_RATIO_THRESHOLD,
    )


def canonical_configuration() -> B240Configuration:
    return B240Configuration(
        heat_time=b234.HEAT_TIME,
        delta=b234.DELTA,
        beta=b234.BETA,
        spectral_value=b234.SPECTRAL_VALUE,
        phase_center=b234.PHASE_CENTER,
        sine_terms=b234.SINE_TERMS,
        vertical_grid=VERTICAL_GRID,
        horizontal_padding=HORIZONTAL_PADDING,
        nyquist_edge_width=NYQUIST_EDGE_WIDTH,
        fixed_maximum_z_frequency=FIXED_MAXIMUM_Z_FREQUENCY,
        y_cutoffs=Y_CUTOFFS,
        thresholds=canonical_thresholds(),
    )


def canonical_cutoffs() -> tuple[
    tuple[Literal[13], Literal[128]],
    tuple[Literal[15], Literal[128]],
    tuple[Literal[17], Literal[128]],
]:
    return (
        (Y_CUTOFFS[0], FIXED_MAXIMUM_Z_FREQUENCY),
        (Y_CUTOFFS[1], FIXED_MAXIMUM_Z_FREQUENCY),
        (Y_CUTOFFS[2], FIXED_MAXIMUM_Z_FREQUENCY),
    )


def _cutoff_comparison(
    left: b235.CutoffResult,
    right: b235.CutoffResult,
) -> ConsecutiveHorizontalComparison:
    left_low, left_high, left_full = b238._candidate_maps(left)
    right_low, right_high, right_full = b238._candidate_maps(right)
    low_modes = tuple(sorted(left_low))
    if set(low_modes) != set(right_low):
        raise ValueError("the B240 low-mode censuses do not agree")
    common_high_modes = tuple(sorted(set(left_high) & set(right_high)))
    if set(common_high_modes) != set(left_high):
        raise ValueError("the B240 high-mode censuses are not nested")
    retained_modes = tuple(sorted(left_full))
    if not set(retained_modes) <= set(right_full):
        raise ValueError("the B240 full candidate censuses are not nested")
    left_low_values = b238._values_on_modes(left_low, low_modes)
    right_low_values = b238._values_on_modes(right_low, low_modes)
    left_high_values = b238._values_on_modes(left_high, common_high_modes)
    right_high_values = b238._values_on_modes(right_high, common_high_modes)
    left_retained_values = b238._values_on_modes(left_full, retained_modes)
    right_retained_values = b238._values_on_modes(right_full, retained_modes)
    admitted_modes = tuple(sorted(set(right_full) - set(left_full)))
    admitted_values = b238._values_on_modes(right_full, admitted_modes)
    right_full_values = b238._values_on_modes(right_full, tuple(sorted(right_full)))
    right_energy = max(float(np.linalg.norm(right_full_values) ** 2), np.finfo(float).tiny)
    admitted_energy_fraction = float(np.linalg.norm(admitted_values) ** 2 / right_energy)
    return ConsecutiveHorizontalComparison(
        from_maximum_y_frequency=left.maximum_y_frequency,
        to_maximum_y_frequency=right.maximum_y_frequency,
        selected_parity_agrees=(
            left.reflection.selected_parity == right.reflection.selected_parity
        ),
        low_vector_absolute_overlap=b238._absolute_overlap(left_low_values, right_low_values),
        common_high_vector_absolute_overlap=b238._absolute_overlap(
            left_high_values,
            right_high_values,
        ),
        nested_full_candidate_absolute_overlap=b238._absolute_overlap(
            left_retained_values,
            right_retained_values,
        ),
        optimal_phase_retained_relative_defect=b238._optimal_phase_retained_relative_defect(
            left_retained_values,
            right_retained_values,
        ),
        admitted_shell_energy_fraction=admitted_energy_fraction,
        singular_value_relative_change=b238._relative_change(
            right.reflection.selected_smallest_singular_value,
            left.reflection.selected_smallest_singular_value,
        ),
        candidate_norm_relative_change=b238._relative_change(
            right.candidate.total_norm,
            left.candidate.total_norm,
        ),
        total_residual_relative_change=b238._relative_change(
            right.residual.fft_resolved_total_normalized_residual,
            left.residual.fft_resolved_total_normalized_residual,
        ),
        horizontal_residual_relative_change=b238._relative_change(
            right.residual.horizontal_exterior_normalized_residual,
            left.residual.horizontal_exterior_normalized_residual,
        ),
        vertical_residual_relative_change=b238._relative_change(
            right.residual.vertical_exterior_normalized_residual,
            left.residual.vertical_exterior_normalized_residual,
        ),
        total_residual_ratio=(
            right.residual.fft_resolved_total_normalized_residual
            / max(
                left.residual.fft_resolved_total_normalized_residual,
                np.finfo(float).tiny,
            )
        ),
        horizontal_residual_ratio=(
            right.residual.horizontal_exterior_normalized_residual
            / max(
                left.residual.horizontal_exterior_normalized_residual,
                np.finfo(float).tiny,
            )
        ),
        graph_exterior_operator_norm_relative_change=b238._relative_change(
            right.residual.graph_exterior_operator_norm,
            left.residual.graph_exterior_operator_norm,
        ),
        cross_operator_norm_relative_change=b238._relative_change(
            right.residual.fft_resolved_cross_operator_norm,
            left.residual.fft_resolved_cross_operator_norm,
        ),
        b233_defect_proxy_relative_change=b238._relative_change(
            right.residual.fft_resolved_b233_defect_proxy,
            left.residual.fft_resolved_b233_defect_proxy,
        ),
    )


def _final_residual_ratios(
    rows: tuple[b235.CutoffResult, b235.CutoffResult, b235.CutoffResult],
) -> tuple[float, float, float, float]:
    baseline = rows[0].residual
    final = rows[-1].residual
    horizontal_ratio = final.horizontal_exterior_normalized_residual / max(
        baseline.horizontal_exterior_normalized_residual,
        np.finfo(float).tiny,
    )
    vertical_ratio = final.vertical_exterior_normalized_residual / max(
        baseline.vertical_exterior_normalized_residual,
        np.finfo(float).tiny,
    )
    total_ratio = final.fft_resolved_total_normalized_residual / max(
        baseline.fft_resolved_total_normalized_residual,
        np.finfo(float).tiny,
    )
    vertical_share = final.vertical_exterior_normalized_residual / max(
        final.fft_resolved_total_normalized_residual,
        np.finfo(float).tiny,
    )
    return horizontal_ratio, vertical_ratio, total_ratio, vertical_share


def _coherence_gate_passes(
    configuration: B240Configuration,
    rows: tuple[b235.CutoffResult, b235.CutoffResult, b235.CutoffResult],
    comparisons: tuple[ConsecutiveHorizontalComparison, ConsecutiveHorizontalComparison],
    exact_baseline_reproduced: bool,
) -> bool:
    thresholds = configuration.thresholds
    row_reliability = all(
        row.reflection.selected_parity == "odd_y"
        and row.reflection.selected_second_to_first_gap_ratio
        > thresholds.minimum_selected_singular_gap_ratio
        and row.high_block_solve_relative_residual < thresholds.high_block_solve_residual
        and row.residual.finite_to_fft_action_relative_defect
        < thresholds.finite_to_fft_action_defect
        and row.residual.nyquist_edge_exterior_energy_fraction
        < thresholds.nyquist_edge_energy_fraction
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
        and row.horizontal_residual_ratio < thresholds.consecutive_horizontal_residual_ratio
        and row.total_residual_ratio < thresholds.consecutive_total_residual_ratio
        for row in comparisons
    )
    horizontal_ratio, vertical_ratio, total_ratio, vertical_share = _final_residual_ratios(rows)
    return (
        exact_baseline_reproduced
        and row_reliability
        and comparison_coherence
        and horizontal_ratio < thresholds.final_horizontal_residual_ratio
        and vertical_ratio < thresholds.final_vertical_residual_ratio
        and total_ratio < thresholds.final_total_residual_ratio
        and vertical_share < thresholds.final_vertical_to_total_ratio
    )


def _row_digest(row: b235.CutoffResult) -> Sha256Digest:
    return hashlib.sha256(row.model_dump_json().encode()).hexdigest()


def _maximum_or_principal_compression(
    maximum_assembly: b234._MatrixAssembly,
    cutoff: b234.CutoffSpec,
) -> b235.MatrixCompression:
    if (
        cutoff.maximum_y_frequency == MAXIMUM_Y_FREQUENCY
        and cutoff.maximum_z_frequency == FIXED_MAXIMUM_Z_FREQUENCY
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


def _baseline_row(baseline: b238.B238VerticalCutoffReplayReport) -> b235.CutoffResult:
    matches = tuple(
        row
        for row in baseline.payload.cutoffs
        if (row.maximum_y_frequency, row.maximum_z_frequency)
        == (Y_CUTOFFS[0], FIXED_MAXIMUM_Z_FREQUENCY)
    )
    if len(matches) != 1:
        raise ValueError("the validated B238 report does not contain one Ny=13, Nz=128 row")
    return matches[0]


def run_b240_horizontal_cutoff_replay(
    configuration: B240Configuration,
    baseline_report: b238.B238VerticalCutoffReplayReport,
) -> B240HorizontalCutoffReplayReport:
    baseline = b238.B238VerticalCutoffReplayReport.model_validate(
        baseline_report,
        strict=True,
    )
    if baseline.payload_sha256 != CANONICAL_B238_PAYLOAD_SHA256:
        raise ValueError("B240 requires the sealed canonical B238 payload")
    sealed_baseline_row = _baseline_row(baseline)
    profile_configuration = b234.deep_configuration()
    profile = b234._profile_samples(profile_configuration, configuration.vertical_grid)
    maximum_cutoff = b234.CutoffSpec(
        maximum_y_frequency=MAXIMUM_Y_FREQUENCY,
        maximum_z_frequency=FIXED_MAXIMUM_Z_FREQUENCY,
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
    cutoff_rows = (rows[0], rows[1], rows[2])
    if cutoff_rows[0] != sealed_baseline_row:
        raise ArithmeticError("the B240 Ny=13, Nz=128 row does not exactly replay B238")
    comparisons = tuple(_cutoff_comparison(left, right) for left, right in pairwise(cutoff_rows))
    comparison_rows = (comparisons[0], comparisons[1])
    horizontal_ratio, vertical_ratio, total_ratio, vertical_share = _final_residual_ratios(
        cutoff_rows
    )
    payload = B240Payload(
        configuration=configuration,
        baseline_schema_version=baseline.schema_version,
        baseline_verdict=baseline.verdict,
        baseline_payload_sha256=baseline.payload_sha256,
        baseline_ny13_nz128_row_sha256=_row_digest(sealed_baseline_row),
        phase=b234.phase_diagnostics(profile_configuration),
        cutoffs=cutoff_rows,
        comparisons=comparison_rows,
        exact_b238_baseline_reproduced=True,
        maximum_cutoff_analytic_vertical_tail_sha256=_fraction_digest(
            b239.normalized_vertical_tail_upper_for(MAXIMUM_Y_FREQUENCY)
        ),
        analytic_vertical_tail_upper=b227.ExactRational.from_fraction(ANALYTIC_VERTICAL_TAIL_UPPER),
        final_horizontal_residual_to_baseline_ratio=horizontal_ratio,
        final_vertical_residual_to_baseline_ratio=vertical_ratio,
        final_total_residual_to_baseline_ratio=total_ratio,
        final_vertical_to_total_residual_ratio=vertical_share,
        horizontal_cutoff_coherence_passed=_coherence_gate_passes(
            configuration,
            cutoff_rows,
            comparison_rows,
            True,
        ),
        truth=TruthBoundary(
            explicit_periodic_heat_kernel_profile_used=True,
            validated_b238_baseline_used=True,
            exact_b238_ny13_nz128_row_reproduced=True,
            fixed_nz_horizontal_cutoff_ladder_used=True,
            one_maximum_assembly_and_principal_slicing_used=True,
            maximum_matrix_reused_without_copy=True,
            b235_reflection_and_residual_pipeline_reused=True,
            dimension_aware_mode_keyed_comparisons_used=True,
            finite_horizontal_cutoff_coherence_only=True,
            pilot_informed_thresholds_frozen_before_canonical_replay=True,
            binary64_used=True,
            b239_tail_theorem_silently_extended_to_larger_ny=False,
            b239_rational_tail_formula_recomputed_at_ny17=True,
            outward_interval_arithmetic_used=False,
            infinite_fourier_tail_bound_for_every_b240_row_certified=True,
            full_infinite_residual_certified=False,
            normalized_cofinal_sequence_constructed=False,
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
    return B240HorizontalCutoffReplayReport(
        schema_version="b240-horizontal-cutoff-replay-v1",
        verdict=VERDICT,
        payload=payload,
        payload_sha256=digest,
    )


def run_canonical_b240_horizontal_cutoff_replay(
    baseline_report: b238.B238VerticalCutoffReplayReport,
) -> B240HorizontalCutoffReplayReport:
    return run_b240_horizontal_cutoff_replay(canonical_configuration(), baseline_report)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run the binary64 B240 fixed-Nz horizontal-cutoff replay."
    )
    parser.add_argument("output", type=Path)
    arguments = parser.parse_args()
    baseline = b238.B238VerticalCutoffReplayReport.model_validate_json(
        CANONICAL_B238_REPORT.read_text(encoding="utf-8"),
        strict=True,
    )
    report = run_canonical_b240_horizontal_cutoff_replay(baseline)
    arguments.output.parent.mkdir(parents=True, exist_ok=True)
    arguments.output.write_text(report.model_dump_json(indent=2) + "\n", encoding="utf-8")
    LOGGER.info("wrote B240 replay=%s digest=%s", arguments.output, report.payload_sha256)


if __name__ == "__main__":
    main()
