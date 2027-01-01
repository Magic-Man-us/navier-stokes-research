from __future__ import annotations

import argparse
import hashlib
import logging
from itertools import pairwise
from math import exp, isfinite, pi
from pathlib import Path
from typing import Annotated, Literal, Self

import numpy as np
import numpy.typing as npt
from pydantic import AfterValidator, BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.certification import b233_periodic_adjoint_feshbach as b233
from ns_persistence.types import Sha256Digest

type PlanarMode = tuple[int, int]
type ModeIndex = dict[PlanarMode, int]
type ComplexMatrix = npt.NDArray[np.complex128]
type RealVector = npt.NDArray[np.float64]
type ComplexVector = npt.NDArray[np.complex128]
type ProfileCoefficientMap = dict[int, ComplexVector]
type FeshbachMap = dict[tuple[int, int], ComplexMatrix]
type DerivativeJet = tuple[float, float, float, float, float]
type RunLabel = Literal["initial_ladder", "extended_ladder", "deep_ladder"]


def _require_even(value: int) -> int:
    if value % 2:
        raise ValueError("the vertical grid must be even")
    return value


FiniteFloat = Annotated[float, Strict(), Field(allow_inf_nan=False)]
PositiveFloat = Annotated[float, Strict(), Field(gt=0.0, allow_inf_nan=False)]
NonnegativeFloat = Annotated[float, Strict(), Field(ge=0.0, allow_inf_nan=False)]
PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
EvenGridSize = Annotated[
    int,
    Strict(),
    Field(ge=128),
    AfterValidator(_require_even),
]

HEAT_TIME = 1.0 / 100.0
DELTA = 1.0 / 100.0
BETA = DELTA**4
SPECTRAL_VALUE = 5.0 / 2.0
PHASE_CENTER = pi / 4.0
SINE_TERMS = 96
VERTICAL_GRIDS = (2048, 4096)
CUTOFFS = ((3, 16), (4, 24), (5, 32))
EXTENDED_CUTOFFS = ((5, 32), (6, 40), (7, 48))
EXTENDED_VERTICAL_GRIDS = (4096,)
DEEP_CUTOFFS = ((7, 48), (8, 56), (9, 64))
DEEP_VERTICAL_GRIDS = (4096,)
ROOT_BISECTION_STEPS = 80
ROOT_SCAN_POINTS = 2049
MINIMUM_Y_CUTOFF = 1
MINIMUM_Z_CUTOFF = 1

VERDICT: Literal["RECONNAISSANCE_ONLY"] = "RECONNAISSANCE_ONLY"
LOGGER = logging.getLogger(__name__)


class _B234Model(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        validate_default=True,
        revalidate_instances="always",
    )


class CutoffSpec(_B234Model):
    maximum_y_frequency: PositiveInteger
    maximum_z_frequency: PositiveInteger

    @model_validator(mode="after")
    def contains_the_low_space(self: Self) -> Self:
        if self.maximum_y_frequency < MINIMUM_Y_CUTOFF:
            raise ValueError("the cutoff omits a low y frequency")
        if self.maximum_z_frequency < MINIMUM_Z_CUTOFF:
            raise ValueError("the cutoff omits a low z frequency")
        return self


class HeatLayerConfiguration(_B234Model):
    run_label: RunLabel
    heat_time: PositiveFloat
    delta: PositiveFloat
    beta: PositiveFloat
    spectral_value: PositiveFloat
    phase_center: FiniteFloat
    sine_terms: PositiveInteger
    vertical_grids: Annotated[tuple[EvenGridSize, ...], Field(min_length=1)]
    cutoffs: tuple[CutoffSpec, CutoffSpec, CutoffSpec]

    @model_validator(mode="after")
    def canonical_relations_hold(self: Self) -> Self:
        if self.beta != self.delta**4:
            raise ValueError("the B234 scout requires beta=delta^4")
        if self.spectral_value != SPECTRAL_VALUE:
            raise ValueError("the B234 scout requires lambda=5/2")
        if self.phase_center != PHASE_CENTER:
            raise ValueError("the B234 scout requires the plus pi/4 phase")
        grids = self.vertical_grids
        if any(left >= right for left, right in pairwise(grids)):
            raise ValueError("the vertical grids must be strictly increasing")
        cutoff_pairs = tuple(
            (cutoff.maximum_y_frequency, cutoff.maximum_z_frequency) for cutoff in self.cutoffs
        )
        if cutoff_pairs != tuple(sorted(cutoff_pairs)):
            raise ValueError("the B234 cutoffs must be ordered")
        return self


