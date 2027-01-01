from __future__ import annotations

import hashlib
import math
from fractions import Fraction
from typing import Self

from pydantic import BaseModel, ConfigDict, model_validator

from ns_persistence.certification.projected_center_correction import (
    B138ProjectedCenterCorrectionCertificate,
    ExteriorGradePair,
    GradeTreeBound,
    build_b138_projected_center_correction_certificate,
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
EXPECTED_B138_MATHEMATICAL_DIGEST = (
    "6a254207a17ee900fa198f25c7ac156634f9c9463be9f56881c175949d43754f"
)
EXPECTED_UNRESOLVED_TAIL_DIGEST = "6995e87bd77230a77d5ff53c830926af41f70f37ac9ac066d2d3ab250ccc37da"
EXPECTED_COEFFICIENT_DIGEST = "097502374ab13070f80f1a328954cc0e3ea2432d0b0b76f1fa935240e270527c"
EXPECTED_CENTER_DIGEST = "0c581cb7fbea1411f02dab56c79438e3d28619f44092ab7cb24f5c65a47935be"
EXPECTED_GRADE_COEFFICIENT_DIGEST = (
    "c2aeb54c385eb4678ba363d9a5fbaa6c13c010ccc18ec4c0070fbc016ebbaf1c"
)
EXPECTED_GRADE_LEDGER_DIGEST = "8e616adb13a49a0e4f21de25475722fdbb82d71354205c0594d3e7806f0bf1de"
EXPECTED_EXTERIOR_PAIR_DIGEST = "8295f42bfe80c22b71cc728b8538bad69b9a4b16120f5a74476eb7eea47afcc4"
EXPECTED_EXTERIOR_SOURCE_DIGEST = "c9b7ad3ef4761e722d4a4348f93f532ad3b7f0d196569fdf625dbab8c791eb3a"
EXPECTED_MATHEMATICAL_DIGEST = "d10afb67849d4bf99a225dc83f7baccdd441fefafd1d18eb6fd135813d46d4f3"
BASE_HORIZON = Fraction(1, 10**12)
SCALE = Fraction(27, 25)
HORIZON = SCALE * BASE_HORIZON
PREVIOUS_HORIZON = Fraction(2_003, 1_920_000_000_000_000)
EXPECTED_HORIZON_MARGIN = Fraction(353, 9_600_000_000_000_000)
FIRST_UNRESOLVED_TERM = 21
TREE_EXPONENTIAL_UPPER = Fraction(87, 32)
CENTER_CEILING = 2_230_000
EXTERIOR_SOURCE_CEILING = Fraction(15, 2)
GRADE_STRICT_CEILINGS: tuple[PositiveExactRational, ...] = (
    Fraction(3_713, 5_000),
    Fraction(2_153, 1_000),
    Fraction(2_229_487),
    Fraction(2_153, 1_000),
    Fraction(3_713, 5_000),
)
VOLTERRA_SQUARE_CEILING = Fraction(25, 2)
EXPONENTIAL_UPPER = Fraction(87, 32) ** 12 * Fraction(5, 3)
RIGHT_INVERSE_UPPER = EXPONENTIAL_UPPER / CENTER_CEILING
RADIUS = Fraction(5, 4)


class ExtendedCorrectionHorizonError(ArithmeticError):
    pass


class _FrozenCertificateModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        revalidate_instances="always",
        strict=True,
        validate_default=True,
    )


class ExtendedCorrectionHorizonLedger(_FrozenCertificateModel):
    b138: B138ProjectedCenterCorrectionCertificate
    b138_mathematical_digest: Sha256Digest
    scale: PositiveExactRational
    horizon: PositiveExactRational
    previous_horizon: PositiveExactRational
    horizon_margin: PositiveExactRational
    tree_parameter: PositiveExactRational
    tree_ratio_upper: PositiveExactRational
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
    exterior_source_strict_ceiling: PositiveExactRational
    volterra_square_upper: PositiveExactRational
    volterra_square_strict_ceiling: PositiveExactRational
    exponential_upper: PositiveExactRational
    right_inverse_upper: PositiveExactRational
    radius: PositiveExactRational
    discriminant_lower: PositiveExactRational
    self_map_upper: PositiveExactRational
    contraction_upper: PositiveExactRational

    @model_validator(mode="after")
    def reconstructs_extended_horizon(self: Self) -> Self:
        _validate_time_and_tree(self)
        _validate_grade_and_source(self)
        _validate_rescaled_radius(self)
        return self


