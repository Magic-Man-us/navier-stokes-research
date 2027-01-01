from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.certification import shear_analytic_branch_rigidity as b209

type EvidenceRole = Literal[
    "python_source", "proof", "research_record", "evidence_readme", "certificate", "test"
]
type IndependentlyAnchoredRole = Literal["proof", "research_record", "evidence_readme"]
type DependencyRole = Literal[
    "python_source",
    "proof",
    "research_record",
    "evidence_readme",
    "certificate",
    "summary",
    "test",
]
type IntegerWaveVector = tuple[int, int, int]
type WaveVectorFamily = tuple[IntegerWaveVector, ...]

PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
NonnegativeInteger = Annotated[int, Strict(), Field(ge=0)]
SignedInteger = Annotated[int, Strict()]
Sha256Digest = Annotated[str, Strict(), Field(pattern=r"^[0-9a-f]{64}$")]
ArtifactPath = Annotated[str, Strict(), Field(min_length=1, max_length=512)]

VERDICT: Literal["EXACT_FIXED_FINITE_MODE_NONZERO_BETA_ISOLATION_AND_FREQUENCY_ESCAPE_ONLY"] = (
    "EXACT_FIXED_FINITE_MODE_NONZERO_BETA_ISOLATION_AND_FREQUENCY_ESCAPE_ONLY"
)
B209_COMMIT: Literal["0df178a"] = "0df178a"
B209_TAG: Literal["breakthrough-209-analytic-shear-branch-rigidity"] = (
    "breakthrough-209-analytic-shear-branch-rigidity"
)
B209_VERDICT: Literal["EXACT_LOCAL_ANALYTIC_SHEAR_BRANCH_RIGIDITY_ONLY"] = (
    "EXACT_LOCAL_ANALYTIC_SHEAR_BRANCH_RIGIDITY_ONLY"
)
B209_MATHEMATICAL_SHA256: Sha256Digest = (
    "5377fe7f055b0858548eed46e8b1f9aa4aac0e3aedb886649ef21d06a2ede9f2"
)

EXPECTED_B209_ARTIFACTS: tuple[tuple[DependencyRole, str, Sha256Digest], ...] = (
    (
        "python_source",
        "src/ns_persistence/certification/shear_analytic_branch_rigidity.py",
        "7bc9a96076de2a0cd479e80cc3500b30e4a9df6fabc25bad95c035061acb5892",
    ),
    (
        "proof",
        "proofs/b209-shear-analytic-branch-rigidity.md",
        "5778891fc1b5ad0ed6cd8e51c5e5cfeb5d54d935d7c8e0fece178ae42fe77f21",
    ),
    (
        "research_record",
        "research/b209-shear-analytic-branch-rigidity.md",
        "6f4b84c7330841153d7d746b25b9f5774922fe1342845a5d3fedfcd6ea0d6c45",
    ),
    (
        "evidence_readme",
        "research/runs/b209-shear-analytic-branch-rigidity/README.md",
        "bab0ea103f80dd1d7e0e6fe0011e22bc94c0c8cfb8215e2df1917959dc67f456",
    ),
    (
        "certificate",
        "research/runs/b209-shear-analytic-branch-rigidity/b209-certificate.json",
        "101735eb47fc89f3cac996bdb8fcae0b990a42378bfb0bd06dc132c25b1326cf",
    ),
    (
        "summary",
        "research/runs/b209-shear-analytic-branch-rigidity/b209-summary.json",
        "42c56d16ff9172352e46ee47171eaa7fb7f055fd7595ca9fc643a95b516c389a",
    ),
    (
        "test",
        "tests/test_b209_shear_analytic_branch_rigidity.py",
        "4a94baa86cecf0d6be61eaccf21760fc7f8909234febcbeb473e39b0ef5270a5",
    ),
)

EXPECTED_EVIDENCE_ARTIFACTS: tuple[tuple[EvidenceRole, str], ...] = (
    (
        "python_source",
        "src/ns_persistence/certification/finite_mode_nonzero_beta_isolation.py",
    ),
    ("proof", "proofs/b210-finite-mode-nonzero-beta-isolation.md"),
    ("research_record", "research/b210-finite-mode-nonzero-beta-isolation.md"),
    (
        "evidence_readme",
        "research/runs/b210-finite-mode-nonzero-beta-isolation/README.md",
    ),
    (
        "certificate",
        "research/runs/b210-finite-mode-nonzero-beta-isolation/b210-certificate.json",
    ),
    ("test", "tests/test_b210_finite_mode_nonzero_beta_isolation.py"),
)