class PhaseDiagnostics(_B234Model):
    heat_time: PositiveFloat
    sine_terms: PositiveInteger
    mean_fprime_q: FiniteFloat
    normalization_mass: PositiveFloat
    winding_mean: FiniteFloat
    winding_error_from_minus_one: NonnegativeFloat
    plus_phase_root: PositiveFloat
    minus_phase_root: PositiveFloat
    plus_r4_at_b_equals_one: FiniteFloat
    minus_r4_at_b_equals_one: FiniteFloat
    both_r4_positive_in_binary64: bool


class MatrixChangeDiagnostics(_B234Model):
    comparison_available: bool
    relative_change: NonnegativeFloat


class CutoffDiagnostics(_B234Model):
    maximum_y_frequency: PositiveInteger
    maximum_z_frequency: PositiveInteger
    matrix_dimension: PositiveInteger
    high_dimension: PositiveInteger
    smallest_full_singular_value: NonnegativeFloat
    smallest_feshbach_singular_value: NonnegativeFloat
    high_block_condition_number: PositiveFloat
    transport_skew_adjoint_defect: NonnegativeFloat
    schur_solve_relative_residual: NonnegativeFloat
    aggregate_response_boundary_energy_fraction: NonnegativeFloat
    aggregate_response_y_boundary_energy_fraction: NonnegativeFloat
    aggregate_response_z_boundary_energy_fraction: NonnegativeFloat
    near_null_response_boundary_energy_fraction: NonnegativeFloat
    near_null_response_y_boundary_energy_fraction: NonnegativeFloat
    near_null_response_z_boundary_energy_fraction: NonnegativeFloat
    change_from_previous_cutoff: MatrixChangeDiagnostics
    change_from_previous_grid: MatrixChangeDiagnostics


class GridDiagnostics(_B234Model):
    vertical_grid: EvenGridSize
    q_odd_symmetry_defect: NonnegativeFloat
    phase_reflection_defect: NonnegativeFloat
    coefficient_reality_defect: NonnegativeFloat
    cutoffs: tuple[CutoffDiagnostics, CutoffDiagnostics, CutoffDiagnostics]


class TruthBoundary(_B234Model):
    explicit_periodic_heat_kernel_profile_used: Literal[True]
    exact_b218_compact_layer_used: Literal[False]
    b227_compact_layer_theorem_applied: Literal[False]
    binary64_used: Literal[True]
    outward_interval_arithmetic_used: Literal[False]
    infinite_fourier_tail_bound_certified: Literal[False]
    full_feshbach_residual_certified: Literal[False]
    current_adjoint_kernel_decided: Literal[False]
    external_source_compatibility_decided: Literal[False]
    stationary_root_constructed: Literal[False]
    trajectory_controlled: Literal[False]
    navier_stokes_regularity_proved: Literal[False]
    clay_problem_solved: Literal[False]
    literature_novelty_claimed: Literal[False]


class B234Payload(_B234Model):
    configuration: HeatLayerConfiguration
    phase: PhaseDiagnostics
    grids: Annotated[tuple[GridDiagnostics, ...], Field(min_length=1)]
    truth: TruthBoundary


class B234HeatLayerAdjointScoutReport(_B234Model):
    schema_version: Literal["b234-heat-layer-adjoint-scout-v1"]
    verdict: Literal["RECONNAISSANCE_ONLY"]
    payload: B234Payload
    payload_sha256: Sha256Digest

    @model_validator(mode="after")
    def digest_reconstructs(self: Self) -> Self:
        observed = hashlib.sha256(self.payload.model_dump_json().encode()).hexdigest()
        if observed != self.payload_sha256:
            raise ValueError("the B234 reconnaissance digest does not reconstruct")
        return self


class _SeriesContext(_B234Model):
    model_config = ConfigDict(
        arbitrary_types_allowed=True,
        extra="forbid",
        frozen=True,
        strict=True,
    )

    heat_time: PositiveFloat
    frequencies: RealVector
    weighted_coefficients: RealVector
    normalization_mass: PositiveFloat


