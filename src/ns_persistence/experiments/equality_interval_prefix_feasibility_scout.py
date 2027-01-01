from __future__ import annotations

import argparse
import hashlib
import math
from concurrent.futures import ThreadPoolExecutor
from functools import cache
from pathlib import Path
from typing import Annotated, Literal, Self

import numpy as np
import numpy.typing as npt
from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

type Mode = tuple[int, int, int]
type RateKey = tuple[Mode, int]
type OrderedPair = tuple[Mode, Mode]
type ComplexVector = npt.NDArray[np.complex128]
type RealVector = npt.NDArray[np.float64]
type FourierField = dict[Mode, ComplexVector]
type ShellScalars = dict[int, float]
type RatePairMap = dict[RateKey, tuple[OrderedPair, ...]]
type ResidualMap = dict[RateKey, ComplexVector]
type ParameterValues = tuple[float, ...]
type OptimizationTask = tuple[B205PilotConfig, int, int]
type SearchResult = Literal[
    "bounded_prefix_ladder_feasible",
    "bounded_prefix_ladder_no_feasible_candidate",
]
type B204Tag = Literal["breakthrough-204-finite-support-equality-interval-rigidity"]
type ExecutionDependencyPath = Literal[
    "src/ns_persistence/__init__.py",
    "src/ns_persistence/diagnostics.py",
    "src/ns_persistence/experiments/__init__.py",
    "src/ns_persistence/lattice.py",
    "src/ns_persistence/mode_networks.py",
    "src/ns_persistence/models.py",
    "src/ns_persistence/optimizers.py",
    "src/ns_persistence/spectral.py",
    "src/ns_persistence/triads.py",
    "src/ns_persistence/types.py",
]

DEFAULT_SEED = 205_001
DEFAULT_CUTOFFS = (5, 6)
DEFAULT_RESTARTS = 4
DEFAULT_MAXIMUM_ITERATIONS = 18
DEFAULT_WORKERS = 8
DEFAULT_LOWEST_SHELL_MASS_FRACTION = 0.45
DEFAULT_ANNULAR_MASS_FRACTION = 0.05
DEFAULT_FINITE_DIFFERENCE_STEP = 2.0e-6
DEFAULT_FEASIBILITY_TOLERANCE = 1.0e-7
DIRECT_RECOMPUTATION_TOLERANCE = 5.0e-12
COEFFICIENT_ABSOLUTE_BOUND = 3.0
TAIL_LOG_ABSOLUTE_BOUND = 8.0
VISCOSITY_LOG_ABSOLUTE_BOUND = 4.0
HELICITY_PARAMETER_ABSOLUTE_BOUND = 5.0

FiniteScalar = Annotated[float, Strict(), Field(allow_inf_nan=False)]
PositiveScalar = Annotated[float, Strict(), Field(gt=0.0, allow_inf_nan=False)]
NonnegativeScalar = Annotated[float, Strict(), Field(ge=0.0, allow_inf_nan=False)]
UnitScalar = Annotated[float, Strict(), Field(ge=0.0, le=1.0, allow_inf_nan=False)]
PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
NonnegativeInteger = Annotated[int, Strict(), Field(ge=0)]
PrefixCutoff = Annotated[int, Strict(), Field(ge=5, le=8)]
SearchSeed = Annotated[int, Strict(), Field(ge=0)]
CutoffSchedule = tuple[PrefixCutoff, ...]
ParameterVector = tuple[FiniteScalar, ...]
Sha256Digest = Annotated[str, Strict(), Field(pattern=r"^[0-9a-f]{64}$")]


class _B205Model(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True, validate_default=True)


class B205PilotConfig(_B205Model):
    seed: SearchSeed = DEFAULT_SEED
    cutoffs: CutoffSchedule = DEFAULT_CUTOFFS
    restarts: Annotated[int, Strict(), Field(ge=1, le=16)] = DEFAULT_RESTARTS
    maximum_iterations: Annotated[int, Strict(), Field(ge=1, le=80)] = DEFAULT_MAXIMUM_ITERATIONS
    workers: Annotated[int, Strict(), Field(ge=1, le=16)] = DEFAULT_WORKERS
    lowest_shell_mass_fraction_target: Annotated[
        float,
        Strict(),
        Field(gt=0.0, le=0.75, allow_inf_nan=False),
    ] = DEFAULT_LOWEST_SHELL_MASS_FRACTION
    annular_shell_mass_fraction_target: Annotated[
        float,
        Strict(),
        Field(gt=0.0, le=0.25, allow_inf_nan=False),
    ] = DEFAULT_ANNULAR_MASS_FRACTION
    finite_difference_step: Annotated[
        float,
        Strict(),
        Field(gt=0.0, le=1.0e-3, allow_inf_nan=False),
    ] = DEFAULT_FINITE_DIFFERENCE_STEP
    feasibility_tolerance: Annotated[
        float,
        Strict(),
        Field(gt=0.0, le=1.0e-4, allow_inf_nan=False),
    ] = DEFAULT_FEASIBILITY_TOLERANCE
    coefficient_absolute_bound: PositiveScalar = COEFFICIENT_ABSOLUTE_BOUND
    tail_log_absolute_bound: PositiveScalar = TAIL_LOG_ABSOLUTE_BOUND
    viscosity_log_absolute_bound: PositiveScalar = VISCOSITY_LOG_ABSOLUTE_BOUND
    helicity_parameter_absolute_bound: PositiveScalar = HELICITY_PARAMETER_ABSOLUTE_BOUND

    @model_validator(mode="after")
    def ordered_memory_safe_schedule(self) -> Self:
        if not self.cutoffs:
            raise ValueError("B205 requires at least one cutoff")
        if any(left >= right for left, right in zip(self.cutoffs, self.cutoffs[1:], strict=False)):
            raise ValueError("B205 cutoffs must be strictly increasing")
        if self.lowest_shell_mass_fraction_target + self.annular_shell_mass_fraction_target >= 1.0:
            raise ValueError("B205 mass-fraction targets must leave room for other prefix shells")
        bounds = (
            self.coefficient_absolute_bound,
            self.tail_log_absolute_bound,
            self.viscosity_log_absolute_bound,
            self.helicity_parameter_absolute_bound,
        )
        expected = (
            COEFFICIENT_ABSOLUTE_BOUND,
            TAIL_LOG_ABSOLUTE_BOUND,
            VISCOSITY_LOG_ABSOLUTE_BOUND,
            HELICITY_PARAMETER_ABSOLUTE_BOUND,
        )
        if bounds != expected:
            raise ValueError("B205 pins the declared bounded-search box")
        return self


