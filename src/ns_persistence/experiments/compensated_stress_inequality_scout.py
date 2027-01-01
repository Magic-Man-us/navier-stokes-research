from __future__ import annotations

import argparse
import math
from concurrent.futures import ThreadPoolExecutor
from itertools import pairwise
from pathlib import Path
from typing import Annotated, Literal, Self

import numpy as np
import numpy.typing as npt
from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

type ComplexArray = npt.NDArray[np.complex128]
type RealArray = npt.NDArray[np.float64]
type IntegerArray = npt.NDArray[np.int64]
type CommandArguments = tuple[str, ...]

PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
NonnegativeInteger = Annotated[int, Strict(), Field(ge=0)]
FiniteScalar = Annotated[float, Strict(), Field(allow_inf_nan=False)]
PositiveScalar = Annotated[float, Strict(), Field(gt=0.0, allow_inf_nan=False)]
NonnegativeScalar = Annotated[float, Strict(), Field(ge=0.0, allow_inf_nan=False)]
UnitIntervalScalar = Annotated[float, Strict(), Field(ge=0.0, le=1.0, allow_inf_nan=False)]
type SobolevIndex = Literal[1, 2]
type ScalingModelName = Literal["bounded_limit", "logarithmic", "power"]

DEFAULT_XI_VALUES: tuple[int, ...] = (1, 2, 4)
DEFAULT_ETA_VALUES: tuple[int, ...] = (0, 1, 2, 4, 8, 16, 32)
DEFAULT_VERTICAL_CUTOFFS: tuple[int, ...] = (8, 16, 32, 64, 128)
DEFAULT_LOGARITHMIC_SCALE_SAMPLES = 33
DEFAULT_REFINEMENT_STEPS = 12
DEFAULT_RANDOM_SAMPLES = 16
DEFAULT_SEED = 212_000
DEFAULT_WORKERS = 16
MAXIMUM_PILOT_VERTICAL_CUTOFF = 128
MAXIMUM_TARGETED_VERTICAL_CUTOFF = 512
MAXIMUM_BLOCK_RUNS = 120
MATRIX_AUDIT_TOLERANCE = 2.0e-12
RATIO_RECONSTRUCTION_TOLERANCE = 2.0e-10
GROWTH_SIGNAL_FACTOR = 1.5
TAIL_GROWTH_SIGNAL_FACTOR = 1.01
DEFAULT_PHYSICAL_GRID_OVERSAMPLING = 16
LOCALIZATION_RADIUS = math.pi / 24.0
BOUNDED_FIT_EXPONENT_MINIMUM = 0.01
BOUNDED_FIT_EXPONENT_MAXIMUM = 3.0
BOUNDED_FIT_EXPONENT_SAMPLES = 2_991

SHEAR_COEFFICIENTS: tuple[tuple[int, float], ...] = (
    (-2, 0.5),
    (-1, 0.5),
    (1, 0.5),
    (2, 0.5),
)
DEFECT_COEFFICIENTS: tuple[tuple[int, float], ...] = (
    (-2, 0.75),
    (-1, -0.75),
    (1, -0.75),
    (2, 0.75),
)


class _B212Model(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True, validate_default=True)


class B212PilotConfig(_B212Model):
    xi_values: tuple[PositiveInteger, ...] = DEFAULT_XI_VALUES
    eta_values: tuple[NonnegativeInteger, ...] = DEFAULT_ETA_VALUES
    vertical_cutoffs: tuple[PositiveInteger, ...] = DEFAULT_VERTICAL_CUTOFFS
    logarithmic_scale_samples: Annotated[int, Strict(), Field(ge=9, le=129)] = (
        DEFAULT_LOGARITHMIC_SCALE_SAMPLES
    )
    refinement_steps: Annotated[int, Strict(), Field(ge=1, le=64)] = DEFAULT_REFINEMENT_STEPS
    random_samples: Annotated[int, Strict(), Field(ge=1, le=256)] = DEFAULT_RANDOM_SAMPLES
    seed: NonnegativeInteger = DEFAULT_SEED
    workers: Annotated[int, Strict(), Field(ge=1, le=32)] = DEFAULT_WORKERS
    output_sobolev_index: SobolevIndex = 1

    @model_validator(mode="after")
    def bounded_ordered_schedule(self) -> Self:
        schedules = (self.xi_values, self.eta_values, self.vertical_cutoffs)
        if not self.xi_values or not self.eta_values or len(self.vertical_cutoffs) < 2:
            raise ValueError("B212 pilot schedules require horizontal values and two cutoffs")
        if any(tuple(sorted(set(schedule))) != schedule for schedule in schedules):
            raise ValueError("B212 schedules must be strictly increasing")
        if self.logarithmic_scale_samples % 2 == 0:
            raise ValueError("B212 logarithmic scale sample count must be odd")
        block_runs = len(self.xi_values) * len(self.eta_values) * len(self.vertical_cutoffs)
        if (
            max(self.vertical_cutoffs) > MAXIMUM_PILOT_VERTICAL_CUTOFF
            or block_runs > MAXIMUM_BLOCK_RUNS
        ):
            raise ValueError("B212 work budget exceeded")
        return self


class B212BlockRequest(_B212Model):
    xi: PositiveInteger
    eta: NonnegativeInteger
    vertical_cutoff: PositiveInteger
    logarithmic_scale_samples: Annotated[int, Strict(), Field(ge=9, le=129)]
    refinement_steps: Annotated[int, Strict(), Field(ge=1, le=64)]
    random_samples: Annotated[int, Strict(), Field(ge=1, le=256)]
    seed: NonnegativeInteger
    output_sobolev_index: SobolevIndex = 1

    @model_validator(mode="after")
    def bounded_request(self) -> Self:
        if self.logarithmic_scale_samples % 2 == 0:
            raise ValueError("B212 logarithmic scale sample count must be odd")
        if self.vertical_cutoff > MAXIMUM_TARGETED_VERTICAL_CUTOFF:
            raise ValueError("B212 block exceeds the vertical work budget")
        return self


class BlockMatrices(BaseModel):
    model_config = ConfigDict(
        arbitrary_types_allowed=True,
        extra="forbid",
        frozen=True,
        strict=True,
    )

    input_vertical_modes: IntegerArray
    output_vertical_modes: IntegerArray
    input_bases: RealArray
    output_bases: RealArray
    operator: ComplexArray
    reynolds: ComplexArray
    gram: ComplexArray
    maximum_divergence_error: float
    reynolds_hermitian_error: float
    gram_hermitian_error: float
    output_sobolev_index: SobolevIndex


