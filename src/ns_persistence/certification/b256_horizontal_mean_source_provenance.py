from __future__ import annotations

import argparse
import hashlib
import logging
from fractions import Fraction
from pathlib import Path
from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, model_validator

from ns_persistence.certification import b227_point_layer_resonance as b227
from ns_persistence.certification import b255_centered_source_residual_audit as b255
from ns_persistence.types import Sha256Digest

type ExactScalar = Fraction
type HorizontalMode = tuple[b227.SignedInteger, b227.SignedInteger]
type FullFourierMode = tuple[
    b227.SignedInteger,
    b227.SignedInteger,
    b227.SignedInteger,
]

ROOT = Path(__file__).resolve().parents[3]
PLAN_PATH = ROOT / "research/b256-horizontal-mean-source-provenance-plan.md"
PROOF_PATH = ROOT / "proofs/drafts/b256-horizontal-mean-source-provenance.md"
B217_PROOF_PATH = ROOT / "proofs/drafts/b217-forced-streamwise-zero-chain.md"
B218_PROOF_PATH = ROOT / "proofs/drafts/b218-opposite-streamwise-quartic-threat.md"
B219_PROOF_PATH = ROOT / "proofs/drafts/b219-leakage-cascade.md"
B220_PROOF_PATH = ROOT / "proofs/drafts/b220-planar-neutral-toroidal-compensator.md"
B233_PROOF_PATH = ROOT / "proofs/drafts/b233-periodic-adjoint-feshbach.md"
B233_SOURCE_PATH = ROOT / "src/ns_persistence/certification/b233_periodic_adjoint_feshbach.py"
B255_PROOF_PATH = ROOT / "proofs/drafts/b255-centered-source-residual-audit.md"
B255_REPORT_PATH = ROOT / "research/runs/b255-centered-source-residual-audit/b255-report.json"
REPORT_PATH = ROOT / "research/runs/b256-horizontal-mean-source-provenance/b256-report.json"

PLAN_SHA256: Sha256Digest = "fd2a61252689d6220bfd4fd5532d41bc2d96f0999db06a21e6424542fbf05e1a"
PROOF_SHA256: Sha256Digest = "77d82700809a3065fb56bf55313345bcd566fb1578288d3cebcef8d02494b099"
B217_PROOF_SHA256: Sha256Digest = (
    "945f57012dc7c3ed1e2cacf36ec53215a49813ace6e8069a36ce3d73b007039f"
)
B218_PROOF_SHA256: Sha256Digest = (
    "1b563e56ca3c136245d64573167f7ea62e1c2de2f5b1c2bab4ab00f3cfbbfeb6"
)
B219_PROOF_SHA256: Sha256Digest = (
    "0c0afc7cbd9e020a38beea83f5fd4d9547cd77354a501ae0f47322decde258f6"
)
B220_PROOF_SHA256: Sha256Digest = (
    "8d429fde7fa46b9bb619338c8f5d3e54e7a7ff2b4445b10c15c630ecb0aa63f3"
)
B233_PROOF_SHA256: Sha256Digest = (
    "c86d7850109a975b5ffb052eb50bbfdee558423b08cc682056111e76fc6bd628"
)
B233_SOURCE_SHA256: Sha256Digest = (
    "558e1b69d5a25b4df6e1ed99d33c9a9ed313ef5d9d4d26ae54c64ea1d65eae1e"
)
B255_PROOF_SHA256: Sha256Digest = (
    "cdeb554717eacd377d843a98bcc2bd8f6a1c6a104fca0b434341da7ad020800b"
)
B255_SOURCE_SHA256: Sha256Digest = (
    "fafccaebd3251caf1ebb44b5fcf384cfaf10ce83f84c40198c3cff5080ff94c3"
)
B255_REPORT_SHA256: Sha256Digest = (
    "3e0ecf98aeb35463e2a7ba1eefc81360dd1ef47a462688e12049c8339c34dfba"
)
PAYLOAD_SHA256: Sha256Digest = "4afcf0db0df79ea574a46bf9e3cf16732f47e57bfc8266fcdb98a868d8dcdb67"

