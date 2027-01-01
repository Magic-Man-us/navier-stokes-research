from __future__ import annotations

import argparse
import hashlib
from fractions import Fraction
from math import gcd
from pathlib import Path
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.certification.stationary_center_bridge import (
    CUBIC_CONSTANT,
    DISSIPATION_GATE,
    ENSTROPHY_GATE,
    STRETCHING_GATE,
)
from ns_persistence.certification.stationary_shape_root import (
    B175StationaryShapeRootCertificate,
)
from ns_persistence.certification.stationary_tail_multiplier import (
    add,
    multiply,
    scale_interval,
    sqrt_interval,
)

type RationalInterval = tuple[Fraction, Fraction]
type ExtendedD3Intervals = tuple[
    RationalInterval,
    RationalInterval,
    RationalInterval,
    RationalInterval,
]
type DependencyRole = Literal[
    "b175_python_source",
    "b175_proof",
    "b175_certificate",
    "b175_summary",
    "extended_d3_center_source",
    "extended_d3_interval_source",
]

SignedInteger = Annotated[int, Strict(), Field(description="Exact signed integer")]
PositiveInteger = Annotated[
    int,
    Strict(),
    Field(gt=0, description="Exact strictly positive integer"),
]
Sha256Digest = Annotated[
    str,
    Strict(),
    Field(
        min_length=64,
        max_length=64,
        pattern=r"^[0-9a-f]{64}$",
        description="Lowercase SHA-256 digest",
    ),
]
ArtifactPath = Annotated[
    str,
    Strict(),
    Field(min_length=1, max_length=512, description="Repository-relative artifact path"),
]

SEALED_B175_COMMIT: Literal["657983bcaf029b6f60d7ec0c91be2832775b5388"] = (
    "657983bcaf029b6f60d7ec0c91be2832775b5388"
)
SEALED_B175_TAG: Literal["breakthrough-175-stationary-shape-root"] = (
    "breakthrough-175-stationary-shape-root"
)
ORIGINAL_RADIUS = Fraction(1917, 1_000_000_000_000)
SLICE_RADIUS = Fraction(1, 1_000_000_000_000)
EXTENDED_RADIUS = Fraction(959, 500_000_000_000)
K3_TARGET: Literal[2439000] = 2_439_000
ROOT_COERCIVITY = Fraction(20_830_183, 250_000_000)
UNIFORM_SLICE_COERCIVITY = Fraction(83_318_293, 1_000_000_000)
UNIFORM_SLICE_FLOOR = Fraction(1, 13)
QUADRATIC_DROP = Fraction(1, 26)
WARD_SIGMA_GAP = Fraction(999_999_994_249, 2_000_000_000_000)

EXPECTED_DEPENDENCIES: tuple[tuple[DependencyRole, str, str], ...] = (
    (
        "b175_python_source",
        "src/ns_persistence/certification/stationary_shape_root.py",
        "db9c90de462679ae5303eab88db86f9253195eb00420ac7616f1f29eb019da30",
    ),
    (
        "b175_proof",
        "proofs/b175-exact-stationary-shape-root.md",
        "4f72c75c0669def53741ee7a3f2b1517962e1e667a2658c53e914ca988675953",
    ),
    (
        "b175_certificate",
        ("research/runs/b175-exact-stationary-shape-root/b175-exact-stationary-shape-root.json"),
        "03ed25ef00ad8c0a8c6e9c9aca96808e1849cb4b2dc2026d259fb4735f69b1f7",
    ),
    (
        "b175_summary",
        "research/runs/b175-exact-stationary-shape-root/b175-summary.json",
        "a184e1334c87de67daad676e3006208ae9b7aff84b9ca5b3a0c09fa9f104e4f9",
    ),
    (
        "extended_d3_center_source",
        "src/ns_persistence/certification/stationary_center_bridge.py",
        "dbfd19a0c9a043609e7d22e3f90d8f2ab130163ed7f439b0409723024738e6b6",
    ),
    (
        "extended_d3_interval_source",
        "src/ns_persistence/certification/stationary_tail_multiplier.py",
        "0833f4e9b003c93369a7a77333eff6dd7b44852a0e5a2ba0d6017ffb1063c815",
    ),
)

PROMOTED_ARTIFACT_PATHS = (
    "src/ns_persistence/certification/stationary_quotient_local_maximum.py",
    "proofs/b176-quotient-local-maximum.md",
    "research/runs/b176-quotient-local-maximum/README.md",
    ("research/runs/b176-quotient-local-maximum/b176-quotient-local-maximum.json"),
)


class StrictCertificateModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        revalidate_instances="always",
    )


class ExactRational(StrictCertificateModel):
    numerator: SignedInteger
    denominator: PositiveInteger

    @model_validator(mode="after")
    def is_reduced(self) -> Self:
        if gcd(abs(self.numerator), self.denominator) != 1:
            raise ValueError("the exact rational is not reduced")
        return self

    @classmethod
    def from_fraction(cls, value: Fraction) -> ExactRational:
        return cls(numerator=value.numerator, denominator=value.denominator)

    def as_fraction(self) -> Fraction:
        return Fraction(self.numerator, self.denominator)


class RationalIntervalEvidence(StrictCertificateModel):
    lower: ExactRational
    upper: ExactRational

    @model_validator(mode="after")
    def is_ordered(self) -> Self:
        if self.lower.as_fraction() > self.upper.as_fraction():
            raise ValueError("the rational interval is reversed")
        return self

    @classmethod
    def from_interval(cls, value: RationalInterval) -> RationalIntervalEvidence:
        return cls(
            lower=ExactRational.from_fraction(value[0]),
            upper=ExactRational.from_fraction(value[1]),
        )

    def as_interval(self) -> RationalInterval:
        return self.lower.as_fraction(), self.upper.as_fraction()


class DependencyArtifact(StrictCertificateModel):
    role: DependencyRole
    path: ArtifactPath
    sha256: Sha256Digest


class SourceLedger(StrictCertificateModel):
    sealed_b175_commit: Literal["657983bcaf029b6f60d7ec0c91be2832775b5388"]
    sealed_b175_tag: Literal["breakthrough-175-stationary-shape-root"]
    dependencies: tuple[DependencyArtifact, ...]
    every_dependency_hash_approved: Literal[True]
    dependencies_revalidated_from_frozen_bytes: Literal[True]

    @model_validator(mode="after")
    def exact_dependency_closure_holds(self) -> Self:
        observed = tuple((row.role, row.path, row.sha256) for row in self.dependencies)
        if observed != EXPECTED_DEPENDENCIES:
            raise ValueError("the sealed B175 dependency closure drifted")
        return self


class B175GateLedger(StrictCertificateModel):
    root_exists: Literal[True]
    full_stationarity: Literal["DlogTheta(w)=0_in_X*"]
    restricted_only_stationarity_used: Literal[False]
    root_coercivity: ExactRational
    fixed_slice_local_coercivity: Literal[True]
    ward_sigma_lower: ExactRational
    ward_matrix_invertible: Literal[True]
    forced_h3_bootstrap: Literal[
        "B169_H2_multiplier_bound_then_forced_H2_to_H3_before_translation_Ward"
    ]
    root_in_h3: Literal[True]
    translation_tangents_in_x: Literal[True]

    @model_validator(mode="after")
    def sealed_gates_are_exact(self) -> Self:
        if self.root_coercivity.as_fraction() != ROOT_COERCIVITY:
            raise ValueError("the B175 root coercivity drifted")
        if self.ward_sigma_lower.as_fraction() != WARD_SIGMA_GAP:
            raise ValueError("the B175 Ward singular-value gap drifted")
        return self


class FiniteObservableSliceLedger(StrictCertificateModel):
    ambient_space: Literal["X=real_mean_zero_divergence_free_dot_H2(T3)"]
    positive_component: Literal["Omega_plus={u_in_X:S(u)>0}"]
    symmetry_group: Literal["G=R_log_amplitude_times_T3_translation"]
    group_action: Literal["(s,y)*u=exp(s)*tau_y*u"]
    full_translation_action_on_h2: Literal["jointly_strongly_continuous"]
    full_translation_action_c1_on_h2: Literal[False]
    derivative_loss: Literal["d/dy_tau_y*u=partial*u_costs_one_Sobolev_derivative"]
    b_map: Literal["B:X->R4=four_fixed_unit_mode_X_coordinate_evaluations"]
    b_is_finite_fourier_observable: Literal[True]
    affine_slice: Literal["Sigma_w={u:B(u)=B(w)}=w+K_with_K=ker(B)"]
    slice_equation: Literal["Psi(u,s,y)=B(exp(s)*tau_y*u)-B(w)"]
    finite_observable_slice_map_analytic: Literal[True]
    analyticity_reason: Literal[
        "each_B_row_is_a_fixed_mode_sine_cosine_rotation_of_continuous_X_covectors"
    ]
    parameter_derivative: Literal["D_(s,y)Psi(w,0,0)=B*Gamma_raw(w)"]
    parameter_derivative_invertible: Literal[True]
    theorem: Literal["Banach_parameterized_implicit_function_theorem_on_Psi"]
    normalized_representative: Literal["exp(s(u))*tau_(y(u))*u=w+k(u)_with_k(u)_in_K"]
    normalized_representative_continuous_in_h2: Literal[True]
    h3_neighborhood_required: Literal[False]
    h4_neighborhood_required: Literal[False]
    quotient_projection_open: Literal[True]