# These literal anchors are filled only after the prose is frozen. They make a coordinated
# artifact-and-summary re-sign insufficient to change the theorem record.
EXPECTED_INDEPENDENT_ARTIFACT_SHA256: tuple[
    tuple[IndependentlyAnchoredRole, str, Sha256Digest], ...
] = (
    (
        "proof",
        "proofs/b210-finite-mode-nonzero-beta-isolation.md",
        "6c725f9879e265ff66d4b3f0a511acd90fa5bf618921a7f53dddb671fa7a40cc",
    ),
    (
        "research_record",
        "research/b210-finite-mode-nonzero-beta-isolation.md",
        "ff4aba468598e9856b5400e49d4066d8da33da82c03f12fe343d2dc8d9db0ab2",
    ),
    (
        "evidence_readme",
        "research/runs/b210-finite-mode-nonzero-beta-isolation/README.md",
        "124d766ef7cabd1807c6f0fe33a12f2d248f7eb6b5b561ba191f77c68e13cb1a",
    ),
)


class _B210Model(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True, validate_default=True)


class WaveVector(_B210Model):
    first: SignedInteger
    second: SignedInteger
    third: SignedInteger

    @classmethod
    def from_tuple(cls, value: IntegerWaveVector) -> Self:
        return cls(first=value[0], second=value[1], third=value[2])

    def as_tuple(self) -> IntegerWaveVector:
        return self.first, self.second, self.third


class DependencyArtifact(_B210Model):
    role: DependencyRole
    path: ArtifactPath
    sha256: Sha256Digest


class B209DependencyLedger(_B210Model):
    sealed_commit: Literal["0df178a"]
    sealed_tag: Literal["breakthrough-209-analytic-shear-branch-rigidity"]
    verdict: Literal["EXACT_LOCAL_ANALYTIC_SHEAR_BRANCH_RIGIDITY_ONLY"]
    mathematical_sha256: Sha256Digest
    artifacts: tuple[
        DependencyArtifact,
        DependencyArtifact,
        DependencyArtifact,
        DependencyArtifact,
        DependencyArtifact,
        DependencyArtifact,
        DependencyArtifact,
    ]

    @model_validator(mode="after")
    def exact_dependency(self) -> Self:
        observed = tuple(
            (artifact.role, artifact.path, artifact.sha256) for artifact in self.artifacts
        )
        if observed != EXPECTED_B209_ARTIFACTS:
            raise ValueError("B210 B209 dependency artifact closure drifted")
        if self.mathematical_sha256 != B209_MATHEMATICAL_SHA256:
            raise ValueError("B210 B209 mathematical digest drifted")
        return self


class SettingLedger(_B210Model):
    equation: Literal[
        "F(v,beta)=N(v)-beta*(L-lambda(v))*v_with_N=P(v_cross_curl_v)_"
        "L=-Delta_lambda(v)=inner(v,Lv)/inner(v,v)"
    ]
    domain: Literal["standard_2pi_periodic_cubic_torus_real_mean_zero_divergence_free_fields"]
    base: Literal["v0=(cos(z)+cos(2z))*e1_with_support_(0,0,plus_or_minus_1_or_2)"]
    topology: Literal["B209_X=H^(s+2)_sigma_0_for_any_fixed_s>3/2_together_with_real_beta"]
    support_scope: Literal[
        "K_is_any_fixed_finite_Hermitian_subset_of_Z^3_without_zero_containing_support(v0)"
    ]


class FullPolynomialSystemLedger(_B210Model):
    output_set: Literal["J=K_union_(K+K)_with_ordered_Minkowski_sum"]
    raw_moments: Literal[
        "H=sum_(k_in_K)_abs(v_k)^2_D=sum_(k_in_K)_abs(k)^2*abs(v_k)^2_"
        "and_the_common_positive_Parseval_factor_cancels"
    ]
    supported_output_equation: Literal["for_k_in_K_H*N_k-beta*(H*abs(k)^2-D)*v_k=0"]
    absent_output_equation: Literal["for_k_in_(K+K)_without_K_and_k_nonzero_H*N_k=0"]
    outside_output_set: Literal["for_k_outside_J_both_N_k_and_v_k_are_zero"]
    zero_output: Literal[
        "N_0=0_because_the_mean_of_(v_dot_grad)v_is_the_integral_of_a_periodic_divergence_"
        "so_the_k=0_equation_is_automatic"
    ]
    equivalence: Literal[
        "with_H>0_the_finite_polynomial_system_is_equivalent_to_the_full_untruncated_F(v,beta)=0"
    ]
    no_galerkin_truncation: Literal[True]


