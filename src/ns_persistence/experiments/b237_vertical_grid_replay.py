from __future__ import annotations

import argparse
import hashlib
import logging
from math import isclose
from pathlib import Path
from typing import Annotated, Literal, Self

import numpy as np
from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.experiments import b234_heat_layer_adjoint_scout as b234
from ns_persistence.experiments import b235_separated_near_null_residual as b235
from ns_persistence.experiments import b236_odd_horizontal_extension as b236
from ns_persistence.types import Sha256Digest

FiniteFloat = Annotated[float, Strict(), Field(allow_inf_nan=False)]
PositiveFloat = Annotated[float, Strict(), Field(gt=0.0, allow_inf_nan=False)]
NonnegativeFloat = Annotated[float, Strict(), Field(ge=0.0, allow_inf_nan=False)]
UnitInterval = Annotated[float, Strict(), Field(ge=0.0, le=1.0, allow_inf_nan=False)]
PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
SignedInteger = Annotated[int, Strict()]

BASELINE_VERTICAL_GRID = b235.VERTICAL_GRID
VERTICAL_GRID = 8192
HORIZONTAL_PADDING = b235.HORIZONTAL_PADDING
NYQUIST_EDGE_WIDTH = b235.NYQUIST_EDGE_WIDTH
FIXED_MAXIMUM_Z_FREQUENCY = b236.FIXED_MAXIMUM_Z_FREQUENCY
Y_CUTOFFS = b236.Y_CUTOFFS
MAXIMUM_Y_FREQUENCY = Y_CUTOFFS[-1]
PROFILE_COMPARISON_MAXIMUM_FREQUENCY = 128
GRID_STABILITY_THRESHOLD = 1e-8
PROFILE_SHIFTS = (1, 2, 3)
VERDICT: Literal["RECONNAISSANCE_ONLY"] = "RECONNAISSANCE_ONLY"
LOGGER = logging.getLogger(__name__)
ROOT = Path(__file__).resolve().parents[3]
CANONICAL_B236_REPORT = (
    ROOT / "research" / "runs" / "b236-odd-horizontal-extension" / "b236-report.json"
)


class _B237Model(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        validate_default=True,
        revalidate_instances="always",
    )


class B237Configuration(_B237Model):
    heat_time: PositiveFloat
    delta: PositiveFloat
    beta: PositiveFloat
    spectral_value: PositiveFloat
    phase_center: FiniteFloat
    sine_terms: PositiveInteger
    baseline_vertical_grid: PositiveInteger
    vertical_grid: PositiveInteger
    horizontal_padding: PositiveInteger
    nyquist_edge_width: PositiveInteger
    fixed_maximum_z_frequency: PositiveInteger
    y_cutoffs: tuple[PositiveInteger, PositiveInteger, PositiveInteger]
    profile_comparison_maximum_frequency: PositiveInteger
    relative_total_residual_change_threshold: PositiveFloat
    relative_vertical_residual_change_threshold: PositiveFloat
    low_vector_overlap_defect_threshold: PositiveFloat
    high_vector_overlap_defect_threshold: PositiveFloat
    newly_resolved_energy_fraction_threshold: PositiveFloat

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
            raise ValueError("B237 requires the canonical B234 heat-layer scaling")
        if self.sine_terms != b234.SINE_TERMS:
            raise ValueError("B237 requires the canonical B234 sine truncation")
        expected_grid_contract = (
            BASELINE_VERTICAL_GRID,
            VERTICAL_GRID,
            HORIZONTAL_PADDING,
            NYQUIST_EDGE_WIDTH,
            FIXED_MAXIMUM_Z_FREQUENCY,
            Y_CUTOFFS,
            PROFILE_COMPARISON_MAXIMUM_FREQUENCY,
        )
        observed_grid_contract = (
            self.baseline_vertical_grid,
            self.vertical_grid,
            self.horizontal_padding,
            self.nyquist_edge_width,
            self.fixed_maximum_z_frequency,
            self.y_cutoffs,
            self.profile_comparison_maximum_frequency,
        )
        if observed_grid_contract != expected_grid_contract:
            raise ValueError("B237 requires the canonical 4096-to-8192 replay contract")
        thresholds = (
            self.relative_total_residual_change_threshold,
            self.relative_vertical_residual_change_threshold,
            self.low_vector_overlap_defect_threshold,
            self.high_vector_overlap_defect_threshold,
            self.newly_resolved_energy_fraction_threshold,
        )
        if thresholds != (GRID_STABILITY_THRESHOLD,) * len(thresholds):
            raise ValueError("B237 requires every frozen grid-stability threshold to equal 1e-8")
        return self


