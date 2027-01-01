from __future__ import annotations

import argparse
import hashlib
import logging
from fractions import Fraction
from pathlib import Path
from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, model_validator

from ns_persistence.certification import b227_point_layer_resonance as b227
from ns_persistence.types import Sha256Digest

type ExactScalar = Fraction
type ExactComplex = tuple[ExactScalar, ExactScalar]
type ExactVector = tuple[ExactComplex, ExactComplex, ExactComplex]
type FullFourierMode = tuple[
    b227.SignedInteger,
    b227.SignedInteger,
    b227.SignedInteger,
]
type ScalarFourierSeries = dict[FullFourierMode, ExactComplex]
type VectorFourierSeries = dict[FullFourierMode, ExactVector]

ROOT = Path(__file__).resolve().parents[3]
PLAN_PATH = ROOT / "research/b257-minimal-poloidal-flux-factorization-plan.md"
PROOF_PATH = ROOT / "proofs/drafts/b257-minimal-poloidal-flux-factorization.md"
B208_PROOF_PATH = ROOT / "proofs/b208-shear-kernel-rigidity.md"
B255_PROOF_PATH = ROOT / "proofs/drafts/b255-centered-source-residual-audit.md"
B255_REPORT_PATH = ROOT / "research/runs/b255-centered-source-residual-audit/b255-report.json"
B256_PROOF_PATH = ROOT / "proofs/drafts/b256-horizontal-mean-source-provenance.md"
B256_SOURCE_PATH = (
    ROOT
    / "src/ns_persistence/certification/b256_horizontal_mean_source_provenance.py"
)
B256_REPORT_PATH = (
    ROOT / "research/runs/b256-horizontal-mean-source-provenance/b256-report.json"
)
REPORT_PATH = (
    ROOT / "research/runs/b257-minimal-poloidal-flux-factorization/b257-report.json"
)

PLAN_SHA256: Sha256Digest = "05cc9af8c042c61f44b36eef51e7d5b449d32f0af43010e3e607ad4392412bb6"
PROOF_SHA256: Sha256Digest = "5ee5a91f04b3d06fba0ae7dd63698ca2cdd10d90a66b6b934eb5faca2be9e0fa"
B208_PROOF_SHA256: Sha256Digest = (
    "0b009aa3b9f58a27784d53990ad5d5b7d1057e591ffc0a75ae413519092ad439"
)
B255_PROOF_SHA256: Sha256Digest = (
    "cdeb554717eacd377d843a98bcc2bd8f6a1c6a104fca0b434341da7ad020800b"
)
B255_REPORT_SHA256: Sha256Digest = (
    "3e0ecf98aeb35463e2a7ba1eefc81360dd1ef47a462688e12049c8339c34dfba"
)
B256_PROOF_SHA256: Sha256Digest = (
    "77d82700809a3065fb56bf55313345bcd566fb1578288d3cebcef8d02494b099"
)
B256_SOURCE_SHA256: Sha256Digest = (
    "e278900ee0ae04579d10841fd6bee12daeb379474561f09573903ffae856b588"
)
B256_REPORT_SHA256: Sha256Digest = (
    "05986c347205007f7be2627102316cb871baeaa9c4f03b52fb6ba1fb9aabb355"
)
PAYLOAD_SHA256: Sha256Digest = "9351d3aa74e3b7b3bb2d8cbaf8f85da73da2646b0fda0b694718a963207bd00e"