class RealCoordinateLedger(_B210Model):
    Hermitian_coordinates: Literal[
        "choose_one_representative_of_each_plus_or_minus_pair_and_use_real_and_imaginary_"
        "parts_of_three_complex_components_then_set_v_minus_k=conjugate(v_k)"
    ]
    divergence_constraints: Literal[
        "for_each_representative_real(k_dot_v_k)=imag(k_dot_v_k)=0_are_linear_polynomials"
    ]
    leray_coefficients: Literal[
        "for_nonzero_integer_k_P_k=I-k_tensor_k/abs(k)^2_has_rational_coefficients_"
        "and_multiplication_by_abs(k)^2_clears_denominators"
    ]
    degree_one: Literal["divergence_constraints_and_the_beta_sign_polynomial_have_degree_1"]
    degree_two: Literal["H_D_and_each_N_k_have_velocity_degree_2"]
    degree_four: Literal["H*N_k_and_beta*(H*abs(k)^2-D)*v_k_have_total_degree_at_most_4"]
    finite_variety: Literal[
        "after_translation_by_(v0,0)_all_equalities_define_a_real_algebraic_variety_"
        "in_finitely_many_real_coordinates"
    ]


class CurveSelectionLedger(_B210Model):
    source: Literal[
        "Milnor_Singular_Points_of_Complex_Hypersurfaces_section_3_Lemma_3.1_"
        "DOI_10.1515/9781400881819-004"
    ]
    lemma: Literal[
        "if_V_is_real_algebraic_U_is_defined_by_finitely_many_strict_polynomial_"
        "inequalities_and_0_is_in_closure(U_intersect_V)_then_a_real_analytic_"
        "p_from_[0,epsilon)_exists_with_p(0)=0_and_p(t)_in_U_intersect_V_for_t>0"
    ]
    accumulation: Literal[
        "a_nonzero_beta_root_sequence_converging_to_(v0,0)_has_an_infinite_subsequence_"
        "with_one_fixed_beta_sign"
    ]
    open_set: Literal["U_is_H(v0+w)>0_together_with_sign*beta>0"]
    hypothesis_mapping: Literal[
        "V_is_the_translated_finite_polynomial_zero_set_U_has_two_strict_polynomial_"
        "inequalities_and_the_accumulating_subsequence_puts_zero_in_its_closure"
    ]
    one_sided_extension: Literal[
        "the_coordinate_power_series_extends_to_negative_t_and_every_polynomial_identity_"
        "extends_by_the_real_analytic_identity_theorem"
    ]
    topology_transfer: Literal[
        "fixed_finite_Fourier_coordinates_make_the_extended_curve_Banach_norm_real_analytic_"
        "in_B209_X_times_R"
    ]
    contradiction: Literal[
        "B209_forces_beta_identically_zero_on_the_extended_local_branch_contradicting_"
        "sign*beta(t)>0_for_positive_t"
    ]


class IsolationLedger(_B210Model):
    quantifiers: Literal[
        "for_each_fixed_s>3/2_and_each_fixed_finite_Hermitian_K_containing_support(v0)_"
        "there_exists_delta_(s,K)>0"
    ]
    conclusion: Literal[
        "if_support(v)_is_a_subset_of_K_H(v)>0_F(v,beta)=0_and_"
        "norm_X(v-v0)+abs(beta)<delta_(s,K)_then_beta=0"
    ]
    radius_dependence: Literal[
        "delta_is_allowed_to_depend_on_s_and_K_and_no_uniform_radius_is_proved"
    ]
    beta_zero_scope: Literal["the_theorem_does_not_isolate_or_exclude_beta_zero_deformations"]