class TaylorLedger(StrictCertificateModel):
    original_radius: ExactRational
    slice_radius: ExactRational
    extended_radius: ExactRational
    radius_identity: Literal["R_prime=R+rho=959/500000000000"]
    enstrophy_minus: RationalIntervalEvidence
    dissipation_minus: RationalIntervalEvidence
    stretching_minus: RationalIntervalEvidence
    k3: RationalIntervalEvidence
    k3_target: Literal[2439000]
    extended_denominator_floors_positive: Literal[True]
    extended_k3_target_proved: Literal[True]
    root_coercivity: ExactRational
    uniform_slice_coercivity: ExactRational
    uniform_formula: Literal["c_uniform=c_root-K3_target*rho=83318293/1000000000"]
    uniform_floor: ExactRational
    uniform_floor_proved: Literal[True]
    taylor_integral_factor: ExactRational
    quotient_drop: ExactRational
    slice_inequality: Literal["f(w+k)<=f(w)-||k||X^2/26_for_k_in_K_and_||k||X<=1e-12"]

    @model_validator(mode="after")
    def exact_taylor_chain_holds(self) -> Self:
        radii = (
            self.original_radius.as_fraction(),
            self.slice_radius.as_fraction(),
            self.extended_radius.as_fraction(),
        )
        if radii != (ORIGINAL_RADIUS, SLICE_RADIUS, EXTENDED_RADIUS):
            raise ValueError("the B176 Taylor radii drifted")
        if ORIGINAL_RADIUS + SLICE_RADIUS != EXTENDED_RADIUS:
            raise ValueError("the B176 extended-radius identity failed")
        expected_intervals = _extended_d3_intervals()
        observed_intervals = (
            self.enstrophy_minus.as_interval(),
            self.dissipation_minus.as_interval(),
            self.stretching_minus.as_interval(),
            self.k3.as_interval(),
        )
        if observed_intervals != expected_intervals:
            raise ValueError("the B176 directed extended D3 replay drifted")
        if min(interval[0] for interval in observed_intervals[:3]) <= 0:
            raise ValueError("a B176 denominator floor is not positive")
        if not self.k3.upper.as_fraction() < K3_TARGET:
            raise ValueError("the B176 extended K3 target failed")
        if self.root_coercivity.as_fraction() != ROOT_COERCIVITY:
            raise ValueError("the B176 Taylor root coercivity drifted")
        if self.uniform_slice_coercivity.as_fraction() != UNIFORM_SLICE_COERCIVITY:
            raise ValueError("the B176 uniform slice coercivity drifted")
        if ROOT_COERCIVITY - K3_TARGET * SLICE_RADIUS != UNIFORM_SLICE_COERCIVITY:
            raise ValueError("the B176 uniform slice formula failed")
        if self.uniform_floor.as_fraction() != UNIFORM_SLICE_FLOOR:
            raise ValueError("the B176 uniform coercivity floor drifted")
        if not UNIFORM_SLICE_COERCIVITY > UNIFORM_SLICE_FLOOR:
            raise ValueError("the B176 uniform coercivity floor failed")
        if self.taylor_integral_factor.as_fraction() != Fraction(1, 2):
            raise ValueError("the B176 Taylor integral factor drifted")
        if self.quotient_drop.as_fraction() != QUADRATIC_DROP:
            raise ValueError("the B176 quotient drop drifted")
        if not UNIFORM_SLICE_FLOOR / 2 >= QUADRATIC_DROP:
            raise ValueError("the B176 quotient Taylor implication failed")
        return self