class _ProfileSamples(_B234Model):
    model_config = ConfigDict(
        arbitrary_types_allowed=True,
        extra="forbid",
        frozen=True,
        strict=True,
    )

    x: RealVector
    q: RealVector
    coefficients: ProfileCoefficientMap
    q_odd_symmetry_defect: NonnegativeFloat
    phase_reflection_defect: NonnegativeFloat
    coefficient_reality_defect: NonnegativeFloat


class _MatrixAssembly(_B234Model):
    model_config = ConfigDict(
        arbitrary_types_allowed=True,
        extra="forbid",
        frozen=True,
        strict=True,
    )

    modes: tuple[PlanarMode, ...]
    matrix: ComplexMatrix
    transport_skew_adjoint_defect: NonnegativeFloat


class _CutoffComputation(_B234Model):
    model_config = ConfigDict(
        arbitrary_types_allowed=True,
        extra="forbid",
        frozen=True,
        strict=True,
    )

    diagnostics: CutoffDiagnostics
    feshbach: ComplexMatrix


def canonical_configuration() -> HeatLayerConfiguration:
    return HeatLayerConfiguration(
        run_label="initial_ladder",
        heat_time=HEAT_TIME,
        delta=DELTA,
        beta=BETA,
        spectral_value=SPECTRAL_VALUE,
        phase_center=PHASE_CENTER,
        sine_terms=SINE_TERMS,
        vertical_grids=VERTICAL_GRIDS,
        cutoffs=(
            CutoffSpec(
                maximum_y_frequency=CUTOFFS[0][0],
                maximum_z_frequency=CUTOFFS[0][1],
            ),
            CutoffSpec(
                maximum_y_frequency=CUTOFFS[1][0],
                maximum_z_frequency=CUTOFFS[1][1],
            ),
            CutoffSpec(
                maximum_y_frequency=CUTOFFS[2][0],
                maximum_z_frequency=CUTOFFS[2][1],
            ),
        ),
    )


def extended_configuration() -> HeatLayerConfiguration:
    return HeatLayerConfiguration(
        run_label="extended_ladder",
        heat_time=HEAT_TIME,
        delta=DELTA,
        beta=BETA,
        spectral_value=SPECTRAL_VALUE,
        phase_center=PHASE_CENTER,
        sine_terms=SINE_TERMS,
        vertical_grids=EXTENDED_VERTICAL_GRIDS,
        cutoffs=(
            CutoffSpec(
                maximum_y_frequency=EXTENDED_CUTOFFS[0][0],
                maximum_z_frequency=EXTENDED_CUTOFFS[0][1],
            ),
            CutoffSpec(
                maximum_y_frequency=EXTENDED_CUTOFFS[1][0],
                maximum_z_frequency=EXTENDED_CUTOFFS[1][1],
            ),
            CutoffSpec(
                maximum_y_frequency=EXTENDED_CUTOFFS[2][0],
                maximum_z_frequency=EXTENDED_CUTOFFS[2][1],
            ),
        ),
    )


def deep_configuration() -> HeatLayerConfiguration:
    return HeatLayerConfiguration(
        run_label="deep_ladder",
        heat_time=HEAT_TIME,
        delta=DELTA,
        beta=BETA,
        spectral_value=SPECTRAL_VALUE,
        phase_center=PHASE_CENTER,
        sine_terms=SINE_TERMS,
        vertical_grids=DEEP_VERTICAL_GRIDS,
        cutoffs=(
            CutoffSpec(
                maximum_y_frequency=DEEP_CUTOFFS[0][0],
                maximum_z_frequency=DEEP_CUTOFFS[0][1],
            ),
            CutoffSpec(
                maximum_y_frequency=DEEP_CUTOFFS[1][0],
                maximum_z_frequency=DEEP_CUTOFFS[1][1],
            ),
            CutoffSpec(
                maximum_y_frequency=DEEP_CUTOFFS[2][0],
                maximum_z_frequency=DEEP_CUTOFFS[2][1],
            ),
        ),
    )


