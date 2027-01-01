from __future__ import annotations

import argparse
import hashlib
from fractions import Fraction
from functools import cache
from pathlib import Path
from typing import Annotated, Literal, Self, cast

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.certification import pressure_riccati_depletion_no_go as instantaneous

type ExactScalar = Fraction
type EvidenceRole = Literal[
    "python_source",
    "source_certificate",
    "proof",
    "research_record",
    "evidence_readme",
    "certificate",
    "test",
]

SignedInteger = Annotated[int, Strict()]
PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
Sha256Digest = Annotated[str, Strict(), Field(pattern=r"^[0-9a-f]{64}$")]
ArtifactPath = Annotated[str, Strict(), Field(min_length=1, max_length=512)]

SOURCE_MATHEMATICAL_SHA256: Sha256Digest = (
    "bccf961a38731df9be1ee8f6bc3ee6e98dc27fec69d5ead85a857f891c615e67"
)
RICCATI_RAY_FACTOR = Fraction(201)
POSITIVE_R = Fraction(2, 9)
NEGATIVE_R = Fraction(-2, 9)
R_SQUARED = Fraction(4, 81)
INVISCID_QCAL = Fraction(268, 27)
VISCOUS_QCAL_SLOPE = Fraction(4, 27)
MATHEMATICAL_SECTION_NAMES = (
    "source",
    "scaling",
    "initial_margins",
    "local_continuity",
    "no_go",
    "truth_boundary",
)
EXPECTED_EVIDENCE_ARTIFACTS: tuple[tuple[EvidenceRole, str], ...] = (
    (
        "python_source",
        "src/ns_persistence/certification/pressure_riccati_turnover_window_no_go.py",
    ),
    (
        "source_certificate",
        "research/runs/pressure-riccati-depletion-no-go/pressure-riccati-depletion-no-go.json",
    ),
    ("proof", "proofs/pressure-riccati-turnover-window-no-go.md"),
    ("research_record", "research/pressure-riccati-turnover-window-no-go.md"),
    (
        "evidence_readme",
        "research/runs/pressure-riccati-turnover-window-no-go/README.md",
    ),
    (
        "certificate",
        "research/runs/pressure-riccati-turnover-window-no-go/"
        "pressure-riccati-turnover-window-no-go.json",
    ),
    ("test", "tests/test_pressure_riccati_turnover_window_no_go.py"),
)


class _TurnoverModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True, validate_default=True)


class ExactRational(_TurnoverModel):
    numerator: SignedInteger
    denominator: PositiveInteger

    @model_validator(mode="after")
    def reduced(self) -> Self:
        value = Fraction(self.numerator, self.denominator)
        if (value.numerator, value.denominator) != (self.numerator, self.denominator):
            raise ValueError("exact rational must be reduced")
        return self

    @classmethod
    def from_fraction(cls, value: ExactScalar) -> Self:
        return cls(numerator=value.numerator, denominator=value.denominator)

    def as_fraction(self) -> ExactScalar:
        return Fraction(self.numerator, self.denominator)


class SourcePacketCertificate(_TurnoverModel):
    source_schema: Literal["pressure-riccati-depletion-no-go-v1"]
    source_mathematical_sha256: Sha256Digest
    smooth_trigonometric_polynomial: Literal[True]
    true_three_dimensional_periodic_state: Literal[True]
    local_smooth_ns_initial_datum: Literal[True]

    @model_validator(mode="after")
    def authenticated_source(self) -> Self:
        source = _authenticated_source_packet()
        if self.source_mathematical_sha256 != SOURCE_MATHEMATICAL_SHA256:
            raise ValueError("turnover-window source digest drifted")
        if source.mathematical_sha256 != self.source_mathematical_sha256:
            raise ValueError("instantaneous pressure Riccati source changed")
        if not (
            source.source.smooth_trigonometric_polynomial
            and source.truth_boundary.true_three_dimensional_periodic_state
        ):
            raise ValueError("instantaneous pressure Riccati source lost its scope")
        return self


@cache
def _authenticated_source_packet() -> instantaneous.PressureRiccatiDepletionNoGoCertificate:
    return instantaneous.build_pressure_riccati_depletion_no_go()