class B212BlockObservation(_B212Model):
    xi: PositiveInteger
    eta: NonnegativeInteger
    kappa: PositiveScalar
    vertical_cutoff: PositiveInteger
    input_dimension: PositiveInteger
    output_dimension: PositiveInteger
    output_sobolev_index: SobolevIndex
    numerical_rank: NonnegativeInteger
    numerical_kernel_dimension: NonnegativeInteger
    minimum_gram_eigenvalue: PositiveScalar
    maximum_gram_eigenvalue: PositiveScalar
    maximizing_scale: PositiveScalar
    generalized_scale_lower_ratio: PositiveScalar
    optimized_lower_ratio: PositiveScalar
    operator_upper_ratio: PositiveScalar
    direct_ratio: PositiveScalar
    random_lower_ratio: NonnegativeScalar
    witness_stress: FiniteScalar
    witness_l2_norm: PositiveScalar
    witness_output_hs_norm: PositiveScalar
    maximum_divergence_error: NonnegativeScalar
    reynolds_hermitian_error: NonnegativeScalar
    gram_hermitian_error: NonnegativeScalar
    maximum_operator_recomputation_error: NonnegativeScalar
    maximum_stress_recomputation_error: NonnegativeScalar

    @model_validator(mode="after")
    def reconstructs_block_observation(self) -> Self:
        expected_input = 2 * (2 * self.vertical_cutoff + 1)
        if self.input_dimension != expected_input or self.output_dimension != expected_input + 8:
            raise ValueError("B212 block dimensions drifted")
        if self.numerical_rank + self.numerical_kernel_dimension != self.input_dimension:
            raise ValueError("B212 numerical rank ledger drifted")
        direct_ratio = abs(self.witness_stress) / (
            self.witness_l2_norm * self.witness_output_hs_norm
        )
        if not math.isclose(
            self.direct_ratio,
            direct_ratio,
            rel_tol=RATIO_RECONSTRUCTION_TOLERANCE,
            abs_tol=2.0e-12,
        ):
            raise ValueError("B212 direct ratio drifted")
        if not math.isclose(
            self.optimized_lower_ratio,
            self.direct_ratio,
            rel_tol=RATIO_RECONSTRUCTION_TOLERANCE,
            abs_tol=2.0e-12,
        ):
            raise ValueError("B212 optimized ratio drifted")
        if self.generalized_scale_lower_ratio > self.optimized_lower_ratio * (
            1.0 + RATIO_RECONSTRUCTION_TOLERANCE
        ):
            raise ValueError("B212 generalized-scale lower bound exceeds its witness")
        if self.operator_upper_ratio < self.optimized_lower_ratio * (
            1.0 - RATIO_RECONSTRUCTION_TOLERANCE
        ):
            raise ValueError("B212 operator upper bound fell below its witness")
        if self.random_lower_ratio > self.optimized_lower_ratio * (
            1.0 + RATIO_RECONSTRUCTION_TOLERANCE
        ):
            raise ValueError("B212 random witness exceeded the retained optimizer")
        errors = (
            self.maximum_divergence_error,
            self.reynolds_hermitian_error,
            self.gram_hermitian_error,
            self.maximum_operator_recomputation_error,
            self.maximum_stress_recomputation_error,
        )
        if max(errors) > MATRIX_AUDIT_TOLERANCE:
            raise ValueError("B212 matrix/direct audit tolerance failed")
        return self


class B212WitnessLocalization(_B212Model):
    physical_grid_points: PositiveInteger
    localization_radius: PositiveScalar
    physical_stress: FiniteScalar
    physical_stress_relative_error: NonnegativeScalar
    physical_l2_parseval_error: NonnegativeScalar
    physical_output_hs_parseval_error: NonnegativeScalar
    toroidal_l2_fraction: UnitIntervalScalar
    poloidal_l2_fraction: UnitIntervalScalar
    simple_zero_input_energy_fraction: UnitIntervalScalar
    simple_zero_vertical_derivative_energy_fraction: UnitIntervalScalar
    double_zero_input_energy_fraction: UnitIntervalScalar
    double_zero_output_hs_fraction: UnitIntervalScalar
    peak_vertical_derivative_distance_to_simple_zero: NonnegativeScalar
    peak_output_hs_distance_to_nearest_zero: NonnegativeScalar
    spectral_l2_fraction_above_half_cutoff: UnitIntervalScalar

    @model_validator(mode="after")
    def reconstructs_polarization_ledger(self) -> Self:
        if not math.isclose(
            self.toroidal_l2_fraction + self.poloidal_l2_fraction,
            1.0,
            rel_tol=2.0e-12,
            abs_tol=2.0e-12,
        ):
            raise ValueError("B212 polarization fractions drifted")
        replay_errors = (
            self.physical_stress_relative_error,
            self.physical_l2_parseval_error,
            self.physical_output_hs_parseval_error,
        )
        if max(replay_errors) > MATRIX_AUDIT_TOLERANCE:
            raise ValueError("B212 physical replay tolerance failed")
        return self


class B212TargetedObservation(_B212Model):
    block: B212BlockObservation
    localization: B212WitnessLocalization


class B212BoundedLimitFit(_B212Model):
    fitted_limit: PositiveScalar
    amplitude: PositiveScalar
    decay_exponent: PositiveScalar
    residual_sum_squares: NonnegativeScalar
    leave_last_out_prediction: PositiveScalar
    leave_last_out_relative_error: NonnegativeScalar


class B212LogarithmicFit(_B212Model):
    intercept: FiniteScalar
    slope: FiniteScalar
    residual_sum_squares: NonnegativeScalar
    leave_last_out_prediction: PositiveScalar
    leave_last_out_relative_error: NonnegativeScalar


class B212PowerFit(_B212Model):
    amplitude: PositiveScalar
    exponent: FiniteScalar
    residual_sum_squares: NonnegativeScalar
    leave_last_out_prediction: PositiveScalar
    leave_last_out_relative_error: NonnegativeScalar


class B212ScalingComparison(_B212Model):
    vertical_cutoffs: tuple[PositiveInteger, ...]
    lower_ratios: tuple[PositiveScalar, ...]
    bounded_limit: B212BoundedLimitFit
    logarithmic: B212LogarithmicFit
    power: B212PowerFit
    smallest_full_sample_residual: Literal["bounded_limit", "logarithmic", "power"]
    smallest_leave_last_out_error: Literal["bounded_limit", "logarithmic", "power"]
    finite_model_comparison_decides_asymptotics: Literal[False]


class B212TargetedConfig(_B212Model):
    requests: tuple[B212BlockRequest, ...]
    physical_grid_oversampling: Annotated[int, Strict(), Field(ge=8, le=64)] = (
        DEFAULT_PHYSICAL_GRID_OVERSAMPLING
    )

    @model_validator(mode="after")
    def one_ordered_horizontal_ladder(self) -> Self:
        if not self.requests:
            raise ValueError("B212 targeted request schedule is empty")
        block_keys = {
            (request.xi, request.eta, request.output_sobolev_index) for request in self.requests
        }
        cutoffs = tuple(request.vertical_cutoff for request in self.requests)
        if len(block_keys) != 1 or tuple(sorted(set(cutoffs))) != cutoffs:
            raise ValueError("B212 targeted requests must form one strictly increasing ladder")
        if block_keys not in ({(1, 0, 1)}, {(1, 0, 2)}):
            raise ValueError("B212 targeted ladders are reserved for the (1,0) block")
        return self


class B212DirectSumLedger(_B212Model):
    decomposition: Literal[
        "horizontal_average_pairs_only_opposite_horizontal_blocks_so_R_and_G_are_direct_sums"
    ]
    cauchy_step: Literal["sum_j_sqrt(a_j*b_j)<=sqrt(sum_j_a_j)*sqrt(sum_j_b_j)"]
    finite_sum_constant_is_maximum_block_constant: Literal[True]
    maximum_scanned_block_lower_ratio: PositiveScalar


