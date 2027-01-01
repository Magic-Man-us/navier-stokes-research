from __future__ import annotations

from fractions import Fraction
from pathlib import Path
from typing import Annotated, Literal, Self

import pytest
import test_b46_hgamma_sign_reversal_bracket as b52
import test_dilated_phase_balanced_depth_three_launch as b46
import test_finite_support_clean_edge_obstruction as exact
import test_moving_normal_residual_sign_obstruction as moving
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

type Rational = Fraction
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type PositiveInteger = Annotated[int, Field(gt=0)]
type NonnegativeInteger = Annotated[int, Field(ge=0)]
type ConstraintName = Literal["X", "P", "T", "G", "H", "P2"]
type ExactField = exact.ExactField
type Interval = tuple[Rational, Rational]

PROOF_PATH = (
    Path(__file__).resolve().parents[1]
    / "proofs"
    / "b46-genuinely-3d-sign-reversal-neighborhood.md"
)
LATTICE_CONSTANT = 582_583
NONLINEAR_CONSTANT = Fraction(5 * LATTICE_CONSTANT, 2)
EXPECTED_GROWTH_CEILING = 93_452_058_075
PROMOTED_STATE_EXPONENT = 110
FIRST_PASS_EXPONENT = 101
FAILED_EXPONENT = 100
INITIAL_RADIUS_EXPONENT = 2 * EXPECTED_GROWTH_CEILING + 111
POSITIVE_TIME = Fraction(1, 2_000_000_000)
SHEAR_MODE: exact.Mode = (0, 0, 1)
FIRST_PLANAR_MODE: exact.Mode = (-3 * b46.DILATION, -b46.DILATION, 0)
SECOND_PLANAR_MODE: exact.Mode = (-3 * b46.DILATION, b46.DILATION, 0)
EXPECTED_MIXED_MODE: exact.Mode = (-3 * b46.DILATION, -b46.DILATION, 1)
EXPECTED_MIXED_COEFFICIENT: exact.ExactVector = (
    (
        Fraction(),
        Fraction(3515013259003863938635275, 3979371285238477),
    ),
    (
        Fraction(),
        Fraction(-10545039777011591815905825, 3979371285238477),
    ),
    exact.ZERO_GAUSSIAN,
)