def point_response_coefficient(frequency: PositiveInteger) -> PositiveFloat:
    squared = frequency**2
    return 2.0 * frequency / ((squared + 4.0) * (2.0 * squared + 3.0))


def heat_normalization_mass(heat_time: PositiveFloat) -> PositiveFloat:
    return exp(-4.0 * heat_time) / 22.0 - exp(-heat_time) / 25.0


def _series_context(configuration: HeatLayerConfiguration) -> _SeriesContext:
    frequencies = np.arange(1, configuration.sine_terms + 1, dtype=np.float64)
    coefficients = 2.0 * frequencies / ((frequencies**2 + 4.0) * (2.0 * frequencies**2 + 3.0))
    weighted = coefficients * np.exp(-configuration.heat_time * frequencies**2)
    mass = heat_normalization_mass(configuration.heat_time)
    if mass <= 0.0:
        raise ValueError("the chosen heat time does not preserve negative winding mass")
    return _SeriesContext(
        heat_time=configuration.heat_time,
        frequencies=frequencies,
        weighted_coefficients=weighted,
        normalization_mass=mass,
    )


def _integrated_cosine(frequency: RealVector, x: RealVector) -> RealVector:
    frequency_grid = frequency[:, None]
    x_grid = x[None, :]
    result = np.empty((frequency.size, x.size), dtype=np.float64)
    zero_rows = frequency == 0.0
    result[zero_rows, :] = x_grid
    result[~zero_rows, :] = (
        np.sin(frequency_grid[~zero_rows, :] * x_grid) / frequency_grid[~zero_rows, :]
    )
    return result


def evaluate_heat_profile(x: RealVector, series: _SeriesContext) -> RealVector:
    return np.sin(np.outer(x, series.frequencies)) @ series.weighted_coefficients


def evaluate_phase_primitive(x: RealVector, series: _SeriesContext) -> RealVector:
    frequencies = series.frequencies
    integrated_product = 0.5 * (
        _integrated_cosine(frequencies - 1.0, x) - _integrated_cosine(frequencies + 1.0, x)
    ) - (_integrated_cosine(frequencies - 2.0, x) - _integrated_cosine(frequencies + 2.0, x))
    return series.weighted_coefficients @ integrated_product / series.normalization_mass


def _phase_root(target: FiniteFloat, series: _SeriesContext) -> PositiveFloat:
    scan = np.linspace(0.0, pi, ROOT_SCAN_POINTS, dtype=np.float64)
    residual = evaluate_phase_primitive(scan, series) - target
    crossing = np.flatnonzero(residual[:-1] * residual[1:] <= 0.0)
    if crossing.size == 0:
        raise ArithmeticError("the requested heat-layer phase root was not bracketed")
    lower = float(scan[crossing[0]])
    upper = float(scan[crossing[0] + 1])
    for _ in range(ROOT_BISECTION_STEPS):
        midpoint = 0.5 * (lower + upper)
        midpoint_residual = float(
            evaluate_phase_primitive(np.array([midpoint]), series)[0] - target
        )
        lower_residual = float(evaluate_phase_primitive(np.array([lower]), series)[0] - target)
        if lower_residual * midpoint_residual <= 0.0:
            upper = midpoint
        else:
            lower = midpoint
    return 0.5 * (lower + upper)


def _q_derivative_jet(x: FiniteFloat, series: _SeriesContext) -> DerivativeJet:
    rows = tuple(
        float(
            np.sum(
                series.weighted_coefficients
                * series.frequencies**order
                * np.sin(series.frequencies * x + order * pi / 2.0)
            )
        )
        for order in range(5)
    )
    return rows[0], rows[1], rows[2], rows[3], rows[4]