class B212ScanSummary(_B212Model):
    maximum_observed_lower_ratio: PositiveScalar
    maximizing_xi: PositiveInteger
    maximizing_eta: NonnegativeInteger
    maximizing_vertical_cutoff: PositiveInteger
    maximum_operator_upper_ratio: PositiveScalar
    growth_signal_factor: PositiveScalar
    ladders_with_declared_growth_signal: NonnegativeInteger
    result: Literal["bounded_grid_no_growth_signal", "bounded_grid_growth_signal"]
    maximum_final_step_growth_factor: PositiveScalar
    tail_growth_signal_factor: PositiveScalar
    ladders_with_tail_growth_signal: NonnegativeInteger
    tail_result: Literal["bounded_grid_no_tail_growth_signal", "bounded_grid_tail_growth_signal"]


class B212TruthBoundary(_B212Model):
    numerical_reconnaissance_only: Literal[True]
    finite_fourier_grid_only: Literal[True]
    generalized_scale_search_is_not_interval_certified: Literal[True]
    xi_zero_kernel_treated: Literal[False]
    uniform_compensated_stress_inequality_proved: Literal[False]
    infinite_frequency_bound_proved: Literal[False]
    smooth_flat_branch_excluded: Literal[False]
    continuation_proved: Literal[False]
    global_regularity_proved: Literal[False]
    clay_problem_solved: Literal[False]


class B212PilotReport(_B212Model):
    schema_version: Literal["b212-compensated-stress-inequality-scout-v2"]
    config: B212PilotConfig
    formulation: Literal[
        "C_N_s=sup_h_abs(h*R*h)/sqrt((h*h)*(h*G_s*h))=sup_t_positive_2*rho_abs(R,t*I+t^-1*G_s)"
    ]
    observations: tuple[B212BlockObservation, ...]
    direct_sum: B212DirectSumLedger
    summary: B212ScanSummary
    truth: B212TruthBoundary

    @model_validator(mode="after")
    def reconstructs_scan_summary(self) -> Self:
        expected_count = (
            len(self.config.xi_values)
            * len(self.config.eta_values)
            * len(self.config.vertical_cutoffs)
        )
        if len(self.observations) != expected_count:
            raise ValueError("B212 observation count drifted")
        expected_order = tuple(
            (xi, eta, cutoff)
            for xi in self.config.xi_values
            for eta in self.config.eta_values
            for cutoff in self.config.vertical_cutoffs
        )
        actual_order = tuple((row.xi, row.eta, row.vertical_cutoff) for row in self.observations)
        if actual_order != expected_order:
            raise ValueError("B212 observation order drifted")
        if any(
            row.output_sobolev_index != self.config.output_sobolev_index
            for row in self.observations
        ):
            raise ValueError("B212 observation Sobolev index drifted")
        best = max(self.observations, key=lambda row: row.optimized_lower_ratio)
        maximum_upper = max(row.operator_upper_ratio for row in self.observations)
        growth_count = _growth_signal_count(self.observations, self.config)
        maximum_final_growth, tail_growth_count = _tail_growth_summary(
            self.observations, self.config
        )
        result: Literal["bounded_grid_no_growth_signal", "bounded_grid_growth_signal"] = (
            "bounded_grid_growth_signal" if growth_count else "bounded_grid_no_growth_signal"
        )
        if self.summary != B212ScanSummary(
            maximum_observed_lower_ratio=best.optimized_lower_ratio,
            maximizing_xi=best.xi,
            maximizing_eta=best.eta,
            maximizing_vertical_cutoff=best.vertical_cutoff,
            maximum_operator_upper_ratio=maximum_upper,
            growth_signal_factor=GROWTH_SIGNAL_FACTOR,
            ladders_with_declared_growth_signal=growth_count,
            result=result,
            maximum_final_step_growth_factor=maximum_final_growth,
            tail_growth_signal_factor=TAIL_GROWTH_SIGNAL_FACTOR,
            ladders_with_tail_growth_signal=tail_growth_count,
            tail_result=(
                "bounded_grid_tail_growth_signal"
                if tail_growth_count
                else "bounded_grid_no_tail_growth_signal"
            ),
        ):
            raise ValueError("B212 scan summary drifted")
        if self.direct_sum.maximum_scanned_block_lower_ratio != best.optimized_lower_ratio:
            raise ValueError("B212 direct-sum conclusion drifted")
        return self


class B212TargetedReport(_B212Model):
    schema_version: Literal["b212-compensated-stress-targeted-v1"]
    config: B212TargetedConfig
    observations: tuple[B212TargetedObservation, ...]
    scaling: B212ScalingComparison | None
    interpretation: Literal[
        "finite_h1_ladder_rises_slowly_and_model_fits_do_not_decide_uniform_boundedness",
        "finite_h2_ladder_stabilizes_but_does_not_prove_uniform_boundedness",
    ]
    truth: B212TruthBoundary

    @model_validator(mode="after")
    def reconstructs_targeted_ladder(self) -> Self:
        expected_keys = tuple(
            (
                request.xi,
                request.eta,
                request.vertical_cutoff,
                request.output_sobolev_index,
            )
            for request in self.config.requests
        )
        actual_keys = tuple(
            (
                row.block.xi,
                row.block.eta,
                row.block.vertical_cutoff,
                row.block.output_sobolev_index,
            )
            for row in self.observations
        )
        if actual_keys != expected_keys:
            raise ValueError("B212 targeted observation order drifted")
        expected_interpretation = (
            "finite_h1_ladder_rises_slowly_and_model_fits_do_not_decide_uniform_boundedness"
            if self.config.requests[0].output_sobolev_index == 1
            else "finite_h2_ladder_stabilizes_but_does_not_prove_uniform_boundedness"
        )
        if self.interpretation != expected_interpretation:
            raise ValueError("B212 targeted interpretation drifted")
        expected_scaling = _scaling_comparison(self.observations)
        if self.scaling != expected_scaling:
            raise ValueError("B212 targeted scaling comparison drifted")
        return self


class B212CliArguments(_B212Model):
    output: Path | None = None
    h2_output: Path | None = None
    targeted_output: Path | None = None
    h2_targeted_output: Path | None = None
    workers: Annotated[int, Strict(), Field(ge=1, le=32)] = DEFAULT_WORKERS

    @model_validator(mode="after")
    def at_least_one_output(self) -> Self:
        if (
            self.output is None
            and self.h2_output is None
            and self.targeted_output is None
            and self.h2_targeted_output is None
        ):
            raise ValueError("B212 requires at least one output path")
        return self


class _ScaleWitness(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True, frozen=True)

    scale: float
    generalized_ratio: float
    direct_ratio: float
    vector: ComplexArray


def _basis(xi: int, eta: int, vertical_mode: int) -> RealArray:
    kappa = math.hypot(xi, eta)
    wave_number = math.sqrt(kappa**2 + vertical_mode**2)
    return np.asarray(
        (
            (-eta / kappa, -vertical_mode * xi / (kappa * wave_number)),
            (xi / kappa, -vertical_mode * eta / (kappa * wave_number)),
            (0.0, kappa / wave_number),
        ),
        dtype=np.float64,
    )


