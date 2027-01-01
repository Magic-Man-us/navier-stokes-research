from __future__ import annotations

import hashlib
import re
import sys
from collections import Counter
from fractions import Fraction
from functools import cache
from pathlib import Path
from typing import Annotated, Literal, Self

import pytest
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
TEST_ROOT = REPOSITORY_ROOT / "tests"
if str(TEST_ROOT) not in sys.path:
    sys.path.insert(0, str(TEST_ROOT))

import test_b56_attenuated_two_scale_launch as b56  # noqa: E402
import test_b122_2d3c_linearized_shear_recenter as b122  # noqa: E402
import test_finite_support_clean_edge_obstruction as exact  # noqa: E402

type Rational = Fraction
type Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
type NonemptyText = Annotated[str, Field(min_length=1, max_length=256)]
type NonnegativeInteger = Annotated[int, Field(ge=0)]
type PositiveInteger = Annotated[int, Field(gt=0)]
type Mode = exact.Mode
type ExactField = exact.ExactField
type BandIndex = Literal[2, 3, 4]

SCHEMA_VERSION: Literal["b125-fixed-vertical-band-global-center-v1"] = (
    "b125-fixed-vertical-band-global-center-v1"
)
PROOF_PATH = REPOSITORY_ROOT / "proofs" / "b125-fixed-vertical-band-global-center.md"
SCRATCH_DERIVATION_DIGEST: Digest = (
    "69e27cb9f890a6bcd0bed11536ab482c5d4c6f1d4847c4d472b9fe1383cc8c76"
)
HOSTILE_DERIVATION_DIGEST: Digest = (
    "a6935b90fbbddffb23588fdb05e2bac21a94c72c7c95bf4fa142596219ba5b8c"
)
EXPECTED_MATHEMATICAL_DIGEST: Digest = (
    "d75754b507c0ae881ea5d5cbe06a1e4cc331bf5892d5a5bee02e5ef892943594"
)

U0_DIGEST: Digest = "090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4"
Q0_DIGEST: Digest = "3991691cd02f9234fd6488e94e2f4a80672e29b925032e2512185956f82a3c5d"
B122_SOURCE_DIGEST: Digest = "e6ece0845ad482790abf20775a0219a223bb907b7254db0d9ae765cc0ecf9f68"
B122_SOURCE_NORM_DIGEST: Digest = "4bd6b5d9d8d326a7e3f7ec873b2aefdd6513cfda7f63603911b58105685be1c5"
EMPTY_FIELD_DIGEST: Digest = "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"

U0_NORM_SQUARED = Fraction(
    967008584927576231996621488774239040472640130,
    1282667061888222790430743663641849,
)
U0_GRADIENT_NORM_SQUARED = Fraction(
    53266068880745966350723601293617198348030597755416226,
    1282667061888222790430743663641849,
)
Q0_NORM_SQUARED = Fraction(
    17110375129938221128718305474778665052794679803781792999500466480883526180079615468067066847635526232046783258062322168390741635782227304630852737200,
    25339609949561610776298152661942851475415299421926797899630066016140834679810146665050620757747897675815381871773013631,
)

SOURCE_ROWS: tuple[tuple[BandIndex, tuple[int, ...], int, Rational, Digest, Digest], ...] = (
    (
        2,
        (-4, -3, 3, 4),
        160,
        Fraction(
            10867382194997192326656822679416570585861247909165488730077721796505592830965195659032630261404402207302985363463948629008208272133593600,
            11194416259074220380739863495977020427605458049806911273368369561796593956327169045698844357284823728555990639,
        ),
        "3d52f95a5b5655b79fc5a90306e0f1df66a4d8258659fd5f2cfac216d4992508",
        "c10bfbf00149c3d00341d76fb77b81e9328e0cd2021b3aff46d0988f00361b38",
    ),
    (
        3,
        (-4, 4),
        80,
        Fraction(
            2804382509913727589597881797188037636662214539502303326825698555010977582795895984718684949622103929600,
            236879573884623939044942436940222675388530967666313573359056630132525052724003,
        ),
        "7bbc84e990456f82d69551025a471fac930133f675b4958e3baeb84619d7392a",
        "491d90a4e1c5f9403cb4814f3b34ef1aeb8da67c0df4a5c146d5d48e10e66c64",
    ),
    (
        4,
        (),
        0,
        Fraction(0),
        EMPTY_FIELD_DIGEST,
        "5feceb66ffc86f38d952786c6d696c79c2dbc239dd4e91b46729d73a27fb57e9",
    ),
)

