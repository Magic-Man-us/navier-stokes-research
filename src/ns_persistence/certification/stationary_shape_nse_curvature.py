from __future__ import annotations

import argparse
import hashlib
from fractions import Fraction
from math import gcd
from pathlib import Path
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.certification.forced_stationary_regularity import (
    ForcedRegularityCertificate,
)
from ns_persistence.certification.stationary_quotient_local_maximum import (
    B176EvidenceSummary,
    B176QuotientLocalMaximumCertificate,
)
from ns_persistence.certification.stationary_shape_nse_transversality import (
    B178EvidenceSummary,
    B178InstantaneousNSETransversalityCertificate,
)
from ns_persistence.certification.stationary_shape_root import (
    B175EvidenceSummary,
    B175StationaryShapeRootCertificate,
)

type DependencyRole = Literal[
    "b169_python_source",
    "b169_proof",
    "b169_certificate",
    "b169_evidence_readme",
    "b175_python_source",
    "b175_proof",
    "b175_certificate",
    "b175_summary",
    "b176_python_source",
    "b176_proof",
    "b176_certificate",
    "b176_summary",
    "b178_python_source",
    "b178_proof",
    "b178_certificate",
    "b178_summary",
]
type EvidenceRole = Literal["python_source", "proof", "evidence_readme", "certificate"]

SignedInteger = Annotated[int, Strict()]
PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
Sha256Digest = Annotated[
    str,
    Strict(),
    Field(min_length=64, max_length=64, pattern=r"^[0-9a-f]{64}$"),
]
ArtifactPath = Annotated[str, Strict(), Field(min_length=1, max_length=512)]

SEALED_B169_COMMIT: Literal["ff7dc6d246ba063145c4d9a3a6f9accf70cfb7ad"] = (
    "ff7dc6d246ba063145c4d9a3a6f9accf70cfb7ad"
)
SEALED_B175_COMMIT: Literal["657983bcaf029b6f60d7ec0c91be2832775b5388"] = (
    "657983bcaf029b6f60d7ec0c91be2832775b5388"
)
SEALED_B176_COMMIT: Literal["f307dfadd8d8bd03d0099dde8ec00302ca3a2b4c"] = (
    "f307dfadd8d8bd03d0099dde8ec00302ca3a2b4c"
)
SEALED_B178_COMMIT: Literal["4f5602d45f6e51d6c501fd072b4187cf8ea06d68"] = (
    "4f5602d45f6e51d6c501fd072b4187cf8ea06d68"
)

ROOT_COERCIVITY = Fraction(20_830_183, 250_000_000)
TRANSVERSALITY_DIVISOR: Literal[26] = 26
TRANSVERSALITY_SQUARE: Literal[676] = 676
INITIAL_CURVATURE = ROOT_COERCIVITY / TRANSVERSALITY_SQUARE
SAFE_QUARTER_DROP = INITIAL_CURVATURE / 4
CONTINUITY_CURVATURE_FLOOR = Fraction(1, 8_788)
CONTINUITY_DROP = CONTINUITY_CURVATURE_FLOOR / 2

