from __future__ import annotations

import argparse
import hashlib
import logging
import math
import multiprocessing as mp
import struct
from functools import cache
from pathlib import Path
from typing import Annotated, Literal, Self

import numpy as np
import numpy.typing as npt
from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.types import Sha256Digest

type GaussianResidue = tuple[NonnegativeInteger, NonnegativeInteger]
type ExactUpperTriangle = tuple[tuple[int, ...], tuple[int, ...]]
type BlockGramTensor = npt.NDArray[np.int64]
type GramName = Literal["one", "n2", "m2", "dq"]
type GramFormula = Literal["U_star_U", "nU_star_nU", "mU_star_mU", "U_star_DQ_U"]
type IntegerArray = npt.NDArray[np.integer]
type Int16Matrix = npt.NDArray[np.int16]
type Int16Tensor = npt.NDArray[np.int16]
type Int64Matrix = npt.NDArray[np.int64]
type Int64Vector = npt.NDArray[np.int64]
type ObjectMatrix = npt.NDArray[np.object_]
type NonnegativeInteger = Annotated[int, Strict(), Field(ge=0)]
type PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
type Prime = Annotated[int, Strict(), Field(gt=2)]
type RowIndex = Annotated[int, Strict(), Field(ge=0)]
type SignedInteger = Annotated[int, Strict()]

ROOT = Path(__file__).resolve().parents[3]
PROOF_PATH = ROOT / "proofs/drafts/b250-exact-trial-injectivity.md"
REPORT_PATH = ROOT / "research/runs/b250-exact-trial-injectivity/b250-report.json"
B249_SOURCE_PATH = ROOT / "src/ns_persistence/certification/b249_exact_dyadic_trial.py"
B249_REPORT_PATH = ROOT / "research/runs/b249-directed-compact-trial/b249-report.json"
B249_ARCHIVE_PATH = ROOT / "research/runs/b249-directed-compact-trial/b249-trial.npz"
PRECONDITIONER_PATH = ROOT / "research/runs/b250-exact-trial-injectivity/b250-preconditioner.npy"
B249_SOURCE_SHA256: Sha256Digest = (
    "028ec5822816872bd7bc8c043972b931e213ac08f22e58da69be320cb4057d8f"
)
B249_REPORT_SHA256: Sha256Digest = (
    "c893025206979477cd84454f7dd56cc6eb64c8b5f505a2d2f6b40923b278a043"
)
B249_PAYLOAD_SHA256: Sha256Digest = (
    "071608afcd7bf06769b0564da2d65c98f75dc32425860ab3b3425711db02d1b7"
)
B249_ARCHIVE_SHA256: Sha256Digest = (
    "cd70fe32b4c502ef2d0e1c75cd283c7f8ce9dfc70c4eeb80f609c01341c97688"
)
PROOF_SHA256: Sha256Digest = "e787429616854d3534d72deba1b66408a81b0b82886f3aa4310fd5b3384a52f1"
PAYLOAD_SHA256: Sha256Digest = "6d1eb6934adad9b50449566cbd5c1ebad5e69e081afc3c714796cb48c32e9336"
VERDICT: Literal["EXACT_DYADIC_TRIAL_COERCIVE"] = "EXACT_DYADIC_TRIAL_COERCIVE"
BLOCK_ROWS: Literal[4096] = 4096
MINOR_ORDER: Literal[153] = 153
AMBIENT_ROWS: Literal[271616] = 271_616
BLOCK_COUNT: Literal[67] = 67
UPPER_TRIANGLE_ENTRIES: Literal[11781] = 11_781
GRAM_WORKERS: Literal[16] = 16
COMMON_GRAM_EXPONENT: Literal[-125] = -125
SERIALIZED_INTEGER_BYTES: Literal[32] = 32
SERIALIZATION_MAGIC = b"B250-exact-weighted-Gram-v1\0"
PRECONDITIONER_BITS: Literal[32] = 32
PRECONDITIONER_SHA256: Sha256Digest = (
    "97f7b50bed70ba01a19cafc408021b18482d1b14f65db4957a599e6ba11ac972"
)
PRECONDITIONER_RAW_SHA256: Sha256Digest = (
    "d7a9938d3375198af57a8e7a99152527aca4fb979212a433e384eedae6a2a5f2"
)
GRAM_HASHES: tuple[Sha256Digest, Sha256Digest, Sha256Digest, Sha256Digest] = (
    "769b9265eaccffc9aab80dd5cbfd4b3eafc0ea911fe35d22b8633c59c7710d09",
    "72170439b19630e5587495ef57b2deca19b0d24101e0501d906f7cb4ff0be52d",
    "cce7db0c65395cef4b78b447748c452a7b444f0d49e4a8b599a2a9a20d522c1a",
    "f4d9e41ebfd42a2157d78f7f8bafbe8200232efe9c131923a0271c9aed2e4e8c",
)
COMBINED_GRAM_SHA256: Sha256Digest = (
    "22bd48c7c3ef3c2b60fdaaf00500d80675e0da4c869e233efd19c625110a4d33"
)
BLOCK_ENERGIES: tuple[PositiveInteger, PositiveInteger, PositiveInteger, PositiveInteger] = (
    153_645_850_631,
    2_497_795_242_950_417,
    10_169_060_194_556_493,
    23_496_786_035_540_292,
)
THEORETICAL_INT64_BOUND: Literal[4917567943581990912] = 4_917_567_943_581_990_912
SIGNED_INT64_MAXIMUM: Literal[9223372036854775807] = 9_223_372_036_854_775_807
COERCIVITY_LOWER_NUMERATOR: PositiveInteger = (
    17_111_592_783_167_941_954_347_941_144_978_797_875_555_805_246_539_583_500_703_585_424
)
PRECONDITIONER_NORM_UPPER_NUMERATOR: PositiveInteger = 18_446_744_540_326_797_869
COERCIVITY_INTEGER_FLOOR: Literal[21808271] = 21_808_271
COERCIVITY_FLOOR_MARGIN: PositiveInteger = (
    382_838_486_391_907_299_734_290_817_753_233_365_119_190_195_903_027_827_856
)
PRIMES: tuple[Prime, Prime, Prime] = (65_519, 65_479, 99_991)
SELECTED_ROWS: tuple[RowIndex, ...] = (
    3223,
    3394,
    4046,
    4305,
    5675,
    5753,
    6224,
    6565,
    10082,
    10459,
    11926,
    12475,
    13898,
    14734,
    18643,
    18969,
    19873,
    20942,
    23096,
    25576,
    26564,
    27739,
    30502,
    32366,
    34498,
    34586,
    36935,
    37011,
    38416,
    38791,
    39992,
    41474,
    41690,
    42001,
    42706,
    43049,
    46112,
    46349,
    48305,
    49187,
    50607,
    53145,
    53225,
    54312,
    55670,
    56559,
    57068,
    57156,
    57913,
    58664,
    59785,
    60195,
    60220,
    60347,
    60350,
    61935,
    64979,
    65150,
    67248,
    68630,
    69280,
    70257,
    71058,
    73329,
    75032,
    78809,
    82291,
    82794,
    82927,
    84267,
    85061,
    87673,
    89773,
    91490,
    92647,
    93222,
    93602,
    94035,
    94164,
    94857,
    97064,
    97750,
    98117,
    98522,
    101506,
    101828,
    103043,
    105931,
    106171,
    106381,
    109307,
    109682,
    111095,
    114197,
    115307,
    127508,
    131428,
    132209,
    135299,
    135350,
    137059,
    138357,
    139499,
    142959,
    145882,
    148811,
    150970,
    156068,
    156735,
    158676,
    161467,
    170765,
    175685,
    175704,
    180539,
    180898,
    182569,
    186761,
    189525,
    189739,
    190791,
    193655,
    195969,
    196527,
    196831,
    206469,
    206922,
    211998,
    220730,
    220733,
    221829,
    224222,
    224740,
    227604,
    229403,
    230958,
    231781,
    240911,
    243167,
    248960,
    250822,
    253642,
    255464,
    256488,
    257176,
    259811,
    261553,
    263819,
    264030,
    264491,
    265213,
    266282,
    268058,
)
EXPECTED_WITNESSES: tuple[
    tuple[Prime, GaussianResidue, NonnegativeInteger],
    tuple[Prime, GaussianResidue, NonnegativeInteger],
    tuple[Prime, GaussianResidue, NonnegativeInteger],
] = (
    (65_519, (34_161, 421), 61_215),
    (65_479, (2_872, 32_696), 16_292),
    (99_991, (398, 32_920), 82_355),
)
ROW_INDICES_SHA256: Sha256Digest = (
    "02d5ec8ef7bf2c5824536ab03ce27d707c2c330fb52c56b723c67019451eb379"
)
SELECTED_MODES_SHA256: Sha256Digest = (
    "096ac54bb9997895bd8356604caceae6455183c7fab411d1b1ab4fc5d04efbd0"
)
SELECTED_QUANTIZED_SHA256: Sha256Digest = (
    "00c9c34f87e37b0f9ea5c4006670ab14b14b7a64209c72586866e2874eff52a2"
)
SELECTED_EXPONENTS_SHA256: Sha256Digest = (
    "0cd6f74a2e02ce24c638da145d75cabf2fd40874a81567133e4e328bf116ed01"
)
CLEARING_SHIFTS_SHA256: Sha256Digest = (
    "70c17f190dda44f74522b112a9f76cb9cd89211ad644d8df2a61b11acea46df0"
)
CLEARED_EXPONENTS_SHA256: Sha256Digest = (
    "5ce600c0e9b31797e9739a3af93489d95adc36a1ff6ce8680d9b25147b973ecd"
)
EXACT_MINOR_SHA256: Sha256Digest = (
    "6df453aafb739edc681a1692b427ba26775bf585351e06529bf8935bd32a7198"
)
SELECTION_SHA256: Sha256Digest = "3f38534a6200f77a300021cdc22b030316133104725fd97e6c51312f741b3d26"
LOGGER = logging.getLogger(__name__)
_WORKER_QUANTIZED: Int16Tensor | None = None
_WORKER_MODES: Int64Matrix | None = None