class MathematicalContract(_B205Model):
    equation: Literal["unforced_periodic_NSE_with_L=-Delta_and_N=P(u_cross_curl_u)"]
    equality_interval_input: Literal[
        "B204_equality_reduction_and_reverse_heat_representation_are_assumed"
    ]
    ordered_bilinear_term: Literal[
        "B_k(v_p,v_q)=P_k(v_p_cross_(i*q_cross_v_q))_on_the_side_2pi_torus"
    ]
    rate_equation: Literal[
        "sum_(p+q=k,mu_p+mu_q=sigma)_B_k(v_p,v_q)=(2nu/A0)*v_k*sum_(r:mu_k+2r=sigma)_(mu_k-r)*a_r"
    ]
    prefix_input_bound: Literal["sigma<=Sigma_and_mu_p+mu_q=sigma_imply_mu_p_mu_q<=Sigma-1"]
    prefix_rhs_bound: Literal["nonzero_rhs_at_sigma<=Sigma_implies_mu_k<=Sigma-2_and_r<=Sigma/2"]
    output_scope: Literal[
        "include_every_pair_output_and_every_rhs_rate_even_when_v_k_or_the_left_rate_is_zero"
    ]
    parseval_cancellation: Literal[
        "a_r=c_T*a_r_raw_A0=c_T*(A_prefix_raw+A_tail_raw)_and_c_T_cancels"
    ]
    only_unresolved_tail_datum: Literal["A0=A_prefix+A_tail_with_A_tail>0"]
    helicity_constraint: Literal["h_r=c*a_r_on_every_prefix_shell_for_one_common_real_c"]
    low_output_pair_identity: Literal[
        "B_k(v_p,v_q)+B_k(v_q,v_p)=-i*P_k*((k_dot_v_p)*v_q+(k_dot_v_q)*v_p)"
    ]
    low_output_pair_bound: Literal["norm_of_symmetrized_pair<=2*sqrt(mu_k)*norm(v_p)*norm(v_q)"]
    low_output_annular_gate: Literal[
        "for_k0=(1,0,0)_each_rate_1+2r_requires_the_annular_sum_to_equal_"
        "the_declared_real_multiple_of_v_k0"
    ]
    gauge: Literal["v_(1,0,0)_first_transverse_coordinate_equals_one_real"]
    scale_parameter: Literal["viscosity_is_a_searched_positive_parameter"]
    optimizer_box: Literal[
        "abs_coeff<=3_abs_log_tail<=8_abs_log_viscosity<=4_abs_helicity_parameter<=5"
    ]
    nontriviality_constraint: Literal[
        "lowest_and_highest_low_output_visible_shells_have_declared_positive_mass_fractions"
    ]
    numerical_feasibility_gate: Literal[
        "max_coefficient_helicity_mass_activity_and_low_output_annular_errors<=tolerance"
    ]
    not_galerkin_closure: Literal[True]
    prefix_is_necessary_not_sufficient: Literal[True]


class B204Provenance(_B205Model):
    commit: Literal["83c4e7a0b423ab445891d883aa1838922ff71e64"]
    tag: B204Tag
    source_path: Literal[
        "src/ns_persistence/certification/finite_support_equality_interval_rigidity.py"
    ]
    source_sha256: Literal["94ba39948b6bd7189d6f3f0a0895a578531c2daba9766bd2b4820686da05fadd"]
    proof_path: Literal["proofs/b204-finite-support-equality-interval-rigidity.md"]
    proof_sha256: Literal["9f5afc39730f40c18701bc65ae9634be0d06b04fbc55ea4a8e95e3eb9681a934"]
    certificate_path: Literal[
        "research/runs/b204-finite-support-equality-interval-rigidity/b204-certificate.json"
    ]
    certificate_sha256: Literal["3561f0a1af93bd2f80c4cffced0d1d9e54f8cf86e4de4a2bd95e2e5535ab3f8c"]


class ExecutionDependency(_B205Model):
    path: ExecutionDependencyPath
    sha256: Sha256Digest


class ExecutionClosure(_B205Model):
    import_target: Literal[
        "src/ns_persistence/experiments/equality_interval_prefix_feasibility_scout.py"
    ]
    target_source_sha256: Sha256Digest
    eager_package_dependencies: tuple[ExecutionDependency, ...]
    copied_root_verification: Literal[
        "fresh_python_B_module_verify_with_only_target_eager_closure_and_b204_evidence"
    ]


class PrefixInventory(_B205Model):
    cutoff: PrefixCutoff
    maximum_stored_eigenvalue: PositiveInteger
    full_mode_count: PositiveInteger
    representative_mode_count: PositiveInteger
    shell_count: PositiveInteger
    rate_group_count: PositiveInteger
    complex_component_equation_count: PositiveInteger
    real_scalar_equation_count: PositiveInteger
    zero_right_side_rate_count: NonnegativeInteger
    maximum_pair_input_eigenvalue: PositiveInteger
    maximum_rhs_mode_eigenvalue: PositiveInteger
    highest_tested_annular_shell: PositiveInteger
    tail_independent_except_a0: Literal[True]


class FieldAudit(_B205Model):
    maximum_divergence_error: NonnegativeScalar
    maximum_hermitian_error: NonnegativeScalar
    zero_mode_error: NonnegativeScalar

    @model_validator(mode="after")
    def exact_structural_parameterization(self) -> Self:
        if self.maximum_divergence_error > 2.0e-13:
            raise ValueError("B205 divergence-free parameterization drifted")
        if self.maximum_hermitian_error != 0.0 or self.zero_mode_error != 0.0:
            raise ValueError("B205 Hermitian or mean-zero parameterization drifted")
        return self


class PrefixCandidateObservation(_B205Model):
    parameter_dimension: PositiveInteger
    coefficient_group_count: PositiveInteger
    coefficient_normalized_rms: NonnegativeScalar
    coefficient_normalized_maximum: NonnegativeScalar
    coefficient_raw_maximum: NonnegativeScalar
    helicity_normalized_rms: NonnegativeScalar
    helicity_normalized_maximum: NonnegativeScalar
    lowest_shell_activity_absolute_error: NonnegativeScalar
    lowest_output_annular_group_count: PositiveInteger
    lowest_output_real_span_distance_maximum: NonnegativeScalar
    lowest_output_required_scalar_error_maximum: NonnegativeScalar
    annular_activity_absolute_error: NonnegativeScalar
    combined_normalized_residual: NonnegativeScalar
    direct_combined_normalized_residual: NonnegativeScalar
    maximum_direct_recomputation_error: NonnegativeScalar
    prefix_raw_mass: PositiveScalar
    prefix_tail_mass: PositiveScalar
    a0_raw_mass: PositiveScalar
    prefix_mass_fraction: UnitScalar
    viscosity: PositiveScalar
    common_shell_helicity_ratio: FiniteScalar
    lowest_mode_gauge_real: PositiveScalar
    lowest_mode_gauge_imaginary: NonnegativeScalar
    tested_annular_shell: PositiveInteger
    tested_annular_shell_mass_fraction: UnitScalar
    lowest_shell_mass_fraction: UnitScalar
    audit: FieldAudit

    @model_validator(mode="after")
    def mass_and_recomputation_are_consistent(self) -> Self:
        if self.a0_raw_mass != self.prefix_raw_mass + self.prefix_tail_mass:
            raise ValueError("B205 A0 tail-slack decomposition drifted")
        if self.prefix_mass_fraction != self.prefix_raw_mass / self.a0_raw_mass:
            raise ValueError("B205 prefix mass fraction drifted")
        if self.maximum_direct_recomputation_error > DIRECT_RECOMPUTATION_TOLERANCE:
            raise ValueError("B205 grouped and direct residual paths disagree")
        if self.lowest_mode_gauge_imaginary != 0.0:
            raise ValueError("B205 lowest-mode phase gauge drifted")
        if self.lowest_mode_gauge_real != 1.0:
            raise ValueError("B205 lowest-mode scale gauge drifted")
        return self