EXACT_BETA = Fraction(1, 10**8)
AMPLITUDE_SQUARED = Fraction(27, 1_600_000_000)
AMPLITUDE_SQUARED_OVER_BETA = Fraction(27, 16)
ZERO_COMPLEX: ExactComplex = (Fraction(), Fraction())
ZERO_VECTOR: ExactVector = (ZERO_COMPLEX, ZERO_COMPLEX, ZERO_COMPLEX)
IMAGINARY_UNIT: ExactComplex = (Fraction(), Fraction(1))
POSITIVE_STREAMFUNCTION_MODES: tuple[
    FullFourierMode,
    FullFourierMode,
    FullFourierMode,
] = ((1, 0, 0), (1, 0, 1), (1, 0, 2))
SIGNED_VELOCITY_SUPPORT: tuple[
    FullFourierMode,
    FullFourierMode,
    FullFourierMode,
    FullFourierMode,
    FullFourierMode,
    FullFourierMode,
] = (
    (-1, 0, -2),
    (-1, 0, -1),
    (-1, 0, 0),
    (1, 0, 0),
    (1, 0, 1),
    (1, 0, 2),
)
POSITIVE_OUTPUT_MODES: tuple[
    FullFourierMode,
    FullFourierMode,
    FullFourierMode,
    FullFourierMode,
    FullFourierMode,
] = ((0, 0, 1), (0, 0, 2), (2, 0, 1), (2, 0, 2), (2, 0, 3))
PROJECTED_OUTPUT_SUPPORT: tuple[
    FullFourierMode,
    FullFourierMode,
    FullFourierMode,
    FullFourierMode,
    FullFourierMode,
    FullFourierMode,
    FullFourierMode,
    FullFourierMode,
    FullFourierMode,
    FullFourierMode,
] = (
    (-2, 0, -3),
    (-2, 0, -2),
    (-2, 0, -1),
    (0, 0, -2),
    (0, 0, -1),
    (0, 0, 1),
    (0, 0, 2),
    (2, 0, 1),
    (2, 0, 2),
    (2, 0, 3),
)
COLLATERAL_OUTPUT_SUPPORT: tuple[
    FullFourierMode,
    FullFourierMode,
    FullFourierMode,
    FullFourierMode,
    FullFourierMode,
    FullFourierMode,
] = (
    (-2, 0, -3),
    (-2, 0, -2),
    (-2, 0, -1),
    (2, 0, 1),
    (2, 0, 2),
    (2, 0, 3),
)
ABSENT_OUTPUT_MODES: tuple[
    FullFourierMode,
    FullFourierMode,
    FullFourierMode,
] = ((0, 0, 0), (2, 0, 0), (2, 0, 4))
LINEAR_WITNESS_MODE: FullFourierMode = (1, 0, 4)
LOGGER = logging.getLogger(__name__)


def _complex_add(left: ExactComplex, right: ExactComplex) -> ExactComplex:
    return left[0] + right[0], left[1] + right[1]


def _complex_negate(value: ExactComplex) -> ExactComplex:
    return -value[0], -value[1]


def _complex_conjugate(value: ExactComplex) -> ExactComplex:
    return value[0], -value[1]


def _complex_multiply(left: ExactComplex, right: ExactComplex) -> ExactComplex:
    return (
        left[0] * right[0] - left[1] * right[1],
        left[0] * right[1] + left[1] * right[0],
    )


def _complex_scale(value: ExactComplex, factor: ExactScalar) -> ExactComplex:
    return value[0] * factor, value[1] * factor


def _vector_add(left: ExactVector, right: ExactVector) -> ExactVector:
    return (
        _complex_add(left[0], right[0]),
        _complex_add(left[1], right[1]),
        _complex_add(left[2], right[2]),
    )


def _vector_scale(value: ExactVector, factor: ExactComplex) -> ExactVector:
    return (
        _complex_multiply(value[0], factor),
        _complex_multiply(value[1], factor),
        _complex_multiply(value[2], factor),
    )


def _vector_fraction_scale(value: ExactVector, factor: ExactScalar) -> ExactVector:
    return (
        _complex_scale(value[0], factor),
        _complex_scale(value[1], factor),
        _complex_scale(value[2], factor),
    )


def _add_modes(left: FullFourierMode, right: FullFourierMode) -> FullFourierMode:
    return left[0] + right[0], left[1] + right[1], left[2] + right[2]


def _streamfunction_over_amplitude() -> ScalarFourierSeries:
    positive: ScalarFourierSeries = {
        (1, 0, 0): (Fraction(1), Fraction()),
        (1, 0, 1): (Fraction(-1, 6), Fraction(-1, 2)),
        (1, 0, 2): (Fraction(), Fraction(-1, 9)),
    }
    negative = {
        (-mode[0], -mode[1], -mode[2]): _complex_conjugate(value)
        for mode, value in positive.items()
    }
    return positive | negative


