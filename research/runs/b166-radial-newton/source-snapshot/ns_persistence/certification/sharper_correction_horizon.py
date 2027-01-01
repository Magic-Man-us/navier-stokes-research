from __future__ import annotations

import hashlib
import math
from fractions import Fraction
from typing import Self

from pydantic import BaseModel, ConfigDict, model_validator

from ns_persistence.certification.extended_correction_horizon import (
    B139ExtendedCorrectionHorizonCertificate,
    build_b139_extended_correction_horizon_certificate,
)
from ns_persistence.certification.projected_center_correction import (
    B138ProjectedCenterCorrectionCertificate,
    ExteriorGradePair,
    GradeTreeBound,
)
from ns_persistence.types import (
    CenterVerticalGrade,
    ExactGaussianFourierField,
    ExactRational,
    PositiveExactRational,
    PositiveInteger,
    Sha256Digest,
)

RETAINED_GRADES: tuple[CenterVerticalGrade, ...] = (-2, -1, 0, 1, 2)
EXPECTED_B139_MATHEMATICAL_DIGEST = (
    "d10afb67849d4bf99a225dc83f7baccdd441fefafd1d18eb6fd135813d46d4f3"
)
EXPECTED_UNRESOLVED_TAIL_DIGEST = "04999e416e0bfec3531d3b4cb7bee092bf1a1dc92bf4e18bb57714e95c1fb2a6"
EXPECTED_COEFFICIENT_DIGEST = "b70cde0bf503f3b99a5a176423a31bcf0bfa36868744e3de50fc75f1e0906b72"
EXPECTED_CENTER_DIGEST = "15168de7acceb3395ff2443038472e547a93b802908d032af1a6faa97ee00c0d"
EXPECTED_GRADE_COEFFICIENT_DIGEST = (
    "df710aa4ff5859155c958fe9ad3f2d08bb437b7c0b5794451fdce6fee24eddd2"
)
EXPECTED_GRADE_LEDGER_DIGEST = "9bc23d4fc9ae577b71659d1adb3dab21ab6c5092408b61cb9d7f2062bafa8c38"
EXPECTED_EXTERIOR_PAIR_DIGEST = "255d612b29eeefb14d5398bc4e6e7bb865b89022ff0b276a4cd9ebff39fcf995"
EXPECTED_EXTERIOR_SOURCE_DIGEST = "6eb5a186b63ef7447aab8fbf88a97ccbb2d121e345fa0a52ae508fdf124fa21c"
EXPECTED_MATHEMATICAL_DIGEST = "f661203de99031fd0eb8faff1055d8731f6e14832b288fc863a21c09c63567ed"
BASE_HORIZON = Fraction(1, 10**12)
SCALE = Fraction(11, 10)
HORIZON = SCALE * BASE_HORIZON
PREVIOUS_HORIZON = Fraction(27, 25 * 10**12)
B92_B93_HORIZON = Fraction(2_003, 1_920_000_000_000_000)
EXPECTED_HORIZON_MARGIN = Fraction(1, 50_000_000_000_000)
EXPECTED_B92_B93_HORIZON_MARGIN = Fraction(109, 1_920_000_000_000_000)
FIRST_UNRESOLVED_TERM = 21
TREE_RATIO_CEILING = Fraction(23, 50)
UNRESOLVED_TAIL_CEILING = Fraction(61, 10_000)
CENTER_CEILING = 2_231_500
GRADE_STRICT_CEILINGS: tuple[PositiveExactRational, ...] = (
    Fraction(3, 4),
    Fraction(13, 6),
    Fraction(2_231_204),
    Fraction(13, 6),
    Fraction(3, 4),
)
GRADE_SOURCE_UPPER = Fraction(61, 8)
EXTERIOR_SOURCE_CEILING = Fraction(8)
VOLTERRA_SQUARE_CEILING = Fraction(203, 16)
FRACTIONAL_EXPONENT = Fraction(11, 16)
FRACTIONAL_TAIL_RATIO = Fraction(11, 48)
FRACTIONAL_EXPONENTIAL_UPPER = Fraction(2_361, 1_184)
EXPONENTIAL_UPPER = 2 * Fraction(87, 32) ** 12
RIGHT_INVERSE_UPPER = EXPONENTIAL_UPPER / CENTER_CEILING
RIGHT_INVERSE_CEILING = Fraction(117, 800)
RADIUS = Fraction(3, 2)