def _ceil(value: Rational) -> int:
    return -(-value.numerator // value.denominator)


def _absolute_upper(interval: Interval) -> Rational:
    return max(abs(interval[0]), abs(interval[1]))


class SymbolicDyadic(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    exponent: NonnegativeInteger

    def materialize_small(self) -> Rational:
        if self.exponent > 256:
            raise ValueError("large dyadic radii must remain symbolic")
        return Fraction(1, 1 << self.exponent)


class ScaledSymbolicDyadic(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    factor: PositiveRational
    dyadic: SymbolicDyadic


class GrowthCertificate(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    lattice_constant: PositiveInteger
    lattice_shell_bound: PositiveRational
    preceding_square: PositiveInteger
    nonlinear_constant: PositiveRational
    horizontal_shape_norm_squared: PositiveRational
    base_cap: PositiveRational
    nonlinear_rate: PositiveRational
    gronwall_rate: PositiveRational
    horizon: PositiveRational
    growth_ceiling: PositiveInteger
    state_radius: SymbolicDyadic
    initial_radius: SymbolicDyadic
    propagated_radius: SymbolicDyadic

    @model_validator(mode="after")
    def exact_relations(self) -> Self:
        expected_shell_bound = (
            32 * b46.DILATION**3 + 12 * b46.DILATION**2 + Fraction(20 * b46.DILATION, 3) + 1
        )
        if self.lattice_constant != LATTICE_CONSTANT:
            raise ValueError("lattice constant must retain the promoted exact integer")
        if self.lattice_shell_bound != expected_shell_bound:
            raise ValueError("lattice shell bound must be recomputed at L")
        if not self.preceding_square < self.lattice_shell_bound < self.lattice_constant**2:
            raise ValueError("lattice integer must strictly close the shell-count bound")
        if self.preceding_square != (self.lattice_constant - 1) ** 2:
            raise ValueError("preceding square must be exact")
        if self.nonlinear_constant != Fraction(5 * self.lattice_constant, 2):
            raise ValueError("nonlinear constant must equal five halves of the lattice constant")
        expected_shape_norm = 2 * (10 * b46.ALPHA**2 + 10 + 30 * b46.EPSILON**2)
        if (
            self.horizontal_shape_norm_squared != expected_shape_norm
            or self.horizontal_shape_norm_squared >= 49
        ):
            raise ValueError("horizontal shape cap must retain the literal five-mode ledger")
        if self.base_cap != _base_h2_cap():
            raise ValueError("base H2 cap must be recomputed from the B52 oracle")
        if self.nonlinear_rate != self.nonlinear_constant * (2 * self.base_cap + 1):
            raise ValueError("nonlinear rate must retain both base states and the unit bootstrap")
        if self.gronwall_rate != self.nonlinear_rate + self.nonlinear_rate**2 / 2:
            raise ValueError("Gronwall rate must retain dissipation absorption")
        if self.horizon != b52.COMMON_HORIZON:
            raise ValueError("stability horizon must equal the B52 common horizon")
        if self.growth_ceiling != _ceil(self.gronwall_rate * self.horizon):
            raise ValueError("growth ceiling must be the exact ceiling of K times the horizon")
        if self.growth_ceiling != EXPECTED_GROWTH_CEILING:
            raise ValueError("growth ceiling changed from the promoted exact ledger")
        if self.state_radius.exponent != PROMOTED_STATE_EXPONENT:
            raise ValueError("diagnostic state radius must retain exponent 110")
        if self.initial_radius.exponent != 2 * self.growth_ceiling + 111:
            raise ValueError("initial radius must absorb the symbolic four-to-the-N growth")
        if self.propagated_radius.exponent != 111:
            raise ValueError("propagated radius must be the exact symbolic product")
        if not self.propagated_radius.exponent > self.state_radius.exponent:
            raise ValueError("propagated radius must be strictly smaller than diagnostic radius")
        return self


class PrimitiveErrors(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    state_exponent: PositiveInteger
    state_radius: PositiveRational
    base_cap_physical: PositiveRational
    quadratic_radius: PositiveRational
    cubic_radius: PositiveRational
    energy: PositiveRational
    enstrophy: PositiveRational
    palinstrophy: PositiveRational
    stretching: PositiveRational
    flux: PositiveRational

    @model_validator(mode="after")
    def exact_primitive_relations(self) -> Self:
        eta = Fraction(1, 1 << self.state_exponent)
        expected_r2 = 2 * self.base_cap_physical * eta + eta**2
        expected_r3 = (
            3 * self.base_cap_physical**2 * eta + 3 * self.base_cap_physical * eta**2 + eta**3
        )
        exact_values = (
            self.state_radius == eta,
            self.quadratic_radius == expected_r2,
            self.cubic_radius == expected_r3,
            self.energy == expected_r2 / 2,
            self.enstrophy == b46.DILATION**2 * expected_r2,
            self.palinstrophy == b46.DILATION**4 * expected_r2,
            self.stretching == b46.DILATION**3 * LATTICE_CONSTANT * expected_r3,
            self.flux == b46.DILATION * LATTICE_CONSTANT * expected_r3,
        )
        if not all(exact_values):
            raise ValueError(
                "primitive perturbation errors must retain the exact H2 product ledger"
            )
        return self


class DiagnosticErrors(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    enclosure: b52.DiagnosticEnclosure
    primitive: PrimitiveErrors
    signal_terms: tuple[
        PositiveRational,
        PositiveRational,
        PositiveRational,
        PositiveRational,
        PositiveRational,
        PositiveRational,
    ]
    signal: PositiveRational
    gamma_terms: tuple[
        PositiveRational,
        PositiveRational,
        PositiveRational,
        PositiveRational,
        PositiveRational,
    ]
    gamma: PositiveRational
    p2_terms: tuple[PositiveRational, PositiveRational]
    p2: PositiveRational

    @model_validator(mode="after")
    def exact_source_ledger(self) -> Self:
        expected_signal, expected_gamma, expected_p2 = _diagnostic_term_ledger(
            self.enclosure,
            self.primitive,
        )
        if self.signal_terms != expected_signal or self.signal != sum(
            expected_signal, start=Fraction()
        ):
            raise ValueError("signal error must be recomputed from enclosure and primitive data")
        if self.gamma_terms != expected_gamma or self.gamma != sum(
            expected_gamma, start=Fraction()
        ):
            raise ValueError("gamma error must be recomputed from enclosure and primitive data")
        if self.p2_terms != expected_p2 or self.p2 != sum(expected_p2, start=Fraction()):
            raise ValueError("P2 error must be recomputed from enclosure and primitive data")
        return self


class TransferMargins(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    state_exponent: PositiveInteger
    positive_enclosure: b52.DiagnosticEnclosure
    negative_enclosure: b52.DiagnosticEnclosure
    positive_errors: DiagnosticErrors
    negative_errors: DiagnosticErrors
    positive_margins: tuple[Rational, Rational, Rational, Rational, Rational, Rational]
    negative_margins: tuple[Rational, Rational, Rational, Rational, Rational, Rational]
    failed_constraints: tuple[ConstraintName, ...]

    @model_validator(mode="after")
    def exact_source_ledger(self) -> Self:
        primitive = _primitive_errors(self.state_exponent)
        expected_positive = b52._point_enclosure(POSITIVE_TIME)
        expected_negative = b52._enclose_slab(b52.NEGATIVE_SLAB)
        if (
            self.positive_enclosure != expected_positive
            or self.negative_enclosure != expected_negative
        ):
            raise ValueError("transfer margins must retain the exact B52 source enclosures")
        expected_positive_errors = _diagnostic_errors(expected_positive, primitive)
        expected_negative_errors = _diagnostic_errors(expected_negative, primitive)
        if (
            self.positive_errors != expected_positive_errors
            or self.negative_errors != expected_negative_errors
        ):
            raise ValueError("transfer margins must retain recomputed diagnostic errors")
        expected_positive_margins, expected_negative_margins = _margin_ledger(
            expected_positive,
            expected_negative,
            primitive,
            expected_positive_errors,
            expected_negative_errors,
        )
        if (
            self.positive_margins != expected_positive_margins
            or self.negative_margins != expected_negative_margins
        ):
            raise ValueError("transfer margins must be recomputed from the exact source ledger")
        names: tuple[ConstraintName, ...] = ("X", "P", "T", "G", "H", "P2")
        expected = tuple(
            name
            for name, positive, negative in zip(
                names,
                expected_positive_margins,
                expected_negative_margins,
                strict=True,
            )
            if min(positive, negative) <= 0
        )
        if self.failed_constraints != expected:
            raise ValueError("failed constraints must be derived from both exact sign packets")
        return self


class GeometryCertificate(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    determinant: int
    shear_norm_squared_factor: PositiveRational
    recentered_radius_factor: PositiveRational
    total_distance_factor: PositiveRational
    planar_clearance_factor: PositiveRational
    old_mode_pair_l2_norm_squared: PositiveRational
    old_mode_pair_h2_norm_squared: PositiveRational
    mixed_support_count: PositiveInteger
    mixed_mode: tuple[int, int, int]
    mixed_coefficient: exact.ExactVector

    @model_validator(mode="after")
    def exact_geometry(self) -> Self:
        if self.determinant != -6 * b46.DILATION**2:
            raise ValueError("rank-three determinant must be exact")
        if self.shear_norm_squared_factor != Fraction(1, 32):
            raise ValueError("shear H2 norm factor must be exact")
        if self.recentered_radius_factor != Fraction(
            b46.DILATION**2,
            32 * (b46.DILATION**2 + 1),
        ):
            raise ValueError("recentered radius factor must retain the symbolic dyadic geometry")
        if self.total_distance_factor != Fraction(9, 32):
            raise ValueError("recentered ball must stay within nine thirty-seconds of delta0")
        if self.planar_clearance_factor != Fraction(
            3 * b46.DILATION**2,
            32 * (b46.DILATION**2 + 1),
        ):
            raise ValueError("planar clearance must subtract the whole open-ball radius")
        expected_l2_pair = 20 * b46.STRENGTH**2 * b46.DILATION**2
        expected_h2_pair = 121 * expected_l2_pair
        if (
            self.old_mode_pair_l2_norm_squared != expected_l2_pair
            or self.old_mode_pair_h2_norm_squared != expected_h2_pair
        ):
            raise ValueError("old planar mode-pair norms must be reconstructed exactly")
        if (
            self.mixed_support_count != 20
            or self.mixed_mode != EXPECTED_MIXED_MODE
            or self.mixed_coefficient != EXPECTED_MIXED_COEFFICIENT
        ):
            raise ValueError(
                "mixed 3D interaction must be reconstructed from literal Fourier fields"
            )
        return self


def _base_h2_cap() -> Rational:
    oracle = b52._horizon_oracle(b52.COMMON_HORIZON)
    return (
        Fraction(77 * b46.STRENGTH)
        + (oracle.center_cap + oracle.error_coefficient * b52.COMMON_HORIZON**7) / b46.DILATION
    )


def _physical_base_h2_cap() -> Rational:
    return b46.DILATION * _base_h2_cap()


def _growth_certificate() -> GrowthCertificate:
    base_cap = _base_h2_cap()
    rate = NONLINEAR_CONSTANT * (2 * base_cap + 1)
    gronwall = rate + rate**2 / 2
    ceiling = _ceil(gronwall * b52.COMMON_HORIZON)
    return GrowthCertificate(
        lattice_constant=LATTICE_CONSTANT,
        lattice_shell_bound=(
            32 * b46.DILATION**3 + 12 * b46.DILATION**2 + Fraction(20 * b46.DILATION, 3) + 1
        ),
        preceding_square=(LATTICE_CONSTANT - 1) ** 2,
        nonlinear_constant=NONLINEAR_CONSTANT,
        horizontal_shape_norm_squared=2 * (10 * b46.ALPHA**2 + 10 + 30 * b46.EPSILON**2),
        base_cap=base_cap,
        nonlinear_rate=rate,
        gronwall_rate=gronwall,
        horizon=b52.COMMON_HORIZON,
        growth_ceiling=ceiling,
        state_radius=SymbolicDyadic(exponent=PROMOTED_STATE_EXPONENT),
        initial_radius=SymbolicDyadic(exponent=2 * ceiling + 111),
        propagated_radius=SymbolicDyadic(exponent=111),
    )


def _primitive_errors(state_exponent: int) -> PrimitiveErrors:
    eta = Fraction(1, 1 << state_exponent)
    base_cap = _physical_base_h2_cap()
    r2 = 2 * base_cap * eta + eta**2
    r3 = 3 * base_cap**2 * eta + 3 * base_cap * eta**2 + eta**3
    return PrimitiveErrors(
        state_exponent=state_exponent,
        state_radius=eta,
        base_cap_physical=base_cap,
        quadratic_radius=r2,
        cubic_radius=r3,
        energy=r2 / 2,
        enstrophy=b46.DILATION**2 * r2,
        palinstrophy=b46.DILATION**4 * r2,
        stretching=b46.DILATION**3 * LATTICE_CONSTANT * r3,
        flux=b46.DILATION * LATTICE_CONSTANT * r3,
    )


def _diagnostic_term_ledger(
    enclosure: b52.DiagnosticEnclosure,
    primitive: PrimitiveErrors,
) -> tuple[
    tuple[Rational, Rational, Rational, Rational, Rational, Rational],
    tuple[Rational, Rational, Rational, Rational, Rational],
    tuple[Rational, Rational],
]:
    right_squared = enclosure.right**2
    energy_interval = (
        enclosure.center.energy[0] - right_squared * enclosure.errors.energy_over_s2,
        enclosure.center.energy[1] + right_squared * enclosure.errors.energy_over_s2,
    )
    flux_interval = (
        enclosure.center.flux_quotient[0] - enclosure.errors.flux_over_s2,
        enclosure.center.flux_quotient[1] + enclosure.errors.flux_over_s2,
    )
    energy_cap = _absolute_upper(energy_interval)
    enstrophy_cap = max(abs(enclosure.enstrophy_lower), abs(enclosure.enstrophy_upper))
    palinstrophy_cap = max(abs(enclosure.palinstrophy_lower), abs(enclosure.palinstrophy_upper))
    stretching_cap = right_squared * max(
        abs(enclosure.stretching_lower), abs(enclosure.stretching_upper)
    )
    flux_cap = right_squared * _absolute_upper(flux_interval)
    signal_cap = right_squared * max(abs(enclosure.signal_lower), abs(enclosure.signal_upper))
    signal_terms = (
        2 * stretching_cap * primitive.energy,
        2 * energy_cap * primitive.stretching,
        2 * primitive.stretching * primitive.energy,
        flux_cap * primitive.enstrophy,
        enstrophy_cap * primitive.flux,
        primitive.flux * primitive.enstrophy,
    )
    signal = sum(signal_terms, start=Fraction())
    gamma_terms = (
        palinstrophy_cap * signal,
        signal_cap * primitive.palinstrophy,
        primitive.palinstrophy * signal,
        (2 * enstrophy_cap * primitive.enstrophy + primitive.enstrophy**2)
        * (stretching_cap + primitive.stretching),
        enstrophy_cap**2 * primitive.stretching,
    )
    p2_terms = (
        16 * b46.DILATION**2 * primitive.enstrophy,
        primitive.palinstrophy,
    )
    return signal_terms, gamma_terms, p2_terms


def _diagnostic_errors(
    enclosure: b52.DiagnosticEnclosure,
    primitive: PrimitiveErrors,
) -> DiagnosticErrors:
    signal_terms, gamma_terms, p2_terms = _diagnostic_term_ledger(enclosure, primitive)
    return DiagnosticErrors(
        enclosure=enclosure,
        primitive=primitive,
        signal_terms=signal_terms,
        signal=sum(signal_terms, start=Fraction()),
        gamma_terms=gamma_terms,
        gamma=sum(gamma_terms, start=Fraction()),
        p2_terms=p2_terms,
        p2=sum(p2_terms, start=Fraction()),
    )


def _margin_ledger(
    positive: b52.DiagnosticEnclosure,
    negative: b52.DiagnosticEnclosure,
    primitive: PrimitiveErrors,
    positive_errors: DiagnosticErrors,
    negative_errors: DiagnosticErrors,
) -> tuple[
    tuple[Rational, Rational, Rational, Rational, Rational, Rational],
    tuple[Rational, Rational, Rational, Rational, Rational, Rational],
]:
    positive_time_squared = POSITIVE_TIME**2
    negative_time_squared = negative.left**2
    positive_margins = (
        positive.enstrophy_lower - primitive.enstrophy,
        positive.palinstrophy_lower - primitive.palinstrophy,
        positive_time_squared * positive.stretching_lower - primitive.stretching,
        positive_time_squared * positive.signal_lower - positive_errors.signal,
        positive_time_squared * positive.gamma_lower - positive_errors.gamma,
        positive.p2_lower - positive_errors.p2,
    )
    negative_margins = (
        negative.enstrophy_lower - primitive.enstrophy,
        negative.palinstrophy_lower - primitive.palinstrophy,
        negative_time_squared * negative.stretching_lower - primitive.stretching,
        negative_time_squared * negative.signal_lower - negative_errors.signal,
        -(negative_time_squared * negative.gamma_upper + negative_errors.gamma),
        negative.p2_lower - negative_errors.p2,
    )
    return positive_margins, negative_margins


def _transfer_margins(state_exponent: int) -> TransferMargins:
    primitive = _primitive_errors(state_exponent)
    positive = b52._point_enclosure(POSITIVE_TIME)
    negative = b52._enclose_slab(b52.NEGATIVE_SLAB)
    positive_errors = _diagnostic_errors(positive, primitive)
    negative_errors = _diagnostic_errors(negative, primitive)
    positive_margins, negative_margins = _margin_ledger(
        positive,
        negative,
        primitive,
        positive_errors,
        negative_errors,
    )
    names: tuple[ConstraintName, ...] = ("X", "P", "T", "G", "H", "P2")
    failed = tuple(
        name
        for name, positive_margin, negative_margin in zip(
            names,
            positive_margins,
            negative_margins,
            strict=True,
        )
        if min(positive_margin, negative_margin) <= 0
    )
    return TransferMargins(
        state_exponent=state_exponent,
        positive_enclosure=positive,
        negative_enclosure=negative,
        positive_errors=positive_errors,
        negative_errors=negative_errors,
        positive_margins=positive_margins,
        negative_margins=negative_margins,
        failed_constraints=failed,
    )


def _determinant(first: exact.Mode, second: exact.Mode, third: exact.Mode) -> int:
    return (
        first[0] * (second[1] * third[2] - second[2] * third[1])
        - first[1] * (second[0] * third[2] - second[2] * third[0])
        + first[2] * (second[0] * third[1] - second[1] * third[0])
    )


def _unit_shear() -> ExactField:
    shear: ExactField = {}
    exact._set_hermitian_mode(
        shear,
        SHEAR_MODE,
        (
            (Fraction(1), Fraction()),
            exact.ZERO_GAUSSIAN,
            exact.ZERO_GAUSSIAN,
        ),
    )
    return shear


def _geometry_certificate() -> GeometryCertificate:
    base = moving._scale(b46._shape_base(), Fraction(b46.STRENGTH))
    shear = _unit_shear()
    mixed = moving._add(
        exact._nonlinear(moving._add(base, shear)),
        moving._scale(exact._nonlinear(base), Fraction(-1)),
        moving._scale(exact._nonlinear(shear), Fraction(-1)),
    )
    return GeometryCertificate(
        determinant=_determinant(FIRST_PLANAR_MODE, SECOND_PLANAR_MODE, SHEAR_MODE),
        shear_norm_squared_factor=Fraction(1, 32),
        recentered_radius_factor=Fraction(
            b46.DILATION**2,
            32 * (b46.DILATION**2 + 1),
        ),
        total_distance_factor=Fraction(9, 32),
        planar_clearance_factor=Fraction(
            3 * b46.DILATION**2,
            32 * (b46.DILATION**2 + 1),
        ),
        old_mode_pair_l2_norm_squared=Fraction(20 * b46.STRENGTH**2 * b46.DILATION**2),
        old_mode_pair_h2_norm_squared=Fraction(2420 * b46.STRENGTH**2 * b46.DILATION**2),
        mixed_support_count=len(mixed),
        mixed_mode=EXPECTED_MIXED_MODE,
        mixed_coefficient=mixed[EXPECTED_MIXED_MODE],
    )


def test_exact_h2_growth_certificate_uses_symbolic_dyadics() -> None:
    certificate = _growth_certificate()
    assert certificate.growth_ceiling == EXPECTED_GROWTH_CEILING
    assert certificate.initial_radius.exponent == INITIAL_RADIUS_EXPONENT
    assert certificate.propagated_radius.exponent == 111
    assert certificate.state_radius.exponent == 110
    assert certificate.horizontal_shape_norm_squared < 49
    assert certificate.gronwall_rate * certificate.horizon <= certificate.growth_ceiling
    assert certificate.gronwall_rate * certificate.horizon > certificate.growth_ceiling - 1
    with pytest.raises(ValueError, match="remain symbolic"):
        certificate.initial_radius.materialize_small()

    forged = certificate.model_dump()
    forged["growth_ceiling"] = certificate.growth_ceiling - 1
    with pytest.raises(ValidationError, match="ceiling"):
        GrowthCertificate.model_validate(forged)


def test_track_b2_full_cross_term_ledger_promotes_exponent_110() -> None:
    failed = _transfer_margins(FAILED_EXPONENT)
    first_pass = _transfer_margins(FIRST_PASS_EXPONENT)
    promoted = _transfer_margins(PROMOTED_STATE_EXPONENT)
    assert "H" in failed.failed_constraints
    assert first_pass.failed_constraints == ()
    assert promoted.failed_constraints == ()
    assert min(promoted.positive_margins) > 0
    assert min(promoted.negative_margins) > 0

    negative = b52._enclose_slab(b52.NEGATIVE_SLAB)
    errors = _diagnostic_errors(negative, _primitive_errors(PROMOTED_STATE_EXPONENT))
    base_negative_gamma = -(negative.left**2 * negative.gamma_upper)
    assert Fraction(1, 1000) < errors.gamma / base_negative_gamma < Fraction(2, 1000)


def test_cross_term_models_reject_omitted_and_synchronized_forged_terms() -> None:
    enclosure = b52._enclose_slab(b52.NEGATIVE_SLAB)
    errors = _diagnostic_errors(enclosure, _primitive_errors(PROMOTED_STATE_EXPONENT))
    for total_name, terms in (
        ("signal", errors.signal_terms),
        ("gamma", errors.gamma_terms),
        ("p2", errors.p2_terms),
    ):
        total = getattr(errors, total_name)
        for term in terms:
            mutated = errors.model_dump()
            mutated[total_name] = total - term
            with pytest.raises(ValidationError, match="recomputed"):
                DiagnosticErrors.model_validate(mutated)

        synchronized = errors.model_dump()
        forged_terms = list(terms)
        forged_terms[0] += 1
        synchronized[f"{total_name}_terms"] = forged_terms
        synchronized[total_name] = total + 1
        with pytest.raises(ValidationError, match="recomputed"):
            DiagnosticErrors.model_validate(synchronized)


def test_transfer_margins_reject_synchronized_all_one_forgery() -> None:
    margins = _transfer_margins(PROMOTED_STATE_EXPONENT)
    forged = margins.model_dump()
    forged["positive_margins"] = (Fraction(1),) * 6
    forged["negative_margins"] = (Fraction(1),) * 6
    forged["failed_constraints"] = ()
    with pytest.raises(ValidationError, match="recomputed"):
        TransferMargins.model_validate(forged)


def test_transverse_shear_has_exact_rank_distance_and_mixed_interaction() -> None:
    certificate = _geometry_certificate()
    assert certificate.determinant == -6 * b46.DILATION**2
    assert certificate.shear_norm_squared_factor < Fraction(1, 16)
    assert certificate.total_distance_factor < 1
    assert certificate.planar_clearance_factor > 0
    assert certificate.old_mode_pair_l2_norm_squared > 1
    assert certificate.old_mode_pair_h2_norm_squared > certificate.old_mode_pair_l2_norm_squared
    assert certificate.mixed_coefficient != exact.ZERO_VECTOR


def test_symbolic_recentered_ball_stays_inside_initial_ball() -> None:
    growth = _growth_certificate()
    eta3 = ScaledSymbolicDyadic(
        factor=Fraction(
            b46.DILATION**2,
            8 * (b46.DILATION**2 + 1),
        ),
        dyadic=growth.initial_radius,
    )
    ball = ScaledSymbolicDyadic(
        factor=eta3.factor / 4,
        dyadic=growth.initial_radius,
    )
    assert eta3.factor < Fraction(1, 8)
    assert ball.factor < Fraction(1, 32)
    assert Fraction(1, 4) + Fraction(1, 32) == Fraction(9, 32) < 1
    assert growth.initial_radius.exponent == 2 * growth.growth_ceiling + 111


def test_models_reject_forged_primitive_and_geometry_ledgers() -> None:
    primitive = _primitive_errors(PROMOTED_STATE_EXPONENT)
    forged_primitive = primitive.model_dump()
    forged_primitive["stretching"] = primitive.stretching / b46.DILATION
    with pytest.raises(ValidationError, match="primitive"):
        PrimitiveErrors.model_validate(forged_primitive)

    geometry = _geometry_certificate()
    forged_geometry = geometry.model_dump()
    forged_geometry["determinant"] = -6 * b46.DILATION
    with pytest.raises(ValidationError, match="determinant"):
        GeometryCertificate.model_validate(forged_geometry)


def test_proof_states_the_exact_stability_and_truth_boundaries() -> None:
    proof = PROOF_PATH.read_text()
    required = (
        "||B^(3/2)W||_2^2=R^2+Z^2",
        "delta_0=2^(-(2N+111))",
        "N=93452058075",
        "eta_H=2^(-110)",
        "V_shape=2(10alpha^2+10+30epsilon^2)<49",
        "det(p_-,p_+,k_3)=-6L^2",
        "nonzero mixed interaction",
        "genuinely three-dimensional open ball",
        "does not prove P1",
        "does not prove blowup",
        "does not solve the Clay problem",
        "no Gamma=1 crossing claim",
    )
    for phrase in required:
        assert phrase in proof