def _velocity_over_amplitude() -> VectorFourierSeries:
    velocity: VectorFourierSeries = {}
    for mode, streamfunction in _streamfunction_over_amplitude().items():
        streamwise = _complex_multiply(
            (Fraction(), Fraction(mode[2])),
            streamfunction,
        )
        vertical = _complex_multiply(
            (Fraction(), Fraction(-mode[0])),
            streamfunction,
        )
        velocity[mode] = streamwise, ZERO_COMPLEX, vertical
    return velocity


def _horizontal_flux_over_beta() -> ScalarFourierSeries:
    velocity = _velocity_over_amplitude()
    flux_over_amplitude_squared: ScalarFourierSeries = {}
    for left_mode, left_velocity in velocity.items():
        for right_mode, right_velocity in velocity.items():
            if left_mode[0] + right_mode[0] != 0:
                continue
            if left_mode[1] + right_mode[1] != 0:
                continue
            output_mode = _add_modes(left_mode, right_mode)
            product = _complex_multiply(left_velocity[0], right_velocity[2])
            flux_over_amplitude_squared[output_mode] = _complex_add(
                flux_over_amplitude_squared.get(output_mode, ZERO_COMPLEX),
                product,
            )
    return {
        mode: _complex_scale(value, AMPLITUDE_SQUARED_OVER_BETA)
        for mode, value in flux_over_amplitude_squared.items()
        if value != ZERO_COMPLEX
    }


def _raw_nonlinearity_over_beta() -> VectorFourierSeries:
    velocity = _velocity_over_amplitude()
    raw_over_amplitude_squared: VectorFourierSeries = {}
    for left_mode, left_velocity in velocity.items():
        for right_mode, right_velocity in velocity.items():
            output_mode = _add_modes(left_mode, right_mode)
            directional_factor = ZERO_COMPLEX
            for component, frequency in zip(
                left_velocity,
                right_mode,
                strict=True,
            ):
                directional_factor = _complex_add(
                    directional_factor,
                    _complex_scale(component, Fraction(frequency)),
                )
            advective_factor = _complex_multiply(
                IMAGINARY_UNIT,
                directional_factor,
            )
            raw_term = _vector_scale(
                right_velocity,
                _complex_negate(advective_factor),
            )
            raw_over_amplitude_squared[output_mode] = _vector_add(
                raw_over_amplitude_squared.get(output_mode, ZERO_VECTOR),
                raw_term,
            )
    return {
        mode: _vector_fraction_scale(value, AMPLITUDE_SQUARED_OVER_BETA)
        for mode, value in raw_over_amplitude_squared.items()
        if value != ZERO_VECTOR
    }


def _leray_project(mode: FullFourierMode, value: ExactVector) -> ExactVector:
    squared_norm = sum(frequency**2 for frequency in mode)
    if squared_norm == 0:
        return value
    mode_dot_value = ZERO_COMPLEX
    for frequency, component in zip(mode, value, strict=True):
        mode_dot_value = _complex_add(
            mode_dot_value,
            _complex_scale(component, Fraction(frequency)),
        )
    correction = tuple(
        _complex_scale(mode_dot_value, Fraction(frequency, squared_norm))
        for frequency in mode
    )
    return (
        _complex_add(value[0], _complex_negate(correction[0])),
        _complex_add(value[1], _complex_negate(correction[1])),
        _complex_add(value[2], _complex_negate(correction[2])),
    )


def _projected_nonlinearity_over_beta() -> VectorFourierSeries:
    return {
        mode: projected
        for mode, value in _raw_nonlinearity_over_beta().items()
        if (projected := _leray_project(mode, value)) != ZERO_VECTOR
    }


def _translated_base_modes() -> ScalarFourierSeries:
    return {
        (0, 0, -2): (Fraction(1, 2), Fraction()),
        (0, 0, -1): (Fraction(-1, 2), Fraction()),
        (0, 0, 1): (Fraction(-1, 2), Fraction()),
        (0, 0, 2): (Fraction(1, 2), Fraction()),
    }


