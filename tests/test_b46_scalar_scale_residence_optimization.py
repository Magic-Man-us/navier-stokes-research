from __future__ import annotations

from fractions import Fraction
from math import comb
from pathlib import Path
from typing import Annotated, Literal, Self

import pytest
import test_b46_wiener_residence_majorant as b47
import test_dilated_phase_balanced_depth_three_launch as b46
import test_finite_support_clean_edge_obstruction as exact
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

type Rational = Fraction
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type NonnegativeRational = Annotated[Fraction, Field(ge=0)]
type DerivativeOrder = Annotated[int, Field(ge=0, le=3)]
type Polynomial = tuple[Rational, ...]
type PolynomialSequence = tuple[Polynomial, ...]
type ConstraintName = Literal["moment", "stretching", "signal", "gamma", "p2"]
type WindowEntry = tuple[ConstraintName, Rational]

PROOF_PATH = (
    Path(__file__).resolve().parents[1] / "proofs" / "b46-scalar-scale-residence-optimization.md"
)
REFERENCE_SCALE = Fraction(1, 100)
CANDIDATE_SCALE = Fraction(4215553, 125000000000)
PROMOTED_RESIDENCE = Fraction(9, 10**48)
B47_PROMOTED_RESIDENCE = Fraction(1, 10**52)
LOWER_OPTIMIZER_BRACKET = Fraction(3372442388789, 10**17)
UPPER_OPTIMIZER_BRACKET = Fraction(337244238879, 10**16)
NEAR_P2_SCALE = Fraction(
    15601777463883134788071257000757937046484913,
    10**40,
)
SCALAR_L2_SHAPE = Fraction(5560)
SCALAR_WIENER_SHAPE = Fraction(4 * (43 * 10**8 + 6 * 12**8))
BASE_L2_NORMALIZED = b47._base_l2_squared()
Z_COEFFICIENT = (
    Fraction(65) * SCALAR_L2_SHAPE / (10 * b46.STRENGTH**2 * b46.DILATION**2 * BASE_L2_NORMALIZED)
)
P2_Z_LIMIT = Fraction(6, 49)
WINDOW_ORDER: tuple[ConstraintName, ...] = (
    "moment",
    "stretching",
    "signal",
    "gamma",
    "p2",
)


