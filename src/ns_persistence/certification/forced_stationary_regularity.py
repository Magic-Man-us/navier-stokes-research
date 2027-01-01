from __future__ import annotations

import math
from fractions import Fraction
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.types import FourierMode

SignedInteger = Annotated[int, Strict()]
PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
NonnegativeInteger = Annotated[int, Strict(), Field(ge=0)]
CoordinateComponent = Annotated[int, Strict(), Field(ge=0, le=3)]
DualSpace = Literal["E*", "X*"]
ExactScalar = Fraction
ExactMultipliers = tuple[Fraction, ...]


class StrictCertificateModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)


class ExactRational(StrictCertificateModel):
    numerator: SignedInteger
    denominator: PositiveInteger

    @model_validator(mode="after")
    def is_canonical(self) -> Self:
        if math.gcd(abs(self.numerator), self.denominator) != 1:
            raise ValueError("exact rational must be reduced")
        if self.numerator == 0 and self.denominator != 1:
            raise ValueError("zero must use denominator one")
        return self

    @classmethod
    def from_fraction(cls, value: Fraction) -> Self:
        return cls(numerator=value.numerator, denominator=value.denominator)

    def as_fraction(self) -> Fraction:
        return Fraction(self.numerator, self.denominator)


def wave_number_squared(mode: FourierMode) -> ExactScalar:
    return Fraction(sum(component * component for component in mode), 1)


def raw_e_norm_squared(mode: FourierMode) -> ExactScalar:
    return 2 * wave_number_squared(mode)


def raw_x_norm_squared(mode: FourierMode) -> ExactScalar:
    squared = wave_number_squared(mode)
    return 2 * squared * squared


def x_coordinate_x_star_norm_squared(mode: FourierMode) -> ExactScalar:
    if wave_number_squared(mode) == 0:
        raise ValueError("mean-zero coordinates require a nonzero Fourier mode")
    return Fraction(1, 1)


def x_coordinate_e_star_norm_squared(mode: FourierMode) -> ExactScalar:
    squared = wave_number_squared(mode)
    if squared == 0:
        raise ValueError("mean-zero coordinates require a nonzero Fourier mode")
    return squared


class CoordinateCertificate(StrictCertificateModel):
    coordinate_index: NonnegativeInteger
    mode: FourierMode
    component: CoordinateComponent
    wave_number_squared: ExactRational
    raw_e_norm_squared: ExactRational
    raw_x_norm_squared: ExactRational
    x_star_norm_squared: ExactRational
    e_star_norm_squared: ExactRational

    @model_validator(mode="after")
    def norms_follow_from_the_mode(self) -> Self:
        if self.wave_number_squared.as_fraction() != wave_number_squared(self.mode):
            raise ValueError("wave-number square does not match the mode")
        if self.raw_e_norm_squared.as_fraction() != raw_e_norm_squared(self.mode):
            raise ValueError("raw E norm does not match the Hermitian mode pair")
        if self.raw_x_norm_squared.as_fraction() != raw_x_norm_squared(self.mode):
            raise ValueError("raw X norm does not match the Hermitian mode pair")
        if self.x_star_norm_squared.as_fraction() != x_coordinate_x_star_norm_squared(self.mode):
            raise ValueError("X* coordinate norm does not match the X-normalized row")
        if self.e_star_norm_squared.as_fraction() != x_coordinate_e_star_norm_squared(self.mode):
            raise ValueError("E* coordinate norm does not match the Fourier weight")
        return self


def coordinate_certificate(
    coordinate_index: NonnegativeInteger,
    mode: FourierMode,
    component: CoordinateComponent,
) -> CoordinateCertificate:
    return CoordinateCertificate(
        coordinate_index=coordinate_index,
        mode=mode,
        component=component,
        wave_number_squared=ExactRational.from_fraction(wave_number_squared(mode)),
        raw_e_norm_squared=ExactRational.from_fraction(raw_e_norm_squared(mode)),
        raw_x_norm_squared=ExactRational.from_fraction(raw_x_norm_squared(mode)),
        x_star_norm_squared=ExactRational.from_fraction(x_coordinate_x_star_norm_squared(mode)),
        e_star_norm_squared=ExactRational.from_fraction(x_coordinate_e_star_norm_squared(mode)),
    )


