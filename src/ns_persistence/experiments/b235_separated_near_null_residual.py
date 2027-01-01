from __future__ import annotations

import argparse
import hashlib
import logging
from math import fsum, isclose, isfinite, sqrt
from pathlib import Path
from typing import Annotated, Literal, Protocol, Self

import numpy as np
import numpy.typing as npt
from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.certification import b233_periodic_adjoint_feshbach as b233
from ns_persistence.experiments import b234_heat_layer_adjoint_scout as b234
from ns_persistence.types import Sha256Digest

type PlanarMode = tuple[int, int]
type ModeIndex = dict[PlanarMode, int]
type ComplexMatrix = npt.NDArray[np.complex128]
type ComplexVector = npt.NDArray[np.complex128]
type ComplexTensor = npt.NDArray[np.complex128]
type IntegerVector = npt.NDArray[np.int64]
type RealVector = npt.NDArray[np.float64]
type BooleanMatrix = npt.NDArray[np.bool_]
type ProfileCoefficientMap = dict[int, ComplexVector]
type ReflectionParity = Literal["even_y", "odd_y"]
type SweepAxis = Literal["fixed_nz", "fixed_ny"]

FiniteFloat = Annotated[float, Strict(), Field(allow_inf_nan=False)]
PositiveFloat = Annotated[float, Strict(), Field(gt=0.0, allow_inf_nan=False)]
NonnegativeFloat = Annotated[float, Strict(), Field(ge=0.0, allow_inf_nan=False)]
PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
NonnegativeInteger = Annotated[int, Strict(), Field(ge=0)]
SignedInteger = Annotated[int, Strict()]


class ResidualKernelConfiguration(Protocol):
    @property
    def beta(self: Self) -> PositiveFloat: ...

    @property
    def spectral_value(self: Self) -> PositiveFloat: ...

    @property
    def vertical_grid(self: Self) -> PositiveInteger: ...

    @property
    def horizontal_padding(self: Self) -> PositiveInteger: ...

    @property
    def nyquist_edge_width(self: Self) -> PositiveInteger: ...


VERTICAL_GRID = 4096
HORIZONTAL_PADDING = 3
NYQUIST_EDGE_WIDTH = 64
FIXED_NZ = 64
FIXED_NY = 9
HORIZONTAL_CUTOFFS = (5, 6, 7, 8, 9)
VERTICAL_CUTOFFS = (32, 40, 48, 56, 64)
MAXIMUM_CUTOFF = (FIXED_NY, FIXED_NZ)
PLANAR_SHIFTS = (-3, -2, -1, 1, 2, 3)
LOW_EVEN_LABELS: tuple[PlanarMode, ...] = (
    (1, 0),
    (0, -1),
    (0, 1),
    (1, -1),
    (1, 1),
)
LOW_ODD_LABELS: tuple[PlanarMode, ...] = ((1, 0), (1, -1), (1, 1))
VERDICT: Literal["RECONNAISSANCE_ONLY"] = "RECONNAISSANCE_ONLY"
NORM_CONVENTION: Literal["normalized_torus_parseval_sum_abs2"] = (
    "normalized_torus_parseval_sum_abs2"
)
LOGGER = logging.getLogger(__name__)


class _B235Model(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        validate_default=True,
        revalidate_instances="always",
    )


class SweepSpec(_B235Model):
    axis: SweepAxis
    fixed_frequency: PositiveInteger
    varying_frequencies: Annotated[tuple[PositiveInteger, ...], Field(min_length=2)]

    @model_validator(mode="after")
    def frequencies_are_strictly_increasing(self: Self) -> Self:
        if tuple(sorted(set(self.varying_frequencies))) != self.varying_frequencies:
            raise ValueError("B235 sweep frequencies must be unique and strictly increasing")
        return self


class B235Configuration(_B235Model):
    heat_time: PositiveFloat
    delta: PositiveFloat
    beta: PositiveFloat
    spectral_value: PositiveFloat
    phase_center: FiniteFloat
    sine_terms: PositiveInteger
    vertical_grid: PositiveInteger
    horizontal_padding: PositiveInteger
    nyquist_edge_width: PositiveInteger
    fixed_nz_sweep: SweepSpec
    fixed_ny_sweep: SweepSpec

    @model_validator(mode="after")
    def canonical_contract_holds(self: Self) -> Self:
        expected_scalars = (
            b234.HEAT_TIME,
            b234.DELTA,
            b234.BETA,
            b234.SPECTRAL_VALUE,
            b234.PHASE_CENTER,
        )
        observed_scalars = (
            self.heat_time,
            self.delta,
            self.beta,
            self.spectral_value,
            self.phase_center,
        )
        if observed_scalars != expected_scalars:
            raise ValueError("B235 requires the canonical B234 heat-layer scaling")
        if self.sine_terms != b234.SINE_TERMS:
            raise ValueError("B235 requires the canonical B234 sine truncation")
        if self.vertical_grid != VERTICAL_GRID:
            raise ValueError("B235 requires the 4096-point vertical grid")
        if self.horizontal_padding != HORIZONTAL_PADDING:
            raise ValueError("B235 requires the exact three-shell horizontal padding")
        if self.nyquist_edge_width != NYQUIST_EDGE_WIDTH:
            raise ValueError("B235 requires the canonical Nyquist edge width")
        if self.fixed_nz_sweep != SweepSpec(
            axis="fixed_nz",
            fixed_frequency=FIXED_NZ,
            varying_frequencies=HORIZONTAL_CUTOFFS,
        ):
            raise ValueError("B235 requires the canonical fixed-Nz sweep")
        if self.fixed_ny_sweep != SweepSpec(
            axis="fixed_ny",
            fixed_frequency=FIXED_NY,
            varying_frequencies=VERTICAL_CUTOFFS,
        ):
            raise ValueError("B235 requires the canonical fixed-Ny sweep")
        return self