EXPECTED_DEPENDENCIES: tuple[tuple[DependencyRole, str, str], ...] = (
    (
        "b169_python_source",
        "src/ns_persistence/certification/forced_stationary_regularity.py",
        "60d4e7f903ded8b4e876a8c2b74f4b21e10e3de3f657ae93c329efeee22a3cf2",
    ),
    (
        "b169_proof",
        "proofs/b169-forced-stationary-shape-regularity.md",
        "8e3a2a772a6278fbf41dfa69e8432f51a7a7fd4d540fe27fba7fac936cbca214",
    ),
    (
        "b169_certificate",
        "research/runs/b169-forced-regularity/b169-forced-regularity-certificate.json",
        "4dc1c6235855c7997a881968d13ddb09ae0f5396e3d1c76003f758442d17246b",
    ),
    (
        "b169_evidence_readme",
        "research/runs/b169-forced-regularity/README.md",
        "6f6280f2f34353215208c85a1f4982f756ab01b87e76b5d4c986892add80c983",
    ),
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
        "research/runs/b175-exact-stationary-shape-root/b175-exact-stationary-shape-root.json",
        "03ed25ef00ad8c0a8c6e9c9aca96808e1849cb4b2dc2026d259fb4735f69b1f7",
    ),
    (
        "b175_summary",
        "research/runs/b175-exact-stationary-shape-root/b175-summary.json",
        "a184e1334c87de67daad676e3006208ae9b7aff84b9ca5b3a0c09fa9f104e4f9",
    ),
    (
        "b176_python_source",
        "src/ns_persistence/certification/stationary_quotient_local_maximum.py",
        "052195b7b6c6b693062cf49b865431a0bbadac4836e037a573df1e3cb059cf81",
    ),
    (
        "b176_proof",
        "proofs/b176-quotient-local-maximum.md",
        "44080c2c00511ae587d0e9e1e81da6b80cc98193845dcc8fed564dab24162a47",
    ),
    (
        "b176_certificate",
        "research/runs/b176-quotient-local-maximum/b176-quotient-local-maximum.json",
        "6c517cdb948643a3b1037ea0b312bf11232e8d23a79cc1b8f5e2c1cc2fd3e73d",
    ),
    (
        "b176_summary",
        "research/runs/b176-quotient-local-maximum/b176-summary.json",
        "33035440a9e698129d3710482c875bc6a0b455b22b672991b69236d5565ca97c",
    ),
    (
        "b178_python_source",
        "src/ns_persistence/certification/stationary_shape_nse_transversality.py",
        "ca1e779431acdd2fea3d79304d62962a775638e1e4a8f90b17afd39e472030e0",
    ),
    (
        "b178_proof",
        "proofs/b178-instantaneous-nse-transversality.md",
        "960dd4371b7279742b22c756cc8dd3b565bc3cfbccffec376cb4f50d4a5da545",
    ),
    (
        "b178_certificate",
        (
            "research/runs/b178-instantaneous-nse-transversality/"
            "b178-instantaneous-nse-transversality.json"
        ),
        "58ada4b35842a8cf92a4104e13fec9718be505008c57294cce8f3728c7d89f98",
    ),
    (
        "b178_summary",
        "research/runs/b178-instantaneous-nse-transversality/b178-summary.json",
        "c68590abe86dd78f69a0f2b33f304d4f68bbade0e6e3c03b15e7efd2a49f748b",
    ),
)

