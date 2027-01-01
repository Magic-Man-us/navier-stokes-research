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
from ns_persistence.certification.stationary_center_bridge import (
    CUBIC_CONSTANT,
    DISSIPATION_GATE,
    ENSTROPHY_GATE,
    STRETCHING_GATE,
    B170CanonicalCenterBridgeCertificate,
)
from ns_persistence.certification.stationary_low_block import (
    B172ExactLowBlockCertificate,
)
from ns_persistence.certification.stationary_low_collar import (
    B173ExactLowCollarCertificate,
)
from ns_persistence.certification.stationary_restricted_residual import (
    B171ExactRestrictedResidualCertificate,
)
from ns_persistence.certification.stationary_tail_coercivity import (
    B174TailCoercivityCertificate,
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
    "b168_python_source",
    "b168_certificate",
    "b168_summary",
    "b169_python_source",
    "b169_certificate",
    "b169_proof",
    "b170_python_source",
    "b170_certificate",
    "b170_summary",
    "b171_python_source",
    "b171_certificate",
    "b171_summary",
    "b172_python_source",
    "b172_cpp_verifier",
    "b172_certificate",
    "b172_summary",
    "b173_python_source",
    "b173_cpp_verifier",
    "b173_certificate",
    "b173_summary",
    "b174_python_source",
    "b174_certificate",
    "b174_summary",
]
type EvidenceRole = Literal["python_source", "proof", "evidence_readme", "certificate"]

SignedInteger = Annotated[int, Strict(), Field(description="Exact signed integer")]
PositiveInteger = Annotated[
    int,
    Strict(),
    Field(gt=0, description="Exact strictly positive integer"),
]
CoordinateComponent = Annotated[
    int,
    Strict(),
    Field(ge=0, le=3, description="Real Fourier coordinate component"),
]
Sha256Digest = Annotated[
    str,
    Field(
        min_length=64,
        max_length=64,
        pattern=r"^[0-9a-f]{64}$",
        description="Lowercase SHA-256 digest",
    ),
]
ArtifactPath = Annotated[
    str,
    Field(min_length=1, max_length=512, description="Repository-relative artifact path"),
]
Mode = tuple[SignedInteger, SignedInteger, SignedInteger]

LOW_COERCIVITY = Fraction(19, 125)
CROSS_NORM = Fraction(3, 20)
TAIL_COERCIVITY = Fraction(11, 25)
SCHUR_DETERMINANT = Fraction(2219, 50_000)
SCHUR_RADICAND = Fraction(10_809, 62_500)
SCHUR_TRACE_HALF = Fraction(37, 125)
SCHUR_SQRT_NUMERATOR = 10_809
SCHUR_SQRT_INTEGER_UPPER = 104
SCHUR_RATIONAL_LOWER = Fraction(11, 125)
TRANSFER_UPPER = Fraction(93, 20_000)
CENTER_COERCIVITY = Fraction(1667, 20_000)

CENTER_DISTANCE = Fraction(381, 200_000_000_000)
ROOT_RADIUS = Fraction(3, 250_000_000_000)
TOTAL_RADIUS = Fraction(1917, 1_000_000_000_000)
K3_TARGET: Literal[2439000] = 2_439_000
E_MINUS_FLOOR = Fraction(597, 500)
D_MINUS_FLOOR = Fraction(833, 250)
S_MINUS_FLOOR = Fraction(8567, 200_000)

DELTA_TARGET = Fraction(1, 1_000_000_000_000)
EXPECTED_B171_RESIDUAL_UPPER = Fraction(
    211038433797120537145682595514716266877225498188405526101479198629243797,
    242833611528216133864932738352939863330300854881517440156476551217363035650651062272,
)
INVERSE_BOUND = Fraction(20_000, 1667)
Y_TARGET = Fraction(1, 83_350_000_000)
Z2_TARGET = Fraction(48_780_000_000, 1667)
TWO_Y_Z2 = Fraction(9756, 13_894_445)
DIMENSIONAL_DISCRIMINANT = Fraction(13_884_689, 2_000_000_000)
NORMALIZED_DISCRIMINANT = Fraction(13_884_689, 13_894_445)
LOWER_POLYNOMIAL_VALUE = Fraction(2439, 13_894_445_000_000_000_000)
UPPER_POLYNOMIAL_VALUE = Fraction(-3049, 125_000_000_000_000_000_000)
CONTRACTION_BOUND = Fraction(7317, 20_837_500)
ROOT_COERCIVITY = Fraction(20_830_183, 250_000_000)

SQRT_TWO_UPPER = Fraction(3, 2)
WARD_CENTER_SIGMA_LOWER = Fraction(1, 2)
WARD_PERTURBATION_UPPER = Fraction(5751, 2_000_000_000_000)
WARD_SIGMA_GAP = Fraction(999_999_994_249, 2_000_000_000_000)

UNAPPROVED_SHA256 = "UNAPPROVED"