class TurnoverScalingCertificate(_TurnoverModel):
    ns_sign_convention: Literal["u_t=N(u)+nu*Delta(u)_with_N=-P[(u_dot_grad)u]"]
    rescaled_solution: Literal["u_A(t,x)=A*U^(nu/A)(A*t,x)"]
    rescaled_equation: Literal["U_s=N(U)+epsilon*Delta(U)"]
    epsilon: Literal["epsilon=nu/A"]
    enstrophy_amplitude_power: Literal[2]
    palinstrophy_amplitude_power: Literal[2]
    stretching_amplitude_power: Literal[3]
    logarithmic_stretching_amplitude_power: Literal[1]
    pressure_numerator_amplitude_power: Literal[4]
    viscous_numerator_amplitude_power: Literal[3]
    qcal_amplitude_power: Literal[2]
    physical_time_amplitude_power: Literal[-1]
    integrated_margin_amplitude_power: Literal[1]
    integrated_constant_amplitude_power: Literal[-1]
    exact_qcal_covariance: Literal["Qcal_nu[u_A](t)=A^2*Qcal_epsilon[U](A*t)"]


class InitialMarginsCertificate(_TurnoverModel):
    positive_r: ExactRational
    positive_r_squared: ExactRational
    positive_qcal_zero: ExactRational
    positive_margin_formula: Literal["Qcal_epsilon(v)-theta*r(v)^2=4*(201-theta)/81-4*epsilon/27"]
    negative_r: ExactRational
    negative_r_positive_part_squared: ExactRational
    negative_qcal_zero: ExactRational
    negative_margin_formula: Literal["Qcal_epsilon(-v)=268/27+4*epsilon/27"]

    @model_validator(mode="after")
    def exact_values(self) -> Self:
        values = (
            self.positive_r.as_fraction(),
            self.positive_r_squared.as_fraction(),
            self.positive_qcal_zero.as_fraction(),
            self.negative_r.as_fraction(),
            self.negative_r_positive_part_squared.as_fraction(),
            self.negative_qcal_zero.as_fraction(),
        )
        expected = (
            POSITIVE_R,
            R_SQUARED,
            INVISCID_QCAL,
            NEGATIVE_R,
            Fraction(),
            INVISCID_QCAL,
        )
        if values != expected:
            raise ValueError("exact initial margins drifted")
        return self


class LocalInviscidContinuityStatement(_TurnoverModel):
    sufficient_initial_regularity: Literal["v_in_H^5(T^3)_divergence_free"]
    solution_class: Literal["unique_H^5_strong_solutions"]
    uniform_solution_space: Literal["bounded_in_C([0,c];H^5(T^3))"]
    convergence_topology: Literal["C([0,c];H^3(T^3))"]
    common_rescaled_interval_exists: Literal[True]
    denominator_stays_positive: Literal[True]
    pressure_map_is_continuous: Literal[True]
    observable_map: Literal["(epsilon,U)->(r(U),Qcal_epsilon(U))_is_jointly_continuous"]
    horizon_kind: Literal["existential_not_numerically_certified"]
    input_status: Literal["standard_local_Euler_NS_wellposedness_and_inviscid_limit"]
    quantitative_rate_required: Literal[False]


class TurnoverWindowNoGo(_TurnoverModel):
    candidate_integral_bound: Literal[
        "integral_I_Qcal_nu<=theta*integral_I_r_+^2+C0*nu^2*lambda1^2*abs(I)"
    ]
    positive_branch_quantifiers: Literal[
        "for_every_theta<201_exists_c_theta,delta_theta,epsilon_theta>0_then_for_every_"
        "nu,lambda1>0_and_finite_C0>=0_exists_A0_for_every_A>=A0"
    ]
    positive_branch_conclusion: Literal[
        "on_I_A=[0,c_theta/A]_r>=A/9_and_Qcal_nu-theta*r_+^2>=delta_theta*A^2"
    ]
    negative_branch_quantifiers: Literal[
        "exists_c_minus,q_minus,epsilon_minus>0_then_for_every_finite_theta_and_nu,"
        "lambda1>0_and_finite_C0>=0_exists_A0_for_every_A>=A0"
    ]
    negative_branch_conclusion: Literal[
        "on_I_A=[0,c_minus/A]_r<=-A/9_so_r_+=0_and_Qcal_nu>=q_minus*A^2"
    ]
    pointwise_entire_turnover_window_failure: Literal[True]
    unweighted_integral_failure: Literal[True]
    leading_integral_order: Literal["positive_margin_is_order_A"]
    additive_allowance_order: Literal["C0*nu^2*lambda1^2*abs(I_A)_is_order_A^-1"]
    result_status: Literal["proven_from_exact_covariance_and_standard_local_analytic_input"]


