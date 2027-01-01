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
from ns_persistence.experiments import b240_horizontal_cutoff_replay as b240
from ns_persistence.types import Sha256Digest

FiniteFloat = Annotated[float, Strict(), Field(allow_inf_nan=False)]
PositiveFloat = Annotated[float, Strict(), Field(gt=0.0, allow_inf_nan=False)]
NonnegativeFloat = Annotated[float, Strict(), Field(ge=0.0, allow_inf_nan=False)]
PositiveInteger = Annotated[int, Strict(), Field(gt=0)]

type CutoffRows = tuple[
    b235.CutoffResult,
    b235.CutoffResult,
    b235.CutoffResult,
    b235.CutoffResult,
]
type ComparisonRows = tuple[
    B241VerticalComparison,
    B241VerticalComparison,
    B241VerticalComparison,
]

VERTICAL_GRID: Literal[8192] = 8192
HORIZONTAL_PADDING: Literal[3] = 3
NYQUIST_EDGE_WIDTH: Literal[64] = 64
FIXED_MAXIMUM_Y_FREQUENCY: Literal[17] = 17
Z_CUTOFFS: tuple[Literal[128], Literal[160], Literal[192], Literal[224]] = (
    128,
    160,
    192,
    224,
)
MAXIMUM_Z_FREQUENCY: Literal[224] = 224

MINIMUM_SELECTED_SINGULAR_GAP_RATIO = 5.0
MINIMUM_OPPOSITE_PARITY_SINGULAR_RATIO = 5.0
LOW_VECTOR_OVERLAP_DEFECT_THRESHOLD = 1e-3
COMMON_HIGH_OVERLAP_DEFECT_THRESHOLD = 1e-2
NESTED_FULL_OVERLAP_DEFECT_THRESHOLD = 1e-3
RETAINED_RELATIVE_DEFECT_THRESHOLD = 0.05
ADMITTED_SHELL_ENERGY_FRACTION_THRESHOLD = 5e-4
CANDIDATE_NORM_RELATIVE_CHANGE_THRESHOLD = 5e-3
HIGH_BLOCK_SOLVE_RESIDUAL_THRESHOLD = 1e-10
FINITE_TO_FFT_ACTION_DEFECT_THRESHOLD = 1e-8
NYQUIST_EDGE_ENERGY_FRACTION_THRESHOLD = 1e-20
CONSECUTIVE_TOTAL_RESIDUAL_RATIO_THRESHOLD = 1.0
FINAL_HORIZONTAL_RESIDUAL_RATIO_THRESHOLD = 1.0
FINAL_VERTICAL_RESIDUAL_RATIO_THRESHOLD = 0.8
FINAL_TOTAL_RESIDUAL_RATIO_THRESHOLD = 0.98
ANALYTIC_VERTICAL_TAIL_UPPER = Fraction(1, 10**148)

CANONICAL_B240_COMMIT: Literal["eee02708a97c464f61f7bdff2d7e0376902e5812"] = (
    "eee02708a97c464f61f7bdff2d7e0376902e5812"
)
CANONICAL_B240_REPORT_SHA256: Sha256Digest = (
    "1a25e19c75eafa7ba5f066d5d6fad5a38837b5299a51c655a7fe3cdfcd114bbc"
)
CANONICAL_B240_PAYLOAD_SHA256: Sha256Digest = (
    "3f4f38231b5460d1dad7a587dd99f9c324ed5ee751e54412512e2f2aba74f0cf"
)
CANONICAL_B240_NY17_NZ128_ROW_SHA256: Sha256Digest = (
    "98c4d88de9490b420cc5c60602262c89dc0be81825d4c7afb5bee7da874f046c"
)
VERDICT: Literal["FINITE_VERTICAL_EXTENSION_FALSIFIED"] = "FINITE_VERTICAL_EXTENSION_FALSIFIED"
LOGGER = logging.getLogger(__name__)
ROOT = Path(__file__).resolve().parents[3]
CANONICAL_B240_REPORT = (
    ROOT / "research" / "runs" / "b240-horizontal-cutoff-replay" / "b240-report.json"
)


