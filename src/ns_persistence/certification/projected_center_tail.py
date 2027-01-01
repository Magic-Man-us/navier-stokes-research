from __future__ import annotations

import hashlib
import math
from fractions import Fraction
from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, model_validator

from ns_persistence.types import (
    ExactGaussianFourierField,
    ExactGaussianFourierVector,
    ExactRational,
    FourierMode,
    PositiveExactRational,
    PositiveInteger,
    Sha256Digest,
    WordShell,
)

ETA = Fraction(33, 32)
NU = Fraction(33, 32)
HORIZON = Fraction(1, 10**12)
SQRT_DENOMINATOR = 10**6
EXACT_TERM_COUNT = 20
FIRST_UNRESOLVED_TERM = EXACT_TERM_COUNT + 1
EXPONENTIAL_UPPER = Fraction(87, 32)
EXPECTED_LAUNCH_SUPPORT = 44
EXPECTED_LAUNCH_DIGEST = "090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4"
EXPECTED_MAXIMUM_FREQUENCY_SQUARE = 1_254_970_340
EXPECTED_FREQUENCY_CEILING = 35_426
EXPECTED_LAUNCH_UPPER = Fraction(1_096_992_607_706_061, 512_000_000)
EXPECTED_LAUNCH_CEILING = 2_142_564
EXPECTED_TREE_PARAMETER = Fraction(9_487_809_033, 62_500_000_000)
EXPECTED_RATIO_UPPER = Fraction(825_439_385_871, 2_000_000_000_000)
EXPECTED_COEFFICIENT_DIGEST = (
    "1f724f994d69ed3a89d98c2d901fa9dfc27a4fa04d00a6b990ad192b6e675ca6"
)
EXPECTED_MATHEMATICAL_DIGEST = (
    "a3436eb30e1427885014a7509ce3b43dc8f6172249049426503c12c94bcce37c"
)
TAIL_SHELLS: tuple[WordShell, ...] = (1, 3, 4, 5, 6, 8, 10)
EXPECTED_TAIL_CEILINGS: tuple[PositiveInteger, ...] = (
    2_222_670,
    4_453,
    296,
    22,
    2,
    1,
    1,
)
EXPECTED_TAIL_DIGESTS: tuple[Sha256Digest, ...] = (
    "f55f1e10fbd9216746962f312ab97dcccfa7579f0bf3c6aef6aa85277f369d8a",
    "ef7eeac49c07cbb76f840c6b72bff64d1733adf8593721090f2aa48cff3be319",
    "62b612152be0169ed7559215d543ef5e27bcb94d24e8b4465cb2b6d5f824cf34",
    "64ceac8b0fdff2a82e8d22644acba9dbbbdf8d5ee96e1841b17495bd3cbf051a",
    "024fdf0fe73615a106032d3eeb3e030f5f93b911cc81b996136c0b76e8adf412",
    "f65555048572149a4a5d4c37af6caf76a1ea2da8b0d25d5e9f78f4e5f5496b88",
    "d6b65aadd27088400087f21cd65a27cc4b0e84792b38fea0cb06e22dba5ab93d",
)


class ProjectedCenterTailError(ArithmeticError):
    pass


class _FrozenCertificateModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        revalidate_instances="always",
        strict=True,
        validate_default=True,
    )


class LaunchTreeLabel(_FrozenCertificateModel):
    mode: FourierMode
    word_depth: Literal[0, 1]
    vertical_grade_abs: int
    coefficient_square: PositiveExactRational
    coefficient_magnitude_upper: PositiveExactRational
    frequency_square: PositiveInteger
    frequency_upper: PositiveExactRational
    weight: PositiveExactRational
    weighted_amplitude_upper: PositiveExactRational

    @model_validator(mode="after")
    def reconstructs_outward_label(self: Self) -> Self:
        expected_depth = 0 if self.mode[0] == 0 and self.mode[1] == 0 else 1
        if self.word_depth != expected_depth:
            raise ValueError("the launch word-depth assignment drifted")
        if self.vertical_grade_abs != abs(self.mode[2]):
            raise ValueError("the launch vertical grade drifted")
        if self.frequency_square != _mode_squared(self.mode):
            raise ValueError("the launch frequency square drifted")
        _require_outward_square_root(
            self.coefficient_square,
            self.coefficient_magnitude_upper,
        )
        _require_outward_square_root(Fraction(self.frequency_square), self.frequency_upper)
        expected_weight = _mode_weight(self.mode)
        if self.weight != expected_weight:
            raise ValueError("the launch tree weight drifted")
        if self.weighted_amplitude_upper != self.weight * self.coefficient_magnitude_upper:
            raise ValueError("the weighted launch amplitude drifted")
        return self