EXPECTED_DEPENDENCIES: tuple[tuple[DependencyRole, str, str], ...] = (
    (
        "b168_python_source",
        "src/ns_persistence/certification/stationary_tail_multiplier.py",
        "0833f4e9b003c93369a7a77333eff6dd7b44852a0e5a2ba0d6017ffb1063c815",
    ),
    (
        "b168_certificate",
        "research/runs/b168-directed-tail/b168-directed-tail-multiplier.json",
        "435f5672483dcd7c137bdcb84d755cb92cc0ea8dba402b5cc6fad128f73bb3f7",
    ),
    (
        "b168_summary",
        "research/runs/b168-directed-tail/b168-summary.json",
        "e037d8f80f26aec92f653fd873d9a6278d67b84ff9be58dff7ec936db94fb90e",
    ),
    (
        "b169_python_source",
        "src/ns_persistence/certification/forced_stationary_regularity.py",
        "60d4e7f903ded8b4e876a8c2b74f4b21e10e3de3f657ae93c329efeee22a3cf2",
    ),
    (
        "b169_certificate",
        "research/runs/b169-forced-regularity/b169-forced-regularity-certificate.json",
        "4dc1c6235855c7997a881968d13ddb09ae0f5396e3d1c76003f758442d17246b",
    ),
    (
        "b169_proof",
        "proofs/b169-forced-stationary-shape-regularity.md",
        "8e3a2a772a6278fbf41dfa69e8432f51a7a7fd4d540fe27fba7fac936cbca214",
    ),
    (
        "b170_python_source",
        "src/ns_persistence/certification/stationary_center_bridge.py",
        "dbfd19a0c9a043609e7d22e3f90d8f2ab130163ed7f439b0409723024738e6b6",
    ),
    (
        "b170_certificate",
        "research/runs/b170-canonical-center/b170-canonical-center-bridge.json",
        "80a13e3aa489b52bea2a11a30aba7f88b1d3f6f89d604510c05090430ec06646",
    ),
    (
        "b170_summary",
        "research/runs/b170-canonical-center/b170-summary.json",
        "51bcae41757fca29ea64b94ff4cd972fd72f6945e3040307c7fcc2f8bdfe28a8",
    ),
    (
        "b171_python_source",
        "src/ns_persistence/certification/stationary_restricted_residual.py",
        "9141e44a228c8ac8aaae3b3195813fda4d3925d958ba8962aa57ce0d2ca552bb",
    ),
    (
        "b171_certificate",
        "research/runs/b171-exact-restricted-residual/b171-exact-restricted-residual-certificate.json",
        "621827cbc393ffaf1e08d642a791236ce074e29560fd22457a5c6a8afd0f1391",
    ),
    (
        "b171_summary",
        "research/runs/b171-exact-restricted-residual/b171-summary.json",
        "87a1c7068b7ae5a8b994e489cb8fc03d033831d18b57dc3e609e3698a85ad669",
    ),
    (
        "b172_python_source",
        "src/ns_persistence/certification/stationary_low_block.py",
        "ef668240294471e326d0c90b863b07459f18eee60f249c8545609ce40eb2cae4",
    ),
    (
        "b172_cpp_verifier",
        "research/runs/b172-exact-low-block/b172-direct-low-block.cpp",
        "b29f775fb77157674782cadc3c7206b2956f8399b98c02dd1940fe2df6bb550a",
    ),
    (
        "b172_certificate",
        "research/runs/b172-exact-low-block/b172-exact-low-block-coercivity.json",
        "ffdd4a71f83ce854ab0ce4b321bcd7d690ff6c7c6a110e7743a19d55c2a99251",
    ),
    (
        "b172_summary",
        "research/runs/b172-exact-low-block/b172-summary.json",
        "4456a7d9cad37a2d2bd3a14bcec06c0fea17ace9d4220fe5c728505d926c89ed",
    ),
    (
        "b173_python_source",
        "src/ns_persistence/certification/stationary_low_collar.py",
        "c4a04c6dc76fbe4617873bc1347bd8fe6cea8b058518c8bf58c4052aeafc97f6",
    ),
    (
        "b173_cpp_verifier",
        "research/runs/b173-exact-low-collar/b173-direct-low-collar.cpp",
        "f19cb05e08a1cb13ba320de32631da2680296c79cd1f68a2eb05ccbaaab732a1",
    ),
    (
        "b173_certificate",
        "research/runs/b173-exact-low-collar/b173-exact-low-collar-cross.json",
        "959d52554707877f38be3c29e6345bb7322fa0f7d98e5af36cef1f54530fd04d",
    ),
    (
        "b173_summary",
        "research/runs/b173-exact-low-collar/b173-summary.json",
        "25fb61f334cda40363a5b04b3213024b6b0ae8c02d47be69f21cb1259b2ac8f8",
    ),
    (
        "b174_python_source",
        "src/ns_persistence/certification/stationary_tail_coercivity.py",
        "a6baa3abb509fc0850180b0a6b61c4558e4f14e14c67d021f74dc13971eb7a50",
    ),
    (
        "b174_certificate",
        "research/runs/b174-exact-tail-coercivity/b174-exact-tail-coercivity.json",
        "d6e4fa060bb8d0657f7e09cf665e3f5fcf09513fca590fd7b43657e3366ca405",
    ),
    (
        "b174_summary",
        "research/runs/b174-exact-tail-coercivity/b174-summary.json",
        "98866419ab9eb64b9929c80e30eedb0ebb0252795dfb53223e8b3667433563d4",
    ),
)


class StrictCertificateModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        revalidate_instances="always",
    )


class DependencyProjectionModel(BaseModel):
    model_config = ConfigDict(extra="ignore", frozen=True, strict=True)


class ExactRational(StrictCertificateModel):
    numerator: SignedInteger
    denominator: PositiveInteger

    @model_validator(mode="after")
    def is_reduced(self) -> Self:
        if gcd(abs(self.numerator), self.denominator) != 1:
            raise ValueError("the exact rational is not reduced")
        return self

    @classmethod
    def from_fraction(cls, value: Fraction) -> Self:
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
    def from_interval(cls, value: RationalInterval) -> Self:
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
    dependencies: tuple[DependencyArtifact, ...]
    every_dependency_hash_approved: Literal[True]
    dependencies_revalidated_from_frozen_bytes: Literal[True]

    @model_validator(mode="after")
    def dependency_set_is_exact(self) -> Self:
        observed = tuple((row.role, row.path, row.sha256) for row in self.dependencies)
        if observed != EXPECTED_DEPENDENCIES:
            raise ValueError("the B168-B174 dependency closure drifted")
        return self


class SemanticCoordinate(StrictCertificateModel):
    mode: Mode
    component: CoordinateComponent
    rho12_index: SignedInteger
    rho32_index: SignedInteger


class FunctionSpaceLedger(StrictCertificateModel):
    torus: Literal["T3=(R/(2*pi*Z))^3"]
    field_class: Literal["real_mean_zero_divergence_free"]
    x_space: Literal["X=dot_H2"]
    x_norm: Literal["||h||_X^2=(h,Lambda*h)_E"]
    coordinate_formula: Literal["x_(k,j)=sqrt(2)*|k|^2*p_(k,j)"]
    b_map: Literal["B:X->R4=four_fixed_X_coordinate_evaluations"]
    k_space: Literal["K=ker(B)_in_X"]
    k_dual: Literal["K*=continuous_dual_of_K_with_X_norm"]
    residual_map: Literal["F(h)=DlogTheta(v32+h)|K_in_K*"]
    hessian_map: Literal["DF(h)=D2logTheta(v32+h)|K:K->K*"]
    fixed_rows: tuple[
        SemanticCoordinate,
        SemanticCoordinate,
        SemanticCoordinate,
        SemanticCoordinate,
    ]
    wrong_container_indices_forbidden: Literal[True]

    @model_validator(mode="after")
    def semantic_rows_are_exact(self) -> Self:
        observed = tuple(
            (row.mode, row.component, row.rho12_index, row.rho32_index) for row in self.fixed_rows
        )
        expected = (
            ((0, 0, 1), 0, 0, 0),
            ((0, 1, 0), 2, 90, 250),
            ((1, 0, 0), 1, 1745, 12817),
            ((1, 0, 0), 0, 1744, 12816),
        )
        if observed != expected:
            raise ValueError("the fixed semantic slice rows drifted")
        return self