def _linearized_euler_over_amplitude() -> VectorFourierSeries:
    velocity = _velocity_over_amplitude()
    raw: VectorFourierSeries = {}
    for base_mode, base_coefficient in _translated_base_modes().items():
        for velocity_mode, velocity_coefficient in velocity.items():
            output_mode = _add_modes(base_mode, velocity_mode)
            base_transport = _vector_scale(
                velocity_coefficient,
                _complex_multiply(
                    base_coefficient,
                    (Fraction(), Fraction(velocity_mode[0])),
                ),
            )
            base_derivative = _complex_multiply(
                (Fraction(), Fraction(base_mode[2])),
                base_coefficient,
            )
            shear_transport: ExactVector = (
                _complex_multiply(base_derivative, velocity_coefficient[2]),
                ZERO_COMPLEX,
                ZERO_COMPLEX,
            )
            inside_projection = _vector_add(base_transport, shear_transport)
            raw[output_mode] = _vector_add(
                raw.get(output_mode, ZERO_VECTOR),
                inside_projection,
            )
    return {
        mode: (
            _complex_negate(projected[0]),
            _complex_negate(projected[1]),
            _complex_negate(projected[2]),
        )
        for mode, value in raw.items()
        if (projected := _leray_project(mode, value)) != ZERO_VECTOR
    }


class _B257Model(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        validate_default=True,
        revalidate_instances="always",
    )


class ExactComplexEvidence(_B257Model):
    real: b227.ExactRational
    imaginary: b227.ExactRational

    @classmethod
    def from_exact(cls: type[Self], value: ExactComplex) -> Self:
        return cls(
            real=b227.ExactRational.from_fraction(value[0]),
            imaginary=b227.ExactRational.from_fraction(value[1]),
        )

    def as_exact(self: Self) -> ExactComplex:
        return self.real.as_fraction(), self.imaginary.as_fraction()


class ScalarModeEvidence(_B257Model):
    mode: FullFourierMode
    coefficient: ExactComplexEvidence


class VectorModeEvidence(_B257Model):
    mode: FullFourierMode
    streamwise: ExactComplexEvidence
    transverse: ExactComplexEvidence
    vertical: ExactComplexEvidence

    def as_exact(self: Self) -> ExactVector:
        return (
            self.streamwise.as_exact(),
            self.transverse.as_exact(),
            self.vertical.as_exact(),
        )


def _scalar_mode_evidence(
    series: ScalarFourierSeries,
) -> tuple[ScalarModeEvidence, ...]:
    return tuple(
        ScalarModeEvidence(
            mode=mode,
            coefficient=ExactComplexEvidence.from_exact(value),
        )
        for mode, value in sorted(series.items())
    )


def _vector_mode_evidence(
    series: VectorFourierSeries,
) -> tuple[VectorModeEvidence, ...]:
    return tuple(
        VectorModeEvidence(
            mode=mode,
            streamwise=ExactComplexEvidence.from_exact(value[0]),
            transverse=ExactComplexEvidence.from_exact(value[1]),
            vertical=ExactComplexEvidence.from_exact(value[2]),
        )
        for mode, value in sorted(series.items())
    )


def _positive_vector_mode_evidence(
    series: VectorFourierSeries,
) -> tuple[VectorModeEvidence, ...]:
    return _vector_mode_evidence(
        {mode: series[mode] for mode in POSITIVE_OUTPUT_MODES}
    )


class DependencyLedger(_B257Model):
    plan_sha256: Sha256Digest
    proof_sha256: Sha256Digest
    b208_proof_sha256: Sha256Digest
    b255_proof_sha256: Sha256Digest
    b255_report_sha256: Sha256Digest
    b256_proof_sha256: Sha256Digest
    b256_source_sha256: Sha256Digest
    b256_report_sha256: Sha256Digest

    @model_validator(mode="after")
    def dependencies_reconstruct(self: Self) -> Self:
        expected = (
            (PLAN_PATH, PLAN_SHA256, self.plan_sha256),
            (PROOF_PATH, PROOF_SHA256, self.proof_sha256),
            (B208_PROOF_PATH, B208_PROOF_SHA256, self.b208_proof_sha256),
            (B255_PROOF_PATH, B255_PROOF_SHA256, self.b255_proof_sha256),
            (B255_REPORT_PATH, B255_REPORT_SHA256, self.b255_report_sha256),
            (B256_PROOF_PATH, B256_PROOF_SHA256, self.b256_proof_sha256),
            (B256_SOURCE_PATH, B256_SOURCE_SHA256, self.b256_source_sha256),
            (B256_REPORT_PATH, B256_REPORT_SHA256, self.b256_report_sha256),
        )
        for path, frozen, recorded in expected:
            if recorded != frozen or hashlib.sha256(path.read_bytes()).hexdigest() != frozen:
                raise ValueError("the B257 dependency ledger drifted")
        return self