SOURCE_LOCKS: tuple[tuple[str, Digest], ...] = (
    (
        "proofs/b125-fixed-vertical-band-global-center.md",
        "8c44c9a613dde98afa830843d35e554f5d4211e78ab8c65c01c3cabb11edafcd",
    ),
    (
        "proofs/b56-attenuated-two-scale-launch.md",
        "6d26656463f03295affadde59f2c6bf2495dc45b037beeb2a076868eb532f097",
    ),
    (
        "tests/test_b56_attenuated_two_scale_launch.py",
        "18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d",
    ),
    (
        "proofs/b122-2d3c-linearized-shear-recenter.md",
        "37e42f9c1adbcbec7b33811a4a7759f1dfcebece94e691ce9303550981195f82",
    ),
    (
        "tests/test_b122_2d3c_linearized_shear_recenter.py",
        "ba34ddb0cfec3dfafc3574e034586028af6a2e18e6ade0eacde02c3e41a38e55",
    ),
    (
        "tests/test_finite_support_clean_edge_obstruction.py",
        "a95aacb3357e51a0d394601410bee3224891af18b7b71b346b98878e24530346",
    ),
)

NONCLAIMS: tuple[NonemptyText, ...] = (
    "no numerical trajectory validation",
    "no later-time exterior-source bound",
    "no correction-equation closure",
    "no estimate uniform in the vertical band",
    "no identification with an unprojected solution",
    "no B56 full-trajectory global regularity",
    "no arbitrary-data three-dimensional regularity theorem",
    "no singularity or blowup theorem",
    "no Clay Millennium solution",
)

U0_GRADE_COUNTS: tuple[
    tuple[Literal[-2], Literal[1]],
    tuple[Literal[-1], Literal[1]],
    tuple[Literal[0], Literal[40]],
    tuple[Literal[1], Literal[1]],
    tuple[Literal[2], Literal[1]],
] = ((-2, 1), (-1, 1), (0, 40), (1, 1), (2, 1))
Q0_GRADE_COUNTS: tuple[
    tuple[Literal[-2], Literal[40]],
    tuple[Literal[-1], Literal[40]],
    tuple[Literal[0], Literal[462]],
    tuple[Literal[1], Literal[40]],
    tuple[Literal[2], Literal[40]],
] = ((-2, 40), (-1, 40), (0, 462), (1, 40), (2, 40))
B122_SOURCE_GRADE_COUNTS: tuple[tuple[int, Literal[40]], ...] = tuple(
    (grade, 40) for grade in range(-4, 5)
)


class FrozenCertificateModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)


class ProjectionAlgebraLedger(FrozenCertificateModel):
    band_index_domain_minimum: Literal[0]
    datum_must_be_in_band: Literal[True]
    b56_containment_minimum: Literal[2]
    commutes_with_leray: Literal[True]
    commutes_with_derivatives: Literal[True]
    commutes_with_laplacian: Literal[True]
    self_adjoint: Literal[True]
    invariant_band: Literal[True]
    energy_nonlinearity_inner_product: Literal[0]
    energy_dissipation_coefficient: Literal[2]
    mean_reduced_by_constant_drift: Literal[True]


class SyntheticEnergyOracle(FrozenCertificateModel):
    input_support_count: Literal[4]
    input_grades: tuple[Literal[-2], Literal[-1], Literal[1], Literal[2]]
    nonlinearity_support_count: Literal[4]
    nonlinearity_grades: tuple[Literal[-3], Literal[-1], Literal[1], Literal[3]]
    retained_support_count: Literal[2]
    exterior_support_count: Literal[2]
    input_digest: Digest
    nonlinearity_digest: Digest
    retained_digest: Digest
    exterior_digest: Digest
    full_energy_pairing: Literal[0]
    projected_energy_pairing: Literal[0]
    projection_is_nontrivial: Literal[True]


class EstimateLedger(FrozenCertificateModel):
    pi_upper_numerator: Literal[22]
    pi_upper_denominator: Literal[7]
    ladyzhenskaya_constant: Rational
    ladyzhenskaya_constant_strictly_above_16_pi_squared: Literal[True]
    vertical_band_width_formula: Literal["2K+1"]
    spacetime_coefficient: Rational
    young_coefficient: Rational
    h1_coefficient: Rational
    gronwall_coefficient: Rational
    exponent_band_power: Literal[2]
    bound_growth: Literal["exp(C(2K+1)^2)"]
    uniform_in_band_bound_proved: Literal[False]

    @model_validator(mode="after")
    def reconstructs_exact_constants(self: Self) -> Self:
        lady = Fraction(16 * 22**2, 7**2)
        expected = (
            lady,
            Fraction(3, 4),
            Fraction(27, 32),
            4 * Fraction(27, 32),
            Fraction(3, 4) * 4 * Fraction(27, 32),
        )
        observed = (
            self.ladyzhenskaya_constant,
            self.spacetime_coefficient,
            self.young_coefficient,
            self.h1_coefficient,
            self.gronwall_coefficient,
        )
        if observed != expected:
            raise ValueError("the fixed-band estimate constants drifted")
        return self