class SchurLedger(StrictCertificateModel):
    block_matrix: Literal["[[cL,-beta],[-beta,cT]]"]
    quadratic_form: Literal["cL*||l||X^2-2*beta*||l||X*||t||X+cT*||t||X^2"]
    low_coercivity: ExactRational
    cross_norm: ExactRational
    tail_coercivity: ExactRational
    determinant: ExactRational
    eigenvalue_formula: Literal["mu12=37/125-sqrt(10809)/500"]
    radicand: ExactRational
    trace_half: ExactRational
    sqrt_numerator: PositiveInteger
    sqrt_integer_upper: PositiveInteger
    rational_lower: ExactRational
    rational_lower_proved: Literal[True]

    @model_validator(mode="after")
    def reconstructs_schur_bound(self) -> Self:
        low = self.low_coercivity.as_fraction()
        cross = self.cross_norm.as_fraction()
        tail = self.tail_coercivity.as_fraction()
        determinant = low * tail - cross * cross
        radicand = (low - tail) ** 2 + 4 * cross * cross
        if (low, cross, tail) != (LOW_COERCIVITY, CROSS_NORM, TAIL_COERCIVITY):
            raise ValueError("a Schur input drifted")
        if self.determinant.as_fraction() != determinant or determinant != SCHUR_DETERMINANT:
            raise ValueError("the Schur determinant drifted")
        if self.radicand.as_fraction() != radicand or radicand != SCHUR_RADICAND:
            raise ValueError("the Schur radicand drifted")
        if self.trace_half.as_fraction() != (low + tail) / 2:
            raise ValueError("the Schur trace half drifted")
        if self.sqrt_numerator != SCHUR_SQRT_NUMERATOR:
            raise ValueError("the Schur square-root numerator drifted")
        if self.sqrt_integer_upper != SCHUR_SQRT_INTEGER_UPPER:
            raise ValueError("the Schur integer square-root upper bound drifted")
        if not self.sqrt_numerator < self.sqrt_integer_upper**2:
            raise ValueError("the strict square-root comparison failed")
        implied = self.trace_half.as_fraction() - Fraction(self.sqrt_integer_upper, 500)
        if self.rational_lower.as_fraction() != implied or implied != SCHUR_RATIONAL_LOWER:
            raise ValueError("the rational Schur lower bound drifted")
        return self


class TransferLedger(StrictCertificateModel):
    center_transfer: ExactRational
    transfer_statement: Literal["||D2f(v32)-D2f(v12)||_(X->X*)<eta"]
    subtraction_count: Literal[1]
    center_coercivity: ExactRational
    center_coercivity_formula: Literal["c0=11/125-93/20000=1667/20000"]
    center_coercivity_exceeds_one_twelfth: Literal[True]

    @model_validator(mode="after")
    def subtracts_transfer_once(self) -> Self:
        if self.center_transfer.as_fraction() != TRANSFER_UPPER:
            raise ValueError("the B170 transfer target drifted")
        expected = SCHUR_RATIONAL_LOWER - TRANSFER_UPPER
        if self.center_coercivity.as_fraction() != expected or expected != CENTER_COERCIVITY:
            raise ValueError("the post-transfer coercivity drifted")
        if not CENTER_COERCIVITY > Fraction(1, 12):
            raise ValueError("the post-transfer coercivity misses one twelfth")
        return self


class D3Ledger(StrictCertificateModel):
    cubic_constant: ExactRational
    center_distance: ExactRational
    root_radius: ExactRational
    total_radius: ExactRational
    radius_identity: Literal["R=epsilon+r0=1917/1000000000000"]
    stable_stretching_loss: Literal["Ccub*(3*D*R+3*sqrt(D)*R^2+R^3)"]
    third_derivative_formula: Literal[
        "K3=4*(s3/S+3*s2*s1/S^2+2*s1^3/S^3)+3*(3*e+/e^2+2*e+^3/e^3)+3*(12*x+/D^2+16*x+^3/D^3)"
    ]
    operator_statement: Literal["abs(D3f(u)[a,b,c])<=K3(R)*||a||X*||b||X*||c||X"]
    hessian_lipschitz_statement: Literal["||D2f(u)-D2f(v)||_(X->X*)<=K3(R)*||u-v||X"]
    enstrophy_minus: RationalIntervalEvidence
    dissipation_minus: RationalIntervalEvidence
    stretching_minus: RationalIntervalEvidence
    enstrophy_floor: ExactRational
    dissipation_floor: ExactRational
    stretching_floor: ExactRational
    denominator_floors_proved: Literal[True]
    k3: RationalIntervalEvidence
    k3_target: Literal[2439000]
    k3_target_proved: Literal[True]

    @model_validator(mode="after")
    def reconstructs_extended_ball(self) -> Self:
        if self.cubic_constant.as_fraction() != CUBIC_CONSTANT:
            raise ValueError("the cubic constant drifted")
        radii = (
            self.center_distance.as_fraction(),
            self.root_radius.as_fraction(),
            self.total_radius.as_fraction(),
        )
        if radii != (CENTER_DISTANCE, ROOT_RADIUS, TOTAL_RADIUS):
            raise ValueError("an extended-ball radius drifted")
        if CENTER_DISTANCE + ROOT_RADIUS != TOTAL_RADIUS:
            raise ValueError("the extended-ball radius identity failed")
        e_minus, d_minus, s_minus, k3 = _extended_d3_intervals()
        observed = (
            self.enstrophy_minus.as_interval(),
            self.dissipation_minus.as_interval(),
            self.stretching_minus.as_interval(),
            self.k3.as_interval(),
        )
        if observed != (e_minus, d_minus, s_minus, k3):
            raise ValueError("the extended D3 interval reconstruction drifted")
        floors = (
            self.enstrophy_floor.as_fraction(),
            self.dissipation_floor.as_fraction(),
            self.stretching_floor.as_fraction(),
        )
        if floors != (E_MINUS_FLOOR, D_MINUS_FLOOR, S_MINUS_FLOOR):
            raise ValueError("an extended denominator floor drifted")
        if not (
            e_minus[0] > E_MINUS_FLOOR and d_minus[0] > D_MINUS_FLOOR and s_minus[0] > S_MINUS_FLOOR
        ):
            raise ValueError("an extended denominator floor failed")
        if not k3[1] < K3_TARGET:
            raise ValueError("the extended K3 target failed")
        return self


