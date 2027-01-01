from __future__ import annotations

import argparse
import hashlib
import logging
from fractions import Fraction
from pathlib import Path
from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, model_validator

from ns_persistence.certification import b227_point_layer_resonance as b227
from ns_persistence.certification import b233_periodic_adjoint_feshbach as b233
from ns_persistence.certification import b254_frozen_streamwise_h2_inverse as b254
from ns_persistence.types import Sha256Digest

type ExactScalar = Fraction
type FourierMode = tuple[b227.SignedInteger, b227.SignedInteger]
type ScalarFourierSeries = dict[FourierMode, ExactScalar]

ROOT = Path(__file__).resolve().parents[3]
PLAN_PATH = ROOT / "research/b255-centered-source-residual-audit-plan.md"
PROOF_PATH = ROOT / "proofs/drafts/b255-centered-source-residual-audit.md"
B214_PROOF_PATH = ROOT / "proofs/b214-supercubic-stationary-root-modulus.md"
B233_PROOF_PATH = ROOT / "proofs/drafts/b233-periodic-adjoint-feshbach.md"
B233_CERTIFICATE_PATH = (
    ROOT / "research/runs/b233-periodic-adjoint-feshbach/b233-certificate.json"
)
B254_PROOF_PATH = ROOT / "proofs/drafts/b254-frozen-streamwise-h2-inverse.md"
B254_REPORT_PATH = ROOT / "research/runs/b254-frozen-streamwise-h2-inverse/b254-report.json"
REPORT_PATH = ROOT / "research/runs/b255-centered-source-residual-audit/b255-report.json"

PLAN_SHA256: Sha256Digest = "d1ba760bbff2e4129fc4e6749076d89552f0e6b80695188395ff35a7c15280c8"
PROOF_SHA256: Sha256Digest = "cdeb554717eacd377d843a98bcc2bd8f6a1c6a104fca0b434341da7ad020800b"
B214_PROOF_SHA256: Sha256Digest = (
    "6c6c1f94de92b5531c4419a9ea4f3a41150b808955a94bb5e923a54b175f4962"
)
B233_PROOF_SHA256: Sha256Digest = (
    "c86d7850109a975b5ffb052eb50bbfdee558423b08cc682056111e76fc6bd628"
)
B233_SOURCE_SHA256: Sha256Digest = (
    "558e1b69d5a25b4df6e1ed99d33c9a9ed313ef5d9d4d26ae54c64ea1d65eae1e"
)
B233_CERTIFICATE_SHA256: Sha256Digest = (
    "e36628df6cbc907d9efc4710ff41a876abab3e075575a1dab1f8bfdda429ff36"
)
B254_PROOF_SHA256: Sha256Digest = (
    "900781739778af98566fce08ccd8c0c813e220d0b84b448eb35fea9b5e3889c8"
)
B254_SOURCE_SHA256: Sha256Digest = (
    "c6fc91a1adf3719f08425f22569fcd2667afa308b8b568b0564cead071c81994"
)
B254_REPORT_SHA256: Sha256Digest = (
    "89e8921227ee3ed64e9ddf4a4a882b2f038e2eda5de684e5917f8bebbbf5f48e"
)
PAYLOAD_SHA256: Sha256Digest = "1c4029c18e2f09138f82c8a9f8fd91e127ad681c056b970536e1f3e426d9eebe"

EXACT_BETA = Fraction(1, 10**8)
SPECTRAL_VALUE = Fraction(5, 2)
BASE_FREQUENCY_ONE_COEFFICIENT = Fraction(-1, 2)
BASE_FREQUENCY_TWO_COEFFICIENT = Fraction(1, 2)
SOURCE_COEFFICIENT = Fraction(3, 400_000_000)
SOURCE_NORM = Fraction(3, 200_000_000)
SOURCE_NORM_SQUARED = Fraction(9, 4 * 10**16)
SPLIT_NORM_SQUARED = Fraction(9, 8 * 10**16)
SOURCE_SUPPORT: tuple[FourierMode, FourierMode, FourierMode, FourierMode] = (
    (0, -2),
    (0, -1),
    (0, 1),
    (0, 2),
)
LOGGER = logging.getLogger(__name__)


class _B255Model(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        validate_default=True,
        revalidate_instances="always",
    )