class HessianKernelLedger(StrictCertificateModel):
    gauge_tangent: Literal["G_w=span(w,partial_1*w,partial_2*w,partial_3*w)_in_X"]
    regularity_used: Literal["w_in_H3_implies_translation_orbit_is_C1_into_H2_at_w"]
    h4_used: Literal[False]
    critical_orbit: Literal["DlogTheta(g*w)=0_in_X*_for_g_near_identity"]
    differentiated_identity: Literal["D2logTheta(w)[gamma]=0_in_X*_for_gamma_in_G_w"]
    direct_sum: Literal["X=K_direct_sum_G_w_from_invertible_B*Gamma_raw(w)"]
    fixed_slice_negative: Literal[True]
    hessian_kernel: Literal["ker(D2logTheta(w))=G_w"]
    quotient_hessian_strictly_negative: Literal[True]


class QuotientLedger(StrictCertificateModel):
    normalized_slice_strict_maximum: Literal[True]
    invariance: Literal["logTheta_and_Theta_are_invariant_under_positive_amplitude_and_T3"]
    quotient_neighborhood: Literal["pi(U)_is_open_because_the_quotient_projection_is_open"]
    equality_case: Literal["f(u)=f(w)_locally_iff_u_in_G_orbit_of_w"]
    log_theta_quotient_local_strict_maximum: Literal[True]
    theta_quotient_local_strict_maximum: Literal[True]


class TruthBoundary(StrictCertificateModel):
    exact_stationary_shape_exists: Literal[True]
    quotient_local_strict_maximum_certified: Literal[True]
    hessian_kernel_is_exact_gauge_tangent: Literal[True]
    global_maximality_certified: Literal[False]
    sharp_constant_certified: Literal[False]
    navier_stokes_stationary_solution_certified: Literal[False]
    navier_stokes_trajectory_theorem_proved: Literal[False]
    nse_regularity_proved: Literal[False]
    clay_problem_solved: Literal[False]
    verdict: Literal["EXACT_QUOTIENT_LOCAL_STRICT_MAXIMUM_ONLY"]


class MathematicalPayload(StrictCertificateModel):
    source: SourceLedger
    b175_gates: B175GateLedger
    slice: FiniteObservableSliceLedger
    taylor: TaylorLedger
    hessian_kernel: HessianKernelLedger
    quotient: QuotientLedger
    truth: TruthBoundary


class B176QuotientLocalMaximumCertificate(StrictCertificateModel):
    schema_version: Literal["b176-quotient-local-maximum-v1"]
    source: SourceLedger
    b175_gates: B175GateLedger
    slice: FiniteObservableSliceLedger
    taylor: TaylorLedger
    hessian_kernel: HessianKernelLedger
    quotient: QuotientLedger
    truth: TruthBoundary
    mathematical_sha256: Sha256Digest

    @model_validator(mode="after")
    def exact_mathematical_digest_holds(self) -> Self:
        payload = MathematicalPayload(
            source=self.source,
            b175_gates=self.b175_gates,
            slice=self.slice,
            taylor=self.taylor,
            hessian_kernel=self.hessian_kernel,
            quotient=self.quotient,
            truth=self.truth,
        )
        if self.mathematical_sha256 != _mathematical_digest(payload):
            raise ValueError("the B176 mathematical digest drifted")
        if not self.b175_gates.root_in_h3 or self.slice.full_translation_action_c1_on_h2:
            raise ValueError("the B176 regularity boundary drifted")
        return self


class EvidenceArtifact(StrictCertificateModel):
    path: ArtifactPath
    sha256: Sha256Digest


class B176EvidenceSummary(StrictCertificateModel):
    schema_version: Literal["b176-quotient-local-maximum-summary-v1"]
    scope: Literal["quotient_local_strict_maximum_only"]
    artifacts: tuple[EvidenceArtifact, ...]
    mathematical_sha256: Sha256Digest
    truth_boundary: TruthBoundary

    @model_validator(mode="after")
    def exact_artifact_set_holds(self) -> Self:
        if tuple(row.path for row in self.artifacts) != PROMOTED_ARTIFACT_PATHS:
            raise ValueError("the promoted B176 artifact set drifted")
        return self


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _square(value: RationalInterval) -> RationalInterval:
    return multiply(value, value)


def _cube(value: RationalInterval) -> RationalInterval:
    return multiply(_square(value), value)


def _subtract(left: RationalInterval, right: RationalInterval) -> RationalInterval:
    return add(left, scale_interval(right, Fraction(-1)))