class FrequencyEscapeLedger(_B210Model):
    sequence: Literal[
        "finite_support_real_divergence_free_roots_(v_n,beta_n)_converge_to_(v0,0)_"
        "in_B209_X_times_R_with_H(v_n)>0_and_beta_n_nonzero"
    ]
    active_frequency: Literal["mu_max(v)=max_abs(k)^2_over_nonzero_Fourier_coefficients_of_v"]
    bounded_subsequence: Literal[
        "if_mu_max_does_not_tend_to_infinity_then_an_infinite_subsequence_is_supported_"
        "in_one_finite_Hermitian_lattice_ball_K_M_containing_support(v0)"
    ]
    conclusion: Literal[
        "fixed_K_M_isolation_gives_a_contradiction_so_mu_max(v_n)_tends_to_infinity"
    ]
    amplitude_limit: Literal[
        "only_presence_of_an_active_escaping_frequency_is_forced_and_no_lower_bound_on_"
        "its_Fourier_mass_is_proved"
    ]


class ExactOutputWitnessLedger(_B210Model):
    base_modes: tuple[WaveVector, WaveVector, WaveVector, WaveVector]
    full_output_modes: tuple[
        WaveVector,
        WaveVector,
        WaveVector,
        WaveVector,
        WaveVector,
        WaveVector,
        WaveVector,
        WaveVector,
        WaveVector,
    ]
    absent_nonzero_outputs: tuple[WaveVector, WaveVector, WaveVector, WaveVector]
    k_size: PositiveInteger
    j_size: PositiveInteger
    absent_nonzero_count: PositiveInteger
    zero_output_in_sumset: Literal[True]
    zero_output_ordered_pair_count: PositiveInteger
    positive_representative_count: PositiveInteger
    real_velocity_coordinate_count: PositiveInteger
    beta_augmented_coordinate_count: PositiveInteger
    real_divergence_equation_count: PositiveInteger
    real_output_equation_count: PositiveInteger
    total_polynomial_equation_count: PositiveInteger

    @model_validator(mode="after")
    def exact_witness(self) -> Self:
        base, outputs, absent = exact_output_modes()
        observed_modes = (
            tuple(mode.as_tuple() for mode in self.base_modes),
            tuple(mode.as_tuple() for mode in self.full_output_modes),
            tuple(mode.as_tuple() for mode in self.absent_nonzero_outputs),
        )
        if observed_modes != (base, outputs, absent):
            raise ValueError("B210 exact K/J output witness drifted")
        observed_counts = (
            self.k_size,
            self.j_size,
            self.absent_nonzero_count,
            self.zero_output_ordered_pair_count,
            self.positive_representative_count,
            self.real_velocity_coordinate_count,
            self.beta_augmented_coordinate_count,
            self.real_divergence_equation_count,
            self.real_output_equation_count,
            self.total_polynomial_equation_count,
        )
        if observed_counts != exact_witness_counts():
            raise ValueError("B210 exact coordinate/equation count witness drifted")
        return self


class TruthBoundary(_B210Model):
    full_finite_support_equation_not_galerkin_certified: Literal[True]
    fixed_K_nonzero_beta_isolation_certified: Literal[True]
    finite_support_frequency_escape_certified: Literal[True]
    K_independent_radius_certified: Literal[False]
    escaping_frequency_mass_lower_bound_certified: Literal[False]
    infinite_support_branch_excluded: Literal[False]
    smooth_flat_branch_excluded: Literal[False]
    beta_zero_deformations_excluded: Literal[False]
    trajectory_or_history_statement_certified: Literal[False]
    continuation_certified: Literal[False]
    all_data_global_regularity_certified: Literal[False]
    clay_problem_solved: Literal[False]
    literature_novelty_claimed: Literal[False]


class B210MathematicalPayload(_B210Model):
    dependency: B209DependencyLedger
    setting: SettingLedger
    polynomial_system: FullPolynomialSystemLedger
    real_coordinates: RealCoordinateLedger
    curve_selection: CurveSelectionLedger
    isolation: IsolationLedger
    frequency_escape: FrequencyEscapeLedger
    witness: ExactOutputWitnessLedger
    truth: TruthBoundary


class B210FiniteModeNonzeroBetaIsolationCertificate(_B210Model):
    schema_version: Literal["b210-finite-mode-nonzero-beta-isolation-v1"]
    verdict: Literal["EXACT_FIXED_FINITE_MODE_NONZERO_BETA_ISOLATION_AND_FREQUENCY_ESCAPE_ONLY"]
    target_source_sha256: Sha256Digest
    mathematics: B210MathematicalPayload
    mathematical_sha256: Sha256Digest

    @model_validator(mode="after")
    def exact_digest(self) -> Self:
        if self.mathematical_sha256 != mathematical_digest(self.mathematics):
            raise ValueError("B210 mathematical digest drifted")
        return self