def combined_coordinate_dual_norm_squared(
    rows: tuple[CoordinateCertificate, ...],
    multipliers: ExactMultipliers,
    dual_space: DualSpace,
) -> ExactScalar:
    if len(rows) != len(multipliers):
        raise ValueError("one multiplier is required for each coordinate row")
    weights = (
        (row.e_star_norm_squared.as_fraction() for row in rows)
        if dual_space == "E*"
        else (row.x_star_norm_squared.as_fraction() for row in rows)
    )
    return sum(
        (
            weight * multiplier * multiplier
            for weight, multiplier in zip(weights, multipliers, strict=True)
        ),
        start=Fraction(0, 1),
    )


class SpaceCertificate(StrictCertificateModel):
    torus_side: Literal["2*pi"]
    fundamental_wave_number: ExactRational
    field_class: Literal["real_mean_zero_divergence_free"]
    e_space: Literal["dot_H1"]
    x_space: Literal["dot_H2"]
    e_inner_product: Literal["<curl f,curl g>_L2"]
    x_norm_squared: Literal["(h,Lambda h)_E"]
    lambda_operator: Literal["-Delta"]
    test_space: Literal["smooth_mean_zero_divergence_free_trigonometric_polynomials"]
    test_space_dense_in_e: Literal[True]
    x_continuously_embeds_in_e: Literal[True]

    @model_validator(mode="after")
    def side_and_fundamental_wave_number_agree(self) -> Self:
        if self.fundamental_wave_number.as_fraction() != Fraction(1, 1):
            raise ValueError("the side-2*pi torus must have fundamental wave number one")
        return self


class VariationCertificate(StrictCertificateModel):
    stretching_log_factor: ExactRational
    enstrophy_log_factor: ExactRational
    dissipation_log_factor: ExactRational
    dissipation_first_variation_factor: ExactRational
    highest_order_log_factor: ExactRational
    isolated_highest_order_prefactor: ExactRational
    cs_mixed_factor: ExactRational
    cs_square_factor: ExactRational
    cs_formula: Literal["2||curl w||_L4||grad w||_L4+||curl w||_L4^2"]
    holder_pairings: Literal["L2-L4-L4,L4-L4-L2"]
    h2_suffices_for_cs: Literal[True]

    @model_validator(mode="after")
    def factors_are_exact(self) -> Self:
        expected = (
            Fraction(4, 1),
            Fraction(-3, 1),
            Fraction(-3, 1),
            Fraction(2, 1),
            Fraction(-6, 1),
            Fraction(1, 6),
            Fraction(2, 1),
            Fraction(1, 1),
        )
        observed = (
            self.stretching_log_factor.as_fraction(),
            self.enstrophy_log_factor.as_fraction(),
            self.dissipation_log_factor.as_fraction(),
            self.dissipation_first_variation_factor.as_fraction(),
            self.highest_order_log_factor.as_fraction(),
            self.isolated_highest_order_prefactor.as_fraction(),
            self.cs_mixed_factor.as_fraction(),
            self.cs_square_factor.as_fraction(),
        )
        if observed != expected:
            raise ValueError("variation factors do not match log Theta")
        return self


class BootstrapCertificate(StrictCertificateModel):
    premises: Literal[
        "w_in_H2,e_positive,D_positive,S_nonzero,DlogTheta_equals_ell_in_Xstar,ell_in_Estar"
    ]
    isolated_functional: Literal["h->(h,Lambda w)_E"]
    e_dual_bound: Literal["D/6*(4*C_S/abs(S)+3*sqrt(2*e)/e+||ell||_E*)"]
    riesz_representative: Literal["q=Lambda w in E"]
    fourier_identity: Literal["V*sum_nonzero_k |k|^6|w_k|^2=||Lambda w||_E^2"]
    homogeneous_conclusion: Literal["w_in_dot_H3"]
    mean_zero_conclusion: Literal["w_in_H3"]
    h3_conclusion_proved: Literal[True]
    h3_used_as_premise: Literal[False]


