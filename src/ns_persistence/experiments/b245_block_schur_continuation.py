from __future__ import annotations

import argparse
import gc
import hashlib
import logging
from collections.abc import Sequence
from functools import cache
from pathlib import Path
from typing import Annotated, Literal, Self

import numpy as np
from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.certification import b227_point_layer_resonance as b227
from ns_persistence.certification import b233_periodic_adjoint_feshbach as b233
from ns_persistence.experiments import b234_heat_layer_adjoint_scout as b234
from ns_persistence.experiments import b235_separated_near_null_residual as b235
from ns_persistence.experiments import b241_vertical_extension_falsifier as b241
from ns_persistence.types import Sha256Digest

type PlanarMode = tuple[int, int]
type ComplexMatrix = np.ndarray[tuple[int, int], np.dtype[np.complex128]]
type IntegerVector = np.ndarray[tuple[int], np.dtype[np.int64]]
type IntegerMatrix = np.ndarray[tuple[int, int], np.dtype[np.int64]]
type BlockCollection = tuple[ComplexMatrix, ...]
type ModeBlocks = tuple[tuple[PlanarMode, ...], ...]

FiniteFloat = Annotated[float, Strict(), Field(allow_inf_nan=False)]
NonnegativeFloat = Annotated[float, Strict(), Field(ge=0.0, allow_inf_nan=False)]
PositiveFloat = Annotated[float, Strict(), Field(gt=0.0, allow_inf_nan=False)]
UnitInterval = Annotated[float, Strict(), Field(ge=0.0, le=1.0, allow_inf_nan=False)]

GROUP_WIDTH: Literal[3] = 3
MAXIMUM_Z_FREQUENCY: Literal[224] = 224
VERTICAL_GRID: Literal[8192] = 8192
HORIZONTAL_PADDING: Literal[3] = 3
LOW_DIMENSION: Literal[8] = 8
REFINEMENT_STEPS: Literal[2] = 2
Y_CUTOFFS: tuple[Literal[17], Literal[33], Literal[65], Literal[129]] = (17, 33, 65, 129)
PLANAR_SHIFTS: tuple[Literal[-3], Literal[-2], Literal[-1], Literal[1], Literal[2], Literal[3]] = (
    -3,
    -2,
    -1,
    1,
    2,
    3,
)
SMALL_MAXIMUM_Y_FREQUENCY: Literal[3] = 3
SMALL_MAXIMUM_Z_FREQUENCY: Literal[16] = 16

B233_SOURCE_SHA256: Sha256Digest = (
    "558e1b69d5a25b4df6e1ed99d33c9a9ed313ef5d9d4d26ae54c64ea1d65eae1e"
)
B234_SOURCE_SHA256: Sha256Digest = (
    "65becf1463a54ab27080e75ab26fedaf5f1dc4a0794ccd5d1adbfbec231c90b0"
)
B235_SOURCE_SHA256: Sha256Digest = (
    "3630f8b00a4b3d1598cac7f2cd320dbfc8552ba730bf3ac6e49105d325e48f3c"
)
B241_SOURCE_SHA256: Sha256Digest = (
    "486ea0332c981b2a280ef50818a2ac74001443913985a5b6201daa7c987868bb"
)
B244_SOURCE_SHA256: Sha256Digest = (
    "ffb11bbd8d5abed655be7d3323e8238252c57b08e6f82ee120e192933392cc07"
)
B244_REPORT_SHA256: Sha256Digest = (
    "95f179e2e5cdd48e852c1d67dd38dc2504c283df12615dbed67c7e89d2f0f4e1"
)
B244_PAYLOAD_SHA256: Sha256Digest = (
    "2e5de1341b3b3ad55eb1cb43c958f470bed92de91ef54e936aaefc18df5663dd"
)
B244_COMMIT: Literal["b09ee54287f7c1501d2564662936115e0e2b0253"] = (
    "b09ee54287f7c1501d2564662936115e0e2b0253"
)
B244_MARGIN = 1.890250530004722e-8
NUMERICAL_SHA256: Sha256Digest = "5cb464402f0cdaf6b3fa0445a64a42e162e01b46249b0c868eae4785a0eb1126"
VERDICT: Literal["TESTED_HORIZONTAL_LADDER_REMAINS_NONCERTIFYING"] = (
    "TESTED_HORIZONTAL_LADDER_REMAINS_NONCERTIFYING"
)
LOGGER = logging.getLogger(__name__)
ROOT = Path(__file__).resolve().parents[3]


class _B245Model(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        validate_default=True,
        revalidate_instances="always",
    )


class _B244Identity(BaseModel):
    model_config = ConfigDict(extra="ignore", frozen=True, strict=True)

    schema_version: Literal["b244-primal-dual-schur-preflight-v3"]
    payload_sha256: Sha256Digest


class DependencyLedger(_B245Model):
    b233_source_sha256: Sha256Digest
    b234_source_sha256: Sha256Digest
    b235_source_sha256: Sha256Digest
    b241_source_sha256: Sha256Digest
    b244_source_sha256: Sha256Digest
    b244_commit: Literal["b09ee54287f7c1501d2564662936115e0e2b0253"]
    b244_report_sha256: Sha256Digest
    b244_payload_sha256: Sha256Digest

    @model_validator(mode="after")
    def dependencies_match_runtime(self: Self) -> Self:
        observed = (
            self.b233_source_sha256,
            self.b234_source_sha256,
            self.b235_source_sha256,
            self.b241_source_sha256,
            self.b244_source_sha256,
            self.b244_commit,
            self.b244_report_sha256,
            self.b244_payload_sha256,
        )
        expected = (
            B233_SOURCE_SHA256,
            B234_SOURCE_SHA256,
            B235_SOURCE_SHA256,
            B241_SOURCE_SHA256,
            B244_SOURCE_SHA256,
            B244_COMMIT,
            B244_REPORT_SHA256,
            B244_PAYLOAD_SHA256,
        )
        if observed != expected:
            raise ValueError("the B245 sealed dependency identities drifted")
        paths = (
            ROOT / "src/ns_persistence/certification/b233_periodic_adjoint_feshbach.py",
            ROOT / "src/ns_persistence/experiments/b234_heat_layer_adjoint_scout.py",
            ROOT / "src/ns_persistence/experiments/b235_separated_near_null_residual.py",
            ROOT / "src/ns_persistence/experiments/b241_vertical_extension_falsifier.py",
            ROOT / "src/ns_persistence/experiments/b244_primal_dual_schur_preflight.py",
            ROOT / "research/runs/b244-primal-dual-schur-preflight/b244-report.json",
        )
        if tuple(_sha256(path) for path in paths) != (
            self.b233_source_sha256,
            self.b234_source_sha256,
            self.b235_source_sha256,
            self.b241_source_sha256,
            self.b244_source_sha256,
            self.b244_report_sha256,
        ):
            raise ValueError("the B245 runtime dependency bytes drifted")
        report = _B244Identity.model_validate_json(
            paths[-1].read_text(encoding="utf-8"),
            strict=True,
        )
        if report.payload_sha256 != self.b244_payload_sha256:
            raise ValueError("B245 requires the sealed B244 payload")
        return self