def _r4_at_b_equals_one(root: PositiveFloat, series: _SeriesContext) -> FiniteFloat:
    q0, q1, q2, q3, q4 = _q_derivative_jet(root, series)
    shear = (
        np.sin(root) - 2.0 * np.sin(2.0 * root),
        np.cos(root) - 4.0 * np.cos(2.0 * root),
        -np.sin(root) + 8.0 * np.sin(2.0 * root),
        -np.cos(root) + 16.0 * np.cos(2.0 * root),
    )
    theta1 = shear[0] * q0 / series.normalization_mass
    theta2 = (shear[1] * q0 + shear[0] * q1) / series.normalization_mass
    theta3 = (shear[2] * q0 + 2.0 * shear[1] * q1 + shear[0] * q2) / series.normalization_mass
    theta4 = (
        shear[3] * q0 + 3.0 * shear[2] * q1 + 3.0 * shear[1] * q2 + shear[0] * q3
    ) / series.normalization_mass
    p = theta1
    p1 = theta2
    p2 = theta3 - theta1**3
    p3 = theta4 - 6.0 * theta1**2 * theta2
    g1 = 2.0 * q0 * q1
    g2 = 2.0 * (q0 * q2 + q1**2)
    g3 = 2.0 * (q0 * q3 + 3.0 * q1 * q2)
    g4 = 2.0 * (q0 * q4 + 4.0 * q1 * q3 + 3.0 * q2**2)
    d4 = g4 / p**4
    d4 -= 6.0 * g3 * p1 / p**5
    d4 -= 4.0 * g2 * p2 / p**5
    d4 += 15.0 * g2 * p1**2 / p**6
    d4 -= g1 * p3 / p**5
    d4 += 10.0 * g1 * p1 * p2 / p**6
    d4 -= 15.0 * g1 * p1**3 / p**7
    return float(-d4 / 12.0)


def phase_diagnostics(configuration: HeatLayerConfiguration) -> PhaseDiagnostics:
    series = _series_context(configuration)
    mean = -series.normalization_mass
    plus_root = _phase_root(-pi / 4.0, series)
    minus_root = _phase_root(-3.0 * pi / 4.0, series)
    plus_r4 = _r4_at_b_equals_one(plus_root, series)
    minus_r4 = _r4_at_b_equals_one(minus_root, series)
    winding_mean = mean / series.normalization_mass
    return PhaseDiagnostics(
        heat_time=configuration.heat_time,
        sine_terms=configuration.sine_terms,
        mean_fprime_q=mean,
        normalization_mass=series.normalization_mass,
        winding_mean=winding_mean,
        winding_error_from_minus_one=abs(winding_mean + 1.0),
        plus_phase_root=plus_root,
        minus_phase_root=minus_root,
        plus_r4_at_b_equals_one=plus_r4,
        minus_r4_at_b_equals_one=minus_r4,
        both_r4_positive_in_binary64=bool(plus_r4 > 0.0 and minus_r4 > 0.0),
    )


def _fft_coefficients(values: RealVector) -> ComplexVector:
    return np.asarray(np.fft.fft(values) / values.size, dtype=np.complex128)


def _reality_defect(coefficients: ComplexVector) -> NonnegativeFloat:
    indices = np.arange(coefficients.size)
    reflected = np.conjugate(coefficients[(-indices) % coefficients.size])
    denominator = max(float(np.max(np.abs(coefficients))), np.finfo(np.float64).tiny)
    return float(np.max(np.abs(coefficients - reflected)) / denominator)


def _profile_samples(
    configuration: HeatLayerConfiguration,
    vertical_grid: EvenGridSize,
) -> _ProfileSamples:
    series = _series_context(configuration)
    x = 2.0 * pi * np.arange(vertical_grid, dtype=np.float64) / vertical_grid
    q = evaluate_heat_profile(x, series)
    phase = evaluate_phase_primitive(x, series)
    plus_sine = np.sin(configuration.phase_center + phase)
    minus_sine = np.sin(-configuration.phase_center + phase)
    q1_plus = configuration.delta**2 * plus_sine
    q2 = configuration.delta**3 * q
    q3_plus = -(configuration.delta**2) * plus_sine * (1.0 - 2.0 * configuration.delta**2 * q**2)
    q1_minus = configuration.delta**2 * minus_sine
    q3_minus = -(configuration.delta**2) * minus_sine * (1.0 - 2.0 * configuration.delta**2 * q**2)
    reflected_indices = (-np.arange(vertical_grid)) % vertical_grid
    q_odd_defect = float(np.max(np.abs(q + q[reflected_indices])))
    scale = max(float(np.max(np.abs(q1_plus))), np.finfo(np.float64).tiny)
    reflection_defect = max(
        float(np.max(np.abs(q1_minus + q1_plus[reflected_indices])) / scale),
        float(np.max(np.abs(q2 + q2[reflected_indices])) / scale),
        float(np.max(np.abs(q3_minus + q3_plus[reflected_indices])) / scale),
    )
    coefficients = {
        1: _fft_coefficients(q1_plus),
        2: _fft_coefficients(q2),
        3: _fft_coefficients(q3_plus),
    }
    coefficient_reality_defect = max(
        _reality_defect(coefficient) for coefficient in coefficients.values()
    )
    return _ProfileSamples(
        x=x,
        q=q,
        coefficients=coefficients,
        q_odd_symmetry_defect=q_odd_defect,
        phase_reflection_defect=reflection_defect,
        coefficient_reality_defect=coefficient_reality_defect,
    )