class DependencyLedger(_B255Model):
    plan_sha256: Sha256Digest
    proof_sha256: Sha256Digest
    b214_proof_sha256: Sha256Digest
    b233_proof_sha256: Sha256Digest
    b233_source_sha256: Sha256Digest
    b233_certificate_sha256: Sha256Digest
    b254_proof_sha256: Sha256Digest
    b254_source_sha256: Sha256Digest
    b254_report_sha256: Sha256Digest

    @model_validator(mode="after")
    def dependencies_reconstruct(self: Self) -> Self:
        expected = (
            (PLAN_PATH, PLAN_SHA256, self.plan_sha256),
            (PROOF_PATH, PROOF_SHA256, self.proof_sha256),
            (B214_PROOF_PATH, B214_PROOF_SHA256, self.b214_proof_sha256),
            (B233_PROOF_PATH, B233_PROOF_SHA256, self.b233_proof_sha256),
            (Path(b233.__file__), B233_SOURCE_SHA256, self.b233_source_sha256),
            (
                B233_CERTIFICATE_PATH,
                B233_CERTIFICATE_SHA256,
                self.b233_certificate_sha256,
            ),
            (B254_PROOF_PATH, B254_PROOF_SHA256, self.b254_proof_sha256),
            (Path(b254.__file__), B254_SOURCE_SHA256, self.b254_source_sha256),
            (B254_REPORT_PATH, B254_REPORT_SHA256, self.b254_report_sha256),
        )
        if any(
            recorded != frozen or _sha256(path) != frozen
            for path, frozen, recorded in expected
        ):
            raise ValueError("the B255 dependency ledger drifted")
        return self


class CenteredSourceEvidence(_B255Model):
    centered_coordinate: Literal[True]
    beta: b227.ExactRational
    spectral_value: b227.ExactRational
    base_frequency_one_coefficient: b227.ExactRational
    base_frequency_two_coefficient: b227.ExactRational
    source_support: tuple[FourierMode, FourierMode, FourierMode, FourierMode]
    common_source_coefficient: b227.ExactRational
    base_l2_norm_squared: b227.ExactRational
    base_h2_norm_squared: b227.ExactRational
    d_base_l2_norm_squared: b227.ExactRational
    source_l2_norm: b227.ExactRational
    source_l2_norm_squared: b227.ExactRational
    low_source_l2_norm_squared: b227.ExactRational
    high_source_l2_norm_squared: b227.ExactRational
    source_is_real_even_and_globally_mean_zero: Literal[True]
    source_has_zero_horizontal_frequency: Literal[True]
    source_has_zero_horizontal_average: Literal[False]

    @model_validator(mode="after")
    def exact_source_reconstructs(self: Self) -> Self:
        beta = self.beta.as_fraction()
        spectral_value = self.spectral_value.as_fraction()
        if beta != EXACT_BETA or spectral_value != SPECTRAL_VALUE:
            raise ValueError("the B255 frozen parameters drifted")
        if self.base_frequency_one_coefficient.as_fraction() != (
            BASE_FREQUENCY_ONE_COEFFICIENT
        ):
            raise ValueError("the B255 centered first-harmonic sign drifted")
        if self.base_frequency_two_coefficient.as_fraction() != (
            BASE_FREQUENCY_TWO_COEFFICIENT
        ):
            raise ValueError("the B255 centered second-harmonic sign drifted")
        if self.source_support != SOURCE_SUPPORT:
            raise ValueError("the B255 centered source support drifted")
        coefficients = centered_source_coefficients()
        if tuple(sorted(coefficients)) != SOURCE_SUPPORT:
            raise ValueError("the B255 reconstructed source support drifted")
        if any(value != SOURCE_COEFFICIENT for value in coefficients.values()):
            raise ValueError("the B255 reconstructed source coefficient drifted")
        if self.common_source_coefficient.as_fraction() != SOURCE_COEFFICIENT:
            raise ValueError("the B255 source coefficient drifted")
        exact_values = (
            (self.base_l2_norm_squared, Fraction(1)),
            (self.base_h2_norm_squared, Fraction(29, 2)),
            (self.d_base_l2_norm_squared, Fraction(9, 4)),
            (self.source_l2_norm, SOURCE_NORM),
            (self.source_l2_norm_squared, SOURCE_NORM_SQUARED),
            (self.low_source_l2_norm_squared, SPLIT_NORM_SQUARED),
            (self.high_source_l2_norm_squared, SPLIT_NORM_SQUARED),
        )
        if any(value.as_fraction() != expected for value, expected in exact_values):
            raise ValueError("the B255 exact norm ledger drifted")
        return self