class TruthBoundary(_TurnoverModel):
    exact_amplitude_time_covariance_certified: Literal[True]
    source_initial_margins_certified: Literal[True]
    standard_local_analytic_input_explicit: Literal[True]
    true_three_dimensional_periodic_trajectory: Literal[True]
    unweighted_turnover_window_bound_refuted: Literal[True]
    arbitrary_time_weight_refuted: Literal[False]
    order_a_endpoint_or_storage_corrector_refuted: Literal[False]
    fixed_physical_horizon_average_refuted: Literal[False]
    every_trajectory_dependent_pressure_mechanism_refuted: Literal[False]
    tao_averaged_equation_discriminator_identified: Literal[False]
    global_regularity_certified: Literal[False]
    finite_time_blowup_certified: Literal[False]
    clay_problem_solved: Literal[False]
    novelty_claimed: Literal[False]
    verdict: Literal["TURNOVER_WINDOW_UNWEIGHTED_PRESSURE_RICCATI_NO_GO_ONLY"]


class PressureRiccatiTurnoverWindowMathematicalPayload(_TurnoverModel):
    source: SourcePacketCertificate
    scaling: TurnoverScalingCertificate
    initial_margins: InitialMarginsCertificate
    local_continuity: LocalInviscidContinuityStatement
    no_go: TurnoverWindowNoGo
    truth_boundary: TruthBoundary


class PressureRiccatiTurnoverWindowNoGoCertificate(
    PressureRiccatiTurnoverWindowMathematicalPayload
):
    schema_version: Literal["pressure-riccati-turnover-window-no-go-v1"]
    mathematical_sha256: Sha256Digest

    @model_validator(mode="after")
    def exact_digest(self) -> Self:
        payload = PressureRiccatiTurnoverWindowMathematicalPayload.model_validate(
            self.model_dump(exclude={"schema_version", "mathematical_sha256"})
        )
        if self.mathematical_sha256 != mathematical_digest(payload):
            raise ValueError("turnover-window mathematical payload digest mismatch")
        return self


class PositiveScaledInitialValues(_TurnoverModel):
    theta: ExactRational
    epsilon: ExactRational
    r: ExactRational
    r_positive_part_squared: ExactRational
    qcal_epsilon: ExactRational
    candidate_margin: ExactRational


class NegativeScaledInitialValues(_TurnoverModel):
    epsilon: ExactRational
    r: ExactRational
    r_positive_part_squared: ExactRational
    qcal_epsilon: ExactRational
    candidate_margin: ExactRational


class IntegralScalingValues(_TurnoverModel):
    amplitude: ExactRational
    viscosity: ExactRational
    epsilon: ExactRational
    rescaled_margin_multiplier: ExactRational
    rescaled_constant_density: ExactRational
    constant_allowance_per_rescaled_time: ExactRational


class EvidenceArtifact(_TurnoverModel):
    role: EvidenceRole
    path: ArtifactPath
    sha256: Sha256Digest


class PressureRiccatiTurnoverWindowEvidenceSummary(_TurnoverModel):
    schema_version: Literal["pressure-riccati-turnover-window-no-go-summary-v1"]
    scope: Literal["unweighted_pressure_riccati_turnover_window_no_go_only"]
    artifacts: tuple[
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
    ]
    mathematical_sha256: Sha256Digest
    conclusion: Literal[
        "the_same_unweighted_pressure_riccati_bound_fails_on_a_fixed_positive_"
        "rescaled_time_interval"
    ]
    next_gate: Literal["order-A_endpoint_or_storage_pressure_corrector"]
    truth_boundary: TruthBoundary

    @model_validator(mode="after")
    def canonical_artifacts(self) -> Self:
        observed = tuple((artifact.role, artifact.path) for artifact in self.artifacts)
        if observed != EXPECTED_EVIDENCE_ARTIFACTS:
            raise ValueError("turnover-window artifact roles or paths drifted")
        return self