class WordTailBound(_FrozenCertificateModel):
    shell: WordShell
    upper: PositiveExactRational
    strict_ceiling: PositiveInteger
    digest: Sha256Digest

    @model_validator(mode="after")
    def reconstructs_bound(self: Self) -> Self:
        if self.upper >= self.strict_ceiling:
            raise ValueError("the word-tail ceiling is not strict")
        if self.digest != _fraction_digest(self.upper):
            raise ValueError("the word-tail digest drifted")
        return self


class ProjectedCenterTreeTailLedger(_FrozenCertificateModel):
    launch_support: PositiveInteger
    launch_digest: Sha256Digest
    labels: tuple[LaunchTreeLabel, ...]
    weighted_launch_upper: PositiveExactRational
    maximum_frequency_square: PositiveInteger
    frequency_ceiling: PositiveInteger
    horizon: PositiveExactRational
    exact_term_count: PositiveInteger
    tree_parameter: PositiveExactRational
    ratio_upper: PositiveExactRational
    coefficients: tuple[PositiveExactRational, ...]
    coefficient_digest: Sha256Digest
    unresolved_tail_upper: PositiveExactRational
    tail_bounds: tuple[WordTailBound, ...]
    center_remote_shell: WordShell
    center_remote_strict_ceiling: PositiveInteger
    remote_volterra_upper: PositiveExactRational

    @model_validator(mode="after")
    def reconstructs_majorant(self: Self) -> Self:
        _validate_frozen_scalars(self)
        coefficients = _tree_coefficients(self.labels)
        if self.coefficients != coefficients:
            raise ValueError("the 44-label tree coefficients drifted")
        if self.coefficient_digest != _coefficient_digest(coefficients):
            raise ValueError("the tree-coefficient digest drifted")
        unresolved_tail = _unresolved_tail(self.tree_parameter, self.ratio_upper)
        if self.unresolved_tail_upper != unresolved_tail:
            raise ValueError("the uniform Cayley-tree remainder drifted")
        expected_bounds = _tail_bounds(coefficients, unresolved_tail)
        if self.tail_bounds != expected_bounds:
            raise ValueError("the frozen word-tail ledger drifted")
        remote = _bound_for_shell(self.tail_bounds, self.center_remote_shell)
        if self.center_remote_strict_ceiling != remote.strict_ceiling:
            raise ValueError("the center-remote ceiling drifted")
        expected_portal = Fraction(2 * remote.strict_ceiling, 10**6)
        if self.remote_volterra_upper != expected_portal:
            raise ValueError("the center-remote Volterra gain drifted")
        return self


class B137ProjectedCenterTailCertificate(_FrozenCertificateModel):
    ledger: ProjectedCenterTreeTailLedger
    mathematical_digest: Sha256Digest

    @model_validator(mode="after")
    def reconstructs_mathematical_digest(self: Self) -> Self:
        actual = hashlib.sha256(self.ledger.model_dump_json().encode()).hexdigest()
        if self.mathematical_digest != actual:
            raise ValueError("the B137 mathematical digest is inconsistent")
        if self.mathematical_digest != EXPECTED_MATHEMATICAL_DIGEST:
            raise ValueError("the frozen B137 mathematical payload drifted")
        return self


def _mode_squared(mode: FourierMode) -> int:
    return mode[0] ** 2 + mode[1] ** 2 + mode[2] ** 2


def _coefficient_square(value: ExactGaussianFourierVector) -> ExactRational:
    return sum(
        (real**2 + imaginary**2 for real, imaginary in value),
        Fraction(),
    )