class MultiplierCertificate(StrictCertificateModel):
    forcing: Literal["ell=B_prime_lambda"]
    fixed_rows_are_x_star_orthonormal: Literal[True]
    fixed_rows_are_unit_modes: Literal[True]
    b_prime_lambda_x_star_norm: Literal["|lambda|_2"]
    b_prime_lambda_e_star_norm: Literal["|lambda|_2"]
    lambda_bound: Literal["4*C_S/abs(S)+3*sqrt(2*e)/e+6/sqrt(D)"]
    combined_bootstrap_bound: Literal["D/6*(8*C_S/abs(S)+6*sqrt(2*e)/e+6/sqrt(D))"]
    uses_only_h2_data: Literal[True]
    ward_identity_used_in_lambda_bound: Literal[False]
    translation_tangent_used_before_bootstrap: Literal[False]


class TruthBoundary(StrictCertificateModel):
    analytic_forced_bootstrap_closed: Literal[True]
    constrained_root_certified: Literal[False]
    full_stationary_point_certified: Literal[False]
    ward_matrix_invertibility_certified: Literal[False]
    local_maximum_certified: Literal[False]
    sharp_constant_certified: Literal[False]
    trajectory_theorem_proved: Literal[False]
    navier_stokes_regularity_proved: Literal[False]
    clay_problem_solved: Literal[False]
    verdict: Literal["ANALYTIC_BOOTSTRAP_ONLY"]


class ForcedRegularityCertificate(StrictCertificateModel):
    schema_version: Literal["b169-forced-stationary-regularity-v1"]
    scope: Literal["exact_analytic_forced_bootstrap_no_numerical_root"]
    spaces: SpaceCertificate
    variations: VariationCertificate
    bootstrap: BootstrapCertificate
    fixed_coordinates: tuple[
        CoordinateCertificate,
        CoordinateCertificate,
        CoordinateCertificate,
        CoordinateCertificate,
    ]
    nonunit_coordinate_audit: CoordinateCertificate
    multiplier: MultiplierCertificate
    truth_boundary: TruthBoundary

    @model_validator(mode="after")
    def fixed_rows_and_nonunit_audit_are_exact(self) -> Self:
        expected_fixed = (
            (0, (0, 0, 1), 0),
            (90, (0, 1, 0), 2),
            (1745, (1, 0, 0), 1),
            (1744, (1, 0, 0), 0),
        )
        observed_fixed = tuple(
            (row.coordinate_index, row.mode, row.component) for row in self.fixed_coordinates
        )
        if observed_fixed != expected_fixed:
            raise ValueError("fixed coordinate rows do not match the B168 slice")
        expected_nonunit = (1836, (1, 1, 0), 0)
        observed_nonunit = (
            self.nonunit_coordinate_audit.coordinate_index,
            self.nonunit_coordinate_audit.mode,
            self.nonunit_coordinate_audit.component,
        )
        if observed_nonunit != expected_nonunit:
            raise ValueError("non-unit audit provenance does not match rho12 ordering")
        if self.nonunit_coordinate_audit.e_star_norm_squared.as_fraction() != Fraction(2, 1):
            raise ValueError("non-unit E* norm must retain its Fourier weight")
        unit_multipliers = tuple(Fraction(1, 1) for _ in self.fixed_coordinates)
        if combined_coordinate_dual_norm_squared(
            self.fixed_coordinates,
            unit_multipliers,
            "E*",
        ) != Fraction(4, 1):
            raise ValueError("fixed coordinate E* rows are not orthonormal")
        return self