class FourierCoefficient(_B235Model):
    y_frequency: SignedInteger
    z_frequency: SignedInteger
    real: FiniteFloat
    imaginary: FiniteFloat


class CandidateVector(_B235Model):
    phase_pivot_mode: FourierCoefficient
    low_coefficients: Annotated[tuple[FourierCoefficient, ...], Field(min_length=8, max_length=8)]
    high_coefficients: Annotated[tuple[FourierCoefficient, ...], Field(min_length=1)]
    low_norm_squared: PositiveFloat
    high_norm_squared: NonnegativeFloat
    total_norm: PositiveFloat
    phase_pivot_imaginary_defect: NonnegativeFloat

    @model_validator(mode="after")
    def coefficient_partition_is_canonical(self: Self) -> Self:
        low_modes = tuple(
            (coefficient.y_frequency, coefficient.z_frequency)
            for coefficient in self.low_coefficients
        )
        if low_modes != b233.LOW_MODES:
            raise ValueError("the B235 low vector must use B233's exact mode order")
        high_modes = tuple(
            (coefficient.y_frequency, coefficient.z_frequency)
            for coefficient in self.high_coefficients
        )
        if len(set(high_modes)) != len(high_modes):
            raise ValueError("the B235 high vector contains a duplicate mode")
        if set(low_modes) & set(high_modes):
            raise ValueError("the B235 low and high vectors overlap")
        pivot_mode = (
            self.phase_pivot_mode.y_frequency,
            self.phase_pivot_mode.z_frequency,
        )
        if pivot_mode not in low_modes:
            raise ValueError("the B235 phase pivot must be a low mode")
        pivot = self.low_coefficients[low_modes.index(pivot_mode)]
        if self.phase_pivot_mode != pivot:
            raise ValueError("the B235 phase pivot coefficient does not reconstruct")
        low_norm_squared = fsum(
            coefficient.real**2 + coefficient.imaginary**2 for coefficient in self.low_coefficients
        )
        high_norm_squared = fsum(
            coefficient.real**2 + coefficient.imaginary**2 for coefficient in self.high_coefficients
        )
        if not isclose(low_norm_squared, self.low_norm_squared, rel_tol=5e-13, abs_tol=1e-15):
            raise ValueError("the B235 low coefficient norm does not reconstruct")
        if not isclose(high_norm_squared, self.high_norm_squared, rel_tol=5e-13, abs_tol=1e-15):
            raise ValueError("the B235 high coefficient norm does not reconstruct")
        if not isclose(
            self.total_norm**2,
            self.low_norm_squared + self.high_norm_squared,
            rel_tol=5e-13,
            abs_tol=1e-15,
        ):
            raise ValueError("the B235 total candidate norm does not reconstruct")
        if not isclose(
            self.phase_pivot_imaginary_defect,
            abs(self.phase_pivot_mode.imaginary),
            rel_tol=0.0,
            abs_tol=1e-18,
        ):
            raise ValueError("the B235 phase-pivot defect does not reconstruct")
        return self


class ReflectionDiagnostics(_B235Model):
    operator_commutator_relative_defect: NonnegativeFloat
    cross_block_relative_defect: NonnegativeFloat
    even_singular_values_descending: Annotated[
        tuple[NonnegativeFloat, ...],
        Field(min_length=5, max_length=5),
    ]
    odd_singular_values_descending: Annotated[
        tuple[NonnegativeFloat, ...],
        Field(min_length=3, max_length=3),
    ]
    selected_parity: ReflectionParity
    selected_smallest_singular_value: NonnegativeFloat
    selected_second_to_first_gap_ratio: NonnegativeFloat
    low_vector_reflection_relative_defect: NonnegativeFloat
    high_vector_reflection_relative_defect: NonnegativeFloat


class OutgoingShellResidual(_B235Model):
    shell_distance: PositiveInteger
    normalized_residual: NonnegativeFloat


class ResidualDiagnostics(_B235Model):
    norm_convention: Literal["normalized_torus_parseval_sum_abs2"]
    fft_vertical_grid: PositiveInteger
    exact_horizontal_padding: PositiveInteger
    finite_interior_normalized_residual: NonnegativeFloat
    fft_resolved_exterior_normalized_residual: NonnegativeFloat
    fft_resolved_total_normalized_residual: NonnegativeFloat
    horizontal_exterior_normalized_residual: NonnegativeFloat
    vertical_exterior_normalized_residual: NonnegativeFloat
    outgoing_y_shells: tuple[OutgoingShellResidual, OutgoingShellResidual, OutgoingShellResidual]
    nyquist_edge_exterior_energy_fraction: NonnegativeFloat
    finite_to_fft_action_relative_defect: NonnegativeFloat
    feshbach_residual_identity_relative_defect: NonnegativeFloat
    residual_pythagorean_relative_defect: NonnegativeFloat
    graph_exterior_operator_norm: NonnegativeFloat
    fft_resolved_cross_operator_norm: NonnegativeFloat
    fft_resolved_b233_defect_proxy: NonnegativeFloat
    defect_proxy_to_singular_value_ratio: NonnegativeFloat
    mean_mode_leakage_norm: NonnegativeFloat

    @model_validator(mode="after")
    def outgoing_shells_cover_the_exact_horizontal_padding(self: Self) -> Self:
        if tuple(row.shell_distance for row in self.outgoing_y_shells) != (1, 2, 3):
            raise ValueError("the B235 outgoing shells must be the three exact distances")
        return self


class SweepMembership(_B235Model):
    fixed_nz: bool
    fixed_ny: bool