class OptimizationRestart(_B205Model):
    restart_index: NonnegativeInteger
    iterations_completed: PositiveInteger
    accepted_steps: NonnegativeInteger
    initial_combined_normalized_residual: NonnegativeScalar
    parameters: ParameterVector
    observation: PrefixCandidateObservation

    @model_validator(mode="after")
    def accounting_and_parameter_box_are_consistent(self) -> Self:
        if self.accepted_steps > self.iterations_completed:
            raise ValueError("B205 restart accepted-step count exceeds completed iterations")
        coefficient_parameters = self.parameters[:-3]
        if any(abs(value) > COEFFICIENT_ABSOLUTE_BOUND for value in coefficient_parameters):
            raise ValueError("B205 coefficient parameter box drifted")
        if abs(self.parameters[-3]) > TAIL_LOG_ABSOLUTE_BOUND:
            raise ValueError("B205 tail-log parameter box drifted")
        if abs(self.parameters[-2]) > VISCOSITY_LOG_ABSOLUTE_BOUND:
            raise ValueError("B205 viscosity-log parameter box drifted")
        if abs(self.parameters[-1]) > HELICITY_PARAMETER_ABSOLUTE_BOUND:
            raise ValueError("B205 helicity parameter box drifted")
        return self


class PrefixCutoffRow(_B205Model):
    cutoff: PrefixCutoff
    inventory: PrefixInventory
    restarts: tuple[OptimizationRestart, ...]
    best_restart_index: NonnegativeInteger
    best_observation: PrefixCandidateObservation
    feasible_at_declared_tolerance: bool

    @model_validator(mode="after")
    def best_restart_is_selected(self) -> Self:
        if not self.restarts:
            raise ValueError("B205 cutoff rows require at least one restart")
        expected = min(
            self.restarts,
            key=lambda row: (row.observation.combined_normalized_residual, row.restart_index),
        )
        if self.best_restart_index != expected.restart_index:
            raise ValueError("B205 best restart index drifted")
        if self.best_observation != expected.observation:
            raise ValueError("B205 best observation drifted")
        return self


class SearchSummary(_B205Model):
    parallel_backend: Literal["deterministic_thread_pool"]
    cutoff_schedule: CutoffSchedule
    best_residuals: tuple[NonnegativeScalar, ...]
    direct_recomputation_maximum: NonnegativeScalar
    every_cutoff_feasible: bool
    result: SearchResult


class TruthBoundary(_B205Model):
    exact_tail_independent_prefix_contract_derived: Literal[True]
    exact_full_pde_prefix_equations_used: Literal[True]
    numerical_reconnaissance_only: Literal[True]
    finite_search_limited_to_declared_restarts_iterations_and_box: Literal[True]
    positive_tail_mass_is_only_scalar_slack_not_a_tail_construction: Literal[True]
    failed_numerical_gate_is_not_an_infinite_support_no_go: Literal[True]
    scalar_tail_contradiction_certified: Literal[False]
    infinite_support_solution_certified: Literal[False]
    equality_interval_certified: Literal[False]
    nse_trajectory_certified: Literal[False]
    continuation_certified: Literal[False]
    global_regularity_certified: Literal[False]
    clay_problem_solved: Literal[False]
    literature_novelty_claimed: Literal[False]


class B205PilotReport(_B205Model):
    schema_version: Literal["b205-equality-interval-prefix-feasibility-scout-v1"]
    config: B205PilotConfig
    b204_provenance: B204Provenance
    execution_closure: ExecutionClosure
    contract: MathematicalContract
    rows: tuple[PrefixCutoffRow, ...]
    summary: SearchSummary
    truth: TruthBoundary

    @model_validator(mode="after")
    def reconstructs_schedule_candidates_and_decision(self) -> Self:
        if self.contract != build_mathematical_contract():
            raise ValueError("B205 mathematical contract drifted")
        if self.b204_provenance != build_b204_provenance():
            raise ValueError("B205 B204 provenance drifted")
        if self.execution_closure != build_execution_closure():
            raise ValueError("B205 execution closure drifted")
        if tuple(row.cutoff for row in self.rows) != self.config.cutoffs:
            raise ValueError("B205 cutoff schedule drifted")
        for row in self.rows:
            if row.inventory != build_prefix_inventory(row.cutoff):
                raise ValueError("B205 prefix inventory drifted")
            if len(row.restarts) != self.config.restarts:
                raise ValueError("B205 restart count drifted")
            indexes = tuple(restart.restart_index for restart in row.restarts)
            if indexes != tuple(range(self.config.restarts)):
                raise ValueError("B205 restart indexes drifted")
            for restart in row.restarts:
                if restart.iterations_completed > self.config.maximum_iterations:
                    raise ValueError("B205 restart iteration count exceeds configured maximum")
                expected = evaluate_prefix_candidate(
                    self.config,
                    row.cutoff,
                    tuple(restart.parameters),
                )
                if restart.observation != expected:
                    raise ValueError("B205 stored candidate diagnostics drifted")
                initial = initial_parameter_vector(
                    self.config,
                    row.cutoff,
                    restart.restart_index,
                )
                initial_observation = evaluate_prefix_candidate(self.config, row.cutoff, initial)
                if (
                    restart.initial_combined_normalized_residual
                    != initial_observation.combined_normalized_residual
                ):
                    raise ValueError("B205 initial restart residual drifted")
            feasible = _observation_is_feasible(self.config, row.best_observation)
            if row.feasible_at_declared_tolerance != feasible:
                raise ValueError("B205 cutoff feasibility flag drifted")
        residuals = tuple(row.best_observation.combined_normalized_residual for row in self.rows)
        direct_error = max(
            row.best_observation.maximum_direct_recomputation_error for row in self.rows
        )
        feasible = all(row.feasible_at_declared_tolerance for row in self.rows)
        result: SearchResult = (
            "bounded_prefix_ladder_feasible"
            if feasible
            else "bounded_prefix_ladder_no_feasible_candidate"
        )
        expected_summary = SearchSummary(
            parallel_backend="deterministic_thread_pool",
            cutoff_schedule=self.config.cutoffs,
            best_residuals=residuals,
            direct_recomputation_maximum=direct_error,
            every_cutoff_feasible=feasible,
            result=result,
        )
        if self.summary != expected_summary:
            raise ValueError("B205 search summary drifted")
        return self