class _B250Model(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        validate_default=True,
        revalidate_instances="always",
    )


class _B249ArchiveIdentity(BaseModel):
    model_config = ConfigDict(extra="ignore", frozen=True, strict=True)

    archive_sha256: Sha256Digest


class _B249PayloadIdentity(BaseModel):
    model_config = ConfigDict(extra="ignore", frozen=True, strict=True)

    archive: _B249ArchiveIdentity


class _B249ReportIdentity(BaseModel):
    model_config = ConfigDict(extra="ignore", frozen=True, strict=True)

    schema_version: Literal["b249-exact-dyadic-trial-v1"]
    payload: _B249PayloadIdentity
    payload_sha256: Sha256Digest


class DependencyLedger(_B250Model):
    b249_source_sha256: Sha256Digest
    b249_report_sha256: Sha256Digest
    b249_payload_sha256: Sha256Digest
    b249_archive_sha256: Sha256Digest
    proof_sha256: Sha256Digest

    @model_validator(mode="after")
    def dependencies_match_runtime(self: Self) -> Self:
        if (
            self.b249_source_sha256,
            self.b249_report_sha256,
            self.b249_payload_sha256,
            self.b249_archive_sha256,
            self.proof_sha256,
        ) != (
            B249_SOURCE_SHA256,
            B249_REPORT_SHA256,
            B249_PAYLOAD_SHA256,
            B249_ARCHIVE_SHA256,
            PROOF_SHA256,
        ):
            raise ValueError("the B250 sealed dependency identities drifted")
        if (
            _sha256(B249_SOURCE_PATH),
            _sha256(B249_REPORT_PATH),
            _sha256(B249_ARCHIVE_PATH),
            _sha256(PROOF_PATH),
        ) != (
            self.b249_source_sha256,
            self.b249_report_sha256,
            self.b249_archive_sha256,
            self.proof_sha256,
        ):
            raise ValueError("the B250 runtime dependency bytes drifted")
        sealed_b249 = _B249ReportIdentity.model_validate_json(
            B249_REPORT_PATH.read_text(encoding="utf-8"),
            strict=True,
        )
        if sealed_b249.payload_sha256 != self.b249_payload_sha256:
            raise ValueError("B250 requires the sealed B249 payload")
        if sealed_b249.payload.archive.archive_sha256 != self.b249_archive_sha256:
            raise ValueError("B250 requires the B249 payload's sealed archive")
        return self