def _build_mathematical_payload() -> PressureRiccatiTurnoverWindowMathematicalPayload:
    return PressureRiccatiTurnoverWindowMathematicalPayload(
        source=SourcePacketCertificate(
            source_schema="pressure-riccati-depletion-no-go-v1",
            source_mathematical_sha256=SOURCE_MATHEMATICAL_SHA256,
            smooth_trigonometric_polynomial=True,
            true_three_dimensional_periodic_state=True,
            local_smooth_ns_initial_datum=True,
        ),
        scaling=TurnoverScalingCertificate(
            ns_sign_convention="u_t=N(u)+nu*Delta(u)_with_N=-P[(u_dot_grad)u]",
            rescaled_solution="u_A(t,x)=A*U^(nu/A)(A*t,x)",
            rescaled_equation="U_s=N(U)+epsilon*Delta(U)",
            epsilon="epsilon=nu/A",
            enstrophy_amplitude_power=2,
            palinstrophy_amplitude_power=2,
            stretching_amplitude_power=3,
            logarithmic_stretching_amplitude_power=1,
            pressure_numerator_amplitude_power=4,
            viscous_numerator_amplitude_power=3,
            qcal_amplitude_power=2,
            physical_time_amplitude_power=-1,
            integrated_margin_amplitude_power=1,
            integrated_constant_amplitude_power=-1,
            exact_qcal_covariance="Qcal_nu[u_A](t)=A^2*Qcal_epsilon[U](A*t)",
        ),
        initial_margins=InitialMarginsCertificate(
            positive_r=ExactRational.from_fraction(POSITIVE_R),
            positive_r_squared=ExactRational.from_fraction(R_SQUARED),
            positive_qcal_zero=ExactRational.from_fraction(INVISCID_QCAL),
            positive_margin_formula=("Qcal_epsilon(v)-theta*r(v)^2=4*(201-theta)/81-4*epsilon/27"),
            negative_r=ExactRational.from_fraction(NEGATIVE_R),
            negative_r_positive_part_squared=ExactRational.from_fraction(Fraction()),
            negative_qcal_zero=ExactRational.from_fraction(INVISCID_QCAL),
            negative_margin_formula="Qcal_epsilon(-v)=268/27+4*epsilon/27",
        ),
        local_continuity=LocalInviscidContinuityStatement(
            sufficient_initial_regularity="v_in_H^5(T^3)_divergence_free",
            solution_class="unique_H^5_strong_solutions",
            uniform_solution_space="bounded_in_C([0,c];H^5(T^3))",
            convergence_topology="C([0,c];H^3(T^3))",
            common_rescaled_interval_exists=True,
            denominator_stays_positive=True,
            pressure_map_is_continuous=True,
            observable_map="(epsilon,U)->(r(U),Qcal_epsilon(U))_is_jointly_continuous",
            horizon_kind="existential_not_numerically_certified",
            input_status="standard_local_Euler_NS_wellposedness_and_inviscid_limit",
            quantitative_rate_required=False,
        ),
        no_go=TurnoverWindowNoGo(
            candidate_integral_bound=(
                "integral_I_Qcal_nu<=theta*integral_I_r_+^2+C0*nu^2*lambda1^2*abs(I)"
            ),
            positive_branch_quantifiers=(
                "for_every_theta<201_exists_c_theta,delta_theta,epsilon_theta>0_then_for_"
                "every_nu,lambda1>0_and_finite_C0>=0_exists_A0_for_every_A>=A0"
            ),
            positive_branch_conclusion=(
                "on_I_A=[0,c_theta/A]_r>=A/9_and_Qcal_nu-theta*r_+^2>=delta_theta*A^2"
            ),
            negative_branch_quantifiers=(
                "exists_c_minus,q_minus,epsilon_minus>0_then_for_every_finite_theta_and_nu,"
                "lambda1>0_and_finite_C0>=0_exists_A0_for_every_A>=A0"
            ),
            negative_branch_conclusion=(
                "on_I_A=[0,c_minus/A]_r<=-A/9_so_r_+=0_and_Qcal_nu>=q_minus*A^2"
            ),
            pointwise_entire_turnover_window_failure=True,
            unweighted_integral_failure=True,
            leading_integral_order="positive_margin_is_order_A",
            additive_allowance_order=("C0*nu^2*lambda1^2*abs(I_A)_is_order_A^-1"),
            result_status="proven_from_exact_covariance_and_standard_local_analytic_input",
        ),
        truth_boundary=TruthBoundary(
            exact_amplitude_time_covariance_certified=True,
            source_initial_margins_certified=True,
            standard_local_analytic_input_explicit=True,
            true_three_dimensional_periodic_trajectory=True,
            unweighted_turnover_window_bound_refuted=True,
            arbitrary_time_weight_refuted=False,
            order_a_endpoint_or_storage_corrector_refuted=False,
            fixed_physical_horizon_average_refuted=False,
            every_trajectory_dependent_pressure_mechanism_refuted=False,
            tao_averaged_equation_discriminator_identified=False,
            global_regularity_certified=False,
            finite_time_blowup_certified=False,
            clay_problem_solved=False,
            novelty_claimed=False,
            verdict="TURNOVER_WINDOW_UNWEIGHTED_PRESSURE_RICCATI_NO_GO_ONLY",
        ),
    )


