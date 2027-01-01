from __future__ import annotations

import argparse
import hashlib
import json
from fractions import Fraction
from math import gcd
from pathlib import Path
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.certification.stationary_center_bridge import (
    B170CanonicalCenterBridgeCertificate,
)

type JsonValue = None | bool | int | float | str | list[JsonValue] | dict[str, JsonValue]
type ArtifactRole = Literal[
    "b168_summary",
    "b168_python_source",
    "b168_cpp_source",
    "b168_certificate",
    "b170_summary",
    "b170_python_source",
    "b170_cpp_source",
    "b170_certificate",
]
type EvidenceArtifactRole = Literal["python_source", "proof", "certificate"]

SignedInteger = Annotated[int, Strict()]
PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
Sha256Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
ArtifactPath = Annotated[str, Field(min_length=1)]

CUTOFF: Literal[12] = 12
CUTOFF_SQUARED: Literal[144] = 144
MULTIPLIER_UPPER = Fraction(47_638_013, 45_200_000)
DISSIPATION_UPPER = Fraction(3_332_934, 1_000_000)
ENSTROPHY_UPPER = Fraction(1_194_791, 1_000_000)
STRETCHING_LOWER = Fraction(10_709, 250_000)
COERCIVITY_TARGET = Fraction(11, 25)
EXPECTED_LOWER_BOUND = Fraction(
    5_792_443_723_355_714_785,
    12_850_343_904_767_239_728,
)
EXPECTED_MARGIN = Fraction(
    3_457_310_131_453_232_617,
    321_258_597_619_180_993_200,
)
EXPECTED_COMBINED_COEFFICIENT = Fraction(
    -280_956_994_951_415,
    1_445_836_900_547,
)
EXPECTED_COMBINED_TAIL_CONTRIBUTION = Fraction(
    -280_956_994_951_415,
    208_200_513_678_768,
)