class BlockLDUTheorem(_B245Model):
    horizontal_partition: Literal["I_j={3j-1,3j,3j+1}_intersect_[-Ny,Ny]"]
    high_mode_set: Literal["rectangle_minus_complete_central_3_by_3_square"]
    horizontal_shift_set: tuple[
        Literal[-3],
        Literal[-2],
        Literal[-1],
        Literal[1],
        Literal[2],
        Literal[3],
    ]
    exact_block_bandwidth: Literal[1]
    factorization: Literal["B_N=L_block*diag(S_j)*U_block"]
    schur_recursion: Literal["S_j=A_j-E_j*S_previous_inverse*C_previous"]
    pivot_accretivity: Literal["real_inner(x,S_j*x)>=3*beta/2*norm(x)^2"]
    pivot_inverse_bound: Literal["norm(S_j_inverse)<=2/(3*beta)"]
    primal_order: Literal["forward_L_then_diagonal_S_then_backward_U"]
    adjoint_order: Literal["forward_U_star_then_diagonal_S_star_then_backward_L_star"]
    exterior_rows_excluded_from_factorization: Literal[True]
    exact_finite_theorem_proved: Literal[True]

    @model_validator(mode="after")
    def theorem_constants_reconstruct(self: Self) -> Self:
        if self.horizontal_shift_set != PLANAR_SHIFTS:
            raise ValueError("the B245 horizontal shift set drifted")
        return self


class ContinuationConfiguration(_B245Model):
    maximum_z_frequency: Literal[224]
    y_cutoffs: tuple[Literal[17], Literal[33], Literal[65], Literal[129]]
    vertical_grid: Literal[8192]
    horizontal_padding: Literal[3]
    group_width: Literal[3]
    refinement_steps: Literal[2]
    low_dimension: Literal[8]
    source_profile: Literal["sealed_B234_binary64_profile_arrays"]
    arithmetic: Literal["binary64_nondirected_reconnaissance"]
    residual_evaluation: Literal["original_assembled_blocks_not_reconstructed_factors"]


class SmallDenseValidation(_B245Model):
    maximum_y_frequency: Literal[3]
    maximum_z_frequency: Literal[16]
    high_dimension: Literal[222]
    block_count: Literal[3]
    block_matrix_relative_frobenius_defect: NonnegativeFloat
    low_low_relative_frobenius_defect: NonnegativeFloat
    low_high_relative_frobenius_defect: NonnegativeFloat
    high_low_relative_frobenius_defect: NonnegativeFloat
    primal_relative_residual: PositiveFloat
    adjoint_relative_residual: PositiveFloat

    @model_validator(mode="after")
    def dense_validation_is_tight(self: Self) -> Self:
        assembly_defects = (
            self.block_matrix_relative_frobenius_defect,
            self.low_low_relative_frobenius_defect,
            self.low_high_relative_frobenius_defect,
            self.high_low_relative_frobenius_defect,
        )
        if max(assembly_defects) > 2e-15:
            raise ValueError("the B245 structured assembly does not match the dense sentinel")
        if max(self.primal_relative_residual, self.adjoint_relative_residual) > 2e-12:
            raise ValueError("the B245 dense sentinel solve residual is too large")
        return self


class CutoffRow(_B245Model):
    maximum_y_frequency: b227.PositiveInteger
    maximum_z_frequency: Literal[224]
    full_dimension: b227.PositiveInteger
    high_dimension: b227.PositiveInteger
    block_count: b227.PositiveInteger
    maximum_block_dimension: b227.PositiveInteger
    block_dimensions: tuple[b227.PositiveInteger, ...]
    primal_relative_residual: PositiveFloat
    dual_relative_residual: PositiveFloat
    finite_singular_values_descending: tuple[PositiveFloat, ...]
    corrected_singular_values_descending: tuple[PositiveFloat, ...]
    corrected_schur_real_rows: tuple[tuple[FiniteFloat, ...], ...]
    corrected_schur_imaginary_rows: tuple[tuple[FiniteFloat, ...], ...]
    corrected_margin: PositiveFloat
    b244_margin_absolute_difference: NonnegativeFloat | None
    primal_common_response_relative_change: NonnegativeFloat | None
    dual_common_response_relative_change: NonnegativeFloat | None
    corrected_schur_relative_change: NonnegativeFloat | None
    near_null_low_vector_overlap: UnitInterval | None
    primal_sampled_residual_operator_norm: PositiveFloat
    dual_sampled_residual_operator_norm: PositiveFloat
    primal_weighted_sampled_residual_operator_norm: PositiveFloat
    dual_weighted_sampled_residual_operator_norm: PositiveFloat
    primal_weighted_horizontal_exterior_operator_norm: PositiveFloat
    dual_weighted_horizontal_exterior_operator_norm: PositiveFloat
    primal_weighted_vertical_exterior_operator_norm: PositiveFloat
    dual_weighted_vertical_exterior_operator_norm: PositiveFloat
    sampled_model_global_product_proxy: PositiveFloat
    sampled_model_weighted_product_proxy: PositiveFloat
    sampled_model_weighted_proxy_to_margin_ratio: PositiveFloat

    @model_validator(mode="after")
    def row_reconstructs(self: Self) -> Self:
        expected_full = (2 * self.maximum_y_frequency + 1) * (2 * self.maximum_z_frequency + 1) - 1
        if self.full_dimension != expected_full or self.high_dimension != expected_full - 8:
            raise ValueError("the B245 mode dimension census drifted")
        if sum(self.block_dimensions) != self.high_dimension:
            raise ValueError("the B245 block dimensions do not exhaust the high space")
        if self.block_count != len(self.block_dimensions):
            raise ValueError("the B245 block count drifted")
        if self.maximum_block_dimension != max(self.block_dimensions):
            raise ValueError("the B245 maximum block dimension drifted")
        if self.maximum_block_dimension > GROUP_WIDTH * (2 * self.maximum_z_frequency + 1):
            raise ValueError("the B245 block dimension exceeds the width-three cap")
        if len(self.finite_singular_values_descending) != LOW_DIMENSION:
            raise ValueError("the B245 finite singular-value census drifted")
        if len(self.corrected_singular_values_descending) != LOW_DIMENSION:
            raise ValueError("the B245 corrected singular-value census drifted")
        if tuple(sorted(self.finite_singular_values_descending, reverse=True)) != (
            self.finite_singular_values_descending
        ):
            raise ValueError("the B245 finite singular values are not descending")
        if tuple(sorted(self.corrected_singular_values_descending, reverse=True)) != (
            self.corrected_singular_values_descending
        ):
            raise ValueError("the B245 corrected singular values are not descending")
        if self.corrected_margin != self.corrected_singular_values_descending[-1]:
            raise ValueError("the B245 corrected margin drifted")
        if len(self.corrected_schur_real_rows) != LOW_DIMENSION or any(
            len(row) != LOW_DIMENSION for row in self.corrected_schur_real_rows
        ):
            raise ValueError("the B245 real Schur matrix shape drifted")
        if len(self.corrected_schur_imaginary_rows) != LOW_DIMENSION or any(
            len(row) != LOW_DIMENSION for row in self.corrected_schur_imaginary_rows
        ):
            raise ValueError("the B245 imaginary Schur matrix shape drifted")
        global_expected = (
            self.primal_sampled_residual_operator_norm
            * self.dual_sampled_residual_operator_norm
            / (b234.BETA * 1.5)
        )
        weighted_expected = (
            self.primal_weighted_sampled_residual_operator_norm
            * self.dual_weighted_sampled_residual_operator_norm
            / b234.BETA
        )
        if not np.isclose(
            self.sampled_model_global_product_proxy,
            global_expected,
            rtol=5e-15,
            atol=0.0,
        ):
            raise ValueError("the B245 global sampled-model proxy drifted")
        if not np.isclose(
            self.sampled_model_weighted_product_proxy,
            weighted_expected,
            rtol=5e-15,
            atol=0.0,
        ):
            raise ValueError("the B245 weighted sampled-model proxy drifted")
        if not np.isclose(
            self.sampled_model_weighted_proxy_to_margin_ratio,
            weighted_expected / self.corrected_margin,
            rtol=5e-15,
            atol=0.0,
        ):
            raise ValueError("the B245 weighted proxy-to-margin ratio drifted")
        return self


