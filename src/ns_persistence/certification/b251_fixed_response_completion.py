from __future__ import annotations

import argparse
import hashlib
import logging
import math
from fractions import Fraction
from functools import cache
from multiprocessing import get_context
from pathlib import Path
from typing import Annotated, Literal, Self

import numpy as np
import numpy.typing as npt
from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.certification import b233_periodic_adjoint_feshbach as b233
from ns_persistence.certification import b249_exact_dyadic_trial as b249
from ns_persistence.experiments import b234_heat_layer_adjoint_scout as b234
from ns_persistence.experiments import b245_block_schur_continuation as b245
from ns_persistence.types import Sha256Digest

type ComplexMatrix = npt.NDArray[np.complex128]
type IntegerMatrix = npt.NDArray[np.int64]
type ObjectMatrix = npt.NDArray[np.object_]
type GaussianIntegerMatrix = tuple[ObjectMatrix, ObjectMatrix]
type GaussianRational = tuple[Fraction, Fraction]
type GaussianRationalMatrix = tuple[tuple[GaussianRational, ...], ...]

PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
NonnegativeInteger = Annotated[int, Strict(), Field(ge=0)]
FiniteFloat = Annotated[float, Strict(), Field(allow_inf_nan=False)]
PositiveFloat = Annotated[float, Strict(), Field(gt=0.0, allow_inf_nan=False)]
NonnegativeFloat = Annotated[float, Strict(), Field(ge=0.0, allow_inf_nan=False)]

ROOT = Path(__file__).resolve().parents[3]
PROOF_PATH = ROOT / "proofs/drafts/b251-fixed-response-completion.md"
RESPONSE_PATH = ROOT / "research/runs/b251-fixed-response-completion/b251-response.npy"
REPORT_PATH = ROOT / "research/runs/b251-fixed-response-completion/b251-report.json"

B233_SOURCE_SHA256: Sha256Digest = (
    "558e1b69d5a25b4df6e1ed99d33c9a9ed313ef5d9d4d26ae54c64ea1d65eae1e"
)
B234_SOURCE_SHA256: Sha256Digest = (
    "65becf1463a54ab27080e75ab26fedaf5f1dc4a0794ccd5d1adbfbec231c90b0"
)
B242_SOURCE_SHA256: Sha256Digest = (
    "888bd8a602608ea0172f6116c59d45741e82031160c521e6e2a7152ebafd7db4"
)
B242_REPORT_SHA256: Sha256Digest = (
    "ea5558cb0ce9e56ae7fde6ebf0460b02fefbc2ad218d9bfd6c74392a3bb04ee7"
)
B245_SOURCE_SHA256: Sha256Digest = (
    "cf244c85f9b105012c836b3c292aa1f311aa80c67479f75919c4c8e3ab89ea85"
)
PROOF_SHA256: Sha256Digest = "6b257ac55cc25a626180d19f60f520dd5e1fb1d38ca8378e24439380aa1e36e7"
B247_SOURCE_SHA256: Sha256Digest = (
    "4221cb0cd4f93159cdc49682e481e92fe75d7721a0a2d12b4e58acdbb679fe17"
)
B249_SOURCE_SHA256: Sha256Digest = (
    "028ec5822816872bd7bc8c043972b931e213ac08f22e58da69be320cb4057d8f"
)
B250_SOURCE_SHA256: Sha256Digest = (
    "3ee1d64a9cd3aaf1c9b5c3d6a9a1921a1c0707f08f7556d1d4c1309012095b93"
)
B249_ARCHIVE_SHA256: Sha256Digest = (
    "cd70fe32b4c502ef2d0e1c75cd283c7f8ce9dfc70c4eeb80f609c01341c97688"
)
B250_REPORT_SHA256: Sha256Digest = (
    "4199cd56bb3247333b1b09afa875eeb8921df0ee13ce555143223ff0d11a71ef"
)
RESPONSE_SHA256: Sha256Digest = "0896af337bd5b1251b9f9f6b7394673414a95fccf21a097f7237345dd5d82118"
RESPONSE_RAW_SHA256: Sha256Digest = (
    "af7efa26648f357edce8ccbac96d2962fd9ef971d1807b1d0b9322b1eff20abc"
)
EXACT_SOURCE_CROSS_SHA256: Sha256Digest = (
    "398c6229079a697809788985421c78d79bc97dde33185499b0c4264fb2723fe1"
)
PROFILE_FIXED_SHA256: Sha256Digest = (
    "b5a21311355095064261d7d7d7beb61870456d25d7c7c45d89efb25d931f08bd"
)
PAYLOAD_SHA256: Sha256Digest = "1c3aecd5b47a03a5f490e04541bde862040ba0304bb6712841b4e7546ce9bbac"