def _upward_sqrt(value: PositiveExactRational) -> PositiveExactRational:
    scaled = (
        value.numerator * SQRT_DENOMINATOR**2 + value.denominator - 1
    ) // value.denominator
    numerator = math.isqrt(scaled)
    if numerator**2 < scaled:
        numerator += 1
    result = Fraction(numerator, SQRT_DENOMINATOR)
    _require_outward_square_root(value, result)
    return result


def _require_outward_square_root(
    value: PositiveExactRational,
    upper: PositiveExactRational,
) -> None:
    if upper.denominator > SQRT_DENOMINATOR or upper**2 < value:
        raise ValueError("a launch square-root enclosure rounded downward")
    predecessor = upper - Fraction(1, SQRT_DENOMINATOR)
    if predecessor >= 0 and predecessor**2 >= value:
        raise ValueError("a launch square-root enclosure is not the micro-ceiling")


def _mode_weight(mode: FourierMode) -> PositiveExactRational:
    word_depth = 0 if mode[0] == 0 and mode[1] == 0 else 1
    vertical_grade = abs(mode[2])
    return ETA**word_depth * (1 + vertical_grade) * NU**vertical_grade


def _build_label(
    mode: FourierMode,
    value: ExactGaussianFourierVector,
) -> LaunchTreeLabel:
    coefficient_square = _coefficient_square(value)
    coefficient_magnitude_upper = _upward_sqrt(coefficient_square)
    frequency_square = _mode_squared(mode)
    frequency_upper = _upward_sqrt(Fraction(frequency_square))
    weight = _mode_weight(mode)
    return LaunchTreeLabel(
        mode=mode,
        word_depth=0 if mode[0] == 0 and mode[1] == 0 else 1,
        vertical_grade_abs=abs(mode[2]),
        coefficient_square=coefficient_square,
        coefficient_magnitude_upper=coefficient_magnitude_upper,
        frequency_square=frequency_square,
        frequency_upper=frequency_upper,
        weight=weight,
        weighted_amplitude_upper=weight * coefficient_magnitude_upper,
    )


def _field_digest(field: ExactGaussianFourierField) -> Sha256Digest:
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


def _launch_is_hermitian(field: ExactGaussianFourierField) -> bool:
    for mode, value in field.items():
        negative_mode: FourierMode = -mode[0], -mode[1], -mode[2]
        conjugate: ExactGaussianFourierVector = (
            (value[0][0], -value[0][1]),
            (value[1][0], -value[1][1]),
            (value[2][0], -value[2][1]),
        )
        if field.get(negative_mode) != conjugate:
            return False
    return True


def _launch_is_transverse(field: ExactGaussianFourierField) -> bool:
    for mode, value in field.items():
        for part in (0, 1):
            dot = sum(
                (Fraction(mode[index]) * value[index][part] for index in range(3)),
                Fraction(),
            )
            if dot:
                return False
    return True


def _launch_lies_in_gamma(field: ExactGaussianFourierField) -> bool:
    for physical_x, physical_y, _ in field:
        if (-46 * physical_x + 9 * physical_y) % 2_197:
            return False
        if (9 * physical_x + 46 * physical_y) % 2_197:
            return False
    return True


def _polynomial_multiply(
    left: tuple[ExactRational, ...],
    right: tuple[ExactRational, ...],
    maximum_degree: int,
) -> tuple[ExactRational, ...]:
    output = [Fraction()] * (maximum_degree + 1)
    for left_degree, left_value in enumerate(left):
        for right_degree, right_value in enumerate(right):
            output_degree = left_degree + right_degree
            if output_degree > maximum_degree:
                break
            output[output_degree] += left_value * right_value
    return tuple(output)


def _phi_coefficients(
    labels: tuple[LaunchTreeLabel, ...],
) -> tuple[ExactRational, ...]:
    coefficients: list[ExactRational] = []
    for degree in range(EXACT_TERM_COUNT):
        coefficient = sum(
            (
                label.weighted_amplitude_upper
                * (2 * HORIZON * label.frequency_upper) ** degree
                for label in labels
            ),
            Fraction(),
        ) / math.factorial(degree)
        coefficients.append(coefficient)
    return tuple(coefficients)