class SharperCorrectionHorizonError(ArithmeticError):
    pass


class _FrozenCertificateModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        revalidate_instances="always",
        strict=True,
        validate_default=True,
    )


class SharperCorrectionHorizonLedger(_FrozenCertificateModel):
    b139: B139ExtendedCorrectionHorizonCertificate
    b139_mathematical_digest: Sha256Digest
    scale: PositiveExactRational
    horizon: PositiveExactRational
    previous_horizon: PositiveExactRational
    horizon_margin: PositiveExactRational
    b92_b93_horizon: PositiveExactRational
    b92_b93_horizon_margin: PositiveExactRational
    tree_parameter: PositiveExactRational
    tree_ratio_upper: PositiveExactRational
    tree_ratio_strict_ceiling: PositiveExactRational
    unresolved_tail_upper: PositiveExactRational
    unresolved_tail_digest: Sha256Digest
    coefficients: tuple[PositiveExactRational, ...]
    coefficient_digest: Sha256Digest
    center_upper: PositiveExactRational
    center_digest: Sha256Digest
    center_strict_ceiling: PositiveInteger
    grade_bounds: tuple[GradeTreeBound, ...]
    grade_coefficient_digest: Sha256Digest
    grade_ledger_digest: Sha256Digest
    exterior_pairs: tuple[ExteriorGradePair, ...]
    exterior_pair_digest: Sha256Digest
    exterior_source_upper: PositiveExactRational
    exterior_source_digest: Sha256Digest
    grade_source_upper: PositiveExactRational
    exterior_source_strict_ceiling: PositiveExactRational
    volterra_square_upper: PositiveExactRational
    volterra_square_strict_ceiling: PositiveExactRational
    fractional_exponent: PositiveExactRational
    fractional_tail_ratio: PositiveExactRational
    fractional_exponential_upper: PositiveExactRational
    exponential_upper: PositiveExactRational
    right_inverse_upper: PositiveExactRational
    right_inverse_strict_ceiling: PositiveExactRational
    radius: PositiveExactRational
    discriminant_lower: PositiveExactRational
    self_map_upper: PositiveExactRational
    contraction_upper: PositiveExactRational

    @model_validator(mode="after")
    def reconstructs_sharper_horizon(self: Self) -> Self:
        _validate_time_and_tree(self)
        _validate_grade_and_source(self)
        _validate_fractional_exponential(self)
        _validate_sharper_radius(self)
        return self


class B140SharperCorrectionHorizonCertificate(_FrozenCertificateModel):
    ledger: SharperCorrectionHorizonLedger
    mathematical_digest: Sha256Digest

    @model_validator(mode="after")
    def reconstructs_mathematical_digest(self: Self) -> Self:
        actual = hashlib.sha256(self.ledger.model_dump_json().encode()).hexdigest()
        if self.mathematical_digest != actual:
            raise ValueError("the B140 mathematical digest is inconsistent")
        if self.mathematical_digest != EXPECTED_MATHEMATICAL_DIGEST:
            raise ValueError("the frozen B140 mathematical payload drifted")
        return self


def _fraction_digest(value: ExactRational) -> Sha256Digest:
    return hashlib.sha256(f"{value.numerator}/{value.denominator}".encode()).hexdigest()


def _rescale_coefficients(
    coefficients: tuple[ExactRational, ...],
    scale: PositiveExactRational,
) -> tuple[PositiveExactRational, ...]:
    return tuple(
        value * scale ** (leaf_count - 1) for leaf_count, value in enumerate(coefficients, start=1)
    )


def _coefficient_digest(
    coefficients: tuple[PositiveExactRational, ...],
) -> Sha256Digest:
    payload = "".join(
        f"{leaf_count}:{value.numerator}/{value.denominator}\n"
        for leaf_count, value in enumerate(coefficients, start=1)
    ).encode()
    return hashlib.sha256(payload).hexdigest()


