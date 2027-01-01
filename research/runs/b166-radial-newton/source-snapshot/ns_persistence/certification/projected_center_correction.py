from __future__ import annotations

import hashlib
import math
from fractions import Fraction
from functools import lru_cache
from typing import Self

from pydantic import BaseModel, ConfigDict, model_validator

from ns_persistence.certification.projected_center_tail import (
    B137ProjectedCenterTailCertificate,
    LaunchTreeLabel,
    build_b137_projected_center_tail_certificate,
)
from ns_persistence.types import (
    CenterVerticalGrade,
    ExactGaussianFourierField,
    ExactRational,
    ExteriorVerticalGrade,
    PositiveExactRational,
    PositiveInteger,
    Sha256Digest,
)

type TaylorDegree = int
type VerticalGradeIndex = int
type LaurentKey = tuple[TaylorDegree, VerticalGradeIndex]
type LaurentPolynomial = dict[LaurentKey, ExactRational]

RETAINED_GRADES: tuple[CenterVerticalGrade, ...] = (-2, -1, 0, 1, 2)
EXPECTED_B137_MATHEMATICAL_DIGEST = (
    "a3436eb30e1427885014a7509ce3b43dc8f6172249049426503c12c94bcce37c"
)
EXPECTED_GRADE_COEFFICIENT_DIGEST = (
    "a1a80fb20d63dd8ec6347ebf08c5a7f8e45a934ba2e1f42872ffce3af8023806"
)
EXPECTED_GRADE_LEDGER_DIGEST = "4c56fb22e7b6a74cd6981f7a3abed4cd6a7dc991a78b8ebd9121c938a2d00c0e"
EXPECTED_EXTERIOR_PAIR_DIGEST = "2381a33feb9cef7c60a879b23c6a6d217b108f099b42b1cea34d3a8f80ae0d0b"
EXPECTED_EXTERIOR_SOURCE_DIGEST = "019c911845f9557ff41a71cb239b20711a87048bde8e5159be5c2341adbc3b20"
EXPECTED_MATHEMATICAL_DIGEST = "6a254207a17ee900fa198f25c7ac156634f9c9463be9f56881c175949d43754f"
EXPECTED_GRADE_UPPER_DIGESTS: tuple[Sha256Digest, ...] = (
    "1e111eb5d91cc675f17a83ef185d1db317170a080897ffccbe1b15798392161b",
    "d7f0059baa61525d047cc26bef6517afcb87eb76578e6b196745a6e9eb7b6ad0",
    "7ebc862368e4c622aac52fb27eb865fc6a214148e8bce5118b2e51387a00f8d1",
    "d7f0059baa61525d047cc26bef6517afcb87eb76578e6b196745a6e9eb7b6ad0",
    "1e111eb5d91cc675f17a83ef185d1db317170a080897ffccbe1b15798392161b",
)
EXPECTED_GRADE_STRICT_CEILINGS: tuple[PositiveExactRational, ...] = (
    Fraction(737, 1_000),
    Fraction(2_143, 1_000),
    Fraction(2_222_664),
    Fraction(2_143, 1_000),
    Fraction(737, 1_000),
)
CENTER_UPPER = 2_222_670
EXTERIOR_SOURCE_CEILING = 8
PI_UPPER = Fraction(22, 7)
E_LOWER = Fraction(19, 7)
E_UPPER = Fraction(11, 4)
SQRT_E_UPPER = Fraction(5, 3)
VOLTERRA_SQUARE_CEILING = Fraction(23, 2)
EXPONENTIAL_UPPER = E_UPPER**11 * SQRT_E_UPPER
RIGHT_INVERSE_UPPER = EXPONENTIAL_UPPER / CENTER_UPPER
RADIUS = Fraction(2, 3)


class ProjectedCenterCorrectionError(ArithmeticError):
    pass


class _FrozenCertificateModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        revalidate_instances="always",
        strict=True,
        validate_default=True,
    )


