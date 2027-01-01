from __future__ import annotations

import argparse
import hashlib
import json
from fractions import Fraction
from pathlib import Path
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.certification import b182_semigroup_range_frontier as b183

type DependencyRole = Literal[
    "b181_source",
    "b181_proof",
    "b181_certificate",
    "b181_summary",
    "b182_source",
    "b182_proof",
    "b182_certificate",
    "b182_summary",
    "b183_source",
    "b183_proof",
    "b183_certificate",
    "b183_summary",
]
type EvidenceRole = Literal[
    "python_source",
    "proof",
    "research_record",
    "evidence_readme",
    "certificate",
    "test",
]

PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
Sha256Digest = Annotated[
    str,
    Strict(),
    Field(min_length=64, max_length=64, pattern=r"^[0-9a-f]{64}$"),
]
ArtifactPath = Annotated[str, Strict(), Field(min_length=1, max_length=512)]

SEALED_B183_COMMIT: Literal["3666e810e339453a450a82a86e80b4eba428201f"] = (
    "3666e810e339453a450a82a86e80b4eba428201f"
)
B183_MATHEMATICAL_SHA256: Literal[
    "f4d1f76e620042bef4e048e1b2bdd749ac183bdf48eb7db981c6a2f7d1737aa8"
] = "f4d1f76e620042bef4e048e1b2bdd749ac183bdf48eb7db981c6a2f7d1737aa8"
B183_ROOT_INTERVAL: Literal["32<z_star<100"] = "32<z_star<100"
B183_ROOT_LOWER: Literal[32] = 32
ONE_PLUS_B183_ROOT_LOWER: Literal[33] = 33
EXPECTED_B184_MATHEMATICAL_SHA256: Literal[
    "31c070f81782a388ad8149e6e43fd89ab68077dc1adc5b9c1bd41e869a828a89"
] = "31c070f81782a388ad8149e6e43fd89ab68077dc1adc5b9c1bd41e869a828a89"
CONCENTRATION: Literal[10_000_000] = 10_000_000
RELATIVE_LOWER = Fraction(99, 100)
RELATIVE_UPPER = Fraction(101, 100)
EUCLIDEAN_ENSTROPHY_RATIO = Fraction(87_129, 65_536)
EUCLIDEAN_DISSIPATION_RATIO = Fraction(1_316_919, 32_768)
EUCLIDEAN_STRETCHING_RATIO = Fraction(185, 7776)

EXPECTED_DEPENDENCIES: tuple[tuple[DependencyRole, str, str], ...] = (
    (
        "b181_source",
        "src/ns_persistence/certification/stationary_shape_kinetic_contact_exclusion.py",
        "ce715f4f40d6e4e88f31379bb83ebfafa8d0fe21e2989d25df7b454a60db84ef",
    ),
    (
        "b181_proof",
        "proofs/b181-kinetic-contact-exclusion.md",
        "23af65f1d04d0172f2f2dfa0adde82ab53f85cd6b632c6927224ed6cd490d8e7",
    ),
    (
        "b181_certificate",
        "research/runs/b181-kinetic-contact-exclusion/b181-kinetic-contact-exclusion.json",
        "c370c6c09732abb46c2a1a835f140dd962c9b0bc4ad056a7ccd3dc0f7e9ace2d",
    ),
    (
        "b181_summary",
        "research/runs/b181-kinetic-contact-exclusion/b181-summary.json",
        "33f6a8245d16db2a3378e6e7a389259d1e38c4bee410b046160d6d7960a32c08",
    ),
    (
        "b182_source",
        "src/ns_persistence/certification/periodized_gaussian_ray_optimum.py",
        "1d11868e8ca76d82225fb10ac8331810675ad62ea610c6f96370651217f30b43",
    ),
    (
        "b182_proof",
        "proofs/b182-one-peak-periodized-gaussian-ray-optimum.md",
        "fb99042e6b1514ecf196fdefddd5f45ffcf7e0738642027a35b981ec5c82f01b",
    ),
    (
        "b182_certificate",
        (
            "research/runs/b182-one-peak-periodized-gaussian-ray-optimum/"
            "b182-one-peak-periodized-gaussian-ray-optimum.json"
        ),
        "566e7cbeb66930dc44f5ef07289470e8416c4f79ffd1071102b2378fb39aedef",
    ),
    (
        "b182_summary",
        "research/runs/b182-one-peak-periodized-gaussian-ray-optimum/b182-summary.json",
        "6ab3c0725dec0093e27155e8bb03eea8f392a5667e351f80d586b557948cdcdf",
    ),
    (
        "b183_source",
        "src/ns_persistence/certification/b182_semigroup_range_frontier.py",
        "7c71e771745be9f513f4aede380890d13e73cf30f00a664d94d56f2740bb1e26",
    ),
    (
        "b183_proof",
        "proofs/b183-b182-semigroup-range-frontier.md",
        "32c524045c4fadbe15ea05c1c3bb6b4b0d12829653d32955ee2fc8f6104ac801",
    ),
    (
        "b183_certificate",
        (
            "research/runs/b183-b182-semigroup-range-frontier/"
            "b183-b182-semigroup-range-frontier.json"
        ),
        "a90386db73e3b3795a8564167f2bd8f8ee16240db253ab8ed3bb24c83367e32d",
    ),
    (
        "b183_summary",
        "research/runs/b183-b182-semigroup-range-frontier/b183-summary.json",
        "b1a88b728dc26c85d22ce204d1136a96ca6daf92542b5fcee9bf34421263ab97",
    ),
)