class ResidualLedger(StrictCertificateModel):
    residual_space: Literal["K*_with_X_dual_norm"]
    b171_directed_upper: ExactRational
    target: ExactRational
    target_proved: Literal[True]

    @model_validator(mode="after")
    def exact_b171_endpoint_clears_target(self) -> Self:
        if self.b171_directed_upper.as_fraction() != EXPECTED_B171_RESIDUAL_UPPER:
            raise ValueError("the B171 exact residual endpoint drifted")
        if self.target.as_fraction() != DELTA_TARGET:
            raise ValueError("the residual target drifted")
        if not EXPECTED_B171_RESIDUAL_UPPER < DELTA_TARGET:
            raise ValueError("the residual target failed")
        return self


class RadiiLedger(StrictCertificateModel):
    signed_linearization: Literal["H0=-DF(0)=-D2f(v32)|K:K->K*_is_positive"]
    signed_inverse: Literal["DF(0)^-1=-H0^-1"]
    newton_map: Literal["T(h)=h-DF(0)^-1F(h)=h+H0^-1F(h)"]
    inverse_theorem: Literal["Lax-Milgram_on_K_gives_||H0^-1||_(K*->K)<=1/c0"]
    inverse_bound: ExactRational
    delta_target: ExactRational
    k3_target: Literal[2439000]
    y_target: ExactRational
    z2_target: ExactRational
    polynomial: Literal["p(r)=Y+(1/2)*Z2*r^2-r"]
    dimensional_polynomial: Literal["q(r)=(K3/2)*r^2-c0*r+delta"]
    two_y_z2: ExactRational
    dimensional_discriminant: ExactRational
    normalized_discriminant: ExactRational
    small_root_formula: Literal["r_minus=2*delta/(c0+sqrt(c0^2-2*K3*delta))"]
    root_lower: ExactRational
    root_upper: ExactRational
    lower_polynomial_value: ExactRational
    upper_polynomial_value: ExactRational
    root_bracket_proved: Literal[True]
    contraction_bound: ExactRational
    contraction_proved: Literal[True]
    fixed_slice_root_exists: Literal[True]
    fixed_slice_root_unique_in_ball: Literal[True]
    root_coercivity: ExactRational
    fixed_slice_local_coercivity_proved: Literal[True]

    @model_validator(mode="after")
    def reconstructs_radii_polynomial(self) -> Self:
        if self.inverse_bound.as_fraction() != INVERSE_BOUND:
            raise ValueError("the Lax-Milgram inverse bound drifted")
        if self.delta_target.as_fraction() != DELTA_TARGET:
            raise ValueError("the radii residual target drifted")
        if self.y_target.as_fraction() != Y_TARGET:
            raise ValueError("the radii Y target drifted")
        if self.z2_target.as_fraction() != Z2_TARGET:
            raise ValueError("the radii Z2 target drifted")
        if self.two_y_z2.as_fraction() != 2 * Y_TARGET * Z2_TARGET:
            raise ValueError("the radii 2YZ2 value drifted")
        dimensional = CENTER_COERCIVITY**2 - 2 * K3_TARGET * DELTA_TARGET
        normalized = 1 - 2 * Y_TARGET * Z2_TARGET
        if (
            self.dimensional_discriminant.as_fraction() != dimensional
            or dimensional != DIMENSIONAL_DISCRIMINANT
        ):
            raise ValueError("the dimensional discriminant drifted")
        if (
            self.normalized_discriminant.as_fraction() != normalized
            or normalized != NORMALIZED_DISCRIMINANT
        ):
            raise ValueError("the normalized discriminant drifted")
        lower = self.root_lower.as_fraction()
        upper = self.root_upper.as_fraction()
        if (lower, upper) != (Y_TARGET, ROOT_RADIUS):
            raise ValueError("the exact root bracket drifted")
        if self.lower_polynomial_value.as_fraction() != _radii_polynomial(lower):
            raise ValueError("the lower root-bracket sign value drifted")
        if self.upper_polynomial_value.as_fraction() != _radii_polynomial(upper):
            raise ValueError("the upper root-bracket sign value drifted")
        if not _radii_polynomial(lower) > 0 > _radii_polynomial(upper):
            raise ValueError("the root-bracket signs failed")
        if self.contraction_bound.as_fraction() != K3_TARGET * upper / CENTER_COERCIVITY:
            raise ValueError("the contraction bound drifted")
        if not self.contraction_bound.as_fraction() < 1:
            raise ValueError("the contraction gate failed")
        expected_root_coercivity = CENTER_COERCIVITY - K3_TARGET * upper
        if self.root_coercivity.as_fraction() != expected_root_coercivity:
            raise ValueError("the root coercivity drifted")
        if not expected_root_coercivity > 0:
            raise ValueError("the fixed-slice root coercivity failed")
        return self