class GradeTreeBound(_FrozenCertificateModel):
    grade: CenterVerticalGrade
    coefficients: tuple[ExactRational, ...]
    resolved_upper: ExactRational
    common_remainder_upper: PositiveExactRational
    upper: PositiveExactRational
    strict_ceiling: PositiveExactRational
    upper_digest: Sha256Digest

    @model_validator(mode="after")
    def reconstructs_grade_bound(self: Self) -> Self:
        if self.resolved_upper != sum(self.coefficients, Fraction()):
            raise ValueError("the resolved vertical-grade tree sum drifted")
        if self.upper != self.resolved_upper + self.common_remainder_upper:
            raise ValueError("the vertical-grade common remainder drifted")
        if self.upper >= self.strict_ceiling:
            raise ValueError("the vertical-grade ceiling is not strict")
        if self.upper_digest != _fraction_digest(self.upper):
            raise ValueError("the vertical-grade upper digest drifted")
        return self


class ExteriorGradePair(_FrozenCertificateModel):
    left_grade: CenterVerticalGrade
    right_grade: CenterVerticalGrade
    output_grade: ExteriorVerticalGrade
    contribution: PositiveExactRational

    @model_validator(mode="after")
    def reconstructs_exterior_grade(self: Self) -> Self:
        if self.output_grade != self.left_grade + self.right_grade:
            raise ValueError("the exterior-pair output grade drifted")
        if abs(self.output_grade) <= 2:
            raise ValueError("a retained quadratic grade entered the exterior ledger")
        return self


class ProjectedCenterCorrectionLedger(_FrozenCertificateModel):
    b137: B137ProjectedCenterTailCertificate
    b137_mathematical_digest: Sha256Digest
    grade_bounds: tuple[GradeTreeBound, ...]
    grade_coefficient_digest: Sha256Digest
    grade_ledger_digest: Sha256Digest
    exterior_pairs: tuple[ExteriorGradePair, ...]
    exterior_pair_digest: Sha256Digest
    exterior_source_upper: PositiveExactRational
    exterior_source_digest: Sha256Digest
    exterior_source_strict_ceiling: PositiveInteger
    center_upper: PositiveInteger
    volterra_square_upper: PositiveExactRational
    volterra_square_strict_ceiling: PositiveExactRational
    exponential_upper: PositiveExactRational
    right_inverse_upper: PositiveExactRational
    radius: PositiveExactRational
    discriminant_lower: PositiveExactRational
    self_map_upper: PositiveExactRational
    contraction_upper: PositiveExactRational

    @model_validator(mode="after")
    def reconstructs_correction_gate(self: Self) -> Self:
        _validate_b137(self)
        _validate_grade_ledger(self)
        _validate_source_ledger(self)
        _validate_volterra_gate(self)
        return self


class B138ProjectedCenterCorrectionCertificate(_FrozenCertificateModel):
    ledger: ProjectedCenterCorrectionLedger
    mathematical_digest: Sha256Digest

    @model_validator(mode="after")
    def reconstructs_mathematical_digest(self: Self) -> Self:
        actual = hashlib.sha256(self.ledger.model_dump_json().encode()).hexdigest()
        if self.mathematical_digest != actual:
            raise ValueError("the B138 mathematical digest is inconsistent")
        if self.mathematical_digest != EXPECTED_MATHEMATICAL_DIGEST:
            raise ValueError("the frozen B138 mathematical payload drifted")
        return self


def _fraction_digest(value: ExactRational) -> Sha256Digest:
    payload = f"{value.numerator}/{value.denominator}".encode()
    return hashlib.sha256(payload).hexdigest()


def _laurent_multiply(
    left: LaurentPolynomial,
    right: LaurentPolynomial,
    maximum_degree: TaylorDegree,
) -> LaurentPolynomial:
    output: LaurentPolynomial = {}
    for (left_degree, left_grade), left_value in left.items():
        for (right_degree, right_grade), right_value in right.items():
            degree = left_degree + right_degree
            if degree > maximum_degree:
                continue
            key: LaurentKey = degree, left_grade + right_grade
            output[key] = output.get(key, Fraction()) + left_value * right_value
    return output