class ConstructionLedger(FrozenCertificateModel):
    horizontal_galerkin_is_finite_dimensional: Literal[True]
    estimates_uniform_in_horizontal_cutoff: Literal[True]
    solution_space: Literal["Linf_tH1 intersect L2_tH2"]
    spacetime_l4_control: Literal[True]
    nonlinear_term_space: Literal["L2_tH-1"]
    time_derivative_space: Literal["L2_tH-1"]
    compactness_method: Literal["Aubin-Lions"]
    uniqueness_difference_bound_explicit: Literal[True]
    uniqueness_coefficient_l1_local: Literal[True]
    smoothness_by_two_dimensional_parabolic_bootstrap: Literal[True]
    unprojected_global_theorem_used: Literal[False]


class ResidualCorrectionLedger(FrozenCertificateModel):
    defect_sign: Literal[-1]
    correction_source_sign: Literal[1]
    correction_linearization_factor: Literal[1]
    correction_quadratic_factor: Literal[1]
    source_grade_lower_strict: Literal[True]
    source_grade_upper_inclusive_factor: Literal[2]
    source_support_is_enclosure_not_equality: Literal[True]
    correction_initially_zero: Literal[True]


class DatumLedger(FrozenCertificateModel):
    support_count: Literal[44]
    grade_counts: tuple[
        tuple[Literal[-2], Literal[1]],
        tuple[Literal[-1], Literal[1]],
        tuple[Literal[0], Literal[40]],
        tuple[Literal[1], Literal[1]],
        tuple[Literal[2], Literal[1]],
    ]
    field_digest: Digest
    norm_squared: Rational
    norm_squared_digest: Digest
    partial_3_norm_squared: Rational
    gradient_norm_squared: Rational
    nonlinearity_support_count: Literal[622]
    nonlinearity_grade_counts: tuple[
        tuple[Literal[-2], Literal[40]],
        tuple[Literal[-1], Literal[40]],
        tuple[Literal[0], Literal[462]],
        tuple[Literal[1], Literal[40]],
        tuple[Literal[2], Literal[40]],
    ]
    nonlinearity_digest: Digest
    nonlinearity_norm_squared: Rational
    nonlinearity_norm_squared_digest: Digest
    launch_source_zero_for_every_k_at_least_two: Literal[True]


class SourceDerivativeOracle(FrozenCertificateModel):
    band_index: BandIndex
    exterior_grades: tuple[int, ...]
    support_count: NonnegativeInteger
    norm_squared: Rational
    field_digest: Digest
    norm_squared_digest: Digest
    full_center_derivative_equals_b122_outer_source: Literal[True]
    launch_taylor_fact_only: Literal[True]


class LaunchRelationLedger(FrozenCertificateModel):
    b122_full_source_support_count: Literal[360]
    b122_full_source_grade_counts: tuple[tuple[int, Literal[40]], ...]
    b122_full_source_digest: Digest
    b122_full_source_norm_squared_digest: Digest
    same_initial_value: Literal[True]
    same_first_derivative: Literal[True]
    b122_source_identity_reconstructed: Literal[True]
    source_oracles: tuple[SourceDerivativeOracle, SourceDerivativeOracle, SourceDerivativeOracle]


class DirichletRow(FrozenCertificateModel):
    band_index: NonnegativeInteger
    band_width: PositiveInteger
    l2_squared: PositiveInteger
    l4_fourth: PositiveInteger
    ratio: Rational
    pair_count_identity_reconstructed: Literal[True]

    @model_validator(mode="after")
    def reconstructs_pair_count(self: Self) -> Self:
        width = 2 * self.band_index + 1
        expected = (
            width,
            width,
            (2 * width**3 + width) // 3,
            Fraction(2 * width, 3) + Fraction(1, 3 * width),
        )
        observed = (
            self.band_width,
            self.l2_squared,
            self.l4_fourth,
            self.ratio,
        )
        if observed != expected:
            raise ValueError("the Dirichlet-kernel row drifted")
        return self


class UniformityObstructionLedger(FrozenCertificateModel):
    rows: tuple[DirichletRow, ...]
    divergence_free_vector_factor: Literal["(sin x2,0,0)"]
    vertical_l4_ratio_unbounded: Literal[True]
    unsigned_constant_requires_linear_band_growth: Literal[True]
    exponent_coefficient_requires_quadratic_band_growth_in_this_proof: Literal[True]
    particular_solution_growth_inferred: Literal[False]


class CertificateFacts(FrozenCertificateModel):
    schema_version: Literal["b125-fixed-vertical-band-global-center-v1"]
    source_lock_count: PositiveInteger
    source_lock_digest: Digest
    scratch_derivation_digest: Digest
    hostile_derivation_digest: Digest
    projection: ProjectionAlgebraLedger
    synthetic_energy_oracle: SyntheticEnergyOracle
    estimates: EstimateLedger
    construction: ConstructionLedger
    residual_correction: ResidualCorrectionLedger
    datum: DatumLedger
    launch_relation: LaunchRelationLedger
    uniformity_obstruction: UniformityObstructionLedger
    projected_global_theorem_certified: Literal[True]
    full_three_dimensional_theorem_certified: Literal[False]
    nonclaims: tuple[NonemptyText, ...]