class CandidateEvidence(_B257Model):
    beta: b227.ExactRational
    amplitude_squared: b227.ExactRational
    amplitude: Literal["A=3*sqrt(3)/40000_positive"]
    streamfunction: Literal[
        "psi=A*(2*cos(x)-(1/3)*cos(x+z)+sin(x+z)+(2/9)*sin(x+2z))"
    ]
    velocity: Literal["w=(partial_z*psi,0,-partial_x*psi)"]
    positive_streamfunction_coefficients_over_amplitude: tuple[ScalarModeEvidence, ...]
    signed_velocity_support: tuple[
        FullFourierMode,
        FullFourierMode,
        FullFourierMode,
        FullFourierMode,
        FullFourierMode,
        FullFourierMode,
    ]
    real_mean_zero_and_pi_x_zero: Literal[True]
    divergence_free_mode_by_mode: Literal[True]

    @model_validator(mode="after")
    def candidate_reconstructs(self: Self) -> Self:
        if self.beta.as_fraction() != EXACT_BETA:
            raise ValueError("the B257 beta drifted")
        if self.amplitude_squared.as_fraction() != AMPLITUDE_SQUARED:
            raise ValueError("the B257 amplitude drifted")
        positive = {
            mode: value
            for mode, value in _streamfunction_over_amplitude().items()
            if mode[0] > 0
        }
        if self.positive_streamfunction_coefficients_over_amplitude != _scalar_mode_evidence(
            positive
        ):
            raise ValueError("the B257 streamfunction coefficients drifted")
        if self.signed_velocity_support != SIGNED_VELOCITY_SUPPORT:
            raise ValueError("the B257 velocity support drifted")
        for mode, velocity in _velocity_over_amplitude().items():
            divergence = ZERO_COMPLEX
            for frequency, component in zip(mode, velocity, strict=True):
                divergence = _complex_add(
                    divergence,
                    _complex_scale(component, Fraction(frequency)),
                )
            if divergence != ZERO_COMPLEX:
                raise ValueError("the B257 velocity is not divergence-free")
        return self


class FluxEvidence(_B257Model):
    target_scope: Literal["fixed_lambda_equals_5/2"]
    wronskian_identity: Literal["Pi_x(w1*w3)=(a*bprime-aprime*b)/2"]
    coefficient_formula: Literal[
        "F_hat(d)=-sum_(m-n=d)(m+n)*phi_m*conjugate(phi_n)"
    ]
    coefficients_over_beta: tuple[ScalarModeEvidence, ...]
    physical_profile: Literal[
        "Pi_(x,y)(w1*w3)=-49*beta/48-(3*beta/2)*sin(z)-(3*beta/4)*sin(2z)"
    ]
    differentiated_target: Literal[
        "-partial_z*Pi_(x,y)(w1*w3)=(3*beta/2)*(cos(z)+cos(2z))=beta*D_0*f"
    ]

    @model_validator(mode="after")
    def flux_reconstructs(self: Self) -> Self:
        if self.coefficients_over_beta != _scalar_mode_evidence(
            _horizontal_flux_over_beta()
        ):
            raise ValueError("the B257 flux coefficients drifted")
        return self