class WardLedger(StrictCertificateModel):
    raw_generators: Literal["Gamma_raw(w)=(w,partial_1*w,partial_2*w,partial_3*w)"]
    center_rank_statement: Literal["sigma_min(B*Gamma_raw(v12))>1/2"]
    center_sigma_lower: ExactRational
    perturbation_statement: Literal["||B*(Gamma_raw(w)-Gamma_raw(v12))||2<=sqrt(2)*||w-v12||X"]
    total_radius: ExactRational
    sqrt_two_strict_upper: ExactRational
    perturbation_upper: ExactRational
    remaining_sigma_lower: ExactRational
    actual_root_ward_matrix_invertible: Literal[True]

    @model_validator(mode="after")
    def reconstructs_actual_root_rank(self) -> Self:
        if self.center_sigma_lower.as_fraction() != WARD_CENTER_SIGMA_LOWER:
            raise ValueError("the center Ward singular-value target drifted")
        if self.total_radius.as_fraction() != TOTAL_RADIUS:
            raise ValueError("the Ward perturbation radius drifted")
        if self.sqrt_two_strict_upper.as_fraction() != SQRT_TWO_UPPER:
            raise ValueError("the square-root-of-two upper bound drifted")
        if not Fraction(2) < SQRT_TWO_UPPER**2:
            raise ValueError("the square-root-of-two comparison failed")
        perturbation = SQRT_TWO_UPPER * TOTAL_RADIUS
        if self.perturbation_upper.as_fraction() != perturbation:
            raise ValueError("the Ward perturbation upper bound drifted")
        gap = WARD_CENTER_SIGMA_LOWER - perturbation
        if self.remaining_sigma_lower.as_fraction() != gap or gap != WARD_SIGMA_GAP:
            raise ValueError("the actual-root Ward singular-value gap drifted")
        if not gap > 0:
            raise ValueError("the actual-root Ward matrix may be singular")
        return self


class StationarityLedger(StrictCertificateModel):
    annihilator_identity: Literal["ann(K)=ran(B_prime)_in_X*"]
    b_surjective_from_x_star_orthonormal_rows: Literal[True]
    restricted_root_equation: Literal["DlogTheta(w)|K=0"]
    multiplier_representation: Literal["DlogTheta(w)=B_prime*lambda_in_X*"]
    fixed_rows_are_unit_modes: Literal[True]
    b_prime_lambda_x_star_norm: Literal["||B_prime*lambda||X*=|lambda|2"]
    b_prime_lambda_e_star_norm: Literal["||B_prime*lambda||E*=|lambda|2"]
    lambda_h2_bound: Literal["|lambda|2<=4*C_S/abs(S)+3*sqrt(2*e)/e+6/sqrt(D)"]
    ward_identity_used_in_lambda_bound: Literal[False]
    noncircular_bootstrap: Literal[
        "B169_H2_multiplier_bound_then_forced_H2_to_H3_before_translation_Ward"
    ]
    amplitude_euler_identity: Literal["DlogTheta(w)[w]=0"]
    translation_differentiability: Literal["w_in_H3_implies_partial_j*w_in_H2"]
    translation_ward_identities: Literal["DlogTheta(w)[partial_j*w]=0_for_j=1,2,3"]
    ward_multiplier_equation: Literal["(B*Gamma_raw(w))^T*lambda=0"]
    multiplier_eliminated: Literal[True]
    full_stationary_equation: Literal["DlogTheta(w)=0_in_X*"]
    proof_order: tuple[
        Literal["restricted_root"],
        Literal["annihilator_multiplier"],
        Literal["noncircular_B169_bootstrap"],
        Literal["amplitude_and_translation_Ward"],
        Literal["actual_root_Ward_rank"],
        Literal["multiplier_zero"],
    ]


class TruthBoundary(StrictCertificateModel):
    exact_stationary_shape_exists: Literal[True]
    fixed_slice_root_unique_in_certified_ball: Literal[True]
    fixed_slice_local_coercivity_certified: Literal[True]
    full_stationary_shape_equation_certified: Literal[True]
    ward_multiplier_elimination_certified: Literal[True]
    quotient_local_maximality_certified: Literal[False]
    global_maximality_certified: Literal[False]
    sharp_constant_certified: Literal[False]
    navier_stokes_stationary_solution_certified: Literal[False]
    navier_stokes_trajectory_theorem_proved: Literal[False]
    nse_regularity_proved: Literal[False]
    clay_problem_solved: Literal[False]
    verdict: Literal["ONE_EXACT_FULL_STATIONARY_SHAPE_ROOT"]


class MathematicalPayload(StrictCertificateModel):
    source: SourceLedger
    spaces: FunctionSpaceLedger
    schur: SchurLedger
    transfer: TransferLedger
    d3: D3Ledger
    residual: ResidualLedger
    radii: RadiiLedger
    ward: WardLedger
    stationarity: StationarityLedger
    truth: TruthBoundary


class B175StationaryShapeRootCertificate(StrictCertificateModel):
    schema_version: Literal["b175-exact-stationary-shape-root-v1"]
    source: SourceLedger
    spaces: FunctionSpaceLedger
    schur: SchurLedger
    transfer: TransferLedger
    d3: D3Ledger
    residual: ResidualLedger
    radii: RadiiLedger
    ward: WardLedger
    stationarity: StationarityLedger
    truth: TruthBoundary
    mathematical_sha256: Sha256Digest

    @model_validator(mode="after")
    def mathematical_digest_reconstructs(self) -> Self:
        payload = MathematicalPayload(
            source=self.source,
            spaces=self.spaces,
            schur=self.schur,
            transfer=self.transfer,
            d3=self.d3,
            residual=self.residual,
            radii=self.radii,
            ward=self.ward,
            stationarity=self.stationarity,
            truth=self.truth,
        )
        if self.mathematical_sha256 != _mathematical_digest(payload):
            raise ValueError("the B175 mathematical digest drifted")
        return self


class EvidenceArtifact(StrictCertificateModel):
    role: EvidenceRole
    path: ArtifactPath
    sha256: Sha256Digest


class B175EvidenceSummary(StrictCertificateModel):
    schema_version: Literal["b175-exact-stationary-shape-root-summary-v1"]
    scope: Literal["one_full_stationary_shape_and_fixed_slice_local_coercivity"]
    artifacts: tuple[
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
    ]
    mathematical_sha256: Sha256Digest
    center_coercivity: Literal["1667/20000"]
    root_radius: Literal["3/250000000000"]
    extended_radius: Literal["1917/1000000000000"]
    truth_boundary: TruthBoundary

    @model_validator(mode="after")
    def evidence_roles_are_exact(self) -> Self:
        expected = (
            ("python_source", "src/ns_persistence/certification/stationary_shape_root.py"),
            ("proof", "proofs/b175-exact-stationary-shape-root.md"),
            (
                "evidence_readme",
                "research/runs/b175-exact-stationary-shape-root/README.md",
            ),
            (
                "certificate",
                "research/runs/b175-exact-stationary-shape-root/b175-exact-stationary-shape-root.json",
            ),
        )
        if tuple((row.role, row.path) for row in self.artifacts) != expected:
            raise ValueError("the B175 evidence artifact set drifted")
        return self