EXPECTED_ARTIFACTS: tuple[tuple[ArtifactRole, str, str], ...] = (
    (
        "b168_summary",
        "research/runs/b168-directed-tail/b168-summary.json",
        "e037d8f80f26aec92f653fd873d9a6278d67b84ff9be58dff7ec936db94fb90e",
    ),
    (
        "b168_python_source",
        "src/ns_persistence/certification/stationary_tail_multiplier.py",
        "0833f4e9b003c93369a7a77333eff6dd7b44852a0e5a2ba0d6017ffb1063c815",
    ),
    (
        "b168_cpp_source",
        "research/runs/b168-directed-tail/b168-direct-scan.cpp",
        "01fd71f28cbae633e5d389e1289957c30f8c76a5df859e71f035c38119306353",
    ),
    (
        "b168_certificate",
        "research/runs/b168-directed-tail/b168-directed-tail-multiplier.json",
        "435f5672483dcd7c137bdcb84d755cb92cc0ea8dba402b5cc6fad128f73bb3f7",
    ),
    (
        "b170_summary",
        "research/runs/b170-canonical-center/b170-summary.json",
        "51bcae41757fca29ea64b94ff4cd972fd72f6945e3040307c7fcc2f8bdfe28a8",
    ),
    (
        "b170_python_source",
        "src/ns_persistence/certification/stationary_center_bridge.py",
        "dbfd19a0c9a043609e7d22e3f90d8f2ab130163ed7f439b0409723024738e6b6",
    ),
    (
        "b170_cpp_source",
        "research/runs/b170-canonical-center/b170-direct-triad-scan.cpp",
        "1b9e0d9c0fabc343c699c36474a2b16312f09793196e27b9ff8814c84ce9a46e",
    ),
    (
        "b170_certificate",
        "research/runs/b170-canonical-center/b170-canonical-center-bridge.json",
        "80a13e3aa489b52bea2a11a30aba7f88b1d3f6f89d604510c05090430ec06646",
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
    model_config = ConfigDict(
        extra="ignore",
        frozen=True,
        strict=True,
        revalidate_instances="always",
    )


class ExactRational(StrictCertificateModel):
    numerator: SignedInteger
    denominator: PositiveInteger

    @model_validator(mode="after")
    def is_canonical(self) -> Self:
        if gcd(abs(self.numerator), self.denominator) != 1:
            raise ValueError("the exact rational is not reduced")
        return self

    @classmethod
    def from_fraction(cls, value: Fraction) -> ExactRational:
        return cls(numerator=value.numerator, denominator=value.denominator)

    def as_fraction(self) -> Fraction:
        return Fraction(self.numerator, self.denominator)


class ArtifactRecord(StrictCertificateModel):
    role: ArtifactRole
    path: ArtifactPath
    sha256: Sha256Digest


type ArtifactTuple = tuple[
    ArtifactRecord,
    ArtifactRecord,
    ArtifactRecord,
    ArtifactRecord,
    ArtifactRecord,
    ArtifactRecord,
    ArtifactRecord,
    ArtifactRecord,
]


class SourceLedger(StrictCertificateModel):
    artifacts: ArtifactTuple
    b168_schema_version: Literal["b168-directed-tail-multiplier-v1"]
    b170_schema_version: Literal["b170-canonical-center-bridge-v1"]
    b168_summary_locks_multiplier: Literal[True]
    b170_summary_locks_center_bridge: Literal[True]
    dependencies_reconstructed_from_frozen_bytes: Literal[True]

    @model_validator(mode="after")
    def artifacts_are_exact(self) -> Self:
        observed = tuple((row.role, row.path, row.sha256) for row in self.artifacts)
        if observed != EXPECTED_ARTIFACTS:
            raise ValueError("the B168/B170 source closure drifted")
        return self


class EndpointLedger(StrictCertificateModel):
    cutoff: Literal[12]
    cutoff_squared: Literal[144]
    multiplier_upper: ExactRational
    dissipation_upper: ExactRational
    enstrophy_upper: ExactRational
    stretching_lower: ExactRational
    multiplier_endpoint_role: Literal["upper"]
    dissipation_endpoint_role: Literal["upper"]
    enstrophy_endpoint_role: Literal["upper"]
    stretching_endpoint_role: Literal["lower"]
    center_support: Literal["strict_rho12"]
    tail_support: Literal["all_signed_modes_with_|k|>=12"]

    @model_validator(mode="after")
    def endpoints_are_canonical(self) -> Self:
        observed = (
            self.multiplier_upper.as_fraction(),
            self.dissipation_upper.as_fraction(),
            self.enstrophy_upper.as_fraction(),
            self.stretching_lower.as_fraction(),
        )
        expected = (
            MULTIPLIER_UPPER,
            DISSIPATION_UPPER,
            ENSTROPHY_UPPER,
            STRETCHING_LOWER,
        )
        if observed != expected:
            raise ValueError("a B174 endpoint drifted")
        return self


class FactorLedger(StrictCertificateModel):
    full_negative_hessian: Literal[
        "-D2logTheta=-4*D2S/S+4*DS_tensor_DS/S^2+3*D2e/e-3*De_tensor_De/e^2+3*D2D/D-3*DD_tensor_DD/D^2"
    ]
    pure_tail_disjointness: Literal["De(v12)[t]=DD(v12)[t]=0"]
    enstrophy_second_variation: Literal["D2e[t,t]=||t||_E^2"]
    dissipation_second_variation: Literal["D2D[t,t]=2*||t||_X^2"]
    stretching_second_variation_bound: Literal["abs(D2S(v12)[t,t])<=2*M*||t||_E^2"]
    tail_fourier_weight: Literal["||t||_E^2<=||t||_X^2/K^2"]
    favorable_rank_one_term: Literal["4*DS(v12)[t]^2/S^2>=0"]
    favorable_rank_one_dropped_as_complete_square: Literal[True]
    stretching_log_factor: Literal[4]
    stretching_hessian_factor: Literal[2]
    enstrophy_log_factor: Literal[3]
    enstrophy_hessian_factor: Literal[1]
    dissipation_log_factor: Literal[3]
    dissipation_hessian_factor: Literal[2]
    final_stretching_loss_factor: Literal[8]
    final_enstrophy_factor: Literal[3]
    final_dissipation_factor: Literal[6]
    pre_tail_conversion_bound: Literal["Q(t)>=6/D*||t||_X^2+(3/e-8*M/S)*||t||_E^2"]
    endpoint_combination: Literal["C_lo=3/e_hi-8*M_hi/S_lo"]
    combined_coefficient_sign: Literal["C_lo<0"]
    negative_tail_conversion: Literal["C_lo*||t||_E^2>=C_lo*||t||_X^2/K^2"]
    tail_conversion_applied_only_after_combining: Literal[True]
    coercivity_formula: Literal["6/D_hi+C_lo/K^2"]

    @model_validator(mode="after")
    def factors_multiply_exactly(self) -> Self:
        if self.stretching_log_factor * self.stretching_hessian_factor != 8:
            raise ValueError("the stretching Hessian factor drifted")
        if self.enstrophy_log_factor * self.enstrophy_hessian_factor != 3:
            raise ValueError("the enstrophy Hessian factor drifted")
        if self.dissipation_log_factor * self.dissipation_hessian_factor != 6:
            raise ValueError("the dissipation Hessian factor drifted")
        return self


class CoercivityLedger(StrictCertificateModel):
    dissipation_contribution: ExactRational
    combined_e_coefficient_lower: ExactRational
    combined_e_coefficient_strictly_negative: Literal[True]
    combined_tail_contribution: ExactRational
    lower_bound: ExactRational
    target: ExactRational
    strict_margin: ExactRational
    strict_target_proved: Literal[True]

    @model_validator(mode="after")
    def exact_arithmetic_closes(self) -> Self:
        dissipation = Fraction(6, 1) / DISSIPATION_UPPER
        combined = Fraction(3, 1) / ENSTROPHY_UPPER - (
            Fraction(8, 1) * MULTIPLIER_UPPER / STRETCHING_LOWER
        )
        combined_tail = combined / CUTOFF_SQUARED
        lower = dissipation + combined_tail
        margin = lower - COERCIVITY_TARGET
        observed = (
            self.dissipation_contribution.as_fraction(),
            self.combined_e_coefficient_lower.as_fraction(),
            self.combined_tail_contribution.as_fraction(),
            self.lower_bound.as_fraction(),
            self.target.as_fraction(),
            self.strict_margin.as_fraction(),
        )
        expected = (
            dissipation,
            EXPECTED_COMBINED_COEFFICIENT,
            EXPECTED_COMBINED_TAIL_CONTRIBUTION,
            EXPECTED_LOWER_BOUND,
            COERCIVITY_TARGET,
            EXPECTED_MARGIN,
        )
        if combined != EXPECTED_COMBINED_COEFFICIENT or combined >= 0:
            raise ValueError("the combined E-norm coefficient sign theorem failed")
        if combined_tail != EXPECTED_COMBINED_TAIL_CONTRIBUTION:
            raise ValueError("the negative tail conversion drifted")
        if lower != EXPECTED_LOWER_BOUND or margin != EXPECTED_MARGIN or observed != expected:
            raise ValueError("the exact B174 coercivity arithmetic drifted")
        if margin <= 0:
            raise ValueError("the pure-tail coercivity target failed")
        return self


class TruthBoundary(StrictCertificateModel):
    analytic_pure_tail_coercivity_at_v12_certified: Literal[True]
    exact_restricted_residual_certified: Literal[False]
    low_block_coercivity_certified: Literal[False]
    low_collar_cross_bound_certified: Literal[False]
    stationary_root_certified: Literal[False]
    local_maximality_certified: Literal[False]
    ward_multiplier_elimination_certified: Literal[False]
    nse_regularity_proved: Literal[False]
    clay_problem_solved: Literal[False]
    b172_dependency_used: Literal[False]
    verdict: Literal["EXACT_V12_PURE_TAIL_COERCIVITY_ONLY"]


class B174TailCoercivityCertificate(StrictCertificateModel):
    schema_version: Literal["b174-exact-tail-coercivity-v1"]
    source: SourceLedger
    endpoints: EndpointLedger
    factors: FactorLedger
    coercivity: CoercivityLedger
    truth: TruthBoundary
    mathematical_sha256: Sha256Digest

    @model_validator(mode="after")
    def mathematical_digest_reconstructs(self) -> Self:
        expected = _mathematical_digest(
            self.source,
            self.endpoints,
            self.factors,
            self.coercivity,
            self.truth,
        )
        if self.mathematical_sha256 != expected:
            raise ValueError("the B174 mathematical digest drifted")
        return self


class EvidenceArtifact(StrictCertificateModel):
    role: EvidenceArtifactRole
    path: ArtifactPath
    sha256: Sha256Digest


class B174EvidenceSummary(StrictCertificateModel):
    schema_version: Literal["b174-exact-tail-coercivity-summary-v1"]
    scope: Literal["analytic_pure_tail_coercivity_at_v12_only"]
    artifacts: tuple[EvidenceArtifact, EvidenceArtifact, EvidenceArtifact]
    mathematical_sha256: Sha256Digest
    exact_combined_e_coefficient_lower: Literal["-280956994951415/1445836900547"]
    exact_combined_tail_contribution: Literal["-280956994951415/208200513678768"]
    exact_lower_bound: Literal["5792443723355714785/12850343904767239728"]
    exact_target: Literal["11/25"]
    exact_margin: Literal["3457310131453232617/321258597619180993200"]
    truth_boundary: TruthBoundary

    @model_validator(mode="after")
    def summary_is_semantically_closed(self) -> Self:
        expected_rows = (
            (
                "python_source",
                "src/ns_persistence/certification/stationary_tail_coercivity.py",
            ),
            ("proof", "proofs/b174-exact-tail-coercivity.md"),
            (
                "certificate",
                "research/runs/b174-exact-tail-coercivity/b174-exact-tail-coercivity.json",
            ),
        )
        observed_rows = tuple((row.role, row.path) for row in self.artifacts)
        if observed_rows != expected_rows:
            raise ValueError("the B174 evidence summary artifact roles drifted")
        if self.truth_boundary.verdict != "EXACT_V12_PURE_TAIL_COERCIVITY_ONLY":
            raise ValueError("the B174 evidence summary truth boundary drifted")
        return self


class B174DependencyPaths(StrictCertificateModel):
    b168_summary: Path
    b168_python_source: Path
    b168_cpp_source: Path
    b168_certificate: Path
    b170_summary: Path
    b170_python_source: Path
    b170_cpp_source: Path
    b170_certificate: Path


class _SummaryArtifact(DependencyProjectionModel):
    path: str
    sha256: Sha256Digest


class _B168Summary(DependencyProjectionModel):
    schema_version: Literal["b168-directed-tail-summary-v1"]
    artifacts: tuple[_SummaryArtifact, ...]
    multiplier_upper: Literal["47638013/45200000"]


class _B170Summary(DependencyProjectionModel):
    schema_version: Literal["b170-canonical-center-summary-v1"]
    artifacts: tuple[_SummaryArtifact, ...]
    mathematical_sha256: Literal["1e685907917fa38bef38aa9fcfceee49bfecefe97a293facbfdf2f2b1b10ec6c"]


class _B168Multiplier(DependencyProjectionModel):
    definition: Literal["M_F=sup_x(||grad(v12)(x)||_F+2||curl(v12)(x)||_2)"]
    upper_numerator: Literal[47638013]
    upper_denominator: Literal[45200000]
    partial_exact_multiplier_theorem_proved: Literal[True]


class _B168Truth(DependencyProjectionModel):
    d_s_e_tail_coercivity_certified: Literal[False]
    low_collar_cross_bound_certified: Literal[False]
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


def canonical_dependency_paths() -> B174DependencyPaths:
    return B174DependencyPaths(
        b168_summary=Path(EXPECTED_ARTIFACTS[0][1]),
        b168_python_source=Path(EXPECTED_ARTIFACTS[1][1]),
        b168_cpp_source=Path(EXPECTED_ARTIFACTS[2][1]),
        b168_certificate=Path(EXPECTED_ARTIFACTS[3][1]),
        b170_summary=Path(EXPECTED_ARTIFACTS[4][1]),
        b170_python_source=Path(EXPECTED_ARTIFACTS[5][1]),
        b170_cpp_source=Path(EXPECTED_ARTIFACTS[6][1]),
        b170_certificate=Path(EXPECTED_ARTIFACTS[7][1]),
    )


def tail_coercivity_lower_bound(
    dissipation_upper: Fraction,
    enstrophy_upper: Fraction,
    stretching_lower: Fraction,
    multiplier_upper: Fraction,
    cutoff: PositiveInteger,
) -> Fraction:
    if min(dissipation_upper, enstrophy_upper, stretching_lower, multiplier_upper) <= 0:
        raise ValueError("the tail-coercivity endpoints must be positive")
    if cutoff <= 0:
        raise ValueError("the Fourier cutoff must be positive")
    cutoff_squared = cutoff * cutoff
    combined_coefficient = Fraction(3, 1) / enstrophy_upper - (
        Fraction(8, 1) * multiplier_upper / stretching_lower
    )
    if combined_coefficient >= 0:
        raise ValueError("the combined E-norm coefficient must be strictly negative")
    return Fraction(6, 1) / dissipation_upper + combined_coefficient / cutoff_squared


def _digest_json(value: JsonValue) -> str:
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _mathematical_digest(
    source: SourceLedger,
    endpoints: EndpointLedger,
    factors: FactorLedger,
    coercivity: CoercivityLedger,
    truth: TruthBoundary,
) -> str:
    payload: JsonValue = {
        "source": source.model_dump(mode="json"),
        "endpoints": endpoints.model_dump(mode="json"),
        "factors": factors.model_dump(mode="json"),
        "coercivity": coercivity.model_dump(mode="json"),
        "truth": truth.model_dump(mode="json"),
    }
    return _digest_json(payload)


def _summary_hashes(summary: _B168Summary | _B170Summary) -> dict[str, str]:
    return {row.path: row.sha256 for row in summary.artifacts}


def _artifact_records(paths: B174DependencyPaths) -> ArtifactTuple:
    ordered_paths = (
        paths.b168_summary,
        paths.b168_python_source,
        paths.b168_cpp_source,
        paths.b168_certificate,
        paths.b170_summary,
        paths.b170_python_source,
        paths.b170_cpp_source,
        paths.b170_certificate,
    )
    records = tuple(
        ArtifactRecord(role=role, path=path.as_posix(), sha256=sha256(path))
        for (role, _, _), path in zip(EXPECTED_ARTIFACTS, ordered_paths, strict=True)
    )
    return (
        records[0],
        records[1],
        records[2],
        records[3],
        records[4],
        records[5],
        records[6],
        records[7],
    )


def build_b174_tail_coercivity(
    dependencies: B174DependencyPaths,
) -> B174TailCoercivityCertificate:
    artifacts = _artifact_records(dependencies)
    source = SourceLedger(
        artifacts=artifacts,
        b168_schema_version="b168-directed-tail-multiplier-v1",
        b170_schema_version="b170-canonical-center-bridge-v1",
        b168_summary_locks_multiplier=True,
        b170_summary_locks_center_bridge=True,
        dependencies_reconstructed_from_frozen_bytes=True,
    )

    b168_summary = _B168Summary.model_validate_json(
        dependencies.b168_summary.read_text(), strict=True
    )
    b170_summary = _B170Summary.model_validate_json(
        dependencies.b170_summary.read_text(), strict=True
    )
    b168_certificate = _B168Certificate.model_validate_json(
        dependencies.b168_certificate.read_text(), strict=True
    )
    b170_certificate = B170CanonicalCenterBridgeCertificate.model_validate_json(
        dependencies.b170_certificate.read_text(), strict=True
    )
    b168_hashes = _summary_hashes(b168_summary)
    b170_hashes = _summary_hashes(b170_summary)
    for artifact in artifacts[1:4]:
        if b168_hashes.get(artifact.path) != artifact.sha256:
            raise ValueError("the B168 summary does not lock a B174 dependency")
    for artifact in artifacts[5:8]:
        if b170_hashes.get(artifact.path) != artifact.sha256:
            raise ValueError("the B170 summary does not lock a B174 dependency")

    multiplier = Fraction(
        b168_certificate.multiplier.upper_numerator,
        b168_certificate.multiplier.upper_denominator,
    )
    dissipation = b170_certificate.quadratic.dissipation_gate.upper.as_fraction()
    enstrophy = b170_certificate.quadratic.enstrophy_gate.upper.as_fraction()
    stretching = b170_certificate.stretching.target.lower.as_fraction()
    endpoints = EndpointLedger(
        cutoff=CUTOFF,
        cutoff_squared=CUTOFF_SQUARED,
        multiplier_upper=ExactRational.from_fraction(multiplier),
        dissipation_upper=ExactRational.from_fraction(dissipation),
        enstrophy_upper=ExactRational.from_fraction(enstrophy),
        stretching_lower=ExactRational.from_fraction(stretching),
        multiplier_endpoint_role="upper",
        dissipation_endpoint_role="upper",
        enstrophy_endpoint_role="upper",
        stretching_endpoint_role="lower",
        center_support="strict_rho12",
        tail_support="all_signed_modes_with_|k|>=12",
    )
    factors = FactorLedger(
        full_negative_hessian=(
            "-D2logTheta=-4*D2S/S+4*DS_tensor_DS/S^2+3*D2e/e-3*De_tensor_De/e^2+3*D2D/D-3*DD_tensor_DD/D^2"
        ),
        pure_tail_disjointness="De(v12)[t]=DD(v12)[t]=0",
        enstrophy_second_variation="D2e[t,t]=||t||_E^2",
        dissipation_second_variation="D2D[t,t]=2*||t||_X^2",
        stretching_second_variation_bound=("abs(D2S(v12)[t,t])<=2*M*||t||_E^2"),
        tail_fourier_weight="||t||_E^2<=||t||_X^2/K^2",
        favorable_rank_one_term="4*DS(v12)[t]^2/S^2>=0",
        favorable_rank_one_dropped_as_complete_square=True,
        stretching_log_factor=4,
        stretching_hessian_factor=2,
        enstrophy_log_factor=3,
        enstrophy_hessian_factor=1,
        dissipation_log_factor=3,
        dissipation_hessian_factor=2,
        final_stretching_loss_factor=8,
        final_enstrophy_factor=3,
        final_dissipation_factor=6,
        pre_tail_conversion_bound=("Q(t)>=6/D*||t||_X^2+(3/e-8*M/S)*||t||_E^2"),
        endpoint_combination="C_lo=3/e_hi-8*M_hi/S_lo",
        combined_coefficient_sign="C_lo<0",
        negative_tail_conversion=("C_lo*||t||_E^2>=C_lo*||t||_X^2/K^2"),
        tail_conversion_applied_only_after_combining=True,
        coercivity_formula="6/D_hi+C_lo/K^2",
    )
    dissipation_term = Fraction(6, 1) / dissipation
    combined_coefficient = Fraction(3, 1) / enstrophy - (Fraction(8, 1) * multiplier / stretching)
    combined_tail_contribution = combined_coefficient / CUTOFF_SQUARED
    lower = tail_coercivity_lower_bound(
        dissipation,
        enstrophy,
        stretching,
        multiplier,
        CUTOFF,
    )
    coercivity = CoercivityLedger(
        dissipation_contribution=ExactRational.from_fraction(dissipation_term),
        combined_e_coefficient_lower=ExactRational.from_fraction(combined_coefficient),
        combined_e_coefficient_strictly_negative=True,
        combined_tail_contribution=ExactRational.from_fraction(combined_tail_contribution),
        lower_bound=ExactRational.from_fraction(lower),
        target=ExactRational.from_fraction(COERCIVITY_TARGET),
        strict_margin=ExactRational.from_fraction(lower - COERCIVITY_TARGET),
        strict_target_proved=True,
    )
    truth = TruthBoundary(
        analytic_pure_tail_coercivity_at_v12_certified=True,
        exact_restricted_residual_certified=False,
        low_block_coercivity_certified=False,
        low_collar_cross_bound_certified=False,
        stationary_root_certified=False,
        local_maximality_certified=False,
        ward_multiplier_elimination_certified=False,
        nse_regularity_proved=False,
        clay_problem_solved=False,
        b172_dependency_used=False,
        verdict="EXACT_V12_PURE_TAIL_COERCIVITY_ONLY",
    )
    digest = _mathematical_digest(source, endpoints, factors, coercivity, truth)
    certificate = B174TailCoercivityCertificate(
        schema_version="b174-exact-tail-coercivity-v1",
        source=source,
        endpoints=endpoints,
        factors=factors,
        coercivity=coercivity,
        truth=truth,
        mathematical_sha256=digest,
    )
    return B174TailCoercivityCertificate.model_validate(certificate.model_dump())


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    arguments = parser.parse_args()
    certificate = build_b174_tail_coercivity(canonical_dependency_paths())
    arguments.output.write_text(certificate.model_dump_json(indent=2) + "\n")


if __name__ == "__main__":
    main()