class QuadraticEvidence(_B257Model):
    raw_convention: Literal["N_raw(w)=-(w*grad)*w"]
    projected_convention: Literal["N(w)=Leray*N_raw(w)"]
    positive_raw_coefficients_over_beta: tuple[VectorModeEvidence, ...]
    positive_projected_coefficients_over_beta: tuple[VectorModeEvidence, ...]
    complete_projected_support: tuple[
        FullFourierMode,
        FullFourierMode,
        FullFourierMode,
        FullFourierMode,
        FullFourierMode,
        FullFourierMode,
        FullFourierMode,
        FullFourierMode,
        FullFourierMode,
        FullFourierMode,
    ]
    collateral_projected_support: tuple[
        FullFourierMode,
        FullFourierMode,
        FullFourierMode,
        FullFourierMode,
        FullFourierMode,
        FullFourierMode,
    ]
    explicitly_absent_modes: tuple[
        FullFourierMode,
        FullFourierMode,
        FullFourierMode,
    ]
    target_coefficients_equal_three_beta_over_four: Literal[True]

    @model_validator(mode="after")
    def quadratic_ledger_reconstructs(self: Self) -> Self:
        raw = _raw_nonlinearity_over_beta()
        projected = _projected_nonlinearity_over_beta()
        if self.positive_raw_coefficients_over_beta != _positive_vector_mode_evidence(raw):
            raise ValueError("the B257 raw convolution table drifted")
        if self.positive_projected_coefficients_over_beta != _positive_vector_mode_evidence(
            projected
        ):
            raise ValueError("the B257 projected convolution table drifted")
        if self.complete_projected_support != PROJECTED_OUTPUT_SUPPORT:
            raise ValueError("the B257 complete projected support drifted")
        if tuple(sorted(projected)) != PROJECTED_OUTPUT_SUPPORT:
            raise ValueError("the B257 projected support is incomplete")
        if self.collateral_projected_support != COLLATERAL_OUTPUT_SUPPORT:
            raise ValueError("the B257 collateral support drifted")
        if self.explicitly_absent_modes != ABSENT_OUTPUT_MODES:
            raise ValueError("the B257 absent-mode ledger drifted")
        for mode in ABSENT_OUTPUT_MODES:
            if mode in projected:
                raise ValueError("a B257 excluded output mode is present")
        target_coefficient = (Fraction(3, 4), Fraction())
        for mode in ((0, 0, -2), (0, 0, -1), (0, 0, 1), (0, 0, 2)):
            if projected[mode] != (target_coefficient, ZERO_COMPLEX, ZERO_COMPLEX):
                raise ValueError("the B257 target source coefficient drifted")
        return self


class MinimalityEvidence(_B257Model):
    scope: Literal[
        "finite_real_Fourier_fields_with_Pi_x_w_zero_counting_signed_full_3D_modes"
    ]
    horizontal_mean_frequency_rule: Literal[
        "for_xi_positive_representatives_vertical_outputs_lie_in_union_of_within_horizontal_group_difference_sets"
    ]
    at_most_two_positive_representatives_give_at_most_one_positive_frequency: Literal[
        True
    ]
    target_positive_frequency_count: Literal[2]
    positive_representative_lower_bound: Literal[3]
    signed_support_lower_bound: Literal[6]
    candidate_signed_support_count: Literal[6]
    minimal_norm_claimed: Literal[False]
    minimal_collateral_claimed: Literal[False]


class LinearBoundaryEvidence(_B257Model):
    translated_base: Literal["f=-cos(z)+cos(2z)"]
    witness_mode: FullFourierMode
    witness_coefficient_over_amplitude: VectorModeEvidence
    exact_witness: Literal[
        "DN(f*e1)w_hat(1,0,4)=i*A*(-4,0,1)/306=i*sqrt(3)*(-4,0,1)/4080000"
    ]
    self_interaction_has_no_streamwise_one_mode: Literal[True]
    bare_field_has_no_witness_mode: Literal[True]
    bare_candidate_stationary_for_any_scalar_lambda: Literal[False]
    arbitrary_extension_excluded: Literal[False]

    @model_validator(mode="after")
    def linear_witness_reconstructs(self: Self) -> Self:
        linearized = _linearized_euler_over_amplitude()
        expected = _vector_mode_evidence(
            {LINEAR_WITNESS_MODE: linearized[LINEAR_WITNESS_MODE]}
        )[0]
        if self.witness_mode != LINEAR_WITNESS_MODE:
            raise ValueError("the B257 linear witness mode drifted")
        if self.witness_coefficient_over_amplitude != expected:
            raise ValueError("the B257 linear witness coefficient drifted")
        if LINEAR_WITNESS_MODE in _projected_nonlinearity_over_beta():
            raise ValueError("the B257 self-interaction reaches the linear witness")
        return self