def _grade_phi(
    labels: tuple[LaunchTreeLabel, ...],
    maximum_degree: TaylorDegree,
    horizon: PositiveExactRational,
) -> LaurentPolynomial:
    phi: LaurentPolynomial = {}
    for degree in range(maximum_degree + 1):
        factorial = math.factorial(degree)
        for label in labels:
            key: LaurentKey = degree, label.mode[2]
            value = (
                label.weighted_amplitude_upper
                * (2 * horizon * label.frequency_upper) ** degree
                / factorial
            )
            phi[key] = phi.get(key, Fraction()) + value
    return phi


@lru_cache(maxsize=4)
def _grade_coefficients(
    certificate: B137ProjectedCenterTailCertificate,
) -> dict[CenterVerticalGrade, tuple[ExactRational, ...]]:
    term_count = certificate.ledger.exact_term_count
    phi = _grade_phi(
        certificate.ledger.labels,
        term_count - 1,
        certificate.ledger.horizon,
    )
    power: LaurentPolynomial = {(0, 0): Fraction(1)}
    by_grade: dict[CenterVerticalGrade, list[ExactRational]] = {
        grade: [] for grade in RETAINED_GRADES
    }
    for leaf_count in range(1, term_count + 1):
        power = _laurent_multiply(power, phi, term_count - 1)
        for grade in RETAINED_GRADES:
            by_grade[grade].append(power.get((leaf_count - 1, grade), Fraction()) / leaf_count)
    return {grade: tuple(values) for grade, values in by_grade.items()}


def _grade_coefficient_digest(
    coefficients: dict[CenterVerticalGrade, tuple[ExactRational, ...]],
) -> Sha256Digest:
    payload = "".join(
        (
            f"{leaf_count},{grade}:"
            f"{coefficients[grade][leaf_count - 1].numerator}/"
            f"{coefficients[grade][leaf_count - 1].denominator}\n"
        )
        for leaf_count in range(1, len(coefficients[0]) + 1)
        for grade in RETAINED_GRADES
    ).encode()
    return hashlib.sha256(payload).hexdigest()


@lru_cache(maxsize=4)
def _build_grade_bounds(
    certificate: B137ProjectedCenterTailCertificate,
) -> tuple[GradeTreeBound, ...]:
    coefficients = _grade_coefficients(certificate)
    remainder = certificate.ledger.unresolved_tail_upper
    return tuple(
        GradeTreeBound(
            grade=grade,
            coefficients=coefficients[grade],
            resolved_upper=sum(coefficients[grade], Fraction()),
            common_remainder_upper=remainder,
            upper=sum(coefficients[grade], remainder),
            strict_ceiling=ceiling,
            upper_digest=digest,
        )
        for grade, ceiling, digest in zip(
            RETAINED_GRADES,
            EXPECTED_GRADE_STRICT_CEILINGS,
            EXPECTED_GRADE_UPPER_DIGESTS,
            strict=True,
        )
    )


def _grade_ledger_digest(bounds: tuple[GradeTreeBound, ...]) -> Sha256Digest:
    payload = "".join(
        f"{bound.grade}:{bound.upper.numerator}/{bound.upper.denominator}\n" for bound in bounds
    ).encode()
    return hashlib.sha256(payload).hexdigest()


def _build_exterior_pairs(
    bounds: tuple[GradeTreeBound, ...],
) -> tuple[ExteriorGradePair, ...]:
    by_grade = {bound.grade: bound.upper for bound in bounds}
    return tuple(
        ExteriorGradePair(
            left_grade=left,
            right_grade=right,
            output_grade=left + right,
            contribution=by_grade[left] * by_grade[right],
        )
        for left in RETAINED_GRADES
        for right in RETAINED_GRADES
        if abs(left + right) > 2
    )