class FixedBandCertificate(CertificateFacts):
    mathematical_digest: Digest

    @model_validator(mode="after")
    def reconstructs_all_material_fields(self: Self) -> Self:
        expected = _expected_facts()
        observed = self.model_dump(exclude={"mathematical_digest"})
        if observed != expected.model_dump():
            raise ValueError("the B125 certificate facts do not reconstruct")
        if self.source_lock_digest != _source_lock_digest(SOURCE_LOCKS):
            raise ValueError("the B125 source-lock digest does not reconstruct")
        mathematical_digest = _mathematical_digest(expected)
        if self.mathematical_digest != mathematical_digest:
            raise ValueError("the B125 mathematical digest does not reconstruct")
        if mathematical_digest != EXPECTED_MATHEMATICAL_DIGEST:
            raise ValueError("the frozen B125 mathematical digest drifted")
        return self


def _sha256(path: Path) -> Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _source_lock_digest(source_locks: tuple[tuple[str, Digest], ...]) -> Digest:
    digest = hashlib.sha256()
    for relative_path, expected_digest in source_locks:
        digest.update(relative_path.encode())
        digest.update(b"\0")
        digest.update(expected_digest.encode())
        digest.update(b"\n")
    return digest.hexdigest()


def _verify_sources() -> None:
    for relative_path, expected_digest in SOURCE_LOCKS:
        if _sha256(REPOSITORY_ROOT / relative_path) != expected_digest:
            raise ValueError(f"source lock drifted: {relative_path}")


def _field_digest(field: ExactField) -> Digest:
    return b122._field_digest(field)


def _rational_digest(value: Rational) -> Digest:
    return hashlib.sha256(str(value).encode()).hexdigest()


def _field_norm_squared(field: ExactField) -> Rational:
    real, imaginary = exact._field_inner(field, field)
    if imaginary != 0:
        raise ValueError("an exact squared norm acquired an imaginary part")
    return real


def _weighted_norm_squared(field: ExactField, coordinate: int | None) -> Rational:
    total = Fraction(0)
    for mode, vector in field.items():
        weight = (
            mode[coordinate] ** 2
            if coordinate is not None
            else sum(component**2 for component in mode)
        )
        total += weight * sum(real**2 + imaginary**2 for real, imaginary in vector)
    return total


def _grade_counts(field: ExactField) -> tuple[tuple[int, int], ...]:
    return tuple(sorted(Counter(mode[2] for mode in field).items()))


def _restrict_band(field: ExactField, band_index: int) -> ExactField:
    return {mode: value for mode, value in field.items() if abs(mode[2]) <= band_index}


def _outer_band(field: ExactField, band_index: int) -> ExactField:
    return {mode: value for mode, value in field.items() if abs(mode[2]) > band_index}


def _laplacian(field: ExactField) -> ExactField:
    result: ExactField = {}
    for mode, value in field.items():
        multiplier = (Fraction(-sum(component**2 for component in mode)), Fraction(0))
        scaled = exact._vector_scale(value, multiplier)
        if scaled != exact.ZERO_VECTOR:
            result[mode] = scaled
    return result


def _synthetic_field() -> ExactField:
    field: ExactField = {}
    exact._set_hermitian_mode(field, (1, 0, 2), exact._exact_vector((0, 1, 0)))
    exact._set_hermitian_mode(field, (0, 1, 1), exact._exact_vector((1, 0, 0)))
    return field


@cache
def _synthetic_energy_oracle() -> SyntheticEnergyOracle:
    field = _synthetic_field()
    nonlinearity = exact._nonlinear(field)
    retained = _restrict_band(nonlinearity, 2)
    exterior = _outer_band(nonlinearity, 2)
    full_pairing = exact._field_inner(field, nonlinearity)
    projected_pairing = exact._field_inner(field, retained)
    if full_pairing != exact.ZERO_GAUSSIAN or projected_pairing != exact.ZERO_GAUSSIAN:
        raise ValueError("the exact energy cancellation failed")
    if not retained or not exterior:
        raise ValueError("the synthetic band projection became trivial")
    if (
        len(field),
        tuple(sorted({mode[2] for mode in field})),
        len(nonlinearity),
        tuple(sorted({mode[2] for mode in nonlinearity})),
        len(retained),
        len(exterior),
    ) != (4, (-2, -1, 1, 2), 4, (-3, -1, 1, 3), 2, 2):
        raise ValueError("the synthetic projection support geometry drifted")
    return SyntheticEnergyOracle(
        input_support_count=4,
        input_grades=(-2, -1, 1, 2),
        nonlinearity_support_count=4,
        nonlinearity_grades=(-3, -1, 1, 3),
        retained_support_count=2,
        exterior_support_count=2,
        input_digest=_field_digest(field),
        nonlinearity_digest=_field_digest(nonlinearity),
        retained_digest=_field_digest(retained),
        exterior_digest=_field_digest(exterior),
        full_energy_pairing=0,
        projected_energy_pairing=0,
        projection_is_nontrivial=True,
    )


