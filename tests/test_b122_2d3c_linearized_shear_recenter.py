from __future__ import annotations

import hashlib
import re
import sys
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
import test_finite_support_clean_edge_obstruction as exact  # noqa: E402

type Rational = Fraction
type Digest = Annotated[
    str,
    Field(
        min_length=64,
        max_length=64,
        pattern=r"^[0-9a-f]{64}$",
        description="Lowercase SHA-256 digest",
    ),
]
type NonemptyText = Annotated[
    str,
    Field(min_length=1, max_length=256, description="Nonempty certificate statement"),
]
type ModeCount = Annotated[int, Field(ge=0, description="Exact Fourier mode count")]
type PositiveModeCount = Annotated[int, Field(ge=1, description="Positive Fourier mode count")]
type PositiveRational = Annotated[
    Fraction,
    Field(gt=0, description="Strictly positive exact rational"),
]
type Mode = exact.Mode
type ExactField = exact.ExactField
type VerticalGrade = Literal[-2, -1, 1, 2]
type PositiveVerticalGrade = Literal[1, 2]
type AlgebraSign = Literal[-1, 1]

PROOF_PATH = REPOSITORY_ROOT / "proofs" / "b122-2d3c-linearized-shear-recenter.md"
SCHEMA_VERSION: Literal["b122-2d3c-linearized-shear-recenter-v1"] = (
    "b122-2d3c-linearized-shear-recenter-v1"
)
EXPECTED_U0_DIGEST: Digest = "090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4"
EXPECTED_PLANAR_DIGEST: Digest = "adb959aa53bd637e94a316e6ebd6859989cf5871fb22dc1d5a3bac6c55bcb1ab"
EXPECTED_SHEAR_DIGEST: Digest = "1626639e018e721fb189ab59a5da85e44753cad37937b47f70722b37d8386690"
EXPECTED_RAW_ROTATIONAL_DIGEST: Digest = (
    "a404bf167ed248c49bb4bd0f06b9c8737213ccec0435aee536449c35aaf9b33f"
)
EMPTY_FIELD_DIGEST: Digest = "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
EXPECTED_MATHEMATICAL_DIGEST: Digest = (
    "9c3c3a1c47f5930537e99b879275cfbf68e45b2ff3e79150de1ed1e1f56455ad"
)
SHEAR_GRADES: tuple[VerticalGrade, ...] = (-2, -1, 1, 2)
SOURCE_GRADES: tuple[int, ...] = tuple(range(-4, 5))
POSITIVE_STORAGE_GRADES: tuple[PositiveVerticalGrade, PositiveVerticalGrade] = (1, 2)
NONCLAIMS: tuple[NonemptyText, ...] = (
    "no numerical validation of p or b",
    "no trajectory bound for p or b",
    "no bound for Q(b,b)",
    "no signed gain estimate",
    "no endpoint estimate",
    "no global nonlinear graph radius",
    "no B95 or B106 antecedent",
    "no arbitrary-data regularity theorem",
    "no Clay solution",
)

SOURCE_LOCKS: tuple[tuple[str, Digest], ...] = (
    (
        "proofs/b122-2d3c-linearized-shear-recenter.md",
        "37e42f9c1adbcbec7b33811a4a7759f1dfcebece94e691ce9303550981195f82",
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
        "proofs/b120-low-grade-source-entry-ladder.md",
        "46ba8bff1612f1b09a53bef73ee4375188509ba8388d4caf37bb8a15373a3bab",
    ),
    (
        "tests/test_b120_low_grade_source_entry_ladder.py",
        "06ea8da277ac7ff1e45ab95bdc9049e59cb4d597e7cc6506080df8d175611750",
    ),
    (
        "research/b122-2d3c-linearized-shear-recenter-route.md",
        "b5620cef5ebd07807d488aea7865e20cd59cb59be7ffd6bd63c78032dd6b0e2d",
    ),
    (
        "tests/test_finite_support_clean_edge_obstruction.py",
        "a95aacb3357e51a0d394601410bee3224891af18b7b71b346b98878e24530346",
    ),
    (
        "tests/test_b46_fixed_center_h2_commutator.py",
        "b120cc9bea962d0721af6034e3781eb1528599c2f60212fcaa7774d591a8b133",
    ),
    (
        "tests/test_b46_genuinely_3d_sign_reversal_neighborhood.py",
        "d768eb6ba76e45791ab87e9717a8108e7b324162f32c627fbec44f2fc1ce0d57",
    ),
    (
        "tests/test_dilated_phase_balanced_depth_three_launch.py",
        "f53441007a8da9d70661044e1552e9b4bd9d7981e0c60f7664440143d89d3e29",
    ),
    (
        "tests/test_b55_periodic_dilation_recurrence_obstruction.py",
        "d76a84cedc28b2d86506e2e421ddca298844d3152e4ff159a0fc6ec0f0bcbfbb",
    ),
    (
        "tests/test_moving_normal_residual_sign_obstruction.py",
        "c446f4c81e1606368e12cbc6986fe23148d1938e7373693e786d69c7361b671a",
    ),
)


class FrozenCertificateModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)


class PositiveShearRow(FrozenCertificateModel):
    grade: PositiveVerticalGrade
    mode: Mode
    coefficient: PositiveRational


class ShearLedger(FrozenCertificateModel):
    positive_rows: tuple[PositiveShearRow, PositiveShearRow]
    support_count: PositiveModeCount
    wiener_amplitude: PositiveRational
    derivative_wiener_amplitude: PositiveRational
    coefficient_l2_squared: PositiveRational
    field_digest: Digest
    raw_rotational_support_count: PositiveModeCount
    raw_rotational_digest: Digest
    raw_rotational_nonzero: Literal[True]
    raw_rows_longitudinal: Literal[True]
    projected_self_interaction_support_count: ModeCount
    projected_self_interaction_digest: Digest
    projected_self_interaction_zero: Literal[True]


class GradeOracleRow(FrozenCertificateModel):
    input_grade: VerticalGrade
    input_mode_count: PositiveModeCount
    output_mode_count: PositiveModeCount
    output_grade: VerticalGrade
    off_grade_mode_count: ModeCount
    output_digest: Digest
    rotational_equals_negative_convective: Literal[True]
    rotational_equals_twice_symmetric_q: Literal[True]


class LinearizationLedger(FrozenCertificateModel):
    oracle_rows: tuple[GradeOracleRow, GradeOracleRow, GradeOracleRow, GradeOracleRow]
    rotational_convective_sign: AlgebraSign
    symmetric_bilinear_factor: Literal[2]
    grade_preservation_certified: Literal[True]
    positive_storage_grades: tuple[PositiveVerticalGrade, PositiveVerticalGrade]
    negative_grades_recovered_by_reality: tuple[Literal[-1], Literal[-2]]
    hermitian_reduction_certified: Literal[True]
    positive_output_digest: Digest
    negative_output_digest: Digest


class ResidualLedger(FrozenCertificateModel):
    center_time_coefficients: tuple[int, int, int]
    center_nonlinearity_coefficients: tuple[int, int, int]
    residual_coefficients: tuple[int, int, int]
    correction_source_coefficients: tuple[int, int, int]
    linearization_factor: Literal[2]
    residual_sign: AlgebraSign
    correction_source_sign: AlgebraSign
    source_grades: tuple[int, ...]
    source_vertical_support_maximum: Literal[4]
    source_initially_zero: Literal[True]


class RecenterFacts(FrozenCertificateModel):
    schema_version: Literal["b122-2d3c-linearized-shear-recenter-v1"]
    source_lock_count: PositiveModeCount
    source_lock_digest: Digest
    u0_support_count: PositiveModeCount
    planar_support_count: PositiveModeCount
    shear_support_count: PositiveModeCount
    u0_digest: Digest
    planar_digest: Digest
    shear: ShearLedger
    linearization: LinearizationLedger
    residual: ResidualLedger
    global_2d3c_existence_used_as_standard_premise: Literal[True]
    linear_parabolic_existence_used_as_standard_premise: Literal[True]
    numerical_evolution_validated: Literal[False]
    exact_algebraic_recenter_certified: Literal[True]
    nonclaims: tuple[NonemptyText, ...]