class CutoffResult(_B235Model):
    maximum_y_frequency: PositiveInteger
    maximum_z_frequency: PositiveInteger
    matrix_dimension: PositiveInteger
    high_dimension: PositiveInteger
    membership: SweepMembership
    high_block_solve_relative_residual: NonnegativeFloat
    reflection: ReflectionDiagnostics
    candidate: CandidateVector
    residual: ResidualDiagnostics

    @model_validator(mode="after")
    def cutoff_and_candidate_partition_reconstruct(self: Self) -> Self:
        cutoff = b234.CutoffSpec(
            maximum_y_frequency=self.maximum_y_frequency,
            maximum_z_frequency=self.maximum_z_frequency,
        )
        modes = b234._mode_census(cutoff)
        low_modes = set(b233.LOW_MODES)
        expected_high_modes = tuple(mode for mode in modes if mode not in low_modes)
        observed_high_modes = tuple(
            (coefficient.y_frequency, coefficient.z_frequency)
            for coefficient in self.candidate.high_coefficients
        )
        if self.matrix_dimension != len(modes):
            raise ValueError("the B235 cutoff matrix dimension does not reconstruct")
        if self.high_dimension != len(expected_high_modes):
            raise ValueError("the B235 cutoff high dimension does not reconstruct")
        if observed_high_modes != expected_high_modes:
            raise ValueError("the B235 high coefficient census does not reconstruct")
        if self.membership.fixed_nz != (self.maximum_z_frequency == FIXED_NZ):
            raise ValueError("the B235 fixed-Nz membership does not reconstruct")
        if self.membership.fixed_ny != (self.maximum_y_frequency == FIXED_NY):
            raise ValueError("the B235 fixed-Ny membership does not reconstruct")
        singular_values = (
            self.reflection.even_singular_values_descending
            if self.reflection.selected_parity == "even_y"
            else self.reflection.odd_singular_values_descending
        )
        if self.reflection.selected_smallest_singular_value != singular_values[-1]:
            raise ValueError("the B235 selected singular value does not reconstruct")
        return self


class TruthBoundary(_B235Model):
    explicit_periodic_heat_kernel_profile_used: Literal[True]
    fixed_nz_and_fixed_ny_sweeps_used: Literal[True]
    exact_y_reflection_blocks_used: Literal[True]
    fft_resolved_padded_residual_computed: Literal[True]
    binary64_used: Literal[True]
    exact_b218_compact_layer_used: Literal[False]
    b227_compact_layer_theorem_applied: Literal[False]
    outward_interval_arithmetic_used: Literal[False]
    infinite_fourier_tail_bound_certified: Literal[False]
    full_infinite_residual_certified: Literal[False]
    full_feshbach_residual_certified: Literal[False]
    current_adjoint_kernel_decided: Literal[False]
    external_source_compatibility_decided: Literal[False]
    stationary_root_constructed: Literal[False]
    trajectory_controlled: Literal[False]
    navier_stokes_regularity_proved: Literal[False]
    clay_problem_solved: Literal[False]
    literature_novelty_claimed: Literal[False]


class B235Payload(_B235Model):
    configuration: B235Configuration
    phase: b234.PhaseDiagnostics
    cutoffs: Annotated[tuple[CutoffResult, ...], Field(min_length=9, max_length=9)]
    truth: TruthBoundary

    @model_validator(mode="after")
    def cutoffs_are_the_canonical_unique_union(self: Self) -> Self:
        observed = tuple(
            (cutoff.maximum_y_frequency, cutoff.maximum_z_frequency) for cutoff in self.cutoffs
        )
        if observed != canonical_cutoffs():
            raise ValueError("the B235 payload does not contain the canonical unique cutoffs")
        return self


class B235SeparatedNearNullResidualReport(_B235Model):
    schema_version: Literal["b235-separated-near-null-residual-v1"]
    verdict: Literal["RECONNAISSANCE_ONLY"]
    payload: B235Payload
    payload_sha256: Sha256Digest

    @model_validator(mode="after")
    def digest_reconstructs(self: Self) -> Self:
        observed = hashlib.sha256(self.payload.model_dump_json().encode()).hexdigest()
        if observed != self.payload_sha256:
            raise ValueError("the B235 reconnaissance digest does not reconstruct")
        return self


class ReflectionBasis(_B235Model):
    model_config = ConfigDict(
        arbitrary_types_allowed=True,
        extra="forbid",
        frozen=True,
        strict=True,
    )

    parity: ReflectionParity
    labels: tuple[PlanarMode, ...]
    primary_indices: IntegerVector
    reflected_indices: IntegerVector
    primary_weights: RealVector
    reflected_weights: RealVector
    full_dimension: PositiveInteger


class MatrixCompression(_B235Model):
    model_config = ConfigDict(
        arbitrary_types_allowed=True,
        extra="forbid",
        frozen=True,
        strict=True,
    )

    modes: tuple[PlanarMode, ...]
    matrix: ComplexMatrix


class ResolvedAction(_B235Model):
    model_config = ConfigDict(
        arbitrary_types_allowed=True,
        extra="forbid",
        frozen=True,
        strict=True,
    )

    output_y_frequencies: IntegerVector
    vertical_frequencies: IntegerVector
    coefficients: ComplexTensor


class _ParityComputation(_B235Model):
    model_config = ConfigDict(
        arbitrary_types_allowed=True,
        extra="forbid",
        frozen=True,
        strict=True,
    )

    parity: ReflectionParity
    basis: ReflectionBasis
    low_indices: IntegerVector
    high_indices: IntegerVector
    response: ComplexMatrix
    feshbach: ComplexMatrix
    singular_values: RealVector
    low_vector: ComplexVector
    high_vector: ComplexVector
    full_low_vector: ComplexVector
    full_high_vector: ComplexVector
    solve_relative_residual: NonnegativeFloat