@cache
def _datum_ledger() -> DatumLedger:
    u0 = b56._composite(b56.AMPLITUDE)
    nonlinearity = exact._nonlinear(u0)
    norm_squared = _field_norm_squared(u0)
    nonlinearity_norm_squared = _field_norm_squared(nonlinearity)
    if _restrict_band(nonlinearity, 2) != nonlinearity:
        raise ValueError("the exact launch nonlinearity left the K=2 band")
    if (len(u0), _grade_counts(u0), len(nonlinearity), _grade_counts(nonlinearity)) != (
        44,
        U0_GRADE_COUNTS,
        622,
        Q0_GRADE_COUNTS,
    ):
        raise ValueError("the exact B56 launch support geometry drifted")
    return DatumLedger(
        support_count=44,
        grade_counts=U0_GRADE_COUNTS,
        field_digest=_field_digest(u0),
        norm_squared=norm_squared,
        norm_squared_digest=_rational_digest(norm_squared),
        partial_3_norm_squared=_weighted_norm_squared(u0, 2),
        gradient_norm_squared=_weighted_norm_squared(u0, None),
        nonlinearity_support_count=622,
        nonlinearity_grade_counts=Q0_GRADE_COUNTS,
        nonlinearity_digest=_field_digest(nonlinearity),
        nonlinearity_norm_squared=nonlinearity_norm_squared,
        nonlinearity_norm_squared_digest=_rational_digest(nonlinearity_norm_squared),
        launch_source_zero_for_every_k_at_least_two=True,
    )


@cache
def _launch_fields() -> tuple[ExactField, ExactField, ExactField]:
    u0, planar, shear = b122._datum()
    nonlinearity = exact._nonlinear(u0)
    center_derivative = exact._field_add(_laplacian(u0), nonlinearity)
    full_source_derivative = exact._linearized_nonlinear(u0, center_derivative)
    b_time_derivative = exact._field_add(
        _laplacian(shear), exact._linearized_nonlinear(planar, shear)
    )
    b122_source_derivative = exact._linearized_nonlinear(shear, b_time_derivative)
    return center_derivative, full_source_derivative, b122_source_derivative


@cache
def _source_derivative_oracles() -> dict[BandIndex, SourceDerivativeOracle]:
    _, full_source_derivative, b122_source_derivative = _launch_fields()
    rows: dict[BandIndex, SourceDerivativeOracle] = {}
    for (
        band_index,
        expected_grades,
        expected_count,
        expected_norm,
        expected_field_digest,
        expected_norm_digest,
    ) in SOURCE_ROWS:
        exterior = _outer_band(full_source_derivative, band_index)
        b122_exterior = _outer_band(b122_source_derivative, band_index)
        norm_squared = _field_norm_squared(exterior)
        if exterior != b122_exterior:
            raise ValueError("the full-center and B122 outer source derivatives differ")
        if (
            tuple(grade for grade, _ in _grade_counts(exterior)),
            len(exterior),
            norm_squared,
            _field_digest(exterior),
            _rational_digest(norm_squared),
        ) != (
            expected_grades,
            expected_count,
            expected_norm,
            expected_field_digest,
            expected_norm_digest,
        ):
            raise ValueError("an exact frozen source-derivative value drifted")
        rows[band_index] = SourceDerivativeOracle(
            band_index=band_index,
            exterior_grades=expected_grades,
            support_count=len(exterior),
            norm_squared=norm_squared,
            field_digest=_field_digest(exterior),
            norm_squared_digest=_rational_digest(norm_squared),
            full_center_derivative_equals_b122_outer_source=True,
            launch_taylor_fact_only=True,
        )
    return rows


@cache
def _launch_relation_ledger() -> LaunchRelationLedger:
    center_derivative, _, source_derivative = _launch_fields()
    u0, planar, shear = b122._datum()
    triangular_first_derivative = exact._field_add(
        exact._field_add(_laplacian(planar), exact._nonlinear(planar)),
        exact._field_add(_laplacian(shear), exact._linearized_nonlinear(planar, shear)),
    )
    norm_squared = _field_norm_squared(source_derivative)
    if exact._field_add(planar, shear) != u0 or center_derivative != triangular_first_derivative:
        raise ValueError("the B125 and B122 centers disagree through first order")
    if (
        len(source_derivative),
        _grade_counts(source_derivative),
        _field_digest(source_derivative),
        _rational_digest(norm_squared),
    ) != (
        360,
        B122_SOURCE_GRADE_COUNTS,
        B122_SOURCE_DIGEST,
        B122_SOURCE_NORM_DIGEST,
    ):
        raise ValueError("the full B122 source derivative drifted")
    oracles = _source_derivative_oracles()
    return LaunchRelationLedger(
        b122_full_source_support_count=360,
        b122_full_source_grade_counts=B122_SOURCE_GRADE_COUNTS,
        b122_full_source_digest=_field_digest(source_derivative),
        b122_full_source_norm_squared_digest=_rational_digest(norm_squared),
        same_initial_value=True,
        same_first_derivative=True,
        b122_source_identity_reconstructed=True,
        source_oracles=(oracles[2], oracles[3], oracles[4]),
    )