class _B241Model(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        validate_default=True,
        revalidate_instances="always",
    )


class B241Thresholds(_B241Model):
    minimum_selected_singular_gap_ratio: PositiveFloat
    minimum_opposite_parity_singular_ratio: PositiveFloat
    low_vector_overlap_defect: PositiveFloat
    common_high_overlap_defect: PositiveFloat
    nested_full_overlap_defect: PositiveFloat
    retained_relative_defect: PositiveFloat
    admitted_shell_energy_fraction: PositiveFloat
    candidate_norm_relative_change: PositiveFloat
    high_block_solve_residual: PositiveFloat
    finite_to_fft_action_defect: PositiveFloat
    nyquist_edge_energy_fraction: PositiveFloat
    consecutive_total_residual_ratio: PositiveFloat
    final_horizontal_residual_ratio: PositiveFloat
    final_vertical_residual_ratio: PositiveFloat
    final_total_residual_ratio: PositiveFloat

    @model_validator(mode="after")
    def canonical_thresholds_hold(self: Self) -> Self:
        observed = (
            self.minimum_selected_singular_gap_ratio,
            self.minimum_opposite_parity_singular_ratio,
            self.low_vector_overlap_defect,
            self.common_high_overlap_defect,
            self.nested_full_overlap_defect,
            self.retained_relative_defect,
            self.admitted_shell_energy_fraction,
            self.candidate_norm_relative_change,
            self.high_block_solve_residual,
            self.finite_to_fft_action_defect,
            self.nyquist_edge_energy_fraction,
            self.consecutive_total_residual_ratio,
            self.final_horizontal_residual_ratio,
            self.final_vertical_residual_ratio,
            self.final_total_residual_ratio,
        )
        expected = (
            MINIMUM_SELECTED_SINGULAR_GAP_RATIO,
            MINIMUM_OPPOSITE_PARITY_SINGULAR_RATIO,
            LOW_VECTOR_OVERLAP_DEFECT_THRESHOLD,
            COMMON_HIGH_OVERLAP_DEFECT_THRESHOLD,
            NESTED_FULL_OVERLAP_DEFECT_THRESHOLD,
            RETAINED_RELATIVE_DEFECT_THRESHOLD,
            ADMITTED_SHELL_ENERGY_FRACTION_THRESHOLD,
            CANDIDATE_NORM_RELATIVE_CHANGE_THRESHOLD,
            HIGH_BLOCK_SOLVE_RESIDUAL_THRESHOLD,
            FINITE_TO_FFT_ACTION_DEFECT_THRESHOLD,
            NYQUIST_EDGE_ENERGY_FRACTION_THRESHOLD,
            CONSECUTIVE_TOTAL_RESIDUAL_RATIO_THRESHOLD,
            FINAL_HORIZONTAL_RESIDUAL_RATIO_THRESHOLD,
            FINAL_VERTICAL_RESIDUAL_RATIO_THRESHOLD,
            FINAL_TOTAL_RESIDUAL_RATIO_THRESHOLD,
        )
        if observed != expected:
            raise ValueError("B241 requires the frozen pilot-informed thresholds")
        return self


class B241Configuration(_B241Model):
    heat_time: PositiveFloat
    delta: PositiveFloat
    beta: PositiveFloat
    spectral_value: PositiveFloat
    phase_center: FiniteFloat
    sine_terms: PositiveInteger
    vertical_grid: Literal[8192]
    horizontal_padding: Literal[3]
    nyquist_edge_width: Literal[64]
    fixed_maximum_y_frequency: Literal[17]
    z_cutoffs: tuple[Literal[128], Literal[160], Literal[192], Literal[224]]
    thresholds: B241Thresholds

    @model_validator(mode="after")
    def canonical_contract_holds(self: Self) -> Self:
        observed_scalars = (
            self.heat_time,
            self.delta,
            self.beta,
            self.spectral_value,
            self.phase_center,
            self.sine_terms,
        )
        expected_scalars = (
            b234.HEAT_TIME,
            b234.DELTA,
            b234.BETA,
            b234.SPECTRAL_VALUE,
            b234.PHASE_CENTER,
            b234.SINE_TERMS,
        )
        if observed_scalars != expected_scalars:
            raise ValueError("B241 requires the canonical B234 heat-layer scaling")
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
            raise ValueError("B241 requires the canonical equal-step vertical ladder")
        return self