def canonical_configuration() -> B235Configuration:
    return B235Configuration(
        heat_time=b234.HEAT_TIME,
        delta=b234.DELTA,
        beta=b234.BETA,
        spectral_value=b234.SPECTRAL_VALUE,
        phase_center=b234.PHASE_CENTER,
        sine_terms=b234.SINE_TERMS,
        vertical_grid=VERTICAL_GRID,
        horizontal_padding=HORIZONTAL_PADDING,
        nyquist_edge_width=NYQUIST_EDGE_WIDTH,
        fixed_nz_sweep=SweepSpec(
            axis="fixed_nz",
            fixed_frequency=FIXED_NZ,
            varying_frequencies=HORIZONTAL_CUTOFFS,
        ),
        fixed_ny_sweep=SweepSpec(
            axis="fixed_ny",
            fixed_frequency=FIXED_NY,
            varying_frequencies=VERTICAL_CUTOFFS,
        ),
    )


def canonical_cutoffs() -> tuple[PlanarMode, ...]:
    horizontal = tuple((maximum_y, FIXED_NZ) for maximum_y in HORIZONTAL_CUTOFFS)
    vertical = tuple(
        (FIXED_NY, maximum_z) for maximum_z in VERTICAL_CUTOFFS if maximum_z != FIXED_NZ
    )
    return horizontal + vertical


def _profile_configuration() -> b234.HeatLayerConfiguration:
    return b234.deep_configuration()


def slice_principal_compression(
    maximum_modes: tuple[PlanarMode, ...],
    maximum_matrix: ComplexMatrix,
    cutoff: b234.CutoffSpec,
) -> MatrixCompression:
    modes = b234._mode_census(cutoff)
    maximum_index: ModeIndex = {mode: index for index, mode in enumerate(maximum_modes)}
    indices = np.array([maximum_index[mode] for mode in modes], dtype=np.int64)
    return MatrixCompression(
        modes=modes,
        matrix=np.asarray(maximum_matrix[np.ix_(indices, indices)], dtype=np.complex128),
    )


def reflection_basis(
    modes: tuple[PlanarMode, ...],
    parity: ReflectionParity,
) -> ReflectionBasis:
    mode_index: ModeIndex = {mode: index for index, mode in enumerate(modes)}
    maximum_y = max(abs(mode[0]) for mode in modes)
    maximum_z = max(abs(mode[1]) for mode in modes)
    labels: list[PlanarMode] = []
    primary_indices: list[int] = []
    reflected_indices: list[int] = []
    primary_weights: list[float] = []
    reflected_weights: list[float] = []
    inverse_sqrt_two = 1.0 / sqrt(2.0)
    if parity == "even_y":
        for z_frequency in range(-maximum_z, maximum_z + 1):
            if z_frequency == 0:
                continue
            labels.append((0, z_frequency))
            index = mode_index[(0, z_frequency)]
            primary_indices.append(index)
            reflected_indices.append(index)
            primary_weights.append(1.0)
            reflected_weights.append(0.0)
    for y_frequency in range(1, maximum_y + 1):
        for z_frequency in range(-maximum_z, maximum_z + 1):
            labels.append((y_frequency, z_frequency))
            primary_indices.append(mode_index[(-y_frequency, z_frequency)])
            reflected_indices.append(mode_index[(y_frequency, z_frequency)])
            primary_weights.append(inverse_sqrt_two)
            reflected_weights.append(inverse_sqrt_two if parity == "even_y" else -inverse_sqrt_two)
    return ReflectionBasis(
        parity=parity,
        labels=tuple(labels),
        primary_indices=np.array(primary_indices, dtype=np.int64),
        reflected_indices=np.array(reflected_indices, dtype=np.int64),
        primary_weights=np.array(primary_weights, dtype=np.float64),
        reflected_weights=np.array(reflected_weights, dtype=np.float64),
        full_dimension=len(modes),
    )


def compress_reflection_block(
    matrix: ComplexMatrix,
    row_basis: ReflectionBasis,
    column_basis: ReflectionBasis | None = None,
) -> ComplexMatrix:
    columns = row_basis if column_basis is None else column_basis
    row_primary = row_basis.primary_indices
    row_reflected = row_basis.reflected_indices
    column_primary = columns.primary_indices
    column_reflected = columns.reflected_indices
    result = np.asarray(
        matrix[np.ix_(row_primary, column_primary)]
        * row_basis.primary_weights[:, None]
        * columns.primary_weights[None, :],
        dtype=np.complex128,
    )
    result += (
        matrix[np.ix_(row_primary, column_reflected)]
        * row_basis.primary_weights[:, None]
        * columns.reflected_weights[None, :]
    )
    result += (
        matrix[np.ix_(row_reflected, column_primary)]
        * row_basis.reflected_weights[:, None]
        * columns.primary_weights[None, :]
    )
    result += (
        matrix[np.ix_(row_reflected, column_reflected)]
        * row_basis.reflected_weights[:, None]
        * columns.reflected_weights[None, :]
    )
    return result


def lift_reflection_vector(basis: ReflectionBasis, vector: ComplexVector) -> ComplexVector:
    if vector.shape != (len(basis.labels),):
        raise ValueError("the reflection vector has the wrong block dimension")
    lifted = np.zeros(basis.full_dimension, dtype=np.complex128)
    lifted[basis.primary_indices] += basis.primary_weights * vector
    lifted[basis.reflected_indices] += basis.reflected_weights * vector
    return lifted


def _low_labels(parity: ReflectionParity) -> tuple[PlanarMode, ...]:
    return LOW_EVEN_LABELS if parity == "even_y" else LOW_ODD_LABELS