def _project(vector: ComplexArray, wave_vector: RealArray) -> ComplexArray:
    projected: ComplexArray = np.asarray(
        vector - wave_vector * (np.dot(wave_vector, vector) / np.dot(wave_vector, wave_vector)),
        dtype=np.complex128,
    )
    return projected


def _relative_error(left: ComplexArray, right: ComplexArray) -> float:
    denominator = max(float(np.max(np.abs(left))), float(np.max(np.abs(right))), 1.0e-300)
    return float(np.max(np.abs(left - right))) / denominator


def _defect_derivative_coefficient(vertical_difference: int) -> complex:
    for mode, coefficient in DEFECT_COEFFICIENTS:
        if mode == vertical_difference:
            return 1j * mode * coefficient
    return 0.0j


def build_block_matrices(
    xi: PositiveInteger,
    eta: NonnegativeInteger,
    vertical_cutoff: PositiveInteger,
    output_sobolev_index: SobolevIndex = 1,
) -> BlockMatrices:
    input_modes = np.arange(-vertical_cutoff, vertical_cutoff + 1, dtype=np.int64)
    output_modes = np.arange(-vertical_cutoff - 2, vertical_cutoff + 3, dtype=np.int64)
    input_bases = np.stack(tuple(_basis(xi, eta, int(mode)) for mode in input_modes))
    output_bases = np.stack(tuple(_basis(xi, eta, int(mode)) for mode in output_modes))
    input_dimension = 2 * input_modes.size
    output_dimension = 2 * output_modes.size
    operator = np.zeros((output_dimension, input_dimension), dtype=np.complex128)
    output_start = int(output_modes[0])
    for input_index, vertical_mode in enumerate(input_modes):
        for polarization in range(2):
            coefficient = input_bases[input_index, :, polarization]
            for shift, shear_coefficient in SHEAR_COEFFICIENTS:
                output_mode = int(vertical_mode) + shift
                output_index = output_mode - output_start
                force = 1j * xi * shear_coefficient * coefficient.astype(np.complex128)
                force[0] += 1j * shift * shear_coefficient * coefficient[2]
                wave_vector = np.asarray((xi, eta, output_mode), dtype=np.float64)
                projected = -_project(force, wave_vector)
                output_slice = slice(2 * output_index, 2 * output_index + 2)
                input_column = 2 * input_index + polarization
                operator[output_slice, input_column] = output_bases[output_index].T @ projected

    stress_product = np.zeros((input_dimension, input_dimension), dtype=np.complex128)
    for left_index, left_mode in enumerate(input_modes):
        for right_index, right_mode in enumerate(input_modes):
            derivative_coefficient = _defect_derivative_coefficient(
                int(left_mode) - int(right_mode)
            )
            if derivative_coefficient == 0.0j:
                continue
            for left_polarization in range(2):
                for right_polarization in range(2):
                    stress_product[
                        2 * left_index + left_polarization,
                        2 * right_index + right_polarization,
                    ] = (
                        input_bases[left_index, 0, left_polarization]
                        * derivative_coefficient
                        * input_bases[right_index, 2, right_polarization]
                    )
    reynolds = 0.5 * (stress_product + stress_product.conj().T)
    output_weights = np.repeat(
        (1.0 + xi**2 + eta**2 + output_modes.astype(np.float64) ** 2) ** output_sobolev_index,
        2,
    )
    gram = operator.conj().T @ (output_weights[:, np.newaxis] * operator)
    gram = 0.5 * (gram + gram.conj().T)

    divergence_errors: list[float] = []
    for mode_index, vertical_mode in enumerate(input_modes):
        wave_vector = np.asarray((xi, eta, int(vertical_mode)), dtype=np.float64)
        divergence_errors.extend(
            abs(np.dot(wave_vector, input_bases[mode_index, :, polarization]))
            for polarization in range(2)
        )
    return BlockMatrices(
        input_vertical_modes=input_modes,
        output_vertical_modes=output_modes,
        input_bases=input_bases,
        output_bases=output_bases,
        operator=operator,
        reynolds=reynolds,
        gram=gram,
        maximum_divergence_error=float(max(divergence_errors, default=0.0)),
        reynolds_hermitian_error=float(np.max(np.abs(reynolds - reynolds.conj().T))),
        gram_hermitian_error=float(np.max(np.abs(gram - gram.conj().T))),
        output_sobolev_index=output_sobolev_index,
    )


def _direct_ratio(vector: ComplexArray, reynolds: ComplexArray, gram: ComplexArray) -> float:
    stress = float(np.real(np.vdot(vector, reynolds @ vector)))
    l2_squared = float(np.real(np.vdot(vector, vector)))
    h1_squared = float(np.real(np.vdot(vector, gram @ vector)))
    return abs(stress) / math.sqrt(l2_squared * h1_squared)


def _scale_witness(scale: float, reynolds: ComplexArray, gram: ComplexArray) -> _ScaleWitness:
    metric = scale * np.eye(reynolds.shape[0], dtype=np.complex128) + gram / scale
    cholesky = np.linalg.cholesky(metric)
    left_solved = np.linalg.solve(cholesky, reynolds)
    raw_transformed = np.linalg.solve(cholesky, left_solved.conj().T).conj().T
    transformed: ComplexArray = np.asarray(
        0.5 * (raw_transformed + raw_transformed.conj().T),
        dtype=np.complex128,
    )
    eigenvalues, eigenvectors = np.linalg.eigh(transformed)
    index = int(np.argmax(np.abs(eigenvalues)))
    vector = np.linalg.solve(cholesky.conj().T, eigenvectors[:, index])
    normalized_vector: ComplexArray = np.asarray(
        vector / np.linalg.norm(vector), dtype=np.complex128
    )
    return _ScaleWitness(
        scale=scale,
        generalized_ratio=2.0 * abs(float(eigenvalues[index])),
        direct_ratio=_direct_ratio(normalized_vector, reynolds, gram),
        vector=normalized_vector,
    )


def _optimized_witness(
    reynolds: ComplexArray,
    gram: ComplexArray,
    scale_samples: int,
    refinement_steps: int,
) -> _ScaleWitness:
    gram_eigenvalues = np.linalg.eigvalsh(gram)
    lower_log_scale = 0.5 * math.log(float(gram_eigenvalues[0]))
    upper_log_scale = 0.5 * math.log(float(gram_eigenvalues[-1]))
    logarithmic_scales = np.linspace(lower_log_scale, upper_log_scale, scale_samples)
    candidates = tuple(
        _scale_witness(math.exp(float(log_scale)), reynolds, gram)
        for log_scale in logarithmic_scales
    )
    best = max(candidates, key=lambda row: row.generalized_ratio)
    spacing = (upper_log_scale - lower_log_scale) / (scale_samples - 1)
    best_log_scale = math.log(best.scale)
    for _ in range(refinement_steps):
        spacing *= 0.5
        refinements = (
            _scale_witness(math.exp(best_log_scale - spacing), reynolds, gram),
            _scale_witness(math.exp(best_log_scale + spacing), reynolds, gram),
        )
        best = max((best, *refinements), key=lambda row: row.generalized_ratio)
        best_log_scale = math.log(best.scale)
    for _ in range(4):
        l2_squared = float(np.real(np.vdot(best.vector, best.vector)))
        h1_squared = float(np.real(np.vdot(best.vector, gram @ best.vector)))
        matched_scale = math.sqrt(h1_squared / l2_squared)
        matched = _scale_witness(matched_scale, reynolds, gram)
        best = max((best, matched), key=lambda row: row.generalized_ratio)
    return best