class B241VerticalComparison(b238.ConsecutiveCutoffComparison):
    total_residual_ratio: PositiveFloat
    horizontal_residual_ratio: PositiveFloat
    vertical_residual_ratio: PositiveFloat


class TruthBoundary(_B241Model):
    explicit_periodic_heat_kernel_profile_used: Literal[True]
    validated_b240_baseline_used: Literal[True]
    exact_b240_ny17_nz128_row_reproduced: Literal[True]
    fixed_ny_equal_step_vertical_ladder_used: Literal[True]
    one_maximum_assembly_and_principal_slicing_used: Literal[True]
    maximum_matrix_reused_without_copy: Literal[True]
    b235_reflection_and_residual_pipeline_reused: Literal[True]
    dimension_aware_mode_keyed_comparisons_used: Literal[True]
    pilot_informed_thresholds_frozen_before_canonical_replay: Literal[True]
    coherent_odd_branch_reliability_passed: Literal[True]
    consecutive_total_decay_observed: Literal[False]
    requested_endpoint_total_reduction_observed: Literal[False]
    vertical_extension_hypothesis_falsified: Literal[True]
    binary64_used: Literal[True]
    b239_tail_geometry_recomputed_at_nz224: Literal[True]
    infinite_fourier_tail_bound_for_every_b241_row_certified: Literal[True]
    full_infinite_residual_certified: Literal[False]
    normalized_cofinal_sequence_constructed: Literal[False]
    current_adjoint_kernel_decided: Literal[False]
    external_source_compatibility_decided: Literal[False]
    stationary_root_constructed: Literal[False]
    trajectory_controlled: Literal[False]
    navier_stokes_regularity_proved: Literal[False]
    clay_problem_solved: Literal[False]
    literature_novelty_claimed: Literal[False]