class _B168Multiplier(DependencyProjectionModel):
    upper_numerator: Literal[47638013]
    upper_denominator: Literal[45200000]
    partial_exact_multiplier_theorem_proved: Literal[True]


class _B168Truth(DependencyProjectionModel):
    stationary_existence_certified: Literal[False]
    nse_regularity_proved: Literal[False]
    clay_problem_solved: Literal[False]
    verdict: Literal["PARTIAL_EXACT_MULTIPLIER_ONLY"]


class _B168Certificate(DependencyProjectionModel):
    schema_version: Literal["b168-directed-tail-multiplier-v1"]
    multiplier: _B168Multiplier
    truth_boundary: _B168Truth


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
    radius = (Fraction(0), TOTAL_RADIUS)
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


def _radii_polynomial(radius: Fraction) -> Fraction:
    return Fraction(K3_TARGET, 2) * radius * radius - CENTER_COERCIVITY * radius + DELTA_TARGET


def _mathematical_digest(payload: MathematicalPayload) -> str:
    return hashlib.sha256(payload.model_dump_json().encode()).hexdigest()


def dependency_artifacts(root: Path) -> tuple[DependencyArtifact, ...]:
    rows: list[DependencyArtifact] = []
    for role, relative_path, expected_sha256 in EXPECTED_DEPENDENCIES:
        path = root / relative_path
        if not path.is_file():
            raise FileNotFoundError(f"required B175 dependency is missing: {relative_path}")
        if expected_sha256 == UNAPPROVED_SHA256:
            raise ValueError(f"required B175 dependency is not approved: {relative_path}")
        observed_sha256 = sha256(path)
        if observed_sha256 != expected_sha256:
            raise ValueError(f"required B175 dependency drifted: {relative_path}")
        rows.append(
            DependencyArtifact(
                role=role,
                path=relative_path,
                sha256=observed_sha256,
            )
        )
    return tuple(rows)


def _dependency_path(root: Path, role: DependencyRole) -> Path:
    for expected_role, relative_path, _ in EXPECTED_DEPENDENCIES:
        if expected_role == role:
            return root / relative_path
    raise ValueError(f"unknown B175 dependency role: {role}")


def _validate_dependency_semantics(root: Path) -> None:
    b168 = _B168Certificate.model_validate_json(
        _dependency_path(root, "b168_certificate").read_text(),
        strict=True,
    )
    b169 = ForcedRegularityCertificate.model_validate_json(
        _dependency_path(root, "b169_certificate").read_text(),
        strict=True,
    )
    b170 = B170CanonicalCenterBridgeCertificate.model_validate_json(
        _dependency_path(root, "b170_certificate").read_text(),
        strict=True,
    )
    b171 = B171ExactRestrictedResidualCertificate.model_validate_json(
        _dependency_path(root, "b171_certificate").read_text(),
        strict=True,
    )
    b172 = B172ExactLowBlockCertificate.model_validate_json(
        _dependency_path(root, "b172_certificate").read_text(),
        strict=True,
    )
    b173 = B173ExactLowCollarCertificate.model_validate_json(
        _dependency_path(root, "b173_certificate").read_text(),
        strict=True,
    )
    b174 = B174TailCoercivityCertificate.model_validate_json(
        _dependency_path(root, "b174_certificate").read_text(),
        strict=True,
    )
    if not b168.multiplier.partial_exact_multiplier_theorem_proved:
        raise ValueError("B168 is not approved for B175")
    if not b169.truth_boundary.analytic_forced_bootstrap_closed:
        raise ValueError("B169 is not approved for B175")
    if not b170.ward.sigma_min_strictly_above_one_half:
        raise ValueError("B170 does not provide the required Ward rank")
    _validate_b170_distance_semantics(b170)
    if b170.transfer.transfer_target.as_fraction() != TRANSFER_UPPER:
        raise ValueError("B170 does not provide the required center transfer")
    if not b171.truth.exact_finite_restricted_residual_certified:
        raise ValueError("B171 is not approved for B175")
    if b171.precision[-1].restricted_x_star.upper.as_fraction() != EXPECTED_B171_RESIDUAL_UPPER:
        raise ValueError("the B171 exact residual endpoint drifted")
    if b172.coercivity.final_low_block_coercivity_lower.as_fraction() != LOW_COERCIVITY:
        raise ValueError("B172 does not provide the required low coercivity")
    if b173.total.total_cross_upper.as_fraction() != CROSS_NORM:
        raise ValueError("B173 does not provide the required cross norm")
    if b174.coercivity.target.as_fraction() != TAIL_COERCIVITY:
        raise ValueError("B174 does not provide the required tail coercivity")


def _validate_b170_distance_semantics(certificate: B170CanonicalCenterBridgeCertificate) -> None:
    if certificate.distance.target.as_fraction() != CENTER_DISTANCE:
        raise ValueError("B170 does not provide the required strict center-distance target")
    if not certificate.distance.strict_target_proved:
        raise ValueError("B170 does not prove the strict center-distance target")


def _spaces_ledger() -> FunctionSpaceLedger:
    return FunctionSpaceLedger(
        torus="T3=(R/(2*pi*Z))^3",
        field_class="real_mean_zero_divergence_free",
        x_space="X=dot_H2",
        x_norm="||h||_X^2=(h,Lambda*h)_E",
        coordinate_formula="x_(k,j)=sqrt(2)*|k|^2*p_(k,j)",
        b_map="B:X->R4=four_fixed_X_coordinate_evaluations",
        k_space="K=ker(B)_in_X",
        k_dual="K*=continuous_dual_of_K_with_X_norm",
        residual_map="F(h)=DlogTheta(v32+h)|K_in_K*",
        hessian_map="DF(h)=D2logTheta(v32+h)|K:K->K*",
        fixed_rows=(
            SemanticCoordinate(mode=(0, 0, 1), component=0, rho12_index=0, rho32_index=0),
            SemanticCoordinate(mode=(0, 1, 0), component=2, rho12_index=90, rho32_index=250),
            SemanticCoordinate(
                mode=(1, 0, 0),
                component=1,
                rho12_index=1745,
                rho32_index=12817,
            ),
            SemanticCoordinate(
                mode=(1, 0, 0),
                component=0,
                rho12_index=1744,
                rho32_index=12816,
            ),
        ),
        wrong_container_indices_forbidden=True,
    )