class ResidualAuditEvidence(_B255Model):
    affine_change: Literal["G=f+H"]
    correction_equation: Literal["P_beta*H=-fprime*Q"]
    centered_equation: Literal["P_beta*G=beta*D*f"]
    centered_source_identity: Literal["D*f=(3/2)*(cos(z)+cos(2z))"]
    correction_residual: Literal["N_str-beta*D*(G-f)=beta*D*f-P_beta*G"]
    full_field_residual: Literal["N_str-beta*D*G=-P_beta*G"]
    exact_b233_response_full_field_residual: Literal["-beta*D*f"]
    exact_b233_response_full_field_residual_l2_norm: b227.ExactRational
    fixed_profile_x_independent_stationarity_equation: Literal["P_beta*G=0"]
    frozen_forward_operator_invertible: Literal[True]
    fixed_profile_x_independent_nonzero_streamwise_field_excluded: Literal[True]
    state_dependent_lambda_term_not_enclosed: Literal[
        "beta*(lambda(v)-5/2)*v_not_enclosed"
    ]
    state_dependent_lambda_streamwise_term_not_enclosed: Literal[
        "beta*(lambda(v)-5/2)*G*e1_not_enclosed"
    ]
    b254_h2_inverse_norm_upper: b227.ExactRational
    zero_center_h2_radius: b227.ExactRational

    @model_validator(mode="after")
    def residual_ledger_reconstructs(self: Self) -> Self:
        if self.exact_b233_response_full_field_residual_l2_norm.as_fraction() != (
            SOURCE_NORM
        ):
            raise ValueError("the B255 full-field residual norm drifted")
        b254_report = b254.B254FrozenStreamwiseH2InverseReport.model_validate_json(
            B254_REPORT_PATH.read_text(encoding="utf-8"),
            strict=True,
        )
        inverse = (
            b254_report.payload.inverse.frozen_streamwise_h2_inverse_norm_upper.as_fraction()
        )
        if self.b254_h2_inverse_norm_upper.as_fraction() != inverse:
            raise ValueError("the B255 imported H2 inverse bound drifted")
        if self.zero_center_h2_radius.as_fraction() != inverse * SOURCE_NORM:
            raise ValueError("the B255 zero-center radius drifted")
        return self


class TruthBoundary(_B255Model):
    b233_correction_equation_exactly_recentered: Literal[True]
    finite_centered_source_certified: Literal[True]
    correction_and_full_field_residuals_distinguished: Literal[True]
    fixed_profile_x_independent_nonzero_streamwise_field_excluded: Literal[True]
    selected_centered_response_enclosed: Literal[False]
    larger_state_forcing_channels_audited: Literal[False]
    state_dependent_spectral_value_closed: Literal[False]
    planar_equations_solved: Literal[False]
    complete_stationary_residual_closed: Literal[False]
    stationary_root_constructed: Literal[False]
    trajectory_controlled: Literal[False]
    navier_stokes_regularity_proved: Literal[False]
    clay_problem_solved: Literal[False]
    literature_novelty_claimed: Literal[False]


class B255Payload(_B255Model):
    dependencies: DependencyLedger
    source: CenteredSourceEvidence
    residual: ResidualAuditEvidence
    truth: TruthBoundary


class B255CenteredSourceResidualAuditReport(_B255Model):
    schema_version: Literal["b255-centered-source-residual-audit-v1"]
    verdict: Literal["CENTERED_SOURCE_AND_FULL_FIELD_RESIDUAL_AUDIT_CERTIFIED"]
    payload: B255Payload
    payload_sha256: Sha256Digest

    @model_validator(mode="after")
    def payload_digest_reconstructs(self: Self) -> Self:
        observed = hashlib.sha256(self.payload.model_dump_json().encode()).hexdigest()
        if observed != self.payload_sha256:
            raise ValueError("the B255 payload digest does not reconstruct")
        if observed != PAYLOAD_SHA256:
            raise ValueError("the B255 frozen payload identity drifted")
        return self


def _sha256(path: Path) -> Sha256Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def base_shear_coefficients() -> ScalarFourierSeries:
    return {
        (0, -2): BASE_FREQUENCY_TWO_COEFFICIENT,
        (0, -1): BASE_FREQUENCY_ONE_COEFFICIENT,
        (0, 1): BASE_FREQUENCY_ONE_COEFFICIENT,
        (0, 2): BASE_FREQUENCY_TWO_COEFFICIENT,
    }


def apply_frozen_diffusion(series: ScalarFourierSeries) -> ScalarFourierSeries:
    return {
        mode: (mode[0] ** 2 + mode[1] ** 2 - SPECTRAL_VALUE) * coefficient
        for mode, coefficient in series.items()
    }


def centered_source_coefficients() -> ScalarFourierSeries:
    return {
        mode: EXACT_BETA * coefficient
        for mode, coefficient in apply_frozen_diffusion(
            base_shear_coefficients()
        ).items()
    }


def _exact(value: ExactScalar) -> b227.ExactRational:
    return b227.ExactRational.from_fraction(value)