def _unresolved_tail(
    b138: B138ProjectedCenterCorrectionCertificate,
    scale: PositiveExactRational,
) -> tuple[PositiveExactRational, PositiveExactRational, PositiveExactRational]:
    b137_ledger = b138.ledger.b137.ledger
    tree_parameter = b137_ledger.tree_parameter * scale
    ratio_upper = b137_ledger.ratio_upper * scale
    if ratio_upper >= 1:
        raise SharperCorrectionHorizonError("the rescaled Cayley ratio does not close")
    launch_ceiling = math.ceil(b137_ledger.weighted_launch_upper)
    first_term = (
        Fraction(launch_ceiling)
        * Fraction(
            FIRST_UNRESOLVED_TERM ** (FIRST_UNRESOLVED_TERM - 1),
            math.factorial(FIRST_UNRESOLVED_TERM),
        )
        * tree_parameter ** (FIRST_UNRESOLVED_TERM - 1)
    )
    return tree_parameter, ratio_upper, first_term / (1 - ratio_upper)


def _build_grade_bounds(
    b138: B138ProjectedCenterCorrectionCertificate,
    scale: PositiveExactRational,
    remainder: PositiveExactRational,
) -> tuple[GradeTreeBound, ...]:
    bounds: list[GradeTreeBound] = []
    for base, ceiling in zip(
        b138.ledger.grade_bounds,
        GRADE_STRICT_CEILINGS,
        strict=True,
    ):
        coefficients = _rescale_coefficients(base.coefficients, scale)
        resolved_upper = sum(coefficients, Fraction())
        upper = resolved_upper + remainder
        bounds.append(
            GradeTreeBound(
                grade=base.grade,
                coefficients=coefficients,
                resolved_upper=resolved_upper,
                common_remainder_upper=remainder,
                upper=upper,
                strict_ceiling=ceiling,
                upper_digest=_fraction_digest(upper),
            )
        )
    return tuple(bounds)


def _grade_coefficient_digest(bounds: tuple[GradeTreeBound, ...]) -> Sha256Digest:
    by_grade = {bound.grade: bound.coefficients for bound in bounds}
    payload = "".join(
        (
            f"{leaf_count},{grade}:"
            f"{by_grade[grade][leaf_count - 1].numerator}/"
            f"{by_grade[grade][leaf_count - 1].denominator}\n"
        )
        for leaf_count in range(1, len(by_grade[0]) + 1)
        for grade in RETAINED_GRADES
    ).encode()
    return hashlib.sha256(payload).hexdigest()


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