def schur_ledger() -> SchurLedger:
    return SchurLedger(
        block_matrix="[[cL,-beta],[-beta,cT]]",
        quadratic_form="cL*||l||X^2-2*beta*||l||X*||t||X+cT*||t||X^2",
        low_coercivity=ExactRational.from_fraction(LOW_COERCIVITY),
        cross_norm=ExactRational.from_fraction(CROSS_NORM),
        tail_coercivity=ExactRational.from_fraction(TAIL_COERCIVITY),
        determinant=ExactRational.from_fraction(SCHUR_DETERMINANT),
        eigenvalue_formula="mu12=37/125-sqrt(10809)/500",
        radicand=ExactRational.from_fraction(SCHUR_RADICAND),
        trace_half=ExactRational.from_fraction(SCHUR_TRACE_HALF),
        sqrt_numerator=SCHUR_SQRT_NUMERATOR,
        sqrt_integer_upper=SCHUR_SQRT_INTEGER_UPPER,
        rational_lower=ExactRational.from_fraction(SCHUR_RATIONAL_LOWER),
        rational_lower_proved=True,
    )


def transfer_ledger() -> TransferLedger:
    return TransferLedger(
        center_transfer=ExactRational.from_fraction(TRANSFER_UPPER),
        transfer_statement="||D2f(v32)-D2f(v12)||_(X->X*)<eta",
        subtraction_count=1,
        center_coercivity=ExactRational.from_fraction(CENTER_COERCIVITY),
        center_coercivity_formula="c0=11/125-93/20000=1667/20000",
        center_coercivity_exceeds_one_twelfth=True,
    )


def d3_ledger() -> D3Ledger:
    e_minus, d_minus, s_minus, k3 = _extended_d3_intervals()
    return D3Ledger(
        cubic_constant=ExactRational.from_fraction(CUBIC_CONSTANT),
        center_distance=ExactRational.from_fraction(CENTER_DISTANCE),
        root_radius=ExactRational.from_fraction(ROOT_RADIUS),
        total_radius=ExactRational.from_fraction(TOTAL_RADIUS),
        radius_identity="R=epsilon+r0=1917/1000000000000",
        stable_stretching_loss="Ccub*(3*D*R+3*sqrt(D)*R^2+R^3)",
        third_derivative_formula=(
            "K3=4*(s3/S+3*s2*s1/S^2+2*s1^3/S^3)+3*(3*e+/e^2+2*e+^3/e^3)+3*(12*x+/D^2+16*x+^3/D^3)"
        ),
        operator_statement="abs(D3f(u)[a,b,c])<=K3(R)*||a||X*||b||X*||c||X",
        hessian_lipschitz_statement=("||D2f(u)-D2f(v)||_(X->X*)<=K3(R)*||u-v||X"),
        enstrophy_minus=RationalIntervalEvidence.from_interval(e_minus),
        dissipation_minus=RationalIntervalEvidence.from_interval(d_minus),
        stretching_minus=RationalIntervalEvidence.from_interval(s_minus),
        enstrophy_floor=ExactRational.from_fraction(E_MINUS_FLOOR),
        dissipation_floor=ExactRational.from_fraction(D_MINUS_FLOOR),
        stretching_floor=ExactRational.from_fraction(S_MINUS_FLOOR),
        denominator_floors_proved=True,
        k3=RationalIntervalEvidence.from_interval(k3),
        k3_target=K3_TARGET,
        k3_target_proved=True,
    )


def residual_ledger() -> ResidualLedger:
    return ResidualLedger(
        residual_space="K*_with_X_dual_norm",
        b171_directed_upper=ExactRational.from_fraction(EXPECTED_B171_RESIDUAL_UPPER),
        target=ExactRational.from_fraction(DELTA_TARGET),
        target_proved=True,
    )


def radii_ledger() -> RadiiLedger:
    return RadiiLedger(
        signed_linearization="H0=-DF(0)=-D2f(v32)|K:K->K*_is_positive",
        signed_inverse="DF(0)^-1=-H0^-1",
        newton_map="T(h)=h-DF(0)^-1F(h)=h+H0^-1F(h)",
        inverse_theorem="Lax-Milgram_on_K_gives_||H0^-1||_(K*->K)<=1/c0",
        inverse_bound=ExactRational.from_fraction(INVERSE_BOUND),
        delta_target=ExactRational.from_fraction(DELTA_TARGET),
        k3_target=K3_TARGET,
        y_target=ExactRational.from_fraction(Y_TARGET),
        z2_target=ExactRational.from_fraction(Z2_TARGET),
        polynomial="p(r)=Y+(1/2)*Z2*r^2-r",
        dimensional_polynomial="q(r)=(K3/2)*r^2-c0*r+delta",
        two_y_z2=ExactRational.from_fraction(TWO_Y_Z2),
        dimensional_discriminant=ExactRational.from_fraction(DIMENSIONAL_DISCRIMINANT),
        normalized_discriminant=ExactRational.from_fraction(NORMALIZED_DISCRIMINANT),
        small_root_formula="r_minus=2*delta/(c0+sqrt(c0^2-2*K3*delta))",
        root_lower=ExactRational.from_fraction(Y_TARGET),
        root_upper=ExactRational.from_fraction(ROOT_RADIUS),
        lower_polynomial_value=ExactRational.from_fraction(LOWER_POLYNOMIAL_VALUE),
        upper_polynomial_value=ExactRational.from_fraction(UPPER_POLYNOMIAL_VALUE),
        root_bracket_proved=True,
        contraction_bound=ExactRational.from_fraction(CONTRACTION_BOUND),
        contraction_proved=True,
        fixed_slice_root_exists=True,
        fixed_slice_root_unique_in_ball=True,
        root_coercivity=ExactRational.from_fraction(ROOT_COERCIVITY),
        fixed_slice_local_coercivity_proved=True,
    )