def _dependencies() -> DependencyLedger:
    return DependencyLedger(
        plan_sha256=PLAN_SHA256,
        proof_sha256=PROOF_SHA256,
        b214_proof_sha256=B214_PROOF_SHA256,
        b233_proof_sha256=B233_PROOF_SHA256,
        b233_source_sha256=B233_SOURCE_SHA256,
        b233_certificate_sha256=B233_CERTIFICATE_SHA256,
        b254_proof_sha256=B254_PROOF_SHA256,
        b254_source_sha256=B254_SOURCE_SHA256,
        b254_report_sha256=B254_REPORT_SHA256,
    )


def build_b255_centered_source_residual_audit() -> B255CenteredSourceResidualAuditReport:
    b254_report = b254.B254FrozenStreamwiseH2InverseReport.model_validate_json(
        B254_REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )
    inverse = b254_report.payload.inverse.frozen_streamwise_h2_inverse_norm_upper.as_fraction()
    payload = B255Payload(
        dependencies=_dependencies(),
        source=CenteredSourceEvidence(
            centered_coordinate=True,
            beta=_exact(EXACT_BETA),
            spectral_value=_exact(SPECTRAL_VALUE),
            base_frequency_one_coefficient=_exact(BASE_FREQUENCY_ONE_COEFFICIENT),
            base_frequency_two_coefficient=_exact(BASE_FREQUENCY_TWO_COEFFICIENT),
            source_support=SOURCE_SUPPORT,
            common_source_coefficient=_exact(SOURCE_COEFFICIENT),
            base_l2_norm_squared=_exact(Fraction(1)),
            base_h2_norm_squared=_exact(Fraction(29, 2)),
            d_base_l2_norm_squared=_exact(Fraction(9, 4)),
            source_l2_norm=_exact(SOURCE_NORM),
            source_l2_norm_squared=_exact(SOURCE_NORM_SQUARED),
            low_source_l2_norm_squared=_exact(SPLIT_NORM_SQUARED),
            high_source_l2_norm_squared=_exact(SPLIT_NORM_SQUARED),
            source_is_real_even_and_globally_mean_zero=True,
            source_has_zero_horizontal_frequency=True,
            source_has_zero_horizontal_average=False,
        ),
        residual=ResidualAuditEvidence(
            affine_change="G=f+H",
            correction_equation="P_beta*H=-fprime*Q",
            centered_equation="P_beta*G=beta*D*f",
            centered_source_identity="D*f=(3/2)*(cos(z)+cos(2z))",
            correction_residual="N_str-beta*D*(G-f)=beta*D*f-P_beta*G",
            full_field_residual="N_str-beta*D*G=-P_beta*G",
            exact_b233_response_full_field_residual="-beta*D*f",
            exact_b233_response_full_field_residual_l2_norm=_exact(SOURCE_NORM),
            fixed_profile_x_independent_stationarity_equation="P_beta*G=0",
            frozen_forward_operator_invertible=True,
            fixed_profile_x_independent_nonzero_streamwise_field_excluded=True,
            state_dependent_lambda_term_not_enclosed=(
                "beta*(lambda(v)-5/2)*v_not_enclosed"
            ),
            state_dependent_lambda_streamwise_term_not_enclosed=(
                "beta*(lambda(v)-5/2)*G*e1_not_enclosed"
            ),
            b254_h2_inverse_norm_upper=_exact(inverse),
            zero_center_h2_radius=_exact(inverse * SOURCE_NORM),
        ),
        truth=TruthBoundary(
            b233_correction_equation_exactly_recentered=True,
            finite_centered_source_certified=True,
            correction_and_full_field_residuals_distinguished=True,
            fixed_profile_x_independent_nonzero_streamwise_field_excluded=True,
            selected_centered_response_enclosed=False,
            larger_state_forcing_channels_audited=False,
            state_dependent_spectral_value_closed=False,
            planar_equations_solved=False,
            complete_stationary_residual_closed=False,
            stationary_root_constructed=False,
            trajectory_controlled=False,
            navier_stokes_regularity_proved=False,
            clay_problem_solved=False,
            literature_novelty_claimed=False,
        ),
    )
    return B255CenteredSourceResidualAuditReport(
        schema_version="b255-centered-source-residual-audit-v1",
        verdict="CENTERED_SOURCE_AND_FULL_FIELD_RESIDUAL_AUDIT_CERTIFIED",
        payload=payload,
        payload_sha256=hashlib.sha256(payload.model_dump_json().encode()).hexdigest(),
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--write-report", action="store_true")
    arguments = parser.parse_args()
    report = build_b255_centered_source_residual_audit()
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