def _mode_census(cutoff: CutoffSpec) -> tuple[PlanarMode, ...]:
    return tuple(
        (y_frequency, z_frequency)
        for y_frequency in range(
            -cutoff.maximum_y_frequency,
            cutoff.maximum_y_frequency + 1,
        )
        for z_frequency in range(
            -cutoff.maximum_z_frequency,
            cutoff.maximum_z_frequency + 1,
        )
        if (y_frequency, z_frequency) != (0, 0)
    )


def _assemble_adjoint_matrix(
    configuration: HeatLayerConfiguration,
    profile: _ProfileSamples,
    cutoff: CutoffSpec,
) -> _MatrixAssembly:
    modes = _mode_census(cutoff)
    mode_index: ModeIndex = {mode: index for index, mode in enumerate(modes)}
    matrix = np.zeros((len(modes), len(modes)), dtype=np.complex128)
    diffusion = np.zeros_like(matrix)
    for column, (input_y, input_z) in enumerate(modes):
        diffusion[column, column] = configuration.beta * (
            input_y**2 + input_z**2 - configuration.spectral_value
        )
        for planar_y_shift in (-3, -2, -1, 1, 2, 3):
            output_y = input_y + planar_y_shift
            if abs(output_y) > cutoff.maximum_y_frequency:
                continue
            profile_coefficients = profile.coefficients[abs(planar_y_shift)]
            for output_z in range(
                -cutoff.maximum_z_frequency,
                cutoff.maximum_z_frequency + 1,
            ):
                output = (output_y, output_z)
                row = mode_index.get(output)
                if row is None:
                    continue
                planar_z_shift = output_z - input_z
                coefficient = profile_coefficients[planar_z_shift % profile_coefficients.size]
                multiplier = input_z - input_y * planar_z_shift / planar_y_shift
                matrix[row, column] += -1j * multiplier * coefficient
    transport = matrix.copy()
    transport_norm = max(
        float(np.linalg.norm(transport, ord="fro")),
        np.finfo(np.float64).tiny,
    )
    skew_defect = float(
        np.linalg.norm(transport.conjugate().T + transport, ord="fro") / transport_norm
    )
    return _MatrixAssembly(
        modes=modes,
        matrix=matrix + diffusion,
        transport_skew_adjoint_defect=skew_defect,
    )


def _relative_matrix_change(
    current: ComplexMatrix,
    previous: ComplexMatrix | None,
) -> MatrixChangeDiagnostics:
    if previous is None:
        return MatrixChangeDiagnostics(
            comparison_available=False,
            relative_change=0.0,
        )
    denominator = max(float(np.linalg.norm(current, ord=2)), np.finfo(np.float64).tiny)
    return MatrixChangeDiagnostics(
        comparison_available=True,
        relative_change=float(np.linalg.norm(current - previous, ord=2) / denominator),
    )