def _random_witness(
    reynolds: ComplexArray,
    gram: ComplexArray,
    random_samples: int,
    seed: int,
) -> _ScaleWitness:
    generator = np.random.default_rng(seed)
    best: _ScaleWitness | None = None
    for _ in range(random_samples):
        vector: ComplexArray = np.asarray(
            generator.standard_normal(reynolds.shape[0])
            + 1j * generator.standard_normal(reynolds.shape[0]),
            dtype=np.complex128,
        )
        vector /= np.linalg.norm(vector)
        h1_squared = float(np.real(np.vdot(vector, gram @ vector)))
        scale = math.sqrt(h1_squared)
        ratio = _direct_ratio(vector, reynolds, gram)
        candidate = _ScaleWitness(
            scale=scale,
            generalized_ratio=ratio,
            direct_ratio=ratio,
            vector=vector,
        )
        if best is None or candidate.direct_ratio > best.direct_ratio:
            best = candidate
    if best is None:
        raise RuntimeError("B212 random witness schedule was empty")
    return best


def _direct_operator_output(
    xi: int,
    eta: int,
    matrices: BlockMatrices,
    vector: ComplexArray,
) -> ComplexArray:
    output = np.zeros(matrices.operator.shape[0], dtype=np.complex128)
    output_start = int(matrices.output_vertical_modes[0])
    for input_index, vertical_mode in enumerate(matrices.input_vertical_modes):
        coefficients = vector[2 * input_index : 2 * input_index + 2]
        physical_vector = matrices.input_bases[input_index] @ coefficients
        for shift, shear_coefficient in SHEAR_COEFFICIENTS:
            output_mode = int(vertical_mode) + shift
            output_index = output_mode - output_start
            force = 1j * xi * shear_coefficient * physical_vector
            force = force.astype(np.complex128)
            force[0] += 1j * shift * shear_coefficient * physical_vector[2]
            wave_vector = np.asarray((xi, eta, output_mode), dtype=np.float64)
            projected = -_project(force, wave_vector)
            output[2 * output_index : 2 * output_index + 2] += (
                matrices.output_bases[output_index].T @ projected
            )
    return output


def _direct_stress(matrices: BlockMatrices, vector: ComplexArray) -> float:
    physical_modes = np.einsum("nij,nj->ni", matrices.input_bases, vector.reshape(-1, 2))
    stress = 0.0j
    for left_index, left_mode in enumerate(matrices.input_vertical_modes):
        for right_index, right_mode in enumerate(matrices.input_vertical_modes):
            derivative_coefficient = _defect_derivative_coefficient(
                int(left_mode) - int(right_mode)
            )
            stress += (
                derivative_coefficient
                * np.conj(physical_modes[left_index, 0])
                * physical_modes[right_index, 2]
            )
    return float(np.real(stress))


def _operator_upper_ratio(reynolds: ComplexArray, gram: ComplexArray) -> float:
    eigenvalues, eigenvectors = np.linalg.eigh(gram)
    inverse_square_root = (
        eigenvectors * np.reciprocal(np.sqrt(eigenvalues))[np.newaxis, :]
    ) @ eigenvectors.conj().T
    return float(np.linalg.svd(inverse_square_root @ reynolds, compute_uv=False)[0])


def _scan_block_with_witness(
    request: B212BlockRequest,
) -> tuple[B212BlockObservation, BlockMatrices, _ScaleWitness]:
    matrices = build_block_matrices(
        request.xi,
        request.eta,
        request.vertical_cutoff,
        request.output_sobolev_index,
    )
    gram_eigenvalues = np.linalg.eigvalsh(matrices.gram)
    numerical_rank = int(np.count_nonzero(gram_eigenvalues > 0.0))
    if numerical_rank != matrices.gram.shape[0]:
        raise RuntimeError("B212 encountered a numerical kernel in an xi-nonzero block")

    scale_witness = _optimized_witness(
        matrices.reynolds,
        matrices.gram,
        request.logarithmic_scale_samples,
        request.refinement_steps,
    )
    random_witness = _random_witness(
        matrices.reynolds,
        matrices.gram,
        request.random_samples,
        request.seed,
    )
    witness = max((scale_witness, random_witness), key=lambda row: row.direct_ratio)
    direct_output = _direct_operator_output(request.xi, request.eta, matrices, witness.vector)
    matrix_output = matrices.operator @ witness.vector
    output_weights = np.repeat(
        (
            1.0
            + request.xi**2
            + request.eta**2
            + matrices.output_vertical_modes.astype(np.float64) ** 2
        )
        ** request.output_sobolev_index,
        2,
    )
    direct_stress = _direct_stress(matrices, witness.vector)
    matrix_stress = float(np.real(np.vdot(witness.vector, matrices.reynolds @ witness.vector)))
    l2_norm = float(np.linalg.norm(witness.vector))
    output_hs_norm = math.sqrt(float(np.sum(output_weights * np.abs(direct_output) ** 2)))
    direct_ratio = abs(direct_stress) / (l2_norm * output_hs_norm)
    stress_error = abs(direct_stress - matrix_stress) / max(
        abs(direct_stress), abs(matrix_stress), 1.0e-300
    )
    observation = B212BlockObservation(
        xi=request.xi,
        eta=request.eta,
        kappa=math.hypot(request.xi, request.eta),
        vertical_cutoff=request.vertical_cutoff,
        input_dimension=matrices.operator.shape[1],
        output_dimension=matrices.operator.shape[0],
        output_sobolev_index=request.output_sobolev_index,
        numerical_rank=numerical_rank,
        numerical_kernel_dimension=matrices.gram.shape[0] - numerical_rank,
        minimum_gram_eigenvalue=float(gram_eigenvalues[0]),
        maximum_gram_eigenvalue=float(gram_eigenvalues[-1]),
        maximizing_scale=witness.scale,
        generalized_scale_lower_ratio=min(scale_witness.generalized_ratio, direct_ratio),
        optimized_lower_ratio=direct_ratio,
        operator_upper_ratio=_operator_upper_ratio(matrices.reynolds, matrices.gram),
        direct_ratio=direct_ratio,
        random_lower_ratio=random_witness.direct_ratio,
        witness_stress=direct_stress,
        witness_l2_norm=l2_norm,
        witness_output_hs_norm=output_hs_norm,
        maximum_divergence_error=matrices.maximum_divergence_error,
        reynolds_hermitian_error=matrices.reynolds_hermitian_error,
        gram_hermitian_error=matrices.gram_hermitian_error,
        maximum_operator_recomputation_error=_relative_error(direct_output, matrix_output),
        maximum_stress_recomputation_error=stress_error,
    )
    return observation, matrices, witness


def scan_block(request: B212BlockRequest) -> B212BlockObservation:
    observation, _, _ = _scan_block_with_witness(request)
    return observation