class NumericalEvidence(_B245Model):
    small_dense_validation: SmallDenseValidation
    cutoffs: tuple[CutoffRow, CutoffRow, CutoffRow, CutoffRow]

    @model_validator(mode="after")
    def continuation_reconstructs(self: Self) -> Self:
        if tuple(row.maximum_y_frequency for row in self.cutoffs) != Y_CUTOFFS:
            raise ValueError("the B245 continuation cutoffs drifted")
        first = self.cutoffs[0]
        if first.b244_margin_absolute_difference is None:
            raise ValueError("the B245 reference row is missing its B244 comparison")
        if first.b244_margin_absolute_difference > 5e-18:
            raise ValueError("the B245 structured reference margin does not reproduce B244")
        if any(row.b244_margin_absolute_difference is not None for row in self.cutoffs[1:]):
            raise ValueError("only the B245 reference row may compare with B244")
        first_comparisons = (
            first.primal_common_response_relative_change,
            first.dual_common_response_relative_change,
            first.corrected_schur_relative_change,
            first.near_null_low_vector_overlap,
        )
        if any(value is not None for value in first_comparisons):
            raise ValueError("the first B245 row cannot compare with a predecessor")
        if any(
            value is None
            for row in self.cutoffs[1:]
            for value in (
                row.primal_common_response_relative_change,
                row.dual_common_response_relative_change,
                row.corrected_schur_relative_change,
                row.near_null_low_vector_overlap,
            )
        ):
            raise ValueError("a B245 continuation row is missing predecessor evidence")
        if any(
            row.corrected_margin <= previous.corrected_margin
            for previous, row in zip(self.cutoffs, self.cutoffs[1:], strict=False)
        ):
            raise ValueError("the B245 finite margins no longer strictly increase")
        if self.cutoffs[-1].corrected_margin < 3.9 * first.corrected_margin:
            raise ValueError("the B245 horizontal continuation no longer separates from B244")
        if self.cutoffs[-1].sampled_model_weighted_proxy_to_margin_ratio >= (
            first.sampled_model_weighted_proxy_to_margin_ratio / 500
        ):
            raise ValueError("the B245 weighted sampled-model ratio did not materially improve")
        final = self.cutoffs[-1]
        if final.primal_weighted_horizontal_exterior_operator_norm >= (
            final.primal_weighted_vertical_exterior_operator_norm
        ) or final.dual_weighted_horizontal_exterior_operator_norm >= (
            final.dual_weighted_vertical_exterior_operator_norm
        ):
            raise ValueError("the B245 final horizontal exterior is not subdominant")
        return self


class TruthBoundary(_B245Model):
    exact_block_tridiagonal_theorem_proved: Literal[True]
    exact_block_ldu_theorem_proved: Literal[True]
    shared_factor_adjoint_solve_proved: Literal[True]
    dense_reference_reproduced: Literal[True]
    retained_and_padded_sampled_residuals_measured: Literal[True]
    tested_fixed_nz_horizontal_ladder_completed: Literal[True]
    final_horizontal_exterior_subdominant: Literal[True]
    finite_horizontal_near_kernel_route_falsified: Literal[False]
    binary64_values_directed: Literal[False]
    analytic_profile_residuals_directed: Literal[False]
    sampled_model_proxy_used_as_analytic_bound: Literal[False]
    infinite_cutoff_limit_proved: Literal[False]
    current_adjoint_kernel_decided: Literal[False]
    external_source_compatibility_decided: Literal[False]
    stationary_root_constructed: Literal[False]
    trajectory_controlled: Literal[False]
    navier_stokes_regularity_proved: Literal[False]
    clay_problem_solved: Literal[False]
    literature_novelty_claimed: Literal[False]


class B245Payload(_B245Model):
    dependencies: DependencyLedger
    theorem: BlockLDUTheorem
    configuration: ContinuationConfiguration
    numerical: NumericalEvidence
    numerical_sha256: Sha256Digest
    truth: TruthBoundary

    @model_validator(mode="after")
    def numerical_identity_reconstructs(self: Self) -> Self:
        observed = hashlib.sha256(self.numerical.model_dump_json().encode()).hexdigest()
        if observed != self.numerical_sha256 or observed != NUMERICAL_SHA256:
            raise ValueError("the B245 numerical evidence identity drifted")
        return self