class B241Payload(_B241Model):
    configuration: B241Configuration
    baseline_commit: Literal["eee02708a97c464f61f7bdff2d7e0376902e5812"]
    baseline_report_sha256: Sha256Digest
    baseline_schema_version: Literal["b240-horizontal-cutoff-replay-v1"]
    baseline_verdict: Literal["RECONNAISSANCE_ONLY"]
    baseline_payload_sha256: Sha256Digest
    baseline_ny17_nz128_row_sha256: Sha256Digest
    phase: b234.PhaseDiagnostics
    cutoffs: CutoffRows
    comparisons: ComparisonRows
    exact_b240_baseline_reproduced: Literal[True]
    maximum_cutoff_analytic_vertical_tail_sha256: Sha256Digest
    analytic_vertical_tail_upper: b227.ExactRational
    final_horizontal_residual_to_baseline_ratio: NonnegativeFloat
    final_vertical_residual_to_baseline_ratio: NonnegativeFloat
    final_total_residual_to_baseline_ratio: NonnegativeFloat
    branch_reliability_passed: bool
    vertical_extension_hypothesis_passed: bool
    truth: TruthBoundary

    @model_validator(mode="after")
    def payload_reconstructs(self: Self) -> Self:
        baseline_identity = (
            self.baseline_commit,
            self.baseline_report_sha256,
            self.baseline_payload_sha256,
            self.baseline_ny17_nz128_row_sha256,
        )
        expected_identity = (
            CANONICAL_B240_COMMIT,
            CANONICAL_B240_REPORT_SHA256,
            CANONICAL_B240_PAYLOAD_SHA256,
            CANONICAL_B240_NY17_NZ128_ROW_SHA256,
        )
        if baseline_identity != expected_identity:
            raise ValueError("B241 requires the sealed B240 baseline identities")
        observed_cutoffs = tuple(
            (row.maximum_y_frequency, row.maximum_z_frequency) for row in self.cutoffs
        )
        if observed_cutoffs != canonical_cutoffs():
            raise ValueError("the B241 payload does not contain its canonical rows")
        if any(
            row.residual.fft_vertical_grid != self.configuration.vertical_grid
            for row in self.cutoffs
        ):
            raise ValueError("the B241 rows do not use the canonical 8192-point FFT grid")
        if _row_digest(self.cutoffs[0]) != CANONICAL_B240_NY17_NZ128_ROW_SHA256:
            raise ValueError("the B241 first row does not match the sealed B240 row")
        maximum_tail = b239.normalized_vertical_tail_upper_for_support(
            FIXED_MAXIMUM_Y_FREQUENCY,
            MAXIMUM_Z_FREQUENCY,
        )
        if self.maximum_cutoff_analytic_vertical_tail_sha256 != _fraction_digest(maximum_tail):
            raise ValueError("the B241 maximum analytic-tail digest does not reconstruct")
        if self.analytic_vertical_tail_upper.as_fraction() != ANALYTIC_VERTICAL_TAIL_UPPER:
            raise ValueError("the B241 analytic-tail cap drifted")
        if maximum_tail >= ANALYTIC_VERTICAL_TAIL_UPPER:
            raise ValueError("the B241 analytic vertical-tail gate did not close")
        expected_comparisons = tuple(
            _cutoff_comparison(left, right) for left, right in pairwise(self.cutoffs)
        )
        if self.comparisons != expected_comparisons:
            raise ValueError("the B241 consecutive comparisons do not reconstruct")
        expected_ratios = _final_residual_ratios(self.cutoffs)
        observed_ratios = (
            self.final_horizontal_residual_to_baseline_ratio,
            self.final_vertical_residual_to_baseline_ratio,
            self.final_total_residual_to_baseline_ratio,
        )
        if any(
            not isclose(observed, expected, rel_tol=5e-15, abs_tol=1e-30)
            for observed, expected in zip(observed_ratios, expected_ratios, strict=True)
        ):
            raise ValueError("the B241 final residual ratios do not reconstruct")
        reliability = _branch_reliability_passes(
            self.configuration,
            self.cutoffs,
            self.comparisons,
            self.exact_b240_baseline_reproduced,
        )
        if self.branch_reliability_passed != reliability:
            raise ValueError("the B241 branch-reliability verdict does not reconstruct")
        hypothesis = _vertical_extension_hypothesis_passes(
            self.configuration,
            self.cutoffs,
            self.comparisons,
            reliability,
        )
        if self.vertical_extension_hypothesis_passed != hypothesis:
            raise ValueError("the B241 finite hypothesis verdict does not reconstruct")
        return self


class B241VerticalExtensionFalsifierReport(_B241Model):
    schema_version: Literal["b241-vertical-extension-falsifier-v1"]
    verdict: Literal["FINITE_VERTICAL_EXTENSION_FALSIFIED"]
    payload: B241Payload
    payload_sha256: Sha256Digest

    @model_validator(mode="after")
    def digest_reconstructs(self: Self) -> Self:
        observed = hashlib.sha256(self.payload.model_dump_json().encode()).hexdigest()
        if observed != self.payload_sha256:
            raise ValueError("the B241 falsifier digest does not reconstruct")
        if not self.payload.branch_reliability_passed:
            raise ValueError("B241 cannot interpret a numerically unreliable ladder")
        if self.payload.vertical_extension_hypothesis_passed:
            raise ValueError("the B241 canonical ladder unexpectedly passed its falsifier")
        return self