def build_forced_regularity_certificate() -> ForcedRegularityCertificate:
    one = ExactRational.from_fraction(Fraction(1, 1))
    return ForcedRegularityCertificate(
        schema_version="b169-forced-stationary-regularity-v1",
        scope="exact_analytic_forced_bootstrap_no_numerical_root",
        spaces=SpaceCertificate(
            torus_side="2*pi",
            fundamental_wave_number=one,
            field_class="real_mean_zero_divergence_free",
            e_space="dot_H1",
            x_space="dot_H2",
            e_inner_product="<curl f,curl g>_L2",
            x_norm_squared="(h,Lambda h)_E",
            lambda_operator="-Delta",
            test_space="smooth_mean_zero_divergence_free_trigonometric_polynomials",
            test_space_dense_in_e=True,
            x_continuously_embeds_in_e=True,
        ),
        variations=VariationCertificate(
            stretching_log_factor=ExactRational.from_fraction(Fraction(4, 1)),
            enstrophy_log_factor=ExactRational.from_fraction(Fraction(-3, 1)),
            dissipation_log_factor=ExactRational.from_fraction(Fraction(-3, 1)),
            dissipation_first_variation_factor=ExactRational.from_fraction(Fraction(2, 1)),
            highest_order_log_factor=ExactRational.from_fraction(Fraction(-6, 1)),
            isolated_highest_order_prefactor=ExactRational.from_fraction(Fraction(1, 6)),
            cs_mixed_factor=ExactRational.from_fraction(Fraction(2, 1)),
            cs_square_factor=one,
            cs_formula="2||curl w||_L4||grad w||_L4+||curl w||_L4^2",
            holder_pairings="L2-L4-L4,L4-L4-L2",
            h2_suffices_for_cs=True,
        ),
        bootstrap=BootstrapCertificate(
            premises=(
                "w_in_H2,e_positive,D_positive,S_nonzero,DlogTheta_equals_ell_in_Xstar,ell_in_Estar"
            ),
            isolated_functional="h->(h,Lambda w)_E",
            e_dual_bound="D/6*(4*C_S/abs(S)+3*sqrt(2*e)/e+||ell||_E*)",
            riesz_representative="q=Lambda w in E",
            fourier_identity="V*sum_nonzero_k |k|^6|w_k|^2=||Lambda w||_E^2",
            homogeneous_conclusion="w_in_dot_H3",
            mean_zero_conclusion="w_in_H3",
            h3_conclusion_proved=True,
            h3_used_as_premise=False,
        ),
        fixed_coordinates=(
            coordinate_certificate(0, (0, 0, 1), 0),
            coordinate_certificate(90, (0, 1, 0), 2),
            coordinate_certificate(1745, (1, 0, 0), 1),
            coordinate_certificate(1744, (1, 0, 0), 0),
        ),
        nonunit_coordinate_audit=coordinate_certificate(1836, (1, 1, 0), 0),
        multiplier=MultiplierCertificate(
            forcing="ell=B_prime_lambda",
            fixed_rows_are_x_star_orthonormal=True,
            fixed_rows_are_unit_modes=True,
            b_prime_lambda_x_star_norm="|lambda|_2",
            b_prime_lambda_e_star_norm="|lambda|_2",
            lambda_bound="4*C_S/abs(S)+3*sqrt(2*e)/e+6/sqrt(D)",
            combined_bootstrap_bound=("D/6*(8*C_S/abs(S)+6*sqrt(2*e)/e+6/sqrt(D))"),
            uses_only_h2_data=True,
            ward_identity_used_in_lambda_bound=False,
            translation_tangent_used_before_bootstrap=False,
        ),
        truth_boundary=TruthBoundary(
            analytic_forced_bootstrap_closed=True,
            constrained_root_certified=False,
            full_stationary_point_certified=False,
            ward_matrix_invertibility_certified=False,
            local_maximum_certified=False,
            sharp_constant_certified=False,
            trajectory_theorem_proved=False,
            navier_stokes_regularity_proved=False,
            clay_problem_solved=False,
            verdict="ANALYTIC_BOOTSTRAP_ONLY",
        ),
    )