class B245BlockSchurContinuationReport(_B245Model):
    schema_version: Literal["b245-block-schur-continuation-v2"]
    verdict: Literal["TESTED_HORIZONTAL_LADDER_REMAINS_NONCERTIFYING"]
    payload: B245Payload
    payload_sha256: Sha256Digest

    @model_validator(mode="after")
    def digest_reconstructs(self: Self) -> Self:
        observed = hashlib.sha256(self.payload.model_dump_json().encode()).hexdigest()
        if observed != self.payload_sha256:
            raise ValueError("the B245 report digest does not reconstruct")
        return self


def _sha256(path: Path) -> Sha256Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _horizontal_groups(maximum_y_frequency: int) -> tuple[tuple[int, ...], ...]:
    first_block = (-maximum_y_frequency + 1) // GROUP_WIDTH
    last_block = (maximum_y_frequency + 1) // GROUP_WIDTH
    return tuple(
        tuple(
            frequency
            for frequency in range(3 * block_index - 1, 3 * block_index + 2)
            if abs(frequency) <= maximum_y_frequency
        )
        for block_index in range(first_block, last_block + 1)
    )


def _block_modes(maximum_y_frequency: int, maximum_z_frequency: int) -> ModeBlocks:
    excluded = {(0, 0), *b233.LOW_MODES}
    return tuple(
        tuple(
            (y_frequency, z_frequency)
            for y_frequency in group
            for z_frequency in range(-maximum_z_frequency, maximum_z_frequency + 1)
            if (y_frequency, z_frequency) not in excluded
        )
        for group in _horizontal_groups(maximum_y_frequency)
    )


def _positions_by_horizontal_frequency(
    modes: tuple[PlanarMode, ...],
) -> dict[int, tuple[IntegerVector, IntegerVector]]:
    return {
        y_frequency: (
            np.asarray(
                [index for index, mode in enumerate(modes) if mode[0] == y_frequency],
                dtype=np.int64,
            ),
            np.asarray([mode[1] for mode in modes if mode[0] == y_frequency], dtype=np.int64),
        )
        for y_frequency in sorted({mode[0] for mode in modes})
    }


def _transport_block(
    profile_coefficients: ComplexMatrix | np.ndarray[tuple[int], np.dtype[np.complex128]],
    input_y_frequency: int,
    planar_shift: int,
    output_z_frequencies: IntegerVector,
    input_z_frequencies: IntegerVector,
) -> ComplexMatrix:
    vertical_shifts = output_z_frequencies[:, None] - input_z_frequencies[None, :]
    coefficients = profile_coefficients[vertical_shifts % profile_coefficients.size]
    multipliers = input_z_frequencies[None, :] - (
        input_y_frequency * vertical_shifts / planar_shift
    )
    return np.asarray(-1j * multipliers * coefficients, dtype=np.complex128)


def _assemble_blocks(
    maximum_y_frequency: int,
    maximum_z_frequency: int,
) -> tuple[ModeBlocks, BlockCollection, BlockCollection, BlockCollection]:
    configuration = b234.deep_configuration()
    profile = b234._profile_samples(configuration, VERTICAL_GRID)
    block_modes = _block_modes(maximum_y_frequency, maximum_z_frequency)
    positions = tuple(_positions_by_horizontal_frequency(modes) for modes in block_modes)
    horizontal_to_block = {
        y_frequency: block_index
        for block_index, group in enumerate(_horizontal_groups(maximum_y_frequency))
        for y_frequency in group
    }
    diagonal = tuple(
        np.diag(
            np.asarray(
                [
                    configuration.beta
                    * (mode[0] ** 2 + mode[1] ** 2 - configuration.spectral_value)
                    for mode in modes
                ],
                dtype=np.float64,
            )
        ).astype(np.complex128)
        for modes in block_modes
    )
    upper = tuple(
        np.zeros((len(block_modes[index]), len(block_modes[index + 1])), dtype=np.complex128)
        for index in range(len(block_modes) - 1)
    )
    lower = tuple(
        np.zeros((len(block_modes[index + 1]), len(block_modes[index])), dtype=np.complex128)
        for index in range(len(block_modes) - 1)
    )
    for input_y_frequency in range(-maximum_y_frequency, maximum_y_frequency + 1):
        input_block = horizontal_to_block[input_y_frequency]
        input_positions, input_z_frequencies = positions[input_block][input_y_frequency]
        for planar_shift in PLANAR_SHIFTS:
            output_y_frequency = input_y_frequency + planar_shift
            if abs(output_y_frequency) > maximum_y_frequency:
                continue
            output_block = horizontal_to_block[output_y_frequency]
            output_positions, output_z_frequencies = positions[output_block][output_y_frequency]
            values = _transport_block(
                profile.coefficients[abs(planar_shift)],
                input_y_frequency,
                planar_shift,
                output_z_frequencies,
                input_z_frequencies,
            )
            if output_block == input_block:
                diagonal[input_block][np.ix_(output_positions, input_positions)] += values
            elif output_block == input_block - 1:
                upper[output_block][np.ix_(output_positions, input_positions)] += values
            elif output_block == input_block + 1:
                lower[input_block][np.ix_(output_positions, input_positions)] += values
            else:
                raise ArithmeticError("the B245 horizontal partition is not block tridiagonal")
    return block_modes, diagonal, upper, lower