def ward_ledger() -> WardLedger:
    return WardLedger(
        raw_generators="Gamma_raw(w)=(w,partial_1*w,partial_2*w,partial_3*w)",
        center_rank_statement="sigma_min(B*Gamma_raw(v12))>1/2",
        center_sigma_lower=ExactRational.from_fraction(WARD_CENTER_SIGMA_LOWER),
        perturbation_statement=("||B*(Gamma_raw(w)-Gamma_raw(v12))||2<=sqrt(2)*||w-v12||X"),
        total_radius=ExactRational.from_fraction(TOTAL_RADIUS),
        sqrt_two_strict_upper=ExactRational.from_fraction(SQRT_TWO_UPPER),
        perturbation_upper=ExactRational.from_fraction(WARD_PERTURBATION_UPPER),
        remaining_sigma_lower=ExactRational.from_fraction(WARD_SIGMA_GAP),
        actual_root_ward_matrix_invertible=True,
    )


def _stationarity_ledger() -> StationarityLedger:
    return StationarityLedger(
        annihilator_identity="ann(K)=ran(B_prime)_in_X*",
        b_surjective_from_x_star_orthonormal_rows=True,
        restricted_root_equation="DlogTheta(w)|K=0",
        multiplier_representation="DlogTheta(w)=B_prime*lambda_in_X*",
        fixed_rows_are_unit_modes=True,
        b_prime_lambda_x_star_norm="||B_prime*lambda||X*=|lambda|2",
        b_prime_lambda_e_star_norm="||B_prime*lambda||E*=|lambda|2",
        lambda_h2_bound="|lambda|2<=4*C_S/abs(S)+3*sqrt(2*e)/e+6/sqrt(D)",
        ward_identity_used_in_lambda_bound=False,
        noncircular_bootstrap=(
            "B169_H2_multiplier_bound_then_forced_H2_to_H3_before_translation_Ward"
        ),
        amplitude_euler_identity="DlogTheta(w)[w]=0",
        translation_differentiability="w_in_H3_implies_partial_j*w_in_H2",
        translation_ward_identities="DlogTheta(w)[partial_j*w]=0_for_j=1,2,3",
        ward_multiplier_equation="(B*Gamma_raw(w))^T*lambda=0",
        multiplier_eliminated=True,
        full_stationary_equation="DlogTheta(w)=0_in_X*",
        proof_order=(
            "restricted_root",
            "annihilator_multiplier",
            "noncircular_B169_bootstrap",
            "amplitude_and_translation_Ward",
            "actual_root_Ward_rank",
            "multiplier_zero",
        ),
    )


def _truth_boundary() -> TruthBoundary:
    return TruthBoundary(
        exact_stationary_shape_exists=True,
        fixed_slice_root_unique_in_certified_ball=True,
        fixed_slice_local_coercivity_certified=True,
        full_stationary_shape_equation_certified=True,
        ward_multiplier_elimination_certified=True,
        quotient_local_maximality_certified=False,
        global_maximality_certified=False,
        sharp_constant_certified=False,
        navier_stokes_stationary_solution_certified=False,
        navier_stokes_trajectory_theorem_proved=False,
        nse_regularity_proved=False,
        clay_problem_solved=False,
        verdict="ONE_EXACT_FULL_STATIONARY_SHAPE_ROOT",
    )


def build_b175_stationary_shape_root(root: Path) -> B175StationaryShapeRootCertificate:
    dependencies = dependency_artifacts(root)
    _validate_dependency_semantics(root)
    source = SourceLedger(
        dependencies=dependencies,
        every_dependency_hash_approved=True,
        dependencies_revalidated_from_frozen_bytes=True,
    )
    payload = MathematicalPayload(
        source=source,
        spaces=_spaces_ledger(),
        schur=schur_ledger(),
        transfer=transfer_ledger(),
        d3=d3_ledger(),
        residual=residual_ledger(),
        radii=radii_ledger(),
        ward=ward_ledger(),
        stationarity=_stationarity_ledger(),
        truth=_truth_boundary(),
    )
    return B175StationaryShapeRootCertificate(
        schema_version="b175-exact-stationary-shape-root-v1",
        source=payload.source,
        spaces=payload.spaces,
        schur=payload.schur,
        transfer=payload.transfer,
        d3=payload.d3,
        residual=payload.residual,
        radii=payload.radii,
        ward=payload.ward,
        stationarity=payload.stationarity,
        truth=payload.truth,
        mathematical_sha256=_mathematical_digest(payload),
    )


def _relative(path: Path, root: Path) -> str:
    return path.resolve().relative_to(root.resolve()).as_posix()


def build_b175_summary(
    root: Path,
    proof_path: Path,
    evidence_readme_path: Path,
    certificate_path: Path,
) -> B175EvidenceSummary:
    certificate = B175StationaryShapeRootCertificate.model_validate_json(
        certificate_path.read_text(),
        strict=True,
    )
    module_path = Path(__file__).resolve()
    artifacts = (
        EvidenceArtifact(
            role="python_source",
            path=_relative(module_path, root),
            sha256=sha256(module_path),
        ),
        EvidenceArtifact(
            role="proof",
            path=_relative(proof_path, root),
            sha256=sha256(proof_path),
        ),
        EvidenceArtifact(
            role="evidence_readme",
            path=_relative(evidence_readme_path, root),
            sha256=sha256(evidence_readme_path),
        ),
        EvidenceArtifact(
            role="certificate",
            path=_relative(certificate_path, root),
            sha256=sha256(certificate_path),
        ),
    )
    return B175EvidenceSummary(
        schema_version="b175-exact-stationary-shape-root-summary-v1",
        scope="one_full_stationary_shape_and_fixed_slice_local_coercivity",
        artifacts=artifacts,
        mathematical_sha256=certificate.mathematical_sha256,
        center_coercivity="1667/20000",
        root_radius="3/250000000000",
        extended_radius="1917/1000000000000",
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
        certificate = build_b175_stationary_shape_root(arguments.root)
        arguments.output.write_text(certificate.model_dump_json(indent=2) + "\n")
        return
    summary = build_b175_summary(
        arguments.root,
        arguments.proof,
        arguments.evidence_readme,
        arguments.certificate,
    )
    arguments.output.write_text(summary.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