def _divide(numerator: RationalInterval, denominator: RationalInterval) -> RationalInterval:
    if denominator[0] <= 0:
        raise ValueError("interval division requires a positive denominator")
    return multiply(numerator, (1 / denominator[1], 1 / denominator[0]))


def _extended_d3_intervals() -> ExtendedD3Intervals:
    radius = (Fraction(0), EXTENDED_RADIUS)
    x_zero = sqrt_interval(DISSIPATION_GATE)
    e_zero = sqrt_interval(scale_interval(ENSTROPHY_GATE, Fraction(2)))
    x_plus = add(x_zero, radius)
    e_plus = add(e_zero, radius)
    e_minus = add(
        add(
            ENSTROPHY_GATE,
            scale_interval(multiply(e_zero, radius), Fraction(-1)),
        ),
        scale_interval(_square(radius), Fraction(1, 2)),
    )
    d_minus = add(
        add(
            DISSIPATION_GATE,
            scale_interval(multiply(x_zero, radius), Fraction(-2)),
        ),
        _square(radius),
    )
    stable_loss = add(
        add(
            scale_interval(multiply(DISSIPATION_GATE, radius), Fraction(3)),
            scale_interval(multiply(x_zero, _square(radius)), Fraction(3)),
        ),
        _cube(radius),
    )
    s_minus = _subtract(STRETCHING_GATE, scale_interval(stable_loss, CUBIC_CONSTANT))
    s_one = scale_interval(_square(x_plus), 3 * CUBIC_CONSTANT)
    s_two = scale_interval(x_plus, 6 * CUBIC_CONSTANT)
    s_three = (6 * CUBIC_CONSTANT, 6 * CUBIC_CONSTANT)
    k_stretching = add(
        add(
            _divide(s_three, s_minus),
            scale_interval(
                _divide(multiply(s_two, s_one), _square(s_minus)),
                Fraction(3),
            ),
        ),
        scale_interval(_divide(_cube(s_one), _cube(s_minus)), Fraction(2)),
    )
    k_enstrophy = add(
        scale_interval(_divide(e_plus, _square(e_minus)), Fraction(3)),
        scale_interval(_divide(_cube(e_plus), _cube(e_minus)), Fraction(2)),
    )
    k_dissipation = add(
        scale_interval(_divide(x_plus, _square(d_minus)), Fraction(12)),
        scale_interval(_divide(_cube(x_plus), _cube(d_minus)), Fraction(16)),
    )
    k3 = add(
        add(
            scale_interval(k_stretching, Fraction(4)),
            scale_interval(k_enstrophy, Fraction(3)),
        ),
        scale_interval(k_dissipation, Fraction(3)),
    )
    return e_minus, d_minus, s_minus, k3


def _mathematical_digest(payload: MathematicalPayload) -> str:
    return hashlib.sha256(payload.model_dump_json().encode()).hexdigest()


def dependency_artifacts(root: Path) -> tuple[DependencyArtifact, ...]:
    rows: list[DependencyArtifact] = []
    for role, relative_path, expected_sha256 in EXPECTED_DEPENDENCIES:
        path = root / relative_path
        if not path.is_file():
            raise FileNotFoundError(f"required sealed B175 dependency is missing: {relative_path}")
        observed_sha256 = sha256(path)
        if observed_sha256 != expected_sha256:
            raise ValueError(f"required sealed B175 dependency drifted: {relative_path}")
        rows.append(DependencyArtifact(role=role, path=relative_path, sha256=observed_sha256))
    return tuple(rows)


def _b175_certificate(root: Path) -> B175StationaryShapeRootCertificate:
    path = root / EXPECTED_DEPENDENCIES[2][1]
    return B175StationaryShapeRootCertificate.model_validate_json(path.read_text(), strict=True)