def _assemble_cross_blocks(
    maximum_y_frequency: int,
    maximum_z_frequency: int,
    block_modes: ModeBlocks,
) -> tuple[ComplexMatrix, ComplexMatrix, ComplexMatrix]:
    configuration = b234.deep_configuration()
    profile = b234._profile_samples(configuration, VERTICAL_GRID)
    high_modes = tuple(mode for modes in block_modes for mode in modes)
    high_index = {mode: index for index, mode in enumerate(high_modes)}
    low_index = {mode: index for index, mode in enumerate(b233.LOW_MODES)}
    low_low = np.zeros((LOW_DIMENSION, LOW_DIMENSION), dtype=np.complex128)
    high_low = np.zeros((len(high_modes), LOW_DIMENSION), dtype=np.complex128)
    low_high = np.zeros((LOW_DIMENSION, len(high_modes)), dtype=np.complex128)
    for column, (input_y, input_z) in enumerate(b233.LOW_MODES):
        low_low[column, column] = configuration.beta * (
            input_y**2 + input_z**2 - configuration.spectral_value
        )
        for planar_shift in PLANAR_SHIFTS:
            output_y = input_y + planar_shift
            if abs(output_y) > maximum_y_frequency:
                continue
            coefficients = profile.coefficients[abs(planar_shift)]
            for output_z in range(-maximum_z_frequency, maximum_z_frequency + 1):
                output = (output_y, output_z)
                if output == (0, 0):
                    continue
                vertical_shift = output_z - input_z
                multiplier = input_z - input_y * vertical_shift / planar_shift
                value = -1j * multiplier * coefficients[vertical_shift % coefficients.size]
                high_row = high_index.get(output)
                if high_row is not None:
                    high_low[high_row, column] += value
                low_row = low_index.get(output)
                if low_row is not None:
                    low_low[low_row, column] += value
    positions = tuple(_positions_by_horizontal_frequency(modes) for modes in block_modes)
    horizontal_to_block = {
        y_frequency: block_index
        for block_index, group in enumerate(_horizontal_groups(maximum_y_frequency))
        for y_frequency in group
    }
    block_offsets = np.cumsum(
        np.asarray((0, *(len(modes) for modes in block_modes)), dtype=np.int64)
    )
    output_z_vector = np.empty(1, dtype=np.int64)
    for row, (output_y, output_z) in enumerate(b233.LOW_MODES):
        output_z_vector[0] = output_z
        for planar_shift in PLANAR_SHIFTS:
            input_y = output_y - planar_shift
            if abs(input_y) > maximum_y_frequency:
                continue
            input_block = horizontal_to_block[input_y]
            input_positions, input_z_frequencies = positions[input_block][input_y]
            values = _transport_block(
                profile.coefficients[abs(planar_shift)],
                input_y,
                planar_shift,
                output_z_vector,
                input_z_frequencies,
            )
            global_positions = block_offsets[input_block] + input_positions
            low_high[row, global_positions] += values[0, :]
    return low_low, low_high, high_low


def _factor_blocks(
    diagonal: BlockCollection,
    upper: BlockCollection,
    lower: BlockCollection,
) -> tuple[BlockCollection, BlockCollection, BlockCollection]:
    schur_diagonal: list[ComplexMatrix] = []
    unit_upper: list[ComplexMatrix] = []
    unit_lower: list[ComplexMatrix] = []
    schur = diagonal[0]
    for block_index in range(len(diagonal)):
        LOGGER.info("factor_block=%d dimension=%d", block_index, schur.shape[0])
        schur_diagonal.append(schur)
        if block_index == len(diagonal) - 1:
            continue
        upper_factor = np.asarray(
            np.linalg.solve(schur, upper[block_index]),
            dtype=np.complex128,
        )
        lower_factor = np.asarray(
            np.linalg.solve(
                schur.conjugate().T,
                lower[block_index].conjugate().T,
            )
            .conjugate()
            .T,
            dtype=np.complex128,
        )
        unit_upper.append(upper_factor)
        unit_lower.append(lower_factor)
        schur = np.asarray(
            diagonal[block_index + 1] - lower[block_index] @ upper_factor,
            dtype=np.complex128,
        )
    return tuple(schur_diagonal), tuple(unit_upper), tuple(unit_lower)


def _split_rows(values: ComplexMatrix, block_modes: ModeBlocks) -> list[ComplexMatrix]:
    result: list[ComplexMatrix] = []
    offset = 0
    for modes in block_modes:
        next_offset = offset + len(modes)
        result.append(np.array(values[offset:next_offset, :], dtype=np.complex128, copy=True))
        offset = next_offset
    if offset != values.shape[0]:
        raise ArithmeticError("the B245 block split did not consume every row")
    return result


def _join_rows(values: Sequence[ComplexMatrix]) -> ComplexMatrix:
    return np.asarray(np.vstack(values), dtype=np.complex128)


def _solve_blocks(
    schur_diagonal: BlockCollection,
    unit_upper: BlockCollection,
    unit_lower: BlockCollection,
    right_hand_side: ComplexMatrix,
    block_modes: ModeBlocks,
) -> ComplexMatrix:
    forward = _split_rows(right_hand_side, block_modes)
    for index in range(len(unit_lower)):
        forward[index + 1] -= unit_lower[index] @ forward[index]
    diagonal_solution: list[ComplexMatrix] = [
        np.asarray(np.linalg.solve(schur, values), dtype=np.complex128)
        for schur, values in zip(schur_diagonal, forward, strict=True)
    ]
    for index in range(len(unit_upper) - 1, -1, -1):
        diagonal_solution[index] -= unit_upper[index] @ diagonal_solution[index + 1]
    return _join_rows(diagonal_solution)


def _solve_adjoint_blocks(
    schur_diagonal: BlockCollection,
    unit_upper: BlockCollection,
    unit_lower: BlockCollection,
    right_hand_side: ComplexMatrix,
    block_modes: ModeBlocks,
) -> ComplexMatrix:
    forward = _split_rows(right_hand_side, block_modes)
    for index in range(len(unit_upper)):
        forward[index + 1] -= unit_upper[index].conjugate().T @ forward[index]
    diagonal_solution: list[ComplexMatrix] = [
        np.asarray(
            np.linalg.solve(schur.conjugate().T, values),
            dtype=np.complex128,
        )
        for schur, values in zip(schur_diagonal, forward, strict=True)
    ]
    for index in range(len(unit_lower) - 1, -1, -1):
        diagonal_solution[index] -= unit_lower[index].conjugate().T @ diagonal_solution[index + 1]
    return _join_rows(diagonal_solution)


def _apply_blocks(
    diagonal: BlockCollection,
    upper: BlockCollection,
    lower: BlockCollection,
    values: ComplexMatrix,
    block_modes: ModeBlocks,
) -> ComplexMatrix:
    split = _split_rows(values, block_modes)
    output: list[ComplexMatrix] = [
        np.asarray(diagonal[index] @ split[index], dtype=np.complex128)
        for index in range(len(diagonal))
    ]
    for index in range(len(upper)):
        output[index] += upper[index] @ split[index + 1]
        output[index + 1] += lower[index] @ split[index]
    return _join_rows(output)


def _apply_adjoint_blocks(
    diagonal: BlockCollection,
    upper: BlockCollection,
    lower: BlockCollection,
    values: ComplexMatrix,
    block_modes: ModeBlocks,
) -> ComplexMatrix:
    split = _split_rows(values, block_modes)
    output: list[ComplexMatrix] = [
        np.asarray(diagonal[index].conjugate().T @ split[index], dtype=np.complex128)
        for index in range(len(diagonal))
    ]
    for index in range(len(upper)):
        output[index] += lower[index].conjugate().T @ split[index + 1]
        output[index + 1] += upper[index].conjugate().T @ split[index]
    return _join_rows(output)