def mathematical_digest(payload: PressureRiccatiTurnoverWindowMathematicalPayload) -> Sha256Digest:
    return hashlib.sha256(payload.model_dump_json().encode()).hexdigest()


def build_pressure_riccati_turnover_window_no_go() -> PressureRiccatiTurnoverWindowNoGoCertificate:
    payload = _build_mathematical_payload()
    return PressureRiccatiTurnoverWindowNoGoCertificate(
        **payload.model_dump(),
        schema_version="pressure-riccati-turnover-window-no-go-v1",
        mathematical_sha256=mathematical_digest(payload),
    )


def exact_positive_euler_margin(theta: ExactScalar) -> ExactScalar:
    if theta >= RICCATI_RAY_FACTOR:
        raise ValueError("theta must be less than 201")
    return Fraction(4, 81) * (RICCATI_RAY_FACTOR - theta)


def exact_positive_scaled_initial_values(
    theta: ExactScalar, epsilon: ExactScalar
) -> PositiveScaledInitialValues:
    inviscid_margin = exact_positive_euler_margin(theta)
    _validate_epsilon(epsilon)
    qcal = INVISCID_QCAL - VISCOUS_QCAL_SLOPE * epsilon
    return PositiveScaledInitialValues(
        theta=ExactRational.from_fraction(theta),
        epsilon=ExactRational.from_fraction(epsilon),
        r=ExactRational.from_fraction(POSITIVE_R),
        r_positive_part_squared=ExactRational.from_fraction(R_SQUARED),
        qcal_epsilon=ExactRational.from_fraction(qcal),
        candidate_margin=ExactRational.from_fraction(
            inviscid_margin - VISCOUS_QCAL_SLOPE * epsilon
        ),
    )


def exact_negative_scaled_initial_values(epsilon: ExactScalar) -> NegativeScaledInitialValues:
    _validate_epsilon(epsilon)
    qcal = INVISCID_QCAL + VISCOUS_QCAL_SLOPE * epsilon
    return NegativeScaledInitialValues(
        epsilon=ExactRational.from_fraction(epsilon),
        r=ExactRational.from_fraction(NEGATIVE_R),
        r_positive_part_squared=ExactRational.from_fraction(Fraction()),
        qcal_epsilon=ExactRational.from_fraction(qcal),
        candidate_margin=ExactRational.from_fraction(qcal),
    )


def exact_integral_scaling(
    amplitude: ExactScalar,
    viscosity: ExactScalar,
    c0: ExactScalar,
    lambda1: ExactScalar,
) -> IntegralScalingValues:
    if amplitude <= 0:
        raise ValueError("amplitude must be positive")
    if viscosity <= 0:
        raise ValueError("viscosity must be positive")
    if c0 < 0:
        raise ValueError("C0 must be nonnegative")
    if lambda1 <= 0:
        raise ValueError("lambda1 must be positive")
    epsilon = viscosity / amplitude
    rescaled_constant = c0 * epsilon**2 * lambda1**2
    return IntegralScalingValues(
        amplitude=ExactRational.from_fraction(amplitude),
        viscosity=ExactRational.from_fraction(viscosity),
        epsilon=ExactRational.from_fraction(epsilon),
        rescaled_margin_multiplier=ExactRational.from_fraction(amplitude),
        rescaled_constant_density=ExactRational.from_fraction(rescaled_constant),
        constant_allowance_per_rescaled_time=ExactRational.from_fraction(
            amplitude * rescaled_constant
        ),
    )