SOURCE_DENOMINATOR: Literal[6] = 6
PROFILE_EXPONENT: Literal[-141] = -141
SOURCE_CROSS_INTEGER_WIDTH: Literal[64] = 64
SOURCE_INCIDENCES: Literal[49152] = 49_152
SOURCE_NONZERO_INCIDENCES: Literal[49128] = 49_128
SOURCE_UNIQUE_ROWS: Literal[9216] = 9_216
SOURCE_PROFILE_COEFFICIENTS: Literal[3081] = 3_081
RESPONSE_ROWS: Literal[153] = 153
RESPONSE_COLUMNS: Literal[8] = 8
VERDICT: Literal["FIXED_RESPONSE_COMPLETION_AND_EXACT_SOURCE_CERTIFIED"] = (
    "FIXED_RESPONSE_COMPLETION_AND_EXACT_SOURCE_CERTIFIED"
)

LOGGER = logging.getLogger(__name__)

_QUANTIZED: npt.NDArray[np.int16] | None = None
_EXPONENTS: npt.NDArray[np.int16] | None = None
_ROW_INDEX: dict[tuple[int, int], int] | None = None
_U_MINIMUM_EXPONENTS: IntegerMatrix | None = None
_U_BLOCK_FACTORS: ObjectMatrix | None = None
_PROFILE_FIXED: dict[tuple[int, int], tuple[int, int]] | None = None


class _B251Model(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        validate_default=True,
        revalidate_instances="always",
    )


class DependencyLedger(_B251Model):
    b233_source_sha256: Sha256Digest
    b234_source_sha256: Sha256Digest
    b242_source_sha256: Sha256Digest
    b242_report_sha256: Sha256Digest
    b245_source_sha256: Sha256Digest
    b247_source_sha256: Sha256Digest
    b249_source_sha256: Sha256Digest
    b250_source_sha256: Sha256Digest
    b249_archive_sha256: Sha256Digest
    b250_report_sha256: Sha256Digest
    proof_sha256: Sha256Digest

    @model_validator(mode="after")
    def dependencies_match_runtime(self: Self) -> Self:
        expected = (
            B233_SOURCE_SHA256,
            B234_SOURCE_SHA256,
            B242_SOURCE_SHA256,
            B242_REPORT_SHA256,
            B245_SOURCE_SHA256,
            B247_SOURCE_SHA256,
            B249_SOURCE_SHA256,
            B250_SOURCE_SHA256,
            B249_ARCHIVE_SHA256,
            B250_REPORT_SHA256,
            PROOF_SHA256,
        )
        observed = (
            self.b233_source_sha256,
            self.b234_source_sha256,
            self.b242_source_sha256,
            self.b242_report_sha256,
            self.b245_source_sha256,
            self.b247_source_sha256,
            self.b249_source_sha256,
            self.b250_source_sha256,
            self.b249_archive_sha256,
            self.b250_report_sha256,
            self.proof_sha256,
        )
        if observed != expected:
            raise ValueError("the B251 dependency ledger drifted")
        runtime_paths = (
            ROOT / "src/ns_persistence/certification/b233_periodic_adjoint_feshbach.py",
            ROOT / "src/ns_persistence/experiments/b234_heat_layer_adjoint_scout.py",
            ROOT / "src/ns_persistence/certification/b242_retained_grid_operator_enclosure.py",
            ROOT / "research/runs/b242-retained-grid-operator-enclosure/b242-certificate.json",
            ROOT / "src/ns_persistence/experiments/b245_block_schur_continuation.py",
            ROOT / "src/ns_persistence/certification/b247_normal_energy_variational.py",
            ROOT / "src/ns_persistence/certification/b249_exact_dyadic_trial.py",
            ROOT / "src/ns_persistence/certification/b250_exact_trial_injectivity.py",
            b249.TRIAL_PATH,
            ROOT / "research/runs/b250-exact-trial-injectivity/b250-report.json",
            PROOF_PATH,
        )
        runtime = tuple(_sha256(path) for path in runtime_paths)
        if runtime != expected:
            raise ValueError("the B251 runtime dependency bytes drifted")
        return self


class CompletionTheorem(_B251Model):
    normal_operator: Literal["H=beta^2*I+T_star*T"]
    arbitrary_response: Literal["g=V*X_for_any_frozen_X"]
    square_identity: Literal[
        "f_star*H^-1*f-f_star*g-g_star*f+g_star*H*g=(H^-1/2*f-H^1/2*g)_star*(H^-1/2*f-H^1/2*g)"
    ]
    lower_matrix: Literal[
        "L_X=beta*(D_P+C_star*X+X_star*C-beta^2*Y_star*D_Q*Y-(A_q*Y)_star*D_Q^-1*(A_q*Y))"
    ]
    solve_required_for_validity: Literal[False]
    trial_injectivity_required_for_validity: Literal[False]
    directed_positive_L_X_implies_current_adjoint_invertible: Literal[True]