def _validate_time_and_tree(ledger: SharperCorrectionHorizonLedger) -> None:
    if ledger.b139_mathematical_digest != ledger.b139.mathematical_digest:
        raise ValueError("the nested B139 digest is inconsistent")
    if ledger.b139_mathematical_digest != EXPECTED_B139_MATHEMATICAL_DIGEST:
        raise ValueError("the frozen B139 mathematical payload drifted")
    if ledger.scale != SCALE or ledger.horizon != HORIZON:
        raise ValueError("the B140 time rescaling drifted")
    if ledger.previous_horizon != PREVIOUS_HORIZON:
        raise ValueError("the B139 comparison horizon drifted")
    if ledger.horizon_margin != ledger.horizon - ledger.previous_horizon:
        raise ValueError("the B140 horizon margin drifted")
    if ledger.horizon_margin != EXPECTED_HORIZON_MARGIN:
        raise ValueError("the frozen B140 horizon margin drifted")
    if ledger.b92_b93_horizon != B92_B93_HORIZON:
        raise ValueError("the B92--B93 comparison horizon drifted")
    if ledger.b92_b93_horizon_margin != ledger.horizon - ledger.b92_b93_horizon:
        raise ValueError("the B92--B93 horizon margin is inconsistent")
    if ledger.b92_b93_horizon_margin != EXPECTED_B92_B93_HORIZON_MARGIN:
        raise ValueError("the frozen B92--B93 horizon margin drifted")
    tree_parameter, ratio_upper, remainder = _unresolved_tail(ledger.b139.ledger.b138, SCALE)
    if ledger.tree_parameter != tree_parameter or ledger.tree_ratio_upper != ratio_upper:
        raise ValueError("the sharper Cayley parameters drifted")
    if (
        ledger.tree_ratio_strict_ceiling != TREE_RATIO_CEILING
        or ledger.tree_ratio_upper >= ledger.tree_ratio_strict_ceiling
    ):
        raise ValueError("the sharper Cayley ratio ceiling failed")
    if ledger.unresolved_tail_upper != remainder:
        raise ValueError("the sharper unresolved tail drifted")
    if ledger.unresolved_tail_upper >= UNRESOLVED_TAIL_CEILING:
        raise ValueError("the sharper unresolved-tail ceiling failed")
    if ledger.unresolved_tail_digest != _fraction_digest(remainder):
        raise ValueError("the sharper unresolved-tail digest drifted")
    if ledger.unresolved_tail_digest != EXPECTED_UNRESOLVED_TAIL_DIGEST:
        raise ValueError("the frozen sharper unresolved-tail oracle drifted")
    expected_coefficients = _rescale_coefficients(
        ledger.b139.ledger.b138.ledger.b137.ledger.coefficients,
        SCALE,
    )
    if ledger.coefficients != expected_coefficients:
        raise ValueError("the sharper total tree coefficients drifted")
    if ledger.coefficient_digest != _coefficient_digest(expected_coefficients):
        raise ValueError("the sharper total coefficient digest drifted")
    if ledger.coefficient_digest != EXPECTED_COEFFICIENT_DIGEST:
        raise ValueError("the frozen sharper coefficient oracle drifted")
    expected_center = sum(expected_coefficients, remainder)
    if ledger.center_upper != expected_center:
        raise ValueError("the sharper center upper drifted")
    if ledger.center_digest != _fraction_digest(expected_center):
        raise ValueError("the sharper center digest drifted")
    if ledger.center_digest != EXPECTED_CENTER_DIGEST:
        raise ValueError("the frozen sharper center oracle drifted")
    if (
        ledger.center_strict_ceiling != CENTER_CEILING
        or ledger.center_upper >= ledger.center_strict_ceiling
    ):
        raise ValueError("the sharper center ceiling failed")


def _validate_grade_and_source(ledger: SharperCorrectionHorizonLedger) -> None:
    expected_bounds = _build_grade_bounds(
        ledger.b139.ledger.b138,
        SCALE,
        ledger.unresolved_tail_upper,
    )
    if ledger.grade_bounds != expected_bounds:
        raise ValueError("the sharper vertical-grade ledger drifted")
    if ledger.grade_coefficient_digest != _grade_coefficient_digest(expected_bounds):
        raise ValueError("the sharper grade coefficient digest drifted")
    if ledger.grade_coefficient_digest != EXPECTED_GRADE_COEFFICIENT_DIGEST:
        raise ValueError("the frozen sharper grade-coefficient oracle drifted")
    if ledger.grade_ledger_digest != _grade_ledger_digest(expected_bounds):
        raise ValueError("the sharper grade ledger digest drifted")
    if ledger.grade_ledger_digest != EXPECTED_GRADE_LEDGER_DIGEST:
        raise ValueError("the frozen sharper grade-ledger oracle drifted")
    expected_pairs = _build_exterior_pairs(expected_bounds)
    if ledger.exterior_pairs != expected_pairs:
        raise ValueError("the sharper ordered exterior pairs drifted")
    if ledger.exterior_pair_digest != _exterior_pair_digest(expected_pairs):
        raise ValueError("the sharper exterior-pair digest drifted")
    if ledger.exterior_pair_digest != EXPECTED_EXTERIOR_PAIR_DIGEST:
        raise ValueError("the frozen sharper exterior-pair oracle drifted")
    expected_source = sum(
        (pair.contribution for pair in expected_pairs),
        Fraction(),
    )
    if ledger.exterior_source_upper != expected_source:
        raise ValueError("the sharper exterior source drifted")
    if ledger.exterior_source_digest != _fraction_digest(expected_source):
        raise ValueError("the sharper exterior-source digest drifted")
    if ledger.exterior_source_digest != EXPECTED_EXTERIOR_SOURCE_DIGEST:
        raise ValueError("the frozen sharper exterior-source oracle drifted")
    if ledger.grade_source_upper != GRADE_SOURCE_UPPER:
        raise ValueError("the simple grade-source bound drifted")
    if ledger.exterior_source_upper >= ledger.grade_source_upper:
        raise ValueError("the exact source exceeds the simple grade bound")
    if (
        ledger.exterior_source_strict_ceiling != EXTERIOR_SOURCE_CEILING
        or ledger.grade_source_upper >= ledger.exterior_source_strict_ceiling
    ):
        raise ValueError("the sharper exterior-source ceiling failed")