def _cutoff_computation(
    configuration: HeatLayerConfiguration,
    profile: _ProfileSamples,
    cutoff: CutoffSpec,
    previous_cutoff_feshbach: ComplexMatrix | None,
    previous_grid_feshbach: ComplexMatrix | None,
) -> _CutoffComputation:
    assembly = _assemble_adjoint_matrix(configuration, profile, cutoff)
    mode_index: ModeIndex = {mode: index for index, mode in enumerate(assembly.modes)}
    low_indices = [mode_index[mode] for mode in b233.LOW_MODES]
    low_index_set = set(low_indices)
    high_indices = [index for index in range(len(assembly.modes)) if index not in low_index_set]
    low_low = assembly.matrix[np.ix_(low_indices, low_indices)]
    low_high = assembly.matrix[np.ix_(low_indices, high_indices)]
    high_low = assembly.matrix[np.ix_(high_indices, low_indices)]
    high_high = assembly.matrix[np.ix_(high_indices, high_indices)]
    response = np.linalg.solve(high_high, high_low)
    feshbach = low_low - low_high @ response
    solve_denominator = max(
        float(np.linalg.norm(high_low, ord="fro")),
        np.finfo(np.float64).tiny,
    )
    solve_residual = float(
        np.linalg.norm(high_high @ response - high_low, ord="fro") / solve_denominator
    )
    high_singular_values = np.linalg.svd(high_high, compute_uv=False)
    full_singular_values = np.linalg.svd(assembly.matrix, compute_uv=False)
    _, feshbach_singular_values, feshbach_right_vectors = np.linalg.svd(
        feshbach,
        full_matrices=False,
    )
    boundary_rows = np.array(
        [
            abs(assembly.modes[index][0]) == cutoff.maximum_y_frequency
            or abs(assembly.modes[index][1]) == cutoff.maximum_z_frequency
            for index in high_indices
        ],
        dtype=np.bool_,
    )
    aggregate_response_energy = float(np.linalg.norm(response, ord="fro") ** 2)
    aggregate_boundary_energy = float(np.linalg.norm(response[boundary_rows, :], ord="fro") ** 2)
    aggregate_boundary_fraction = aggregate_boundary_energy / max(
        aggregate_response_energy,
        np.finfo(np.float64).tiny,
    )
    y_boundary_rows = np.array(
        [abs(assembly.modes[index][0]) == cutoff.maximum_y_frequency for index in high_indices],
        dtype=np.bool_,
    )
    z_boundary_rows = np.array(
        [abs(assembly.modes[index][1]) == cutoff.maximum_z_frequency for index in high_indices],
        dtype=np.bool_,
    )
    aggregate_y_boundary_fraction = float(
        np.linalg.norm(response[y_boundary_rows, :], ord="fro") ** 2
        / max(aggregate_response_energy, np.finfo(np.float64).tiny)
    )
    aggregate_z_boundary_fraction = float(
        np.linalg.norm(response[z_boundary_rows, :], ord="fro") ** 2
        / max(aggregate_response_energy, np.finfo(np.float64).tiny)
    )
    near_null_low_vector = feshbach_right_vectors[-1, :].conjugate()
    near_null_response = response @ near_null_low_vector
    near_null_response_energy = float(np.linalg.norm(near_null_response) ** 2)
    near_null_boundary_fraction = float(
        np.linalg.norm(near_null_response[boundary_rows]) ** 2
        / max(near_null_response_energy, np.finfo(np.float64).tiny)
    )
    near_null_y_boundary_fraction = float(
        np.linalg.norm(near_null_response[y_boundary_rows]) ** 2
        / max(near_null_response_energy, np.finfo(np.float64).tiny)
    )
    near_null_z_boundary_fraction = float(
        np.linalg.norm(near_null_response[z_boundary_rows]) ** 2
        / max(near_null_response_energy, np.finfo(np.float64).tiny)
    )
    condition = float(high_singular_values[0] / high_singular_values[-1])
    if not all(
        isfinite(value)
        for value in (
            solve_residual,
            aggregate_boundary_fraction,
            near_null_boundary_fraction,
            condition,
            float(full_singular_values[-1]),
            float(feshbach_singular_values[-1]),
        )
    ):
        raise ArithmeticError("the B234 matrix diagnostics contain a non-finite value")
    diagnostics = CutoffDiagnostics(
        maximum_y_frequency=cutoff.maximum_y_frequency,
        maximum_z_frequency=cutoff.maximum_z_frequency,
        matrix_dimension=len(assembly.modes),
        high_dimension=len(high_indices),
        smallest_full_singular_value=float(full_singular_values[-1]),
        smallest_feshbach_singular_value=float(feshbach_singular_values[-1]),
        high_block_condition_number=condition,
        transport_skew_adjoint_defect=assembly.transport_skew_adjoint_defect,
        schur_solve_relative_residual=solve_residual,
        aggregate_response_boundary_energy_fraction=aggregate_boundary_fraction,
        aggregate_response_y_boundary_energy_fraction=aggregate_y_boundary_fraction,
        aggregate_response_z_boundary_energy_fraction=aggregate_z_boundary_fraction,
        near_null_response_boundary_energy_fraction=near_null_boundary_fraction,
        near_null_response_y_boundary_energy_fraction=near_null_y_boundary_fraction,
        near_null_response_z_boundary_energy_fraction=near_null_z_boundary_fraction,
        change_from_previous_cutoff=_relative_matrix_change(
            feshbach,
            previous_cutoff_feshbach,
        ),
        change_from_previous_grid=_relative_matrix_change(
            feshbach,
            previous_grid_feshbach,
        ),
    )
    return _CutoffComputation(diagnostics=diagnostics, feshbach=feshbach)