def _exterior_pair_digest(pairs: tuple[ExteriorGradePair, ...]) -> Sha256Digest:
    payload = "".join(
        (
            f"{pair.left_grade},{pair.right_grade}:"
            f"{pair.contribution.numerator}/{pair.contribution.denominator}\n"
        )
        for pair in pairs
    ).encode()
    return hashlib.sha256(payload).hexdigest()


def _validate_b137(ledger: ProjectedCenterCorrectionLedger) -> None:
    if ledger.b137_mathematical_digest != ledger.b137.mathematical_digest:
        raise ValueError("the nested B137 digest is inconsistent")
    if ledger.b137_mathematical_digest != EXPECTED_B137_MATHEMATICAL_DIGEST:
        raise ValueError("the frozen B137 mathematical payload drifted")
    if ledger.center_upper != CENTER_UPPER:
        raise ValueError("the B137 center ceiling drifted")


def _validate_grade_ledger(ledger: ProjectedCenterCorrectionLedger) -> None:
    expected_coefficients = _grade_coefficients(ledger.b137)
    expected_bounds = _build_grade_bounds(ledger.b137)
    if ledger.grade_bounds != expected_bounds:
        raise ValueError("the vertical-grade tree ledger drifted")
    if ledger.grade_coefficient_digest != _grade_coefficient_digest(expected_coefficients):
        raise ValueError("the vertical-grade coefficient digest drifted")
    if ledger.grade_coefficient_digest != EXPECTED_GRADE_COEFFICIENT_DIGEST:
        raise ValueError("the frozen vertical-grade coefficient oracle drifted")
    if ledger.grade_ledger_digest != _grade_ledger_digest(expected_bounds):
        raise ValueError("the vertical-grade bound digest drifted")
    if ledger.grade_ledger_digest != EXPECTED_GRADE_LEDGER_DIGEST:
        raise ValueError("the frozen vertical-grade ledger oracle drifted")


def _validate_source_ledger(ledger: ProjectedCenterCorrectionLedger) -> None:
    expected_pairs = _build_exterior_pairs(ledger.grade_bounds)
    if ledger.exterior_pairs != expected_pairs:
        raise ValueError("the ordered exterior-grade pairs drifted")
    if ledger.exterior_pair_digest != _exterior_pair_digest(expected_pairs):
        raise ValueError("the exterior-pair digest drifted")
    if ledger.exterior_pair_digest != EXPECTED_EXTERIOR_PAIR_DIGEST:
        raise ValueError("the frozen exterior-pair oracle drifted")
    expected_source = sum(
        (pair.contribution for pair in expected_pairs),
        Fraction(),
    )
    if ledger.exterior_source_upper != expected_source:
        raise ValueError("the exterior-source sum drifted")
    if ledger.exterior_source_digest != _fraction_digest(expected_source):
        raise ValueError("the exterior-source fraction digest drifted")
    if ledger.exterior_source_digest != EXPECTED_EXTERIOR_SOURCE_DIGEST:
        raise ValueError("the frozen exterior-source oracle drifted")
    if (
        ledger.exterior_source_strict_ceiling != EXTERIOR_SOURCE_CEILING
        or ledger.exterior_source_upper >= ledger.exterior_source_strict_ceiling
    ):
        raise ValueError("the exterior-source strict ceiling failed")