def _parity_computation(
    modes: tuple[PlanarMode, ...],
    matrix: ComplexMatrix,
    parity: ReflectionParity,
) -> _ParityComputation:
    basis = reflection_basis(modes, parity)
    block = compress_reflection_block(matrix, basis)
    label_index: ModeIndex = {mode: index for index, mode in enumerate(basis.labels)}
    low_indices = np.array([label_index[label] for label in _low_labels(parity)], dtype=np.int64)
    low_set = set(int(index) for index in low_indices)
    high_indices = np.array(
        [index for index in range(len(basis.labels)) if index not in low_set],
        dtype=np.int64,
    )
    low_low = block[np.ix_(low_indices, low_indices)]
    low_high = block[np.ix_(low_indices, high_indices)]
    high_low = block[np.ix_(high_indices, low_indices)]
    high_high = block[np.ix_(high_indices, high_indices)]
    response = np.asarray(np.linalg.solve(high_high, high_low), dtype=np.complex128)
    feshbach = low_low - low_high @ response
    _, singular_values, right_vectors = np.linalg.svd(feshbach, full_matrices=False)
    low_vector = np.asarray(right_vectors[-1, :].conjugate(), dtype=np.complex128)
    high_vector = np.asarray(-(response @ low_vector), dtype=np.complex128)
    block_low_vector = np.zeros(len(basis.labels), dtype=np.complex128)
    block_high_vector = np.zeros(len(basis.labels), dtype=np.complex128)
    block_low_vector[low_indices] = low_vector
    block_high_vector[high_indices] = high_vector
    solve_denominator = max(float(np.linalg.norm(high_low, ord="fro")), np.finfo(float).tiny)
    solve_residual = float(
        np.linalg.norm(high_high @ response - high_low, ord="fro") / solve_denominator
    )
    return _ParityComputation(
        parity=parity,
        basis=basis,
        low_indices=low_indices,
        high_indices=high_indices,
        response=response,
        feshbach=feshbach,
        singular_values=np.asarray(singular_values, dtype=np.float64),
        low_vector=low_vector,
        high_vector=high_vector,
        full_low_vector=lift_reflection_vector(basis, block_low_vector),
        full_high_vector=lift_reflection_vector(basis, block_high_vector),
        solve_relative_residual=solve_residual,
    )


def canonicalize_candidate_phase(
    modes: tuple[PlanarMode, ...],
    low_vector: ComplexVector,
    high_vector: ComplexVector,
) -> tuple[ComplexVector, ComplexVector, PlanarMode, float]:
    mode_index: ModeIndex = {mode: index for index, mode in enumerate(modes)}
    low_values = np.array([low_vector[mode_index[mode]] for mode in b233.LOW_MODES])
    pivot_order = int(np.argmax(np.abs(low_values)))
    pivot_mode = b233.LOW_MODES[pivot_order]
    pivot = low_values[pivot_order]
    if abs(pivot) == 0.0:
        raise ArithmeticError("the B235 low singular vector has no nonzero phase pivot")
    phase = abs(pivot) / pivot
    canonical_low = np.asarray(low_vector * phase, dtype=np.complex128)
    canonical_high = np.asarray(high_vector * phase, dtype=np.complex128)
    canonical_pivot = canonical_low[mode_index[pivot_mode]]
    return canonical_low, canonical_high, pivot_mode, abs(float(canonical_pivot.imag))


def _signed_vertical_frequencies(vertical_grid: int) -> IntegerVector:
    return np.asarray(np.fft.fftfreq(vertical_grid, d=1.0 / vertical_grid), dtype=np.int64)


def apply_fft_resolved_adjoint(
    configuration: ResidualKernelConfiguration,
    profile_coefficients: ProfileCoefficientMap,
    input_modes: tuple[PlanarMode, ...],
    coefficient_columns: ComplexMatrix,
    maximum_output_y_frequency: PositiveInteger,
) -> ResolvedAction:
    if coefficient_columns.shape[0] != len(input_modes):
        raise ValueError("the B235 coefficient columns do not match the input mode census")
    vertical_grid = configuration.vertical_grid
    vertical_frequencies = _signed_vertical_frequencies(vertical_grid)
    column_count = coefficient_columns.shape[1]
    input_y_frequencies = tuple(sorted({mode[0] for mode in input_modes}))
    input_by_y: dict[int, ComplexMatrix] = {}
    for y_frequency in input_y_frequencies:
        coefficients = np.zeros((vertical_grid, column_count), dtype=np.complex128)
        for row, (mode_y, mode_z) in enumerate(input_modes):
            if mode_y == y_frequency:
                coefficients[mode_z % vertical_grid, :] = coefficient_columns[row, :]
        input_by_y[y_frequency] = coefficients
    profile_values: dict[int, tuple[ComplexVector, ComplexVector]] = {}
    for absolute_shift, coefficients in profile_coefficients.items():
        values = np.fft.ifft(coefficients) * vertical_grid
        derivative_values = np.fft.ifft(1j * vertical_frequencies * coefficients) * vertical_grid
        profile_values[absolute_shift] = (
            np.asarray(values, dtype=np.complex128),
            np.asarray(derivative_values, dtype=np.complex128),
        )
    output_y_frequencies = np.arange(
        -maximum_output_y_frequency,
        maximum_output_y_frequency + 1,
        dtype=np.int64,
    )
    output_index = {int(value): index for index, value in enumerate(output_y_frequencies)}
    output_values = np.zeros(
        (output_y_frequencies.size, vertical_grid, column_count),
        dtype=np.complex128,
    )
    diffusion_coefficients = np.zeros_like(output_values)
    for input_y, coefficients in input_by_y.items():
        values = np.fft.ifft(coefficients, axis=0) * vertical_grid
        derivative_values = (
            np.fft.ifft(1j * vertical_frequencies[:, None] * coefficients, axis=0) * vertical_grid
        )
        for planar_shift in PLANAR_SHIFTS:
            output_y = input_y + planar_shift
            if abs(output_y) > maximum_output_y_frequency:
                continue
            profile_value, profile_derivative = profile_values[abs(planar_shift)]
            transport = profile_value[:, None] * derivative_values
            transport -= (input_y / planar_shift) * profile_derivative[:, None] * values
            output_values[output_index[output_y], :, :] -= transport
        diffusion_coefficients[output_index[input_y], :, :] += (
            configuration.beta
            * (
                input_y**2
                + vertical_frequencies.astype(np.float64) ** 2
                - configuration.spectral_value
            )[:, None]
            * coefficients
        )
    output_coefficients = np.asarray(
        np.fft.fft(output_values, axis=1) / vertical_grid + diffusion_coefficients,
        dtype=np.complex128,
    )
    return ResolvedAction(
        output_y_frequencies=output_y_frequencies,
        vertical_frequencies=vertical_frequencies,
        coefficients=output_coefficients,
    )