class MinorIdentity(_B250Model):
    order: Literal[153]
    row_indices: tuple[RowIndex, ...]
    row_indices_sha256: Sha256Digest
    selected_modes_sha256: Sha256Digest
    selected_quantized_sha256: Sha256Digest
    selected_exponents_sha256: Sha256Digest
    clearing_shifts_sha256: Sha256Digest
    cleared_exponents_sha256: Sha256Digest
    exact_minor_sha256: Sha256Digest
    archive_selection_sha256: Sha256Digest
    selected_rows_strictly_increasing: Literal[True]
    selected_rows_nonzero: Literal[True]
    minimum_clearing_shift: Literal[22]
    maximum_clearing_shift: Literal[62]
    clearing_shift_sum: Literal[5985]
    minimum_cleared_exponent: Literal[0]
    maximum_cleared_exponent: Literal[59]

    @model_validator(mode="after")
    def minor_reconstructs(self: Self) -> Self:
        observed = _minor_identity_values()
        if (
            self.row_indices,
            self.row_indices_sha256,
            self.selected_modes_sha256,
            self.selected_quantized_sha256,
            self.selected_exponents_sha256,
            self.clearing_shifts_sha256,
            self.cleared_exponents_sha256,
            self.exact_minor_sha256,
            self.archive_selection_sha256,
            self.minimum_clearing_shift,
            self.maximum_clearing_shift,
            self.clearing_shift_sum,
            self.minimum_cleared_exponent,
            self.maximum_cleared_exponent,
        ) != observed:
            raise ValueError("the B250 exact minor identity drifted")
        return self


class PrimeWitness(_B250Model):
    prime: Prime
    trial_division_limit: PositiveInteger
    prime_verified_by_exhaustive_trial_division: Literal[True]
    prime_modulo_four: Literal[3]
    extension_field: Literal["F_p[t]/(t^2+1)"]
    rank: Literal[153]
    determinant: GaussianResidue
    determinant_norm: PositiveInteger
    determinant_nonzero: Literal[True]

    @model_validator(mode="after")
    def witness_is_consistent(self: Self) -> Self:
        if not _is_prime(self.prime):
            raise ValueError("the B250 modulus is not prime")
        if self.trial_division_limit != math.isqrt(self.prime):
            raise ValueError("the B250 primality-search limit drifted")
        if self.prime % 4 != self.prime_modulo_four:
            raise ValueError("the B250 prime is not three modulo four")
        if self.determinant == (0, 0):
            raise ValueError("the B250 modular determinant vanished")
        expected_norm = (
            self.determinant[0] * self.determinant[0] + self.determinant[1] * self.determinant[1]
        ) % self.prime
        if expected_norm != self.determinant_norm:
            raise ValueError("the B250 determinant norm does not reconstruct")
        return self


class ExactGramIdentity(_B250Model):
    name: GramName
    formula: GramFormula
    common_exponent: Literal[-125]
    dimension: Literal[153]
    upper_triangle_entries: Literal[11781]
    signed_integer_bytes: Literal[32]
    maximum_numerator_bits: PositiveInteger
    canonical_sha256: Sha256Digest
    maximum_block_energy: PositiveInteger
    induced_l1_upper_numerator: PositiveInteger
    trace_upper_numerator: PositiveInteger
    frobenius_upper_numerator: PositiveInteger
    psd_operator_upper_numerator: PositiveInteger
    direct_gershgorin_lower_numerator: SignedInteger
    map_norm_upper_numerator_over_2p64: PositiveInteger


class ExactGramConstruction(_B250Model):
    arithmetic: Literal["signed_int64_block_products_then_python_integer_shift_add"]
    block_rows: Literal[4096]
    block_count: Literal[67]
    worker_processes: Literal[16]
    maximum_abs_quantized_component: Literal[32766]
    maximum_weighted_component: Literal[18320486346]
    maximum_scalar_product: Literal[600289055613036]
    theoretical_complex_block_bound: Literal[4917567943581990912]
    signed_int64_maximum: Literal[9223372036854775807]
    no_product_or_partial_sum_overflow_proved: Literal[True]
    gram_zero: ExactGramIdentity
    gram_n: ExactGramIdentity
    gram_m: ExactGramIdentity
    gram_diffusion: ExactGramIdentity
    diffusion_identity: Literal["G_D=G_n+G_m-(5/2)*G_0"]
    direct_diffusion_replay_matches_identity: Literal[True]
    combined_canonical_sha256: Sha256Digest


class PreconditionerIdentity(_B250Model):
    path: Literal["research/runs/b250-exact-trial-injectivity/b250-preconditioner.npy"]
    byte_count: Literal[374672]
    file_sha256: Sha256Digest
    raw_sha256: Sha256Digest
    shape: tuple[Literal[153], Literal[153], Literal[2]]
    dtype: Literal["<i8"]
    dyadic_bits: Literal[32]
    eigensolver_used_in_certificate_replay: Literal[False]

    @model_validator(mode="after")
    def preconditioner_reconstructs(self: Self) -> Self:
        if (
            self.byte_count,
            self.file_sha256,
            self.raw_sha256,
            self.shape,
            self.dtype,
        ) != _preconditioner_identity():
            raise ValueError("the B250 exact preconditioner identity drifted")
        return self


class CoercivityTheorem(_B250Model):
    congruence: Literal["B=P_star*G_D*P"]
    preconditioner_gram: Literal["S=P_star*P"]
    congruence_exponent: Literal[-189]
    preconditioner_gram_exponent: Literal[-64]
    off_diagonal_magnitude_upper: Literal["abs(real)+abs(imaginary)"]
    congruence_gershgorin_lower_numerator: PositiveInteger
    preconditioner_norm_upper_numerator: PositiveInteger
    coercivity_bound: Literal["lambda_min(G_D)>=L/(U_P*2^125)"]
    certified_integer_floor: Literal[21808271]
    floor_comparison_margin: PositiveInteger
    gram_diffusion_positive_definite: Literal[True]
    preconditioner_invertible: Literal[True]
    exact_quantitative_coercivity_proved: Literal[True]


class InjectivityTheorem(_B250Model):
    clearing_relation: Literal["A=U_R*diag(2^E)"]
    determinant_relation: Literal["det(U_R)=2^-5985*det(A)"]
    coefficient_ring: Literal["Z[i]"]
    trial_field: Literal["Q(i)_subset_C"]
    one_nonzero_modular_determinant_suffices: Literal[True]
    exact_trial_injective: Literal[True]
    complex_column_rank: Literal[153]
    gaussian_rational_column_rank: Literal[153]
    rational_realification_rank: Literal[306]