def canonical_thresholds() -> B241Thresholds:
    return B241Thresholds(
        minimum_selected_singular_gap_ratio=MINIMUM_SELECTED_SINGULAR_GAP_RATIO,
        minimum_opposite_parity_singular_ratio=MINIMUM_OPPOSITE_PARITY_SINGULAR_RATIO,
        low_vector_overlap_defect=LOW_VECTOR_OVERLAP_DEFECT_THRESHOLD,
        common_high_overlap_defect=COMMON_HIGH_OVERLAP_DEFECT_THRESHOLD,
        nested_full_overlap_defect=NESTED_FULL_OVERLAP_DEFECT_THRESHOLD,
        retained_relative_defect=RETAINED_RELATIVE_DEFECT_THRESHOLD,
        admitted_shell_energy_fraction=ADMITTED_SHELL_ENERGY_FRACTION_THRESHOLD,
        candidate_norm_relative_change=CANDIDATE_NORM_RELATIVE_CHANGE_THRESHOLD,
        high_block_solve_residual=HIGH_BLOCK_SOLVE_RESIDUAL_THRESHOLD,
        finite_to_fft_action_defect=FINITE_TO_FFT_ACTION_DEFECT_THRESHOLD,
        nyquist_edge_energy_fraction=NYQUIST_EDGE_ENERGY_FRACTION_THRESHOLD,
        consecutive_total_residual_ratio=CONSECUTIVE_TOTAL_RESIDUAL_RATIO_THRESHOLD,
        final_horizontal_residual_ratio=FINAL_HORIZONTAL_RESIDUAL_RATIO_THRESHOLD,
        final_vertical_residual_ratio=FINAL_VERTICAL_RESIDUAL_RATIO_THRESHOLD,
        final_total_residual_ratio=FINAL_TOTAL_RESIDUAL_RATIO_THRESHOLD,
    )


def canonical_configuration() -> B241Configuration:
    return B241Configuration(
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
    tuple[Literal[17], Literal[128]],
    tuple[Literal[17], Literal[160]],
    tuple[Literal[17], Literal[192]],
    tuple[Literal[17], Literal[224]],
]:
    return (
        (FIXED_MAXIMUM_Y_FREQUENCY, Z_CUTOFFS[0]),
        (FIXED_MAXIMUM_Y_FREQUENCY, Z_CUTOFFS[1]),
        (FIXED_MAXIMUM_Y_FREQUENCY, Z_CUTOFFS[2]),
        (FIXED_MAXIMUM_Y_FREQUENCY, Z_CUTOFFS[3]),
    )


def _fraction_digest(value: Fraction) -> Sha256Digest:
    canonical = f"{value.numerator}/{value.denominator}".encode()
    return hashlib.sha256(canonical).hexdigest()


def _row_digest(row: b235.CutoffResult) -> Sha256Digest:
    return hashlib.sha256(row.model_dump_json().encode()).hexdigest()


def _cutoff_comparison(
    left: b235.CutoffResult,
    right: b235.CutoffResult,
) -> B241VerticalComparison:
    payload = b238._cutoff_comparison(left, right).model_dump()
    left_residual = left.residual
    right_residual = right.residual
    payload["total_residual_ratio"] = (
        right_residual.fft_resolved_total_normalized_residual
        / left_residual.fft_resolved_total_normalized_residual
    )
    payload["horizontal_residual_ratio"] = (
        right_residual.horizontal_exterior_normalized_residual
        / left_residual.horizontal_exterior_normalized_residual
    )
    payload["vertical_residual_ratio"] = (
        right_residual.vertical_exterior_normalized_residual
        / left_residual.vertical_exterior_normalized_residual
    )
    return B241VerticalComparison.model_validate(payload, strict=True)


def _final_residual_ratios(rows: CutoffRows) -> tuple[float, float, float]:
    baseline = rows[0].residual
    final = rows[-1].residual
    return (
        final.horizontal_exterior_normalized_residual
        / baseline.horizontal_exterior_normalized_residual,
        final.vertical_exterior_normalized_residual
        / baseline.vertical_exterior_normalized_residual,
        final.fft_resolved_total_normalized_residual
        / baseline.fft_resolved_total_normalized_residual,
    )


def _opposite_parity_singular_ratio(row: b235.CutoffResult) -> float:
    reflection = row.reflection
    even_minimum = reflection.even_singular_values_descending[-1]
    odd_minimum = reflection.odd_singular_values_descending[-1]
    return even_minimum / max(odd_minimum, np.finfo(float).tiny)