def _fourier_values(
    vertical_modes: IntegerArray,
    physical_modes: ComplexArray,
    grid_points: int,
    derivative_order: int,
) -> ComplexArray:
    spectrum = np.zeros((grid_points, 3), dtype=np.complex128)
    multipliers = (1j * vertical_modes.astype(np.float64)) ** derivative_order
    spectrum[np.mod(vertical_modes, grid_points)] = physical_modes * multipliers[:, np.newaxis]
    return np.asarray(np.fft.ifft(spectrum, axis=0) * grid_points, dtype=np.complex128)


def _periodic_distance(grid: RealArray, center: float) -> RealArray:
    return np.asarray(np.abs((grid - center + math.pi) % (2.0 * math.pi) - math.pi))


def _scalar_relative_error(left: float, right: float) -> float:
    return abs(left - right) / max(abs(left), abs(right), 1.0e-300)


def _localize_witness(
    request: B212BlockRequest,
    matrices: BlockMatrices,
    witness: _ScaleWitness,
    physical_grid_oversampling: int,
) -> B212WitnessLocalization:
    grid_points = physical_grid_oversampling * request.vertical_cutoff
    grid = np.arange(grid_points, dtype=np.float64) * (2.0 * math.pi / grid_points)
    input_coefficients = witness.vector.reshape(-1, 2)
    input_physical_modes = np.einsum("nij,nj->ni", matrices.input_bases, input_coefficients)
    input_values = _fourier_values(
        matrices.input_vertical_modes,
        input_physical_modes,
        grid_points,
        0,
    )
    input_derivative = _fourier_values(
        matrices.input_vertical_modes,
        input_physical_modes,
        grid_points,
        1,
    )
    output_coefficients = (matrices.operator @ witness.vector).reshape(-1, 2)
    output_physical_modes = np.einsum("nij,nj->ni", matrices.output_bases, output_coefficients)
    output_values = _fourier_values(
        matrices.output_vertical_modes,
        output_physical_modes,
        grid_points,
        0,
    )
    output_derivative = _fourier_values(
        matrices.output_vertical_modes,
        output_physical_modes,
        grid_points,
        1,
    )
    base_weight = 1.0 + request.xi**2 + request.eta**2
    output_absolute_squared = np.sum(np.abs(output_values) ** 2, axis=1)
    output_derivative_squared = np.sum(np.abs(output_derivative) ** 2, axis=1)
    if request.output_sobolev_index == 1:
        output_hs_density = base_weight * output_absolute_squared + output_derivative_squared
    else:
        output_second_derivative = _fourier_values(
            matrices.output_vertical_modes,
            output_physical_modes,
            grid_points,
            2,
        )
        output_hs_density = (
            base_weight**2 * output_absolute_squared
            + 2.0 * base_weight * output_derivative_squared
            + np.sum(np.abs(output_second_derivative) ** 2, axis=1)
        )
    input_energy = np.sum(np.abs(input_values) ** 2, axis=1)
    input_derivative_energy = np.sum(np.abs(input_derivative) ** 2, axis=1)
    simple_centers = (math.pi / 3.0, 5.0 * math.pi / 3.0)
    zero_centers = (*simple_centers, math.pi)
    simple_mask = np.logical_or(
        _periodic_distance(grid, simple_centers[0]) <= LOCALIZATION_RADIUS,
        _periodic_distance(grid, simple_centers[1]) <= LOCALIZATION_RADIUS,
    )
    double_mask = _periodic_distance(grid, math.pi) <= LOCALIZATION_RADIUS
    physical_stress = float(
        np.mean(
            (1.5 * np.sin(grid) - 3.0 * np.sin(2.0 * grid))
            * np.real(np.conj(input_values[:, 0]) * input_values[:, 2])
        )
    )
    matrix_stress = float(np.real(np.vdot(witness.vector, matrices.reynolds @ witness.vector)))
    coefficient_l2 = float(np.real(np.vdot(witness.vector, witness.vector)))
    coefficient_output_hs = float(np.real(np.vdot(witness.vector, matrices.gram @ witness.vector)))
    polarization_energy = np.sum(np.abs(input_coefficients) ** 2, axis=0)
    input_mode_energy = np.sum(np.abs(input_coefficients) ** 2, axis=1)
    derivative_peak = float(grid[int(np.argmax(input_derivative_energy))])
    output_peak = float(grid[int(np.argmax(output_hs_density))])
    return B212WitnessLocalization(
        physical_grid_points=grid_points,
        localization_radius=LOCALIZATION_RADIUS,
        physical_stress=physical_stress,
        physical_stress_relative_error=_scalar_relative_error(physical_stress, matrix_stress),
        physical_l2_parseval_error=_scalar_relative_error(
            float(np.mean(input_energy)), coefficient_l2
        ),
        physical_output_hs_parseval_error=_scalar_relative_error(
            float(np.mean(output_hs_density)), coefficient_output_hs
        ),
        toroidal_l2_fraction=float(polarization_energy[0] / np.sum(polarization_energy)),
        poloidal_l2_fraction=float(polarization_energy[1] / np.sum(polarization_energy)),
        simple_zero_input_energy_fraction=float(
            np.sum(input_energy[simple_mask]) / np.sum(input_energy)
        ),
        simple_zero_vertical_derivative_energy_fraction=float(
            np.sum(input_derivative_energy[simple_mask]) / np.sum(input_derivative_energy)
        ),
        double_zero_input_energy_fraction=float(
            np.sum(input_energy[double_mask]) / np.sum(input_energy)
        ),
        double_zero_output_hs_fraction=float(
            np.sum(output_hs_density[double_mask]) / np.sum(output_hs_density)
        ),
        peak_vertical_derivative_distance_to_simple_zero=min(
            abs((derivative_peak - center + math.pi) % (2.0 * math.pi) - math.pi)
            for center in simple_centers
        ),
        peak_output_hs_distance_to_nearest_zero=min(
            abs((output_peak - center + math.pi) % (2.0 * math.pi) - math.pi)
            for center in zero_centers
        ),
        spectral_l2_fraction_above_half_cutoff=float(
            np.sum(
                input_mode_energy[
                    np.abs(matrices.input_vertical_modes) >= request.vertical_cutoff / 2.0
                ]
            )
            / np.sum(input_mode_energy)
        ),
    )


def _targeted_observation(
    request: B212BlockRequest,
    physical_grid_oversampling: int,
) -> B212TargetedObservation:
    observation, matrices, witness = _scan_block_with_witness(request)
    return B212TargetedObservation(
        block=observation,
        localization=_localize_witness(
            request,
            matrices,
            witness,
            physical_grid_oversampling,
        ),
    )


def _bounded_fit(cutoffs: RealArray, ratios: RealArray) -> tuple[float, float, float, float]:
    best: tuple[float, float, float, float] | None = None
    exponents = np.linspace(
        BOUNDED_FIT_EXPONENT_MINIMUM,
        BOUNDED_FIT_EXPONENT_MAXIMUM,
        BOUNDED_FIT_EXPONENT_SAMPLES,
    )
    for exponent in exponents:
        design = np.column_stack((np.ones_like(cutoffs), -(cutoffs**-exponent)))
        fitted_limit, amplitude = np.linalg.lstsq(design, ratios, rcond=None)[0]
        residual = ratios - design @ np.asarray((fitted_limit, amplitude))
        residual_sum_squares = float(np.dot(residual, residual))
        candidate = (
            residual_sum_squares,
            float(fitted_limit),
            float(amplitude),
            float(exponent),
        )
        if amplitude > 0.0 and (best is None or candidate[0] < best[0]):
            best = candidate
    if best is None:
        raise RuntimeError("B212 bounded-limit fit found no positive-amplitude model")
    return best