EXACT_BETA = Fraction(1, 10**8)
NEIGHBORHOOD_RADIUS = Fraction(1, 10)
RAYLEIGH_SHIFT_CAP = Fraction(67, 162)
STREAMWISE_NORM_CAP = Fraction(11, 10)
SPECTRAL_CORRECTION_FACTOR = Fraction(737, 1620)
MISSING_SOURCE_FACTOR = Fraction(3, 2)
RESIDUAL_LOWER_FACTOR = Fraction(1693, 1620)
RESIDUAL_LOWER = Fraction(1693, 162_000_000_000)
TARGET_FULL_SUPPORT: tuple[
    FullFourierMode,
    FullFourierMode,
    FullFourierMode,
    FullFourierMode,
] = (
    (0, 0, -2),
    (0, 0, -1),
    (0, 0, 1),
    (0, 0, 2),
)
CURRENT_NONZERO_TRANSVERSE_SUPPORT: tuple[
    HorizontalMode,
    HorizontalMode,
    HorizontalMode,
    HorizontalMode,
    HorizontalMode,
    HorizontalMode,
] = (
    (0, -3),
    (0, -2),
    (0, -1),
    (0, 1),
    (0, 2),
    (0, 3),
)
LOGGER = logging.getLogger(__name__)


class _B256Model(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        validate_default=True,
        revalidate_instances="always",
    )


class DependencyLedger(_B256Model):
    plan_sha256: Sha256Digest
    proof_sha256: Sha256Digest
    b217_proof_sha256: Sha256Digest
    b218_proof_sha256: Sha256Digest
    b219_proof_sha256: Sha256Digest
    b220_proof_sha256: Sha256Digest
    b233_proof_sha256: Sha256Digest
    b233_source_sha256: Sha256Digest
    b255_proof_sha256: Sha256Digest
    b255_source_sha256: Sha256Digest
    b255_report_sha256: Sha256Digest

    @model_validator(mode="after")
    def dependencies_reconstruct(self: Self) -> Self:
        expected = (
            (PLAN_PATH, PLAN_SHA256, self.plan_sha256),
            (PROOF_PATH, PROOF_SHA256, self.proof_sha256),
            (B217_PROOF_PATH, B217_PROOF_SHA256, self.b217_proof_sha256),
            (B218_PROOF_PATH, B218_PROOF_SHA256, self.b218_proof_sha256),
            (B219_PROOF_PATH, B219_PROOF_SHA256, self.b219_proof_sha256),
            (B220_PROOF_PATH, B220_PROOF_SHA256, self.b220_proof_sha256),
            (B233_PROOF_PATH, B233_PROOF_SHA256, self.b233_proof_sha256),
            (B233_SOURCE_PATH, B233_SOURCE_SHA256, self.b233_source_sha256),
            (B255_PROOF_PATH, B255_PROOF_SHA256, self.b255_proof_sha256),
            (Path(b255.__file__), B255_SOURCE_SHA256, self.b255_source_sha256),
            (B255_REPORT_PATH, B255_REPORT_SHA256, self.b255_report_sha256),
        )
        if any(
            recorded != frozen or _sha256(path) != frozen
            for path, frozen, recorded in expected
        ):
            raise ValueError("the B256 dependency ledger drifted")
        return self


class ProjectedEquationEvidence(_B256Model):
    decomposition: Literal["v=G*e1+q+w_with_Pi_x*w=0"]
    nonlinearity_sign: Literal["N(v)=-P((v*grad)*v)"]
    reynolds_source: Literal["R_w=(Pi_x*N(w))_1=-Pi_x(w*grad*w1)"]
    projected_stationary_equation: Literal[
        "P_0*G=R_w+beta*(lambda(v)-5/2)*G"
    ]
    b255_centered_equation: Literal["P_0*G=beta*D_0*f"]
    required_source_provenance: Literal[
        "R_w+beta*(lambda(v)-5/2)*G=beta*D_0*f"
    ]
    mixed_zero_and_nonzero_x_terms_average_to_zero: Literal[True]
    leray_preserves_streamwise_component_at_zero_x_frequency: Literal[True]