def build_mathematical_contract() -> MathematicalContract:
    return MathematicalContract(
        equation="unforced_periodic_NSE_with_L=-Delta_and_N=P(u_cross_curl_u)",
        equality_interval_input=(
            "B204_equality_reduction_and_reverse_heat_representation_are_assumed"
        ),
        ordered_bilinear_term=("B_k(v_p,v_q)=P_k(v_p_cross_(i*q_cross_v_q))_on_the_side_2pi_torus"),
        rate_equation=(
            "sum_(p+q=k,mu_p+mu_q=sigma)_B_k(v_p,v_q)="
            "(2nu/A0)*v_k*sum_(r:mu_k+2r=sigma)_(mu_k-r)*a_r"
        ),
        prefix_input_bound=("sigma<=Sigma_and_mu_p+mu_q=sigma_imply_mu_p_mu_q<=Sigma-1"),
        prefix_rhs_bound=("nonzero_rhs_at_sigma<=Sigma_implies_mu_k<=Sigma-2_and_r<=Sigma/2"),
        output_scope=(
            "include_every_pair_output_and_every_rhs_rate_even_when_v_k_or_the_left_rate_is_zero"
        ),
        parseval_cancellation=("a_r=c_T*a_r_raw_A0=c_T*(A_prefix_raw+A_tail_raw)_and_c_T_cancels"),
        only_unresolved_tail_datum="A0=A_prefix+A_tail_with_A_tail>0",
        helicity_constraint="h_r=c*a_r_on_every_prefix_shell_for_one_common_real_c",
        low_output_pair_identity=(
            "B_k(v_p,v_q)+B_k(v_q,v_p)=-i*P_k*((k_dot_v_p)*v_q+(k_dot_v_q)*v_p)"
        ),
        low_output_pair_bound=("norm_of_symmetrized_pair<=2*sqrt(mu_k)*norm(v_p)*norm(v_q)"),
        low_output_annular_gate=(
            "for_k0=(1,0,0)_each_rate_1+2r_requires_the_annular_sum_to_equal_"
            "the_declared_real_multiple_of_v_k0"
        ),
        gauge="v_(1,0,0)_first_transverse_coordinate_equals_one_real",
        scale_parameter="viscosity_is_a_searched_positive_parameter",
        optimizer_box=(
            "abs_coeff<=3_abs_log_tail<=8_abs_log_viscosity<=4_abs_helicity_parameter<=5"
        ),
        nontriviality_constraint=(
            "lowest_and_highest_low_output_visible_shells_have_declared_positive_mass_fractions"
        ),
        numerical_feasibility_gate=(
            "max_coefficient_helicity_mass_activity_and_low_output_annular_errors<=tolerance"
        ),
        not_galerkin_closure=True,
        prefix_is_necessary_not_sufficient=True,
    )


def build_b204_provenance() -> B204Provenance:
    return B204Provenance(
        commit="83c4e7a0b423ab445891d883aa1838922ff71e64",
        tag="breakthrough-204-finite-support-equality-interval-rigidity",
        source_path=(
            "src/ns_persistence/certification/finite_support_equality_interval_rigidity.py"
        ),
        source_sha256="94ba39948b6bd7189d6f3f0a0895a578531c2daba9766bd2b4820686da05fadd",
        proof_path="proofs/b204-finite-support-equality-interval-rigidity.md",
        proof_sha256="9f5afc39730f40c18701bc65ae9634be0d06b04fbc55ea4a8e95e3eb9681a934",
        certificate_path=(
            "research/runs/b204-finite-support-equality-interval-rigidity/b204-certificate.json"
        ),
        certificate_sha256=("3561f0a1af93bd2f80c4cffced0d1d9e54f8cf86e4de4a2bd95e2e5535ab3f8c"),
    )


def build_execution_closure() -> ExecutionClosure:
    import_target: Literal[
        "src/ns_persistence/experiments/equality_interval_prefix_feasibility_scout.py"
    ] = "src/ns_persistence/experiments/equality_interval_prefix_feasibility_scout.py"
    root = Path(__file__).resolve().parents[3]
    return ExecutionClosure(
        import_target=import_target,
        target_source_sha256=_sha256(root / import_target),
        eager_package_dependencies=(
            ExecutionDependency(
                path="src/ns_persistence/__init__.py",
                sha256="3172ab29115e925501591239b3b9f0b3a3761fd9f94b9d7cfb7aee5078878cb4",
            ),
            ExecutionDependency(
                path="src/ns_persistence/diagnostics.py",
                sha256="02212cdc8e1c22cd93f4271aa105dff52dc4dc6cb54c0737e2913fb7bffc9e71",
            ),
            ExecutionDependency(
                path="src/ns_persistence/experiments/__init__.py",
                sha256="5384bfdb2df380b6557cc7a71d16891415bccaa87699406e236f752c6415389f",
            ),
            ExecutionDependency(
                path="src/ns_persistence/lattice.py",
                sha256="facbbaf6fe23d829ce80f0c2ba046640850fc634cb5cbf5e4ecc33f1f52a5b45",
            ),
            ExecutionDependency(
                path="src/ns_persistence/mode_networks.py",
                sha256="167aded3339fcee77788847dde2cdc7af1ea0fe37a4a42ece5b28a6a17122854",
            ),
            ExecutionDependency(
                path="src/ns_persistence/models.py",
                sha256="8e6b754384d82a19afb3028b8e3e5e6801a21019ce9d1bd6f4e7755cca302462",
            ),
            ExecutionDependency(
                path="src/ns_persistence/optimizers.py",
                sha256="12550c00b2fc2b8252915650bc9d02187e12fca10923e50ab2b6c4dda5d3eeff",
            ),
            ExecutionDependency(
                path="src/ns_persistence/spectral.py",
                sha256="37201c33c531ca2962cc0559636c6a8c10f759a40ddbc94ba4dee75534929708",
            ),
            ExecutionDependency(
                path="src/ns_persistence/triads.py",
                sha256="e5adf901ec348bc09d5f3e117f782afc3170aaa1366d6baa22cb5e43de803911",
            ),
            ExecutionDependency(
                path="src/ns_persistence/types.py",
                sha256="6e834b200ebe584fe85f81b12c5d98ba1e7cee2c6b076e35347a47eceb65f416",
            ),
        ),
        copied_root_verification=(
            "fresh_python_B_module_verify_with_only_target_eager_closure_and_b204_evidence"
        ),
    )


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_execution_dependencies(root: Path) -> None:
    closure = build_execution_closure()
    if _sha256(root / closure.import_target) != closure.target_source_sha256:
        raise ValueError("B205 target source hash drifted")
    for dependency in closure.eager_package_dependencies:
        if _sha256(root / dependency.path) != dependency.sha256:
            raise ValueError(f"B205 execution dependency hash drifted: {dependency.path}")