class TruthBoundary(_B250Model):
    exact_trial_injectivity_proved: Literal[True]
    quantitative_weighted_gram_lower_bound_proved: Literal[True]
    basis_grams_exact: Literal[True]
    exact_basis_norm_upper_bounds_proved: Literal[True]
    finite_head_action_gram_directed: Literal[False]
    exact_current_profile_lower_matrix_positive: Literal[False]
    current_adjoint_kernel_decided: Literal[False]
    external_source_compatibility_decided: Literal[False]
    stationary_root_constructed: Literal[False]
    trajectory_controlled: Literal[False]
    navier_stokes_regularity_proved: Literal[False]
    clay_problem_solved: Literal[False]
    literature_novelty_claimed: Literal[False]


class B250Payload(_B250Model):
    dependencies: DependencyLedger
    minor: MinorIdentity
    witnesses: tuple[PrimeWitness, PrimeWitness, PrimeWitness]
    exact_grams: ExactGramConstruction
    preconditioner: PreconditionerIdentity
    coercivity: CoercivityTheorem
    theorem: InjectivityTheorem
    truth: TruthBoundary

    @model_validator(mode="after")
    def payload_is_frozen(self: Self) -> Self:
        witness_values = tuple(
            (witness.prime, witness.determinant, witness.determinant_norm)
            for witness in self.witnesses
        )
        if witness_values != EXPECTED_WITNESSES:
            raise ValueError("the B250 modular witnesses drifted")
        observed = hashlib.sha256(self.model_dump_json().encode()).hexdigest()
        if observed != PAYLOAD_SHA256:
            raise ValueError("the B250 frozen payload identity drifted")
        return self


class B250ExactTrialInjectivityReport(_B250Model):
    schema_version: Literal["b250-exact-trial-injectivity-v1"]
    verdict: Literal["EXACT_DYADIC_TRIAL_COERCIVE"]
    payload: B250Payload
    payload_sha256: Sha256Digest

    @model_validator(mode="after")
    def digest_reconstructs(self: Self) -> Self:
        observed = hashlib.sha256(self.payload.model_dump_json().encode()).hexdigest()
        if observed != self.payload_sha256:
            raise ValueError("the B250 report digest does not reconstruct")
        return self


def _sha256(path: Path) -> Sha256Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _raw_sha256(array: IntegerArray) -> Sha256Digest:
    return hashlib.sha256(np.ascontiguousarray(array).tobytes()).hexdigest()


@cache
def _preconditioner_identity() -> tuple[
    int,
    Sha256Digest,
    Sha256Digest,
    tuple[int, ...],
    str,
]:
    preconditioner = np.load(PRECONDITIONER_PATH, allow_pickle=False)
    return (
        PRECONDITIONER_PATH.stat().st_size,
        _sha256(PRECONDITIONER_PATH),
        _raw_sha256(preconditioner),
        preconditioner.shape,
        preconditioner.dtype.str,
    )


def _ceil_square_root(value: NonnegativeInteger) -> NonnegativeInteger:
    root = math.isqrt(value)
    return root if root * root == value else root + 1


def _block_integer_grams(
    block_index: NonnegativeInteger,
) -> tuple[NonnegativeInteger, BlockGramTensor, tuple[int, int, int, int]]:
    if _WORKER_QUANTIZED is None or _WORKER_MODES is None:
        raise RuntimeError("the B250 Gram worker arrays are not initialized")
    row_start = block_index * BLOCK_ROWS
    row_stop = min(row_start + BLOCK_ROWS, _WORKER_QUANTIZED.shape[0])
    quantized = _WORKER_QUANTIZED[row_start:row_stop, :, :]
    modes = _WORKER_MODES[row_start:row_stop, :]
    real = quantized[:, :, 0].astype(np.int64)
    imaginary = quantized[:, :, 1].astype(np.int64)
    weights = (
        np.ones(real.shape[0], dtype=np.int64),
        modes[:, 0] ** 2,
        modes[:, 1] ** 2,
        2 * (modes[:, 0] ** 2 + modes[:, 1] ** 2) - 5,
    )
    result = np.empty((4, 2, MINOR_ORDER, MINOR_ORDER), dtype=np.int64)
    energies: list[int] = []
    for weight_index, weight in enumerate(weights):
        magnitude_squared = real * real + imaginary * imaginary
        energies.append(int(np.max(np.sum(weight[:, None] * magnitude_squared, axis=0))))
        weighted_real = weight[:, None] * real
        weighted_imaginary = weight[:, None] * imaginary
        real_gram = real.T @ weighted_real + imaginary.T @ weighted_imaginary
        cross_gram = real.T @ weighted_imaginary
        imaginary_gram = cross_gram - cross_gram.T
        if not np.array_equal(real_gram, real_gram.T):
            raise RuntimeError("the B250 signed-int64 real Gram lost symmetry")
        if not np.array_equal(imaginary_gram, -imaginary_gram.T):
            raise RuntimeError("the B250 signed-int64 imaginary Gram lost skew symmetry")
        result[weight_index, 0, :, :] = real_gram
        result[weight_index, 1, :, :] = imaginary_gram
    return block_index, result, (energies[0], energies[1], energies[2], energies[3])


def _canonical_gram_blob(
    name: GramName,
    real: tuple[int, ...],
    imaginary: tuple[int, ...],
) -> bytes:
    header = (
        SERIALIZATION_MAGIC
        + name.encode("ascii")
        + b"\0"
        + struct.pack(
            ">hHHI",
            COMMON_GRAM_EXPONENT,
            MINOR_ORDER,
            SERIALIZED_INTEGER_BYTES,
            len(real),
        )
    )
    values = bytearray()
    for real_numerator, imaginary_numerator in zip(real, imaginary, strict=True):
        values.extend(real_numerator.to_bytes(SERIALIZED_INTEGER_BYTES, "big", signed=True))
        values.extend(imaginary_numerator.to_bytes(SERIALIZED_INTEGER_BYTES, "big", signed=True))
    return header + values


def _exact_gram_bounds(
    real: tuple[int, ...],
    imaginary: tuple[int, ...],
) -> tuple[int, int, int, int, int, int]:
    row_sums = [0] * MINOR_ORDER
    diagonal = [0] * MINOR_ORDER
    frobenius_squared = 0
    entry_index = 0
    for left in range(MINOR_ORDER):
        for right in range(left, MINOR_ORDER):
            real_numerator = real[entry_index]
            imaginary_numerator = imaginary[entry_index]
            if left == right and imaginary_numerator != 0:
                raise ValueError("the B250 exact Gram diagonal is not real")
            squared_magnitude = (
                real_numerator * real_numerator + imaginary_numerator * imaginary_numerator
            )
            magnitude_upper = _ceil_square_root(squared_magnitude)
            frobenius_squared += squared_magnitude if left == right else 2 * squared_magnitude
            row_sums[left] += magnitude_upper
            if right == left:
                diagonal[left] = real_numerator
            else:
                row_sums[right] += magnitude_upper
            entry_index += 1
    induced_upper = max(row_sums)
    trace_upper = sum(diagonal)
    frobenius_upper = _ceil_square_root(frobenius_squared)
    psd_upper = min(induced_upper, trace_upper, frobenius_upper)
    gershgorin_lower = min(
        diagonal[row] - (row_sums[row] - diagonal[row]) for row in range(MINOR_ORDER)
    )
    map_norm_upper = _ceil_square_root(8 * psd_upper)
    return (
        induced_upper,
        trace_upper,
        frobenius_upper,
        psd_upper,
        gershgorin_lower,
        map_norm_upper,
    )