class ScalarScaleInput(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    lambda_scale: PositiveRational

    @model_validator(mode="after")
    def strictly_p2_eligible(self) -> Self:
        if Z_COEFFICIENT * self.lambda_scale**2 >= P2_Z_LIMIT:
            raise ValueError("scalar scale must satisfy the strict P2 z limit")
        return self


class MajorantPolynomials(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    energy: PolynomialSequence
    enstrophy: PolynomialSequence
    palinstrophy: PolynomialSequence
    stretching: PolynomialSequence
    flux: PolynomialSequence
    signal: PolynomialSequence
    gamma: PolynomialSequence


class GammaOptimizer(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    launch_positive: PositiveRational
    launch_negative: PositiveRational
    bound_linear: PositiveRational
    bound_quadratic: PositiveRational
    bound_cubic: PositiveRational

    def derivative_numerator(self, scale_squared: NonnegativeRational) -> Rational:
        return (
            self.launch_positive * self.bound_linear
            - 2 * self.launch_negative * self.bound_linear * scale_squared
            - (
                self.launch_positive * self.bound_cubic
                + self.launch_negative * self.bound_quadratic
            )
            * scale_squared**2
        )


class ScaleCertificate(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    scale: ScalarScaleInput
    z: PositiveRational
    moment_window: PositiveRational
    stretching_window: PositiveRational
    signal_window: PositiveRational
    gamma_window: PositiveRational
    p2_window: PositiveRational
    active_constraint: ConstraintName
    promoted_residence: PositiveRational
    parabolic_residence: PositiveRational

    @model_validator(mode="after")
    def internally_consistent(self) -> Self:
        windows = {
            "moment": self.moment_window,
            "stretching": self.stretching_window,
            "signal": self.signal_window,
            "gamma": self.gamma_window,
            "p2": self.p2_window,
        }
        minimum = min(windows.values())
        expected = next(name for name in WINDOW_ORDER if windows[name] == minimum)
        if self.active_constraint != expected:
            raise ValueError("active constraint must be the deterministic exact minimum")
        if self.promoted_residence > min(windows.values()):
            raise ValueError("promoted residence exceeds the exact certificate")
        if self.parabolic_residence != 16 * self.promoted_residence:
            raise ValueError("q squared tau must equal sixteen times the L clock")
        return self


def _poly_add(left: Polynomial, right: Polynomial) -> Polynomial:
    size = max(len(left), len(right))
    return tuple(
        (left[index] if index < len(left) else Fraction())
        + (right[index] if index < len(right) else Fraction())
        for index in range(size)
    )


def _poly_scale(polynomial: Polynomial, factor: Rational) -> Polynomial:
    return tuple(factor * coefficient for coefficient in polynomial)


def _poly_product(left: Polynomial, right: Polynomial) -> Polynomial:
    result = [Fraction()] * (len(left) + len(right) - 1)
    for left_index, left_value in enumerate(left):
        for right_index, right_value in enumerate(right):
            result[left_index + right_index] += left_value * right_value
    return tuple(result)


def _poly_value(polynomial: Polynomial, value: Rational) -> Rational:
    return sum(
        (coefficient * value**order for order, coefficient in enumerate(polynomial)),
        start=Fraction(),
    )


def _temporal_product(
    left: PolynomialSequence,
    right: PolynomialSequence,
    order: DerivativeOrder,
) -> Polynomial:
    result: Polynomial = (Fraction(),)
    for index in range(order + 1):
        result = _poly_add(
            result,
            _poly_scale(
                _poly_product(left[index], right[order - index]),
                Fraction(comb(order, index)),
            ),
        )
    return result


def _temporal_triple(
    first: PolynomialSequence,
    second: PolynomialSequence,
    third: PolynomialSequence,
    order: DerivativeOrder,
) -> Polynomial:
    result: Polynomial = (Fraction(),)
    for first_order in range(order + 1):
        for second_order in range(order - first_order + 1):
            third_order = order - first_order - second_order
            factor = Fraction(comb(order, first_order) * comb(order - first_order, second_order))
            result = _poly_add(
                result,
                _poly_scale(
                    _poly_product(
                        _poly_product(first[first_order], second[second_order]),
                        third[third_order],
                    ),
                    factor,
                ),
            )
    return result


def _scalar_jet_per_scale(
    jet_order: DerivativeOrder,
    weight_order: DerivativeOrder,
) -> Rational:
    return b47._jet_multiplier(jet_order, weight_order) * 2 * SCALAR_WIENER_SHAPE


def _scalar_quadratic_bound(
    order: DerivativeOrder,
    left_weight: DerivativeOrder,
    right_weight: DerivativeOrder,
) -> Rational:
    return sum(
        (
            Fraction(comb(order, index))
            * _scalar_jet_per_scale(index, left_weight)
            * _scalar_jet_per_scale(order - index, right_weight)
            for index in range(order + 1)
        ),
        start=Fraction(),
    )


def _transport_bound(order: DerivativeOrder, left_weight: DerivativeOrder) -> Rational:
    total = Fraction()
    for left_order in range(order + 1):
        for base_order in range(order - left_order + 1):
            right_order = order - left_order - base_order
            factor = Fraction(comb(order, left_order) * comb(order - left_order, base_order))
            total += (
                factor
                * _scalar_jet_per_scale(left_order, left_weight)
                * b47.BASE_DECAY_RATE**base_order
                * b46.STRENGTH
                * b47.OPERATOR_CONSTANTS[0]
                * _scalar_jet_per_scale(right_order, 1)
            )
    return total


def _majorant_polynomials() -> MajorantPolynomials:
    dilation = b46.DILATION
    base_l2 = BASE_L2_NORMALIZED
    energy: list[Polynomial] = []
    enstrophy: list[Polynomial] = []
    palinstrophy: list[Polynomial] = []
    stretching: list[Polynomial] = []
    flux: list[Polynomial] = []
    for order in range(4):
        decay = (2 * b47.BASE_DECAY_RATE) ** order
        energy.append(
            (
                dilation**2 * Fraction(1, 2) * b46.STRENGTH**2 * base_l2 * decay,
                Fraction(1, 2) * _scalar_quadratic_bound(order, 0, 0),
            )
        )
        enstrophy.append(
            (
                dilation**4 * b47.BASE_DECAY_RATE * b46.STRENGTH**2 * base_l2 * decay,
                dilation**2 * _scalar_quadratic_bound(order, 0, 2),
            )
        )
        palinstrophy.append(
            (
                dilation**6 * b47.BASE_DECAY_RATE**2 * b46.STRENGTH**2 * base_l2 * decay,
                dilation**4 * _scalar_quadratic_bound(order, 2, 2),
            )
        )
        stretching.append((Fraction(), dilation**4 * _transport_bound(order, 2)))
        flux.append((Fraction(), dilation**2 * _transport_bound(order, 0)))

    energy_sequence = tuple(energy)
    enstrophy_sequence = tuple(enstrophy)
    palinstrophy_sequence = tuple(palinstrophy)
    stretching_sequence = tuple(stretching)
    flux_sequence = tuple(flux)
    signal = tuple(
        _poly_add(
            _poly_scale(
                _temporal_product(stretching_sequence, energy_sequence, order),
                Fraction(2),
            ),
            _temporal_product(flux_sequence, enstrophy_sequence, order),
        )
        for order in range(4)
    )
    gamma = tuple(
        _poly_add(
            _temporal_product(palinstrophy_sequence, signal, order),
            _temporal_triple(
                enstrophy_sequence,
                enstrophy_sequence,
                stretching_sequence,
                order,
            ),
        )
        for order in range(4)
    )
    return MajorantPolynomials(
        energy=energy_sequence,
        enstrophy=enstrophy_sequence,
        palinstrophy=palinstrophy_sequence,
        stretching=stretching_sequence,
        flux=flux_sequence,
        signal=signal,
        gamma=gamma,
    )


def _optimizer() -> GammaOptimizer:
    dilation = b46.DILATION
    base_energy = dilation**2 * Fraction(1, 2) * b46.STRENGTH**2 * BASE_L2_NORMALIZED
    base_enstrophy = dilation**4 * 10 * b46.STRENGTH**2 * BASE_L2_NORMALIZED
    scalar_enstrophy = dilation**2 * 65 * SCALAR_L2_SHAPE
    scalar_palinstrophy = dilation**4 * 65**2 * SCALAR_L2_SHAPE
    stretching_coefficient = b46.STRETCHING_SECOND / (dilation**4 * REFERENCE_SCALE**2)
    launch_positive = stretching_coefficient * (
        2 * base_energy * scalar_palinstrophy - 2 * base_enstrophy * scalar_enstrophy
    )
    launch_negative = stretching_coefficient * scalar_enstrophy**2
    gamma_third = _majorant_polynomials().gamma[3]
    assert gamma_third[0] == 0
    return GammaOptimizer(
        launch_positive=launch_positive,
        launch_negative=launch_negative,
        bound_linear=gamma_third[1],
        bound_quadratic=gamma_third[2],
        bound_cubic=gamma_third[3],
    )


def _certificate(
    raw_scale: Rational,
    promoted_residence: Rational | None = None,
) -> ScaleCertificate:
    scale = ScalarScaleInput.model_validate({"lambda_scale": raw_scale})
    y = scale.lambda_scale**2
    polynomials = _majorant_polynomials()
    optimizer = _optimizer()
    dilation = b46.DILATION
    base_energy = dilation**2 * Fraction(1, 2) * b46.STRENGTH**2 * BASE_L2_NORMALIZED
    stretching_second = b46.STRETCHING_SECOND * y / (dilation**4 * REFERENCE_SCALE**2)
    signal_second = 2 * base_energy * stretching_second
    gamma_second = y**2 * (optimizer.launch_positive - optimizer.launch_negative * y)
    moment_window = Fraction(
        1,
        4 * b46.STRENGTH**2 * b47.OPERATOR_CONSTANTS[8] ** 2,
    )
    stretching_window = 3 * stretching_second / (2 * _poly_value(polynomials.stretching[3], y))
    signal_window = 3 * signal_second / (2 * _poly_value(polynomials.signal[3], y))
    gamma_window = 3 * gamma_second / (2 * _poly_value(polynomials.gamma[3], y))
    enstrophy = (
        dilation**4 * 10 * b46.STRENGTH**2 * BASE_L2_NORMALIZED
        + dilation**2 * 65 * SCALAR_L2_SHAPE * y
    )
    palinstrophy = (
        dilation**6 * 100 * b46.STRENGTH**2 * BASE_L2_NORMALIZED
        + dilation**4 * 65**2 * SCALAR_L2_SHAPE * y
    )
    p2_margin = 16 * dilation**2 * enstrophy - palinstrophy
    p2_derivative_bound = 16 * dilation**2 * _poly_value(polynomials.enstrophy[1], y) + _poly_value(
        polynomials.palinstrophy[1], y
    )
    p2_window = p2_margin / (2 * p2_derivative_bound)
    windows: tuple[WindowEntry, ...] = (
        ("moment", moment_window),
        ("stretching", stretching_window),
        ("signal", signal_window),
        ("gamma", gamma_window),
        ("p2", p2_window),
    )
    active_constraint, exact_residence = min(
        enumerate(windows),
        key=lambda indexed: (indexed[1][1], indexed[0]),
    )[1]
    residence = exact_residence if promoted_residence is None else promoted_residence
    return ScaleCertificate(
        scale=scale,
        z=Z_COEFFICIENT * y,
        moment_window=moment_window,
        stretching_window=stretching_window,
        signal_window=signal_window,
        gamma_window=gamma_window,
        p2_window=p2_window,
        active_constraint=active_constraint,
        promoted_residence=residence,
        parabolic_residence=16 * residence,
    )


def test_scale_input_is_positive_and_strictly_p2_eligible() -> None:
    candidate = ScalarScaleInput.model_validate({"lambda_scale": CANDIDATE_SCALE})
    assert candidate.lambda_scale == CANDIDATE_SCALE
    assert Z_COEFFICIENT == Fraction(
        2201120019783493430492263817854531,
        43755909113197163310188838438387777777962,
    )
    with pytest.raises(ValidationError):
        ScalarScaleInput.model_validate({"lambda_scale": Fraction()})
    with pytest.raises(ValidationError):
        ScalarScaleInput.model_validate({"lambda_scale": Fraction(-1)})
    with pytest.raises(ValidationError):
        ScalarScaleInput.model_validate({"lambda_scale": Fraction(2000)})


def test_candidate_preserves_balance_graph_and_nonzero_depth_three_terminal() -> None:
    candidate_scalar = b46._scalar_field(CANDIDATE_SCALE)
    reference_scalar = b46._scalar_field(REFERENCE_SCALE)
    assert set(candidate_scalar) == set(reference_scalar)
    assert b46.Q_LINEAR * b46.EPSILON + b46.Q_QUADRATIC * b46.EPSILON**2 == 0
    assert b46._shortest_graph()[0][b46.TERMINAL] == 3
    scaled_terminal = exact._gaussian_scale(
        b46.TERMINAL_THIRD_JET,
        CANDIDATE_SCALE / REFERENCE_SCALE,
    )
    assert scaled_terminal != exact.ZERO_GAUSSIAN


def test_gamma_window_has_exact_unimodal_polynomial_form() -> None:
    optimizer = _optimizer()
    polynomials = _majorant_polynomials()
    for scale in (Fraction(1, 1000), CANDIDATE_SCALE, Fraction(1)):
        y = scale**2
        expected_second = y**2 * (optimizer.launch_positive - optimizer.launch_negative * y)
        expected_third = y * (
            optimizer.bound_linear + optimizer.bound_quadratic * y + optimizer.bound_cubic * y**2
        )
        assert _poly_value(polynomials.gamma[3], y) == expected_third
        assert 3 * expected_second / (2 * expected_third) > 0

    lower_y = LOWER_OPTIMIZER_BRACKET**2
    upper_y = UPPER_OPTIMIZER_BRACKET**2
    assert optimizer.derivative_numerator(lower_y) > 0
    assert optimizer.derivative_numerator(upper_y) < 0
    assert optimizer.derivative_numerator(Fraction()) > 0
    p2_boundary = P2_Z_LIMIT / Z_COEFFICIENT
    assert optimizer.launch_positive - optimizer.launch_negative * p2_boundary > 0
    assert optimizer.derivative_numerator(p2_boundary) < 0


def test_gamma_is_the_global_full_certificate_constraint_near_the_maximizer() -> None:
    optimizer = _optimizer()
    polynomials = _majorant_polynomials()
    upper_y = UPPER_OPTIMIZER_BRACKET**2
    upper = _certificate(UPPER_OPTIMIZER_BRACKET)
    assert polynomials.signal[3][0] == 0
    assert polynomials.signal[3][1] > 0
    assert polynomials.signal[3][2] > 0
    assert polynomials.enstrophy[1][0] > 0
    assert polynomials.enstrophy[1][1] > 0
    assert polynomials.palinstrophy[1][0] > 0
    assert polynomials.palinstrophy[1][1] > 0
    gamma_crude_upper = (
        Fraction(3, 2) * upper_y * optimizer.launch_positive / optimizer.bound_linear
    )
    assert gamma_crude_upper < Fraction(1, 10**46)
    assert upper.moment_window > Fraction(1, 10**18)
    assert upper.stretching_window > Fraction(1, 10**31)
    assert upper.signal_window > Fraction(1, 10**32)
    assert upper.p2_window > Fraction(1, 10**6)


def test_candidate_promotes_an_exact_ninety_thousand_fold_residence() -> None:
    certificate = _certificate(CANDIDATE_SCALE, PROMOTED_RESIDENCE)
    assert certificate.z == Fraction(
        39115855355897334193957096763314756963821760579,
        683686079893705676721700600599809027780656250000000000000000000,
    )
    assert certificate.z < P2_Z_LIMIT
    assert certificate.active_constraint == "gamma"
    assert certificate.gamma_window > PROMOTED_RESIDENCE
    assert float(certificate.gamma_window) == pytest.approx(9.631009114675299e-48)
    assert certificate.parabolic_residence == Fraction(144, 10**48)
    assert PROMOTED_RESIDENCE / B47_PROMOTED_RESIDENCE == 90000


def test_general_certificate_selects_gamma_without_an_invalid_promotion() -> None:
    certificate = _certificate(Fraction(1, 10**20))
    assert certificate.active_constraint == "gamma"
    assert certificate.promoted_residence == certificate.gamma_window


def test_general_certificate_selects_p2_near_the_strict_boundary() -> None:
    certificate = _certificate(NEAR_P2_SCALE)
    assert certificate.z < P2_Z_LIMIT
    assert certificate.active_constraint == "p2"
    assert certificate.promoted_residence == certificate.p2_window


def test_proof_states_exact_scope_and_nonclaims() -> None:
    proof = PROOF_PATH.read_text(encoding="utf-8")
    required = (
        "H_2(y)=A y^2-B y^3",
        "H_3^*(y)=y(C+D y+E y^2)",
        "AC-2BC y-(AE+BD)y^2",
        "min W_i(y)<=W_gamma(y)",
        "lambda_c=4215553/125000000000",
        "S_*=9*10^(-48)",
        "q^2 tau_*=1.44*10^(-46)",
        "90,000",
        "fixed B46 support graph",
        "no centered-P1 theorem",
        "no continuation criterion",
        "does not solve the Clay problem",
    )
    for phrase in required:
        assert phrase in proof