def verify_b204_evidence(root: Path) -> None:
    provenance = build_b204_provenance()
    for path, expected in (
        (provenance.source_path, provenance.source_sha256),
        (provenance.proof_path, provenance.proof_sha256),
        (provenance.certificate_path, provenance.certificate_sha256),
    ):
        if _sha256(root / path) != expected:
            raise ValueError(f"B205 B204 evidence hash drifted: {path}")


def _eigenvalue(mode: Mode) -> int:
    return mode[0] ** 2 + mode[1] ** 2 + mode[2] ** 2


def _canonical_representative(mode: Mode) -> bool:
    for component in mode:
        if component != 0:
            return component > 0
    return False


@cache
def _stored_modes(cutoff: int) -> tuple[Mode, ...]:
    radius = math.isqrt(cutoff - 1)
    modes = [
        (first, second, third)
        for first in range(-radius, radius + 1)
        for second in range(-radius, radius + 1)
        for third in range(-radius, radius + 1)
        if 1 <= first * first + second * second + third * third <= cutoff - 1
    ]
    return tuple(sorted(modes, key=lambda mode: (_eigenvalue(mode), mode)))


@cache
def _representative_modes(cutoff: int) -> tuple[Mode, ...]:
    lowest = (1, 0, 0)
    others = [
        mode for mode in _stored_modes(cutoff) if _canonical_representative(mode) and mode != lowest
    ]
    return (lowest, *others)


def _parameter_dimension(cutoff: int) -> int:
    return 4 * len(_representative_modes(cutoff)) + 1


def _tested_annular_shell(cutoff: int) -> int:
    eligible = {
        _eigenvalue(mode) for mode in _stored_modes(cutoff) if 1 + 2 * _eigenvalue(mode) <= cutoff
    }
    tested = max(eligible)
    if tested <= 1:
        raise ValueError("B205 requires a genuinely nonlowest annular shell")
    return tested


def _transverse_basis(mode: Mode) -> tuple[RealVector, RealVector]:
    wave = np.asarray(mode, dtype=np.float64)
    direction = wave / np.linalg.norm(wave)
    coordinate_axes = np.eye(3, dtype=np.float64)
    anchor = coordinate_axes[int(np.argmin(np.abs(coordinate_axes @ direction)))]
    first = np.cross(direction, anchor)
    first /= np.linalg.norm(first)
    second = np.cross(direction, first)
    return np.asarray(first, dtype=np.float64), np.asarray(second, dtype=np.float64)


def _decode_parameters(
    cutoff: int,
    parameters: ParameterValues,
) -> tuple[FourierField, float, float, float, float]:
    expected_dimension = _parameter_dimension(cutoff)
    if len(parameters) != expected_dimension:
        raise ValueError(
            f"cutoff {cutoff} requires {expected_dimension} parameters, got {len(parameters)}"
        )
    field: FourierField = {}
    cursor = 0
    for representative_index, mode in enumerate(_representative_modes(cutoff)):
        first, second = _transverse_basis(mode)
        if representative_index == 0:
            first_coordinate = complex(1.0, 0.0)
            second_coordinate = complex(parameters[cursor], parameters[cursor + 1])
            cursor += 2
        else:
            first_coordinate = complex(parameters[cursor], parameters[cursor + 1])
            second_coordinate = complex(parameters[cursor + 2], parameters[cursor + 3])
            cursor += 4
        coefficient = np.asarray(
            first_coordinate * first + second_coordinate * second,
            dtype=np.complex128,
        )
        field[mode] = coefficient
        field[(-mode[0], -mode[1], -mode[2])] = np.conjugate(coefficient)
    tail_mass = math.exp(parameters[cursor])
    viscosity = math.exp(parameters[cursor + 1])
    common_helicity = math.tanh(parameters[cursor + 2])
    return field, tail_mass, viscosity, common_helicity, 1.0


def _shell_masses(field: FourierField) -> ShellScalars:
    masses: ShellScalars = {}
    for mode, coefficient in field.items():
        shell = _eigenvalue(mode)
        masses[shell] = masses.get(shell, 0.0) + float(np.vdot(coefficient, coefficient).real)
    return masses


def _shell_helicities(field: FourierField) -> ShellScalars:
    helicities: ShellScalars = {}
    for mode, coefficient in field.items():
        wave = np.asarray(mode, dtype=np.float64)
        curl = 1j * np.cross(wave, coefficient)
        shell = _eigenvalue(mode)
        value = float(np.vdot(coefficient, curl).real)
        helicities[shell] = helicities.get(shell, 0.0) + value
    return helicities


def _projected_bilinear(
    mode: Mode,
    left: ComplexVector,
    right_mode: Mode,
    right: ComplexVector,
) -> ComplexVector:
    wave = np.asarray(mode, dtype=np.float64)
    right_wave = np.asarray(right_mode, dtype=np.float64)
    value = np.asarray(np.cross(left, 1j * np.cross(right_wave, right)), dtype=np.complex128)
    eigenvalue = _eigenvalue(mode)
    if eigenvalue > 0:
        value = value - wave * np.dot(wave, value) / float(eigenvalue)
    return np.asarray(value, dtype=np.complex128)


@cache
def _rate_pairs(cutoff: int) -> RatePairMap:
    mutable: dict[RateKey, list[OrderedPair]] = {}
    modes = _stored_modes(cutoff)
    for left in modes:
        left_eigenvalue = _eigenvalue(left)
        for right in modes:
            rate = left_eigenvalue + _eigenvalue(right)
            if rate > cutoff:
                continue
            output = (
                left[0] + right[0],
                left[1] + right[1],
                left[2] + right[2],
            )
            mutable.setdefault((output, rate), []).append((left, right))
    shell_values = tuple(sorted({_eigenvalue(mode) for mode in modes}))
    for mode in modes:
        mode_eigenvalue = _eigenvalue(mode)
        for shell in shell_values:
            rate = mode_eigenvalue + 2 * shell
            if rate <= cutoff:
                mutable.setdefault((mode, rate), [])
    return {
        key: tuple(pairs)
        for key, pairs in sorted(mutable.items(), key=lambda item: (item[0][1], item[0][0]))
    }