class ResponseWitness(_B251Model):
    path: Literal["research/runs/b251-fixed-response-completion/b251-response.npy"]
    shape: tuple[Literal[153], Literal[8]]
    dtype: Literal["<c16"]
    file_sha256: Sha256Digest
    raw_c_order_sha256: Sha256Digest
    entries_interpreted_as_exact_gaussian_dyadics: Literal[True]
    selected_by_single_thread_binary_head_solve: Literal[True]
    solve_used_only_for_discovery: Literal[True]
    nondirected_spectral_norm: PositiveFloat
    nondirected_inverse_completion_final_difference: PositiveFloat
    nondirected_inverse_lower_minimum: PositiveFloat
    nondirected_completion_lower_minimum: PositiveFloat

    @model_validator(mode="after")
    def response_matches_runtime(self: Self) -> Self:
        response = _response()
        if self.file_sha256 != RESPONSE_SHA256 or self.file_sha256 != _sha256(RESPONSE_PATH):
            raise ValueError("the B251 response file hash drifted")
        if self.raw_c_order_sha256 != RESPONSE_RAW_SHA256:
            raise ValueError("the B251 response raw hash drifted")
        if _array_sha256(response) != self.raw_c_order_sha256:
            raise ValueError("the B251 response raw bytes drifted")
        return self


class ExactSourceCross(_B251Model):
    definition: Literal["C_J=U_star*K_J"]
    sign_convention: Literal["K_J=positive_i_times_multiplier_times_binary_profile"]
    dimensions: tuple[Literal[153], Literal[8]]
    denominator: Literal[6]
    profile_exponent: Literal[-141]
    trial_minimum_exponent_lower: Literal[-62]
    trial_minimum_exponent_upper: Literal[-22]
    real_numerator_maximum_bits: Literal[201]
    imaginary_numerator_maximum_bits: Literal[203]
    source_incidences: Literal[49152]
    nonzero_source_incidences: Literal[49128]
    unique_archive_rows: Literal[9216]
    profile_coefficient_count: Literal[3081]
    profile_vertical_shift_lower: Literal[-513]
    profile_vertical_shift_upper: Literal[513]
    integer_width_bytes: Literal[64]
    profile_fixed_sha256: Sha256Digest
    canonical_sha256: Sha256Digest
    exact_linear_completion_sha256: Sha256Digest
    reconstructed_nondirected_norm: PositiveFloat
    maximum_difference_from_b249_blas: PositiveFloat
    independent_reconstruction_returned_go: Literal[True]

    @model_validator(mode="after")
    def exact_cross_reconstructs(self: Self) -> Self:
        real, imaginary, exponents = exact_source_cross()
        if self.profile_fixed_sha256 != PROFILE_FIXED_SHA256:
            raise ValueError("the B251 exact profile identity drifted")
        if self.profile_fixed_sha256 != _profile_fixed_digest():
            raise ValueError("the B251 exact profile bytes drifted")
        if self.canonical_sha256 != _source_cross_digest(real, imaginary, exponents):
            raise ValueError("the B251 exact source-cross hash drifted")
        if self.canonical_sha256 != EXACT_SOURCE_CROSS_SHA256:
            raise ValueError("the B251 exact source-cross identity drifted")
        if self.exact_linear_completion_sha256 != _linear_completion_digest(
            real,
            imaginary,
            exponents,
            _response(),
        ):
            raise ValueError("the B251 exact linear-completion hash drifted")
        return self


class B249AnalyticPreflightCorrection(_B251Model):
    coefficient_window: Literal[768]
    first_moment_common_denominator: Literal[1000000000000000000000000000000]
    first_moment_numerators: tuple[
        Literal[2906759737854785],
        Literal[147020328462],
        Literal[2902274994273088],
    ]
    correct_shift_divisors: tuple[Literal[1], Literal[2], Literal[3]]
    erroneous_shift_divisors: tuple[Literal[1], Literal[2], Literal[30]]
    correct_aggregate_numerator: Literal[1452846842291267]
    correct_aggregate_denominator: Literal[375000000000000000000000000000]
    erroneous_aggregate_numerator: Literal[5631704527177723]
    erroneous_aggregate_denominator: Literal[1875000000000000000000000000000]
    corrected_nondirected_action_error: PositiveFloat
    corrected_nondirected_metric_error: PositiveFloat
    corrected_fixed_response_allowance: PositiveFloat
    b249_exact_archive_affected: Literal[False]
    b250_exact_coercivity_affected: Literal[False]
    b252_must_recompute_directed_bridge: Literal[True]

    @model_validator(mode="after")
    def exact_divisor_correction_reconstructs(self: Self) -> Self:
        moments = tuple(
            Fraction(numerator, self.first_moment_common_denominator)
            for numerator in self.first_moment_numerators
        )
        correct = sum(
            (
                moment / divisor
                for moment, divisor in zip(moments, self.correct_shift_divisors, strict=True)
            ),
            start=Fraction(),
        )
        erroneous = sum(
            (
                moment / divisor
                for moment, divisor in zip(moments, self.erroneous_shift_divisors, strict=True)
            ),
            start=Fraction(),
        )
        expected_correct = Fraction(
            self.correct_aggregate_numerator,
            self.correct_aggregate_denominator,
        )
        expected_erroneous = Fraction(
            self.erroneous_aggregate_numerator,
            self.erroneous_aggregate_denominator,
        )
        if correct != expected_correct or erroneous != expected_erroneous:
            raise ValueError("the B251 B249 first-moment correction drifted")
        if correct <= erroneous:
            raise ValueError("the B251 corrected first moment must exceed the erroneous one")
        return self