def _grid_diagnostics(
    configuration: HeatLayerConfiguration,
    vertical_grid: EvenGridSize,
    previous_grid: FeshbachMap,
) -> tuple[GridDiagnostics, FeshbachMap]:
    profile = _profile_samples(configuration, vertical_grid)
    rows: list[CutoffDiagnostics] = []
    matrices: FeshbachMap = {}
    previous_cutoff: ComplexMatrix | None = None
    for cutoff in configuration.cutoffs:
        key = (cutoff.maximum_y_frequency, cutoff.maximum_z_frequency)
        computation = _cutoff_computation(
            configuration,
            profile,
            cutoff,
            previous_cutoff,
            previous_grid.get(key),
        )
        rows.append(computation.diagnostics)
        matrices[key] = computation.feshbach
        previous_cutoff = computation.feshbach
    return (
        GridDiagnostics(
            vertical_grid=vertical_grid,
            q_odd_symmetry_defect=profile.q_odd_symmetry_defect,
            phase_reflection_defect=profile.phase_reflection_defect,
            coefficient_reality_defect=profile.coefficient_reality_defect,
            cutoffs=(rows[0], rows[1], rows[2]),
        ),
        matrices,
    )


def run_b234_heat_layer_adjoint_scout(
    configuration: HeatLayerConfiguration,
) -> B234HeatLayerAdjointScoutReport:
    phase = phase_diagnostics(configuration)
    previous_grid: FeshbachMap = {}
    grid_rows: list[GridDiagnostics] = []
    for vertical_grid in configuration.vertical_grids:
        diagnostics, previous_grid = _grid_diagnostics(
            configuration,
            vertical_grid,
            previous_grid,
        )
        grid_rows.append(diagnostics)
    payload = B234Payload(
        configuration=configuration,
        phase=phase,
        grids=tuple(grid_rows),
        truth=TruthBoundary(
            explicit_periodic_heat_kernel_profile_used=True,
            exact_b218_compact_layer_used=False,
            b227_compact_layer_theorem_applied=False,
            binary64_used=True,
            outward_interval_arithmetic_used=False,
            infinite_fourier_tail_bound_certified=False,
            full_feshbach_residual_certified=False,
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
    return B234HeatLayerAdjointScoutReport(
        schema_version="b234-heat-layer-adjoint-scout-v1",
        verdict=VERDICT,
        payload=payload,
        payload_sha256=digest,
    )


def run_canonical_b234_heat_layer_adjoint_scout() -> B234HeatLayerAdjointScoutReport:
    return run_b234_heat_layer_adjoint_scout(canonical_configuration())


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run the binary64 B234 periodic heat-layer adjoint scout."
    )
    parser.add_argument("output", type=Path)
    ladder = parser.add_mutually_exclusive_group()
    ladder.add_argument("--extended", action="store_true")
    ladder.add_argument("--deep", action="store_true")
    arguments = parser.parse_args()
    if arguments.deep:
        configuration = deep_configuration()
    elif arguments.extended:
        configuration = extended_configuration()
    else:
        configuration = canonical_configuration()
    report = run_b234_heat_layer_adjoint_scout(configuration)
    arguments.output.parent.mkdir(parents=True, exist_ok=True)
    arguments.output.write_text(report.model_dump_json(indent=2) + "\n", encoding="utf-8")
    LOGGER.info("wrote B234 scout=%s digest=%s", arguments.output, report.payload_sha256)


if __name__ == "__main__":
    main()