class RecenterCertificate(RecenterFacts):
    mathematical_digest: Digest

    @model_validator(mode="after")
    def reconstructs_exact_algebra_and_scope(self: Self) -> Self:
        expected = _expected_facts()
        if (
            self.schema_version,
            self.source_lock_count,
            self.source_lock_digest,
            self.u0_support_count,
            self.planar_support_count,
            self.shear_support_count,
            self.u0_digest,
            self.planar_digest,
            self.shear,
            self.linearization,
            self.residual,
            self.global_2d3c_existence_used_as_standard_premise,
            self.linear_parabolic_existence_used_as_standard_premise,
            self.numerical_evolution_validated,
            self.exact_algebraic_recenter_certified,
            self.nonclaims,
        ) != (
            expected.schema_version,
            expected.source_lock_count,
            expected.source_lock_digest,
            expected.u0_support_count,
            expected.planar_support_count,
            expected.shear_support_count,
            expected.u0_digest,
            expected.planar_digest,
            expected.shear,
            expected.linearization,
            expected.residual,
            expected.global_2d3c_existence_used_as_standard_premise,
            expected.linear_parabolic_existence_used_as_standard_premise,
            expected.numerical_evolution_validated,
            expected.exact_algebraic_recenter_certified,
            expected.nonclaims,
        ):
            raise ValueError("the B122 algebraic facts do not reconstruct")
        if self.source_lock_digest != _source_lock_digest(SOURCE_LOCKS):
            raise ValueError("the B122 source-lock digest does not reconstruct")
        if self.mathematical_digest != _mathematical_digest(expected):
            raise ValueError("the B122 mathematical digest does not reconstruct")
        if self.mathematical_digest != EXPECTED_MATHEMATICAL_DIGEST:
            raise ValueError("the frozen B122 mathematical digest drifted")
        return self


def _sha256(path: Path) -> Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _source_lock_digest(source_locks: tuple[tuple[str, Digest], ...]) -> Digest:
    digest = hashlib.sha256()
    for relative, source_digest in source_locks:
        digest.update(relative.encode())
        digest.update(b"\0")
        digest.update(source_digest.encode())
        digest.update(b"\n")
    return digest.hexdigest()


def _field_digest(field: ExactField) -> Digest:
    digest = hashlib.sha256()
    for mode, value in sorted(field.items()):
        digest.update(f"{mode[0]},{mode[1]},{mode[2]}:".encode())
        for real, imaginary in value:
            digest.update(
                (
                    f"{real.numerator}/{real.denominator},"
                    f"{imaginary.numerator}/{imaginary.denominator};"
                ).encode()
            )
    return digest.hexdigest()


def _verify_sources() -> None:
    observed = tuple(
        (relative, _sha256(REPOSITORY_ROOT / relative)) for relative, _ in SOURCE_LOCKS
    )
    if observed != SOURCE_LOCKS:
        raise ValueError("one or more B122 source locks drifted")


def _restrict_grade(field: ExactField, grade: int) -> ExactField:
    return {mode: value for mode, value in field.items() if mode[2] == grade}


def _scale_field(field: ExactField, factor: Rational) -> ExactField:
    scalar = (factor, Fraction(0))
    return {
        mode: scaled
        for mode, value in field.items()
        if (scaled := exact._vector_scale(value, scalar)) != exact.ZERO_VECTOR
    }


def _advective_bilinear(left: ExactField, right: ExactField) -> ExactField:
    result: ExactField = {}
    for left_mode, left_value in left.items():
        for right_mode, right_value in right.items():
            coefficient = exact._gaussian_multiply(
                exact._vector_dot(left_value, exact._mode_vector(right_mode)),
                exact.IMAGINARY_UNIT,
            )
            exact._field_add_mode(
                result,
                exact._add_modes(left_mode, right_mode),
                exact._vector_scale(right_value, coefficient),
            )
    return exact._project_field(result)


def _negative_convective_linearization(planar: ExactField, direction: ExactField) -> ExactField:
    paired = exact._field_add(
        _advective_bilinear(planar, direction),
        _advective_bilinear(direction, planar),
    )
    return _scale_field(paired, Fraction(-1))


def _symmetric_bilinear(planar: ExactField, direction: ExactField) -> ExactField:
    return _scale_field(exact._linearized_nonlinear(planar, direction), Fraction(1, 2))


def _is_hermitian_reflection(positive: ExactField, negative: ExactField) -> bool:
    return len(positive) == len(negative) and all(
        negative.get(exact._negate_mode(mode)) == exact._vector_conjugate(value)
        for mode, value in positive.items()
    )


@cache
def _datum() -> tuple[ExactField, ExactField, ExactField]:
    u0 = b56._composite(b56.AMPLITUDE)
    planar = _restrict_grade(u0, 0)
    shear = {mode: value for mode, value in u0.items() if mode[2] != 0}
    if exact._field_add(planar, shear) != u0:
        raise ValueError("the exact B56 split does not reconstruct U0")
    return u0, planar, shear