class DirectedActionPilot(_B251Model):
    arithmetic: Literal[
        "longdouble_center_radius_fft_with_b242_root_intervals_and_bounded_blas_reductions"
    ]
    proof_evidence: Literal[False]
    response_maximum_radius: PositiveFloat
    raw_action_maximum_radius: PositiveFloat
    action_gram_maximum_entry_radius: PositiveFloat
    action_gram_maximum_radius_row_sum: PositiveFloat
    diffusion_gram_maximum_radius_row_sum: PositiveFloat
    action_final_scale_contribution: PositiveFloat
    diffusion_final_scale_contribution: PositiveFloat
    final_center_minimum: PositiveFloat
    wall_seconds: PositiveFloat
    maximum_resident_kib: PositiveInteger
    process_swaps: Literal[0]
    full_action_complex_entries: Literal[106185366]
    fixed_response_action_complex_entries: Literal[5552176]
    action_entry_reduction_factor: PositiveFloat

    @model_validator(mode="after")
    def pilot_relations_hold(self: Self) -> Self:
        if self.action_entry_reduction_factor != (
            self.full_action_complex_entries / self.fixed_response_action_complex_entries
        ):
            raise ValueError("the B251 action reduction factor drifted")
        if not math.isclose(
            self.action_final_scale_contribution,
            1.0e-8 * self.action_gram_maximum_radius_row_sum,
            rel_tol=1.0e-15,
            abs_tol=0.0,
        ):
            raise ValueError("the B251 pilot action scaling drifted")
        if not math.isclose(
            self.diffusion_final_scale_contribution,
            1.0e-24 * self.diffusion_gram_maximum_radius_row_sum,
            rel_tol=1.0e-15,
            abs_tol=0.0,
        ):
            raise ValueError("the B251 pilot diffusion scaling drifted")
        return self


class TruthBoundary(_B251Model):
    completion_lower_theorem_proved: Literal[True]
    inverse_removed_from_promotion_gate: Literal[True]
    exact_binary_head_source_cross_proved: Literal[True]
    response_witness_frozen_as_exact_dyadics: Literal[True]
    directed_action_pilot_used_as_proof: Literal[False]
    finite_head_action_gram_directed: Literal[False]
    analytic_profile_bridge_directed_for_fixed_response: Literal[False]
    final_eight_by_eight_matrix_positive: Literal[False]
    current_adjoint_kernel_decided: Literal[False]
    external_source_compatibility_decided: Literal[False]
    stationary_root_constructed: Literal[False]
    trajectory_controlled: Literal[False]
    navier_stokes_regularity_proved: Literal[False]
    clay_problem_solved: Literal[False]
    literature_novelty_claimed: Literal[False]


class B251Payload(_B251Model):
    dependencies: DependencyLedger
    theorem: CompletionTheorem
    response: ResponseWitness
    source_cross: ExactSourceCross
    b249_correction: B249AnalyticPreflightCorrection
    pilot: DirectedActionPilot
    truth: TruthBoundary

    @model_validator(mode="after")
    def payload_is_frozen(self: Self) -> Self:
        observed = hashlib.sha256(self.model_dump_json().encode()).hexdigest()
        if observed != PAYLOAD_SHA256:
            raise ValueError("the B251 frozen payload identity drifted")
        return self


class B251FixedResponseCompletionReport(_B251Model):
    schema_version: Literal["b251-fixed-response-completion-v1"]
    verdict: Literal["FIXED_RESPONSE_COMPLETION_AND_EXACT_SOURCE_CERTIFIED"]
    payload: B251Payload
    payload_sha256: Sha256Digest

    @model_validator(mode="after")
    def digest_reconstructs(self: Self) -> Self:
        observed = hashlib.sha256(self.payload.model_dump_json().encode()).hexdigest()
        if observed != self.payload_sha256:
            raise ValueError("the B251 payload digest does not reconstruct")
        return self


def _sha256(path: Path) -> Sha256Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _array_sha256(array: npt.NDArray[np.generic]) -> Sha256Digest:
    return hashlib.sha256(np.ascontiguousarray(array).tobytes()).hexdigest()


@cache
def _response() -> ComplexMatrix:
    response = np.load(RESPONSE_PATH, allow_pickle=False)
    if response.shape != (RESPONSE_ROWS, RESPONSE_COLUMNS) or response.dtype.str != "<c16":
        raise ValueError("the B251 response shape or dtype drifted")
    return np.asarray(response, dtype=np.complex128)