def build_prefix_inventory(cutoff: int) -> PrefixInventory:
    modes = _stored_modes(cutoff)
    mode_set = set(modes)
    pairs = _rate_pairs(cutoff)
    shells = {_eigenvalue(mode) for mode in modes}
    zero_rhs = sum(
        1
        for mode, rate in pairs
        if mode not in mode_set
        or rate <= _eigenvalue(mode)
        or (rate - _eigenvalue(mode)) % 2 != 0
        or (rate - _eigenvalue(mode)) // 2 not in shells
        or _eigenvalue(mode) == (rate - _eigenvalue(mode)) // 2
    )
    return PrefixInventory(
        cutoff=cutoff,
        maximum_stored_eigenvalue=max(shells),
        full_mode_count=len(modes),
        representative_mode_count=len(_representative_modes(cutoff)),
        shell_count=len(shells),
        rate_group_count=len(pairs),
        complex_component_equation_count=3 * len(pairs),
        real_scalar_equation_count=6 * len(pairs),
        zero_right_side_rate_count=zero_rhs,
        maximum_pair_input_eigenvalue=max(shells),
        maximum_rhs_mode_eigenvalue=cutoff - 2,
        highest_tested_annular_shell=_tested_annular_shell(cutoff),
        tail_independent_except_a0=True,
    )


def _right_side(
    key: RateKey,
    field: FourierField,
    shell_masses: ShellScalars,
    a0_raw: float,
    viscosity: float,
) -> ComplexVector:
    mode, rate = key
    mode_eigenvalue = _eigenvalue(mode)
    difference = rate - mode_eigenvalue
    if difference <= 0 or difference % 2 != 0 or mode not in field:
        return np.zeros(3, dtype=np.complex128)
    shell = difference // 2
    shell_mass = shell_masses.get(shell, 0.0)
    factor = (2.0 * viscosity / a0_raw) * (mode_eigenvalue - shell) * shell_mass
    return np.asarray(factor * field[mode], dtype=np.complex128)


def _grouped_coefficient_residuals(
    cutoff: int,
    field: FourierField,
    shell_masses: ShellScalars,
    a0_raw: float,
    viscosity: float,
) -> ResidualMap:
    residuals: ResidualMap = {}
    for key, pairs in _rate_pairs(cutoff).items():
        output, _ = key
        left_side = np.zeros(3, dtype=np.complex128)
        for left, right in pairs:
            left_side += _projected_bilinear(output, field[left], right, field[right])
        residuals[key] = left_side - _right_side(
            key,
            field,
            shell_masses,
            a0_raw,
            viscosity,
        )
    return residuals


def _direct_coefficient_residuals(
    cutoff: int,
    field: FourierField,
    shell_masses: ShellScalars,
    a0_raw: float,
    viscosity: float,
) -> ResidualMap:
    accumulated: ResidualMap = {}
    modes = _stored_modes(cutoff)
    for left in modes:
        for right in modes:
            rate = _eigenvalue(left) + _eigenvalue(right)
            if rate > cutoff:
                continue
            output = (
                left[0] + right[0],
                left[1] + right[1],
                left[2] + right[2],
            )
            key = (output, rate)
            term = _projected_bilinear(output, field[left], right, field[right])
            accumulated[key] = accumulated.get(key, np.zeros(3, dtype=np.complex128)) + term
    for key in _rate_pairs(cutoff):
        left_side = accumulated.get(key, np.zeros(3, dtype=np.complex128))
        accumulated[key] = left_side - _right_side(
            key,
            field,
            shell_masses,
            a0_raw,
            viscosity,
        )
    return {
        key: accumulated[key] for key in sorted(accumulated, key=lambda value: (value[1], value[0]))
    }


def _coefficient_vector_for_cutoff(
    cutoff: int,
    residuals: ResidualMap,
    prefix_mass: float,
) -> RealVector:
    values: list[float] = []
    for key in _rate_pairs(cutoff):
        residual = residuals[key] / prefix_mass
        values.extend(float(value) for value in residual.real)
        values.extend(float(value) for value in residual.imag)
    return np.asarray(values, dtype=np.float64)


def _lowest_output_annular_diagnostics(
    cutoff: int,
    field: FourierField,
    shell_masses: ShellScalars,
    a0_raw: float,
    viscosity: float,
) -> tuple[int, float, float]:
    lowest_mode = (1, 0, 0)
    lowest_coefficient = field[lowest_mode]
    lowest_norm_squared = float(np.vdot(lowest_coefficient, lowest_coefficient).real)
    span_distances: list[float] = []
    scalar_errors: list[float] = []
    for shell in sorted(shell_masses):
        rate = 1 + 2 * shell
        key = (lowest_mode, rate)
        if rate > cutoff or key not in _rate_pairs(cutoff):
            continue
        left_side = np.zeros(3, dtype=np.complex128)
        for left, right in _rate_pairs(cutoff)[key]:
            left_side += _projected_bilinear(
                lowest_mode,
                field[left],
                right,
                field[right],
            )
        real_scalar = float(np.vdot(lowest_coefficient, left_side).real) / lowest_norm_squared
        span_residual = left_side - real_scalar * lowest_coefficient
        required_scalar = (2.0 * viscosity / a0_raw) * (1 - shell) * shell_masses[shell]
        span_distances.append(float(np.linalg.norm(span_residual)))
        scalar_errors.append(abs(real_scalar - required_scalar) * math.sqrt(lowest_norm_squared))
    if not span_distances:
        raise ValueError("B205 cutoff omitted every lowest-output annular rate")
    return len(span_distances), max(span_distances), max(scalar_errors)


def _objective_vector(
    config: B205PilotConfig,
    cutoff: int,
    parameters: ParameterValues,
) -> RealVector:
    field, tail_mass, viscosity, common_helicity, _ = _decode_parameters(cutoff, parameters)
    shell_masses = _shell_masses(field)
    prefix_mass = sum(shell_masses.values())
    a0_raw = prefix_mass + tail_mass
    coefficients = _grouped_coefficient_residuals(
        cutoff,
        field,
        shell_masses,
        a0_raw,
        viscosity,
    )
    values = list(_coefficient_vector_for_cutoff(cutoff, coefficients, prefix_mass))
    helicities = _shell_helicities(field)
    for shell in sorted(shell_masses):
        values.append(
            (helicities.get(shell, 0.0) - common_helicity * shell_masses[shell]) / prefix_mass
        )
    tested_shell = _tested_annular_shell(cutoff)
    values.append(shell_masses[1] / prefix_mass - config.lowest_shell_mass_fraction_target)
    values.append(
        shell_masses[tested_shell] / prefix_mass - config.annular_shell_mass_fraction_target
    )
    return np.asarray(values, dtype=np.float64)