@cache
def _shear_ledger() -> ShearLedger:
    _, _, shear = _datum()
    rows: list[PositiveShearRow] = []
    positive_rows: tuple[
        tuple[PositiveVerticalGrade, Rational],
        tuple[PositiveVerticalGrade, Rational],
    ] = ((1, Fraction(1)), (2, Fraction(2, 9)))
    for grade, coefficient in positive_rows:
        mode = (0, 0, grade)
        expected_vector = (
            (coefficient, Fraction(0)),
            exact.ZERO_GAUSSIAN,
            exact.ZERO_GAUSSIAN,
        )
        if shear.get(mode) != expected_vector:
            raise ValueError("a positive B56 shear coefficient drifted")
        if shear.get(exact._negate_mode(mode)) != exact._vector_conjugate(expected_vector):
            raise ValueError("a negative B56 shear coefficient is not the Hermitian partner")
        rows.append(PositiveShearRow(grade=grade, mode=mode, coefficient=coefficient))

    raw_rotational = exact._cross_convolution(shear, exact._field_curl(shear))
    projected = exact._project_field(raw_rotational)
    raw_rows_longitudinal = all(
        exact._project_mode(mode, value) == exact.ZERO_VECTOR
        for mode, value in raw_rotational.items()
    )
    if not raw_rotational or not raw_rows_longitudinal:
        raise ValueError("the raw shear rotational vector must be nonzero and longitudinal")
    if projected or exact._nonlinear(shear):
        raise ValueError("the projected shear self-interaction must vanish")
    return ShearLedger(
        positive_rows=(rows[0], rows[1]),
        support_count=len(shear),
        wiener_amplitude=2 * (rows[0].coefficient + rows[1].coefficient),
        derivative_wiener_amplitude=2
        * (rows[0].grade * rows[0].coefficient + rows[1].grade * rows[1].coefficient),
        coefficient_l2_squared=2 * (rows[0].coefficient ** 2 + rows[1].coefficient ** 2),
        field_digest=_field_digest(shear),
        raw_rotational_support_count=len(raw_rotational),
        raw_rotational_digest=_field_digest(raw_rotational),
        raw_rotational_nonzero=True,
        raw_rows_longitudinal=True,
        projected_self_interaction_support_count=len(projected),
        projected_self_interaction_digest=_field_digest(projected),
        projected_self_interaction_zero=True,
    )


@cache
def _linearization_ledger() -> LinearizationLedger:
    _, planar, shear = _datum()
    rows: list[GradeOracleRow] = []
    outputs: dict[VerticalGrade, ExactField] = {}
    for grade in SHEAR_GRADES:
        direction = _restrict_grade(shear, grade)
        rotational = exact._linearized_nonlinear(planar, direction)
        negative_convective = _negative_convective_linearization(planar, direction)
        twice_symmetric = _scale_field(_symmetric_bilinear(planar, direction), Fraction(2))
        output_grades = {mode[2] for mode in rotational}
        if rotational != negative_convective:
            raise ValueError("the rotational and negative convective linearizations differ")
        if rotational != twice_symmetric:
            raise ValueError("the rotational linearization is not twice the symmetric form")
        outputs[grade] = rotational
        rows.append(
            GradeOracleRow(
                input_grade=grade,
                input_mode_count=len(direction),
                output_mode_count=len(rotational),
                output_grade=grade,
                off_grade_mode_count=sum(mode[2] != grade for mode in rotational),
                output_digest=_field_digest(rotational),
                rotational_equals_negative_convective=True,
                rotational_equals_twice_symmetric_q=True,
            )
        )
        if output_grades != {grade}:
            raise ValueError("the exact linearization oracle changed vertical grade")

    hermitian = _is_hermitian_reflection(outputs[1], outputs[-1]) and (
        _is_hermitian_reflection(outputs[2], outputs[-2])
    )
    if not hermitian:
        raise ValueError("the positive and negative grade oracles lost Hermitian reflection")
    if any(row.off_grade_mode_count != 0 for row in rows):
        raise ValueError("an exact linearization oracle has off-grade support")
    positive_output = exact._field_add(outputs[1], outputs[2])
    negative_output = exact._field_add(outputs[-1], outputs[-2])
    return LinearizationLedger(
        oracle_rows=(rows[0], rows[1], rows[2], rows[3]),
        rotational_convective_sign=-1,
        symmetric_bilinear_factor=2,
        grade_preservation_certified=True,
        positive_storage_grades=POSITIVE_STORAGE_GRADES,
        negative_grades_recovered_by_reality=(-1, -2),
        hermitian_reduction_certified=True,
        positive_output_digest=_field_digest(positive_output),
        negative_output_digest=_field_digest(negative_output),
    )