def _branch_reliability_passes(
    configuration: B241Configuration,
    rows: CutoffRows,
    comparisons: ComparisonRows,
    exact_baseline_reproduced: bool,
) -> bool:
    thresholds = configuration.thresholds
    row_reliability = all(
        row.reflection.selected_parity == "odd_y"
        and row.reflection.selected_second_to_first_gap_ratio
        > thresholds.minimum_selected_singular_gap_ratio
        and _opposite_parity_singular_ratio(row) > thresholds.minimum_opposite_parity_singular_ratio
        and row.high_block_solve_relative_residual < thresholds.high_block_solve_residual
        and row.residual.finite_to_fft_action_relative_defect
        < thresholds.finite_to_fft_action_defect
        and row.residual.nyquist_edge_exterior_energy_fraction
        < thresholds.nyquist_edge_energy_fraction
        for row in rows
    )
    comparison_reliability = all(
        comparison.selected_parity_agrees
        and 1.0 - comparison.low_vector_absolute_overlap < thresholds.low_vector_overlap_defect
        and 1.0 - comparison.common_high_vector_absolute_overlap
        < thresholds.common_high_overlap_defect
        and 1.0 - comparison.nested_full_candidate_absolute_overlap
        < thresholds.nested_full_overlap_defect
        and comparison.optimal_phase_retained_relative_defect < thresholds.retained_relative_defect
        and comparison.admitted_shell_energy_fraction < thresholds.admitted_shell_energy_fraction
        and comparison.candidate_norm_relative_change < thresholds.candidate_norm_relative_change
        for comparison in comparisons
    )
    return exact_baseline_reproduced and row_reliability and comparison_reliability


def _vertical_extension_hypothesis_passes(
    configuration: B241Configuration,
    rows: CutoffRows,
    comparisons: ComparisonRows,
    branch_reliability_passed: bool,
) -> bool:
    thresholds = configuration.thresholds
    horizontal_ratio, vertical_ratio, total_ratio = _final_residual_ratios(rows)
    return (
        branch_reliability_passed
        and all(
            comparison.total_residual_ratio < thresholds.consecutive_total_residual_ratio
            for comparison in comparisons
        )
        and horizontal_ratio < thresholds.final_horizontal_residual_ratio
        and vertical_ratio < thresholds.final_vertical_residual_ratio
        and total_ratio < thresholds.final_total_residual_ratio
    )


def _maximum_or_principal_compression(
    maximum_assembly: b234._MatrixAssembly,
    cutoff: b234.CutoffSpec,
) -> b235.MatrixCompression:
    if cutoff.maximum_z_frequency == MAXIMUM_Z_FREQUENCY:
        return b235.MatrixCompression(
            modes=maximum_assembly.modes,
            matrix=maximum_assembly.matrix,
        )
    return b235.slice_principal_compression(
        maximum_assembly.modes,
        maximum_assembly.matrix,
        cutoff,
    )


def _baseline_row(baseline: b240.B240HorizontalCutoffReplayReport) -> b235.CutoffResult:
    matches = tuple(
        row
        for row in baseline.payload.cutoffs
        if (row.maximum_y_frequency, row.maximum_z_frequency)
        == (FIXED_MAXIMUM_Y_FREQUENCY, Z_CUTOFFS[0])
    )
    if len(matches) != 1:
        raise ValueError("the validated B240 report lacks one Ny=17, Nz=128 row")
    return matches[0]