def _logarithmic_fit(cutoffs: RealArray, ratios: RealArray) -> tuple[float, float, float]:
    design = np.column_stack((np.ones_like(cutoffs), np.log(cutoffs)))
    intercept, slope = np.linalg.lstsq(design, ratios, rcond=None)[0]
    residual = ratios - design @ np.asarray((intercept, slope))
    return float(np.dot(residual, residual)), float(intercept), float(slope)


def _power_fit(cutoffs: RealArray, ratios: RealArray) -> tuple[float, float, float]:
    design = np.column_stack((np.ones_like(cutoffs), np.log(cutoffs)))
    log_amplitude, exponent = np.linalg.lstsq(design, np.log(ratios), rcond=None)[0]
    amplitude = math.exp(float(log_amplitude))
    prediction = amplitude * cutoffs**exponent
    residual = ratios - prediction
    return float(np.dot(residual, residual)), amplitude, float(exponent)


def _scaling_comparison(
    observations: tuple[B212TargetedObservation, ...],
) -> B212ScalingComparison | None:
    if len(observations) < 4:
        return None
    cutoffs = np.asarray(tuple(row.block.vertical_cutoff for row in observations), dtype=np.float64)
    ratios = np.asarray(
        tuple(row.block.optimized_lower_ratio for row in observations), dtype=np.float64
    )
    bounded_rss, fitted_limit, bounded_amplitude, decay_exponent = _bounded_fit(cutoffs, ratios)
    logarithmic_rss, logarithmic_intercept, logarithmic_slope = _logarithmic_fit(cutoffs, ratios)
    power_rss, power_amplitude, power_exponent = _power_fit(cutoffs, ratios)
    holdout_cutoffs = cutoffs[:-1]
    holdout_ratios = ratios[:-1]
    _, holdout_limit, holdout_bounded_amplitude, holdout_decay_exponent = _bounded_fit(
        holdout_cutoffs, holdout_ratios
    )
    _, holdout_logarithmic_intercept, holdout_logarithmic_slope = _logarithmic_fit(
        holdout_cutoffs, holdout_ratios
    )
    _, holdout_power_amplitude, holdout_power_exponent = _power_fit(holdout_cutoffs, holdout_ratios)
    final_cutoff = float(cutoffs[-1])
    final_ratio = float(ratios[-1])
    bounded_prediction = (
        holdout_limit - holdout_bounded_amplitude * final_cutoff**-holdout_decay_exponent
    )
    logarithmic_prediction = holdout_logarithmic_intercept + holdout_logarithmic_slope * math.log(
        final_cutoff
    )
    power_prediction = holdout_power_amplitude * final_cutoff**holdout_power_exponent
    residuals: dict[ScalingModelName, float] = {
        "bounded_limit": bounded_rss,
        "logarithmic": logarithmic_rss,
        "power": power_rss,
    }
    holdout_errors: dict[ScalingModelName, float] = {
        "bounded_limit": abs(bounded_prediction - final_ratio) / final_ratio,
        "logarithmic": abs(logarithmic_prediction - final_ratio) / final_ratio,
        "power": abs(power_prediction - final_ratio) / final_ratio,
    }
    return B212ScalingComparison(
        vertical_cutoffs=tuple(int(value) for value in cutoffs),
        lower_ratios=tuple(float(value) for value in ratios),
        bounded_limit=B212BoundedLimitFit(
            fitted_limit=fitted_limit,
            amplitude=bounded_amplitude,
            decay_exponent=decay_exponent,
            residual_sum_squares=bounded_rss,
            leave_last_out_prediction=bounded_prediction,
            leave_last_out_relative_error=holdout_errors["bounded_limit"],
        ),
        logarithmic=B212LogarithmicFit(
            intercept=logarithmic_intercept,
            slope=logarithmic_slope,
            residual_sum_squares=logarithmic_rss,
            leave_last_out_prediction=logarithmic_prediction,
            leave_last_out_relative_error=holdout_errors["logarithmic"],
        ),
        power=B212PowerFit(
            amplitude=power_amplitude,
            exponent=power_exponent,
            residual_sum_squares=power_rss,
            leave_last_out_prediction=power_prediction,
            leave_last_out_relative_error=holdout_errors["power"],
        ),
        smallest_full_sample_residual=min(residuals, key=residuals.__getitem__),
        smallest_leave_last_out_error=min(holdout_errors, key=holdout_errors.__getitem__),
        finite_model_comparison_decides_asymptotics=False,
    )


def _growth_signal_count(
    observations: tuple[B212BlockObservation, ...],
    config: B212PilotConfig,
) -> int:
    by_key = {(row.xi, row.eta, row.vertical_cutoff): row for row in observations}
    count = 0
    for xi in config.xi_values:
        for eta in config.eta_values:
            ratios = tuple(
                by_key[(xi, eta, cutoff)].optimized_lower_ratio
                for cutoff in config.vertical_cutoffs
            )
            monotone = all(right > left for left, right in pairwise(ratios))
            if monotone and ratios[-1] >= GROWTH_SIGNAL_FACTOR * ratios[0]:
                count += 1
    return count


def _tail_growth_summary(
    observations: tuple[B212BlockObservation, ...],
    config: B212PilotConfig,
) -> tuple[float, int]:
    by_key = {(row.xi, row.eta, row.vertical_cutoff): row for row in observations}
    final_growth_factors = tuple(
        by_key[(xi, eta, config.vertical_cutoffs[-1])].optimized_lower_ratio
        / by_key[(xi, eta, config.vertical_cutoffs[-2])].optimized_lower_ratio
        for xi in config.xi_values
        for eta in config.eta_values
    )
    return (
        max(final_growth_factors),
        sum(factor >= TAIL_GROWTH_SIGNAL_FACTOR for factor in final_growth_factors),
    )


def _requests(config: B212PilotConfig) -> tuple[B212BlockRequest, ...]:
    return tuple(
        B212BlockRequest(
            xi=xi,
            eta=eta,
            vertical_cutoff=cutoff,
            logarithmic_scale_samples=config.logarithmic_scale_samples,
            refinement_steps=config.refinement_steps,
            random_samples=config.random_samples,
            seed=config.seed + xi * 1_000_000 + eta * 1_000 + cutoff,
            output_sobolev_index=config.output_sobolev_index,
        )
        for xi in config.xi_values
        for eta in config.eta_values
        for cutoff in config.vertical_cutoffs
    )