def _residual_ledger() -> ResidualLedger:
    center_time = (1, 2, 0)
    center_nonlinearity = (1, 2, 1)
    residual = (
        center_time[0] - center_nonlinearity[0],
        center_time[1] - center_nonlinearity[1],
        center_time[2] - center_nonlinearity[2],
    )
    correction_source = (-residual[0], -residual[1], -residual[2])
    return ResidualLedger(
        center_time_coefficients=center_time,
        center_nonlinearity_coefficients=center_nonlinearity,
        residual_coefficients=residual,
        correction_source_coefficients=correction_source,
        linearization_factor=2,
        residual_sign=-1,
        correction_source_sign=1,
        source_grades=SOURCE_GRADES,
        source_vertical_support_maximum=4,
        source_initially_zero=_shear_ledger().projected_self_interaction_zero,
    )


@cache
def _expected_facts() -> RecenterFacts:
    _verify_sources()
    u0, planar, shear = _datum()
    facts_items: tuple[tuple[str, object], ...] = (
        ("schema_version", SCHEMA_VERSION),
        ("source_lock_count", len(SOURCE_LOCKS)),
        ("source_lock_digest", _source_lock_digest(SOURCE_LOCKS)),
        ("u0_support_count", len(u0)),
        ("planar_support_count", len(planar)),
        ("shear_support_count", len(shear)),
        ("u0_digest", _field_digest(u0)),
        ("planar_digest", _field_digest(planar)),
        ("shear", _shear_ledger()),
        ("linearization", _linearization_ledger()),
        ("residual", _residual_ledger()),
        ("global_2d3c_existence_used_as_standard_premise", True),
        ("linear_parabolic_existence_used_as_standard_premise", True),
        ("numerical_evolution_validated", False),
        ("exact_algebraic_recenter_certified", True),
        ("nonclaims", NONCLAIMS),
    )
    return RecenterFacts.model_validate(dict(facts_items))


def _mathematical_digest(facts: RecenterFacts) -> Digest:
    return hashlib.sha256(facts.model_dump_json().encode()).hexdigest()


@cache
def build_certificate() -> RecenterCertificate:
    facts = _expected_facts()
    return RecenterCertificate(
        schema_version=facts.schema_version,
        source_lock_count=facts.source_lock_count,
        source_lock_digest=facts.source_lock_digest,
        u0_support_count=facts.u0_support_count,
        planar_support_count=facts.planar_support_count,
        shear_support_count=facts.shear_support_count,
        u0_digest=facts.u0_digest,
        planar_digest=facts.planar_digest,
        shear=facts.shear,
        linearization=facts.linearization,
        residual=facts.residual,
        global_2d3c_existence_used_as_standard_premise=(
            facts.global_2d3c_existence_used_as_standard_premise
        ),
        linear_parabolic_existence_used_as_standard_premise=(
            facts.linear_parabolic_existence_used_as_standard_premise
        ),
        numerical_evolution_validated=facts.numerical_evolution_validated,
        exact_algebraic_recenter_certified=facts.exact_algebraic_recenter_certified,
        nonclaims=facts.nonclaims,
        mathematical_digest=_mathematical_digest(facts),
    )


def _mutation_payload(certificate: RecenterCertificate) -> dict[str, object]:
    payload: dict[str, object] = certificate.model_dump()
    payload["shear"] = certificate.shear
    payload["linearization"] = certificate.linearization
    payload["residual"] = certificate.residual
    return payload


def test_exact_b56_split_and_shear_scalars_reconstruct() -> None:
    certificate = build_certificate()
    assert (
        certificate.u0_support_count,
        certificate.planar_support_count,
        certificate.shear_support_count,
    ) == (44, 40, 4)
    assert certificate.u0_digest == EXPECTED_U0_DIGEST
    assert certificate.planar_digest == EXPECTED_PLANAR_DIGEST
    assert certificate.shear.field_digest == EXPECTED_SHEAR_DIGEST
    assert tuple(row.coefficient for row in certificate.shear.positive_rows) == (
        Fraction(1),
        Fraction(2, 9),
    )
    assert certificate.shear.wiener_amplitude == Fraction(22, 9)
    assert certificate.shear.derivative_wiener_amplitude == Fraction(26, 9)
    assert certificate.shear.coefficient_l2_squared == Fraction(170, 81)