def _tree_coefficients(
    labels: tuple[LaunchTreeLabel, ...],
) -> tuple[PositiveExactRational, ...]:
    phi = _phi_coefficients(labels)
    coefficients: list[PositiveExactRational] = []
    for leaf_count in range(1, EXACT_TERM_COUNT + 1):
        polynomial: tuple[ExactRational, ...] = (Fraction(1),) + (
            Fraction(),
        ) * (leaf_count - 1)
        for _ in range(leaf_count):
            polynomial = _polynomial_multiply(polynomial, phi, leaf_count - 1)
        coefficients.append(polynomial[leaf_count - 1] / leaf_count)
    return tuple(coefficients)


def _uniform_tree_term(
    leaf_count: PositiveInteger,
    tree_parameter: PositiveExactRational,
) -> PositiveExactRational:
    return (
        Fraction(EXPECTED_LAUNCH_CEILING)
        * Fraction(leaf_count ** (leaf_count - 1), math.factorial(leaf_count))
        * tree_parameter ** (leaf_count - 1)
    )


def _unresolved_tail(
    tree_parameter: PositiveExactRational,
    ratio_upper: PositiveExactRational,
) -> PositiveExactRational:
    if ratio_upper >= 1:
        raise ProjectedCenterTailError("the Cayley-tree ratio does not close")
    return _uniform_tree_term(FIRST_UNRESOLVED_TERM, tree_parameter) / (
        1 - ratio_upper
    )


def _fraction_digest(value: ExactRational) -> Sha256Digest:
    encoded = f"{value.numerator}/{value.denominator}".encode()
    return hashlib.sha256(encoded).hexdigest()


def _coefficient_digest(
    coefficients: tuple[PositiveExactRational, ...],
) -> Sha256Digest:
    payload = "".join(
        f"{index}:{value.numerator}/{value.denominator}\n"
        for index, value in enumerate(coefficients, start=1)
    ).encode()
    return hashlib.sha256(payload).hexdigest()


def _tail_bounds(
    coefficients: tuple[PositiveExactRational, ...],
    unresolved_tail: PositiveExactRational,
) -> tuple[WordTailBound, ...]:
    bounds: list[WordTailBound] = []
    for shell, ceiling, digest in zip(
        TAIL_SHELLS,
        EXPECTED_TAIL_CEILINGS,
        EXPECTED_TAIL_DIGESTS,
        strict=True,
    ):
        upper = sum(coefficients[shell - 1 :], unresolved_tail)
        bounds.append(
            WordTailBound(
                shell=shell,
                upper=upper,
                strict_ceiling=ceiling,
                digest=digest,
            )
        )
    return tuple(bounds)


def _bound_for_shell(
    bounds: tuple[WordTailBound, ...],
    shell: WordShell,
) -> WordTailBound:
    matching = tuple(bound for bound in bounds if bound.shell == shell)
    if len(matching) != 1:
        raise ProjectedCenterTailError("the requested word-tail shell is not unique")
    return matching[0]