def _field_audit(field: FourierField) -> FieldAudit:
    divergence_error = 0.0
    hermitian_error = 0.0
    for mode, coefficient in field.items():
        wave = np.asarray(mode, dtype=np.float64)
        divergence_error = max(divergence_error, abs(complex(np.dot(wave, coefficient))))
        opposite = (-mode[0], -mode[1], -mode[2])
        hermitian_error = max(
            hermitian_error,
            float(np.max(np.abs(field[opposite] - np.conjugate(coefficient)))),
        )
    return FieldAudit(
        maximum_divergence_error=float(divergence_error),
        maximum_hermitian_error=float(hermitian_error),
        zero_mode_error=0.0,
    )


def evaluate_prefix_candidate(
    config: B205PilotConfig,
    cutoff: int,
    parameters: ParameterValues,
) -> PrefixCandidateObservation:
    field, tail_mass, viscosity, common_helicity, lowest_gauge = _decode_parameters(
        cutoff,
        parameters,
    )
    shell_masses = _shell_masses(field)
    helicities = _shell_helicities(field)
    prefix_mass = sum(shell_masses.values())
    a0_raw = prefix_mass + tail_mass
    grouped = _grouped_coefficient_residuals(
        cutoff,
        field,
        shell_masses,
        a0_raw,
        viscosity,
    )
    direct = _direct_coefficient_residuals(
        cutoff,
        field,
        shell_masses,
        a0_raw,
        viscosity,
    )
    grouped_vector = _coefficient_vector_for_cutoff(cutoff, grouped, prefix_mass)
    direct_vector = _coefficient_vector_for_cutoff(cutoff, direct, prefix_mass)
    helicity_vector = np.asarray(
        [
            (helicities.get(shell, 0.0) - common_helicity * shell_masses[shell]) / prefix_mass
            for shell in sorted(shell_masses)
        ],
        dtype=np.float64,
    )
    tested_shell = _tested_annular_shell(cutoff)
    lowest_fraction = shell_masses[1] / prefix_mass
    tested_fraction = shell_masses[tested_shell] / prefix_mass
    lowest_activity = lowest_fraction - config.lowest_shell_mass_fraction_target
    annular_activity = tested_fraction - config.annular_shell_mass_fraction_target
    activities = np.asarray((lowest_activity, annular_activity))
    combined = np.concatenate((grouped_vector, helicity_vector, activities))
    direct_combined = np.concatenate((direct_vector, helicity_vector, activities))
    raw_maximum = max(float(np.linalg.norm(value)) for value in grouped.values())
    annular_count, annular_span, annular_scalar = _lowest_output_annular_diagnostics(
        cutoff,
        field,
        shell_masses,
        a0_raw,
        viscosity,
    )
    return PrefixCandidateObservation(
        parameter_dimension=len(parameters),
        coefficient_group_count=len(grouped),
        coefficient_normalized_rms=float(np.sqrt(np.mean(grouped_vector**2))),
        coefficient_normalized_maximum=float(np.max(np.abs(grouped_vector))),
        coefficient_raw_maximum=raw_maximum,
        helicity_normalized_rms=float(np.sqrt(np.mean(helicity_vector**2))),
        helicity_normalized_maximum=float(np.max(np.abs(helicity_vector))),
        lowest_shell_activity_absolute_error=abs(float(lowest_activity)),
        lowest_output_annular_group_count=annular_count,
        lowest_output_real_span_distance_maximum=float(annular_span / prefix_mass),
        lowest_output_required_scalar_error_maximum=float(annular_scalar / prefix_mass),
        annular_activity_absolute_error=abs(float(annular_activity)),
        combined_normalized_residual=float(np.sqrt(np.mean(combined**2))),
        direct_combined_normalized_residual=float(np.sqrt(np.mean(direct_combined**2))),
        maximum_direct_recomputation_error=float(np.max(np.abs(grouped_vector - direct_vector))),
        prefix_raw_mass=float(prefix_mass),
        prefix_tail_mass=float(tail_mass),
        a0_raw_mass=float(a0_raw),
        prefix_mass_fraction=float(prefix_mass / a0_raw),
        viscosity=float(viscosity),
        common_shell_helicity_ratio=float(common_helicity),
        lowest_mode_gauge_real=float(lowest_gauge),
        lowest_mode_gauge_imaginary=0.0,
        tested_annular_shell=tested_shell,
        tested_annular_shell_mass_fraction=float(tested_fraction),
        lowest_shell_mass_fraction=float(lowest_fraction),
        audit=_field_audit(field),
    )


def initial_parameter_vector(
    config: B205PilotConfig,
    cutoff: int,
    restart_index: int,
) -> ParameterValues:
    dimension = _parameter_dimension(cutoff)
    random = np.random.default_rng(config.seed + 1009 * cutoff + 7919 * restart_index)
    values = np.asarray(random.normal(0.0, 0.16, size=dimension), dtype=np.float64)
    values[-3] = float(random.normal(0.0, 0.5))
    values[-2] = float(random.normal(0.0, 0.2))
    values[-1] = float(random.normal(0.0, 0.2))
    clipped = _clip_parameters(values)
    return tuple(float(value) for value in clipped)


def _observation_is_feasible(
    config: B205PilotConfig,
    observation: PrefixCandidateObservation,
) -> bool:
    gate = max(
        observation.coefficient_normalized_maximum,
        observation.helicity_normalized_maximum,
        observation.lowest_shell_activity_absolute_error,
        observation.annular_activity_absolute_error,
        observation.lowest_output_real_span_distance_maximum,
        observation.lowest_output_required_scalar_error_maximum,
    )
    return gate <= config.feasibility_tolerance


def _clip_parameters(values: RealVector) -> RealVector:
    clipped = np.asarray(values, dtype=np.float64).copy()
    clipped[:-3] = np.clip(
        clipped[:-3],
        -COEFFICIENT_ABSOLUTE_BOUND,
        COEFFICIENT_ABSOLUTE_BOUND,
    )
    clipped[-3] = np.clip(
        clipped[-3],
        -TAIL_LOG_ABSOLUTE_BOUND,
        TAIL_LOG_ABSOLUTE_BOUND,
    )
    clipped[-2] = np.clip(
        clipped[-2],
        -VISCOSITY_LOG_ABSOLUTE_BOUND,
        VISCOSITY_LOG_ABSOLUTE_BOUND,
    )
    clipped[-1] = np.clip(
        clipped[-1],
        -HELICITY_PARAMETER_ABSOLUTE_BOUND,
        HELICITY_PARAMETER_ABSOLUTE_BOUND,
    )
    return clipped