def _validate_epsilon(epsilon: ExactScalar) -> None:
    if epsilon < 0:
        raise ValueError("epsilon must be nonnegative")


def _sha256_path(path: Path) -> Sha256Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_pressure_riccati_turnover_window_evidence_summary(
    root: Path,
) -> PressureRiccatiTurnoverWindowEvidenceSummary:
    source_certificate_path = root / EXPECTED_EVIDENCE_ARTIFACTS[1][1]
    stored_source = instantaneous.PressureRiccatiDepletionNoGoCertificate.model_validate_json(
        source_certificate_path.read_text()
    )
    if stored_source != _authenticated_source_packet():
        raise ValueError("stored instantaneous source does not match exact reconstruction")
    certificate_path = root / EXPECTED_EVIDENCE_ARTIFACTS[5][1]
    stored_certificate = PressureRiccatiTurnoverWindowNoGoCertificate.model_validate_json(
        certificate_path.read_text()
    )
    if stored_certificate != build_pressure_riccati_turnover_window_no_go():
        raise ValueError("stored turnover-window certificate does not match reconstruction")
    artifacts = cast(
        tuple[
            EvidenceArtifact,
            EvidenceArtifact,
            EvidenceArtifact,
            EvidenceArtifact,
            EvidenceArtifact,
            EvidenceArtifact,
            EvidenceArtifact,
        ],
        tuple(
            EvidenceArtifact(role=role, path=path, sha256=_sha256_path(root / path))
            for role, path in EXPECTED_EVIDENCE_ARTIFACTS
        ),
    )
    return PressureRiccatiTurnoverWindowEvidenceSummary(
        schema_version="pressure-riccati-turnover-window-no-go-summary-v1",
        scope="unweighted_pressure_riccati_turnover_window_no_go_only",
        artifacts=artifacts,
        mathematical_sha256=stored_certificate.mathematical_sha256,
        conclusion=(
            "the_same_unweighted_pressure_riccati_bound_fails_on_a_fixed_positive_"
            "rescaled_time_interval"
        ),
        next_gate="order-A_endpoint_or_storage_pressure_corrector",
        truth_boundary=stored_certificate.truth_boundary,
    )


def verify_pressure_riccati_turnover_window_evidence_summary(
    root: Path, summary_path: Path
) -> PressureRiccatiTurnoverWindowEvidenceSummary:
    stored = PressureRiccatiTurnoverWindowEvidenceSummary.model_validate_json(
        summary_path.read_text()
    )
    rebuilt = build_pressure_riccati_turnover_window_evidence_summary(root)
    if stored != rebuilt:
        raise ValueError("turnover-window evidence summary does not match repository bytes")
    return stored


def _write_certificate(output: Path) -> None:
    output.write_text(
        build_pressure_riccati_turnover_window_no_go().model_dump_json(indent=2) + "\n"
    )


def _write_summary(root: Path, output: Path) -> None:
    output.write_text(
        build_pressure_riccati_turnover_window_evidence_summary(root).model_dump_json(indent=2)
        + "\n"
    )


def main() -> SignedInteger:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command", required=True)
    build_parser = subparsers.add_parser("build")
    build_parser.add_argument("output", type=Path)
    summary_parser = subparsers.add_parser("summary")
    summary_parser.add_argument("root", type=Path)
    summary_parser.add_argument("output", type=Path)
    verify_parser = subparsers.add_parser("verify")
    verify_parser.add_argument("root", type=Path)
    verify_parser.add_argument("summary", type=Path)
    arguments = parser.parse_args()
    if arguments.command == "build":
        _write_certificate(arguments.output)
    elif arguments.command == "summary":
        _write_summary(arguments.root, arguments.output)
    else:
        verify_pressure_riccati_turnover_window_evidence_summary(arguments.root, arguments.summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