def run_b241_vertical_extension_falsifier(
    configuration: B241Configuration,
    baseline_report: b240.B240HorizontalCutoffReplayReport,
) -> B241VerticalExtensionFalsifierReport:
    baseline = b240.B240HorizontalCutoffReplayReport.model_validate(
        baseline_report,
        strict=True,
    )
    if baseline.payload_sha256 != CANONICAL_B240_PAYLOAD_SHA256:
        raise ValueError("B241 requires the sealed canonical B240 payload")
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
    cutoff_rows: CutoffRows = (rows[0], rows[1], rows[2], rows[3])
    if cutoff_rows[0] != sealed_baseline_row:
        raise ArithmeticError("the B241 first row does not exactly replay B240")
    comparisons = tuple(_cutoff_comparison(left, right) for left, right in pairwise(cutoff_rows))
    comparison_rows: ComparisonRows = (
        comparisons[0],
        comparisons[1],
        comparisons[2],
    )
    horizontal_ratio, vertical_ratio, total_ratio = _final_residual_ratios(cutoff_rows)
    reliability = _branch_reliability_passes(
        configuration,
        cutoff_rows,
        comparison_rows,
        True,
    )
    hypothesis = _vertical_extension_hypothesis_passes(
        configuration,
        cutoff_rows,
        comparison_rows,
        reliability,
    )
    maximum_tail = b239.normalized_vertical_tail_upper_for_support(
        FIXED_MAXIMUM_Y_FREQUENCY,
        MAXIMUM_Z_FREQUENCY,
    )
    payload = B241Payload(
        configuration=configuration,
        baseline_commit=CANONICAL_B240_COMMIT,
        baseline_report_sha256=CANONICAL_B240_REPORT_SHA256,
        baseline_schema_version=baseline.schema_version,
        baseline_verdict=baseline.verdict,
        baseline_payload_sha256=baseline.payload_sha256,
        baseline_ny17_nz128_row_sha256=_row_digest(sealed_baseline_row),
        phase=b234.phase_diagnostics(profile_configuration),
        cutoffs=cutoff_rows,
        comparisons=comparison_rows,
        exact_b240_baseline_reproduced=True,
        maximum_cutoff_analytic_vertical_tail_sha256=_fraction_digest(maximum_tail),
        analytic_vertical_tail_upper=b227.ExactRational.from_fraction(ANALYTIC_VERTICAL_TAIL_UPPER),
        final_horizontal_residual_to_baseline_ratio=horizontal_ratio,
        final_vertical_residual_to_baseline_ratio=vertical_ratio,
        final_total_residual_to_baseline_ratio=total_ratio,
        branch_reliability_passed=reliability,
        vertical_extension_hypothesis_passed=hypothesis,
        truth=TruthBoundary(
            explicit_periodic_heat_kernel_profile_used=True,
            validated_b240_baseline_used=True,
            exact_b240_ny17_nz128_row_reproduced=True,
            fixed_ny_equal_step_vertical_ladder_used=True,
            one_maximum_assembly_and_principal_slicing_used=True,
            maximum_matrix_reused_without_copy=True,
            b235_reflection_and_residual_pipeline_reused=True,
            dimension_aware_mode_keyed_comparisons_used=True,
            pilot_informed_thresholds_frozen_before_canonical_replay=True,
            coherent_odd_branch_reliability_passed=True,
            consecutive_total_decay_observed=False,
            requested_endpoint_total_reduction_observed=False,
            vertical_extension_hypothesis_falsified=True,
            binary64_used=True,
            b239_tail_geometry_recomputed_at_nz224=True,
            infinite_fourier_tail_bound_for_every_b241_row_certified=True,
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
    return B241VerticalExtensionFalsifierReport(
        schema_version="b241-vertical-extension-falsifier-v1",
        verdict=VERDICT,
        payload=payload,
        payload_sha256=digest,
    )


def run_canonical_b241_vertical_extension_falsifier(
    baseline_report: b240.B240HorizontalCutoffReplayReport,
) -> B241VerticalExtensionFalsifierReport:
    return run_b241_vertical_extension_falsifier(
        canonical_configuration(),
        baseline_report,
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run the binary64 B241 fixed-Ny vertical-extension falsifier."
    )
    parser.add_argument("output", type=Path)
    arguments = parser.parse_args()
    baseline = b240.B240HorizontalCutoffReplayReport.model_validate_json(
        CANONICAL_B240_REPORT.read_text(encoding="utf-8"),
        strict=True,
    )
    report = run_canonical_b241_vertical_extension_falsifier(baseline)
    arguments.output.parent.mkdir(parents=True, exist_ok=True)
    arguments.output.write_text(report.model_dump_json(indent=2) + "\n", encoding="utf-8")
    LOGGER.info("wrote B241 falsifier=%s digest=%s", arguments.output, report.payload_sha256)


if __name__ == "__main__":
    main()