def _gram_identity(
    name: GramName,
    formula: GramFormula,
    exact: ExactUpperTriangle,
    maximum_block_energy: PositiveInteger,
    expected_sha256: Sha256Digest,
) -> ExactGramIdentity:
    real, imaginary = exact
    if len(real) != UPPER_TRIANGLE_ENTRIES or len(imaginary) != UPPER_TRIANGLE_ENTRIES:
        raise ValueError("the B250 exact Gram upper-triangle census drifted")
    blob = _canonical_gram_blob(name, real, imaginary)
    observed_sha256 = hashlib.sha256(blob).hexdigest()
    if observed_sha256 != expected_sha256:
        raise ValueError(f"the B250 exact {name} Gram bytes drifted")
    maximum_bits = max(abs(value).bit_length() for value in (*real, *imaginary))
    if maximum_bits >= 255:
        raise ValueError("the B250 fixed-width Gram encoding is too narrow")
    bounds = _exact_gram_bounds(real, imaginary)
    return ExactGramIdentity(
        name=name,
        formula=formula,
        common_exponent=COMMON_GRAM_EXPONENT,
        dimension=MINOR_ORDER,
        upper_triangle_entries=UPPER_TRIANGLE_ENTRIES,
        signed_integer_bytes=SERIALIZED_INTEGER_BYTES,
        maximum_numerator_bits=maximum_bits,
        canonical_sha256=observed_sha256,
        maximum_block_energy=maximum_block_energy,
        induced_l1_upper_numerator=bounds[0],
        trace_upper_numerator=bounds[1],
        frobenius_upper_numerator=bounds[2],
        psd_operator_upper_numerator=bounds[3],
        direct_gershgorin_lower_numerator=bounds[4],
        map_norm_upper_numerator_over_2p64=bounds[5],
    )


@cache
def _exact_grams() -> tuple[ExactGramConstruction, ExactUpperTriangle]:
    global _WORKER_MODES, _WORKER_QUANTIZED
    with np.load(B249_ARCHIVE_PATH, allow_pickle=False) as archive:
        quantized = np.asarray(archive["quantized"])
        exponents = np.asarray(archive["scale_exponents"], dtype=np.int64)
        modes = np.asarray(archive["modes"])
    diffusion_weights = 2 * (modes[:, 0] ** 2 + modes[:, 1] ** 2) - 5
    if (
        quantized.shape != (AMBIENT_ROWS, MINOR_ORDER, 2)
        or exponents.shape != (BLOCK_COUNT, MINOR_ORDER)
        or modes.shape != (AMBIENT_ROWS, 2)
        or int(np.max(np.abs(quantized.astype(np.int64)))) != 32_766
        or int(np.max(modes[:, 0] ** 2)) != 17_424
        or int(np.max(modes[:, 1] ** 2)) != 262_144
        or int(np.min(diffusion_weights)) <= 0
        or int(np.max(diffusion_weights)) != 559_131
    ):
        raise ValueError("the B250 exact Gram input bounds drifted")
    _WORKER_QUANTIZED = quantized
    _WORKER_MODES = modes
    upper_left, upper_right = np.triu_indices(MINOR_ORDER)
    accumulated_real = [[0] * upper_left.size for _ in range(4)]
    accumulated_imaginary = [[0] * upper_left.size for _ in range(4)]
    maximum_energies = [0, 0, 0, 0]
    context = mp.get_context("fork")
    with context.Pool(processes=GRAM_WORKERS) as workers:
        block_results = workers.imap(_block_integer_grams, range(BLOCK_COUNT), chunksize=1)
        for block_index, block_grams, block_energies in block_results:
            block_exponents = exponents[block_index, :]
            base_shifts = (
                block_exponents[upper_left] + block_exponents[upper_right] - COMMON_GRAM_EXPONENT
            )
            for weight_index in range(4):
                maximum_energies[weight_index] = max(
                    maximum_energies[weight_index], block_energies[weight_index]
                )
                weight_shift = -1 if weight_index == 3 else 0
                shifts = base_shifts + weight_shift
                real_values = block_grams[weight_index, 0, upper_left, upper_right]
                imaginary_values = block_grams[weight_index, 1, upper_left, upper_right]
                for entry_index, shift_value in enumerate(shifts):
                    shift = int(shift_value)
                    accumulated_real[weight_index][entry_index] += (
                        int(real_values[entry_index]) << shift
                    )
                    accumulated_imaginary[weight_index][entry_index] += (
                        int(imaginary_values[entry_index]) << shift
                    )
    _WORKER_QUANTIZED = None
    _WORKER_MODES = None
    if tuple(maximum_energies) != BLOCK_ENERGIES:
        raise ValueError("the B250 exact block-energy maxima drifted")
    if any(value % 2 for value in (*accumulated_real[0], *accumulated_imaginary[0])):
        raise ValueError("the B250 common-scale unweighted Gram is not entrywise even")
    derived_diffusion_real = tuple(
        n_value + m_value - (5 * one_value) // 2
        for n_value, m_value, one_value in zip(
            accumulated_real[1],
            accumulated_real[2],
            accumulated_real[0],
            strict=True,
        )
    )
    derived_diffusion_imaginary = tuple(
        n_value + m_value - (5 * one_value) // 2
        for n_value, m_value, one_value in zip(
            accumulated_imaginary[1],
            accumulated_imaginary[2],
            accumulated_imaginary[0],
            strict=True,
        )
    )
    exact_matrices: tuple[
        ExactUpperTriangle,
        ExactUpperTriangle,
        ExactUpperTriangle,
        ExactUpperTriangle,
    ] = (
        (tuple(accumulated_real[0]), tuple(accumulated_imaginary[0])),
        (tuple(accumulated_real[1]), tuple(accumulated_imaginary[1])),
        (tuple(accumulated_real[2]), tuple(accumulated_imaginary[2])),
        (derived_diffusion_real, derived_diffusion_imaginary),
    )
    direct_diffusion = (
        tuple(accumulated_real[3]),
        tuple(accumulated_imaginary[3]),
    )
    if exact_matrices[3] != direct_diffusion:
        raise ValueError("the B250 direct diffusion Gram disagrees with its exact identity")
    names: tuple[GramName, GramName, GramName, GramName] = ("one", "n2", "m2", "dq")
    formulas: tuple[GramFormula, GramFormula, GramFormula, GramFormula] = (
        "U_star_U",
        "nU_star_nU",
        "mU_star_mU",
        "U_star_DQ_U",
    )
    identities = tuple(
        _gram_identity(name, formula, exact, maximum_energy, expected_hash)
        for name, formula, exact, maximum_energy, expected_hash in zip(
            names,
            formulas,
            exact_matrices,
            BLOCK_ENERGIES,
            GRAM_HASHES,
            strict=True,
        )
    )
    if len(identities) != 4:
        raise ValueError("the B250 exact Gram census drifted")
    combined = hashlib.sha256(SERIALIZATION_MAGIC)
    for name, exact in zip(names, exact_matrices, strict=True):
        combined.update(_canonical_gram_blob(name, exact[0], exact[1]))
    combined_sha256 = combined.hexdigest()
    if combined_sha256 != COMBINED_GRAM_SHA256:
        raise ValueError("the B250 combined exact Gram identity drifted")
    construction = ExactGramConstruction(
        arithmetic="signed_int64_block_products_then_python_integer_shift_add",
        block_rows=BLOCK_ROWS,
        block_count=BLOCK_COUNT,
        worker_processes=GRAM_WORKERS,
        maximum_abs_quantized_component=32_766,
        maximum_weighted_component=18_320_486_346,
        maximum_scalar_product=600_289_055_613_036,
        theoretical_complex_block_bound=THEORETICAL_INT64_BOUND,
        signed_int64_maximum=SIGNED_INT64_MAXIMUM,
        no_product_or_partial_sum_overflow_proved=True,
        gram_zero=identities[0],
        gram_n=identities[1],
        gram_m=identities[2],
        gram_diffusion=identities[3],
        diffusion_identity="G_D=G_n+G_m-(5/2)*G_0",
        direct_diffusion_replay_matches_identity=True,
        combined_canonical_sha256=combined_sha256,
    )
    return construction, exact_matrices[3]