def _validate_fractional_exponential(ledger: SharperCorrectionHorizonLedger) -> None:
    expected_square = Fraction(44, 19) * ledger.center_strict_ceiling**2 * ledger.horizon
    if ledger.volterra_square_upper != expected_square:
        raise ValueError("the sharper Volterra argument-square drifted")
    if (
        ledger.volterra_square_strict_ceiling != VOLTERRA_SQUARE_CEILING
        or ledger.volterra_square_upper >= ledger.volterra_square_strict_ceiling
    ):
        raise ValueError("the sharper Volterra square ceiling failed")
    if ledger.fractional_exponent != ledger.volterra_square_strict_ceiling - 12:
        raise ValueError("the fractional exponential split drifted")
    if ledger.fractional_exponent != FRACTIONAL_EXPONENT:
        raise ValueError("the frozen fractional exponent drifted")
    if ledger.fractional_tail_ratio != ledger.fractional_exponent / 3:
        raise ValueError("the fractional exponential tail ratio drifted")
    if ledger.fractional_tail_ratio != FRACTIONAL_TAIL_RATIO:
        raise ValueError("the frozen fractional tail ratio drifted")
    expected_fractional_upper = (
        1
        + ledger.fractional_exponent
        + (ledger.fractional_exponent**2 / 2) / (1 - ledger.fractional_tail_ratio)
    )
    if ledger.fractional_exponential_upper != expected_fractional_upper:
        raise ValueError("the fractional exponential upper drifted")
    if ledger.fractional_exponential_upper != FRACTIONAL_EXPONENTIAL_UPPER:
        raise ValueError("the frozen fractional exponential upper drifted")
    if ledger.fractional_exponential_upper >= 2:
        raise ValueError("the fractional exponential bound did not close")
    if ledger.exponential_upper != EXPONENTIAL_UPPER:
        raise ValueError("the sharper exponential cap drifted")


def _validate_sharper_radius(ledger: SharperCorrectionHorizonLedger) -> None:
    if ledger.right_inverse_upper != ledger.exponential_upper / ledger.center_strict_ceiling:
        raise ValueError("the sharper right-inverse upper drifted")
    if ledger.right_inverse_upper != RIGHT_INVERSE_UPPER:
        raise ValueError("the frozen sharper right-inverse upper drifted")
    if (
        ledger.right_inverse_strict_ceiling != RIGHT_INVERSE_CEILING
        or ledger.right_inverse_upper >= ledger.right_inverse_strict_ceiling
    ):
        raise ValueError("the sharper right-inverse ceiling failed")
    if ledger.radius != RADIUS:
        raise ValueError("the sharper correction radius drifted")
    expected_discriminant = (
        1 - 4 * ledger.right_inverse_upper**2 * ledger.exterior_source_strict_ceiling
    )
    if ledger.discriminant_lower != expected_discriminant:
        raise ValueError("the sharper correction discriminant drifted")
    if ledger.discriminant_lower <= 0:
        raise ValueError("the sharper correction discriminant failed")
    expected_self_map = ledger.right_inverse_upper * (
        ledger.exterior_source_strict_ceiling + ledger.radius**2
    )
    if ledger.self_map_upper != expected_self_map:
        raise ValueError("the sharper correction self-map drifted")
    if ledger.self_map_upper >= ledger.radius:
        raise ValueError("the sharper correction ball is not invariant")
    expected_contraction = 2 * ledger.right_inverse_upper * ledger.radius
    if ledger.contraction_upper != expected_contraction:
        raise ValueError("the sharper correction contraction drifted")
    if ledger.contraction_upper >= 1:
        raise ValueError("the sharper correction contraction failed")