class EvidenceArtifact(_B210Model):
    role: EvidenceRole
    path: ArtifactPath
    sha256: Sha256Digest


class B210EvidenceSummary(_B210Model):
    schema_version: Literal["b210-finite-mode-nonzero-beta-isolation-summary-v1"]
    verdict: Literal["EXACT_FIXED_FINITE_MODE_NONZERO_BETA_ISOLATION_AND_FREQUENCY_ESCAPE_ONLY"]
    mathematical_sha256: Sha256Digest
    artifacts: tuple[
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
    ]

    @model_validator(mode="after")
    def artifact_closure(self) -> Self:
        observed = tuple((artifact.role, artifact.path) for artifact in self.artifacts)
        if observed != EXPECTED_EVIDENCE_ARTIFACTS:
            raise ValueError("B210 evidence artifact roles or paths drifted")
        return self


def _sum_vectors(first: IntegerWaveVector, second: IntegerWaveVector) -> IntegerWaveVector:
    return (
        first[0] + second[0],
        first[1] + second[1],
        first[2] + second[2],
    )


def exact_output_modes() -> tuple[WaveVectorFamily, WaveVectorFamily, WaveVectorFamily]:
    base: WaveVectorFamily = ((0, 0, -2), (0, 0, -1), (0, 0, 1), (0, 0, 2))
    sumset = {_sum_vectors(first, second) for first in base for second in base}
    outputs = tuple(sorted(set(base) | sumset))
    absent = tuple(mode for mode in outputs if mode != (0, 0, 0) and mode not in base)
    return base, outputs, absent