def _binary_exponent(value: float) -> int:
    if value == 0.0:
        return 0
    _, denominator = value.as_integer_ratio()
    return -(denominator.bit_length() - 1)


def _at_exponent(value: float, exponent: int) -> int:
    if value == 0.0:
        return 0
    numerator, denominator = value.as_integer_ratio()
    value_exponent = -(denominator.bit_length() - 1)
    return numerator << (value_exponent - exponent)


def _initialize_exact_source() -> None:
    global _QUANTIZED
    global _EXPONENTS
    global _ROW_INDEX
    global _U_MINIMUM_EXPONENTS
    global _U_BLOCK_FACTORS
    global _PROFILE_FIXED

    with np.load(b249.TRIAL_PATH, allow_pickle=False) as archive:
        _QUANTIZED = np.asarray(archive["quantized"])
        _EXPONENTS = np.asarray(archive["scale_exponents"])
        modes = np.asarray(archive["modes"])
    _ROW_INDEX = {(int(mode[0]), int(mode[1])): row for row, mode in enumerate(modes)}
    _U_MINIMUM_EXPONENTS = np.min(_EXPONENTS, axis=0).astype(np.int64)
    _U_BLOCK_FACTORS = np.empty(_EXPONENTS.shape, dtype=object)
    for block in range(_EXPONENTS.shape[0]):
        for column in range(_EXPONENTS.shape[1]):
            shift = int(_EXPONENTS[block, column] - _U_MINIMUM_EXPONENTS[column])
            _U_BLOCK_FACTORS[block, column] = 1 << shift

    profile = b234._profile_samples(b234.deep_configuration(), b245.VERTICAL_GRID)
    coefficients: dict[tuple[int, int], complex] = {}
    for _, low_z in b233.LOW_MODES:
        for planar_shift in b245.PLANAR_SHIFTS:
            for output_z in range(-b249.INPUT_Z_CUTOFF, b249.INPUT_Z_CUTOFF + 1):
                vertical_shift = output_z - low_z
                key = abs(planar_shift), vertical_shift
                coefficients[key] = complex(
                    profile.coefficients[key[0]][vertical_shift % b245.VERTICAL_GRID]
                )
    component_exponents = [
        _binary_exponent(component)
        for coefficient in coefficients.values()
        for component in (coefficient.real, coefficient.imag)
        if component != 0.0
    ]
    if min(component_exponents) != PROFILE_EXPONENT:
        raise ValueError("the B251 binary profile common exponent drifted")
    _PROFILE_FIXED = {
        key: (
            _at_exponent(coefficient.real, PROFILE_EXPONENT),
            _at_exponent(coefficient.imag, PROFILE_EXPONENT),
        )
        for key, coefficient in coefficients.items()
    }
    if len(_PROFILE_FIXED) != SOURCE_PROFILE_COEFFICIENTS:
        raise ValueError("the B251 exact profile coefficient count drifted")
    vertical_shifts = tuple(vertical_shift for _, vertical_shift in _PROFILE_FIXED)
    if min(vertical_shifts) != -513 or max(vertical_shifts) != 513:
        raise ValueError("the B251 exact profile shift window drifted")


def _profile_fixed_digest() -> Sha256Digest:
    _initialize_exact_source()
    if _PROFILE_FIXED is None:
        raise RuntimeError("the B251 exact profile was not initialized")
    digest = hashlib.sha256(b"B251-exact-profile-fixed-v1\0")
    for (profile, vertical_shift), (real, imaginary) in sorted(_PROFILE_FIXED.items()):
        digest.update(profile.to_bytes(2, "big", signed=True))
        digest.update(vertical_shift.to_bytes(2, "big", signed=True))
        digest.update(real.to_bytes(32, "big", signed=True))
        digest.update(imaginary.to_bytes(32, "big", signed=True))
    return digest.hexdigest()


def _source_row_inventory() -> tuple[int, int, int]:
    _initialize_exact_source()
    if _ROW_INDEX is None or _PROFILE_FIXED is None:
        raise RuntimeError("the B251 exact-source row index was not initialized")
    incidences = 0
    nonzero_incidences = 0
    unique_rows: set[int] = set()
    for low_y, low_z in b233.LOW_MODES:
        for planar_shift in b245.PLANAR_SHIFTS:
            output_y = low_y + planar_shift
            for output_z in range(-b249.INPUT_Z_CUTOFF, b249.INPUT_Z_CUTOFF + 1):
                row = _ROW_INDEX.get((output_y, output_z))
                if row is not None:
                    incidences += 1
                    unique_rows.add(row)
                    vertical_shift = output_z - low_z
                    multiplier_times_six = (
                        SOURCE_DENOMINATOR
                        * (low_z * planar_shift - low_y * vertical_shift)
                        // planar_shift
                    )
                    profile = _PROFILE_FIXED[(abs(planar_shift), vertical_shift)]
                    if multiplier_times_six != 0 and profile != (0, 0):
                        nonzero_incidences += 1
    return incidences, nonzero_incidences, len(unique_rows)