PROMOTED_ARTIFACT_PATHS = (
    "src/ns_persistence/certification/stationary_shape_nse_curvature.py",
    "proofs/b179-initial-nse-curvature.md",
    "research/runs/b179-initial-nse-curvature/README.md",
    "research/runs/b179-initial-nse-curvature/b179-initial-nse-curvature.json",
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


class DependencyArtifact(StrictCertificateModel):
    role: DependencyRole
    path: ArtifactPath
    sha256: Sha256Digest


class SourceLedger(StrictCertificateModel):
    sealed_b169_commit: Literal["ff7dc6d246ba063145c4d9a3a6f9accf70cfb7ad"]
    sealed_b175_commit: Literal["657983bcaf029b6f60d7ec0c91be2832775b5388"]
    sealed_b176_commit: Literal["f307dfadd8d8bd03d0099dde8ec00302ca3a2b4c"]
    sealed_b178_commit: Literal["4f5602d45f6e51d6c501fd072b4187cf8ea06d68"]
    dependencies: tuple[DependencyArtifact, ...]
    b169_has_no_historical_summary_json: Literal[True]
    every_available_dependency_byte_locked: Literal[True]
    every_dependency_hash_revalidated: Literal[True]
    dependency_certificates_strictly_reparsed: Literal[True]
    dependency_summaries_strictly_reparsed: Literal[True]
    theorem_gates_reconstructed_from_dependencies: Literal[True]

    @model_validator(mode="after")
    def exact_dependency_closure_holds(self) -> Self:
        observed = tuple((row.role, row.path, row.sha256) for row in self.dependencies)
        if observed != EXPECTED_DEPENDENCIES:
            raise ValueError("the B179 dependency closure drifted")
        return self


class FirstVariationLedger(StrictCertificateModel):
    torus: Literal["T3=(R/(2*pi*Z))^3"]
    field_class: Literal["real_mean_zero_divergence_free"]
    lambda_operator: Literal["Lambda=-Delta"]
    projection: Literal[
        "Pi_0_is_the_mean_zero_solenoidal_Fourier_projection_with_zero_mode_set_to_zero"
    ]
    omega: Literal["omega=curl(w)"]
    enstrophy: Literal["e(w)=(1/2)*||w||E^2"]
    stretching: Literal["S(w)=integral_omega_i*omega_j*partial_j(w_i)"]
    dissipation: Literal["D(w)=(w,Lambda*w)E=||w||X^2"]
    objective: Literal["f(w)=logTheta(w)=const+4log(S)-3log(e)-3log(D)"]
    f_s: Literal["F_S(w)=curl((omega_dot_grad)w)+curl((grad_w)^T*omega)-div(omega_tensor_omega)"]
    f_s_third_term_identity: Literal[
        "-div(omega_tensor_omega)=-(omega_dot_grad)omega_because_div(omega)=0"
    ]
    stretching_variation: Literal["DS(w)[h]=L2_pair(Pi_0*F_S(w),h)"]
    enstrophy_variation: Literal["De(w)[h]=(w,h)E"]
    dissipation_variation: Literal["DD(w)[h]=2*(h,Lambda*w)E"]
    stretching_log_factor: ExactRational
    enstrophy_log_factor: ExactRational
    dissipation_log_factor: ExactRational
    full_stationarity: Literal["Df(w)=0_in_X*"]
    projected_elliptic_equation: Literal["Lambda^2*w=(2D/(3S))*Pi_0*F_S(w)-(D/(2e))*Lambda*w"]

    @model_validator(mode="after")
    def variation_factors_and_equation_are_exact(self) -> Self:
        observed = (
            self.stretching_log_factor.as_fraction(),
            self.enstrophy_log_factor.as_fraction(),
            self.dissipation_log_factor.as_fraction(),
        )
        if observed != (Fraction(4), Fraction(-3), Fraction(-6)):
            raise ValueError("the B179 first-variation factors drifted")
        return self


class SmoothBootstrapLedger(StrictCertificateModel):
    starting_regularity: Literal["w_in_H3_from_B169_before_iteration"]
    integer_index: Literal["integer_s>=3"]
    algebra_input: Literal["H^(s-1)(T3)_is_a_Banach_algebra_because_s-1>3/2"]
    factor_regularities: Literal["omega_and_grad(w)_in_H^(s-1)"]
    three_term_regularities: Literal[
        "each_term_of_F_S_has_one_derivative_of_an_H^(s-1)_product_and_lies_in_H^(s-2)"
    ]
    projection_order: Literal["Pi_0_is_bounded_on_every_H^q"]
    lower_order_term: Literal["Lambda*w_in_H^(s-2)"]
    elliptic_inverse: Literal["Lambda^(-2)_on_mean_zero_fields_maps_H^(s-2)_to_H^(s+2)"]
    gain: Literal["w_in_H^s_implies_w_in_H^(s+2)_for_every_integer_s>=3"]
    induction: Literal["H3_to_H5_to_H7_and_Sobolev_nesting_gives_every_finite_H^m"]
    every_finite_sobolev_order_certified: Literal[True]
    spatial_c_infinity_certified: Literal[True]
    analyticity_certified: Literal[False]


class NSEDynamicsLedger(StrictCertificateModel):
    parameters: Literal["A>0_and_nu>0"]
    projected_nse: Literal["u_t=N(u)-nu*Lambda*u"]
    nonlinearity: Literal["N(u)=Pi_0*(u_cross_curl(u))"]
    initial_data: Literal["u(0)=A*w"]
    local_solution: Literal["unique_smooth_local_projected_NSE_solution"]
    positive_component: Literal["S(u(t))>0_after_nonquantitative_interval_shrink"]
    residual: Literal["r=A*N(w)-nu*Lambda*w"]
    quadratic_scaling: Literal["N(A*w)=A^2*N(w)"]
    initial_velocity: Literal["u_t(0)=A*r"]
    objective_scale_invariance: Literal["f(A*w)=f(w)"]
    derivative_scaling: Literal["Df(A*w)=A^(-1)*Df(w)=0"]
    hessian_scaling: Literal["D2f(A*w)[p,q]=A^(-2)*D2f(w)[p,q]"]
    curve_second_derivative: Literal["d2_dt2_f(u(t))|0+=D2f(Aw)[Ar,Ar]+Df(Aw)[u_tt(0)]"]
    stationary_term_vanishes: Literal["Df(Aw)[u_tt(0)]=0"]
    scaled_hessian_identity: Literal["D2f(Aw)[Ar,Ar]=D2f(w)[r,r]"]


class CurvatureLedger(StrictCertificateModel):
    gauge_space: Literal["G_w=span(w,partial_1*w,partial_2*w,partial_3*w)"]
    direct_sum: Literal["X=K_direct_sum_G_w"]
    decomposition: Literal["r=k+gamma_with_k_in_K_and_gamma_in_G_w"]
    hessian_gauge_kernel: Literal["D2f(w)[gamma]=0_in_X*_for_gamma_in_G_w"]
    hessian_reduction: Literal["D2f(w)[r,r]=D2f(w)[k,k]"]
    b178_coefficient_choice: Literal["a=A"]
    b178_distance: Literal["dist_L2(r,G_w)>nu/26"]
    norm_chain: Literal["nu/26<dist_L2(r,G_w)<=||k||L2<=||k||X"]
    l2_to_x_reason: Literal["mean_zero_side_2pi_Fourier_modes_have_|k|>=1"]
    root_coercivity: ExactRational
    transversality_divisor: Literal[26]
    squared_divisor: Literal[676]
    curvature_coefficient: ExactRational
    initial_curvature: Literal["d2_dt2_f(u(t))|0+<-(20830183/169000000000)*nu^2"]

    @model_validator(mode="after")
    def curvature_constant_reconstructs(self) -> Self:
        if self.root_coercivity.as_fraction() != ROOT_COERCIVITY:
            raise ValueError("the B179 root coercivity drifted")
        if self.transversality_divisor**2 != self.squared_divisor:
            raise ValueError("the B179 transversality square drifted")
        expected = self.root_coercivity.as_fraction() / self.squared_divisor
        if expected != INITIAL_CURVATURE:
            raise ValueError("the B179 curvature arithmetic failed")
        if self.curvature_coefficient.as_fraction() != expected:
            raise ValueError("the B179 curvature coefficient drifted")
        return self


class LocalDropLedger(StrictCertificateModel):
    first_derivative: Literal["d_dt_f(u(t))|0+=Df(Aw)[Ar]=0"]
    peano_taylor: Literal["f(u(t))=f(Aw)+(1/2)*f_second(0+)*t^2+o(t^2)"]
    peano_half_factor: ExactRational
    safe_quarter_coefficient: ExactRational
    exact_safe_drop: Literal[
        "there_exists_T>0_nonquantitative_such_that_0<t<T_implies_"
        "f(u(t))<f(Aw)-(20830183/676000000000)*nu^2*t^2"
    ]
    curvature_exceeds_coarse_floor: Literal["20830183/169000000000>1/8788"]
    coarse_curvature_floor: ExactRational
    coarse_integrated_drop: ExactRational
    sharper_drop: Literal[
        "after_possible_further_shrink_0<t<T_implies_f(u(t))<f(Aw)-nu^2*t^2/17576"
    ]
    time_interval_is_nonquantitative: Literal[True]
    explicit_time_horizon_certified: Literal[False]

    @model_validator(mode="after")
    def local_drop_arithmetic_is_exact(self) -> Self:
        if self.peano_half_factor.as_fraction() != Fraction(1, 2):
            raise ValueError("the B179 Taylor half factor drifted")
        if self.safe_quarter_coefficient.as_fraction() != SAFE_QUARTER_DROP:
            raise ValueError("the B179 safe quarter drop drifted")
        if self.coarse_curvature_floor.as_fraction() != CONTINUITY_CURVATURE_FLOOR:
            raise ValueError("the B179 continuity curvature floor drifted")
        if self.coarse_integrated_drop.as_fraction() != CONTINUITY_DROP:
            raise ValueError("the B179 integrated continuity drop drifted")
        if not INITIAL_CURVATURE > CONTINUITY_CURVATURE_FLOOR:
            raise ValueError("the B179 continuity curvature comparison failed")
        return self


class TruthBoundary(StrictCertificateModel):
    b175_full_stationary_shape_used: Literal[True]
    b169_to_all_finite_sobolev_bootstrap_certified: Literal[True]
    stationary_shape_spatially_smooth: Literal[True]
    stationary_shape_analyticity_certified: Literal[False]
    exact_initial_nse_curvature_certified: Literal[True]
    nonquantitative_short_time_drop_certified: Literal[True]
    explicit_short_time_horizon_certified: Literal[False]
    local_projected_nse_solution_only: Literal[True]
    global_trajectory_control_certified: Literal[False]
    global_continuation_certified: Literal[False]
    blowup_certified: Literal[False]
    nse_regularity_certified: Literal[False]
    clay_problem_solved: Literal[False]
    verdict: Literal["EXACT_INITIAL_NSE_CURVATURE_AND_LOCAL_DROP_ONLY"]


class MathematicalPayload(StrictCertificateModel):
    source: SourceLedger
    first_variation: FirstVariationLedger
    smooth_bootstrap: SmoothBootstrapLedger
    nse_dynamics: NSEDynamicsLedger
    curvature: CurvatureLedger
    local_drop: LocalDropLedger
    truth: TruthBoundary


class B179InitialNSECurvatureCertificate(StrictCertificateModel):
    schema_version: Literal["b179-initial-nse-curvature-v1"]
    source: SourceLedger
    first_variation: FirstVariationLedger
    smooth_bootstrap: SmoothBootstrapLedger
    nse_dynamics: NSEDynamicsLedger
    curvature: CurvatureLedger
    local_drop: LocalDropLedger
    truth: TruthBoundary
    mathematical_sha256: Sha256Digest

    @model_validator(mode="after")
    def mathematical_digest_reconstructs(self) -> Self:
        payload = MathematicalPayload(
            source=self.source,
            first_variation=self.first_variation,
            smooth_bootstrap=self.smooth_bootstrap,
            nse_dynamics=self.nse_dynamics,
            curvature=self.curvature,
            local_drop=self.local_drop,
            truth=self.truth,
        )
        if self.mathematical_sha256 != _mathematical_digest(payload):
            raise ValueError("the B179 mathematical digest drifted")
        return self


class EvidenceArtifact(StrictCertificateModel):
    role: EvidenceRole
    path: ArtifactPath
    sha256: Sha256Digest


class B179EvidenceSummary(StrictCertificateModel):
    schema_version: Literal["b179-initial-nse-curvature-summary-v1"]
    scope: Literal["smooth_stationary_shape_and_initial_local_NSE_curvature_only"]
    artifacts: tuple[EvidenceArtifact, EvidenceArtifact, EvidenceArtifact, EvidenceArtifact]
    mathematical_sha256: Sha256Digest
    elliptic_bootstrap: Literal["H^s_to_H^(s+2)_for_integer_s>=3"]
    curvature_upper: Literal["<-(20830183/169000000000)*nu^2"]
    safe_local_drop: Literal["-(20830183/676000000000)*nu^2*t^2"]
    truth_boundary: TruthBoundary

    @model_validator(mode="after")
    def exact_artifact_set_holds(self) -> Self:
        if tuple(row.path for row in self.artifacts) != PROMOTED_ARTIFACT_PATHS:
            raise ValueError("the promoted B179 artifact set drifted")
        return self


class B179DependencyPaths(StrictCertificateModel):
    root: Path


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def certified_curvature_coefficient() -> Fraction:
    return ROOT_COERCIVITY / TRANSVERSALITY_DIVISOR**2


def certified_local_drop_coefficient() -> Fraction:
    return certified_curvature_coefficient() / 4


def _mathematical_digest(payload: MathematicalPayload) -> str:
    return hashlib.sha256(payload.model_dump_json().encode()).hexdigest()


def _dependency_artifacts(root: Path) -> tuple[DependencyArtifact, ...]:
    rows: list[DependencyArtifact] = []
    for role, relative_path, expected_sha256 in EXPECTED_DEPENDENCIES:
        path = root / relative_path
        if not path.is_file():
            raise FileNotFoundError(f"required sealed B179 dependency is missing: {relative_path}")
        observed_sha256 = sha256(path)
        if observed_sha256 != expected_sha256:
            raise ValueError(f"required sealed B179 dependency drifted: {relative_path}")
        rows.append(DependencyArtifact(role=role, path=relative_path, sha256=observed_sha256))
    return tuple(rows)


def _dependency_path(root: Path, role: DependencyRole) -> Path:
    for expected_role, relative_path, _ in EXPECTED_DEPENDENCIES:
        if expected_role == role:
            return root / relative_path
    raise ValueError(f"unknown B179 dependency role: {role}")


def _strict_dependency_replay(root: Path) -> None:
    b169 = ForcedRegularityCertificate.model_validate_json(
        _dependency_path(root, "b169_certificate").read_text(), strict=True
    )
    b175 = B175StationaryShapeRootCertificate.model_validate_json(
        _dependency_path(root, "b175_certificate").read_text(), strict=True
    )
    b175_summary = B175EvidenceSummary.model_validate_json(
        _dependency_path(root, "b175_summary").read_text(), strict=True
    )
    b176 = B176QuotientLocalMaximumCertificate.model_validate_json(
        _dependency_path(root, "b176_certificate").read_text(), strict=True
    )
    b176_summary = B176EvidenceSummary.model_validate_json(
        _dependency_path(root, "b176_summary").read_text(), strict=True
    )
    b178 = B178InstantaneousNSETransversalityCertificate.model_validate_json(
        _dependency_path(root, "b178_certificate").read_text(), strict=True
    )
    b178_summary = B178EvidenceSummary.model_validate_json(
        _dependency_path(root, "b178_summary").read_text(), strict=True
    )
    variation_factors = (
        b169.variations.stretching_log_factor.as_fraction(),
        b169.variations.enstrophy_log_factor.as_fraction(),
        b169.variations.highest_order_log_factor.as_fraction(),
    )
    if variation_factors != (Fraction(4), Fraction(-3), Fraction(-6)):
        raise ValueError("sealed B169 first-variation factors drifted")
    if not b169.bootstrap.h3_conclusion_proved or b169.bootstrap.h3_used_as_premise:
        raise ValueError("sealed B169 noncircular H3 bootstrap drifted")
    if not (
        b175.truth.exact_stationary_shape_exists
        and b175.truth.full_stationary_shape_equation_certified
        and b175.stationarity.full_stationary_equation == "DlogTheta(w)=0_in_X*"
    ):
        raise ValueError("sealed B175 full stationarity drifted")
    if b175_summary.mathematical_sha256 != b175.mathematical_sha256:
        raise ValueError("sealed B175 certificate and summary disagree")
    if b176.b175_gates.root_coercivity.as_fraction() != ROOT_COERCIVITY:
        raise ValueError("sealed B176 root coercivity drifted")
    if not (
        b176.hessian_kernel.direct_sum == "X=K_direct_sum_G_w_from_invertible_B*Gamma_raw(w)"
        and b176.hessian_kernel.hessian_kernel == "ker(D2logTheta(w))=G_w"
        and b176.truth.hessian_kernel_is_exact_gauge_tangent
    ):
        raise ValueError("sealed B176 Hessian decomposition drifted")
    if b176_summary.mathematical_sha256 != b176.mathematical_sha256:
        raise ValueError("sealed B176 certificate and summary disagree")
    if not (
        b178.drift.target_sigma_lower.as_fraction() == Fraction(1, 26)
        and b178.theorem.theorem
        == ("inf_(a,alpha_in_R,c_in_R3)||a*N(w)-nu*Lambda*w-alpha*w+c_dot_grad*w||L2>nu/26")
        and b178.truth.exact_instantaneous_nse_transversality_certified
    ):
        raise ValueError("sealed B178 transversality theorem drifted")
    if b178_summary.mathematical_sha256 != b178.mathematical_sha256:
        raise ValueError("sealed B178 certificate and summary disagree")


def _source_ledger(root: Path) -> SourceLedger:
    dependencies = _dependency_artifacts(root)
    _strict_dependency_replay(root)
    return SourceLedger(
        sealed_b169_commit=SEALED_B169_COMMIT,
        sealed_b175_commit=SEALED_B175_COMMIT,
        sealed_b176_commit=SEALED_B176_COMMIT,
        sealed_b178_commit=SEALED_B178_COMMIT,
        dependencies=dependencies,
        b169_has_no_historical_summary_json=True,
        every_available_dependency_byte_locked=True,
        every_dependency_hash_revalidated=True,
        dependency_certificates_strictly_reparsed=True,
        dependency_summaries_strictly_reparsed=True,
        theorem_gates_reconstructed_from_dependencies=True,
    )


def _first_variation_ledger() -> FirstVariationLedger:
    return FirstVariationLedger(
        torus="T3=(R/(2*pi*Z))^3",
        field_class="real_mean_zero_divergence_free",
        lambda_operator="Lambda=-Delta",
        projection=(
            "Pi_0_is_the_mean_zero_solenoidal_Fourier_projection_with_zero_mode_set_to_zero"
        ),
        omega="omega=curl(w)",
        enstrophy="e(w)=(1/2)*||w||E^2",
        stretching="S(w)=integral_omega_i*omega_j*partial_j(w_i)",
        dissipation="D(w)=(w,Lambda*w)E=||w||X^2",
        objective="f(w)=logTheta(w)=const+4log(S)-3log(e)-3log(D)",
        f_s=("F_S(w)=curl((omega_dot_grad)w)+curl((grad_w)^T*omega)-div(omega_tensor_omega)"),
        f_s_third_term_identity=(
            "-div(omega_tensor_omega)=-(omega_dot_grad)omega_because_div(omega)=0"
        ),
        stretching_variation="DS(w)[h]=L2_pair(Pi_0*F_S(w),h)",
        enstrophy_variation="De(w)[h]=(w,h)E",
        dissipation_variation="DD(w)[h]=2*(h,Lambda*w)E",
        stretching_log_factor=ExactRational.from_fraction(Fraction(4)),
        enstrophy_log_factor=ExactRational.from_fraction(Fraction(-3)),
        dissipation_log_factor=ExactRational.from_fraction(Fraction(-6)),
        full_stationarity="Df(w)=0_in_X*",
        projected_elliptic_equation=("Lambda^2*w=(2D/(3S))*Pi_0*F_S(w)-(D/(2e))*Lambda*w"),
    )


def _smooth_bootstrap_ledger() -> SmoothBootstrapLedger:
    return SmoothBootstrapLedger(
        starting_regularity="w_in_H3_from_B169_before_iteration",
        integer_index="integer_s>=3",
        algebra_input="H^(s-1)(T3)_is_a_Banach_algebra_because_s-1>3/2",
        factor_regularities="omega_and_grad(w)_in_H^(s-1)",
        three_term_regularities=(
            "each_term_of_F_S_has_one_derivative_of_an_H^(s-1)_product_and_lies_in_H^(s-2)"
        ),
        projection_order="Pi_0_is_bounded_on_every_H^q",
        lower_order_term="Lambda*w_in_H^(s-2)",
        elliptic_inverse=("Lambda^(-2)_on_mean_zero_fields_maps_H^(s-2)_to_H^(s+2)"),
        gain="w_in_H^s_implies_w_in_H^(s+2)_for_every_integer_s>=3",
        induction="H3_to_H5_to_H7_and_Sobolev_nesting_gives_every_finite_H^m",
        every_finite_sobolev_order_certified=True,
        spatial_c_infinity_certified=True,
        analyticity_certified=False,
    )


def _nse_dynamics_ledger() -> NSEDynamicsLedger:
    return NSEDynamicsLedger(
        parameters="A>0_and_nu>0",
        projected_nse="u_t=N(u)-nu*Lambda*u",
        nonlinearity="N(u)=Pi_0*(u_cross_curl(u))",
        initial_data="u(0)=A*w",
        local_solution="unique_smooth_local_projected_NSE_solution",
        positive_component="S(u(t))>0_after_nonquantitative_interval_shrink",
        residual="r=A*N(w)-nu*Lambda*w",
        quadratic_scaling="N(A*w)=A^2*N(w)",
        initial_velocity="u_t(0)=A*r",
        objective_scale_invariance="f(A*w)=f(w)",
        derivative_scaling="Df(A*w)=A^(-1)*Df(w)=0",
        hessian_scaling="D2f(A*w)[p,q]=A^(-2)*D2f(w)[p,q]",
        curve_second_derivative=("d2_dt2_f(u(t))|0+=D2f(Aw)[Ar,Ar]+Df(Aw)[u_tt(0)]"),
        stationary_term_vanishes="Df(Aw)[u_tt(0)]=0",
        scaled_hessian_identity="D2f(Aw)[Ar,Ar]=D2f(w)[r,r]",
    )


def _curvature_ledger() -> CurvatureLedger:
    return CurvatureLedger(
        gauge_space="G_w=span(w,partial_1*w,partial_2*w,partial_3*w)",
        direct_sum="X=K_direct_sum_G_w",
        decomposition="r=k+gamma_with_k_in_K_and_gamma_in_G_w",
        hessian_gauge_kernel="D2f(w)[gamma]=0_in_X*_for_gamma_in_G_w",
        hessian_reduction="D2f(w)[r,r]=D2f(w)[k,k]",
        b178_coefficient_choice="a=A",
        b178_distance="dist_L2(r,G_w)>nu/26",
        norm_chain="nu/26<dist_L2(r,G_w)<=||k||L2<=||k||X",
        l2_to_x_reason="mean_zero_side_2pi_Fourier_modes_have_|k|>=1",
        root_coercivity=ExactRational.from_fraction(ROOT_COERCIVITY),
        transversality_divisor=TRANSVERSALITY_DIVISOR,
        squared_divisor=TRANSVERSALITY_SQUARE,
        curvature_coefficient=ExactRational.from_fraction(INITIAL_CURVATURE),
        initial_curvature=("d2_dt2_f(u(t))|0+<-(20830183/169000000000)*nu^2"),
    )


def _local_drop_ledger() -> LocalDropLedger:
    return LocalDropLedger(
        first_derivative="d_dt_f(u(t))|0+=Df(Aw)[Ar]=0",
        peano_taylor="f(u(t))=f(Aw)+(1/2)*f_second(0+)*t^2+o(t^2)",
        peano_half_factor=ExactRational.from_fraction(Fraction(1, 2)),
        safe_quarter_coefficient=ExactRational.from_fraction(SAFE_QUARTER_DROP),
        exact_safe_drop=(
            "there_exists_T>0_nonquantitative_such_that_0<t<T_implies_"
            "f(u(t))<f(Aw)-(20830183/676000000000)*nu^2*t^2"
        ),
        curvature_exceeds_coarse_floor="20830183/169000000000>1/8788",
        coarse_curvature_floor=ExactRational.from_fraction(CONTINUITY_CURVATURE_FLOOR),
        coarse_integrated_drop=ExactRational.from_fraction(CONTINUITY_DROP),
        sharper_drop=("after_possible_further_shrink_0<t<T_implies_f(u(t))<f(Aw)-nu^2*t^2/17576"),
        time_interval_is_nonquantitative=True,
        explicit_time_horizon_certified=False,
    )


def _truth_boundary() -> TruthBoundary:
    return TruthBoundary(
        b175_full_stationary_shape_used=True,
        b169_to_all_finite_sobolev_bootstrap_certified=True,
        stationary_shape_spatially_smooth=True,
        stationary_shape_analyticity_certified=False,
        exact_initial_nse_curvature_certified=True,
        nonquantitative_short_time_drop_certified=True,
        explicit_short_time_horizon_certified=False,
        local_projected_nse_solution_only=True,
        global_trajectory_control_certified=False,
        global_continuation_certified=False,
        blowup_certified=False,
        nse_regularity_certified=False,
        clay_problem_solved=False,
        verdict="EXACT_INITIAL_NSE_CURVATURE_AND_LOCAL_DROP_ONLY",
    )


def build_b179_initial_nse_curvature(
    paths: B179DependencyPaths,
) -> B179InitialNSECurvatureCertificate:
    payload = MathematicalPayload(
        source=_source_ledger(paths.root),
        first_variation=_first_variation_ledger(),
        smooth_bootstrap=_smooth_bootstrap_ledger(),
        nse_dynamics=_nse_dynamics_ledger(),
        curvature=_curvature_ledger(),
        local_drop=_local_drop_ledger(),
        truth=_truth_boundary(),
    )
    return B179InitialNSECurvatureCertificate(
        schema_version="b179-initial-nse-curvature-v1",
        **payload.model_dump(),
        mathematical_sha256=_mathematical_digest(payload),
    )


def _relative(path: Path, root: Path) -> str:
    return path.resolve().relative_to(root.resolve()).as_posix()


def build_b179_summary(
    root: Path,
    proof_path: Path,
    evidence_readme_path: Path,
    certificate_path: Path,
) -> B179EvidenceSummary:
    certificate = B179InitialNSECurvatureCertificate.model_validate_json(
        certificate_path.read_text(), strict=True
    )
    paths = (Path(__file__).resolve(), proof_path, evidence_readme_path, certificate_path)
    roles: tuple[EvidenceRole, ...] = (
        "python_source",
        "proof",
        "evidence_readme",
        "certificate",
    )
    artifact_rows = tuple(
        EvidenceArtifact(role=role, path=_relative(path, root), sha256=sha256(path))
        for role, path in zip(roles, paths, strict=True)
    )
    artifacts = (artifact_rows[0], artifact_rows[1], artifact_rows[2], artifact_rows[3])
    return B179EvidenceSummary(
        schema_version="b179-initial-nse-curvature-summary-v1",
        scope="smooth_stationary_shape_and_initial_local_NSE_curvature_only",
        artifacts=artifacts,
        mathematical_sha256=certificate.mathematical_sha256,
        elliptic_bootstrap="H^s_to_H^(s+2)_for_integer_s>=3",
        curvature_upper="<-(20830183/169000000000)*nu^2",
        safe_local_drop="-(20830183/676000000000)*nu^2*t^2",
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
    summary_parser.add_argument("proof", type=Path)
    summary_parser.add_argument("evidence_readme", type=Path)
    summary_parser.add_argument("certificate", type=Path)
    summary_parser.add_argument("output", type=Path)
    arguments = parser.parse_args()
    if arguments.command == "build":
        certificate = build_b179_initial_nse_curvature(B179DependencyPaths(root=arguments.root))
        arguments.output.write_text(certificate.model_dump_json(indent=2) + "\n")
        return
    summary = build_b179_summary(
        arguments.root,
        arguments.proof,
        arguments.evidence_readme,
        arguments.certificate,
    )
    arguments.output.write_text(summary.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