def _reflection_relative_defect(
    modes: tuple[PlanarMode, ...],
    vector: ComplexVector,
    parity: ReflectionParity,
) -> float:
    mode_index: ModeIndex = {mode: index for index, mode in enumerate(modes)}
    reflected = np.array([vector[mode_index[(-mode[0], mode[1])]] for mode in modes])
    sign = 1.0 if parity == "even_y" else -1.0
    denominator = max(float(np.linalg.norm(vector)), np.finfo(float).tiny)
    return float(np.linalg.norm(reflected - sign * vector) / denominator)


def _operator_reflection_defect(modes: tuple[PlanarMode, ...], matrix: ComplexMatrix) -> float:
    mode_index: ModeIndex = {mode: index for index, mode in enumerate(modes)}
    reflected_indices = np.array(
        [mode_index[(-mode[0], mode[1])] for mode in modes],
        dtype=np.int64,
    )
    denominator = max(float(np.linalg.norm(matrix, ord="fro")), np.finfo(float).tiny)
    return float(
        np.linalg.norm(matrix[np.ix_(reflected_indices, reflected_indices)] - matrix, ord="fro")
        / denominator
    )


def _full_graph_columns(
    modes: tuple[PlanarMode, ...],
    even: _ParityComputation,
    odd: _ParityComputation,
) -> ComplexMatrix:
    mode_index: ModeIndex = {mode: index for index, mode in enumerate(modes)}
    graph = np.zeros((len(modes), len(b233.LOW_MODES)), dtype=np.complex128)
    for column, low_mode in enumerate(b233.LOW_MODES):
        low_full = np.zeros(len(modes), dtype=np.complex128)
        low_full[mode_index[low_mode]] = 1.0
        high_full = np.zeros(len(modes), dtype=np.complex128)
        for computation in (even, odd):
            basis = computation.basis
            block_low = (
                basis.primary_weights * low_full[basis.primary_indices]
                + basis.reflected_weights * low_full[basis.reflected_indices]
            )
            low_coordinates = block_low[computation.low_indices]
            high_coordinates = -(computation.response @ low_coordinates)
            block_high = np.zeros(len(basis.labels), dtype=np.complex128)
            block_high[computation.high_indices] = high_coordinates
            high_full += lift_reflection_vector(basis, block_high)
        graph[:, column] = low_full + high_full
    return graph


def _coefficient_record(mode: PlanarMode, value: complex) -> FourierCoefficient:
    return FourierCoefficient(
        y_frequency=mode[0],
        z_frequency=mode[1],
        real=float(value.real),
        imaginary=float(value.imag),
    )


def _candidate_record(
    modes: tuple[PlanarMode, ...],
    low_vector: ComplexVector,
    high_vector: ComplexVector,
    pivot_mode: PlanarMode,
    pivot_defect: float,
) -> CandidateVector:
    mode_index: ModeIndex = {mode: index for index, mode in enumerate(modes)}
    low_set = set(b233.LOW_MODES)
    low_norm_squared = float(np.linalg.norm(low_vector) ** 2)
    high_norm_squared = float(np.linalg.norm(high_vector) ** 2)
    return CandidateVector(
        phase_pivot_mode=_coefficient_record(pivot_mode, low_vector[mode_index[pivot_mode]]),
        low_coefficients=tuple(
            _coefficient_record(mode, low_vector[mode_index[mode]]) for mode in b233.LOW_MODES
        ),
        high_coefficients=tuple(
            _coefficient_record(mode, high_vector[index])
            for index, mode in enumerate(modes)
            if mode not in low_set
        ),
        low_norm_squared=low_norm_squared,
        high_norm_squared=high_norm_squared,
        total_norm=sqrt(low_norm_squared + high_norm_squared),
        phase_pivot_imaginary_defect=pivot_defect,
    )


def _action_mode_values(
    action: ResolvedAction,
    modes: tuple[PlanarMode, ...],
    column: int,
) -> ComplexVector:
    y_index = {int(value): index for index, value in enumerate(action.output_y_frequencies)}
    return np.array(
        [
            action.coefficients[
                y_index[mode[0]], mode[1] % len(action.vertical_frequencies), column
            ]
            for mode in modes
        ],
        dtype=np.complex128,
    )