def test_raw_rotational_vector_is_nonzero_but_leray_projection_is_zero() -> None:
    shear = build_certificate().shear
    assert shear.raw_rotational_support_count == 8
    assert shear.raw_rotational_digest == EXPECTED_RAW_ROTATIONAL_DIGEST
    assert shear.raw_rotational_nonzero
    assert shear.raw_rows_longitudinal
    assert shear.projected_self_interaction_support_count == 0
    assert shear.projected_self_interaction_digest == EMPTY_FIELD_DIGEST
    assert shear.projected_self_interaction_zero

    payload = _mutation_payload(build_certificate())
    payload["shear"] = shear.model_copy(
        update={
            "raw_rotational_support_count": 0,
            "raw_rotational_nonzero": False,
        }
    )
    with pytest.raises(ValidationError):
        RecenterCertificate.model_validate(payload)


def test_exact_grade_oracles_own_sign_factor_and_off_grade_zero() -> None:
    rows = build_certificate().linearization.oracle_rows
    assert tuple(row.input_grade for row in rows) == SHEAR_GRADES
    assert all(row.input_mode_count == 1 for row in rows)
    assert all(row.output_mode_count == 40 for row in rows)
    assert all(row.input_grade == row.output_grade for row in rows)
    assert all(row.off_grade_mode_count == 0 for row in rows)
    assert all(row.rotational_equals_negative_convective for row in rows)
    assert all(row.rotational_equals_twice_symmetric_q for row in rows)
    assert tuple(row.output_digest for row in rows) == (
        "2b049f3aa215b4800ca48760a0fa976e8ceff206d17b72adc38ccb6b9859f27d",
        "7bf9900173728124450535985648b192f02e0dc8ea8fa9e1127b90cb03ce14fe",
        "ddcd744d739f50ae3df073c508a3648750af9e274765019533b788c3c2119c26",
        "1d9e516553030b79e9bb06910639ed658367272f8df6972262fbf2a067aa9b29",
    )


def test_hermitian_reduction_leaves_only_positive_grades_one_and_two() -> None:
    linearization = build_certificate().linearization
    assert linearization.rotational_convective_sign == -1
    assert linearization.symmetric_bilinear_factor == 2
    assert linearization.grade_preservation_certified
    assert linearization.positive_storage_grades == (1, 2)
    assert linearization.negative_grades_recovered_by_reality == (-1, -2)
    assert linearization.hermitian_reduction_certified
    assert linearization.positive_output_digest == (
        "6769b79b16d7e42e89cea6353a52416752b7093f593ae4111d2309eabf300cb2"
    )
    assert linearization.negative_output_digest == (
        "516cef6765f6af4b1054d29319a71e91201755d58b540327ef870ae5bf071690"
    )


def test_residual_and_correction_source_signs_reconstruct() -> None:
    residual = build_certificate().residual
    assert residual.center_time_coefficients == (1, 2, 0)
    assert residual.center_nonlinearity_coefficients == (1, 2, 1)
    assert residual.residual_coefficients == (0, 0, -1)
    assert residual.correction_source_coefficients == (0, 0, 1)
    assert residual.linearization_factor == 2
    assert residual.residual_sign == -1
    assert residual.correction_source_sign == 1
    assert residual.source_grades == tuple(range(-4, 5))
    assert residual.source_vertical_support_maximum == 4
    assert residual.source_initially_zero


@pytest.mark.parametrize(
    ("field_name", "forged_value"),
    (
        ("source_lock_count", len(SOURCE_LOCKS) + 1),
        ("source_lock_digest", "0" * 64),
        ("u0_support_count", 43),
        ("planar_support_count", 39),
        ("shear_support_count", 5),
        ("u0_digest", "0" * 64),
        ("planar_digest", "0" * 64),
        ("global_2d3c_existence_used_as_standard_premise", False),
        ("linear_parabolic_existence_used_as_standard_premise", False),
        ("numerical_evolution_validated", True),
        ("exact_algebraic_recenter_certified", False),
        ("nonclaims", NONCLAIMS[:-1]),
        ("mathematical_digest", "0" * 64),
    ),
)
def test_certificate_rejects_top_level_mutations(field_name: str, forged_value: object) -> None:
    payload = _mutation_payload(build_certificate())
    payload[field_name] = forged_value
    with pytest.raises(ValidationError):
        RecenterCertificate.model_validate(payload)