class B139ExtendedCorrectionHorizonCertificate(_FrozenCertificateModel):
    ledger: ExtendedCorrectionHorizonLedger
    mathematical_digest: Sha256Digest

    @model_validator(mode="after")
    def reconstructs_mathematical_digest(self: Self) -> Self:
        actual = hashlib.sha256(self.ledger.model_dump_json().encode()).hexdigest()
        if self.mathematical_digest != actual:
            raise ValueError("the B139 mathematical digest is inconsistent")
        if self.mathematical_digest != EXPECTED_MATHEMATICAL_DIGEST:
            raise ValueError("the frozen B139 mathematical payload drifted")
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
        raise ExtendedCorrectionHorizonError("the rescaled Cayley ratio does not close")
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


def _validate_time_and_tree(ledger: ExtendedCorrectionHorizonLedger) -> None:
    if ledger.b138_mathematical_digest != ledger.b138.mathematical_digest:
        raise ValueError("the nested B138 digest is inconsistent")
    if ledger.b138_mathematical_digest != EXPECTED_B138_MATHEMATICAL_DIGEST:
        raise ValueError("the frozen B138 mathematical payload drifted")
    if ledger.scale != SCALE or ledger.horizon != HORIZON:
        raise ValueError("the B139 time rescaling drifted")
    if ledger.previous_horizon != PREVIOUS_HORIZON:
        raise ValueError("the B92--B93 comparison horizon drifted")
    if ledger.horizon_margin != ledger.horizon - ledger.previous_horizon:
        raise ValueError("the B139 horizon margin drifted")
    if ledger.horizon_margin != EXPECTED_HORIZON_MARGIN:
        raise ValueError("the frozen B139 horizon margin drifted")
    tree_parameter, ratio_upper, remainder = _unresolved_tail(ledger.b138, SCALE)
    if ledger.tree_parameter != tree_parameter or ledger.tree_ratio_upper != ratio_upper:
        raise ValueError("the rescaled Cayley parameters drifted")
    if ledger.tree_ratio_upper >= 1:
        raise ValueError("the rescaled Cayley convergence gate failed")
    if ledger.unresolved_tail_upper != remainder:
        raise ValueError("the rescaled unresolved tail drifted")
    if ledger.unresolved_tail_digest != _fraction_digest(remainder):
        raise ValueError("the rescaled unresolved-tail digest drifted")
    if ledger.unresolved_tail_digest != EXPECTED_UNRESOLVED_TAIL_DIGEST:
        raise ValueError("the frozen unresolved-tail oracle drifted")
    expected_coefficients = _rescale_coefficients(
        ledger.b138.ledger.b137.ledger.coefficients,
        SCALE,
    )
    if ledger.coefficients != expected_coefficients:
        raise ValueError("the rescaled total tree coefficients drifted")
    if ledger.coefficient_digest != _coefficient_digest(expected_coefficients):
        raise ValueError("the rescaled total coefficient digest drifted")
    if ledger.coefficient_digest != EXPECTED_COEFFICIENT_DIGEST:
        raise ValueError("the frozen rescaled coefficient oracle drifted")
    expected_center = sum(expected_coefficients, remainder)
    if ledger.center_upper != expected_center:
        raise ValueError("the rescaled center upper drifted")
    if ledger.center_digest != _fraction_digest(expected_center):
        raise ValueError("the rescaled center digest drifted")
    if ledger.center_digest != EXPECTED_CENTER_DIGEST:
        raise ValueError("the frozen rescaled center oracle drifted")
    if (
        ledger.center_strict_ceiling != CENTER_CEILING
        or ledger.center_upper >= ledger.center_strict_ceiling
    ):
        raise ValueError("the rescaled center ceiling failed")