class TruthBoundary(_B257Model):
    exact_fixed_lambda_poloidal_flux_factorization_constructed: Literal[True]
    exact_fixed_lambda_target_reynolds_source_constructed: Literal[True]
    complete_self_interaction_enumerated: Literal[True]
    six_signed_mode_support_minimality_proved: Literal[True]
    bare_candidate_stationarity_excluded: Literal[True]
    arbitrary_compensating_extension_excluded: Literal[False]
    collateral_modes_closed: Literal[False]
    state_dependent_stationary_system_solved: Literal[False]
    planar_equations_solved: Literal[False]
    stationary_root_constructed: Literal[False]
    trajectory_controlled: Literal[False]
    navier_stokes_regularity_proved: Literal[False]
    clay_problem_solved: Literal[False]
    literature_novelty_claimed: Literal[False]


class B257Payload(_B257Model):
    dependencies: DependencyLedger
    candidate: CandidateEvidence
    flux: FluxEvidence
    quadratic: QuadraticEvidence
    minimality: MinimalityEvidence
    linear_boundary: LinearBoundaryEvidence
    truth: TruthBoundary


class B257MinimalPoloidalFluxFactorizationReport(_B257Model):
    schema_version: Literal["b257-minimal-poloidal-flux-factorization-v1"]
    verdict: Literal[
        "FIXED_LAMBDA_SIX_MODE_SOURCE_FACTORIZATION_AND_BARE_CANDIDATE_NO_GO_CERTIFIED"
    ]
    payload: B257Payload
    payload_sha256: Sha256Digest

    @model_validator(mode="after")
    def payload_digest_reconstructs(self: Self) -> Self:
        observed = hashlib.sha256(self.payload.model_dump_json().encode()).hexdigest()
        if observed != self.payload_sha256:
            raise ValueError("the B257 payload digest does not reconstruct")
        if observed != PAYLOAD_SHA256:
            raise ValueError("the B257 frozen payload identity drifted")
        return self


def _dependency_ledger() -> DependencyLedger:
    return DependencyLedger(
        plan_sha256=PLAN_SHA256,
        proof_sha256=PROOF_SHA256,
        b208_proof_sha256=B208_PROOF_SHA256,
        b255_proof_sha256=B255_PROOF_SHA256,
        b255_report_sha256=B255_REPORT_SHA256,
        b256_proof_sha256=B256_PROOF_SHA256,
        b256_source_sha256=B256_SOURCE_SHA256,
        b256_report_sha256=B256_REPORT_SHA256,
    )