def exact_witness_counts() -> tuple[int, int, int, int, int, int, int, int, int, int]:
    base, outputs, absent = exact_output_modes()
    zero_pairs = sum(_sum_vectors(first, second) == (0, 0, 0) for first in base for second in base)
    representatives = len(base) // 2
    real_velocity_coordinates = 6 * representatives
    real_output_equations = 6 * ((len(outputs) - 1) // 2)
    real_divergence_equations = 2 * representatives
    return (
        len(base),
        len(outputs),
        len(absent),
        zero_pairs,
        representatives,
        real_velocity_coordinates,
        real_velocity_coordinates + 1,
        real_divergence_equations,
        real_output_equations,
        real_divergence_equations + real_output_equations,
    )


def active_max_shell(modes: WaveVectorFamily) -> int:
    if not modes:
        raise ValueError("active mode family must be nonempty")
    return max(first * first + second * second + third * third for first, second, third in modes)


def mathematical_digest(payload: B210MathematicalPayload) -> Sha256Digest:
    return hashlib.sha256(payload.model_dump_json().encode()).hexdigest()


def _sha256(path: Path) -> Sha256Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_b209_dependency(root: Path) -> b209.B209EvidenceSummary:
    for role, relative_path, expected_sha256 in EXPECTED_B209_ARTIFACTS:
        if _sha256(root / relative_path) != expected_sha256:
            raise ValueError(f"B210 sealed B209 dependency digest mismatch: {role}")
    summary_path = root / EXPECTED_B209_ARTIFACTS[5][1]
    summary = b209.verify_b209_summary(root, summary_path)
    if summary.verdict != B209_VERDICT:
        raise ValueError("B210 sealed B209 verdict drifted")
    if summary.mathematical_sha256 != B209_MATHEMATICAL_SHA256:
        raise ValueError("B210 sealed B209 mathematical digest drifted")
    return summary


def _dependency_ledger() -> B209DependencyLedger:
    artifacts = tuple(
        DependencyArtifact(role=role, path=path, sha256=sha256)
        for role, path, sha256 in EXPECTED_B209_ARTIFACTS
    )
    return B209DependencyLedger(
        sealed_commit=B209_COMMIT,
        sealed_tag=B209_TAG,
        verdict=B209_VERDICT,
        mathematical_sha256=B209_MATHEMATICAL_SHA256,
        artifacts=(
            artifacts[0],
            artifacts[1],
            artifacts[2],
            artifacts[3],
            artifacts[4],
            artifacts[5],
            artifacts[6],
        ),
    )


def _output_witness() -> ExactOutputWitnessLedger:
    base, outputs, absent = exact_output_modes()
    counts = exact_witness_counts()
    return ExactOutputWitnessLedger(
        base_modes=(
            WaveVector.from_tuple(base[0]),
            WaveVector.from_tuple(base[1]),
            WaveVector.from_tuple(base[2]),
            WaveVector.from_tuple(base[3]),
        ),
        full_output_modes=(
            WaveVector.from_tuple(outputs[0]),
            WaveVector.from_tuple(outputs[1]),
            WaveVector.from_tuple(outputs[2]),
            WaveVector.from_tuple(outputs[3]),
            WaveVector.from_tuple(outputs[4]),
            WaveVector.from_tuple(outputs[5]),
            WaveVector.from_tuple(outputs[6]),
            WaveVector.from_tuple(outputs[7]),
            WaveVector.from_tuple(outputs[8]),
        ),
        absent_nonzero_outputs=(
            WaveVector.from_tuple(absent[0]),
            WaveVector.from_tuple(absent[1]),
            WaveVector.from_tuple(absent[2]),
            WaveVector.from_tuple(absent[3]),
        ),
        k_size=counts[0],
        j_size=counts[1],
        absent_nonzero_count=counts[2],
        zero_output_in_sumset=True,
        zero_output_ordered_pair_count=counts[3],
        positive_representative_count=counts[4],
        real_velocity_coordinate_count=counts[5],
        beta_augmented_coordinate_count=counts[6],
        real_divergence_equation_count=counts[7],
        real_output_equation_count=counts[8],
        total_polynomial_equation_count=counts[9],
    )


def build_b210_finite_mode_nonzero_beta_isolation(
    root: Path,
) -> B210FiniteModeNonzeroBetaIsolationCertificate:
    verify_b209_dependency(root)
    mathematics = B210MathematicalPayload(
        dependency=_dependency_ledger(),
        setting=SettingLedger(
            equation=(
                "F(v,beta)=N(v)-beta*(L-lambda(v))*v_with_N=P(v_cross_curl_v)_"
                "L=-Delta_lambda(v)=inner(v,Lv)/inner(v,v)"
            ),
            domain="standard_2pi_periodic_cubic_torus_real_mean_zero_divergence_free_fields",
            base="v0=(cos(z)+cos(2z))*e1_with_support_(0,0,plus_or_minus_1_or_2)",
            topology="B209_X=H^(s+2)_sigma_0_for_any_fixed_s>3/2_together_with_real_beta",
            support_scope=(
                "K_is_any_fixed_finite_Hermitian_subset_of_Z^3_without_zero_containing_support(v0)"
            ),
        ),
        polynomial_system=FullPolynomialSystemLedger(
            output_set="J=K_union_(K+K)_with_ordered_Minkowski_sum",
            raw_moments=(
                "H=sum_(k_in_K)_abs(v_k)^2_D=sum_(k_in_K)_abs(k)^2*abs(v_k)^2_"
                "and_the_common_positive_Parseval_factor_cancels"
            ),
            supported_output_equation=("for_k_in_K_H*N_k-beta*(H*abs(k)^2-D)*v_k=0"),
            absent_output_equation=("for_k_in_(K+K)_without_K_and_k_nonzero_H*N_k=0"),
            outside_output_set="for_k_outside_J_both_N_k_and_v_k_are_zero",
            zero_output=(
                "N_0=0_because_the_mean_of_(v_dot_grad)v_is_the_integral_of_a_"
                "periodic_divergence_so_the_k=0_equation_is_automatic"
            ),
            equivalence=(
                "with_H>0_the_finite_polynomial_system_is_equivalent_to_the_full_"
                "untruncated_F(v,beta)=0"
            ),
            no_galerkin_truncation=True,
        ),
        real_coordinates=RealCoordinateLedger(
            Hermitian_coordinates=(
                "choose_one_representative_of_each_plus_or_minus_pair_and_use_real_and_"
                "imaginary_parts_of_three_complex_components_then_set_v_minus_k=conjugate(v_k)"
            ),
            divergence_constraints=(
                "for_each_representative_real(k_dot_v_k)=imag(k_dot_v_k)=0_are_linear_polynomials"
            ),
            leray_coefficients=(
                "for_nonzero_integer_k_P_k=I-k_tensor_k/abs(k)^2_has_rational_"
                "coefficients_and_multiplication_by_abs(k)^2_clears_denominators"
            ),
            degree_one="divergence_constraints_and_the_beta_sign_polynomial_have_degree_1",
            degree_two="H_D_and_each_N_k_have_velocity_degree_2",
            degree_four=("H*N_k_and_beta*(H*abs(k)^2-D)*v_k_have_total_degree_at_most_4"),
            finite_variety=(
                "after_translation_by_(v0,0)_all_equalities_define_a_real_algebraic_"
                "variety_in_finitely_many_real_coordinates"
            ),
        ),
        curve_selection=CurveSelectionLedger(
            source=(
                "Milnor_Singular_Points_of_Complex_Hypersurfaces_section_3_Lemma_3.1_"
                "DOI_10.1515/9781400881819-004"
            ),
            lemma=(
                "if_V_is_real_algebraic_U_is_defined_by_finitely_many_strict_polynomial_"
                "inequalities_and_0_is_in_closure(U_intersect_V)_then_a_real_analytic_"
                "p_from_[0,epsilon)_exists_with_p(0)=0_and_p(t)_in_U_intersect_V_for_t>0"
            ),
            accumulation=(
                "a_nonzero_beta_root_sequence_converging_to_(v0,0)_has_an_infinite_"
                "subsequence_with_one_fixed_beta_sign"
            ),
            open_set="U_is_H(v0+w)>0_together_with_sign*beta>0",
            hypothesis_mapping=(
                "V_is_the_translated_finite_polynomial_zero_set_U_has_two_strict_"
                "polynomial_inequalities_and_the_accumulating_subsequence_puts_zero_"
                "in_its_closure"
            ),
            one_sided_extension=(
                "the_coordinate_power_series_extends_to_negative_t_and_every_polynomial_"
                "identity_extends_by_the_real_analytic_identity_theorem"
            ),
            topology_transfer=(
                "fixed_finite_Fourier_coordinates_make_the_extended_curve_Banach_norm_"
                "real_analytic_in_B209_X_times_R"
            ),
            contradiction=(
                "B209_forces_beta_identically_zero_on_the_extended_local_branch_"
                "contradicting_sign*beta(t)>0_for_positive_t"
            ),
        ),
        isolation=IsolationLedger(
            quantifiers=(
                "for_each_fixed_s>3/2_and_each_fixed_finite_Hermitian_K_containing_"
                "support(v0)_there_exists_delta_(s,K)>0"
            ),
            conclusion=(
                "if_support(v)_is_a_subset_of_K_H(v)>0_F(v,beta)=0_and_"
                "norm_X(v-v0)+abs(beta)<delta_(s,K)_then_beta=0"
            ),
            radius_dependence=(
                "delta_is_allowed_to_depend_on_s_and_K_and_no_uniform_radius_is_proved"
            ),
            beta_zero_scope=("the_theorem_does_not_isolate_or_exclude_beta_zero_deformations"),
        ),
        frequency_escape=FrequencyEscapeLedger(
            sequence=(
                "finite_support_real_divergence_free_roots_(v_n,beta_n)_converge_to_"
                "(v0,0)_in_B209_X_times_R_with_H(v_n)>0_and_beta_n_nonzero"
            ),
            active_frequency=("mu_max(v)=max_abs(k)^2_over_nonzero_Fourier_coefficients_of_v"),
            bounded_subsequence=(
                "if_mu_max_does_not_tend_to_infinity_then_an_infinite_subsequence_is_"
                "supported_in_one_finite_Hermitian_lattice_ball_K_M_containing_support(v0)"
            ),
            conclusion=(
                "fixed_K_M_isolation_gives_a_contradiction_so_mu_max(v_n)_tends_to_infinity"
            ),
            amplitude_limit=(
                "only_presence_of_an_active_escaping_frequency_is_forced_and_no_lower_"
                "bound_on_its_Fourier_mass_is_proved"
            ),
        ),
        witness=_output_witness(),
        truth=TruthBoundary(
            full_finite_support_equation_not_galerkin_certified=True,
            fixed_K_nonzero_beta_isolation_certified=True,
            finite_support_frequency_escape_certified=True,
            K_independent_radius_certified=False,
            escaping_frequency_mass_lower_bound_certified=False,
            infinite_support_branch_excluded=False,
            smooth_flat_branch_excluded=False,
            beta_zero_deformations_excluded=False,
            trajectory_or_history_statement_certified=False,
            continuation_certified=False,
            all_data_global_regularity_certified=False,
            clay_problem_solved=False,
            literature_novelty_claimed=False,
        ),
    )
    return B210FiniteModeNonzeroBetaIsolationCertificate(
        schema_version="b210-finite-mode-nonzero-beta-isolation-v1",
        verdict=VERDICT,
        target_source_sha256=_sha256(Path(__file__).resolve()),
        mathematics=mathematics,
        mathematical_sha256=mathematical_digest(mathematics),
    )


def build_b210_summary(root: Path) -> B210EvidenceSummary:
    certificate_path = root / EXPECTED_EVIDENCE_ARTIFACTS[4][1]
    certificate_bytes = certificate_path.read_bytes()
    certificate = B210FiniteModeNonzeroBetaIsolationCertificate.model_validate_json(
        certificate_bytes, strict=True
    )
    canonical_certificate = build_b210_finite_mode_nonzero_beta_isolation(root)
    if certificate_bytes != _model_bytes(canonical_certificate):
        raise ValueError("B210 canonical certificate bytes drifted")
    artifacts = tuple(
        EvidenceArtifact(role=role, path=path, sha256=_sha256(root / path))
        for role, path in EXPECTED_EVIDENCE_ARTIFACTS
    )
    return B210EvidenceSummary(
        schema_version="b210-finite-mode-nonzero-beta-isolation-summary-v1",
        verdict=VERDICT,
        mathematical_sha256=certificate.mathematical_sha256,
        artifacts=(
            artifacts[0],
            artifacts[1],
            artifacts[2],
            artifacts[3],
            artifacts[4],
            artifacts[5],
        ),
    )


def verify_b210_summary(root: Path, summary_path: Path) -> B210EvidenceSummary:
    summary_bytes = summary_path.read_bytes()
    summary = B210EvidenceSummary.model_validate_json(summary_bytes, strict=True)
    for artifact in summary.artifacts:
        if _sha256(root / artifact.path) != artifact.sha256:
            raise ValueError(f"B210 artifact digest mismatch: {artifact.role}")
    certificate_path = root / EXPECTED_EVIDENCE_ARTIFACTS[4][1]
    certificate_bytes = certificate_path.read_bytes()
    certificate = B210FiniteModeNonzeroBetaIsolationCertificate.model_validate_json(
        certificate_bytes, strict=True
    )
    canonical_certificate = build_b210_finite_mode_nonzero_beta_isolation(root)
    if certificate_bytes != _model_bytes(canonical_certificate):
        raise ValueError("B210 canonical certificate bytes drifted")
    if certificate.mathematical_sha256 != summary.mathematical_sha256:
        raise ValueError("B210 summary mathematical digest drifted")
    for role, relative_path, expected_sha256 in EXPECTED_INDEPENDENT_ARTIFACT_SHA256:
        if _sha256(root / relative_path) != expected_sha256:
            raise ValueError(f"B210 independent artifact digest mismatch: {role}")
    verify_b209_dependency(root)
    canonical_summary = build_b210_summary(root)
    if summary_bytes != _model_bytes(canonical_summary):
        raise ValueError("B210 canonical summary bytes drifted")
    return summary


def _model_bytes(model: _B210Model) -> bytes:
    return (model.model_dump_json(indent=2) + "\n").encode()


def _write_model(path: Path, model: _B210Model) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(_model_bytes(model))


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build the B210 exact fixed-finite-mode isolation packet."
    )
    parser.add_argument("command", choices=("build", "summary", "verify"))
    parser.add_argument("paths", nargs="+")
    arguments = parser.parse_args()
    if len(arguments.paths) != 2:
        parser.error(f"{arguments.command} requires ROOT and OUTPUT_OR_SUMMARY")
    root = Path(arguments.paths[0])
    output = Path(arguments.paths[1])
    if arguments.command == "build":
        _write_model(output, build_b210_finite_mode_nonzero_beta_isolation(root))
        return
    if arguments.command == "summary":
        _write_model(output, build_b210_summary(root))
        return
    verify_b210_summary(root, output)


if __name__ == "__main__":
    main()