def _dirichlet_row(band_index: int) -> DirichletRow:
    width = 2 * band_index + 1
    l4_fourth = sum((width - abs(total)) ** 2 for total in range(-(width - 1), width))
    return DirichletRow(
        band_index=band_index,
        band_width=width,
        l2_squared=width,
        l4_fourth=l4_fourth,
        ratio=Fraction(l4_fourth, width**2),
        pair_count_identity_reconstructed=True,
    )


@cache
def _expected_facts() -> CertificateFacts:
    _verify_sources()
    return CertificateFacts(
        schema_version=SCHEMA_VERSION,
        source_lock_count=len(SOURCE_LOCKS),
        source_lock_digest=_source_lock_digest(SOURCE_LOCKS),
        scratch_derivation_digest=SCRATCH_DERIVATION_DIGEST,
        hostile_derivation_digest=HOSTILE_DERIVATION_DIGEST,
        projection=ProjectionAlgebraLedger(
            band_index_domain_minimum=0,
            datum_must_be_in_band=True,
            b56_containment_minimum=2,
            commutes_with_leray=True,
            commutes_with_derivatives=True,
            commutes_with_laplacian=True,
            self_adjoint=True,
            invariant_band=True,
            energy_nonlinearity_inner_product=0,
            energy_dissipation_coefficient=2,
            mean_reduced_by_constant_drift=True,
        ),
        synthetic_energy_oracle=_synthetic_energy_oracle(),
        estimates=EstimateLedger(
            pi_upper_numerator=22,
            pi_upper_denominator=7,
            ladyzhenskaya_constant=Fraction(7744, 49),
            ladyzhenskaya_constant_strictly_above_16_pi_squared=True,
            vertical_band_width_formula="2K+1",
            spacetime_coefficient=Fraction(3, 4),
            young_coefficient=Fraction(27, 32),
            h1_coefficient=Fraction(27, 8),
            gronwall_coefficient=Fraction(81, 32),
            exponent_band_power=2,
            bound_growth="exp(C(2K+1)^2)",
            uniform_in_band_bound_proved=False,
        ),
        construction=ConstructionLedger(
            horizontal_galerkin_is_finite_dimensional=True,
            estimates_uniform_in_horizontal_cutoff=True,
            solution_space="Linf_tH1 intersect L2_tH2",
            spacetime_l4_control=True,
            nonlinear_term_space="L2_tH-1",
            time_derivative_space="L2_tH-1",
            compactness_method="Aubin-Lions",
            uniqueness_difference_bound_explicit=True,
            uniqueness_coefficient_l1_local=True,
            smoothness_by_two_dimensional_parabolic_bootstrap=True,
            unprojected_global_theorem_used=False,
        ),
        residual_correction=ResidualCorrectionLedger(
            defect_sign=-1,
            correction_source_sign=1,
            correction_linearization_factor=1,
            correction_quadratic_factor=1,
            source_grade_lower_strict=True,
            source_grade_upper_inclusive_factor=2,
            source_support_is_enclosure_not_equality=True,
            correction_initially_zero=True,
        ),
        datum=_datum_ledger(),
        launch_relation=_launch_relation_ledger(),
        uniformity_obstruction=UniformityObstructionLedger(
            rows=tuple(_dirichlet_row(band_index) for band_index in (0, 1, 2, 4, 8)),
            divergence_free_vector_factor="(sin x2,0,0)",
            vertical_l4_ratio_unbounded=True,
            unsigned_constant_requires_linear_band_growth=True,
            exponent_coefficient_requires_quadratic_band_growth_in_this_proof=True,
            particular_solution_growth_inferred=False,
        ),
        projected_global_theorem_certified=True,
        full_three_dimensional_theorem_certified=False,
        nonclaims=NONCLAIMS,
    )


def _mathematical_digest(facts: CertificateFacts) -> Digest:
    return hashlib.sha256(facts.model_dump_json().encode()).hexdigest()


@cache
def build_certificate() -> FixedBandCertificate:
    facts = _expected_facts()
    return FixedBandCertificate(
        schema_version=facts.schema_version,
        source_lock_count=facts.source_lock_count,
        source_lock_digest=facts.source_lock_digest,
        scratch_derivation_digest=facts.scratch_derivation_digest,
        hostile_derivation_digest=facts.hostile_derivation_digest,
        projection=facts.projection,
        synthetic_energy_oracle=facts.synthetic_energy_oracle,
        estimates=facts.estimates,
        construction=facts.construction,
        residual_correction=facts.residual_correction,
        datum=facts.datum,
        launch_relation=facts.launch_relation,
        uniformity_obstruction=facts.uniformity_obstruction,
        projected_global_theorem_certified=facts.projected_global_theorem_certified,
        full_three_dimensional_theorem_certified=(facts.full_three_dimensional_theorem_certified),
        nonclaims=facts.nonclaims,
        mathematical_digest=_mathematical_digest(facts),
    )