def build_b257_minimal_poloidal_flux_factorization() -> (
    B257MinimalPoloidalFluxFactorizationReport
):
    positive_streamfunction = {
        mode: value
        for mode, value in _streamfunction_over_amplitude().items()
        if mode[0] > 0
    }
    raw = _raw_nonlinearity_over_beta()
    projected = _projected_nonlinearity_over_beta()
    linearized = _linearized_euler_over_amplitude()
    payload = B257Payload(
        dependencies=_dependency_ledger(),
        candidate=CandidateEvidence(
            beta=b227.ExactRational.from_fraction(EXACT_BETA),
            amplitude_squared=b227.ExactRational.from_fraction(AMPLITUDE_SQUARED),
            amplitude="A=3*sqrt(3)/40000_positive",
            streamfunction=(
                "psi=A*(2*cos(x)-(1/3)*cos(x+z)+sin(x+z)+(2/9)*sin(x+2z))"
            ),
            velocity="w=(partial_z*psi,0,-partial_x*psi)",
            positive_streamfunction_coefficients_over_amplitude=(
                _scalar_mode_evidence(positive_streamfunction)
            ),
            signed_velocity_support=SIGNED_VELOCITY_SUPPORT,
            real_mean_zero_and_pi_x_zero=True,
            divergence_free_mode_by_mode=True,
        ),
        flux=FluxEvidence(
            target_scope="fixed_lambda_equals_5/2",
            wronskian_identity="Pi_x(w1*w3)=(a*bprime-aprime*b)/2",
            coefficient_formula=(
                "F_hat(d)=-sum_(m-n=d)(m+n)*phi_m*conjugate(phi_n)"
            ),
            coefficients_over_beta=_scalar_mode_evidence(_horizontal_flux_over_beta()),
            physical_profile=(
                "Pi_(x,y)(w1*w3)=-49*beta/48-(3*beta/2)*sin(z)-(3*beta/4)*sin(2z)"
            ),
            differentiated_target=(
                "-partial_z*Pi_(x,y)(w1*w3)=(3*beta/2)*(cos(z)+cos(2z))=beta*D_0*f"
            ),
        ),
        quadratic=QuadraticEvidence(
            raw_convention="N_raw(w)=-(w*grad)*w",
            projected_convention="N(w)=Leray*N_raw(w)",
            positive_raw_coefficients_over_beta=_positive_vector_mode_evidence(raw),
            positive_projected_coefficients_over_beta=(
                _positive_vector_mode_evidence(projected)
            ),
            complete_projected_support=PROJECTED_OUTPUT_SUPPORT,
            collateral_projected_support=COLLATERAL_OUTPUT_SUPPORT,
            explicitly_absent_modes=ABSENT_OUTPUT_MODES,
            target_coefficients_equal_three_beta_over_four=True,
        ),
        minimality=MinimalityEvidence(
            scope=(
                "finite_real_Fourier_fields_with_Pi_x_w_zero_counting_signed_full_3D_modes"
            ),
            horizontal_mean_frequency_rule=(
                "for_xi_positive_representatives_vertical_outputs_lie_in_union_of_within_horizontal_group_difference_sets"
            ),
            at_most_two_positive_representatives_give_at_most_one_positive_frequency=(
                True
            ),
            target_positive_frequency_count=2,
            positive_representative_lower_bound=3,
            signed_support_lower_bound=6,
            candidate_signed_support_count=6,
            minimal_norm_claimed=False,
            minimal_collateral_claimed=False,
        ),
        linear_boundary=LinearBoundaryEvidence(
            translated_base="f=-cos(z)+cos(2z)",
            witness_mode=LINEAR_WITNESS_MODE,
            witness_coefficient_over_amplitude=_vector_mode_evidence(
                {LINEAR_WITNESS_MODE: linearized[LINEAR_WITNESS_MODE]}
            )[0],
            exact_witness=(
                "DN(f*e1)w_hat(1,0,4)=i*A*(-4,0,1)/306=i*sqrt(3)*(-4,0,1)/4080000"
            ),
            self_interaction_has_no_streamwise_one_mode=True,
            bare_field_has_no_witness_mode=True,
            bare_candidate_stationary_for_any_scalar_lambda=False,
            arbitrary_extension_excluded=False,
        ),
        truth=TruthBoundary(
            exact_fixed_lambda_poloidal_flux_factorization_constructed=True,
            exact_fixed_lambda_target_reynolds_source_constructed=True,
            complete_self_interaction_enumerated=True,
            six_signed_mode_support_minimality_proved=True,
            bare_candidate_stationarity_excluded=True,
            arbitrary_compensating_extension_excluded=False,
            collateral_modes_closed=False,
            state_dependent_stationary_system_solved=False,
            planar_equations_solved=False,
            stationary_root_constructed=False,
            trajectory_controlled=False,
            navier_stokes_regularity_proved=False,
            clay_problem_solved=False,
            literature_novelty_claimed=False,
        ),
    )
    return B257MinimalPoloidalFluxFactorizationReport(
        schema_version="b257-minimal-poloidal-flux-factorization-v1",
        verdict=(
            "FIXED_LAMBDA_SIX_MODE_SOURCE_FACTORIZATION_AND_BARE_CANDIDATE_NO_GO_CERTIFIED"
        ),
        payload=payload,
        payload_sha256=hashlib.sha256(payload.model_dump_json().encode()).hexdigest(),
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--write-report", action="store_true")
    arguments = parser.parse_args()
    report = build_b257_minimal_poloidal_flux_factorization()
    rendered = report.model_dump_json(indent=2) + "\n"
    if arguments.write_report:
        REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
        REPORT_PATH.write_text(rendered, encoding="utf-8")
        LOGGER.info("wrote %s", REPORT_PATH)
    else:
        LOGGER.info("%s", rendered)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()