def _refined_solve(
    diagonal: BlockCollection,
    upper: BlockCollection,
    lower: BlockCollection,
    schur_diagonal: BlockCollection,
    unit_upper: BlockCollection,
    unit_lower: BlockCollection,
    right_hand_side: ComplexMatrix,
    block_modes: ModeBlocks,
    *,
    adjoint: bool,
) -> ComplexMatrix:
    solve = _solve_adjoint_blocks if adjoint else _solve_blocks
    apply = _apply_adjoint_blocks if adjoint else _apply_blocks
    solution = solve(
        schur_diagonal,
        unit_upper,
        unit_lower,
        right_hand_side,
        block_modes,
    )
    for _ in range(REFINEMENT_STEPS):
        residual = right_hand_side - apply(diagonal, upper, lower, solution, block_modes)
        solution += solve(
            schur_diagonal,
            unit_upper,
            unit_lower,
            residual,
            block_modes,
        )
    return solution


def _relative_frobenius(left: ComplexMatrix, right: ComplexMatrix) -> float:
    denominator = max(float(np.linalg.norm(right, ord="fro")), np.finfo(np.float64).tiny)
    return float(np.linalg.norm(left - right, ord="fro") / denominator)


def _small_dense_validation() -> SmallDenseValidation:
    block_modes, diagonal, upper, lower = _assemble_blocks(
        SMALL_MAXIMUM_Y_FREQUENCY,
        SMALL_MAXIMUM_Z_FREQUENCY,
    )
    low_low, low_high, high_low = _assemble_cross_blocks(
        SMALL_MAXIMUM_Y_FREQUENCY,
        SMALL_MAXIMUM_Z_FREQUENCY,
        block_modes,
    )
    configuration = b234.deep_configuration()
    profile = b234._profile_samples(configuration, VERTICAL_GRID)
    cutoff = b234.CutoffSpec(
        maximum_y_frequency=SMALL_MAXIMUM_Y_FREQUENCY,
        maximum_z_frequency=SMALL_MAXIMUM_Z_FREQUENCY,
    )
    dense = b234._assemble_adjoint_matrix(configuration, profile, cutoff)
    mode_index = {mode: index for index, mode in enumerate(dense.modes)}
    low_indices = np.asarray([mode_index[mode] for mode in b233.LOW_MODES], dtype=np.int64)
    low_set = set(int(index) for index in low_indices)
    high_indices = np.asarray(
        [index for index in range(len(dense.modes)) if index not in low_set],
        dtype=np.int64,
    )
    dense_high = dense.matrix[np.ix_(high_indices, high_indices)]
    identity = np.eye(dense_high.shape[1], dtype=np.complex128)
    block_high = _apply_blocks(diagonal, upper, lower, identity, block_modes)
    schur_diagonal, unit_upper, unit_lower = _factor_blocks(diagonal, upper, lower)
    generator = np.random.default_rng(245)
    right_real = generator.normal(size=(dense_high.shape[0], 3))
    right_imaginary = generator.normal(size=right_real.shape)
    right = np.asarray(right_real + 1j * right_imaginary, dtype=np.complex128)
    primal = _refined_solve(
        diagonal,
        upper,
        lower,
        schur_diagonal,
        unit_upper,
        unit_lower,
        right,
        block_modes,
        adjoint=False,
    )
    dual = _refined_solve(
        diagonal,
        upper,
        lower,
        schur_diagonal,
        unit_upper,
        unit_lower,
        right,
        block_modes,
        adjoint=True,
    )
    return SmallDenseValidation(
        maximum_y_frequency=SMALL_MAXIMUM_Y_FREQUENCY,
        maximum_z_frequency=SMALL_MAXIMUM_Z_FREQUENCY,
        high_dimension=222,
        block_count=3,
        block_matrix_relative_frobenius_defect=_relative_frobenius(block_high, dense_high),
        low_low_relative_frobenius_defect=_relative_frobenius(
            low_low,
            dense.matrix[np.ix_(low_indices, low_indices)],
        ),
        low_high_relative_frobenius_defect=_relative_frobenius(
            low_high,
            dense.matrix[np.ix_(low_indices, high_indices)],
        ),
        high_low_relative_frobenius_defect=_relative_frobenius(
            high_low,
            dense.matrix[np.ix_(high_indices, low_indices)],
        ),
        primal_relative_residual=_relative_frobenius(
            np.asarray(dense_high @ primal, dtype=np.complex128),
            right,
        ),
        adjoint_relative_residual=_relative_frobenius(
            np.asarray(dense_high.conjugate().T @ dual, dtype=np.complex128),
            right,
        ),
    )


def _operator_norm(values: ComplexMatrix) -> float:
    return float(np.linalg.svd(values, compute_uv=False)[0])


def _weighted_operator_norm(values: ComplexMatrix, modes: IntegerMatrix) -> float:
    gaps = modes[:, 0].astype(np.float64) ** 2
    gaps += modes[:, 1].astype(np.float64) ** 2
    gaps -= b234.SPECTRAL_VALUE
    if np.any(gaps <= 0.0):
        raise ArithmeticError("the B245 weighted residual escaped the high space")
    return _operator_norm(values / np.sqrt(gaps)[:, None])


def _exterior_residual(
    maximum_y_frequency: int,
    modes: tuple[PlanarMode, ...],
    graph: ComplexMatrix,
) -> tuple[ComplexMatrix, IntegerMatrix]:
    configuration = b241.canonical_configuration()
    profile = b234._profile_samples(b234.deep_configuration(), VERTICAL_GRID)
    action = b235.apply_fft_resolved_adjoint(
        configuration,
        profile.coefficients,
        modes,
        graph,
        maximum_y_frequency + HORIZONTAL_PADDING,
    )
    output_y = action.output_y_frequencies[:, None]
    output_z = action.vertical_frequencies[None, :]
    exterior = (np.abs(output_y) > maximum_y_frequency) | (np.abs(output_z) > MAXIMUM_Z_FREQUENCY)
    exterior_values = np.asarray(-action.coefficients[exterior, :], dtype=np.complex128)
    exterior_modes = np.column_stack(
        (
            np.broadcast_to(output_y, exterior.shape)[exterior],
            np.broadcast_to(output_z, exterior.shape)[exterior],
        )
    )
    return exterior_values, np.asarray(exterior_modes, dtype=np.int64)


def _float_rows(
    values: np.ndarray[tuple[int, int], np.dtype[np.float64]],
) -> tuple[tuple[float, ...], ...]:
    return tuple(tuple(float(value) for value in row) for row in values)