def _full_object_gram(exact: ExactUpperTriangle) -> tuple[ObjectMatrix, ObjectMatrix]:
    real_upper, imaginary_upper = exact
    real = np.empty((MINOR_ORDER, MINOR_ORDER), dtype=object)
    imaginary = np.empty((MINOR_ORDER, MINOR_ORDER), dtype=object)
    entry_index = 0
    for left in range(MINOR_ORDER):
        for right in range(left, MINOR_ORDER):
            real[left, right] = real_upper[entry_index]
            real[right, left] = real_upper[entry_index]
            imaginary[left, right] = imaginary_upper[entry_index]
            imaginary[right, left] = -imaginary_upper[entry_index]
            entry_index += 1
    return real, imaginary


@cache
def _coercivity_theorem(diffusion_gram: ExactUpperTriangle) -> CoercivityTheorem:
    preconditioner = np.load(PRECONDITIONER_PATH, allow_pickle=False)
    preconditioner_real = preconditioner[:, :, 0].astype(object)
    preconditioner_imaginary = preconditioner[:, :, 1].astype(object)
    gram_real, gram_imaginary = _full_object_gram(diffusion_gram)
    intermediate_real = gram_real @ preconditioner_real - gram_imaginary @ preconditioner_imaginary
    intermediate_imaginary = (
        gram_real @ preconditioner_imaginary + gram_imaginary @ preconditioner_real
    )
    congruence_real = (
        preconditioner_real.T @ intermediate_real
        + preconditioner_imaginary.T @ intermediate_imaginary
    )
    congruence_imaginary = (
        preconditioner_real.T @ intermediate_imaginary
        - preconditioner_imaginary.T @ intermediate_real
    )
    preconditioner_gram_real = (
        preconditioner_real.T @ preconditioner_real
        + preconditioner_imaginary.T @ preconditioner_imaginary
    )
    preconditioner_gram_imaginary = (
        preconditioner_real.T @ preconditioner_imaginary
        - preconditioner_imaginary.T @ preconditioner_real
    )
    if (
        not np.array_equal(congruence_real, congruence_real.T)
        or not np.array_equal(congruence_imaginary, -congruence_imaginary.T)
        or not np.array_equal(preconditioner_gram_real, preconditioner_gram_real.T)
        or not np.array_equal(
            preconditioner_gram_imaginary,
            -preconditioner_gram_imaginary.T,
        )
        or np.any(np.diag(congruence_imaginary) != 0)
        or np.any(np.diag(preconditioner_gram_imaginary) != 0)
    ):
        raise ValueError("the B250 exact congruence lost Hermitian symmetry")
    congruence_lower_rows: list[int] = []
    preconditioner_upper_rows: list[int] = []
    for row in range(MINOR_ORDER):
        congruence_radius = sum(
            abs(int(congruence_real[row, column])) + abs(int(congruence_imaginary[row, column]))
            for column in range(MINOR_ORDER)
            if column != row
        )
        preconditioner_radius = sum(
            abs(int(preconditioner_gram_real[row, column]))
            + abs(int(preconditioner_gram_imaginary[row, column]))
            for column in range(MINOR_ORDER)
            if column != row
        )
        congruence_lower_rows.append(int(congruence_real[row, row]) - congruence_radius)
        preconditioner_upper_rows.append(
            int(preconditioner_gram_real[row, row]) + preconditioner_radius
        )
    lower_numerator = min(congruence_lower_rows)
    upper_numerator = max(preconditioner_upper_rows)
    floor_margin = lower_numerator - (COERCIVITY_INTEGER_FLOOR * upper_numerator * (1 << 125))
    if (
        lower_numerator,
        upper_numerator,
        floor_margin,
    ) != (
        COERCIVITY_LOWER_NUMERATOR,
        PRECONDITIONER_NORM_UPPER_NUMERATOR,
        COERCIVITY_FLOOR_MARGIN,
    ):
        raise ValueError("the B250 exact coercivity reduction drifted")
    return CoercivityTheorem(
        congruence="B=P_star*G_D*P",
        preconditioner_gram="S=P_star*P",
        congruence_exponent=-189,
        preconditioner_gram_exponent=-64,
        off_diagonal_magnitude_upper="abs(real)+abs(imaginary)",
        congruence_gershgorin_lower_numerator=lower_numerator,
        preconditioner_norm_upper_numerator=upper_numerator,
        coercivity_bound="lambda_min(G_D)>=L/(U_P*2^125)",
        certified_integer_floor=COERCIVITY_INTEGER_FLOOR,
        floor_comparison_margin=floor_margin,
        gram_diffusion_positive_definite=True,
        preconditioner_invertible=True,
        exact_quantitative_coercivity_proved=True,
    )