def _residual_diagnostics(
    configuration: ResidualKernelConfiguration,
    profile_coefficients: ProfileCoefficientMap,
    modes: tuple[PlanarMode, ...],
    matrix: ComplexMatrix,
    low_vector: ComplexVector,
    high_vector: ComplexVector,
    selected_singular_value: float,
    graph_columns: ComplexMatrix,
    cutoff: b234.CutoffSpec,
) -> ResidualDiagnostics:
    candidate = low_vector + high_vector
    candidate_norm = float(np.linalg.norm(candidate))
    candidate_columns = np.asarray(candidate[:, None], dtype=np.complex128)
    maximum_output_y = cutoff.maximum_y_frequency + configuration.horizontal_padding
    candidate_action = apply_fft_resolved_adjoint(
        configuration,
        profile_coefficients,
        modes,
        candidate_columns,
        maximum_output_y,
    )
    graph_action = apply_fft_resolved_adjoint(
        configuration,
        profile_coefficients,
        modes,
        graph_columns,
        maximum_output_y,
    )
    mode_index: ModeIndex = {mode: index for index, mode in enumerate(modes)}
    low_columns = np.zeros((len(modes), len(b233.LOW_MODES)), dtype=np.complex128)
    for column, mode in enumerate(b233.LOW_MODES):
        low_columns[mode_index[mode], column] = 1.0
    low_action = apply_fft_resolved_adjoint(
        configuration,
        profile_coefficients,
        modes,
        low_columns,
        maximum_output_y,
    )
    output_y = candidate_action.output_y_frequencies[:, None]
    output_z = candidate_action.vertical_frequencies[None, :]
    nonzero = (output_y != 0) | (output_z != 0)
    interior = (
        (np.abs(output_y) <= cutoff.maximum_y_frequency)
        & (np.abs(output_z) <= cutoff.maximum_z_frequency)
        & nonzero
    )
    horizontal_exterior = (np.abs(output_y) > cutoff.maximum_y_frequency) & nonzero
    vertical_exterior = (
        (np.abs(output_y) <= cutoff.maximum_y_frequency)
        & (np.abs(output_z) > cutoff.maximum_z_frequency)
        & nonzero
    )
    exterior = horizontal_exterior | vertical_exterior
    candidate_coefficients = candidate_action.coefficients[:, :, 0]

    def normalized_norm(mask: BooleanMatrix) -> float:
        return float(np.linalg.norm(candidate_coefficients[mask]) / candidate_norm)

    interior_residual = normalized_norm(interior)
    horizontal_residual = normalized_norm(horizontal_exterior)
    vertical_residual = normalized_norm(vertical_exterior)
    exterior_residual = normalized_norm(exterior)
    total_residual = float(np.linalg.norm(candidate_coefficients[nonzero]) / candidate_norm)
    finite_action = matrix @ candidate
    padded_interior = _action_mode_values(candidate_action, modes, 0)
    finite_denominator = max(float(np.linalg.norm(finite_action)), np.finfo(float).tiny)
    action_defect = float(np.linalg.norm(padded_interior - finite_action) / finite_denominator)
    predicted_interior = selected_singular_value / candidate_norm
    feshbach_defect = abs(interior_residual - predicted_interior) / max(
        predicted_interior,
        np.finfo(float).tiny,
    )
    pythagorean_defect = abs(total_residual**2 - interior_residual**2 - exterior_residual**2) / max(
        total_residual**2, np.finfo(float).tiny
    )
    shell_rows = tuple(
        OutgoingShellResidual(
            shell_distance=distance,
            normalized_residual=normalized_norm(
                (np.abs(output_y) == cutoff.maximum_y_frequency + distance) & nonzero
            ),
        )
        for distance in range(1, configuration.horizontal_padding + 1)
    )
    edge = (
        np.abs(output_z) >= configuration.vertical_grid // 2 - configuration.nyquist_edge_width
    ) & exterior
    exterior_energy = float(np.linalg.norm(candidate_coefficients[exterior]) ** 2)
    edge_fraction = float(
        np.linalg.norm(candidate_coefficients[edge]) ** 2
        / max(exterior_energy, np.finfo(float).tiny)
    )
    graph_exterior = graph_action.coefficients[exterior, :]
    graph_singular_values = np.linalg.svd(graph_exterior, compute_uv=False)
    graph_operator_norm = float(graph_singular_values[0])
    cross_mask = nonzero.copy()
    output_y_index = {
        int(value): index for index, value in enumerate(low_action.output_y_frequencies)
    }
    for mode in b233.LOW_MODES:
        cross_mask[output_y_index[mode[0]], mode[1] % configuration.vertical_grid] = False
    cross_singular_values = np.linalg.svd(
        low_action.coefficients[cross_mask, :],
        compute_uv=False,
    )
    cross_operator_norm = float(cross_singular_values[0])
    defect_proxy = float(
        cross_operator_norm * graph_operator_norm / (configuration.beta * b233.HIGH_GAP)
    )
    defect_ratio = defect_proxy / max(selected_singular_value, np.finfo(float).tiny)
    mean_y_index = int(np.flatnonzero(candidate_action.output_y_frequencies == 0)[0])
    mean_mode_leakage = float(abs(candidate_action.coefficients[mean_y_index, 0, 0]))
    return ResidualDiagnostics(
        norm_convention=NORM_CONVENTION,
        fft_vertical_grid=configuration.vertical_grid,
        exact_horizontal_padding=configuration.horizontal_padding,
        finite_interior_normalized_residual=interior_residual,
        fft_resolved_exterior_normalized_residual=exterior_residual,
        fft_resolved_total_normalized_residual=total_residual,
        horizontal_exterior_normalized_residual=horizontal_residual,
        vertical_exterior_normalized_residual=vertical_residual,
        outgoing_y_shells=(shell_rows[0], shell_rows[1], shell_rows[2]),
        nyquist_edge_exterior_energy_fraction=edge_fraction,
        finite_to_fft_action_relative_defect=action_defect,
        feshbach_residual_identity_relative_defect=feshbach_defect,
        residual_pythagorean_relative_defect=pythagorean_defect,
        graph_exterior_operator_norm=graph_operator_norm,
        fft_resolved_cross_operator_norm=cross_operator_norm,
        fft_resolved_b233_defect_proxy=defect_proxy,
        defect_proxy_to_singular_value_ratio=defect_ratio,
        mean_mode_leakage_norm=mean_mode_leakage,
    )