def _source_low_column(low_column: int) -> tuple[list[int], list[int]]:
    if (
        _QUANTIZED is None
        or _ROW_INDEX is None
        or _U_BLOCK_FACTORS is None
        or _PROFILE_FIXED is None
    ):
        raise RuntimeError("the B251 exact-source worker was not initialized")
    low_y, low_z = b233.LOW_MODES[low_column]
    real_sum = np.zeros(RESPONSE_ROWS, dtype=object)
    imaginary_sum = np.zeros(RESPONSE_ROWS, dtype=object)
    for planar_shift in b245.PLANAR_SHIFTS:
        output_y = low_y + planar_shift
        row_indices: list[int] = []
        k_real: list[int] = []
        k_imaginary: list[int] = []
        for output_z in range(-b249.INPUT_Z_CUTOFF, b249.INPUT_Z_CUTOFF + 1):
            row = _ROW_INDEX.get((output_y, output_z))
            if row is None:
                continue
            vertical_shift = output_z - low_z
            profile_real, profile_imaginary = _PROFILE_FIXED[(abs(planar_shift), vertical_shift)]
            multiplier_times_six = (
                SOURCE_DENOMINATOR * (low_z * planar_shift - low_y * vertical_shift) // planar_shift
            )
            row_indices.append(row)
            k_real.append(-multiplier_times_six * profile_imaginary)
            k_imaginary.append(multiplier_times_six * profile_real)

        rows = np.asarray(row_indices, dtype=np.int64)
        factors = _U_BLOCK_FACTORS[rows // b249.BLOCK_ROWS, :]
        trial_real = _QUANTIZED[rows, :, 0].astype(object) * factors
        trial_imaginary = _QUANTIZED[rows, :, 1].astype(object) * factors
        kr = np.asarray(k_real, dtype=object)[:, None]
        ki = np.asarray(k_imaginary, dtype=object)[:, None]
        real_sum += np.sum(trial_real * kr + trial_imaginary * ki, axis=0)
        imaginary_sum += np.sum(trial_real * ki - trial_imaginary * kr, axis=0)
    return [int(value) for value in real_sum], [int(value) for value in imaginary_sum]


@cache
def exact_source_cross() -> tuple[ObjectMatrix, ObjectMatrix, IntegerMatrix]:
    _initialize_exact_source()
    if _U_MINIMUM_EXPONENTS is None:
        raise RuntimeError("the B251 exact-source exponents were not initialized")
    with get_context("fork").Pool(processes=RESPONSE_COLUMNS) as pool:
        columns = pool.map(_source_low_column, range(RESPONSE_COLUMNS))
    real = np.empty((RESPONSE_ROWS, RESPONSE_COLUMNS), dtype=object)
    imaginary = np.empty_like(real)
    for low_column, (real_values, imaginary_values) in enumerate(columns):
        real[:, low_column] = real_values
        imaginary[:, low_column] = imaginary_values
    exponents = np.asarray(_U_MINIMUM_EXPONENTS, dtype=np.int64)
    incidences, nonzero_incidences, unique_rows = _source_row_inventory()
    real_bits = max(abs(int(value)).bit_length() for value in real.flat)
    imaginary_bits = max(abs(int(value)).bit_length() for value in imaginary.flat)
    if (
        int(np.min(exponents)),
        int(np.max(exponents)),
        real_bits,
        imaginary_bits,
        incidences,
        nonzero_incidences,
        unique_rows,
    ) != (
        -62,
        -22,
        201,
        203,
        SOURCE_INCIDENCES,
        SOURCE_NONZERO_INCIDENCES,
        SOURCE_UNIQUE_ROWS,
    ):
        raise ValueError("the B251 exact source inventory drifted")
    return real, imaginary, exponents


def _source_cross_digest(
    real: ObjectMatrix,
    imaginary: ObjectMatrix,
    exponents: IntegerMatrix,
) -> Sha256Digest:
    encoded = bytearray(b"B251-exact-binary-source-cross-v1\0")
    encoded.extend(PROFILE_EXPONENT.to_bytes(2, "big", signed=True))
    for exponent in exponents:
        encoded.extend(int(exponent).to_bytes(2, "big", signed=True))
    for trial_column in range(RESPONSE_ROWS):
        for low_column in range(RESPONSE_COLUMNS):
            encoded.extend(
                int(real[trial_column, low_column]).to_bytes(
                    SOURCE_CROSS_INTEGER_WIDTH,
                    "big",
                    signed=True,
                )
            )
            encoded.extend(
                int(imaginary[trial_column, low_column]).to_bytes(
                    SOURCE_CROSS_INTEGER_WIDTH,
                    "big",
                    signed=True,
                )
            )
    return hashlib.sha256(encoded).hexdigest()


def _power_of_two(exponent: int) -> Fraction:
    if exponent >= 0:
        return Fraction(1 << exponent)
    return Fraction(1, 1 << -exponent)


def _complex_multiply(left: GaussianRational, right: GaussianRational) -> GaussianRational:
    return (
        left[0] * right[0] - left[1] * right[1],
        left[0] * right[1] + left[1] * right[0],
    )


def _linear_completion(
    real: ObjectMatrix,
    imaginary: ObjectMatrix,
    exponents: IntegerMatrix,
    response: ComplexMatrix,
) -> GaussianRationalMatrix:
    rows: list[tuple[GaussianRational, ...]] = []
    for source_column in range(RESPONSE_COLUMNS):
        row: list[GaussianRational] = []
        for response_column in range(RESPONSE_COLUMNS):
            total = Fraction(), Fraction()
            for trial_column in range(RESPONSE_ROWS):
                scale = _power_of_two(int(exponents[trial_column]) + PROFILE_EXPONENT)
                source = (
                    Fraction(int(real[trial_column, source_column])) * scale / SOURCE_DENOMINATOR,
                    -Fraction(int(imaginary[trial_column, source_column]))
                    * scale
                    / SOURCE_DENOMINATOR,
                )
                response_value = response[trial_column, response_column]
                response_exact = (
                    Fraction.from_float(float(response_value.real)),
                    Fraction.from_float(float(response_value.imag)),
                )
                product = _complex_multiply(source, response_exact)
                total = total[0] + product[0], total[1] + product[1]
            row.append(total)
        rows.append(tuple(row))
    return tuple(rows)


def _linear_completion_digest(
    real: ObjectMatrix,
    imaginary: ObjectMatrix,
    exponents: IntegerMatrix,
    response: ComplexMatrix,
) -> Sha256Digest:
    digest = hashlib.sha256(b"B251-exact-linear-completion-v1\0")
    for row in _linear_completion(real, imaginary, exponents, response):
        for real_value, imaginary_value in row:
            digest.update(
                (
                    f"{real_value.numerator}/{real_value.denominator},"
                    f"{imaginary_value.numerator}/{imaginary_value.denominator}\n"
                ).encode()
            )
    return digest.hexdigest()


def _payload() -> B251Payload:
    real, imaginary, exponents = exact_source_cross()
    linear_digest = _linear_completion_digest(real, imaginary, exponents, _response())
    return B251Payload(
        dependencies=DependencyLedger(
            b233_source_sha256=B233_SOURCE_SHA256,
            b234_source_sha256=B234_SOURCE_SHA256,
            b242_source_sha256=B242_SOURCE_SHA256,
            b242_report_sha256=B242_REPORT_SHA256,
            b245_source_sha256=B245_SOURCE_SHA256,
            b247_source_sha256=B247_SOURCE_SHA256,
            b249_source_sha256=B249_SOURCE_SHA256,
            b250_source_sha256=B250_SOURCE_SHA256,
            b249_archive_sha256=B249_ARCHIVE_SHA256,
            b250_report_sha256=B250_REPORT_SHA256,
            proof_sha256=PROOF_SHA256,
        ),
        theorem=CompletionTheorem(
            normal_operator="H=beta^2*I+T_star*T",
            arbitrary_response="g=V*X_for_any_frozen_X",
            square_identity=(
                "f_star*H^-1*f-f_star*g-g_star*f+g_star*H*g="
                "(H^-1/2*f-H^1/2*g)_star*(H^-1/2*f-H^1/2*g)"
            ),
            lower_matrix=(
                "L_X=beta*(D_P+C_star*X+X_star*C-beta^2*Y_star*D_Q*Y-(A_q*Y)_star*D_Q^-1*(A_q*Y))"
            ),
            solve_required_for_validity=False,
            trial_injectivity_required_for_validity=False,
            directed_positive_L_X_implies_current_adjoint_invertible=True,
        ),
        response=ResponseWitness(
            path="research/runs/b251-fixed-response-completion/b251-response.npy",
            shape=(RESPONSE_ROWS, RESPONSE_COLUMNS),
            dtype="<c16",
            file_sha256=RESPONSE_SHA256,
            raw_c_order_sha256=RESPONSE_RAW_SHA256,
            entries_interpreted_as_exact_gaussian_dyadics=True,
            selected_by_single_thread_binary_head_solve=True,
            solve_used_only_for_discovery=True,
            nondirected_spectral_norm=13.799369631565202,
            nondirected_inverse_completion_final_difference=7.0816182530810039e-22,
            nondirected_inverse_lower_minimum=1.3245012774003493e-10,
            nondirected_completion_lower_minimum=1.3245012774018703e-10,
        ),
        source_cross=ExactSourceCross(
            definition="C_J=U_star*K_J",
            sign_convention="K_J=positive_i_times_multiplier_times_binary_profile",
            dimensions=(RESPONSE_ROWS, RESPONSE_COLUMNS),
            denominator=SOURCE_DENOMINATOR,
            profile_exponent=PROFILE_EXPONENT,
            trial_minimum_exponent_lower=-62,
            trial_minimum_exponent_upper=-22,
            real_numerator_maximum_bits=201,
            imaginary_numerator_maximum_bits=203,
            source_incidences=SOURCE_INCIDENCES,
            nonzero_source_incidences=SOURCE_NONZERO_INCIDENCES,
            unique_archive_rows=SOURCE_UNIQUE_ROWS,
            profile_coefficient_count=SOURCE_PROFILE_COEFFICIENTS,
            profile_vertical_shift_lower=-513,
            profile_vertical_shift_upper=513,
            integer_width_bytes=SOURCE_CROSS_INTEGER_WIDTH,
            profile_fixed_sha256=PROFILE_FIXED_SHA256,
            canonical_sha256=EXACT_SOURCE_CROSS_SHA256,
            exact_linear_completion_sha256=linear_digest,
            reconstructed_nondirected_norm=13.804608751439313,
            maximum_difference_from_b249_blas=3.8243920066937856e-14,
            independent_reconstruction_returned_go=True,
        ),
        b249_correction=B249AnalyticPreflightCorrection(
            coefficient_window=768,
            first_moment_common_denominator=1_000_000_000_000_000_000_000_000_000_000,
            first_moment_numerators=(
                2_906_759_737_854_785,
                147_020_328_462,
                2_902_274_994_273_088,
            ),
            correct_shift_divisors=(1, 2, 3),
            erroneous_shift_divisors=(1, 2, 30),
            correct_aggregate_numerator=1_452_846_842_291_267,
            correct_aggregate_denominator=375_000_000_000_000_000_000_000_000_000,
            erroneous_aggregate_numerator=5_631_704_527_177_723,
            erroneous_aggregate_denominator=1_875_000_000_000_000_000_000_000_000_000,
            corrected_nondirected_action_error=8.4980912135e-8,
            corrected_nondirected_metric_error=1.7191862569e-7,
            corrected_fixed_response_allowance=3.4701763554824944e-13,
            b249_exact_archive_affected=False,
            b250_exact_coercivity_affected=False,
            b252_must_recompute_directed_bridge=True,
        ),
        pilot=DirectedActionPilot(
            arithmetic=(
                "longdouble_center_radius_fft_with_b242_root_intervals_and_bounded_blas_reductions"
            ),
            proof_evidence=False,
            response_maximum_radius=1.965798e-11,
            raw_action_maximum_radius=1.046762e-9,
            action_gram_maximum_entry_radius=1.407605e-9,
            action_gram_maximum_radius_row_sum=8.350910e-9,
            diffusion_gram_maximum_radius_row_sum=2.173702e1,
            action_final_scale_contribution=8.350910e-17,
            diffusion_final_scale_contribution=2.173702e-23,
            final_center_minimum=1.3245012774007055e-10,
            wall_seconds=113.10,
            maximum_resident_kib=9_107_148,
            process_swaps=0,
            full_action_complex_entries=106_185_366,
            fixed_response_action_complex_entries=5_552_176,
            action_entry_reduction_factor=19.125,
        ),
        truth=TruthBoundary(
            completion_lower_theorem_proved=True,
            inverse_removed_from_promotion_gate=True,
            exact_binary_head_source_cross_proved=True,
            response_witness_frozen_as_exact_dyadics=True,
            directed_action_pilot_used_as_proof=False,
            finite_head_action_gram_directed=False,
            analytic_profile_bridge_directed_for_fixed_response=False,
            final_eight_by_eight_matrix_positive=False,
            current_adjoint_kernel_decided=False,
            external_source_compatibility_decided=False,
            stationary_root_constructed=False,
            trajectory_controlled=False,
            navier_stokes_regularity_proved=False,
            clay_problem_solved=False,
            literature_novelty_claimed=False,
        ),
    )


def build_b251_fixed_response_completion() -> B251FixedResponseCompletionReport:
    payload = _payload()
    payload_sha256 = hashlib.sha256(payload.model_dump_json().encode()).hexdigest()
    return B251FixedResponseCompletionReport(
        schema_version="b251-fixed-response-completion-v1",
        verdict=VERDICT,
        payload=payload,
        payload_sha256=payload_sha256,
    )


def write_report(path: Path = REPORT_PATH) -> B251FixedResponseCompletionReport:
    report = build_b251_fixed_response_completion()
    path.write_text(report.model_dump_json(indent=2) + "\n", encoding="utf-8")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the B251 fixed-response report")
    parser.add_argument("output", nargs="?", type=Path, default=REPORT_PATH)
    arguments = parser.parse_args()
    write_report(arguments.output)
    LOGGER.info("wrote B251 report to %s", arguments.output)


if __name__ == "__main__":
    main()