def _optimize_task(task: OptimizationTask) -> OptimizationRestart:
    config, cutoff, restart_index = task
    initial = initial_parameter_vector(config, cutoff, restart_index)
    parameters = np.asarray(initial, dtype=np.float64)
    residual = _objective_vector(config, cutoff, tuple(float(value) for value in parameters))
    initial_norm = float(np.sqrt(np.mean(residual**2)))
    best_parameters = parameters.copy()
    best_residual = residual.copy()
    best_loss = float(np.dot(residual, residual))
    damping = 1.0e-3
    accepted_steps = 0
    iterations_completed = 0
    for iteration in range(config.maximum_iterations):
        iterations_completed = iteration + 1
        if math.sqrt(best_loss / best_residual.size) <= config.feasibility_tolerance:
            break
        jacobian = np.empty((best_residual.size, best_parameters.size), dtype=np.float64)
        for index in range(best_parameters.size):
            step = config.finite_difference_step * (1.0 + abs(best_parameters[index]))
            displaced = best_parameters.copy()
            displaced[index] += step
            displaced = _clip_parameters(displaced)
            changed = displaced[index] - best_parameters[index]
            if changed == 0.0:
                displaced[index] = best_parameters[index] - step
                displaced = _clip_parameters(displaced)
                changed = displaced[index] - best_parameters[index]
            trial_residual = _objective_vector(
                config,
                cutoff,
                tuple(float(value) for value in displaced),
            )
            jacobian[:, index] = (trial_residual - best_residual) / changed
        normal = jacobian.T @ jacobian + damping * np.eye(best_parameters.size)
        gradient = jacobian.T @ best_residual
        try:
            direction = np.linalg.solve(normal, -gradient)
        except np.linalg.LinAlgError:
            direction = np.linalg.lstsq(normal, -gradient, rcond=None)[0]
        if not np.all(np.isfinite(direction)):
            break
        direction_norm = float(np.linalg.norm(direction))
        if direction_norm > 2.0:
            direction *= 2.0 / direction_norm
        accepted = False
        for scale in (1.0, 0.5, 0.25, 0.125):
            trial_parameters = _clip_parameters(best_parameters + scale * direction)
            trial_residual = _objective_vector(
                config,
                cutoff,
                tuple(float(value) for value in trial_parameters),
            )
            trial_loss = float(np.dot(trial_residual, trial_residual))
            if trial_loss < best_loss:
                best_parameters = trial_parameters
                best_residual = trial_residual
                best_loss = trial_loss
                damping = max(1.0e-9, damping * 0.35)
                accepted_steps += 1
                accepted = True
                break
        if not accepted:
            damping = min(1.0e9, damping * 10.0)
    final_parameters = tuple(float(value) for value in best_parameters)
    return OptimizationRestart(
        restart_index=restart_index,
        iterations_completed=iterations_completed,
        accepted_steps=accepted_steps,
        initial_combined_normalized_residual=initial_norm,
        parameters=final_parameters,
        observation=evaluate_prefix_candidate(config, cutoff, final_parameters),
    )


def _truth_boundary() -> TruthBoundary:
    return TruthBoundary(
        exact_tail_independent_prefix_contract_derived=True,
        exact_full_pde_prefix_equations_used=True,
        numerical_reconnaissance_only=True,
        finite_search_limited_to_declared_restarts_iterations_and_box=True,
        positive_tail_mass_is_only_scalar_slack_not_a_tail_construction=True,
        failed_numerical_gate_is_not_an_infinite_support_no_go=True,
        scalar_tail_contradiction_certified=False,
        infinite_support_solution_certified=False,
        equality_interval_certified=False,
        nse_trajectory_certified=False,
        continuation_certified=False,
        global_regularity_certified=False,
        clay_problem_solved=False,
        literature_novelty_claimed=False,
    )


def run_b205_prefix_feasibility(config: B205PilotConfig) -> B205PilotReport:
    tasks = tuple(
        (config, cutoff, restart_index)
        for cutoff in config.cutoffs
        for restart_index in range(config.restarts)
    )
    if config.workers == 1:
        completed = tuple(_optimize_task(task) for task in tasks)
    else:
        with ThreadPoolExecutor(max_workers=min(config.workers, len(tasks))) as executor:
            completed = tuple(executor.map(_optimize_task, tasks))
    by_cutoff: dict[int, list[OptimizationRestart]] = {cutoff: [] for cutoff in config.cutoffs}
    for task, restart in zip(tasks, completed, strict=True):
        by_cutoff[task[1]].append(restart)
    rows: list[PrefixCutoffRow] = []
    for cutoff in config.cutoffs:
        restarts = tuple(sorted(by_cutoff[cutoff], key=lambda row: row.restart_index))
        best = min(
            restarts,
            key=lambda row: (row.observation.combined_normalized_residual, row.restart_index),
        )
        rows.append(
            PrefixCutoffRow(
                cutoff=cutoff,
                inventory=build_prefix_inventory(cutoff),
                restarts=restarts,
                best_restart_index=best.restart_index,
                best_observation=best.observation,
                feasible_at_declared_tolerance=_observation_is_feasible(config, best.observation),
            )
        )
    row_tuple = tuple(rows)
    every_feasible = all(row.feasible_at_declared_tolerance for row in row_tuple)
    summary = SearchSummary(
        parallel_backend="deterministic_thread_pool",
        cutoff_schedule=config.cutoffs,
        best_residuals=tuple(
            row.best_observation.combined_normalized_residual for row in row_tuple
        ),
        direct_recomputation_maximum=max(
            row.best_observation.maximum_direct_recomputation_error for row in row_tuple
        ),
        every_cutoff_feasible=every_feasible,
        result=(
            "bounded_prefix_ladder_feasible"
            if every_feasible
            else "bounded_prefix_ladder_no_feasible_candidate"
        ),
    )
    return B205PilotReport(
        schema_version="b205-equality-interval-prefix-feasibility-scout-v1",
        config=config,
        b204_provenance=build_b204_provenance(),
        execution_closure=build_execution_closure(),
        contract=build_mathematical_contract(),
        rows=row_tuple,
        summary=summary,
        truth=_truth_boundary(),
    )


def _write_report(path: Path, report: B205PilotReport) -> None:
    path.write_text(report.model_dump_json(indent=2) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the B205 full-PDE prefix feasibility scout.")
    parser.add_argument("command", choices=("build", "verify"))
    parser.add_argument("path")
    arguments = parser.parse_args()
    path = Path(arguments.path)
    root = Path(__file__).resolve().parents[3]
    verify_execution_dependencies(root)
    verify_b204_evidence(root)
    if arguments.command == "build":
        _write_report(path, run_b205_prefix_feasibility(B205PilotConfig()))
        return
    B205PilotReport.model_validate_json(path.read_text(), strict=True)


if __name__ == "__main__":
    main()