class ReynoldsFluxEvidence(_B256Model):
    conservative_source: Literal[
        "R_w=-d_y*Pi_x(w1*w2)-d_z*Pi_x(w1*w3)"
    ]
    fully_horizontal_mean_source: Literal["Pi_h*R_w=-d_z*Pi_h(w1*w3)"]
    required_flux_profile: Literal[
        "Pi_h(w1*w3)=-(3*beta/2)*sin(z)-(3*beta/4)*sin(2z)+constant"
    ]
    positive_frequency_one_real: b227.ExactRational
    positive_frequency_one_imaginary: b227.ExactRational
    positive_frequency_two_real: b227.ExactRational
    positive_frequency_two_imaginary: b227.ExactRational
    zero_vertical_component_scope: Literal[
        "if_entire_nonzero_x_remainder_has_w3_identically_zero"
    ]
    under_scope_required_horizontal_mean_source_impossible: Literal[True]

    @model_validator(mode="after")
    def exact_flux_coefficients_reconstruct(self: Self) -> Self:
        expected = (
            (self.positive_frequency_one_real, Fraction()),
            (self.positive_frequency_one_imaginary, 3 * EXACT_BETA / 4),
            (self.positive_frequency_two_real, Fraction()),
            (self.positive_frequency_two_imaginary, 3 * EXACT_BETA / 8),
        )
        if any(value.as_fraction() != target for value, target in expected):
            raise ValueError("the B256 required Reynolds-flux coefficients drifted")
        return self


class SupportEvidence(_B256Model):
    target_full_support: tuple[
        FullFourierMode,
        FullFourierMode,
        FullFourierMode,
        FullFourierMode,
    ]
    b218_zero_x_output_is_planar_not_streamwise: Literal[True]
    conditional_b219_selected_real_periodic_correction_self_output_killed_by_leray: (
        Literal[True]
    )
    b220_zero_x_streamwise_transverse_support: tuple[
        HorizontalMode,
        HorizontalMode,
    ]
    b218_b220_zero_x_streamwise_cross_support: tuple[
        HorizontalMode,
        HorizontalMode,
        HorizontalMode,
        HorizontalMode,
    ]
    conditional_support_union_possible_nonzero_transverse_support: tuple[
        HorizontalMode,
        HorizontalMode,
        HorizontalMode,
        HorizontalMode,
        HorizontalMode,
        HorizontalMode,
    ]
    conditional_support_union_fully_horizontal_mean_streamwise_source_absent: (
        Literal[True]
    )

    @model_validator(mode="after")
    def exact_support_reconstructs(self: Self) -> Self:
        if self.target_full_support != TARGET_FULL_SUPPORT:
            raise ValueError("the B256 target source support drifted")
        if self.b220_zero_x_streamwise_transverse_support != ((0, -2), (0, 2)):
            raise ValueError("the B256 B220 streamwise support drifted")
        if self.b218_b220_zero_x_streamwise_cross_support != (
            (0, -3),
            (0, -1),
            (0, 1),
            (0, 3),
        ):
            raise ValueError("the B256 B218-B220 cross support drifted")
        if self.conditional_support_union_possible_nonzero_transverse_support != (
            CURRENT_NONZERO_TRANSVERSE_SUPPORT
        ):
            raise ValueError("the B256 conditional support union drifted")
        if any(
            mode == (0, 0)
            for mode in self.conditional_support_union_possible_nonzero_transverse_support
        ):
            raise ValueError("the B256 conditional support union acquired a zero mode")
        return self


class ResidualFloorEvidence(_B256Model):
    neighborhood_radius: b227.ExactRational
    rayleigh_shift_upper: b227.ExactRational
    total_streamwise_l2_norm_upper: b227.ExactRational
    missing_source_norm_factor: b227.ExactRational
    spectral_correction_norm_factor: b227.ExactRational
    projected_residual_lower_factor: b227.ExactRational
    beta: b227.ExactRational
    projected_residual_l2_lower: b227.ExactRational
    acceptance_floor: b227.ExactRational

    @model_validator(mode="after")
    def exact_residual_floor_reconstructs(self: Self) -> Self:
        radius = self.neighborhood_radius.as_fraction()
        shift = self.rayleigh_shift_upper.as_fraction()
        streamwise = self.total_streamwise_l2_norm_upper.as_fraction()
        source = self.missing_source_norm_factor.as_fraction()
        correction = self.spectral_correction_norm_factor.as_fraction()
        lower_factor = self.projected_residual_lower_factor.as_fraction()
        beta = self.beta.as_fraction()
        lower = self.projected_residual_l2_lower.as_fraction()
        if radius != NEIGHBORHOOD_RADIUS:
            raise ValueError("the B256 neighborhood radius drifted")
        if shift != rayleigh_shift_upper(radius) or shift != RAYLEIGH_SHIFT_CAP:
            raise ValueError("the B256 Rayleigh shift cap drifted")
        if streamwise != STREAMWISE_NORM_CAP:
            raise ValueError("the B256 streamwise norm cap drifted")
        if source != MISSING_SOURCE_FACTOR:
            raise ValueError("the B256 missing-source factor drifted")
        if correction != shift * streamwise or correction != SPECTRAL_CORRECTION_FACTOR:
            raise ValueError("the B256 spectral correction cap drifted")
        if lower_factor != source - correction or lower_factor != RESIDUAL_LOWER_FACTOR:
            raise ValueError("the B256 residual lower factor drifted")
        if beta != EXACT_BETA or lower != beta * lower_factor or lower != RESIDUAL_LOWER:
            raise ValueError("the B256 residual lower bound drifted")
        if self.acceptance_floor.as_fraction() != EXACT_BETA or lower <= EXACT_BETA:
            raise ValueError("the B256 strict residual-floor gate failed")
        return self