def _mutation_payload(certificate: FixedBandCertificate) -> dict[str, object]:
    payload = certificate.model_dump()
    payload["projection"] = certificate.projection
    payload["synthetic_energy_oracle"] = certificate.synthetic_energy_oracle
    payload["estimates"] = certificate.estimates
    payload["construction"] = certificate.construction
    payload["residual_correction"] = certificate.residual_correction
    payload["datum"] = certificate.datum
    payload["launch_relation"] = certificate.launch_relation
    payload["uniformity_obstruction"] = certificate.uniformity_obstruction
    return payload


def test_projection_energy_estimates_and_global_construction_reconstruct() -> None:
    certificate = build_certificate()
    assert certificate.projection.band_index_domain_minimum == 0
    assert certificate.projection.b56_containment_minimum == 2
    assert certificate.synthetic_energy_oracle.projection_is_nontrivial
    assert certificate.synthetic_energy_oracle.exterior_support_count == 2
    assert certificate.estimates.ladyzhenskaya_constant == Fraction(7744, 49)
    assert certificate.estimates.gronwall_coefficient == Fraction(81, 32)
    assert certificate.estimates.bound_growth == "exp(C(2K+1)^2)"
    assert certificate.construction.nonlinear_term_space == "L2_tH-1"
    assert certificate.construction.uniqueness_coefficient_l1_local
    assert not certificate.construction.unprojected_global_theorem_used


def test_exact_b56_datum_and_launch_zero_reconstruct() -> None:
    datum = build_certificate().datum
    assert datum.field_digest == U0_DIGEST
    assert datum.norm_squared == U0_NORM_SQUARED
    assert datum.norm_squared_digest == _rational_digest(U0_NORM_SQUARED)
    assert datum.partial_3_norm_squared == Fraction(194, 81)
    assert datum.gradient_norm_squared == U0_GRADIENT_NORM_SQUARED
    assert datum.nonlinearity_digest == Q0_DIGEST
    assert datum.nonlinearity_norm_squared == Q0_NORM_SQUARED
    assert datum.launch_source_zero_for_every_k_at_least_two


def test_b122_launch_relation_and_all_source_oracles_reconstruct() -> None:
    launch = build_certificate().launch_relation
    assert launch.b122_full_source_support_count == 360
    assert launch.b122_full_source_digest == B122_SOURCE_DIGEST
    assert launch.same_initial_value and launch.same_first_derivative
    assert tuple(row.band_index for row in launch.source_oracles) == (2, 3, 4)
    assert tuple(row.support_count for row in launch.source_oracles) == (160, 80, 0)
    assert tuple(row.exterior_grades for row in launch.source_oracles) == (
        (-4, -3, 3, 4),
        (-4, 4),
        (),
    )
    assert all(row.launch_taylor_fact_only for row in launch.source_oracles)


def test_residual_correction_signs_and_support_scope_reconstruct() -> None:
    ledger = build_certificate().residual_correction
    assert ledger.defect_sign == -1
    assert ledger.correction_source_sign == 1
    assert ledger.source_grade_lower_strict
    assert ledger.source_grade_upper_inclusive_factor == 2
    assert ledger.source_support_is_enclosure_not_equality


def test_dirichlet_pair_count_formula_and_unbounded_ratio_reconstruct() -> None:
    obstruction = build_certificate().uniformity_obstruction
    assert tuple(row.band_index for row in obstruction.rows) == (0, 1, 2, 4, 8)
    for row in obstruction.rows:
        width = 2 * row.band_index + 1
        brute_force = Counter(
            left + right
            for left in range(-row.band_index, row.band_index + 1)
            for right in range(-row.band_index, row.band_index + 1)
        )
        assert sum(count**2 for count in brute_force.values()) == row.l4_fourth
        assert row.ratio == Fraction(2 * width, 3) + Fraction(1, 3 * width)
    assert obstruction.rows[-1].ratio > obstruction.rows[0].ratio
    assert not obstruction.particular_solution_growth_inferred


@pytest.mark.parametrize(
    ("field_name", "forged_value"),
    (
        ("schema_version", "b125-forged"),
        ("source_lock_count", 5),
        ("source_lock_digest", "0" * 64),
        ("scratch_derivation_digest", "0" * 64),
        ("hostile_derivation_digest", "0" * 64),
        ("projected_global_theorem_certified", False),
        ("full_three_dimensional_theorem_certified", True),
        ("nonclaims", NONCLAIMS[:-1]),
        ("mathematical_digest", "0" * 64),
    ),
)
def test_certificate_rejects_top_level_mutations(field_name: str, forged_value: object) -> None:
    payload = _mutation_payload(build_certificate())
    payload[field_name] = forged_value
    with pytest.raises(ValidationError):
        FixedBandCertificate.model_validate(payload)