EXPECTED_EVIDENCE_ARTIFACTS: tuple[tuple[EvidenceRole, str], ...] = (
    (
        "python_source",
        "src/ns_persistence/certification/b182_first_contact_fuel_obstruction.py",
    ),
    ("proof", "proofs/b184-b182-accumulated-kinetic-first-contact-exclusion.md"),
    (
        "research_record",
        "research/b184-b182-accumulated-kinetic-first-contact-exclusion.md",
    ),
    (
        "evidence_readme",
        "research/runs/b184-b182-accumulated-kinetic-first-contact-exclusion/README.md",
    ),
    (
        "certificate",
        (
            "research/runs/b184-b182-accumulated-kinetic-first-contact-exclusion/"
            "b184-b182-accumulated-kinetic-first-contact-exclusion.json"
        ),
    ),
    ("test", "tests/test_b184_b182_first_contact_fuel_obstruction.py"),
)


class ExactRational(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    numerator: int
    denominator: PositiveInteger

    @model_validator(mode="after")
    def reduced(self) -> Self:
        value = Fraction(self.numerator, self.denominator)
        if (value.numerator, value.denominator) != (self.numerator, self.denominator):
            raise ValueError("exact rational must be reduced")
        return self

    @classmethod
    def from_fraction(cls, value: Fraction) -> ExactRational:
        return cls(numerator=value.numerator, denominator=value.denominator)

    def as_fraction(self) -> Fraction:
        return Fraction(self.numerator, self.denominator)


class DependencyArtifact(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    role: DependencyRole
    path: ArtifactPath
    sha256: Sha256Digest


class B183EnstrophyDropExcerpt(BaseModel):
    model_config = ConfigDict(extra="ignore", frozen=True)

    root_interval: Literal["32<z_star<100"]


class B183CertificateExcerpt(BaseModel):
    model_config = ConfigDict(extra="ignore", frozen=True)

    mathematical_sha256: Literal["f4d1f76e620042bef4e048e1b2bdd749ac183bdf48eb7db981c6a2f7d1737aa8"]
    enstrophy_drop: B183EnstrophyDropExcerpt


class SourceLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    sealed_b183_commit: Literal["3666e810e339453a450a82a86e80b4eba428201f"]
    b183_mathematical_sha256: Literal[
        "f4d1f76e620042bef4e048e1b2bdd749ac183bdf48eb7db981c6a2f7d1737aa8"
    ]
    b183_root_interval: Literal["32<z_star<100"]
    dependencies: tuple[DependencyArtifact, ...]

    @model_validator(mode="after")
    def exact_dependencies(self) -> Self:
        expected = tuple(
            DependencyArtifact(role=role, path=path, sha256=digest)
            for role, path, digest in EXPECTED_DEPENDENCIES
        )
        if self.dependencies != expected:
            raise ValueError("B184 dependency closure drifted")
        return self


class NormalizationLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    torus: Literal["T3=(R/(2*pi*Z))^3"]
    kinetic_energy: Literal["H=(1/2)*sum_k_abs(u_k)^2"]
    enstrophy: Literal["E=(1/2)*sum_k_abs(k)^2*abs(u_k)^2"]
    energy_identity: Literal["H_prime=-2*nu*E"]
    poincare: Literal["H<=E_for_mean_zero_fields"]
    launch_enstrophy: Literal["E0=E(0)>0"]
    logarithmic_enstrophy: Literal["sigma=log(E/E0)"]
    normalized_gap_ratio: Literal["b=nu^3*E_prime/(gamma*E0*E^2*(1+sigma))=1+F/(C0*(1+sigma))"]
    spent_kinetic_fuel: Literal[
        "kappa(t)=gamma*E0*(H(t0)-H(t))/(2*nu^4)_after_last_t0_with_E(t0)=E0"
    ]
    logarithmic_height: Literal["y=log(1+sigma)"]


class FuelIdentityLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    fuel_rate: Literal["kappa_dot=gamma*E0*E/nu^3>0"]
    logarithmic_height_rate: Literal["y_dot=E_prime/(E*(1+sigma))"]
    speed_limit_identity: Literal["dy/dkappa=b_without_dividing_by_E_prime"]
    first_contact_precondition: Literal[
        "after_last_E_equals_E0_time_before_a_first_nonnegative_gap_contact_sigma>=0_and_b<=1"
    ]
    necessary_initial_fuel: Literal[
        "log(1+sigma_star)<=kappa_star<=gamma*E0*H(t0)/(2*nu^4)<=gamma*(E0/nu^2)^2/2"
    ]
    handles_multiple_production_arcs: Literal[True]
    requires_monotone_enstrophy_history: Literal[False]
    sample_e0: ExactRational
    sample_e: ExactRational
    sample_r: ExactRational
    sample_nu: ExactRational
    sample_gamma: ExactRational
    sample_one_plus_sigma: ExactRational
    sample_fuel_rate: ExactRational
    sample_height_rate: ExactRational
    sample_b: ExactRational
    sample_height_per_fuel: ExactRational

    @model_validator(mode="after")
    def exact_sample(self) -> Self:
        e0 = self.sample_e0.as_fraction()
        energy = self.sample_e.as_fraction()
        production = self.sample_r.as_fraction()
        viscosity = self.sample_nu.as_fraction()
        gamma = self.sample_gamma.as_fraction()
        one_plus_sigma = self.sample_one_plus_sigma.as_fraction()
        fuel_rate = gamma * e0 * energy / viscosity**3
        height_rate = production / (energy * one_plus_sigma)
        b = viscosity**3 * production / (gamma * e0 * energy**2 * one_plus_sigma)
        height_per_fuel = height_rate / fuel_rate
        if self.sample_fuel_rate.as_fraction() != fuel_rate:
            raise ValueError("kinetic-fuel rate drifted")
        if self.sample_height_rate.as_fraction() != height_rate:
            raise ValueError("logarithmic-height rate drifted")
        if self.sample_b.as_fraction() != b:
            raise ValueError("normalized gap ratio drifted")
        if self.sample_height_per_fuel.as_fraction() != height_per_fuel:
            raise ValueError("kinetic-fuel speed law drifted")
        if height_per_fuel != b:
            raise ValueError("dy/dkappa identity failed independent reconstruction")
        return self


class B182FuelBoundLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    concentration: Literal[10_000_000]
    relative_lower: ExactRational
    relative_upper: ExactRational
    euclidean_enstrophy_ratio: ExactRational
    euclidean_dissipation_ratio: ExactRational
    euclidean_stretching_ratio: ExactRational
    b183_root_lower: Literal[32]
    one_plus_b183_root_lower: Literal[33]
    moment_pi_bounds: Literal["sqrt(2)<3/2_and_pi<4_bound_pi^4*S^2/(18*E^2*D*(1+z))"]
    reference_identity: Literal["E_ref/nu^2=pi^4*S(V)^2/(18*E(V)^2*D(V)*(1+z_star))"]
    reference_enstrophy_over_nu_squared_upper: ExactRational
    reference_enstrophy_comparison: Literal["E_ref/nu^2<U<5"]
    gamma_upper: ExactRational
    initial_fuel_comparison: Literal["gamma*(E_ref/nu^2)^2/2<25/48<1"]
    exponential_comparison: Literal["exp(1)<11/4_implies_exp(3)<1331/64<33"]
    required_fuel_comparison: Literal["log(1+z_star)>log(33)>3"]

    @model_validator(mode="after")
    def exact_bounds(self) -> Self:
        if self.relative_lower.as_fraction() != RELATIVE_LOWER:
            raise ValueError("relative lower bound drifted")
        if self.relative_upper.as_fraction() != RELATIVE_UPPER:
            raise ValueError("relative upper bound drifted")
        if self.euclidean_enstrophy_ratio.as_fraction() != EUCLIDEAN_ENSTROPHY_RATIO:
            raise ValueError("Euclidean enstrophy ratio drifted")
        if self.euclidean_dissipation_ratio.as_fraction() != EUCLIDEAN_DISSIPATION_RATIO:
            raise ValueError("Euclidean dissipation ratio drifted")
        if self.euclidean_stretching_ratio.as_fraction() != EUCLIDEAN_STRETCHING_RATIO:
            raise ValueError("Euclidean stretching ratio drifted")
        if self.one_plus_b183_root_lower != self.b183_root_lower + 1:
            raise ValueError("B183 root-to-denominator derivation drifted")
        reference_upper = _reference_enstrophy_over_nu_squared_upper(self.b183_root_lower)
        if self.reference_enstrophy_over_nu_squared_upper.as_fraction() != reference_upper:
            raise ValueError("B182 reference enstrophy upper bound drifted")
        if not reference_upper < 5:
            raise ValueError("B182 reference enstrophy bound no longer closes below five")
        if self.gamma_upper.as_fraction() != Fraction(1, 24):
            raise ValueError("gamma upper bound drifted")
        if not Fraction(5**2, 48) < 1:
            raise ValueError("kinetic-fuel upper comparison failed")
        if not Fraction(1331, 64) < 33:
            raise ValueError("logarithmic fuel lower comparison failed")
        return self


class TruthBoundary(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    exact_kinetic_fuel_identity_certified: Literal[True]
    exact_b182_reference_fuel_upper_certified: Literal[True]
    b182_as_first_upward_contact_excluded: Literal[True]
    b182_preimage_implies_strictly_earlier_contact: Literal[True]
    b182_forward_preimage_excluded: Literal[False]
    earlier_dangerous_contact_constructed: Literal[False]
    arbitrary_first_contact_excluded: Literal[False]
    global_continuation_certified: Literal[False]
    blowup_certified: Literal[False]
    nse_regularity_certified: Literal[False]
    clay_problem_solved: Literal[False]
    verdict: Literal["EXACT_B182_ACCUMULATED_KINETIC_FIRST_CONTACT_EXCLUSION_ONLY"]


class MathematicalPayload(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    source: SourceLedger
    normalization: NormalizationLedger
    fuel_identity: FuelIdentityLedger
    b182_bound: B182FuelBoundLedger
    truth: TruthBoundary


class B184B182FirstContactFuelObstructionCertificate(MathematicalPayload):
    schema_version: Literal["b184-b182-first-contact-fuel-obstruction-v1"]
    mathematical_sha256: Sha256Digest

    @model_validator(mode="after")
    def exact_digest(self) -> Self:
        payload = MathematicalPayload.model_validate(
            self.model_dump(exclude={"schema_version", "mathematical_sha256"})
        )
        if self.mathematical_sha256 != mathematical_digest(payload):
            raise ValueError("B184 mathematical payload digest mismatch")
        return self


class EvidenceArtifact(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    role: EvidenceRole
    path: ArtifactPath
    sha256: Sha256Digest


class B184EvidenceSummary(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    schema_version: Literal["b184-b182-first-contact-fuel-obstruction-summary-v1"]
    scope: Literal["b182_accumulated_kinetic_first_contact_exclusion_only"]
    artifacts: tuple[
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
    ]
    mathematical_sha256: Sha256Digest
    speed_law: Literal["d_log(1+sigma)/d_kappa=b_without_dividing_by_E_prime"]
    b182_decision: Literal["first_nonnegative_gap_contact_excluded_but_preimage_not_excluded"]
    next_gate: Literal["genuinely_3D_accumulated_kinetic_action_search"]
    truth_boundary: TruthBoundary

    @model_validator(mode="after")
    def canonical_artifacts(self) -> Self:
        observed = tuple((artifact.role, artifact.path) for artifact in self.artifacts)
        if observed != EXPECTED_EVIDENCE_ARTIFACTS:
            raise ValueError("B184 summary artifact roles or paths drifted")
        return self


class B184DependencyPaths(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    root: Path


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _reference_enstrophy_over_nu_squared_upper(root_lower: PositiveInteger) -> Fraction:
    relative_factor = RELATIVE_UPPER**2 / RELATIVE_LOWER**3
    euclidean_factor = EUCLIDEAN_STRETCHING_RATIO**2 / (
        EUCLIDEAN_ENSTROPHY_RATIO**2 * EUCLIDEAN_DISSIPATION_RATIO
    )
    return Fraction(128 * CONCENTRATION, 81 * (root_lower + 1)) * relative_factor * euclidean_factor


def _source_ledger(root: Path) -> SourceLedger:
    dependencies = tuple(
        DependencyArtifact(role=role, path=path, sha256=sha256(root / path))
        for role, path, _ in EXPECTED_DEPENDENCIES
    )
    b183_certificate_path = root / next(
        path for role, path, _ in EXPECTED_DEPENDENCIES if role == "b183_certificate"
    )
    b183_certificate = B183CertificateExcerpt.model_validate_json(
        b183_certificate_path.read_text(), strict=True
    )
    return SourceLedger(
        sealed_b183_commit=SEALED_B183_COMMIT,
        b183_mathematical_sha256=b183_certificate.mathematical_sha256,
        b183_root_interval=b183_certificate.enstrophy_drop.root_interval,
        dependencies=dependencies,
    )


def _normalization() -> NormalizationLedger:
    return NormalizationLedger(
        torus="T3=(R/(2*pi*Z))^3",
        kinetic_energy="H=(1/2)*sum_k_abs(u_k)^2",
        enstrophy="E=(1/2)*sum_k_abs(k)^2*abs(u_k)^2",
        energy_identity="H_prime=-2*nu*E",
        poincare="H<=E_for_mean_zero_fields",
        launch_enstrophy="E0=E(0)>0",
        logarithmic_enstrophy="sigma=log(E/E0)",
        normalized_gap_ratio=("b=nu^3*E_prime/(gamma*E0*E^2*(1+sigma))=1+F/(C0*(1+sigma))"),
        spent_kinetic_fuel=("kappa(t)=gamma*E0*(H(t0)-H(t))/(2*nu^4)_after_last_t0_with_E(t0)=E0"),
        logarithmic_height="y=log(1+sigma)",
    )


def _fuel_identity() -> FuelIdentityLedger:
    e0 = Fraction(2)
    energy = Fraction(3)
    production = Fraction(5)
    viscosity = Fraction(7)
    gamma = Fraction(11, 13)
    one_plus_sigma = Fraction(3, 2)
    fuel_rate = gamma * e0 * energy / viscosity**3
    height_rate = production / (energy * one_plus_sigma)
    b = viscosity**3 * production / (gamma * e0 * energy**2 * one_plus_sigma)
    return FuelIdentityLedger(
        fuel_rate="kappa_dot=gamma*E0*E/nu^3>0",
        logarithmic_height_rate="y_dot=E_prime/(E*(1+sigma))",
        speed_limit_identity="dy/dkappa=b_without_dividing_by_E_prime",
        first_contact_precondition=(
            "after_last_E_equals_E0_time_before_a_first_nonnegative_gap_contact_sigma>=0_and_b<=1"
        ),
        necessary_initial_fuel=(
            "log(1+sigma_star)<=kappa_star<=gamma*E0*H(t0)/(2*nu^4)<=gamma*(E0/nu^2)^2/2"
        ),
        handles_multiple_production_arcs=True,
        requires_monotone_enstrophy_history=False,
        sample_e0=ExactRational.from_fraction(e0),
        sample_e=ExactRational.from_fraction(energy),
        sample_r=ExactRational.from_fraction(production),
        sample_nu=ExactRational.from_fraction(viscosity),
        sample_gamma=ExactRational.from_fraction(gamma),
        sample_one_plus_sigma=ExactRational.from_fraction(one_plus_sigma),
        sample_fuel_rate=ExactRational.from_fraction(fuel_rate),
        sample_height_rate=ExactRational.from_fraction(height_rate),
        sample_b=ExactRational.from_fraction(b),
        sample_height_per_fuel=ExactRational.from_fraction(height_rate / fuel_rate),
    )


def _b182_bound(root_lower: Literal[32]) -> B182FuelBoundLedger:
    reference_upper = _reference_enstrophy_over_nu_squared_upper(root_lower)
    return B182FuelBoundLedger(
        concentration=CONCENTRATION,
        relative_lower=ExactRational.from_fraction(RELATIVE_LOWER),
        relative_upper=ExactRational.from_fraction(RELATIVE_UPPER),
        euclidean_enstrophy_ratio=ExactRational.from_fraction(EUCLIDEAN_ENSTROPHY_RATIO),
        euclidean_dissipation_ratio=ExactRational.from_fraction(EUCLIDEAN_DISSIPATION_RATIO),
        euclidean_stretching_ratio=ExactRational.from_fraction(EUCLIDEAN_STRETCHING_RATIO),
        b183_root_lower=root_lower,
        one_plus_b183_root_lower=ONE_PLUS_B183_ROOT_LOWER,
        moment_pi_bounds=("sqrt(2)<3/2_and_pi<4_bound_pi^4*S^2/(18*E^2*D*(1+z))"),
        reference_identity=("E_ref/nu^2=pi^4*S(V)^2/(18*E(V)^2*D(V)*(1+z_star))"),
        reference_enstrophy_over_nu_squared_upper=ExactRational.from_fraction(reference_upper),
        reference_enstrophy_comparison="E_ref/nu^2<U<5",
        gamma_upper=ExactRational.from_fraction(Fraction(1, 24)),
        initial_fuel_comparison="gamma*(E_ref/nu^2)^2/2<25/48<1",
        exponential_comparison="exp(1)<11/4_implies_exp(3)<1331/64<33",
        required_fuel_comparison="log(1+z_star)>log(33)>3",
    )


def _truth() -> TruthBoundary:
    return TruthBoundary(
        exact_kinetic_fuel_identity_certified=True,
        exact_b182_reference_fuel_upper_certified=True,
        b182_as_first_upward_contact_excluded=True,
        b182_preimage_implies_strictly_earlier_contact=True,
        b182_forward_preimage_excluded=False,
        earlier_dangerous_contact_constructed=False,
        arbitrary_first_contact_excluded=False,
        global_continuation_certified=False,
        blowup_certified=False,
        nse_regularity_certified=False,
        clay_problem_solved=False,
        verdict="EXACT_B182_ACCUMULATED_KINETIC_FIRST_CONTACT_EXCLUSION_ONLY",
    )


def mathematical_digest(payload: MathematicalPayload) -> str:
    canonical = json.dumps(payload.model_dump(mode="json"), sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode()).hexdigest()


def build_b184_b182_first_contact_fuel_obstruction(
    paths: B184DependencyPaths,
) -> B184B182FirstContactFuelObstructionCertificate:
    source = _source_ledger(paths.root)
    payload = MathematicalPayload(
        source=source,
        normalization=_normalization(),
        fuel_identity=_fuel_identity(),
        b182_bound=_b182_bound(B183_ROOT_LOWER),
        truth=_truth(),
    )
    return B184B182FirstContactFuelObstructionCertificate(
        schema_version="b184-b182-first-contact-fuel-obstruction-v1",
        **payload.model_dump(),
        mathematical_sha256=mathematical_digest(payload),
    )


def _relative(path: Path, root: Path) -> str:
    return path.resolve().relative_to(root.resolve()).as_posix()


def build_b184_summary(
    root: Path,
    evidence_paths: tuple[Path, Path, Path, Path, Path, Path],
) -> B184EvidenceSummary:
    certificate_path = evidence_paths[-2]
    certificate = B184B182FirstContactFuelObstructionCertificate.model_validate_json(
        certificate_path.read_text(), strict=True
    )
    roles: tuple[EvidenceRole, ...] = (
        "python_source",
        "proof",
        "research_record",
        "evidence_readme",
        "certificate",
        "test",
    )
    rows = tuple(
        EvidenceArtifact(role=role, path=_relative(path, root), sha256=sha256(path))
        for role, path in zip(roles, evidence_paths, strict=True)
    )
    return B184EvidenceSummary(
        schema_version="b184-b182-first-contact-fuel-obstruction-summary-v1",
        scope="b182_accumulated_kinetic_first_contact_exclusion_only",
        artifacts=(rows[0], rows[1], rows[2], rows[3], rows[4], rows[5]),
        mathematical_sha256=certificate.mathematical_sha256,
        speed_law="d_log(1+sigma)/d_kappa=b_without_dividing_by_E_prime",
        b182_decision="first_nonnegative_gap_contact_excluded_but_preimage_not_excluded",
        next_gate="genuinely_3D_accumulated_kinetic_action_search",
        truth_boundary=certificate.truth,
    )


def verify_b184_summary(
    paths: B184DependencyPaths,
    summary_path: Path,
) -> B184EvidenceSummary:
    summary = B184EvidenceSummary.model_validate_json(summary_path.read_text(), strict=True)
    for artifact in summary.artifacts:
        artifact_path = paths.root / artifact.path
        if not artifact_path.is_file():
            raise ValueError(f"B184 summary artifact missing: {artifact.role}")
        if sha256(artifact_path) != artifact.sha256:
            raise ValueError(f"B184 summary artifact digest mismatch: {artifact.role}")
    certificate_artifact = summary.artifacts[4]
    certificate = B184B182FirstContactFuelObstructionCertificate.model_validate_json(
        (paths.root / certificate_artifact.path).read_text(), strict=True
    )
    for dependency in certificate.source.dependencies:
        dependency_path = paths.root / dependency.path
        if not dependency_path.is_file():
            raise ValueError(f"B184 dependency missing: {dependency.role}")
        if sha256(dependency_path) != dependency.sha256:
            raise ValueError(f"B184 dependency digest mismatch: {dependency.role}")
    b183_summary_path = paths.root / next(
        dependency.path
        for dependency in certificate.source.dependencies
        if dependency.role == "b183_summary"
    )
    b183.verify_b183_summary(b183.B183DependencyPaths(root=paths.root), b183_summary_path)
    b183_certificate_path = paths.root / next(
        dependency.path
        for dependency in certificate.source.dependencies
        if dependency.role == "b183_certificate"
    )
    b183_certificate = B183CertificateExcerpt.model_validate_json(
        b183_certificate_path.read_text(), strict=True
    )
    if certificate.source.b183_mathematical_sha256 != b183_certificate.mathematical_sha256:
        raise ValueError("B184 inherited B183 mathematical digest mismatch")
    if certificate.source.b183_root_interval != b183_certificate.enstrophy_drop.root_interval:
        raise ValueError("B184 inherited B183 root interval mismatch")
    if certificate.mathematical_sha256 != EXPECTED_B184_MATHEMATICAL_SHA256:
        raise ValueError("B184 frozen mathematical digest mismatch")
    if summary.mathematical_sha256 != certificate.mathematical_sha256:
        raise ValueError("B184 summary mathematical digest mismatch")
    if summary.truth_boundary != certificate.truth:
        raise ValueError("B184 summary truth boundary mismatch")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command", required=True)
    build_parser = subparsers.add_parser("build")
    build_parser.add_argument("root", type=Path)
    build_parser.add_argument("output", type=Path)
    summary_parser = subparsers.add_parser("summary")
    summary_parser.add_argument("root", type=Path)
    summary_parser.add_argument("proof", type=Path)
    summary_parser.add_argument("research", type=Path)
    summary_parser.add_argument("evidence_readme", type=Path)
    summary_parser.add_argument("certificate", type=Path)
    summary_parser.add_argument("output", type=Path)
    arguments = parser.parse_args()
    if arguments.command == "build":
        certificate = build_b184_b182_first_contact_fuel_obstruction(
            B184DependencyPaths(root=arguments.root)
        )
        arguments.output.write_text(certificate.model_dump_json(indent=2) + "\n")
        return
    summary = build_b184_summary(
        arguments.root,
        (
            Path(__file__).resolve(),
            arguments.proof,
            arguments.research,
            arguments.evidence_readme,
            arguments.certificate,
            arguments.root / "tests/test_b184_b182_first_contact_fuel_obstruction.py",
        ),
    )
    arguments.output.write_text(summary.model_dump_json(indent=2) + "\n")
    verify_b184_summary(B184DependencyPaths(root=arguments.root), arguments.output)


if __name__ == "__main__":
    main()