def _validate_volterra_gate(ledger: ProjectedCenterCorrectionLedger) -> None:
    expected_square = Fraction(44, 19) * ledger.center_upper**2 * Fraction(1, 10**12)
    if ledger.volterra_square_upper != expected_square:
        raise ValueError("the Volterra argument-square bound drifted")
    if (
        ledger.volterra_square_strict_ceiling != VOLTERRA_SQUARE_CEILING
        or ledger.volterra_square_upper >= ledger.volterra_square_strict_ceiling
    ):
        raise ValueError("the Volterra argument-square ceiling failed")
    if PI_UPPER / E_LOWER != Fraction(22, 19):
        raise ValueError("the pi/e rational comparison drifted")
    if ledger.exponential_upper != EXPONENTIAL_UPPER:
        raise ValueError("the exponential upper bound drifted")
    if E_UPPER >= Fraction(25, 9):
        raise ValueError("the square-root exponential comparison failed")
    if ledger.right_inverse_upper != RIGHT_INVERSE_UPPER:
        raise ValueError("the nonautonomous right-inverse cap drifted")
    if ledger.right_inverse_upper >= Fraction(37, 500):
        raise ValueError("the right-inverse target failed")
    if ledger.radius != RADIUS:
        raise ValueError("the correction radius drifted")
    expected_discriminant = (
        1 - 4 * ledger.right_inverse_upper**2 * ledger.exterior_source_strict_ceiling
    )
    if ledger.discriminant_lower != expected_discriminant:
        raise ValueError("the correction discriminant drifted")
    if ledger.discriminant_lower <= Fraction(4, 5):
        raise ValueError("the correction discriminant margin failed")
    expected_self_map = ledger.right_inverse_upper * (
        ledger.exterior_source_strict_ceiling + ledger.radius**2
    )
    if ledger.self_map_upper != expected_self_map:
        raise ValueError("the correction self-map bound drifted")
    if ledger.self_map_upper >= ledger.radius:
        raise ValueError("the correction ball is not invariant")
    expected_contraction = 2 * ledger.right_inverse_upper * ledger.radius
    if ledger.contraction_upper != expected_contraction:
        raise ValueError("the correction contraction bound drifted")
    if ledger.contraction_upper >= Fraction(1, 10):
        raise ValueError("the correction contraction margin failed")


def build_b138_projected_center_correction_certificate(
    launch: ExactGaussianFourierField,
) -> B138ProjectedCenterCorrectionCertificate:
    b137 = build_b137_projected_center_tail_certificate(launch)
    grade_bounds = _build_grade_bounds(b137)
    grade_coefficients = {bound.grade: bound.coefficients for bound in grade_bounds}
    exterior_pairs = _build_exterior_pairs(grade_bounds)
    exterior_source = sum(
        (pair.contribution for pair in exterior_pairs),
        Fraction(),
    )
    volterra_square = Fraction(44, 19) * CENTER_UPPER**2 * Fraction(1, 10**12)
    discriminant = 1 - 4 * RIGHT_INVERSE_UPPER**2 * EXTERIOR_SOURCE_CEILING
    self_map = RIGHT_INVERSE_UPPER * (EXTERIOR_SOURCE_CEILING + RADIUS**2)
    contraction = 2 * RIGHT_INVERSE_UPPER * RADIUS
    ledger = ProjectedCenterCorrectionLedger(
        b137=b137,
        b137_mathematical_digest=b137.mathematical_digest,
        grade_bounds=grade_bounds,
        grade_coefficient_digest=_grade_coefficient_digest(grade_coefficients),
        grade_ledger_digest=_grade_ledger_digest(grade_bounds),
        exterior_pairs=exterior_pairs,
        exterior_pair_digest=_exterior_pair_digest(exterior_pairs),
        exterior_source_upper=exterior_source,
        exterior_source_digest=_fraction_digest(exterior_source),
        exterior_source_strict_ceiling=EXTERIOR_SOURCE_CEILING,
        center_upper=CENTER_UPPER,
        volterra_square_upper=volterra_square,
        volterra_square_strict_ceiling=VOLTERRA_SQUARE_CEILING,
        exponential_upper=EXPONENTIAL_UPPER,
        right_inverse_upper=RIGHT_INVERSE_UPPER,
        radius=RADIUS,
        discriminant_lower=discriminant,
        self_map_upper=self_map,
        contraction_upper=contraction,
    )
    mathematical_digest = hashlib.sha256(ledger.model_dump_json().encode()).hexdigest()
    return B138ProjectedCenterCorrectionCertificate(
        ledger=ledger,
        mathematical_digest=mathematical_digest,
    )
