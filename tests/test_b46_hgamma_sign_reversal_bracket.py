from __future__ import annotations

from fractions import Fraction
from functools import cache
from math import factorial
from pathlib import Path
from typing import Annotated, Self

import pytest
import test_b46_sixth_order_h2_tail_residence as b51
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

type Rational = Fraction
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type NonnegativeRational = Annotated[Fraction, Field(ge=0)]
type Interval = tuple[Rational, Rational]

PROOF_PATH = Path(__file__).resolve().parents[1] / "proofs" / "b46-hgamma-sign-reversal-bracket.md"
COMMON_HORIZON = Fraction(19, 20_000_000_000)
POSITIVE_POINT = Fraction(81190939107588203, 10**26)
NEGATIVE_POINT = Fraction(81190939107588209, 10**26)
BRACKET_WIDTH = Fraction(6, 10**26)
NEGATIVE_SLAB: Interval = (
    Fraction(13, 16_000_000_000),
    Fraction(4063, 5_000_000_000_000),
)
WIDE_NEGATIVE_SLAB: Interval = (
    Fraction(163, 200000000000),
    Fraction(8151, 10000000000000),
)


class HorizonOracle(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    horizon: PositiveRational
    growth_constant: PositiveRational
    theta: PositiveRational
    growth_denominator: PositiveRational
    residual_polynomial: PositiveRational
    residual_transport_cap: PositiveRational
    residual_exponential_tail: PositiveRational
    residual_coefficient: PositiveRational
    center_cap: PositiveRational
    error_coefficient: PositiveRational

    @model_validator(mode="after")
    def exact_horizon_relations(self) -> Self:
        transport_constant, commutator_constant = b51._operator_constants()
        expected_growth = transport_constant**2 / 2 + commutator_constant
        residual = b51._residual_components(self.horizon)
        if self.theta != self.growth_constant * self.horizon:
            raise ValueError("theta must be recomputed at the requested horizon")
        if self.growth_constant != expected_growth:
            raise ValueError("growth constant must be recomputed from both operator constants")
        if self.theta >= 1 or self.growth_denominator != 1 - self.theta:
            raise ValueError("growth denominator must equal one minus theta and remain positive")
        expected_tail = (
            Fraction(10 ** (b51.ORDER + 1), factorial(b51.ORDER + 1))
            * self.horizon
            * self.residual_transport_cap
        )
        if self.residual_exponential_tail != expected_tail:
            raise ValueError("exponential residual tail is stale or incomplete")
        if self.residual_coefficient != (self.residual_polynomial + self.residual_exponential_tail):
            raise ValueError("residual coefficient must retain both horizon components")
        if (
            self.residual_polynomial != residual.polynomial
            or self.residual_transport_cap != residual.transport_cap
            or self.residual_exponential_tail != residual.exponential_tail
            or self.residual_coefficient != residual.total
        ):
            raise ValueError("residual data must be recomputed at the requested horizon")
        if self.center_cap != b51._center_wiener_cap(self.horizon):
            raise ValueError("center cap must be recomputed at the requested horizon")
        if self.error_coefficient != (self.residual_coefficient / (7 * self.growth_denominator)):
            raise ValueError("error coefficient must be recomputed at the requested horizon")
        return self


class DiagnosticEnclosure(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    left: NonnegativeRational
    right: PositiveRational
    horizon: HorizonOracle
    center: b51.SlabCenterValues
    errors: b51.DiagnosticErrors
    enstrophy_lower: Rational
    enstrophy_upper: Rational
    palinstrophy_lower: Rational
    palinstrophy_upper: Rational
    stretching_lower: Rational
    stretching_upper: Rational
    signal_lower: Rational
    signal_upper: Rational
    gamma_lower: Rational
    gamma_upper: Rational
    p2_lower: Rational
    p2_upper: Rational

    @model_validator(mode="after")
    def exact_full_error_enclosures(self) -> Self:
        if not self.left <= self.right <= self.horizon.horizon:
            raise ValueError("slab must be ordered inside its recomputed horizon")
        domain = (self.left, self.right)
        expected_center = b51._slab_center(domain)
        transport_constant, commutator_constant = b51._operator_constants()
        expected_errors = b51._diagnostic_errors(
            expected_center,
            b51.DiagnosticErrorInputs(
                upper_time=self.right,
                error_coefficient=self.horizon.error_coefficient,
                center_cap=self.horizon.center_cap,
                transport_constant=transport_constant,
                commutator_constant=commutator_constant,
            ),
        )
        if self.center != expected_center or self.errors != expected_errors:
            raise ValueError("center and errors must be recomputed on the stated slab")
        time_squared = self.right**2
        exact_bounds = (
            (
                self.enstrophy_lower,
                self.center.enstrophy[0] - time_squared * self.errors.enstrophy_over_s2,
                self.enstrophy_upper,
                self.center.enstrophy[1] + time_squared * self.errors.enstrophy_over_s2,
            ),
            (
                self.palinstrophy_lower,
                self.center.palinstrophy[0] - time_squared * self.errors.palinstrophy_over_s2,
                self.palinstrophy_upper,
                self.center.palinstrophy[1] + time_squared * self.errors.palinstrophy_over_s2,
            ),
            (
                self.stretching_lower,
                self.center.stretching_quotient[0] - self.errors.stretching_over_s2,
                self.stretching_upper,
                self.center.stretching_quotient[1] + self.errors.stretching_over_s2,
            ),
            (
                self.signal_lower,
                self.center.signal_quotient[0] - self.errors.signal_over_s2,
                self.signal_upper,
                self.center.signal_quotient[1] + self.errors.signal_over_s2,
            ),
            (
                self.gamma_lower,
                self.center.gamma_quotient[0] - self.errors.gamma_over_s2,
                self.gamma_upper,
                self.center.gamma_quotient[1] + self.errors.gamma_over_s2,
            ),
            (
                self.p2_lower,
                self.center.p2[0] - self.errors.p2,
                self.p2_upper,
                self.center.p2[1] + self.errors.p2,
            ),
        )
        if any(
            lower != exact_lower or upper != exact_upper
            for lower, exact_lower, upper, exact_upper in exact_bounds
        ):
            raise ValueError("diagnostic enclosure must add and subtract the full error radius")
        return self


class SignReversalCertificate(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    positive_point: DiagnosticEnclosure
    negative_point: DiagnosticEnclosure
    bracket: DiagnosticEnclosure
    negative_slab: DiagnosticEnclosure

    @model_validator(mode="after")
    def exact_oriented_geometry(self) -> Self:
        if (
            self.positive_point.left != POSITIVE_POINT
            or self.positive_point.right != POSITIVE_POINT
            or self.negative_point.left != NEGATIVE_POINT
            or self.negative_point.right != NEGATIVE_POINT
            or self.negative_point.left - self.positive_point.right != BRACKET_WIDTH
        ):
            raise ValueError("certificate must retain the exact promoted point bracket")
        if (self.negative_slab.left, self.negative_slab.right) != NEGATIVE_SLAB:
            raise ValueError("certificate must retain the exact promoted negative slab")
        if any(
            enclosure.horizon.horizon != COMMON_HORIZON
            for enclosure in (
                self.positive_point,
                self.negative_point,
                self.bracket,
                self.negative_slab,
            )
        ):
            raise ValueError("every nested enclosure must use the common promoted horizon")
        if self.positive_point.left != self.positive_point.right:
            raise ValueError("positive point must be a degenerate exact enclosure")
        if self.negative_point.left != self.negative_point.right:
            raise ValueError("negative point must be a degenerate exact enclosure")
        if not self.positive_point.right < self.negative_point.left:
            raise ValueError("oriented points must be strictly ordered")
        if (
            self.bracket.left != self.positive_point.left
            or self.bracket.right != self.negative_point.right
        ):
            raise ValueError("bracket must join the two exact point enclosures")
        if self.positive_point.gamma_lower <= 0 or self.negative_point.gamma_upper >= 0:
            raise ValueError("point enclosures must have opposite strict gamma orientations")
        if (
            min(
                self.bracket.enstrophy_lower,
                self.bracket.stretching_lower,
                self.bracket.signal_lower,
                self.bracket.p2_lower,
            )
            <= 0
        ):
            raise ValueError("point bracket must preserve signal and Gamma denominator signs")
        if (
            min(
                self.negative_slab.enstrophy_lower,
                self.negative_slab.stretching_lower,
                self.negative_slab.signal_lower,
                self.negative_slab.p2_lower,
            )
            <= 0
            or self.negative_slab.gamma_upper >= 0
        ):
            raise ValueError("negative slab must preserve signal, denominator, P2, and H signs")
        return self


@cache
def _horizon_oracle(horizon: Rational) -> HorizonOracle:
    transport_constant, commutator_constant = b51._operator_constants()
    growth_constant = transport_constant**2 / 2 + commutator_constant
    residual = b51._residual_components(horizon)
    theta = growth_constant * horizon
    denominator = 1 - theta
    if denominator <= 0:
        raise ValueError("requested horizon is outside the support-uniform growth window")
    return HorizonOracle(
        horizon=horizon,
        growth_constant=growth_constant,
        theta=theta,
        growth_denominator=denominator,
        residual_polynomial=residual.polynomial,
        residual_transport_cap=residual.transport_cap,
        residual_exponential_tail=residual.exponential_tail,
        residual_coefficient=residual.total,
        center_cap=b51._center_wiener_cap(horizon),
        error_coefficient=residual.total / (7 * denominator),
    )


@cache
def _enclose_slab(
    domain: Interval,
    horizon: Rational = COMMON_HORIZON,
) -> DiagnosticEnclosure:
    if domain[0] < 0 or domain[1] < domain[0] or domain[1] > horizon:
        raise ValueError("slab must be ordered inside its recomputed horizon")
    oracle = _horizon_oracle(horizon)
    transport_constant, commutator_constant = b51._operator_constants()
    center = b51._slab_center(domain)
    errors = b51._diagnostic_errors(
        center,
        b51.DiagnosticErrorInputs(
            upper_time=domain[1],
            error_coefficient=oracle.error_coefficient,
            center_cap=oracle.center_cap,
            transport_constant=transport_constant,
            commutator_constant=commutator_constant,
        ),
    )
    return DiagnosticEnclosure(
        left=domain[0],
        right=domain[1],
        horizon=oracle,
        center=center,
        errors=errors,
        enstrophy_lower=center.enstrophy[0] - domain[1] ** 2 * errors.enstrophy_over_s2,
        enstrophy_upper=center.enstrophy[1] + domain[1] ** 2 * errors.enstrophy_over_s2,
        palinstrophy_lower=center.palinstrophy[0] - domain[1] ** 2 * errors.palinstrophy_over_s2,
        palinstrophy_upper=center.palinstrophy[1] + domain[1] ** 2 * errors.palinstrophy_over_s2,
        stretching_lower=center.stretching_quotient[0] - errors.stretching_over_s2,
        stretching_upper=center.stretching_quotient[1] + errors.stretching_over_s2,
        signal_lower=center.signal_quotient[0] - errors.signal_over_s2,
        signal_upper=center.signal_quotient[1] + errors.signal_over_s2,
        gamma_lower=center.gamma_quotient[0] - errors.gamma_over_s2,
        gamma_upper=center.gamma_quotient[1] + errors.gamma_over_s2,
        p2_lower=center.p2[0] - errors.p2,
        p2_upper=center.p2[1] + errors.p2,
    )


def _point_enclosure(point: Rational) -> DiagnosticEnclosure:
    return _enclose_slab((point, point), COMMON_HORIZON)


@cache
def _sign_reversal_certificate() -> SignReversalCertificate:
    positive = _point_enclosure(POSITIVE_POINT)
    negative = _point_enclosure(NEGATIVE_POINT)
    return SignReversalCertificate(
        positive_point=positive,
        negative_point=negative,
        bracket=_enclose_slab((POSITIVE_POINT, NEGATIVE_POINT)),
        negative_slab=_enclose_slab(NEGATIVE_SLAB),
    )


def test_horizon_oracle_recomputes_every_support_uniform_constant() -> None:
    fresh = _horizon_oracle(COMMON_HORIZON)
    stale = _horizon_oracle(b51.PROMOTED_RESIDENCE)
    assert fresh.horizon == COMMON_HORIZON
    assert fresh.theta == fresh.growth_constant * COMMON_HORIZON
    assert fresh.growth_denominator == 1 - fresh.theta > 0
    assert fresh.residual_coefficient == (
        fresh.residual_polynomial + fresh.residual_exponential_tail
    )
    assert fresh.error_coefficient == (fresh.residual_coefficient / (7 * fresh.growth_denominator))
    assert fresh.residual_coefficient != stale.residual_coefficient
    assert fresh.center_cap != stale.center_cap
    assert fresh.theta != stale.theta
    assert fresh.error_coefficient != stale.error_coefficient

    post_b51 = (POSITIVE_POINT, NEGATIVE_POINT)
    with pytest.raises(ValueError, match="inside its recomputed horizon"):
        _enclose_slab(post_b51, b51.PROMOTED_RESIDENCE)

    stale_payload = fresh.model_dump()
    stale_payload["horizon"] = COMMON_HORIZON + Fraction(1, 10**20)
    with pytest.raises(ValidationError, match="recomputed"):
        HorizonOracle.model_validate(stale_payload)

    substituted_b51 = fresh.model_dump()
    substituted_b51.update(
        residual_polynomial=stale.residual_polynomial,
        residual_transport_cap=stale.residual_transport_cap,
        residual_exponential_tail=stale.residual_exponential_tail,
        residual_coefficient=stale.residual_coefficient,
        center_cap=stale.center_cap,
    )
    with pytest.raises(ValidationError, match=r"recomputed|stale"):
        HorizonOracle.model_validate(substituted_b51)


def test_exact_common_horizon_point_bracket_has_both_strict_orientations() -> None:
    positive = _point_enclosure(POSITIVE_POINT)
    negative = _point_enclosure(NEGATIVE_POINT)
    assert NEGATIVE_POINT - POSITIVE_POINT == BRACKET_WIDTH
    assert positive.gamma_lower > 4 * 10**44
    assert negative.gamma_upper < -(8 * 10**44)
    assert positive.horizon.horizon == negative.horizon.horizon == COMMON_HORIZON


def test_point_bracket_has_strict_t_and_g_and_forces_a_continuous_crossing() -> None:
    certificate = _sign_reversal_certificate()
    positive = certificate.positive_point
    negative = certificate.negative_point
    bracket = certificate.bracket
    assert positive.gamma_lower > 0
    assert negative.gamma_upper < 0
    assert bracket.enstrophy_lower > 0
    assert bracket.palinstrophy_lower > 0
    assert bracket.stretching_lower > 0
    assert bracket.signal_lower > 0
    assert bracket.p2_lower > 0


def test_promoted_negative_slab_has_gamma_below_one_with_positive_signal() -> None:
    enclosure = _sign_reversal_certificate().negative_slab
    assert enclosure.enstrophy_lower > 0
    assert enclosure.palinstrophy_lower > 0
    assert enclosure.stretching_lower > 0
    assert enclosure.signal_lower > 0
    assert enclosure.gamma_upper < -(2 * 10**58)
    assert enclosure.p2_lower > 0


def test_wider_negative_slab_is_an_independent_orientation_check() -> None:
    enclosure = _enclose_slab(WIDE_NEGATIVE_SLAB)
    assert enclosure.stretching_lower > 0
    assert enclosure.signal_lower > 0
    assert enclosure.gamma_upper < 0
    assert enclosure.p2_lower > 0
    assert enclosure.gamma_upper < -(10**59)


def test_enclosure_rejects_missing_upper_or_lower_gamma_error() -> None:
    enclosure = _enclose_slab(NEGATIVE_SLAB)
    missing_upper = enclosure.model_dump()
    missing_upper["gamma_upper"] = enclosure.center.gamma_quotient[1]
    with pytest.raises(ValidationError, match="full error radius"):
        DiagnosticEnclosure.model_validate(missing_upper)
    missing_lower = enclosure.model_dump()
    missing_lower["gamma_lower"] = enclosure.center.gamma_quotient[0]
    with pytest.raises(ValidationError, match="full error radius"):
        DiagnosticEnclosure.model_validate(missing_lower)


def test_every_signal_and_gamma_product_cross_term_is_still_mandatory() -> None:
    errors = _enclose_slab(NEGATIVE_SLAB).errors
    for total_name, terms in (
        ("signal_over_s2", errors.signal_terms),
        ("gamma_over_s2", errors.gamma_terms),
    ):
        total = errors.signal_over_s2 if total_name == "signal_over_s2" else errors.gamma_over_s2
        for term in terms:
            mutated = errors.model_dump()
            mutated[total_name] = total - term
            with pytest.raises(ValidationError, match="retain"):
                b51.DiagnosticErrors.model_validate(mutated)


def test_odd_even_exponential_orientation_is_preserved() -> None:
    domain = WIDE_NEGATIVE_SLAB

    def partial(rate: int, value: Rational, degree: int) -> Rational:
        return sum(
            (Fraction((-rate * value) ** index, factorial(index)) for index in range(degree + 1)),
            start=Fraction(),
        )

    enclosure = b51._exponential_negative_interval(20, domain)
    assert enclosure == (
        partial(20, domain[1], 13),
        partial(20, domain[0], 12),
    )
    wrong_even_lower = partial(20, domain[1], 12)
    assert enclosure[0] < wrong_even_lower <= enclosure[1]


def test_models_reject_reversed_slabs_and_stale_horizon_payloads() -> None:
    with pytest.raises(ValueError, match="ordered"):
        _enclose_slab((NEGATIVE_SLAB[1], NEGATIVE_SLAB[0]))
    enclosure = _enclose_slab(NEGATIVE_SLAB)
    stale = enclosure.model_dump()
    stale["right"] = COMMON_HORIZON + Fraction(1, 10**20)
    with pytest.raises(ValidationError, match="inside"):
        DiagnosticEnclosure.model_validate(stale)

    stale_errors = enclosure.model_dump()
    stale_errors["errors"] = _point_enclosure(NEGATIVE_POINT).errors.model_dump()
    with pytest.raises(ValidationError, match="recomputed"):
        DiagnosticEnclosure.model_validate(stale_errors)

    certificate = _sign_reversal_certificate()
    forged_orientation = certificate.model_dump()
    forged_orientation["negative_point"] = certificate.positive_point.model_dump()
    with pytest.raises(ValidationError, match=r"promoted|ordered|opposite"):
        SignReversalCertificate.model_validate(forged_orientation)

    shifted_slab = certificate.model_dump()
    shifted_slab["negative_slab"] = _enclose_slab(WIDE_NEGATIVE_SLAB).model_dump()
    with pytest.raises(ValidationError, match="promoted negative slab"):
        SignReversalCertificate.model_validate(shifted_slab)


def test_proof_states_exact_continuity_and_truth_boundaries() -> None:
    proof = PROOF_PATH.read_text()
    required = (
        "at least one zero",
        "no uniqueness or first-root claim",
        "B_q=G/X>0",
        "Gamma<1",
        "Gamma passes from >1 to <1",
        "exp(theta)<=1/(1-theta)",
        "no tighter bracket claim",
        "does not solve the Clay problem",
    )
    for phrase in required:
        assert phrase in proof