def _b175_gate_ledger(certificate: B175StationaryShapeRootCertificate) -> B175GateLedger:
    truth = certificate.truth
    stationarity = certificate.stationarity
    if (
        not truth.exact_stationary_shape_exists
        or not truth.full_stationary_shape_equation_certified
    ):
        raise ValueError("sealed B175 does not provide a full stationary shape")
    if truth.quotient_local_maximality_certified:
        raise ValueError("sealed B175 unexpectedly claims the B176 conclusion")
    if not certificate.radii.fixed_slice_local_coercivity_proved:
        raise ValueError("sealed B175 does not provide fixed-slice coercivity")
    if stationarity.full_stationary_equation != "DlogTheta(w)=0_in_X*":
        raise ValueError("sealed B175 full stationarity drifted")
    if stationarity.noncircular_bootstrap != (
        "B169_H2_multiplier_bound_then_forced_H2_to_H3_before_translation_Ward"
    ):
        raise ValueError("sealed B175 H3 bootstrap drifted")
    if stationarity.translation_differentiability != "w_in_H3_implies_partial_j*w_in_H2":
        raise ValueError("sealed B175 translation regularity drifted")
    return B175GateLedger(
        root_exists=True,
        full_stationarity="DlogTheta(w)=0_in_X*",
        restricted_only_stationarity_used=False,
        root_coercivity=ExactRational.from_fraction(
            certificate.radii.root_coercivity.as_fraction()
        ),
        fixed_slice_local_coercivity=True,
        ward_sigma_lower=ExactRational.from_fraction(
            certificate.ward.remaining_sigma_lower.as_fraction()
        ),
        ward_matrix_invertible=certificate.ward.actual_root_ward_matrix_invertible,
        forced_h3_bootstrap=stationarity.noncircular_bootstrap,
        root_in_h3=True,
        translation_tangents_in_x=True,
    )


def _slice_ledger() -> FiniteObservableSliceLedger:
    return FiniteObservableSliceLedger(
        ambient_space="X=real_mean_zero_divergence_free_dot_H2(T3)",
        positive_component="Omega_plus={u_in_X:S(u)>0}",
        symmetry_group="G=R_log_amplitude_times_T3_translation",
        group_action="(s,y)*u=exp(s)*tau_y*u",
        full_translation_action_on_h2="jointly_strongly_continuous",
        full_translation_action_c1_on_h2=False,
        derivative_loss="d/dy_tau_y*u=partial*u_costs_one_Sobolev_derivative",
        b_map="B:X->R4=four_fixed_unit_mode_X_coordinate_evaluations",
        b_is_finite_fourier_observable=True,
        affine_slice="Sigma_w={u:B(u)=B(w)}=w+K_with_K=ker(B)",
        slice_equation="Psi(u,s,y)=B(exp(s)*tau_y*u)-B(w)",
        finite_observable_slice_map_analytic=True,
        analyticity_reason=(
            "each_B_row_is_a_fixed_mode_sine_cosine_rotation_of_continuous_X_covectors"
        ),
        parameter_derivative="D_(s,y)Psi(w,0,0)=B*Gamma_raw(w)",
        parameter_derivative_invertible=True,
        theorem="Banach_parameterized_implicit_function_theorem_on_Psi",
        normalized_representative=("exp(s(u))*tau_(y(u))*u=w+k(u)_with_k(u)_in_K"),
        normalized_representative_continuous_in_h2=True,
        h3_neighborhood_required=False,
        h4_neighborhood_required=False,
        quotient_projection_open=True,
    )


def _taylor_ledger() -> TaylorLedger:
    e_minus, d_minus, s_minus, k3 = _extended_d3_intervals()
    return TaylorLedger(
        original_radius=ExactRational.from_fraction(ORIGINAL_RADIUS),
        slice_radius=ExactRational.from_fraction(SLICE_RADIUS),
        extended_radius=ExactRational.from_fraction(EXTENDED_RADIUS),
        radius_identity="R_prime=R+rho=959/500000000000",
        enstrophy_minus=RationalIntervalEvidence.from_interval(e_minus),
        dissipation_minus=RationalIntervalEvidence.from_interval(d_minus),
        stretching_minus=RationalIntervalEvidence.from_interval(s_minus),
        k3=RationalIntervalEvidence.from_interval(k3),
        k3_target=K3_TARGET,
        extended_denominator_floors_positive=True,
        extended_k3_target_proved=True,
        root_coercivity=ExactRational.from_fraction(ROOT_COERCIVITY),
        uniform_slice_coercivity=ExactRational.from_fraction(UNIFORM_SLICE_COERCIVITY),
        uniform_formula="c_uniform=c_root-K3_target*rho=83318293/1000000000",
        uniform_floor=ExactRational.from_fraction(UNIFORM_SLICE_FLOOR),
        uniform_floor_proved=True,
        taylor_integral_factor=ExactRational.from_fraction(Fraction(1, 2)),
        quotient_drop=ExactRational.from_fraction(QUADRATIC_DROP),
        slice_inequality=("f(w+k)<=f(w)-||k||X^2/26_for_k_in_K_and_||k||X<=1e-12"),
    )