class TruthBoundary(_B256Model):
    exact_horizontal_mean_source_identity_certified: Literal[True]
    b218_b220_and_conditional_b219_support_audited: Literal[True]
    b233_response_with_audited_support_union_excluded_in_b214_ball: Literal[True]
    zero_vertical_component_remainder_class_excluded: Literal[True]
    arbitrary_poloidal_extension_excluded: Literal[False]
    required_poloidal_flux_constructed: Literal[False]
    state_dependent_stationary_system_solved: Literal[False]
    planar_equations_solved: Literal[False]
    stationary_root_constructed: Literal[False]
    trajectory_controlled: Literal[False]
    navier_stokes_regularity_proved: Literal[False]
    clay_problem_solved: Literal[False]
    literature_novelty_claimed: Literal[False]


class B256Payload(_B256Model):
    dependencies: DependencyLedger
    equation: ProjectedEquationEvidence
    flux: ReynoldsFluxEvidence
    support: SupportEvidence
    residual: ResidualFloorEvidence
    truth: TruthBoundary


class B256HorizontalMeanSourceProvenanceReport(_B256Model):
    schema_version: Literal["b256-horizontal-mean-source-provenance-v1"]
    verdict: Literal[
        "B218_B220_AND_CONDITIONAL_B219_SOURCE_PROVENANCE_OBSTRUCTION_CERTIFIED"
    ]
    payload: B256Payload
    payload_sha256: Sha256Digest

    @model_validator(mode="after")
    def payload_digest_reconstructs(self: Self) -> Self:
        observed = hashlib.sha256(self.payload.model_dump_json().encode()).hexdigest()
        if observed != self.payload_sha256:
            raise ValueError("the B256 payload digest does not reconstruct")
        if observed != PAYLOAD_SHA256:
            raise ValueError("the B256 frozen payload identity drifted")
        return self


def _sha256(path: Path) -> Sha256Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _exact(value: ExactScalar) -> b227.ExactRational:
    return b227.ExactRational.from_fraction(value)


def rayleigh_shift_upper(radius: ExactScalar) -> ExactScalar:
    return (3 * radius + Fraction(7, 2) * radius**2) / (1 - radius) ** 2