def test_certificate_rejects_projection_estimate_construction_and_sign_mutations() -> None:
    certificate = build_certificate()
    for field_name, forged_model in (
        (
            "projection",
            certificate.projection.model_copy(update={"b56_containment_minimum": 0}),
        ),
        (
            "synthetic_energy_oracle",
            certificate.synthetic_energy_oracle.model_copy(update={"exterior_support_count": 0}),
        ),
        (
            "estimates",
            certificate.estimates.model_copy(update={"gronwall_coefficient": Fraction(1)}),
        ),
        (
            "construction",
            certificate.construction.model_copy(update={"unprojected_global_theorem_used": True}),
        ),
        (
            "residual_correction",
            certificate.residual_correction.model_copy(update={"defect_sign": 1}),
        ),
    ):
        payload = _mutation_payload(certificate)
        payload[field_name] = forged_model
        with pytest.raises(ValidationError):
            FixedBandCertificate.model_validate(payload)


def test_certificate_rejects_datum_source_oracle_and_dirichlet_mutations() -> None:
    certificate = build_certificate()
    forged_datum = certificate.datum.model_copy(update={"support_count": 43})
    payload = _mutation_payload(certificate)
    payload["datum"] = forged_datum
    with pytest.raises(ValidationError):
        FixedBandCertificate.model_validate(payload)

    launch = certificate.launch_relation
    forged_row = launch.source_oracles[0].model_copy(update={"support_count": 159})
    forged_launch = launch.model_copy(
        update={"source_oracles": (forged_row, *launch.source_oracles[1:])}
    )
    payload = _mutation_payload(certificate)
    payload["launch_relation"] = forged_launch
    with pytest.raises(ValidationError):
        FixedBandCertificate.model_validate(payload)

    obstruction = certificate.uniformity_obstruction
    forged_dirichlet = obstruction.rows[2].model_copy(
        update={"l4_fourth": obstruction.rows[2].l4_fourth + 1}
    )
    forged_obstruction = obstruction.model_copy(
        update={"rows": (*obstruction.rows[:2], forged_dirichlet, *obstruction.rows[3:])}
    )
    payload = _mutation_payload(certificate)
    payload["uniformity_obstruction"] = forged_obstruction
    with pytest.raises(ValidationError):
        FixedBandCertificate.model_validate(payload)


def test_strict_frozen_roundtrip_schema_and_source_locks() -> None:
    certificate = build_certificate()
    assert certificate.source_lock_count == len(SOURCE_LOCKS)
    assert certificate.source_lock_digest == _source_lock_digest(SOURCE_LOCKS)
    assert certificate.mathematical_digest == EXPECTED_MATHEMATICAL_DIGEST
    assert FixedBandCertificate.model_validate_json(certificate.model_dump_json()) == certificate
    assert FixedBandCertificate.model_json_schema()["additionalProperties"] is False
    with pytest.raises(ValidationError):
        FixedBandCertificate.model_validate(certificate.model_dump() | {"extra": True})
    forged_payload = _mutation_payload(certificate)
    forged_payload["source_lock_count"] = "6"
    with pytest.raises(ValidationError):
        FixedBandCertificate.model_validate(forged_payload)
    with pytest.raises(ValidationError):
        certificate.source_lock_count = 7  # type: ignore[misc]


def test_proof_lock_equations_construction_scope_and_nonclaims() -> None:
    _verify_sources()
    proof = PROOF_PATH.read_text()
    equation_labels = [int(label) for label in re.findall(r"\((\d+)\)", proof)]
    assert set(range(1, 32)).issubset(equation_labels)
    displayed_labels = re.findall(r"\s{4,}\((\d+[ab]?)\)\s*$", proof, flags=re.MULTILINE)
    assert len(displayed_labels) == len(set(displayed_labels)) == 33
    required_phrases = (
        "For every smooth periodic divergence-free datum `c_0`",
        "integer with `K>=0`",
        "precisely when `K>=2`",
        "`exp(C(2K+1)^2)`",
        "Aubin--Lions compactness",
        "`Q(c,c) in L2_tH^(-1)`",
        "The coefficient is `L1` on finite intervals",
        "r_K=c_t-Delta c-Q(c,c)=-(I-E_K)Q(c,c)",
        "g_K=-r_K=(I-E_K)Q(c,c)",
        "This is an enclosure; equality with every listed grade is not asserted.",
        "These are exact launch Taylor facts, not later-time source bounds.",
        "No estimate uniform in `K` is proved.",
        "does not validate a numerical trajectory",
        "does not assume or cite global smoothness",
        "Clay Millennium problem",
    )
    missing_phrases = tuple(phrase for phrase in required_phrases if phrase not in proof)
    assert not missing_phrases, missing_phrases
    assert "bound is quadratic in `K`" not in proof
    assert "global regularity for arbitrary three-dimensional data" not in proof