def _cutoff_row(
    maximum_y_frequency: int,
    previous_modes: tuple[PlanarMode, ...] | None,
    previous_primal_response: ComplexMatrix | None,
    previous_dual_response: ComplexMatrix | None,
    previous_schur: ComplexMatrix | None,
    previous_near_null: np.ndarray[tuple[int], np.dtype[np.complex128]] | None,
) -> tuple[
    CutoffRow,
    tuple[PlanarMode, ...],
    ComplexMatrix,
    ComplexMatrix,
    ComplexMatrix,
    np.ndarray[tuple[int], np.dtype[np.complex128]],
]:
    block_modes, diagonal, upper, lower = _assemble_blocks(
        maximum_y_frequency,
        MAXIMUM_Z_FREQUENCY,
    )
    high_modes = tuple(mode for modes in block_modes for mode in modes)
    low_low, low_high, high_low = _assemble_cross_blocks(
        maximum_y_frequency,
        MAXIMUM_Z_FREQUENCY,
        block_modes,
    )
    schur_diagonal, unit_upper, unit_lower = _factor_blocks(diagonal, upper, lower)
    response = _refined_solve(
        diagonal,
        upper,
        lower,
        schur_diagonal,
        unit_upper,
        unit_lower,
        high_low,
        block_modes,
        adjoint=False,
    )
    dual_right = np.asarray(low_high.conjugate().T, dtype=np.complex128)
    dual = _refined_solve(
        diagonal,
        upper,
        lower,
        schur_diagonal,
        unit_upper,
        unit_lower,
        dual_right,
        block_modes,
        adjoint=True,
    )
    primal_residual = np.asarray(
        -high_low + _apply_blocks(diagonal, upper, lower, response, block_modes),
        dtype=np.complex128,
    )
    dual_residual = np.asarray(
        dual_right - _apply_adjoint_blocks(diagonal, upper, lower, dual, block_modes),
        dtype=np.complex128,
    )
    finite_schur = np.asarray(low_low - low_high @ response, dtype=np.complex128)
    corrected_schur = np.asarray(
        finite_schur + dual.conjugate().T @ primal_residual,
        dtype=np.complex128,
    )
    finite_singular = np.asarray(np.linalg.svd(finite_schur, compute_uv=False), dtype=np.float64)
    _, corrected_singular, corrected_right = np.linalg.svd(corrected_schur, full_matrices=False)
    near_null = np.asarray(corrected_right[-1, :].conjugate(), dtype=np.complex128)

    cutoff = b234.CutoffSpec(
        maximum_y_frequency=maximum_y_frequency,
        maximum_z_frequency=MAXIMUM_Z_FREQUENCY,
    )
    modes = b234._mode_census(cutoff)
    mode_index = {mode: index for index, mode in enumerate(modes)}
    low_indices = np.asarray([mode_index[mode] for mode in b233.LOW_MODES], dtype=np.int64)
    low_set = set(int(index) for index in low_indices)
    high_indices = np.asarray(
        [index for index in range(len(modes)) if index not in low_set],
        dtype=np.int64,
    )
    if tuple(modes[int(index)] for index in high_indices) != high_modes:
        raise ArithmeticError("the B245 block and rectangular high-mode orderings differ")
    low_embedding = np.zeros((len(modes), LOW_DIMENSION), dtype=np.complex128)
    low_embedding[low_indices, np.arange(LOW_DIMENSION)] = 1.0
    primal_graph = low_embedding.copy()
    primal_graph[high_indices, :] = -response
    dual_graph = low_embedding.copy()
    dual_graph[high_indices, :] = -dual
    primal_exterior, exterior_modes = _exterior_residual(
        maximum_y_frequency,
        modes,
        primal_graph,
    )
    dual_exterior, dual_exterior_modes = _exterior_residual(
        maximum_y_frequency,
        modes,
        dual_graph,
    )
    if not np.array_equal(exterior_modes, dual_exterior_modes):
        raise ArithmeticError("the B245 primal and dual exterior modes drifted")
    interior_modes = np.asarray(high_modes, dtype=np.int64)
    sampled_modes = np.vstack((interior_modes, exterior_modes))
    primal_sampled = np.vstack((primal_residual, primal_exterior))
    dual_sampled = np.vstack((dual_residual, dual_exterior))
    primal_norm = _operator_norm(primal_sampled)
    dual_norm = _operator_norm(dual_sampled)
    primal_weighted = _weighted_operator_norm(primal_sampled, sampled_modes)
    dual_weighted = _weighted_operator_norm(dual_sampled, sampled_modes)
    horizontal = np.abs(exterior_modes[:, 0]) > maximum_y_frequency
    vertical = ~horizontal
    global_proxy = primal_norm * dual_norm / (b234.BETA * 1.5)
    weighted_proxy = primal_weighted * dual_weighted / b234.BETA
    margin = float(corrected_singular[-1])

    primal_common_change: float | None = None
    dual_common_change: float | None = None
    schur_change: float | None = None
    overlap: float | None = None
    if (
        previous_modes is not None
        and previous_primal_response is not None
        and previous_dual_response is not None
    ):
        current_index = {mode: index for index, mode in enumerate(high_modes)}
        common_current = np.asarray(
            [current_index[mode] for mode in previous_modes],
            dtype=np.int64,
        )
        primal_common_change = _relative_frobenius(
            response[common_current, :],
            previous_primal_response,
        )
        dual_common_change = _relative_frobenius(
            dual[common_current, :],
            previous_dual_response,
        )
    if previous_schur is not None:
        schur_change = _relative_frobenius(corrected_schur, previous_schur)
    if previous_near_null is not None:
        overlap = float(abs(np.vdot(previous_near_null, near_null)))
    row = CutoffRow(
        maximum_y_frequency=maximum_y_frequency,
        maximum_z_frequency=MAXIMUM_Z_FREQUENCY,
        full_dimension=len(modes),
        high_dimension=len(high_modes),
        block_count=len(block_modes),
        maximum_block_dimension=max(len(modes_in_block) for modes_in_block in block_modes),
        block_dimensions=tuple(len(modes_in_block) for modes_in_block in block_modes),
        primal_relative_residual=float(
            np.linalg.norm(primal_residual, ord="fro") / np.linalg.norm(high_low, ord="fro")
        ),
        dual_relative_residual=float(
            np.linalg.norm(dual_residual, ord="fro") / np.linalg.norm(dual_right, ord="fro")
        ),
        finite_singular_values_descending=tuple(float(value) for value in finite_singular),
        corrected_singular_values_descending=tuple(float(value) for value in corrected_singular),
        corrected_schur_real_rows=_float_rows(corrected_schur.real),
        corrected_schur_imaginary_rows=_float_rows(corrected_schur.imag),
        corrected_margin=margin,
        b244_margin_absolute_difference=(
            abs(margin - B244_MARGIN) if maximum_y_frequency == Y_CUTOFFS[0] else None
        ),
        primal_common_response_relative_change=primal_common_change,
        dual_common_response_relative_change=dual_common_change,
        corrected_schur_relative_change=schur_change,
        near_null_low_vector_overlap=overlap,
        primal_sampled_residual_operator_norm=primal_norm,
        dual_sampled_residual_operator_norm=dual_norm,
        primal_weighted_sampled_residual_operator_norm=primal_weighted,
        dual_weighted_sampled_residual_operator_norm=dual_weighted,
        primal_weighted_horizontal_exterior_operator_norm=_weighted_operator_norm(
            primal_exterior[horizontal, :],
            exterior_modes[horizontal, :],
        ),
        dual_weighted_horizontal_exterior_operator_norm=_weighted_operator_norm(
            dual_exterior[horizontal, :],
            exterior_modes[horizontal, :],
        ),
        primal_weighted_vertical_exterior_operator_norm=_weighted_operator_norm(
            primal_exterior[vertical, :],
            exterior_modes[vertical, :],
        ),
        dual_weighted_vertical_exterior_operator_norm=_weighted_operator_norm(
            dual_exterior[vertical, :],
            exterior_modes[vertical, :],
        ),
        sampled_model_global_product_proxy=global_proxy,
        sampled_model_weighted_product_proxy=weighted_proxy,
        sampled_model_weighted_proxy_to_margin_ratio=weighted_proxy / margin,
    )
    return row, high_modes, response, dual, corrected_schur, near_null