def _hessian_kernel_ledger() -> HessianKernelLedger:
    return HessianKernelLedger(
        gauge_tangent="G_w=span(w,partial_1*w,partial_2*w,partial_3*w)_in_X",
        regularity_used="w_in_H3_implies_translation_orbit_is_C1_into_H2_at_w",
        h4_used=False,
        critical_orbit="DlogTheta(g*w)=0_in_X*_for_g_near_identity",
        differentiated_identity="D2logTheta(w)[gamma]=0_in_X*_for_gamma_in_G_w",
        direct_sum="X=K_direct_sum_G_w_from_invertible_B*Gamma_raw(w)",
        fixed_slice_negative=True,
        hessian_kernel="ker(D2logTheta(w))=G_w",
        quotient_hessian_strictly_negative=True,
    )


def _quotient_ledger() -> QuotientLedger:
    return QuotientLedger(
        normalized_slice_strict_maximum=True,
        invariance=("logTheta_and_Theta_are_invariant_under_positive_amplitude_and_T3"),
        quotient_neighborhood="pi(U)_is_open_because_the_quotient_projection_is_open",
        equality_case="f(u)=f(w)_locally_iff_u_in_G_orbit_of_w",
        log_theta_quotient_local_strict_maximum=True,
        theta_quotient_local_strict_maximum=True,
    )


def _truth_boundary() -> TruthBoundary:
    return TruthBoundary(
        exact_stationary_shape_exists=True,
        quotient_local_strict_maximum_certified=True,
        hessian_kernel_is_exact_gauge_tangent=True,
        global_maximality_certified=False,
        sharp_constant_certified=False,
        navier_stokes_stationary_solution_certified=False,
        navier_stokes_trajectory_theorem_proved=False,
        nse_regularity_proved=False,
        clay_problem_solved=False,
        verdict="EXACT_QUOTIENT_LOCAL_STRICT_MAXIMUM_ONLY",
    )


def build_b176_quotient_local_maximum(root: Path) -> B176QuotientLocalMaximumCertificate:
    source = SourceLedger(
        sealed_b175_commit=SEALED_B175_COMMIT,
        sealed_b175_tag=SEALED_B175_TAG,
        dependencies=dependency_artifacts(root),
        every_dependency_hash_approved=True,
        dependencies_revalidated_from_frozen_bytes=True,
    )
    payload = MathematicalPayload(
        source=source,
        b175_gates=_b175_gate_ledger(_b175_certificate(root)),
        slice=_slice_ledger(),
        taylor=_taylor_ledger(),
        hessian_kernel=_hessian_kernel_ledger(),
        quotient=_quotient_ledger(),
        truth=_truth_boundary(),
    )
    certificate = B176QuotientLocalMaximumCertificate(
        schema_version="b176-quotient-local-maximum-v1",
        **payload.model_dump(),
        mathematical_sha256=_mathematical_digest(payload),
    )
    return B176QuotientLocalMaximumCertificate.model_validate(certificate.model_dump(), strict=True)


def build_b176_summary(
    root: Path,
    certificate_path: Path,
) -> B176EvidenceSummary:
    certificate = B176QuotientLocalMaximumCertificate.model_validate_json(
        certificate_path.read_text(), strict=True
    )
    artifacts = tuple(
        EvidenceArtifact(path=path, sha256=sha256(root / path)) for path in PROMOTED_ARTIFACT_PATHS
    )
    return B176EvidenceSummary(
        schema_version="b176-quotient-local-maximum-summary-v1",
        scope="quotient_local_strict_maximum_only",
        artifacts=artifacts,
        mathematical_sha256=certificate.mathematical_sha256,
        truth_boundary=certificate.truth,
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command", required=True)
    build_parser = subparsers.add_parser("build")
    build_parser.add_argument("root", type=Path)
    build_parser.add_argument("output", type=Path)
    summary_parser = subparsers.add_parser("summary")
    summary_parser.add_argument("root", type=Path)
    summary_parser.add_argument("certificate", type=Path)
    summary_parser.add_argument("output", type=Path)
    arguments = parser.parse_args()
    if arguments.command == "build":
        certificate = build_b176_quotient_local_maximum(arguments.root)
        arguments.output.write_text(certificate.model_dump_json(indent=2) + "\n")
        return
    summary = build_b176_summary(arguments.root, arguments.certificate)
    arguments.output.write_text(summary.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