class NewlyResolvedFrequencyCensus(_B237Model):
    baseline_vertical_grid: PositiveInteger
    replay_vertical_grid: PositiveInteger
    absent_signed_frequency_count: PositiveInteger
    most_negative_frequency: SignedInteger
    negative_frequency_closest_to_zero: SignedInteger
    positive_frequency_closest_to_zero: PositiveInteger
    most_positive_frequency: PositiveInteger

    @model_validator(mode="after")
    def exact_asymmetric_census_holds(self: Self) -> Self:
        expected = (
            BASELINE_VERTICAL_GRID,
            VERTICAL_GRID,
            VERTICAL_GRID - BASELINE_VERTICAL_GRID,
            -VERTICAL_GRID // 2,
            -(BASELINE_VERTICAL_GRID // 2) - 1,
            BASELINE_VERTICAL_GRID // 2,
            VERTICAL_GRID // 2 - 1,
        )
        observed = (
            self.baseline_vertical_grid,
            self.replay_vertical_grid,
            self.absent_signed_frequency_count,
            self.most_negative_frequency,
            self.negative_frequency_closest_to_zero,
            self.positive_frequency_closest_to_zero,
            self.most_positive_frequency,
        )
        if observed != expected:
            raise ValueError("the B237 newly resolved signed-frequency census drifted")
        return self


class ProfileCoefficientComparison(_B237Model):
    horizontal_shift: PositiveInteger
    maximum_absolute_vertical_frequency: PositiveInteger
    baseline_maximum_coefficient_magnitude: PositiveFloat
    replay_maximum_coefficient_magnitude: PositiveFloat
    normalization_scale: PositiveFloat
    maximum_absolute_change: NonnegativeFloat
    relative_maximum_change: NonnegativeFloat

    @model_validator(mode="after")
    def normalization_reconstructs(self: Self) -> Self:
        expected_scale = max(
            self.baseline_maximum_coefficient_magnitude,
            self.replay_maximum_coefficient_magnitude,
        )
        if self.normalization_scale != expected_scale:
            raise ValueError("the B237 profile coefficient scale does not reconstruct")
        expected_relative = self.maximum_absolute_change / self.normalization_scale
        if not isclose(
            self.relative_maximum_change,
            expected_relative,
            rel_tol=5e-15,
            abs_tol=1e-30,
        ):
            raise ValueError("the B237 profile coefficient relative change does not reconstruct")
        return self


class CutoffGridComparison(_B237Model):
    maximum_y_frequency: PositiveInteger
    maximum_z_frequency: PositiveInteger
    baseline: b235.CutoffResult
    replay: b235.CutoffResult
    selected_parity_agrees: bool
    low_vector_absolute_overlap: UnitInterval
    high_vector_absolute_overlap: UnitInterval
    singular_value_relative_change: NonnegativeFloat
    candidate_norm_relative_change: NonnegativeFloat
    total_residual_relative_change: NonnegativeFloat
    horizontal_residual_relative_change: NonnegativeFloat
    vertical_residual_relative_change: NonnegativeFloat
    graph_exterior_operator_norm_relative_change: NonnegativeFloat
    cross_operator_norm_relative_change: NonnegativeFloat
    b233_defect_proxy_relative_change: NonnegativeFloat
    newly_resolved_normalized_residual: NonnegativeFloat
    newly_resolved_total_residual_energy_fraction: UnitInterval

    @model_validator(mode="after")
    def comparison_reconstructs(self: Self) -> Self:
        cutoff = (self.maximum_y_frequency, self.maximum_z_frequency)
        baseline_cutoff = (
            self.baseline.maximum_y_frequency,
            self.baseline.maximum_z_frequency,
        )
        replay_cutoff = (
            self.replay.maximum_y_frequency,
            self.replay.maximum_z_frequency,
        )
        if cutoff != baseline_cutoff or cutoff != replay_cutoff:
            raise ValueError("the B237 comparison rows do not share one cutoff")
        if self.baseline.residual.fft_vertical_grid != BASELINE_VERTICAL_GRID:
            raise ValueError("the B237 baseline row must use the 4096-point FFT grid")
        if self.replay.residual.fft_vertical_grid != VERTICAL_GRID:
            raise ValueError("the B237 replay row must use the 8192-point FFT grid")
        parity_agrees = (
            self.baseline.reflection.selected_parity == self.replay.reflection.selected_parity
        )
        if self.selected_parity_agrees != parity_agrees:
            raise ValueError("the B237 parity comparison does not reconstruct")
        expected_values = (
            _absolute_overlap(
                self.baseline.candidate.low_coefficients,
                self.replay.candidate.low_coefficients,
            ),
            _absolute_overlap(
                self.baseline.candidate.high_coefficients,
                self.replay.candidate.high_coefficients,
            ),
            _relative_change(
                self.replay.reflection.selected_smallest_singular_value,
                self.baseline.reflection.selected_smallest_singular_value,
            ),
            _relative_change(self.replay.candidate.total_norm, self.baseline.candidate.total_norm),
            _relative_change(
                self.replay.residual.fft_resolved_total_normalized_residual,
                self.baseline.residual.fft_resolved_total_normalized_residual,
            ),
            _relative_change(
                self.replay.residual.horizontal_exterior_normalized_residual,
                self.baseline.residual.horizontal_exterior_normalized_residual,
            ),
            _relative_change(
                self.replay.residual.vertical_exterior_normalized_residual,
                self.baseline.residual.vertical_exterior_normalized_residual,
            ),
            _relative_change(
                self.replay.residual.graph_exterior_operator_norm,
                self.baseline.residual.graph_exterior_operator_norm,
            ),
            _relative_change(
                self.replay.residual.fft_resolved_cross_operator_norm,
                self.baseline.residual.fft_resolved_cross_operator_norm,
            ),
            _relative_change(
                self.replay.residual.fft_resolved_b233_defect_proxy,
                self.baseline.residual.fft_resolved_b233_defect_proxy,
            ),
        )
        observed_values = (
            self.low_vector_absolute_overlap,
            self.high_vector_absolute_overlap,
            self.singular_value_relative_change,
            self.candidate_norm_relative_change,
            self.total_residual_relative_change,
            self.horizontal_residual_relative_change,
            self.vertical_residual_relative_change,
            self.graph_exterior_operator_norm_relative_change,
            self.cross_operator_norm_relative_change,
            self.b233_defect_proxy_relative_change,
        )
        if not all(
            isclose(observed, expected, rel_tol=5e-13, abs_tol=1e-18)
            for observed, expected in zip(observed_values, expected_values, strict=True)
        ):
            raise ValueError("the B237 cutoff comparison values do not reconstruct")
        total_residual = self.replay.residual.fft_resolved_total_normalized_residual
        expected_fraction = (self.newly_resolved_normalized_residual / total_residual) ** 2
        if not isclose(
            self.newly_resolved_total_residual_energy_fraction,
            expected_fraction,
            rel_tol=5e-13,
            abs_tol=1e-30,
        ):
            raise ValueError("the B237 newly resolved residual fraction does not reconstruct")
        return self


class TruthBoundary(_B237Model):
    explicit_periodic_heat_kernel_profile_used: Literal[True]
    validated_b236_baseline_used: Literal[True]
    vertical_grid_doubling_replay_used: Literal[True]
    one_maximum_assembly_and_principal_slicing_used: Literal[True]
    b235_reflection_and_residual_pipeline_reused: Literal[True]
    exact_signed_new_frequency_census_used: Literal[True]
    profile_coefficients_compared: Literal[True]
    grid_stability_is_sampling_only: Literal[True]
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


class B237Payload(_B237Model):
    configuration: B237Configuration
    baseline_schema_version: Literal["b236-odd-horizontal-extension-v1"]
    baseline_verdict: Literal["RECONNAISSANCE_ONLY"]
    baseline_payload_sha256: Sha256Digest
    phase: b234.PhaseDiagnostics
    newly_resolved_frequency_census: NewlyResolvedFrequencyCensus
    profile_coefficient_comparisons: tuple[
        ProfileCoefficientComparison,
        ProfileCoefficientComparison,
        ProfileCoefficientComparison,
    ]
    cutoffs: tuple[CutoffGridComparison, CutoffGridComparison, CutoffGridComparison]
    grid_stability_passed: bool
    truth: TruthBoundary

    @model_validator(mode="after")
    def payload_reconstructs(self: Self) -> Self:
        observed_cutoffs = tuple(
            (row.maximum_y_frequency, row.maximum_z_frequency) for row in self.cutoffs
        )
        if observed_cutoffs != canonical_cutoffs():
            raise ValueError("the B237 payload does not contain its three canonical rows")
        observed_shifts = tuple(
            row.horizontal_shift for row in self.profile_coefficient_comparisons
        )
        if observed_shifts != PROFILE_SHIFTS:
            raise ValueError("the B237 profile comparisons do not contain shifts one through three")
        if any(
            row.maximum_absolute_vertical_frequency
            != self.configuration.profile_comparison_maximum_frequency
            for row in self.profile_coefficient_comparisons
        ):
            raise ValueError("the B237 profile comparison frequency range drifted")
        expected_pass = all(_row_passes_thresholds(self.configuration, row) for row in self.cutoffs)
        if self.grid_stability_passed != expected_pass:
            raise ValueError("the B237 grid-stability verdict does not reconstruct")
        return self


class B237VerticalGridReplayReport(_B237Model):
    schema_version: Literal["b237-vertical-grid-replay-v1"]
    verdict: Literal["RECONNAISSANCE_ONLY"]
    payload: B237Payload
    payload_sha256: Sha256Digest

    @model_validator(mode="after")
    def digest_reconstructs(self: Self) -> Self:
        observed = hashlib.sha256(self.payload.model_dump_json().encode()).hexdigest()
        if observed != self.payload_sha256:
            raise ValueError("the B237 reconnaissance digest does not reconstruct")
        return self


def canonical_configuration() -> B237Configuration:
    return B237Configuration(
        heat_time=b234.HEAT_TIME,
        delta=b234.DELTA,
        beta=b234.BETA,
        spectral_value=b234.SPECTRAL_VALUE,
        phase_center=b234.PHASE_CENTER,
        sine_terms=b234.SINE_TERMS,
        baseline_vertical_grid=BASELINE_VERTICAL_GRID,
        vertical_grid=VERTICAL_GRID,
        horizontal_padding=HORIZONTAL_PADDING,
        nyquist_edge_width=NYQUIST_EDGE_WIDTH,
        fixed_maximum_z_frequency=FIXED_MAXIMUM_Z_FREQUENCY,
        y_cutoffs=Y_CUTOFFS,
        profile_comparison_maximum_frequency=PROFILE_COMPARISON_MAXIMUM_FREQUENCY,
        relative_total_residual_change_threshold=GRID_STABILITY_THRESHOLD,
        relative_vertical_residual_change_threshold=GRID_STABILITY_THRESHOLD,
        low_vector_overlap_defect_threshold=GRID_STABILITY_THRESHOLD,
        high_vector_overlap_defect_threshold=GRID_STABILITY_THRESHOLD,
        newly_resolved_energy_fraction_threshold=GRID_STABILITY_THRESHOLD,
    )


def canonical_cutoffs() -> tuple[tuple[int, int], tuple[int, int], tuple[int, int]]:
    return (
        (Y_CUTOFFS[0], FIXED_MAXIMUM_Z_FREQUENCY),
        (Y_CUTOFFS[1], FIXED_MAXIMUM_Z_FREQUENCY),
        (Y_CUTOFFS[2], FIXED_MAXIMUM_Z_FREQUENCY),
    )


def _coefficient_vector(
    coefficients: tuple[b235.FourierCoefficient, ...],
) -> b235.ComplexVector:
    return np.array(
        [complex(coefficient.real, coefficient.imaginary) for coefficient in coefficients],
        dtype=np.complex128,
    )


def _absolute_overlap(
    baseline: tuple[b235.FourierCoefficient, ...],
    replay: tuple[b235.FourierCoefficient, ...],
) -> float:
    baseline_vector = _coefficient_vector(baseline)
    replay_vector = _coefficient_vector(replay)
    overlap = float(
        abs(np.vdot(baseline_vector, replay_vector))
        / (np.linalg.norm(baseline_vector) * np.linalg.norm(replay_vector))
    )
    return min(overlap, 1.0)


def _relative_change(replay: float, baseline: float) -> float:
    denominator = max(abs(baseline), np.finfo(float).tiny)
    return abs(replay - baseline) / denominator


def _signed_frequency_census(
    configuration: B237Configuration,
) -> tuple[NewlyResolvedFrequencyCensus, b235.IntegerVector]:
    baseline = b235._signed_vertical_frequencies(configuration.baseline_vertical_grid)
    replay = b235._signed_vertical_frequencies(configuration.vertical_grid)
    absent = np.asarray(replay[~np.isin(replay, baseline)], dtype=np.int64)
    negative = absent[absent < 0]
    positive = absent[absent > 0]
    census = NewlyResolvedFrequencyCensus(
        baseline_vertical_grid=configuration.baseline_vertical_grid,
        replay_vertical_grid=configuration.vertical_grid,
        absent_signed_frequency_count=int(absent.size),
        most_negative_frequency=int(np.min(negative)),
        negative_frequency_closest_to_zero=int(np.max(negative)),
        positive_frequency_closest_to_zero=int(np.min(positive)),
        most_positive_frequency=int(np.max(positive)),
    )
    return census, absent


def _profile_coefficient_comparisons(
    configuration: B237Configuration,
    baseline_profile: b234._ProfileSamples,
    replay_profile: b234._ProfileSamples,
) -> tuple[
    ProfileCoefficientComparison,
    ProfileCoefficientComparison,
    ProfileCoefficientComparison,
]:
    frequencies = np.arange(
        -configuration.profile_comparison_maximum_frequency,
        configuration.profile_comparison_maximum_frequency + 1,
        dtype=np.int64,
    )
    rows: list[ProfileCoefficientComparison] = []
    for shift in PROFILE_SHIFTS:
        baseline_values = baseline_profile.coefficients[shift][
            frequencies % configuration.baseline_vertical_grid
        ]
        replay_values = replay_profile.coefficients[shift][
            frequencies % configuration.vertical_grid
        ]
        baseline_scale = float(np.max(np.abs(baseline_values)))
        replay_scale = float(np.max(np.abs(replay_values)))
        normalization_scale = max(baseline_scale, replay_scale, np.finfo(float).tiny)
        maximum_change = float(np.max(np.abs(replay_values - baseline_values)))
        rows.append(
            ProfileCoefficientComparison(
                horizontal_shift=shift,
                maximum_absolute_vertical_frequency=(
                    configuration.profile_comparison_maximum_frequency
                ),
                baseline_maximum_coefficient_magnitude=baseline_scale,
                replay_maximum_coefficient_magnitude=replay_scale,
                normalization_scale=normalization_scale,
                maximum_absolute_change=maximum_change,
                relative_maximum_change=maximum_change / normalization_scale,
            )
        )
    return rows[0], rows[1], rows[2]


def _candidate_vector(
    modes: tuple[b235.PlanarMode, ...],
    row: b235.CutoffResult,
) -> b235.ComplexVector:
    values = {
        (coefficient.y_frequency, coefficient.z_frequency): complex(
            coefficient.real,
            coefficient.imaginary,
        )
        for coefficient in row.candidate.low_coefficients + row.candidate.high_coefficients
    }
    return np.array([values[mode] for mode in modes], dtype=np.complex128)


def _newly_resolved_residual(
    configuration: B237Configuration,
    profile_coefficients: b235.ProfileCoefficientMap,
    modes: tuple[b235.PlanarMode, ...],
    row: b235.CutoffResult,
    absent_frequencies: b235.IntegerVector,
) -> tuple[float, float]:
    candidate = _candidate_vector(modes, row)
    action = b235.apply_fft_resolved_adjoint(
        configuration,
        profile_coefficients,
        modes,
        np.asarray(candidate[:, None], dtype=np.complex128),
        row.maximum_y_frequency + configuration.horizontal_padding,
    )
    absent_mask = np.isin(action.vertical_frequencies, absent_frequencies)
    band_norm = float(np.linalg.norm(action.coefficients[:, absent_mask, 0]))
    normalized_residual = band_norm / row.candidate.total_norm
    total_residual = row.residual.fft_resolved_total_normalized_residual
    energy_fraction = (normalized_residual / total_residual) ** 2
    return normalized_residual, energy_fraction


def _cutoff_comparison(
    baseline: b235.CutoffResult,
    replay: b235.CutoffResult,
    newly_resolved_normalized_residual: float,
    newly_resolved_energy_fraction: float,
) -> CutoffGridComparison:
    return CutoffGridComparison(
        maximum_y_frequency=replay.maximum_y_frequency,
        maximum_z_frequency=replay.maximum_z_frequency,
        baseline=baseline,
        replay=replay,
        selected_parity_agrees=(
            baseline.reflection.selected_parity == replay.reflection.selected_parity
        ),
        low_vector_absolute_overlap=_absolute_overlap(
            baseline.candidate.low_coefficients,
            replay.candidate.low_coefficients,
        ),
        high_vector_absolute_overlap=_absolute_overlap(
            baseline.candidate.high_coefficients,
            replay.candidate.high_coefficients,
        ),
        singular_value_relative_change=_relative_change(
            replay.reflection.selected_smallest_singular_value,
            baseline.reflection.selected_smallest_singular_value,
        ),
        candidate_norm_relative_change=_relative_change(
            replay.candidate.total_norm,
            baseline.candidate.total_norm,
        ),
        total_residual_relative_change=_relative_change(
            replay.residual.fft_resolved_total_normalized_residual,
            baseline.residual.fft_resolved_total_normalized_residual,
        ),
        horizontal_residual_relative_change=_relative_change(
            replay.residual.horizontal_exterior_normalized_residual,
            baseline.residual.horizontal_exterior_normalized_residual,
        ),
        vertical_residual_relative_change=_relative_change(
            replay.residual.vertical_exterior_normalized_residual,
            baseline.residual.vertical_exterior_normalized_residual,
        ),
        graph_exterior_operator_norm_relative_change=_relative_change(
            replay.residual.graph_exterior_operator_norm,
            baseline.residual.graph_exterior_operator_norm,
        ),
        cross_operator_norm_relative_change=_relative_change(
            replay.residual.fft_resolved_cross_operator_norm,
            baseline.residual.fft_resolved_cross_operator_norm,
        ),
        b233_defect_proxy_relative_change=_relative_change(
            replay.residual.fft_resolved_b233_defect_proxy,
            baseline.residual.fft_resolved_b233_defect_proxy,
        ),
        newly_resolved_normalized_residual=newly_resolved_normalized_residual,
        newly_resolved_total_residual_energy_fraction=newly_resolved_energy_fraction,
    )


def _row_passes_thresholds(
    configuration: B237Configuration,
    row: CutoffGridComparison,
) -> bool:
    return (
        row.selected_parity_agrees
        and row.total_residual_relative_change
        < configuration.relative_total_residual_change_threshold
        and row.vertical_residual_relative_change
        < configuration.relative_vertical_residual_change_threshold
        and 1.0 - row.low_vector_absolute_overlap
        < configuration.low_vector_overlap_defect_threshold
        and 1.0 - row.high_vector_absolute_overlap
        < configuration.high_vector_overlap_defect_threshold
        and row.newly_resolved_total_residual_energy_fraction
        < configuration.newly_resolved_energy_fraction_threshold
    )


def run_b237_vertical_grid_replay(
    configuration: B237Configuration,
    baseline_report: b236.B236OddHorizontalExtensionReport,
) -> B237VerticalGridReplayReport:
    baseline = b236.B236OddHorizontalExtensionReport.model_validate(
        baseline_report,
        strict=True,
    )
    profile_configuration = b234.deep_configuration()
    baseline_profile = b234._profile_samples(
        profile_configuration,
        configuration.baseline_vertical_grid,
    )
    replay_profile = b234._profile_samples(profile_configuration, configuration.vertical_grid)
    maximum_cutoff = b234.CutoffSpec(
        maximum_y_frequency=MAXIMUM_Y_FREQUENCY,
        maximum_z_frequency=FIXED_MAXIMUM_Z_FREQUENCY,
    )
    maximum_assembly = b234._assemble_adjoint_matrix(
        profile_configuration,
        replay_profile,
        maximum_cutoff,
    )
    frequency_census, absent_frequencies = _signed_frequency_census(configuration)
    baseline_rows = {
        (row.maximum_y_frequency, row.maximum_z_frequency): row for row in baseline.payload.cutoffs
    }
    rows: list[CutoffGridComparison] = []
    for maximum_y, maximum_z in canonical_cutoffs():
        cutoff = b234.CutoffSpec(
            maximum_y_frequency=maximum_y,
            maximum_z_frequency=maximum_z,
        )
        compression = b235.slice_principal_compression(
            maximum_assembly.modes,
            maximum_assembly.matrix,
            cutoff,
        )
        replay_row = b235._cutoff_result(
            configuration,
            replay_profile.coefficients,
            compression,
            cutoff,
        )
        newly_resolved_residual, newly_resolved_energy_fraction = _newly_resolved_residual(
            configuration,
            replay_profile.coefficients,
            compression.modes,
            replay_row,
            absent_frequencies,
        )
        rows.append(
            _cutoff_comparison(
                baseline_rows[(maximum_y, maximum_z)],
                replay_row,
                newly_resolved_residual,
                newly_resolved_energy_fraction,
            )
        )
    cutoff_rows = (rows[0], rows[1], rows[2])
    payload = B237Payload(
        configuration=configuration,
        baseline_schema_version=baseline.schema_version,
        baseline_verdict=baseline.verdict,
        baseline_payload_sha256=baseline.payload_sha256,
        phase=b234.phase_diagnostics(profile_configuration),
        newly_resolved_frequency_census=frequency_census,
        profile_coefficient_comparisons=_profile_coefficient_comparisons(
            configuration,
            baseline_profile,
            replay_profile,
        ),
        cutoffs=cutoff_rows,
        grid_stability_passed=all(
            _row_passes_thresholds(configuration, row) for row in cutoff_rows
        ),
        truth=TruthBoundary(
            explicit_periodic_heat_kernel_profile_used=True,
            validated_b236_baseline_used=True,
            vertical_grid_doubling_replay_used=True,
            one_maximum_assembly_and_principal_slicing_used=True,
            b235_reflection_and_residual_pipeline_reused=True,
            exact_signed_new_frequency_census_used=True,
            profile_coefficients_compared=True,
            grid_stability_is_sampling_only=True,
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
    return B237VerticalGridReplayReport(
        schema_version="b237-vertical-grid-replay-v1",
        verdict=VERDICT,
        payload=payload,
        payload_sha256=digest,
    )


def run_canonical_b237_vertical_grid_replay(
    baseline_report: b236.B236OddHorizontalExtensionReport,
) -> B237VerticalGridReplayReport:
    return run_b237_vertical_grid_replay(canonical_configuration(), baseline_report)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run the binary64 B237 4096-to-8192 vertical-grid replay."
    )
    parser.add_argument("output", type=Path)
    arguments = parser.parse_args()
    baseline = b236.B236OddHorizontalExtensionReport.model_validate_json(
        CANONICAL_B236_REPORT.read_text(encoding="utf-8"),
        strict=True,
    )
    report = run_canonical_b237_vertical_grid_replay(baseline)
    arguments.output.parent.mkdir(parents=True, exist_ok=True)
    arguments.output.write_text(report.model_dump_json(indent=2) + "\n", encoding="utf-8")
    LOGGER.info("wrote B237 replay=%s digest=%s", arguments.output, report.payload_sha256)


if __name__ == "__main__":
    main()