def _is_prime(value: Prime) -> bool:
    return all(value % divisor for divisor in range(2, math.isqrt(value) + 1))


@cache
def _minor_arrays() -> tuple[
    Int64Vector,
    Int64Matrix,
    Int16Tensor,
    Int16Matrix,
    Int64Vector,
    Int16Matrix,
]:
    with np.load(B249_ARCHIVE_PATH, allow_pickle=False) as archive:
        quantized = np.asarray(archive["quantized"])
        scale_exponents = np.asarray(archive["scale_exponents"])
        modes = np.asarray(archive["modes"])
    if quantized.shape != (AMBIENT_ROWS, MINOR_ORDER, 2) or quantized.dtype.str != "<i2":
        raise ValueError("the B250 B249 numerator array drifted")
    if scale_exponents.shape != (67, MINOR_ORDER) or scale_exponents.dtype.str != "<i2":
        raise ValueError("the B250 B249 exponent array drifted")
    if modes.shape != (AMBIENT_ROWS, 2) or modes.dtype.str != "<i8":
        raise ValueError("the B250 B249 mode array drifted")
    row_indices = np.asarray(SELECTED_ROWS, dtype="<i8")
    if row_indices.size != MINOR_ORDER or np.any(np.diff(row_indices) <= 0):
        raise ValueError("the B250 selected rows are not unique and strictly increasing")
    selected_modes = modes[row_indices, :].astype("<i8", copy=False)
    selected_quantized = quantized[row_indices, :, :].astype("<i2", copy=False)
    if np.any(~np.any(selected_quantized != 0, axis=(1, 2))):
        raise ValueError("the B250 minor contains an identically zero trial row")
    selected_exponents = scale_exponents[row_indices // BLOCK_ROWS, :].astype("<i2", copy=False)
    clearing_shifts = np.maximum(0, -selected_exponents.min(axis=0)).astype("<i8")
    cleared_exponents = (selected_exponents + clearing_shifts[None, :]).astype("<i2")
    return (
        row_indices,
        selected_modes,
        selected_quantized,
        selected_exponents,
        clearing_shifts,
        cleared_exponents,
    )


@cache
def _minor_identity_values() -> tuple[object, ...]:
    row_indices, modes, quantized, exponents, shifts, cleared = _minor_arrays()
    exact_minor = hashlib.sha256()
    exact_minor.update(b"B250-exact-minor-v1\0")
    exact_minor.update(row_indices.tobytes())
    exact_minor.update(modes.tobytes())
    exact_minor.update(quantized.tobytes())
    exact_minor.update(exponents.tobytes())
    selection = hashlib.sha256()
    selection.update(b"B250-selected-row-indices-v1\0")
    selection.update(B249_ARCHIVE_SHA256.encode())
    selection.update(b"\0")
    selection.update(row_indices.tobytes())
    return (
        SELECTED_ROWS,
        _raw_sha256(row_indices),
        _raw_sha256(modes),
        _raw_sha256(quantized),
        _raw_sha256(exponents),
        _raw_sha256(shifts),
        _raw_sha256(cleared),
        exact_minor.hexdigest(),
        selection.hexdigest(),
        int(shifts.min()),
        int(shifts.max()),
        int(shifts.sum()),
        int(cleared.min()),
        int(cleared.max()),
    )


def _cleared_minor_mod_prime(prime: Prime) -> tuple[Int64Matrix, Int64Matrix]:
    _, _, quantized, _, _, cleared_exponents = _minor_arrays()
    factors = np.empty(cleared_exponents.shape, dtype=np.int64)
    for exponent in np.unique(cleared_exponents):
        factors[cleared_exponents == exponent] = pow(2, int(exponent), prime)
    real = quantized[:, :, 0].astype(np.int64) * factors % prime
    imaginary = quantized[:, :, 1].astype(np.int64) * factors % prime
    return real, imaginary


def _gaussian_determinant(
    real_input: Int64Matrix,
    imaginary_input: Int64Matrix,
    prime: Prime,
) -> tuple[NonnegativeInteger, GaussianResidue]:
    real = real_input.copy()
    imaginary = imaginary_input.copy()
    order = real.shape[0]
    rank = 0
    determinant_real = 1
    determinant_imaginary = 0
    sign = 1
    for column in range(order):
        candidates = np.flatnonzero((real[rank:, column] != 0) | (imaginary[rank:, column] != 0))
        if candidates.size == 0:
            continue
        pivot_row = rank + int(candidates[0])
        if pivot_row != rank:
            real[[rank, pivot_row], :] = real[[pivot_row, rank], :]
            imaginary[[rank, pivot_row], :] = imaginary[[pivot_row, rank], :]
            sign = -sign
        pivot_real = int(real[rank, column])
        pivot_imaginary = int(imaginary[rank, column])
        previous_real = determinant_real
        determinant_real = (
            previous_real * pivot_real - determinant_imaginary * pivot_imaginary
        ) % prime
        determinant_imaginary = (
            previous_real * pivot_imaginary + determinant_imaginary * pivot_real
        ) % prime
        pivot_norm = (pivot_real * pivot_real + pivot_imaginary * pivot_imaginary) % prime
        inverse_norm = pow(pivot_norm, prime - 2, prime)
        inverse_real = pivot_real * inverse_norm % prime
        inverse_imaginary = -pivot_imaginary * inverse_norm % prime
        if rank + 1 < order:
            factor_real = (
                real[rank + 1 :, column] * inverse_real
                - imaginary[rank + 1 :, column] * inverse_imaginary
            ) % prime
            factor_imaginary = (
                real[rank + 1 :, column] * inverse_imaginary
                + imaginary[rank + 1 :, column] * inverse_real
            ) % prime
            pivot_real_tail = real[rank, column:]
            pivot_imaginary_tail = imaginary[rank, column:]
            product_real = (
                factor_real[:, None] * pivot_real_tail[None, :]
                - factor_imaginary[:, None] * pivot_imaginary_tail[None, :]
            ) % prime
            product_imaginary = (
                factor_real[:, None] * pivot_imaginary_tail[None, :]
                + factor_imaginary[:, None] * pivot_real_tail[None, :]
            ) % prime
            real[rank + 1 :, column:] = (real[rank + 1 :, column:] - product_real) % prime
            imaginary[rank + 1 :, column:] = (
                imaginary[rank + 1 :, column:] - product_imaginary
            ) % prime
        rank += 1
        if rank == order:
            break
    if rank != order:
        return rank, (0, 0)
    if sign < 0:
        determinant_real = -determinant_real % prime
        determinant_imaginary = -determinant_imaginary % prime
    return rank, (determinant_real, determinant_imaginary)


def _prime_witness(prime: Prime) -> PrimeWitness:
    real, imaginary = _cleared_minor_mod_prime(prime)
    rank, determinant = _gaussian_determinant(real, imaginary, prime)
    norm = (determinant[0] * determinant[0] + determinant[1] * determinant[1]) % prime
    if rank != MINOR_ORDER or determinant == (0, 0) or norm == 0:
        raise ValueError("the B250 exact modular witness vanished")
    return PrimeWitness(
        prime=prime,
        trial_division_limit=math.isqrt(prime),
        prime_verified_by_exhaustive_trial_division=True,
        prime_modulo_four=3,
        extension_field="F_p[t]/(t^2+1)",
        rank=MINOR_ORDER,
        determinant=determinant,
        determinant_norm=norm,
        determinant_nonzero=True,
    )


def _payload_fields() -> tuple[
    DependencyLedger,
    MinorIdentity,
    tuple[PrimeWitness, PrimeWitness, PrimeWitness],
    ExactGramConstruction,
    PreconditionerIdentity,
    CoercivityTheorem,
    InjectivityTheorem,
    TruthBoundary,
]:
    dependencies = DependencyLedger(
        b249_source_sha256=B249_SOURCE_SHA256,
        b249_report_sha256=B249_REPORT_SHA256,
        b249_payload_sha256=B249_PAYLOAD_SHA256,
        b249_archive_sha256=B249_ARCHIVE_SHA256,
        proof_sha256=PROOF_SHA256,
    )
    minor = MinorIdentity(
        order=MINOR_ORDER,
        row_indices=SELECTED_ROWS,
        row_indices_sha256=ROW_INDICES_SHA256,
        selected_modes_sha256=SELECTED_MODES_SHA256,
        selected_quantized_sha256=SELECTED_QUANTIZED_SHA256,
        selected_exponents_sha256=SELECTED_EXPONENTS_SHA256,
        clearing_shifts_sha256=CLEARING_SHIFTS_SHA256,
        cleared_exponents_sha256=CLEARED_EXPONENTS_SHA256,
        exact_minor_sha256=EXACT_MINOR_SHA256,
        archive_selection_sha256=SELECTION_SHA256,
        selected_rows_strictly_increasing=True,
        selected_rows_nonzero=True,
        minimum_clearing_shift=22,
        maximum_clearing_shift=62,
        clearing_shift_sum=5985,
        minimum_cleared_exponent=0,
        maximum_cleared_exponent=59,
    )
    witnesses = (
        _prime_witness(PRIMES[0]),
        _prime_witness(PRIMES[1]),
        _prime_witness(PRIMES[2]),
    )
    exact_grams, diffusion_gram = _exact_grams()
    preconditioner = PreconditionerIdentity(
        path="research/runs/b250-exact-trial-injectivity/b250-preconditioner.npy",
        byte_count=374_672,
        file_sha256=PRECONDITIONER_SHA256,
        raw_sha256=PRECONDITIONER_RAW_SHA256,
        shape=(MINOR_ORDER, MINOR_ORDER, 2),
        dtype="<i8",
        dyadic_bits=PRECONDITIONER_BITS,
        eigensolver_used_in_certificate_replay=False,
    )
    coercivity = _coercivity_theorem(diffusion_gram)
    theorem = InjectivityTheorem(
        clearing_relation="A=U_R*diag(2^E)",
        determinant_relation="det(U_R)=2^-5985*det(A)",
        coefficient_ring="Z[i]",
        trial_field="Q(i)_subset_C",
        one_nonzero_modular_determinant_suffices=True,
        exact_trial_injective=True,
        complex_column_rank=MINOR_ORDER,
        gaussian_rational_column_rank=MINOR_ORDER,
        rational_realification_rank=306,
    )
    truth = TruthBoundary(
        exact_trial_injectivity_proved=True,
        quantitative_weighted_gram_lower_bound_proved=True,
        basis_grams_exact=True,
        exact_basis_norm_upper_bounds_proved=True,
        finite_head_action_gram_directed=False,
        exact_current_profile_lower_matrix_positive=False,
        current_adjoint_kernel_decided=False,
        external_source_compatibility_decided=False,
        stationary_root_constructed=False,
        trajectory_controlled=False,
        navier_stokes_regularity_proved=False,
        clay_problem_solved=False,
        literature_novelty_claimed=False,
    )
    return (
        dependencies,
        minor,
        witnesses,
        exact_grams,
        preconditioner,
        coercivity,
        theorem,
        truth,
    )


def build_b250_exact_trial_injectivity() -> B250ExactTrialInjectivityReport:
    (
        dependencies,
        minor,
        witnesses,
        exact_grams,
        preconditioner,
        coercivity,
        theorem,
        truth,
    ) = _payload_fields()
    payload = B250Payload(
        dependencies=dependencies,
        minor=minor,
        witnesses=witnesses,
        exact_grams=exact_grams,
        preconditioner=preconditioner,
        coercivity=coercivity,
        theorem=theorem,
        truth=truth,
    )
    return B250ExactTrialInjectivityReport(
        schema_version="b250-exact-trial-injectivity-v1",
        verdict=VERDICT,
        payload=payload,
        payload_sha256=hashlib.sha256(payload.model_dump_json().encode()).hexdigest(),
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the B250 exact injectivity certificate.")
    parser.add_argument("output", type=Path)
    arguments = parser.parse_args()
    report = build_b250_exact_trial_injectivity()
    arguments.output.parent.mkdir(parents=True, exist_ok=True)
    arguments.output.write_text(report.model_dump_json(indent=2) + "\n", encoding="utf-8")
    LOGGER.info("wrote B250 report=%s digest=%s", arguments.output, report.payload_sha256)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    main()