def _cutoff_result(
    configuration: ResidualKernelConfiguration,
    profile_coefficients: ProfileCoefficientMap,
    compression: MatrixCompression,
    cutoff: b234.CutoffSpec,
) -> CutoffResult:
    modes = compression.modes
    matrix = compression.matrix
    even = _parity_computation(modes, matrix, "even_y")
    odd = _parity_computation(modes, matrix, "odd_y")
    selected = even if even.singular_values[-1] <= odd.singular_values[-1] else odd
    low_vector, high_vector, pivot_mode, pivot_defect = canonicalize_candidate_phase(
        modes,
        selected.full_low_vector,
        selected.full_high_vector,
    )
    even_basis = even.basis
    odd_basis = odd.basis
    cross_block = compress_reflection_block(matrix, even_basis, odd_basis)
    matrix_norm = max(float(np.linalg.norm(matrix, ord="fro")), np.finfo(float).tiny)
    singular_value = float(selected.singular_values[-1])
    gap_ratio = float(selected.singular_values[-2] / max(singular_value, np.finfo(float).tiny))
    graph_columns = _full_graph_columns(modes, even, odd)
    residual = _residual_diagnostics(
        configuration,
        profile_coefficients,
        modes,
        matrix,
        low_vector,
        high_vector,
        singular_value,
        graph_columns,
        cutoff,
    )
    values = (
        even.solve_relative_residual,
        odd.solve_relative_residual,
        singular_value,
        gap_ratio,
        residual.fft_resolved_total_normalized_residual,
        residual.graph_exterior_operator_norm,
    )
    if not all(isfinite(value) for value in values):
        raise ArithmeticError("the B235 cutoff diagnostics contain a non-finite value")
    return CutoffResult(
        maximum_y_frequency=cutoff.maximum_y_frequency,
        maximum_z_frequency=cutoff.maximum_z_frequency,
        matrix_dimension=len(modes),
        high_dimension=len(modes) - len(b233.LOW_MODES),
        membership=SweepMembership(
            fixed_nz=cutoff.maximum_z_frequency == FIXED_NZ,
            fixed_ny=cutoff.maximum_y_frequency == FIXED_NY,
        ),
        high_block_solve_relative_residual=max(
            even.solve_relative_residual,
            odd.solve_relative_residual,
        ),
        reflection=ReflectionDiagnostics(
            operator_commutator_relative_defect=_operator_reflection_defect(modes, matrix),
            cross_block_relative_defect=float(np.linalg.norm(cross_block, ord="fro") / matrix_norm),
            even_singular_values_descending=tuple(float(value) for value in even.singular_values),
            odd_singular_values_descending=tuple(float(value) for value in odd.singular_values),
            selected_parity=selected.parity,
            selected_smallest_singular_value=singular_value,
            selected_second_to_first_gap_ratio=gap_ratio,
            low_vector_reflection_relative_defect=_reflection_relative_defect(
                modes,
                low_vector,
                selected.parity,
            ),
            high_vector_reflection_relative_defect=_reflection_relative_defect(
                modes,
                high_vector,
                selected.parity,
            ),
        ),
        candidate=_candidate_record(
            modes,
            low_vector,
            high_vector,
            pivot_mode,
            pivot_defect,
        ),
        residual=residual,
    )


def run_b235_separated_near_null_residual(
    configuration: B235Configuration,
) -> B235SeparatedNearNullResidualReport:
    profile_configuration = _profile_configuration()
    profile = b234._profile_samples(profile_configuration, configuration.vertical_grid)
    maximum_cutoff = b234.CutoffSpec(
        maximum_y_frequency=MAXIMUM_CUTOFF[0],
        maximum_z_frequency=MAXIMUM_CUTOFF[1],
    )
    maximum_assembly = b234._assemble_adjoint_matrix(
        profile_configuration,
        profile,
        maximum_cutoff,
    )
    rows: list[CutoffResult] = []
    for maximum_y, maximum_z in canonical_cutoffs():
        cutoff = b234.CutoffSpec(
            maximum_y_frequency=maximum_y,
            maximum_z_frequency=maximum_z,
        )
        compression = slice_principal_compression(
            maximum_assembly.modes,
            maximum_assembly.matrix,
            cutoff,
        )
        rows.append(
            _cutoff_result(
                configuration,
                profile.coefficients,
                compression,
                cutoff,
            )
        )
    payload = B235Payload(
        configuration=configuration,
        phase=b234.phase_diagnostics(profile_configuration),
        cutoffs=tuple(rows),
        truth=TruthBoundary(
            explicit_periodic_heat_kernel_profile_used=True,
            fixed_nz_and_fixed_ny_sweeps_used=True,
            exact_y_reflection_blocks_used=True,
            fft_resolved_padded_residual_computed=True,
            binary64_used=True,
            exact_b218_compact_layer_used=False,
            b227_compact_layer_theorem_applied=False,
            outward_interval_arithmetic_used=False,
            infinite_fourier_tail_bound_certified=False,
            full_infinite_residual_certified=False,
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
    return B235SeparatedNearNullResidualReport(
        schema_version="b235-separated-near-null-residual-v1",
        verdict=VERDICT,
        payload=payload,
        payload_sha256=digest,
    )


def run_canonical_b235_separated_near_null_residual() -> B235SeparatedNearNullResidualReport:
    return run_b235_separated_near_null_residual(canonical_configuration())


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run the binary64 B235 separated-cutoff near-null residual scout."
    )
    parser.add_argument("output", type=Path)
    arguments = parser.parse_args()
    report = run_canonical_b235_separated_near_null_residual()
    arguments.output.parent.mkdir(parents=True, exist_ok=True)
    arguments.output.write_text(report.model_dump_json(indent=2) + "\n", encoding="utf-8")
    LOGGER.info("wrote B235 scout=%s digest=%s", arguments.output, report.payload_sha256)


if __name__ == "__main__":
    main()