def _default_targeted_requests(
    output_sobolev_index: SobolevIndex = 1,
) -> tuple[B212BlockRequest, ...]:
    requests: list[B212BlockRequest] = []
    for cutoff in DEFAULT_VERTICAL_CUTOFFS:
        requests.append(
            B212BlockRequest(
                xi=1,
                eta=0,
                vertical_cutoff=cutoff,
                logarithmic_scale_samples=DEFAULT_LOGARITHMIC_SCALE_SAMPLES,
                refinement_steps=DEFAULT_REFINEMENT_STEPS,
                random_samples=DEFAULT_RANDOM_SAMPLES,
                seed=DEFAULT_SEED + 1_000_000 + cutoff,
                output_sobolev_index=output_sobolev_index,
            )
        )
    requests.extend(
        (
            B212BlockRequest(
                xi=1,
                eta=0,
                vertical_cutoff=256,
                logarithmic_scale_samples=17,
                refinement_steps=8,
                random_samples=DEFAULT_RANDOM_SAMPLES,
                seed=DEFAULT_SEED + 1_000_000 + 256,
                output_sobolev_index=output_sobolev_index,
            ),
            B212BlockRequest(
                xi=1,
                eta=0,
                vertical_cutoff=512,
                logarithmic_scale_samples=13,
                refinement_steps=6,
                random_samples=DEFAULT_RANDOM_SAMPLES,
                seed=DEFAULT_SEED + 1_000_000 + 512,
                output_sobolev_index=output_sobolev_index,
            ),
        )
    )
    return tuple(requests)


def _truth_boundary() -> B212TruthBoundary:
    return B212TruthBoundary(
        numerical_reconnaissance_only=True,
        finite_fourier_grid_only=True,
        generalized_scale_search_is_not_interval_certified=True,
        xi_zero_kernel_treated=False,
        uniform_compensated_stress_inequality_proved=False,
        infinite_frequency_bound_proved=False,
        smooth_flat_branch_excluded=False,
        continuation_proved=False,
        global_regularity_proved=False,
        clay_problem_solved=False,
    )


def run_b212_targeted_refinement(
    config: B212TargetedConfig | None = None,
) -> B212TargetedReport:
    selected_config = config or B212TargetedConfig(requests=_default_targeted_requests())
    observations = tuple(
        _targeted_observation(request, selected_config.physical_grid_oversampling)
        for request in selected_config.requests
    )
    return B212TargetedReport(
        schema_version="b212-compensated-stress-targeted-v1",
        config=selected_config,
        observations=observations,
        scaling=_scaling_comparison(observations),
        interpretation=(
            "finite_h1_ladder_rises_slowly_and_model_fits_do_not_decide_uniform_boundedness"
            if selected_config.requests[0].output_sobolev_index == 1
            else "finite_h2_ladder_stabilizes_but_does_not_prove_uniform_boundedness"
        ),
        truth=_truth_boundary(),
    )


def run_b212_pilot(config: B212PilotConfig | None = None) -> B212PilotReport:
    selected_config = config or B212PilotConfig()
    requests = _requests(selected_config)
    if selected_config.workers == 1:
        observations = tuple(scan_block(request) for request in requests)
    else:
        with ThreadPoolExecutor(max_workers=selected_config.workers) as executor:
            observations = tuple(executor.map(scan_block, requests))
    best = max(observations, key=lambda row: row.optimized_lower_ratio)
    maximum_upper = max(row.operator_upper_ratio for row in observations)
    growth_count = _growth_signal_count(observations, selected_config)
    maximum_final_growth, tail_growth_count = _tail_growth_summary(observations, selected_config)
    result: Literal["bounded_grid_no_growth_signal", "bounded_grid_growth_signal"] = (
        "bounded_grid_growth_signal" if growth_count else "bounded_grid_no_growth_signal"
    )
    return B212PilotReport(
        schema_version="b212-compensated-stress-inequality-scout-v2",
        config=selected_config,
        formulation=(
            "C_N_s=sup_h_abs(h*R*h)/sqrt((h*h)*(h*G_s*h))=sup_t_positive_2*rho_abs(R,t*I+t^-1*G_s)"
        ),
        observations=observations,
        direct_sum=B212DirectSumLedger(
            decomposition=(
                "horizontal_average_pairs_only_opposite_horizontal_blocks_so_R_and_G_are_direct_sums"
            ),
            cauchy_step="sum_j_sqrt(a_j*b_j)<=sqrt(sum_j_a_j)*sqrt(sum_j_b_j)",
            finite_sum_constant_is_maximum_block_constant=True,
            maximum_scanned_block_lower_ratio=best.optimized_lower_ratio,
        ),
        summary=B212ScanSummary(
            maximum_observed_lower_ratio=best.optimized_lower_ratio,
            maximizing_xi=best.xi,
            maximizing_eta=best.eta,
            maximizing_vertical_cutoff=best.vertical_cutoff,
            maximum_operator_upper_ratio=maximum_upper,
            growth_signal_factor=GROWTH_SIGNAL_FACTOR,
            ladders_with_declared_growth_signal=growth_count,
            result=result,
            maximum_final_step_growth_factor=maximum_final_growth,
            tail_growth_signal_factor=TAIL_GROWTH_SIGNAL_FACTOR,
            ladders_with_tail_growth_signal=tail_growth_count,
            tail_result=(
                "bounded_grid_tail_growth_signal"
                if tail_growth_count
                else "bounded_grid_no_tail_growth_signal"
            ),
        ),
        truth=_truth_boundary(),
    )


def _parse_arguments(arguments: CommandArguments | None) -> B212CliArguments:
    parser = argparse.ArgumentParser(description="Run the B212 compensated-stress scout")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--h2-output", type=Path)
    parser.add_argument("--targeted-output", type=Path)
    parser.add_argument("--h2-targeted-output", type=Path)
    parser.add_argument("--workers", type=int, default=DEFAULT_WORKERS)
    return B212CliArguments.model_validate(vars(parser.parse_args(arguments)), strict=True)


def main(arguments: CommandArguments | None = None) -> int:
    cli = _parse_arguments(arguments)
    if cli.output is not None:
        report = run_b212_pilot(B212PilotConfig(workers=cli.workers))
        cli.output.parent.mkdir(parents=True, exist_ok=True)
        cli.output.write_text(report.model_dump_json(indent=2) + "\n")
    if cli.h2_output is not None:
        h2_report = run_b212_pilot(B212PilotConfig(workers=cli.workers, output_sobolev_index=2))
        cli.h2_output.parent.mkdir(parents=True, exist_ok=True)
        cli.h2_output.write_text(h2_report.model_dump_json(indent=2) + "\n")
    if cli.targeted_output is not None:
        targeted_report = run_b212_targeted_refinement()
        cli.targeted_output.parent.mkdir(parents=True, exist_ok=True)
        cli.targeted_output.write_text(targeted_report.model_dump_json(indent=2) + "\n")
    if cli.h2_targeted_output is not None:
        h2_targeted_report = run_b212_targeted_refinement(
            B212TargetedConfig(requests=_default_targeted_requests(2))
        )
        cli.h2_targeted_output.parent.mkdir(parents=True, exist_ok=True)
        cli.h2_targeted_output.write_text(h2_targeted_report.model_dump_json(indent=2) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


__all__: tuple[str, ...] = (
    "B212BlockObservation",
    "B212BlockRequest",
    "B212PilotConfig",
    "B212PilotReport",
    "B212TargetedConfig",
    "B212TargetedReport",
    "BlockMatrices",
    "build_block_matrices",
    "run_b212_pilot",
    "run_b212_targeted_refinement",
    "scan_block",
)