def _validate_frozen_scalars(ledger: ProjectedCenterTreeTailLedger) -> None:
    if ledger.launch_support != EXPECTED_LAUNCH_SUPPORT:
        raise ValueError("the B56 launch support drifted")
    if ledger.launch_digest != EXPECTED_LAUNCH_DIGEST:
        raise ValueError("the B56 launch digest drifted")
    if len(ledger.labels) != EXPECTED_LAUNCH_SUPPORT:
        raise ValueError("the launch-label ledger is incomplete")
    weighted_launch_upper = sum(
        (label.weighted_amplitude_upper for label in ledger.labels),
        Fraction(),
    )
    if ledger.weighted_launch_upper != weighted_launch_upper:
        raise ValueError("the weighted launch sum drifted")
    if ledger.weighted_launch_upper != EXPECTED_LAUNCH_UPPER:
        raise ValueError("the frozen weighted launch oracle drifted")
    if math.ceil(ledger.weighted_launch_upper) != EXPECTED_LAUNCH_CEILING:
        raise ValueError("the frozen weighted launch ceiling drifted")
    maximum_frequency_square = max(label.frequency_square for label in ledger.labels)
    if ledger.maximum_frequency_square != maximum_frequency_square:
        raise ValueError("the maximum launch frequency drifted")
    if ledger.maximum_frequency_square != EXPECTED_MAXIMUM_FREQUENCY_SQUARE:
        raise ValueError("the frozen maximum-frequency oracle drifted")
    if ledger.frequency_ceiling != EXPECTED_FREQUENCY_CEILING:
        raise ValueError("the launch frequency ceiling drifted")
    if ledger.horizon != HORIZON or ledger.exact_term_count != EXACT_TERM_COUNT:
        raise ValueError("the tree horizon or exact-term count drifted")
    expected_tree_parameter = (
        2
        * ledger.frequency_ceiling
        * EXPECTED_LAUNCH_CEILING
        * ledger.horizon
    )
    if ledger.tree_parameter != expected_tree_parameter:
        raise ValueError("the finite-ancestry tree parameter drifted")
    if ledger.tree_parameter != EXPECTED_TREE_PARAMETER:
        raise ValueError("the frozen tree-parameter oracle drifted")
    if ledger.ratio_upper != EXPONENTIAL_UPPER * ledger.tree_parameter:
        raise ValueError("the Cayley-tree ratio majorant drifted")
    if ledger.ratio_upper != EXPECTED_RATIO_UPPER or ledger.ratio_upper >= 1:
        raise ValueError("the frozen Cayley-tree convergence gate failed")
    if ledger.coefficient_digest != EXPECTED_COEFFICIENT_DIGEST:
        raise ValueError("the frozen coefficient oracle drifted")
    if ledger.center_remote_shell != 3:
        raise ValueError("the B135 center-remote shell drifted")


def build_b137_projected_center_tail_certificate(
    launch: ExactGaussianFourierField,
) -> B137ProjectedCenterTailCertificate:
    if len(launch) != EXPECTED_LAUNCH_SUPPORT:
        raise ProjectedCenterTailError("the B56 launch must have exactly 44 modes")
    if (0, 0, 0) in launch:
        raise ProjectedCenterTailError("the B56 launch must be mean zero")
    if not _launch_is_hermitian(launch):
        raise ProjectedCenterTailError("the B56 launch must be Hermitian")
    if not _launch_is_transverse(launch):
        raise ProjectedCenterTailError("the B56 launch must be transverse")
    if not _launch_lies_in_gamma(launch):
        raise ProjectedCenterTailError("the B56 launch left the Gamma lattice")

    labels = tuple(_build_label(mode, value) for mode, value in sorted(launch.items()))
    weighted_launch_upper = sum(
        (label.weighted_amplitude_upper for label in labels),
        Fraction(),
    )
    frequency_ceiling = math.ceil(max(label.frequency_upper for label in labels))
    tree_parameter = 2 * frequency_ceiling * EXPECTED_LAUNCH_CEILING * HORIZON
    ratio_upper = EXPONENTIAL_UPPER * tree_parameter
    coefficients = _tree_coefficients(labels)
    unresolved_tail = _unresolved_tail(tree_parameter, ratio_upper)
    tail_bounds = _tail_bounds(coefficients, unresolved_tail)
    remote = _bound_for_shell(tail_bounds, 3)
    ledger = ProjectedCenterTreeTailLedger(
        launch_support=len(launch),
        launch_digest=_field_digest(launch),
        labels=labels,
        weighted_launch_upper=weighted_launch_upper,
        maximum_frequency_square=max(label.frequency_square for label in labels),
        frequency_ceiling=frequency_ceiling,
        horizon=HORIZON,
        exact_term_count=EXACT_TERM_COUNT,
        tree_parameter=tree_parameter,
        ratio_upper=ratio_upper,
        coefficients=coefficients,
        coefficient_digest=_coefficient_digest(coefficients),
        unresolved_tail_upper=unresolved_tail,
        tail_bounds=tail_bounds,
        center_remote_shell=3,
        center_remote_strict_ceiling=remote.strict_ceiling,
        remote_volterra_upper=Fraction(2 * remote.strict_ceiling, 10**6),
    )
    mathematical_digest = hashlib.sha256(ledger.model_dump_json().encode()).hexdigest()
    return B137ProjectedCenterTailCertificate(
        ledger=ledger,
        mathematical_digest=mathematical_digest,
    )