def build_b256_horizontal_mean_source_provenance() -> (
    B256HorizontalMeanSourceProvenanceReport
):
    payload = B256Payload(
        dependencies=DependencyLedger(
            plan_sha256=PLAN_SHA256,
            proof_sha256=PROOF_SHA256,
            b217_proof_sha256=B217_PROOF_SHA256,
            b218_proof_sha256=B218_PROOF_SHA256,
            b219_proof_sha256=B219_PROOF_SHA256,
            b220_proof_sha256=B220_PROOF_SHA256,
            b233_proof_sha256=B233_PROOF_SHA256,
            b233_source_sha256=B233_SOURCE_SHA256,
            b255_proof_sha256=B255_PROOF_SHA256,
            b255_source_sha256=B255_SOURCE_SHA256,
            b255_report_sha256=B255_REPORT_SHA256,
        ),
        equation=ProjectedEquationEvidence(
            decomposition="v=G*e1+q+w_with_Pi_x*w=0",
            nonlinearity_sign="N(v)=-P((v*grad)*v)",
            reynolds_source="R_w=(Pi_x*N(w))_1=-Pi_x(w*grad*w1)",
            projected_stationary_equation=(
                "P_0*G=R_w+beta*(lambda(v)-5/2)*G"
            ),
            b255_centered_equation="P_0*G=beta*D_0*f",
            required_source_provenance=(
                "R_w+beta*(lambda(v)-5/2)*G=beta*D_0*f"
            ),
            mixed_zero_and_nonzero_x_terms_average_to_zero=True,
            leray_preserves_streamwise_component_at_zero_x_frequency=True,
        ),
        flux=ReynoldsFluxEvidence(
            conservative_source=(
                "R_w=-d_y*Pi_x(w1*w2)-d_z*Pi_x(w1*w3)"
            ),
            fully_horizontal_mean_source="Pi_h*R_w=-d_z*Pi_h(w1*w3)",
            required_flux_profile=(
                "Pi_h(w1*w3)=-(3*beta/2)*sin(z)-(3*beta/4)*sin(2z)+constant"
            ),
            positive_frequency_one_real=_exact(Fraction()),
            positive_frequency_one_imaginary=_exact(3 * EXACT_BETA / 4),
            positive_frequency_two_real=_exact(Fraction()),
            positive_frequency_two_imaginary=_exact(3 * EXACT_BETA / 8),
            zero_vertical_component_scope=(
                "if_entire_nonzero_x_remainder_has_w3_identically_zero"
            ),
            under_scope_required_horizontal_mean_source_impossible=True,
        ),
        support=SupportEvidence(
            target_full_support=TARGET_FULL_SUPPORT,
            b218_zero_x_output_is_planar_not_streamwise=True,
            conditional_b219_selected_real_periodic_correction_self_output_killed_by_leray=(
                True
            ),
            b220_zero_x_streamwise_transverse_support=((0, -2), (0, 2)),
            b218_b220_zero_x_streamwise_cross_support=(
                (0, -3),
                (0, -1),
                (0, 1),
                (0, 3),
            ),
            conditional_support_union_possible_nonzero_transverse_support=(
                CURRENT_NONZERO_TRANSVERSE_SUPPORT
            ),
            conditional_support_union_fully_horizontal_mean_streamwise_source_absent=(
                True
            ),
        ),
        residual=ResidualFloorEvidence(
            neighborhood_radius=_exact(NEIGHBORHOOD_RADIUS),
            rayleigh_shift_upper=_exact(RAYLEIGH_SHIFT_CAP),
            total_streamwise_l2_norm_upper=_exact(STREAMWISE_NORM_CAP),
            missing_source_norm_factor=_exact(MISSING_SOURCE_FACTOR),
            spectral_correction_norm_factor=_exact(SPECTRAL_CORRECTION_FACTOR),
            projected_residual_lower_factor=_exact(RESIDUAL_LOWER_FACTOR),
            beta=_exact(EXACT_BETA),
            projected_residual_l2_lower=_exact(RESIDUAL_LOWER),
            acceptance_floor=_exact(EXACT_BETA),
        ),
        truth=TruthBoundary(
            exact_horizontal_mean_source_identity_certified=True,
            b218_b220_and_conditional_b219_support_audited=True,
            b233_response_with_audited_support_union_excluded_in_b214_ball=True,
            zero_vertical_component_remainder_class_excluded=True,
            arbitrary_poloidal_extension_excluded=False,
            required_poloidal_flux_constructed=False,
            state_dependent_stationary_system_solved=False,
            planar_equations_solved=False,
            stationary_root_constructed=False,
            trajectory_controlled=False,
            navier_stokes_regularity_proved=False,
            clay_problem_solved=False,
            literature_novelty_claimed=False,
        ),
    )
    return B256HorizontalMeanSourceProvenanceReport(
        schema_version="b256-horizontal-mean-source-provenance-v1",
        verdict=(
            "B218_B220_AND_CONDITIONAL_B219_SOURCE_PROVENANCE_OBSTRUCTION_CERTIFIED"
        ),
        payload=payload,
        payload_sha256=hashlib.sha256(payload.model_dump_json().encode()).hexdigest(),
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--write-report", action="store_true")
    arguments = parser.parse_args()
    report = build_b256_horizontal_mean_source_provenance()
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