@cache
def binary64_continuation() -> NumericalEvidence:
    small = _small_dense_validation()
    rows: list[CutoffRow] = []
    previous_modes: tuple[PlanarMode, ...] | None = None
    previous_primal_response: ComplexMatrix | None = None
    previous_dual_response: ComplexMatrix | None = None
    previous_schur: ComplexMatrix | None = None
    previous_near_null: np.ndarray[tuple[int], np.dtype[np.complex128]] | None = None
    for maximum_y_frequency in Y_CUTOFFS:
        (
            row,
            previous_modes,
            previous_primal_response,
            previous_dual_response,
            previous_schur,
            previous_near_null,
        ) = _cutoff_row(
            maximum_y_frequency,
            previous_modes,
            previous_primal_response,
            previous_dual_response,
            previous_schur,
            previous_near_null,
        )
        rows.append(row)
        LOGGER.info(
            "cutoff_ny=%d high_dimension=%d margin=%.17e weighted_ratio=%.17e",
            maximum_y_frequency,
            row.high_dimension,
            row.corrected_margin,
            row.sampled_model_weighted_proxy_to_margin_ratio,
        )
        gc.collect()
    return NumericalEvidence(
        small_dense_validation=small,
        cutoffs=(rows[0], rows[1], rows[2], rows[3]),
    )


def build_b245_block_schur_continuation() -> B245BlockSchurContinuationReport:
    payload = B245Payload(
        dependencies=DependencyLedger(
            b233_source_sha256=B233_SOURCE_SHA256,
            b234_source_sha256=B234_SOURCE_SHA256,
            b235_source_sha256=B235_SOURCE_SHA256,
            b241_source_sha256=B241_SOURCE_SHA256,
            b244_source_sha256=B244_SOURCE_SHA256,
            b244_commit=B244_COMMIT,
            b244_report_sha256=B244_REPORT_SHA256,
            b244_payload_sha256=B244_PAYLOAD_SHA256,
        ),
        theorem=BlockLDUTheorem(
            horizontal_partition="I_j={3j-1,3j,3j+1}_intersect_[-Ny,Ny]",
            high_mode_set="rectangle_minus_complete_central_3_by_3_square",
            horizontal_shift_set=PLANAR_SHIFTS,
            exact_block_bandwidth=1,
            factorization="B_N=L_block*diag(S_j)*U_block",
            schur_recursion="S_j=A_j-E_j*S_previous_inverse*C_previous",
            pivot_accretivity="real_inner(x,S_j*x)>=3*beta/2*norm(x)^2",
            pivot_inverse_bound="norm(S_j_inverse)<=2/(3*beta)",
            primal_order="forward_L_then_diagonal_S_then_backward_U",
            adjoint_order="forward_U_star_then_diagonal_S_star_then_backward_L_star",
            exterior_rows_excluded_from_factorization=True,
            exact_finite_theorem_proved=True,
        ),
        configuration=ContinuationConfiguration(
            maximum_z_frequency=MAXIMUM_Z_FREQUENCY,
            y_cutoffs=Y_CUTOFFS,
            vertical_grid=VERTICAL_GRID,
            horizontal_padding=HORIZONTAL_PADDING,
            group_width=GROUP_WIDTH,
            refinement_steps=REFINEMENT_STEPS,
            low_dimension=LOW_DIMENSION,
            source_profile="sealed_B234_binary64_profile_arrays",
            arithmetic="binary64_nondirected_reconnaissance",
            residual_evaluation="original_assembled_blocks_not_reconstructed_factors",
        ),
        numerical=binary64_continuation(),
        numerical_sha256=NUMERICAL_SHA256,
        truth=TruthBoundary(
            exact_block_tridiagonal_theorem_proved=True,
            exact_block_ldu_theorem_proved=True,
            shared_factor_adjoint_solve_proved=True,
            dense_reference_reproduced=True,
            retained_and_padded_sampled_residuals_measured=True,
            tested_fixed_nz_horizontal_ladder_completed=True,
            final_horizontal_exterior_subdominant=True,
            finite_horizontal_near_kernel_route_falsified=False,
            binary64_values_directed=False,
            analytic_profile_residuals_directed=False,
            sampled_model_proxy_used_as_analytic_bound=False,
            infinite_cutoff_limit_proved=False,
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
    return B245BlockSchurContinuationReport(
        schema_version="b245-block-schur-continuation-v2",
        verdict=VERDICT,
        payload=payload,
        payload_sha256=digest,
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    arguments = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    report = build_b245_block_schur_continuation()
    arguments.output.write_text(report.model_dump_json(indent=2) + "\n", encoding="utf-8")
    LOGGER.info("wrote %s", arguments.output)


if __name__ == "__main__":
    main()