def _validate_grade_and_source(ledger: ExtendedCorrectionHorizonLedger) -> None:
    expected_bounds = _build_grade_bounds(
        ledger.b138,
        SCALE,
        ledger.unresolved_tail_upper,
    )
    if ledger.grade_bounds != expected_bounds:
        raise ValueError("the rescaled vertical-grade ledger drifted")
    if ledger.grade_coefficient_digest != _grade_coefficient_digest(expected_bounds):
        raise ValueError("the rescaled grade coefficient digest drifted")
    if ledger.grade_coefficient_digest != EXPECTED_GRADE_COEFFICIENT_DIGEST:
        raise ValueError("the frozen rescaled grade-coefficient oracle drifted")
    if ledger.grade_ledger_digest != _grade_ledger_digest(expected_bounds):
        raise ValueError("the rescaled grade ledger digest drifted")
    if ledger.grade_ledger_digest != EXPECTED_GRADE_LEDGER_DIGEST:
        raise ValueError("the frozen rescaled grade-ledger oracle drifted")
    expected_pairs = _build_exterior_pairs(expected_bounds)
    if ledger.exterior_pairs != expected_pairs:
        raise ValueError("the rescaled ordered exterior pairs drifted")
    if ledger.exterior_pair_digest != _exterior_pair_digest(expected_pairs):
        raise ValueError("the rescaled exterior-pair digest drifted")
    if ledger.exterior_pair_digest != EXPECTED_EXTERIOR_PAIR_DIGEST:
        raise ValueError("the frozen rescaled exterior-pair oracle drifted")
    expected_source = sum(
        (pair.contribution for pair in expected_pairs),
        Fraction(),
    )
    if ledger.exterior_source_upper != expected_source:
        raise ValueError("the rescaled exterior source drifted")
    if ledger.exterior_source_digest != _fraction_digest(expected_source):
        raise ValueError("the rescaled exterior-source digest drifted")
    if ledger.exterior_source_digest != EXPECTED_EXTERIOR_SOURCE_DIGEST:
        raise ValueError("the frozen rescaled exterior-source oracle drifted")
    if (
        ledger.exterior_source_strict_ceiling != EXTERIOR_SOURCE_CEILING
        or ledger.exterior_source_upper >= ledger.exterior_source_strict_ceiling
    ):
        raise ValueError("the rescaled exterior-source ceiling failed")


def _validate_rescaled_radius(ledger: ExtendedCorrectionHorizonLedger) -> None:
    expected_square = Fraction(44, 19) * ledger.center_strict_ceiling**2 * ledger.horizon
    if ledger.volterra_square_upper != expected_square:
        raise ValueError("the rescaled Volterra argument-square drifted")
    if (
        ledger.volterra_square_strict_ceiling != VOLTERRA_SQUARE_CEILING
        or ledger.volterra_square_upper >= ledger.volterra_square_strict_ceiling
    ):
        raise ValueError("the rescaled Volterra square ceiling failed")
    if ledger.exponential_upper != EXPONENTIAL_UPPER:
        raise ValueError("the rescaled exponential cap drifted")
    if ledger.right_inverse_upper != RIGHT_INVERSE_UPPER:
        raise ValueError("the rescaled right-inverse cap drifted")
    if ledger.right_inverse_upper >= Fraction(61, 500):
        raise ValueError("the rescaled right-inverse target failed")
    if ledger.radius != RADIUS:
        raise ValueError("the rescaled correction radius drifted")
    expected_discriminant = (
        1 - 4 * ledger.right_inverse_upper**2 * ledger.exterior_source_strict_ceiling
    )
    if ledger.discriminant_lower != expected_discriminant:
        raise ValueError("the rescaled correction discriminant drifted")
    if ledger.discriminant_lower <= Fraction(2, 5):
        raise ValueError("the rescaled correction discriminant margin failed")
    expected_self_map = ledger.right_inverse_upper * (
        ledger.exterior_source_strict_ceiling + ledger.radius**2
    )
    if ledger.self_map_upper != expected_self_map:
        raise ValueError("the rescaled correction self-map drifted")
    if ledger.self_map_upper >= ledger.radius:
        raise ValueError("the rescaled correction ball is not invariant")
    expected_contraction = 2 * ledger.right_inverse_upper * ledger.radius
    if ledger.contraction_upper != expected_contraction:
        raise ValueError("the rescaled correction contraction drifted")
    if ledger.contraction_upper >= 1:
        raise ValueError("the rescaled correction contraction failed")


def build_b139_extended_correction_horizon_certificate(
    launch: ExactGaussianFourierField,
) -> B139ExtendedCorrectionHorizonCertificate:
    b138 = build_b138_projected_center_correction_certificate(launch)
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
    ledger = ExtendedCorrectionHorizonLedger(
        b138=b138,
        b138_mathematical_digest=b138.mathematical_digest,
        scale=SCALE,
        horizon=HORIZON,
        previous_horizon=PREVIOUS_HORIZON,
        horizon_margin=HORIZON - PREVIOUS_HORIZON,
        tree_parameter=tree_parameter,
        tree_ratio_upper=tree_ratio,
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
        exterior_source_strict_ceiling=EXTERIOR_SOURCE_CEILING,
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
    return B139ExtendedCorrectionHorizonCertificate(
        ledger=ledger,
        mathematical_digest=mathematical_digest,
    )