def test_certificate_rejects_sign_factor_oracle_and_source_mutations() -> None:
    certificate = build_certificate()
    mutations = (
        certificate.linearization.model_copy(update={"rotational_convective_sign": 1}),
        certificate.linearization.model_copy(update={"symmetric_bilinear_factor": 3}),
        certificate.linearization.model_copy(update={"grade_preservation_certified": False}),
        certificate.linearization.model_copy(update={"hermitian_reduction_certified": False}),
    )
    for linearization in mutations:
        payload = _mutation_payload(certificate)
        payload["linearization"] = linearization
        with pytest.raises(ValidationError):
            RecenterCertificate.model_validate(payload)

    first_row = certificate.linearization.oracle_rows[0]
    forged_rows = (
        first_row.model_copy(update={"off_grade_mode_count": 1}),
        first_row.model_copy(update={"output_digest": "0" * 64}),
        first_row.model_copy(update={"rotational_equals_negative_convective": False}),
        first_row.model_copy(update={"rotational_equals_twice_symmetric_q": False}),
    )
    for forged_row in forged_rows:
        linearization = certificate.linearization.model_copy(
            update={
                "oracle_rows": (
                    forged_row,
                    *certificate.linearization.oracle_rows[1:],
                )
            }
        )
        payload = _mutation_payload(certificate)
        payload["linearization"] = linearization
        with pytest.raises(ValidationError):
            RecenterCertificate.model_validate(payload)

    residual_mutations = (
        certificate.residual.model_copy(update={"residual_sign": 1}),
        certificate.residual.model_copy(update={"correction_source_sign": -1}),
        certificate.residual.model_copy(update={"source_grades": tuple(range(-5, 6))}),
        certificate.residual.model_copy(update={"source_initially_zero": False}),
    )
    for residual in residual_mutations:
        payload = _mutation_payload(certificate)
        payload["residual"] = residual
        with pytest.raises(ValidationError):
            RecenterCertificate.model_validate(payload)


def test_strict_frozen_schema_source_lock_and_mathematical_digest() -> None:
    certificate = build_certificate()
    assert certificate.model_config["extra"] == "forbid"
    assert certificate.model_config["frozen"] is True
    assert certificate.model_config["strict"] is True
    assert _sha256(PROOF_PATH) == SOURCE_LOCKS[0][1]
    assert certificate.source_lock_count == len(SOURCE_LOCKS)
    assert certificate.source_lock_digest == _source_lock_digest(SOURCE_LOCKS)
    assert certificate.mathematical_digest == _mathematical_digest(_expected_facts())

    payload = _mutation_payload(certificate)
    payload["unexpected"] = True
    with pytest.raises(ValidationError, match="Extra inputs are not permitted"):
        RecenterCertificate.model_validate(payload)

    payload = _mutation_payload(certificate)
    payload["u0_support_count"] = True
    with pytest.raises(ValidationError):
        RecenterCertificate.model_validate(payload)


def test_proof_lock_equations_scope_and_nonclaims() -> None:
    proof = PROOF_PATH.read_text()
    labels = [int(value) for value in re.findall(r"\((\d+)\)\s*$", proof, re.MULTILINE)]
    assert labels == list(range(1, 16))
    required_phrases = (
        "standard linear parabolic",
        "analytic premises",
        "No numerical evolution",
        "validated here",
        "S0 cross curl(S0) !=0",
        "P_L[S0 cross curl(S0)]=Q(S0,S0)=0",
        "=-P_L[(p dot grad)b+(b dot grad)p]",
        "=2Q(p,b)",
        "E_n DN(p)E_m=0",
        "reality recovers",
        "from `b_1,b_2`",
        "c_t-Delta c-Q(c,c)=-Q(b,b)",
        "Q(b,b)+Q(w,w)",
        "no trajectory bound for `p`",
        "no bound for `Q(b,b)`",
        "no signed gain estimate",
        "no endpoint estimate",
        "no B95 or B106 antecedent",
        "no arbitrary-data",
        "Clay Millennium problem solution",
    )
    assert all(phrase in proof for phrase in required_phrases)
    assert build_certificate().nonclaims == NONCLAIMS