def build_b140_sharper_correction_horizon_certificate(
    launch: ExactGaussianFourierField,
) -> B140SharperCorrectionHorizonCertificate:
    b139 = build_b139_extended_correction_horizon_certificate(launch)
    b138 = b139.ledger.b138
    tree_parameter, tree_ratio, unresolved_tail = _unresolved_tail(b138, SCALE)
    coefficients = _rescale_coefficients(
        b138.ledger.b137.ledger.coefficients,
        SCALE,
    )
    center_upper = sum(coefficients, unresolved_tail)
    grade_bounds = _build_grade_bounds(b138, SCALE, unresolved_tail)
    exterior_pairs = _build_exterior_pairs(grade_bounds)
    exterior_source = sum(
        (pair.contribution for pair in exterior_pairs),
        Fraction(),
    )
    volterra_square = Fraction(44, 19) * CENTER_CEILING**2 * HORIZON
    discriminant = 1 - 4 * RIGHT_INVERSE_UPPER**2 * EXTERIOR_SOURCE_CEILING
    self_map = RIGHT_INVERSE_UPPER * (EXTERIOR_SOURCE_CEILING + RADIUS**2)
    contraction = 2 * RIGHT_INVERSE_UPPER * RADIUS
    ledger = SharperCorrectionHorizonLedger(
        b139=b139,
        b139_mathematical_digest=b139.mathematical_digest,
        scale=SCALE,
        horizon=HORIZON,
        previous_horizon=PREVIOUS_HORIZON,
        horizon_margin=HORIZON - PREVIOUS_HORIZON,
        b92_b93_horizon=B92_B93_HORIZON,
        b92_b93_horizon_margin=HORIZON - B92_B93_HORIZON,
        tree_parameter=tree_parameter,
        tree_ratio_upper=tree_ratio,
        tree_ratio_strict_ceiling=TREE_RATIO_CEILING,
        unresolved_tail_upper=unresolved_tail,
        unresolved_tail_digest=_fraction_digest(unresolved_tail),
        coefficients=coefficients,
        coefficient_digest=_coefficient_digest(coefficients),
        center_upper=center_upper,
        center_digest=_fraction_digest(center_upper),
        center_strict_ceiling=CENTER_CEILING,
        grade_bounds=grade_bounds,
        grade_coefficient_digest=_grade_coefficient_digest(grade_bounds),
        grade_ledger_digest=_grade_ledger_digest(grade_bounds),
        exterior_pairs=exterior_pairs,
        exterior_pair_digest=_exterior_pair_digest(exterior_pairs),
        exterior_source_upper=exterior_source,
        exterior_source_digest=_fraction_digest(exterior_source),
        grade_source_upper=GRADE_SOURCE_UPPER,
        exterior_source_strict_ceiling=EXTERIOR_SOURCE_CEILING,
        volterra_square_upper=volterra_square,
        volterra_square_strict_ceiling=VOLTERRA_SQUARE_CEILING,
        fractional_exponent=FRACTIONAL_EXPONENT,
        fractional_tail_ratio=FRACTIONAL_TAIL_RATIO,
        fractional_exponential_upper=FRACTIONAL_EXPONENTIAL_UPPER,
        exponential_upper=EXPONENTIAL_UPPER,
        right_inverse_upper=RIGHT_INVERSE_UPPER,
        right_inverse_strict_ceiling=RIGHT_INVERSE_CEILING,
        radius=RADIUS,
        discriminant_lower=discriminant,
        self_map_upper=self_map,
        contraction_upper=contraction,
    )
    mathematical_digest = hashlib.sha256(ledger.model_dump_json().encode()).hexdigest()
    return B140SharperCorrectionHorizonCertificate(
        ledger=ledger,
        mathematical_digest=mathematical_digest,
    )
