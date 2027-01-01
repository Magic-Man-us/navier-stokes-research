from __future__ import annotations

from hashlib import sha256
from math import fsum, isclose, isfinite, log2, tau
from pathlib import PurePosixPath
from sys import float_info
from typing import Annotated, Literal, Self

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)

from ns_persistence.lattice import (
    integer_lattice_rank,
    is_closed_triad,
    primitive_integer_normal,
)
from ns_persistence.types import (
    MINIMUM_GENUINELY_3D_ENERGY_FRACTION,
    AbsoluteTolerance,
    ActiveBandwidth,
    ArtifactPath,
    AwareTimestamp,
    BandwidthSchedule,
    BudgetResidual,
    CandidateCount,
    CandidateIndex,
    CflNumber,
    CriticalEfficiency,
    CriticalEfficiencyDerivative,
    DealiasConvention,
    DiagnosticValue,
    EnergyCap,
    Enstrophy,
    EnstrophyProduction,
    EnstrophyShellFraction,
    EvidenceTier,
    ExactSparseFourierField,
    ExactVectorInterval,
    ExecutionCompletedFlag,
    FeasibleFlag,
    FinalTime,
    FourierMode,
    FourierSupport,
    FourierTriad,
    G1Quantity,
    G1RefinementKind,
    G1RunKind,
    GatePassedFlag,
    GateThreshold,
    GenuinelyThreeDimensionalEnergyFraction,
    GitRevision,
    GridSchedule,
    GridSize,
    Helicity,
    HelicitySign,
    IntegrationStepCount,
    IntervalCount,
    InvariantError,
    InvariantPassedFlag,
    KineticEnergy,
    KineticEnergyDerivative,
    LatticeRank,
    LuDoeringRatio,
    ModalEnergyShare,
    ModeNetworkConnectedFlag,
    ModeNetworkTriads,
    NewModeEnergyShare,
    NonblankText,
    NonnegativeViscosity,
    ObservedOrder,
    OrderedModePairCount,
    Palinstrophy,
    PhaseRadians,
    PhysicalTime,
    PositiveInteger,
    PositiveRayPolynomialCoefficient,
    QuadratureEnstrophy,
    QuadraturePalinstrophy,
    QuadratureStretching,
    RandomSeed,
    RationalIntervalBounds,
    RayAmplitude,
    RayPolynomialCoefficient,
    RefinementDifference,
    RefinementMode,
    RelativeTolerance,
    RunId,
    RunStatus,
    SavedPrefixStride,
    SecondEnstrophyDerivative,
    Sha256Digest,
    ShellSquaredRadius,
    SideLength,
    SoftwareVersion,
    StepIndex,
    TimeStep,
    Viscosity,
    VortexStretching,
    WallTimeSeconds,
    WorkerCount,
)

ZERO_MODE: FourierMode = (0, 0, 0)
ENERGY_SHARE_SUM_TOLERANCE = 1.0e-12
QUADRATIC_BANDWIDTH_FACTOR = 6
G1_SAVED_PREFIX_STRIDE = 2
FIXED_STEP_SCHEDULE_ULP_FACTOR = 32.0
G1_SIDE_LENGTH = tau
G1_TAYLOR_GREEN_VISCOSITY = 0.01
G1_TAYLOR_GREEN_FINAL_TIME = 8.0
G1_INVISCID_FINAL_TIME = 0.2
G1_PARSEVAL_TOLERANCE = 1.0e-10
G1_DIVERGENCE_TOLERANCE = 1.0e-12
G1_DIMENSIONAL_FLOOR_FRACTION = 1.0e-14
G1_DENOMINATOR_FLOOR = 1.0e-30
G1_BUDGET_LIMIT = 1.0e-2
G1_DERIVATIVE_IDENTITY_TOLERANCE = 1.0e-10
G1_LU_DOERING_CEILING = 1.0
G1_CFL_CEILING = 0.4
G1_TEMPORAL_ABSOLUTE_FACTOR = 1.0e-10
G1_TEMPORAL_ORDER_MINIMUM = 3.5
G1_TEMPORAL_FINE_RELATIVE_TOLERANCE = 1.0e-4
G1_SPATIAL_CURVE_TOLERANCE = 1.0e-3
G1_NONLINEAR_PEAK_RATIO_MINIMUM = 1.6
G1_NONLINEAR_DERIVATIVE_MARGIN_FRACTION = 1.0e-6
G1_NONLINEAR_SHELL_FRACTION_MINIMUM = 1.0e-2
G1_NONLINEAR_PEAK_SIDE_INTERVAL_COUNT = 2
G1_INITIAL_SHELL_SQUARED_RADIUS = 3
G1_INVARIANT_FLOOR_EPSILON_FACTOR = 256.0
G1_ARCHIVE_REPLAY_RELATIVE_TOLERANCE = 1.0e-12
G1_ARCHIVE_INVARIANT_REPLAY_EPSILON_FACTOR = 32.0


def _canonical_representative(mode: FourierMode) -> FourierMode:
    first_nonzero = next((component for component in mode if component != 0), None)
    if first_nonzero is None or first_nonzero > 0:
        return mode
    return (-mode[0], -mode[1], -mode[2])


def _representative_support(triads: ModeNetworkTriads) -> FourierSupport:
    return tuple(sorted({_canonical_representative(mode) for triad in triads for mode in triad}))


def _canonical_triad_edge(triad: FourierTriad) -> FourierTriad:
    ordered_modes = sorted(triad)
    negated_modes = sorted((-mode[0], -mode[1], -mode[2]) for mode in triad)
    ordered_edge: FourierTriad = (
        ordered_modes[0],
        ordered_modes[1],
        ordered_modes[2],
    )
    negated_edge: FourierTriad = (
        negated_modes[0],
        negated_modes[1],
        negated_modes[2],
    )
    return min(ordered_edge, negated_edge)


def _triad_graph_is_connected(triads: ModeNetworkTriads) -> ModeNetworkConnectedFlag:
    representative_triads = tuple(
        {_canonical_representative(mode) for mode in triad} for triad in triads
    )
    visited = {0}
    frontier = [0]
    while frontier:
        current = frontier.pop()
        for candidate, representative_triad in enumerate(representative_triads):
            if candidate not in visited and (representative_triads[current] & representative_triad):
                visited.add(candidate)
                frontier.append(candidate)
    return len(visited) == len(representative_triads)


class _StrictFrozenModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True, validate_default=True)


class SpectralRunConfig(_StrictFrozenModel):
    grid_size: GridSize
    viscosity: Viscosity
    side_length: SideLength
    seed: RandomSeed
    active_bandwidth: ActiveBandwidth | None = None
    absolute_tolerance: AbsoluteTolerance
    relative_tolerance: RelativeTolerance

    @model_validator(mode="after")
    def active_modes_fit_strict_cutoff(self) -> Self:
        if self.active_bandwidth is not None and 3 * self.active_bandwidth >= self.grid_size:
            raise ValueError("active bandwidth must satisfy 3 * bandwidth < grid size")
        return self


class FixedStepIntegrationConfig(SpectralRunConfig):
    final_time: FinalTime
    time_step: TimeStep
    step_count: IntegrationStepCount

    def _require_exact_fixed_step_schedule(self) -> Self:
        expected_final_time = self.step_count * self.time_step
        if not isfinite(expected_final_time):
            raise ValueError("fixed-step expected final time must be finite")
        schedule_tolerance = (
            FIXED_STEP_SCHEDULE_ULP_FACTOR
            * float_info.epsilon
            * max(self.final_time, expected_final_time)
        )
        if abs(self.final_time - expected_final_time) > schedule_tolerance:
            raise ValueError("fixed-step final time must equal step count times timestep")
        return self

    @model_validator(mode="after")
    def schedule_and_equation_are_consistent(self) -> Self:
        return self._require_exact_fixed_step_schedule()


class G1IntegrationConfig(FixedStepIntegrationConfig):
    run_id: RunId
    run_kind: G1RunKind
    viscosity: NonnegativeViscosity
    saved_prefix_stride: SavedPrefixStride = G1_SAVED_PREFIX_STRIDE
    archive_replay_relative_tolerance: RelativeTolerance = G1_ARCHIVE_REPLAY_RELATIVE_TOLERANCE
    archive_invariant_replay_epsilon_factor: GateThreshold = (
        G1_ARCHIVE_INVARIANT_REPLAY_EPSILON_FACTOR
    )

    @model_validator(mode="after")
    def schedule_and_equation_are_consistent(self) -> Self:
        if self.run_kind is G1RunKind.TAYLOR_GREEN and self.viscosity <= 0.0:
            raise ValueError("Taylor-Green integration requires positive viscosity")
        if self.run_kind is G1RunKind.INVISCID_ORACLE and self.viscosity != 0.0:
            raise ValueError("the inviscid oracle requires zero viscosity")
        if self.side_length != G1_SIDE_LENGTH:
            raise ValueError("G1 integration uses the frozen side length 2*pi")
        if self.seed != 0:
            raise ValueError("G1 integration uses deterministic seed zero")
        if self.saved_prefix_stride != G1_SAVED_PREFIX_STRIDE:
            raise ValueError("G1 durable states must use prefix stride two")
        if self.archive_replay_relative_tolerance != G1_ARCHIVE_REPLAY_RELATIVE_TOLERANCE:
            raise ValueError("G1 archive replay tolerance drifted")
        if (
            self.archive_invariant_replay_epsilon_factor
            != G1_ARCHIVE_INVARIANT_REPLAY_EPSILON_FACTOR
        ):
            raise ValueError("G1 invariant replay epsilon factor drifted")
        if self.step_count % self.saved_prefix_stride:
            raise ValueError("G1 step count must end on a durable Simpson prefix")
        if self.active_bandwidth is not None and 3 * self.active_bandwidth >= self.grid_size:
            raise ValueError("active bandwidth must satisfy 3 * bandwidth < grid size")
        return self._require_exact_fixed_step_schedule()


class G1DiagnosticSample(_StrictFrozenModel):
    step_index: StepIndex
    physical_time: PhysicalTime
    kinetic_energy: KineticEnergy
    enstrophy: Enstrophy
    helicity: Helicity
    palinstrophy: Palinstrophy
    vortex_stretching: VortexStretching
    kinetic_energy_derivative: KineticEnergyDerivative
    enstrophy_derivative_fourier: EnstrophyProduction
    enstrophy_derivative_direct: EnstrophyProduction
    divergence_relative_error: InvariantError
    maximum_stage_cfl: CflNumber
    outside_initial_shell_enstrophy_fraction: EnstrophyShellFraction | None
    lu_doering_ratio: LuDoeringRatio | None


class G1SampleContext(_StrictFrozenModel):
    step_index: StepIndex
    physical_time: PhysicalTime
    maximum_stage_cfl: CflNumber


class G1BalancePrefix(_StrictFrozenModel):
    step_index: StepIndex
    physical_time: PhysicalTime
    integrated_enstrophy: QuadratureEnstrophy
    integrated_vortex_stretching: QuadratureStretching
    integrated_palinstrophy: QuadraturePalinstrophy
    kinetic_energy_residual: BudgetResidual
    enstrophy_residual: BudgetResidual

    @model_validator(mode="after")
    def prefix_is_positive_and_even(self) -> Self:
        if self.step_index == 0 or self.step_index % G1_SAVED_PREFIX_STRIDE:
            raise ValueError("G1 balance prefixes require positive even step indices")
        if self.physical_time <= 0.0:
            raise ValueError("G1 balance prefixes require positive physical time")
        return self


class G1BalanceLedger(_StrictFrozenModel):
    run_id: RunId
    prefixes: tuple[G1BalancePrefix, ...]

    @model_validator(mode="after")
    def prefixes_are_nonempty_unique_and_ordered(self) -> Self:
        indices = tuple(prefix.step_index for prefix in self.prefixes)
        if not indices:
            raise ValueError("G1 balance ledger requires at least one prefix")
        if indices != tuple(sorted(set(indices))):
            raise ValueError("G1 balance prefix indices must be unique and ordered")
        return self


class G1RunLedger(_StrictFrozenModel):
    config: G1IntegrationConfig
    execution_completed: ExecutionCompletedFlag
    failure_step_index: StepIndex | None
    failure_reason: NonblankText | None
    samples: tuple[G1DiagnosticSample, ...]
    balances: G1BalanceLedger | None
    artifact_paths: tuple[ArtifactPath, ...]
    archive_sha256: Sha256Digest
    metadata_sha256: Sha256Digest
    wall_time_seconds: WallTimeSeconds

    @model_validator(mode="after")
    def trajectory_and_abort_contract_is_consistent(self) -> Self:
        if not self.samples:
            raise ValueError("G1 run ledger requires the initial diagnostic sample")
        sample_indices = tuple(sample.step_index for sample in self.samples)
        if sample_indices != tuple(range(len(self.samples))):
            raise ValueError("G1 samples must form the canonical accepted-step prefix")
        for sample in self.samples:
            expected_time = sample.step_index * self.config.time_step
            if not isclose(
                sample.physical_time,
                expected_time,
                rel_tol=0.0,
                abs_tol=(
                    FIXED_STEP_SCHEDULE_ULP_FACTOR
                    * float_info.epsilon
                    * max(expected_time, self.config.final_time)
                ),
            ):
                raise ValueError("G1 sample physical time drifted from its accepted step")

        terminal_index = self.samples[-1].step_index
        if self.execution_completed:
            if terminal_index != self.config.step_count:
                raise ValueError("completed G1 execution requires its terminal sample")
            if self.failure_step_index is not None or self.failure_reason is not None:
                raise ValueError("completed G1 execution cannot carry failure metadata")
        else:
            if self.failure_step_index is None or self.failure_reason is None:
                raise ValueError("incomplete G1 execution requires failure metadata")
            if not terminal_index < self.failure_step_index <= self.config.step_count:
                raise ValueError("G1 failure step must follow the last accepted sample")

        for sample in self.samples:
            if self.config.run_kind is G1RunKind.TAYLOR_GREEN:
                if (
                    sample.lu_doering_ratio is None
                    or sample.outside_initial_shell_enstrophy_fraction is None
                ):
                    raise ValueError("Taylor-Green samples require viscous and shell diagnostics")
            elif (
                sample.lu_doering_ratio is not None
                or sample.outside_initial_shell_enstrophy_fraction is not None
            ):
                raise ValueError("inviscid samples must omit viscous and Taylor-Green diagnostics")

        expected_balance_indices = tuple(range(2, terminal_index + 1, 2))
        if self.config.run_kind is G1RunKind.INVISCID_ORACLE:
            if self.balances is not None:
                raise ValueError("inviscid G1 run must not carry viscous balance prefixes")
        elif expected_balance_indices:
            if self.balances is None or self.balances.run_id != self.config.run_id:
                raise ValueError("Taylor-Green run requires its matching balance ledger")
            actual_balance_indices = tuple(prefix.step_index for prefix in self.balances.prefixes)
            if actual_balance_indices != expected_balance_indices:
                raise ValueError("Taylor-Green balance schedule must cover every even prefix")
            for prefix in self.balances.prefixes:
                if prefix.physical_time != self.samples[prefix.step_index].physical_time:
                    raise ValueError("G1 balance prefix time must align with its sample")
        elif self.balances is not None:
            raise ValueError("Taylor-Green run before step two has no Simpson balance prefix")

        if self.artifact_paths != tuple(sorted(set(self.artifact_paths))):
            raise ValueError("G1 run artifact paths must be unique and sorted")
        artifact_paths = tuple(PurePosixPath(path) for path in self.artifact_paths)
        expected_names = {
            f"{self.config.run_id}-retained-states.json",
            f"{self.config.run_id}-retained-states.npz",
        }
        if (
            len(artifact_paths) != 2
            or {path.name for path in artifact_paths} != expected_names
            or len({path.parent for path in artifact_paths}) != 1
            or artifact_paths[0].parent.name != self.config.run_id
        ):
            raise ValueError("G1 run ledger requires its exact archive and metadata artifacts")
        return self


class G1ArtifactDigest(_StrictFrozenModel):
    path: ArtifactPath
    sha256: Sha256Digest


class G1StateArchiveMetadata(_StrictFrozenModel):
    schema_version: Literal["g1-retained-state-archive-v2"]
    run_id: RunId
    artifact_path: ArtifactPath
    archive_format: Literal["npz-stored-deterministic"]
    grid_size: GridSize
    saved_prefix_stride: SavedPrefixStride
    last_saved_step_index: StepIndex
    saved_state_count: PositiveInteger
    retained_mode_count: PositiveInteger
    dtype: Literal["complex128-little-endian"]
    layout: Literal["saved_state,velocity_component,strict_mask_flat_c_order"]
    retained_modes_member: Literal["retained_modes"]
    saved_step_indices_member: Literal["saved_step_indices"]
    state_member_prefix: Literal["state_"]
    diagnostic_replay_contract: Literal["physical-scale-relative-v1"]
    diagnostic_replay_relative_tolerance: RelativeTolerance
    invariant_replay_epsilon_factor: GateThreshold
    maximum_stage_cfl_replay_status: Literal["recorded_not_recomputed"]

    @model_validator(mode="after")
    def saved_state_count_matches_stride(self) -> Self:
        if self.last_saved_step_index % self.saved_prefix_stride:
            raise ValueError("state archive must end at a durable saved prefix")
        expected_count = self.last_saved_step_index // self.saved_prefix_stride + 1
        if self.saved_state_count != expected_count:
            raise ValueError("state archive saved count drifted")
        if self.diagnostic_replay_relative_tolerance != G1_ARCHIVE_REPLAY_RELATIVE_TOLERANCE:
            raise ValueError("state archive replay tolerance drifted")
        if self.invariant_replay_epsilon_factor != G1_ARCHIVE_INVARIANT_REPLAY_EPSILON_FACTOR:
            raise ValueError("state archive invariant replay factor drifted")
        return self


class G1Provenance(_StrictFrozenModel):
    checkpoint_run_id: Literal["g1-taylor-green-calibration"]
    checkpoint_artifact_directory: ArtifactPath
    timestamp: AwareTimestamp
    git_revision: GitRevision
    branch_or_detached: NonblankText
    tags: tuple[NonblankText, ...]
    dirty_paths: tuple[ArtifactPath, ...]
    python_version: SoftwareVersion
    numpy_version: SoftwareVersion
    pydantic_version: SoftwareVersion
    project_version: SoftwareVersion
    requested_worker_count: WorkerCount
    worker_count: WorkerCount
    commands: tuple[NonblankText, ...]
    artifacts: tuple[G1ArtifactDigest, ...]

    @model_validator(mode="after")
    def collections_are_complete_unique_and_canonical(self) -> Self:
        if self.tags != tuple(sorted(set(self.tags))):
            raise ValueError("G1 provenance tags must be unique and sorted")
        if self.dirty_paths != tuple(sorted(set(self.dirty_paths))):
            raise ValueError("G1 provenance dirty paths must be unique and sorted")
        if not self.commands:
            raise ValueError("G1 provenance requires at least one replay command")
        if not self.artifacts:
            raise ValueError("G1 provenance requires at least one artifact digest")
        artifact_paths = tuple(artifact.path for artifact in self.artifacts)
        if artifact_paths != tuple(sorted(set(artifact_paths))):
            raise ValueError("G1 provenance artifacts must have unique sorted paths")
        required_paths = {
            *self.dirty_paths,
            f"{self.checkpoint_artifact_directory}/g1-taylor-green-calibration-config.json",
            f"{self.checkpoint_artifact_directory}/g1-taylor-green-calibration-ledger.md",
        }
        if not required_paths <= set(artifact_paths):
            raise ValueError("G1 provenance omitted a dirty, config, or ledger artifact")
        if self.worker_count != min(self.requested_worker_count, 7):
            raise ValueError("G1 effective worker count drifted from requested concurrency")
        expected_command = (
            "OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 "
            "NUMEXPR_NUM_THREADS=1 uv run python -m "
            "ns_persistence.experiments.g1_taylor_green_calibration "
            f"--output-directory {self.checkpoint_artifact_directory} "
            f"--workers {self.requested_worker_count}"
        )
        if self.commands != (expected_command,):
            raise ValueError("G1 replay command drifted from recorded invocation")
        return self


class G1ComparisonRow(_StrictFrozenModel):
    run_id: RunId
    rung: Literal["G1"]
    run_kind: G1RunKind
    final_time: FinalTime
    viscosity: NonnegativeViscosity
    grid_size: GridSize
    time_step: TimeStep
    dealias_convention: Literal[DealiasConvention.STRICT_COMPONENTWISE_ONE_THIRD]
    execution_completed: ExecutionCompletedFlag
    maximum_stage_cfl: CflNumber
    maximum_divergence_relative_error: InvariantError
    maximum_derivative_identity_relative_error: InvariantError
    maximum_kinetic_budget_residual: BudgetResidual | None
    maximum_enstrophy_budget_residual: BudgetResidual | None
    maximum_lu_doering_ratio: LuDoeringRatio | None
    wall_time_seconds: WallTimeSeconds
    status: RunStatus

    @classmethod
    def from_run_ledger(cls, run: G1RunLedger) -> Self:
        initial_enstrophy = run.samples[0].enstrophy
        derivative_floor = G1_DIMENSIONAL_FLOOR_FRACTION * initial_enstrophy / run.config.final_time
        derivative_errors = tuple(
            abs(sample.enstrophy_derivative_fourier - sample.enstrophy_derivative_direct)
            / max(
                abs(sample.enstrophy_derivative_fourier),
                abs(sample.vortex_stretching),
                run.config.viscosity * sample.palinstrophy,
                derivative_floor,
            )
            for sample in run.samples
        )
        if run.balances is None:
            maximum_kinetic_budget = None
            maximum_enstrophy_budget = None
        else:
            maximum_kinetic_budget = max(
                prefix.kinetic_energy_residual for prefix in run.balances.prefixes
            )
            maximum_enstrophy_budget = max(
                prefix.enstrophy_residual for prefix in run.balances.prefixes
            )
        maximum_lu_doering = (
            max(
                sample.lu_doering_ratio
                for sample in run.samples
                if sample.lu_doering_ratio is not None
            )
            if run.config.run_kind is G1RunKind.TAYLOR_GREEN
            else None
        )
        scientific_passed = (
            run.execution_completed
            and max(sample.maximum_stage_cfl for sample in run.samples) <= G1_CFL_CEILING
            and max(sample.divergence_relative_error for sample in run.samples)
            <= G1_DIVERGENCE_TOLERANCE
            and max(derivative_errors) <= G1_DERIVATIVE_IDENTITY_TOLERANCE
        )
        if run.config.run_kind is G1RunKind.TAYLOR_GREEN:
            if maximum_kinetic_budget is None or maximum_enstrophy_budget is None:
                scientific_passed = False
            else:
                assert maximum_lu_doering is not None
                scientific_passed = (
                    scientific_passed
                    and maximum_kinetic_budget < G1_BUDGET_LIMIT
                    and maximum_enstrophy_budget < G1_BUDGET_LIMIT
                    and maximum_lu_doering <= G1_LU_DOERING_CEILING
                )
        return cls(
            run_id=run.config.run_id,
            rung="G1",
            run_kind=run.config.run_kind,
            final_time=run.config.final_time,
            viscosity=run.config.viscosity,
            grid_size=run.config.grid_size,
            time_step=run.config.time_step,
            dealias_convention=DealiasConvention.STRICT_COMPONENTWISE_ONE_THIRD,
            execution_completed=run.execution_completed,
            maximum_stage_cfl=max(sample.maximum_stage_cfl for sample in run.samples),
            maximum_divergence_relative_error=max(
                sample.divergence_relative_error for sample in run.samples
            ),
            maximum_derivative_identity_relative_error=max(derivative_errors),
            maximum_kinetic_budget_residual=maximum_kinetic_budget,
            maximum_enstrophy_budget_residual=maximum_enstrophy_budget,
            maximum_lu_doering_ratio=maximum_lu_doering,
            wall_time_seconds=run.wall_time_seconds,
            status=RunStatus.PASSED if scientific_passed else RunStatus.FAILED,
        )

    @model_validator(mode="after")
    def conditional_fields_and_status_are_reconstructed(self) -> Self:
        if self.run_kind is G1RunKind.TAYLOR_GREEN:
            if self.maximum_lu_doering_ratio is None:
                raise ValueError("Taylor-Green comparison requires budget and bound maxima")
            budgets_present = (
                self.maximum_kinetic_budget_residual is not None
                and self.maximum_enstrophy_budget_residual is not None
            )
            if self.execution_completed and not budgets_present:
                raise ValueError("completed Taylor-Green comparison requires budget maxima")
            scientific_passed = False
            if budgets_present:
                assert self.maximum_kinetic_budget_residual is not None
                assert self.maximum_enstrophy_budget_residual is not None
                scientific_passed = (
                    self.maximum_kinetic_budget_residual < G1_BUDGET_LIMIT
                    and self.maximum_enstrophy_budget_residual < G1_BUDGET_LIMIT
                    and self.maximum_lu_doering_ratio <= G1_LU_DOERING_CEILING
                )
        else:
            if (
                self.maximum_kinetic_budget_residual is not None
                or self.maximum_enstrophy_budget_residual is not None
                or self.maximum_lu_doering_ratio is not None
            ):
                raise ValueError("inviscid comparison must omit viscous-only maxima")
            scientific_passed = True
        scientific_passed = (
            self.execution_completed
            and scientific_passed
            and self.maximum_stage_cfl <= G1_CFL_CEILING
            and self.maximum_divergence_relative_error <= G1_DIVERGENCE_TOLERANCE
            and self.maximum_derivative_identity_relative_error <= G1_DERIVATIVE_IDENTITY_TOLERANCE
        )
        expected_status = RunStatus.PASSED if scientific_passed else RunStatus.FAILED
        if self.status is not expected_status:
            raise ValueError("G1 comparison status drifted from recorded maxima")
        return self


class G1GateVerdict(_StrictFrozenModel):
    taylor_green_parseval: GatePassedFlag
    taylor_green_initial_enstrophy: GatePassedFlag
    taylor_green_initial_helicity: GatePassedFlag
    strict_alias_sentinel: GatePassedFlag
    finite_states: GatePassedFlag
    cfl: GatePassedFlag
    projected_divergence: GatePassedFlag
    kinetic_energy_budget: GatePassedFlag
    enstrophy_budget: GatePassedFlag
    kinetic_derivative_identity: GatePassedFlag
    enstrophy_derivative_identity: GatePassedFlag
    lu_doering_tripwire: GatePassedFlag
    temporal_kinetic_energy: GatePassedFlag
    temporal_enstrophy: GatePassedFlag
    spatial_kinetic_energy: GatePassedFlag
    spatial_enstrophy: GatePassedFlag
    interior_enstrophy_peak: GatePassedFlag
    enstrophy_peak_growth: GatePassedFlag
    enstrophy_derivative_sign_change: GatePassedFlag
    off_initial_shell_transfer: GatePassedFlag
    inviscid_nonzero_helicity: GatePassedFlag
    inviscid_energy_conservation: GatePassedFlag
    inviscid_helicity_conservation: GatePassedFlag
    numerical_gate_margins: GatePassedFlag
    artifact_record_complete: GatePassedFlag
    passed: GatePassedFlag

    @model_validator(mode="after")
    def overall_verdict_is_exact_conjunction(self) -> Self:
        component_values = tuple(value for name, value in self if name != "passed")
        if self.passed is not all(component_values):
            raise ValueError("G1 passed verdict must equal the conjunction of every gate")
        return self


class G1Scope(_StrictFrozenModel):
    claim: Literal["internally calibrated periodic solver"]
    evidence_level: Literal["E2"]
    clay_door: Literal["none"]
    classification: Literal["calibration"]
    equation: Literal["unmodified incompressible Navier-Stokes"]
    domain: Literal["periodic cube [0,2pi)^3"]
    dimension: Literal[3]
    force: Literal["zero"]
    continuum_convergence_proved: Literal[False]
    singularity_proved: Literal[False]
    clay_problem_solved: Literal[False]


class G1TerminalDifferenceEvidence(_StrictFrozenModel):
    comparison_kind: Literal["terminal_difference"]
    initial_scale: GateThreshold
    coarse_terminal_value: DiagnosticValue
    medium_terminal_value: DiagnosticValue
    fine_terminal_value: DiagnosticValue
    coarse_medium_difference: RefinementDifference
    medium_fine_difference: RefinementDifference
    absolute_convergence_ceiling: GateThreshold
    observed_order: ObservedOrder | None
    fine_relative_difference: RefinementDifference
    passed: GatePassedFlag

    @classmethod
    def from_values(
        cls,
        initial_scale: GateThreshold,
        coarse_terminal_value: DiagnosticValue,
        medium_terminal_value: DiagnosticValue,
        fine_terminal_value: DiagnosticValue,
    ) -> Self:
        first_difference = abs(coarse_terminal_value - medium_terminal_value)
        second_difference = abs(medium_terminal_value - fine_terminal_value)
        absolute_ceiling = G1_TEMPORAL_ABSOLUTE_FACTOR * max(
            abs(fine_terminal_value),
            initial_scale,
        )
        fine_relative = second_difference / max(
            abs(fine_terminal_value),
            G1_DENOMINATOR_FLOOR,
        )
        first_below = first_difference <= absolute_ceiling
        second_below = second_difference <= absolute_ceiling
        observed_order = None
        if first_below and second_below:
            passed = True
        elif first_below or second_below:
            passed = False
        else:
            observed_order = log2(first_difference / second_difference)
            passed = (
                observed_order >= G1_TEMPORAL_ORDER_MINIMUM
                and fine_relative <= G1_TEMPORAL_FINE_RELATIVE_TOLERANCE
            )
        return cls(
            comparison_kind="terminal_difference",
            initial_scale=initial_scale,
            coarse_terminal_value=coarse_terminal_value,
            medium_terminal_value=medium_terminal_value,
            fine_terminal_value=fine_terminal_value,
            coarse_medium_difference=first_difference,
            medium_fine_difference=second_difference,
            absolute_convergence_ceiling=absolute_ceiling,
            observed_order=observed_order,
            fine_relative_difference=fine_relative,
            passed=passed,
        )

    @model_validator(mode="after")
    def terminal_difference_rule_is_reconstructed(self) -> Self:
        first_difference = abs(self.coarse_terminal_value - self.medium_terminal_value)
        second_difference = abs(self.medium_terminal_value - self.fine_terminal_value)
        absolute_ceiling = G1_TEMPORAL_ABSOLUTE_FACTOR * max(
            abs(self.fine_terminal_value),
            self.initial_scale,
        )
        fine_relative = second_difference / max(
            abs(self.fine_terminal_value),
            G1_DENOMINATOR_FLOOR,
        )
        reconstructed = (
            self.coarse_medium_difference,
            self.medium_fine_difference,
            self.absolute_convergence_ceiling,
            self.fine_relative_difference,
        )
        expected = (
            first_difference,
            second_difference,
            absolute_ceiling,
            fine_relative,
        )
        if any(
            not isclose(actual, target, rel_tol=1.0e-14, abs_tol=0.0)
            for actual, target in zip(reconstructed, expected, strict=True)
        ):
            raise ValueError("G1 terminal-difference arithmetic drifted")

        first_below = first_difference <= absolute_ceiling
        second_below = second_difference <= absolute_ceiling
        if first_below and second_below:
            expected_order = None
            expected_passed = True
        elif first_below or second_below:
            expected_order = None
            expected_passed = False
        else:
            expected_order = log2(first_difference / second_difference)
            expected_passed = (
                expected_order >= G1_TEMPORAL_ORDER_MINIMUM
                and fine_relative <= G1_TEMPORAL_FINE_RELATIVE_TOLERANCE
            )
        if expected_order is None:
            if self.observed_order is not None:
                raise ValueError("absolute or mixed temporal case must omit observed order")
        elif self.observed_order is None or not isclose(
            self.observed_order,
            expected_order,
            rel_tol=1.0e-14,
            abs_tol=0.0,
        ):
            raise ValueError("G1 terminal observed order drifted")
        if self.passed is not expected_passed:
            raise ValueError("G1 terminal-difference pass flag drifted")
        return self


class G1InvariantDefectEvidence(_StrictFrozenModel):
    comparison_kind: Literal["invariant_defect"]
    initial_value: DiagnosticValue
    invariant_scale: GateThreshold
    coarse_terminal_value: DiagnosticValue
    medium_terminal_value: DiagnosticValue
    fine_terminal_value: DiagnosticValue
    coarse_defect: RefinementDifference
    medium_defect: RefinementDifference
    fine_defect: RefinementDifference
    roundoff_floor: GateThreshold
    coarse_observed_order: ObservedOrder | None
    fine_observed_order: ObservedOrder | None
    passed: GatePassedFlag

    @classmethod
    def from_values(
        cls,
        initial_value: DiagnosticValue,
        invariant_scale: GateThreshold,
        coarse_terminal_value: DiagnosticValue,
        medium_terminal_value: DiagnosticValue,
        fine_terminal_value: DiagnosticValue,
    ) -> Self:
        defects = (
            abs(coarse_terminal_value - initial_value),
            abs(medium_terminal_value - initial_value),
            abs(fine_terminal_value - initial_value),
        )
        roundoff_floor = G1_INVARIANT_FLOOR_EPSILON_FACTOR * float_info.epsilon * invariant_scale
        below_floor = tuple(defect <= roundoff_floor for defect in defects)
        coarse_order = None
        fine_order = None
        if all(below_floor):
            passed = True
        elif any(below_floor):
            passed = False
        else:
            coarse_order = log2(defects[0] / defects[1])
            fine_order = log2(defects[1] / defects[2])
            passed = min(coarse_order, fine_order) >= G1_TEMPORAL_ORDER_MINIMUM
        return cls(
            comparison_kind="invariant_defect",
            initial_value=initial_value,
            invariant_scale=invariant_scale,
            coarse_terminal_value=coarse_terminal_value,
            medium_terminal_value=medium_terminal_value,
            fine_terminal_value=fine_terminal_value,
            coarse_defect=defects[0],
            medium_defect=defects[1],
            fine_defect=defects[2],
            roundoff_floor=roundoff_floor,
            coarse_observed_order=coarse_order,
            fine_observed_order=fine_order,
            passed=passed,
        )

    @model_validator(mode="after")
    def invariant_order_or_floor_rule_is_reconstructed(self) -> Self:
        defects = (
            abs(self.coarse_terminal_value - self.initial_value),
            abs(self.medium_terminal_value - self.initial_value),
            abs(self.fine_terminal_value - self.initial_value),
        )
        if any(
            not isclose(actual, target, rel_tol=1.0e-14, abs_tol=0.0)
            for actual, target in zip(
                (self.coarse_defect, self.medium_defect, self.fine_defect),
                defects,
                strict=True,
            )
        ):
            raise ValueError("G1 invariant defect arithmetic drifted")
        expected_floor = (
            G1_INVARIANT_FLOOR_EPSILON_FACTOR * float_info.epsilon * self.invariant_scale
        )
        if not isclose(self.roundoff_floor, expected_floor, rel_tol=1.0e-14, abs_tol=0.0):
            raise ValueError("G1 invariant roundoff floor drifted")

        below_floor = tuple(defect <= expected_floor for defect in defects)
        if all(below_floor):
            expected_orders: tuple[float | None, float | None] = (None, None)
            expected_passed = True
        elif any(below_floor):
            expected_orders = (None, None)
            expected_passed = False
        else:
            expected_orders = (
                log2(defects[0] / defects[1]),
                log2(defects[1] / defects[2]),
            )
            expected_passed = min(expected_orders) >= G1_TEMPORAL_ORDER_MINIMUM
        actual_orders = (self.coarse_observed_order, self.fine_observed_order)
        for actual, expected_order in zip(actual_orders, expected_orders, strict=True):
            if expected_order is None:
                if actual is not None:
                    raise ValueError("floor or mixed invariant case must omit observed orders")
            elif actual is None or not isclose(
                actual,
                expected_order,
                rel_tol=1.0e-14,
                abs_tol=0.0,
            ):
                raise ValueError("G1 invariant observed order drifted")
        if self.passed is not expected_passed:
            raise ValueError("G1 invariant pass flag drifted")
        return self


G1TemporalRefinementEvidence = Annotated[
    G1TerminalDifferenceEvidence | G1InvariantDefectEvidence,
    Field(discriminator="comparison_kind"),
]


class G1TemporalRefinementRow(_StrictFrozenModel):
    refinement_kind: Literal[G1RefinementKind.TEMPORAL]
    quantity: G1Quantity
    coarse_run_id: RunId
    medium_run_id: RunId
    fine_run_id: RunId
    evidence: G1TemporalRefinementEvidence

    @model_validator(mode="after")
    def quantity_matches_temporal_evidence(self) -> Self:
        if isinstance(self.evidence, G1TerminalDifferenceEvidence):
            if self.quantity not in {G1Quantity.KINETIC_ENERGY, G1Quantity.ENSTROPHY}:
                raise ValueError("terminal temporal evidence is restricted to K and E")
        elif self.quantity not in {G1Quantity.KINETIC_ENERGY, G1Quantity.HELICITY}:
            raise ValueError("inviscid defect evidence is restricted to K and H")
        return self


class G1SpatialRefinementRow(_StrictFrozenModel):
    refinement_kind: Literal[G1RefinementKind.SPATIAL]
    quantity: G1Quantity
    reference_run_id: RunId
    comparison_run_id: RunId
    maximum_relative_curve_difference: RefinementDifference
    witness_step_index: StepIndex
    witness_physical_time: PhysicalTime
    relative_tolerance: GateThreshold
    passed: GatePassedFlag

    @model_validator(mode="after")
    def spatial_pass_rule_is_reconstructed(self) -> Self:
        if self.quantity not in {G1Quantity.KINETIC_ENERGY, G1Quantity.ENSTROPHY}:
            raise ValueError("spatial refinement is restricted to K and E")
        if self.relative_tolerance != G1_SPATIAL_CURVE_TOLERANCE:
            raise ValueError("G1 spatial refinement tolerance drifted")
        if self.passed is not (self.maximum_relative_curve_difference <= self.relative_tolerance):
            raise ValueError("G1 spatial refinement pass flag drifted")
        return self


G1RefinementRow = Annotated[
    G1TemporalRefinementRow | G1SpatialRefinementRow,
    Field(discriminator="refinement_kind"),
]


class G1CalibrationPayload(_StrictFrozenModel):
    scope: G1Scope
    config: G1CalibrationConfig
    fixtures: G1FixtureEvidence
    runs: tuple[G1RunLedger, ...]
    refinements: tuple[G1RefinementRow, ...]
    comparisons: tuple[G1ComparisonRow, ...]
    verdict: G1GateVerdict
    provenance: G1Provenance

    @staticmethod
    def _sample_quantity(
        sample: G1DiagnosticSample,
        quantity: G1Quantity,
    ) -> DiagnosticValue:
        if quantity is G1Quantity.KINETIC_ENERGY:
            return sample.kinetic_energy
        if quantity is G1Quantity.ENSTROPHY:
            return sample.enstrophy
        return sample.helicity

    @staticmethod
    def _simpson_integral(
        values: tuple[DiagnosticValue, ...],
        time_step: TimeStep,
    ) -> DiagnosticValue:
        final_index = len(values) - 1
        odd_sum = fsum(values[index] for index in range(1, final_index, 2))
        even_sum = fsum(values[index] for index in range(2, final_index, 2))
        return (time_step / 3.0) * (
            values[0] + values[final_index] + 4.0 * odd_sum + 2.0 * even_sum
        )

    @staticmethod
    def _derivative_identity_error(
        run: G1RunLedger,
        sample: G1DiagnosticSample,
    ) -> InvariantError:
        initial_enstrophy = run.samples[0].enstrophy
        derivative_floor = G1_DIMENSIONAL_FLOOR_FRACTION * initial_enstrophy / run.config.final_time
        denominator = max(
            abs(sample.enstrophy_derivative_fourier),
            abs(sample.vortex_stretching),
            run.config.viscosity * sample.palinstrophy,
            derivative_floor,
        )
        return (
            abs(sample.enstrophy_derivative_fourier - sample.enstrophy_derivative_direct)
            / denominator
        )

    @staticmethod
    def _threshold_margin_is_clear(
        value: DiagnosticValue,
        threshold: DiagnosticValue,
        physical_scale: DiagnosticValue,
        relative_uncertainty: DiagnosticValue,
    ) -> GatePassedFlag:
        uncertainty = relative_uncertainty * max(
            abs(value),
            abs(threshold),
            physical_scale,
        )
        return abs(value - threshold) > uncertainty

    @classmethod
    def _numerical_gate_margins_are_clear(
        cls,
        config: G1CalibrationConfig,
        fixtures: G1FixtureEvidence,
        runs: tuple[G1RunLedger, ...],
        refinements: tuple[G1RefinementRow, ...],
    ) -> GatePassedFlag:
        tolerance = G1_ARCHIVE_REPLAY_RELATIVE_TOLERANCE
        checks = [
            cls._threshold_margin_is_clear(
                fixtures.taylor_green_kinetic_energy_relative_error,
                config.parseval_relative_tolerance,
                1.0,
                tolerance,
            ),
            cls._threshold_margin_is_clear(
                fixtures.taylor_green_enstrophy_relative_error,
                config.parseval_relative_tolerance,
                1.0,
                tolerance,
            ),
            cls._threshold_margin_is_clear(
                fixtures.taylor_green_helicity_absolute_error,
                config.parseval_relative_tolerance,
                1.0,
                tolerance,
            ),
            cls._threshold_margin_is_clear(
                fixtures.kinetic_derivative_fixture_relative_error,
                config.derivative_identity_relative_tolerance,
                1.0,
                tolerance,
            ),
            cls._threshold_margin_is_clear(
                fixtures.enstrophy_derivative_fixture_relative_error,
                config.derivative_identity_relative_tolerance,
                1.0,
                tolerance,
            ),
        ]
        for run in runs:
            derivative_scale = run.samples[0].enstrophy / run.config.final_time
            for sample in run.samples:
                checks.extend(
                    (
                        cls._threshold_margin_is_clear(
                            sample.maximum_stage_cfl,
                            config.cfl_ceiling,
                            config.cfl_ceiling,
                            tolerance,
                        ),
                        cls._threshold_margin_is_clear(
                            sample.divergence_relative_error,
                            config.divergence_relative_tolerance,
                            config.divergence_relative_tolerance,
                            tolerance,
                        ),
                        cls._threshold_margin_is_clear(
                            cls._derivative_identity_error(run, sample),
                            config.derivative_identity_relative_tolerance,
                            1.0,
                            tolerance,
                        ),
                    )
                )
                if sample.lu_doering_ratio is not None:
                    checks.append(
                        cls._threshold_margin_is_clear(
                            sample.lu_doering_ratio,
                            config.lu_doering_ratio_ceiling,
                            config.lu_doering_ratio_ceiling,
                            tolerance,
                        )
                    )
            if run.balances is not None:
                for prefix in run.balances.prefixes:
                    checks.extend(
                        (
                            cls._threshold_margin_is_clear(
                                prefix.kinetic_energy_residual,
                                config.kinetic_budget_residual_limit,
                                1.0,
                                (run.config.step_count + 1) * tolerance,
                            ),
                            cls._threshold_margin_is_clear(
                                prefix.enstrophy_residual,
                                config.enstrophy_budget_residual_limit,
                                1.0,
                                (run.config.step_count + 1) * tolerance,
                            ),
                        )
                    )
            for sample in run.samples:
                checks.extend(
                    (
                        cls._threshold_margin_is_clear(
                            sample.enstrophy_derivative_fourier,
                            config.nonlinear_derivative_margin_fraction * derivative_scale,
                            derivative_scale,
                            tolerance,
                        ),
                        cls._threshold_margin_is_clear(
                            sample.enstrophy_derivative_fourier,
                            -config.nonlinear_derivative_margin_fraction * derivative_scale,
                            derivative_scale,
                            tolerance,
                        ),
                    )
                )

        for row in refinements:
            if isinstance(row, G1SpatialRefinementRow):
                checks.append(
                    cls._threshold_margin_is_clear(
                        row.maximum_relative_curve_difference,
                        row.relative_tolerance,
                        1.0,
                        2.0 * tolerance,
                    )
                )
            elif isinstance(row.evidence, G1TerminalDifferenceEvidence):
                terminal_evidence = row.evidence
                terminal_scale = max(
                    abs(terminal_evidence.fine_terminal_value),
                    terminal_evidence.initial_scale,
                )
                checks.extend(
                    cls._threshold_margin_is_clear(
                        difference,
                        terminal_evidence.absolute_convergence_ceiling,
                        terminal_scale,
                        2.0 * tolerance,
                    )
                    for difference in (
                        terminal_evidence.coarse_medium_difference,
                        terminal_evidence.medium_fine_difference,
                    )
                )
                if terminal_evidence.observed_order is not None:
                    difference_uncertainty = 2.0 * tolerance * terminal_scale
                    first_lower = max(
                        terminal_evidence.coarse_medium_difference - difference_uncertainty,
                        G1_DENOMINATOR_FLOOR,
                    )
                    first_upper = (
                        terminal_evidence.coarse_medium_difference + difference_uncertainty
                    )
                    second_lower = max(
                        terminal_evidence.medium_fine_difference - difference_uncertainty,
                        G1_DENOMINATOR_FLOOR,
                    )
                    second_upper = terminal_evidence.medium_fine_difference + difference_uncertainty
                    order_lower = log2(first_lower / second_upper)
                    order_upper = log2(first_upper / second_lower)
                    checks.extend(
                        (
                            (
                                order_lower > config.temporal_order_minimum
                                or order_upper < config.temporal_order_minimum
                            ),
                            cls._threshold_margin_is_clear(
                                terminal_evidence.fine_relative_difference,
                                config.temporal_fine_relative_tolerance,
                                1.0,
                                2.0 * tolerance,
                            ),
                        )
                    )
            else:
                invariant_evidence = row.evidence
                invariant_relative_uncertainty = (
                    config.inviscid_runs[0].archive_invariant_replay_epsilon_factor
                    * float_info.epsilon
                )
                endpoint_error_factor = invariant_relative_uncertainty / (
                    1.0 - invariant_relative_uncertainty
                )
                initial_uncertainty = endpoint_error_factor * invariant_evidence.invariant_scale
                terminal_values = (
                    invariant_evidence.coarse_terminal_value,
                    invariant_evidence.medium_terminal_value,
                    invariant_evidence.fine_terminal_value,
                )
                defect_uncertainties = tuple(
                    initial_uncertainty
                    + endpoint_error_factor
                    * max(abs(terminal_value), invariant_evidence.invariant_scale)
                    for terminal_value in terminal_values
                )
                floor_uncertainty = (
                    config.invariant_floor_epsilon_factor * float_info.epsilon * initial_uncertainty
                )
                defects = (
                    invariant_evidence.coarse_defect,
                    invariant_evidence.medium_defect,
                    invariant_evidence.fine_defect,
                )
                checks.extend(
                    abs(defect - invariant_evidence.roundoff_floor)
                    > defect_uncertainty + floor_uncertainty
                    for defect, defect_uncertainty in zip(
                        defects,
                        defect_uncertainties,
                        strict=True,
                    )
                )
                for pair_index, order in enumerate(
                    (
                        invariant_evidence.coarse_observed_order,
                        invariant_evidence.fine_observed_order,
                    )
                ):
                    if order is not None:
                        defect_pairs = (
                            (
                                invariant_evidence.coarse_defect,
                                defect_uncertainties[0],
                                invariant_evidence.medium_defect,
                                defect_uncertainties[1],
                            ),
                            (
                                invariant_evidence.medium_defect,
                                defect_uncertainties[1],
                                invariant_evidence.fine_defect,
                                defect_uncertainties[2],
                            ),
                        )
                        (
                            numerator,
                            numerator_uncertainty,
                            denominator,
                            denominator_uncertainty,
                        ) = defect_pairs[pair_index]
                        order_lower = log2(
                            max(
                                numerator - numerator_uncertainty,
                                G1_DENOMINATOR_FLOOR,
                            )
                            / (denominator + denominator_uncertainty)
                        )
                        order_upper = log2(
                            (numerator + numerator_uncertainty)
                            / max(
                                denominator - denominator_uncertainty,
                                G1_DENOMINATOR_FLOOR,
                            )
                        )
                        checks.append(
                            order_lower > config.temporal_order_minimum
                            or order_upper < config.temporal_order_minimum
                        )

        main_run = runs[0]
        main_samples = main_run.samples
        saved_indices = range(0, len(main_samples), main_run.config.saved_prefix_stride)
        ordered_peak_indices = sorted(
            saved_indices,
            key=lambda index: main_samples[index].enstrophy,
            reverse=True,
        )
        peak_sample = main_samples[ordered_peak_indices[0]]
        if len(ordered_peak_indices) > 1:
            second_peak = main_samples[ordered_peak_indices[1]]
            checks.append(
                cls._threshold_margin_is_clear(
                    peak_sample.enstrophy,
                    second_peak.enstrophy,
                    main_samples[0].enstrophy,
                    2.0 * tolerance,
                )
            )
        checks.append(
            cls._threshold_margin_is_clear(
                peak_sample.enstrophy / main_samples[0].enstrophy,
                config.nonlinear_peak_ratio_minimum,
                1.0,
                2.0 * tolerance,
            )
        )
        if peak_sample.outside_initial_shell_enstrophy_fraction is not None:
            checks.append(
                cls._threshold_margin_is_clear(
                    peak_sample.outside_initial_shell_enstrophy_fraction,
                    config.nonlinear_shell_fraction_minimum,
                    1.0,
                    tolerance,
                )
            )

        inviscid_initial = runs[4].samples[0]
        helicity_floor = (
            config.invariant_floor_epsilon_factor
            * float_info.epsilon
            * max(abs(inviscid_initial.helicity), config.denominator_floor)
        )
        checks.append(
            cls._threshold_margin_is_clear(
                abs(inviscid_initial.helicity),
                helicity_floor,
                abs(inviscid_initial.helicity),
                (
                    config.inviscid_runs[0].archive_invariant_replay_epsilon_factor
                    * float_info.epsilon
                ),
            )
        )
        return all(checks)

    @classmethod
    def _validate_balance_replay(cls, run: G1RunLedger) -> None:
        if run.balances is None:
            return
        initial = run.samples[0]
        for prefix in run.balances.prefixes:
            samples = run.samples[: prefix.step_index + 1]
            integrated_enstrophy = cls._simpson_integral(
                tuple(sample.enstrophy for sample in samples),
                run.config.time_step,
            )
            integrated_stretching = cls._simpson_integral(
                tuple(sample.vortex_stretching for sample in samples),
                run.config.time_step,
            )
            integrated_palinstrophy = cls._simpson_integral(
                tuple(sample.palinstrophy for sample in samples),
                run.config.time_step,
            )
            terminal = samples[-1]
            kinetic_change = terminal.kinetic_energy - initial.kinetic_energy
            kinetic_dissipation = 2.0 * run.config.viscosity * integrated_enstrophy
            kinetic_residual = abs(kinetic_change + kinetic_dissipation) / max(
                abs(kinetic_change),
                abs(kinetic_dissipation),
                G1_DIMENSIONAL_FLOOR_FRACTION * initial.kinetic_energy,
            )
            enstrophy_change = terminal.enstrophy - initial.enstrophy
            palinstrophy_dissipation = run.config.viscosity * integrated_palinstrophy
            enstrophy_residual = abs(
                enstrophy_change - integrated_stretching + palinstrophy_dissipation
            ) / max(
                abs(enstrophy_change),
                abs(integrated_stretching),
                abs(palinstrophy_dissipation),
                G1_DIMENSIONAL_FLOOR_FRACTION * initial.enstrophy,
            )
            reconstructed = (
                integrated_enstrophy,
                integrated_stretching,
                integrated_palinstrophy,
                kinetic_residual,
                enstrophy_residual,
            )
            recorded = (
                prefix.integrated_enstrophy,
                prefix.integrated_vortex_stretching,
                prefix.integrated_palinstrophy,
                prefix.kinetic_energy_residual,
                prefix.enstrophy_residual,
            )
            if any(
                not isclose(actual, expected, rel_tol=1.0e-14, abs_tol=0.0)
                for actual, expected in zip(recorded, reconstructed, strict=True)
            ):
                raise ValueError("G1 Simpson balance replay drifted")

    @classmethod
    def _expected_comparison(cls, run: G1RunLedger) -> G1ComparisonRow:
        maximum_stage_cfl = max(sample.maximum_stage_cfl for sample in run.samples)
        maximum_divergence = max(sample.divergence_relative_error for sample in run.samples)
        maximum_derivative_error = max(
            cls._derivative_identity_error(run, sample) for sample in run.samples
        )
        if run.balances is None:
            maximum_kinetic_budget = None
            maximum_enstrophy_budget = None
        else:
            maximum_kinetic_budget = max(
                prefix.kinetic_energy_residual for prefix in run.balances.prefixes
            )
            maximum_enstrophy_budget = max(
                prefix.enstrophy_residual for prefix in run.balances.prefixes
            )
        if run.config.run_kind is G1RunKind.TAYLOR_GREEN:
            maximum_lu_doering = max(
                sample.lu_doering_ratio
                for sample in run.samples
                if sample.lu_doering_ratio is not None
            )
        else:
            maximum_lu_doering = None
        scientific_passed = (
            run.execution_completed
            and maximum_stage_cfl <= G1_CFL_CEILING
            and maximum_divergence <= G1_DIVERGENCE_TOLERANCE
            and maximum_derivative_error <= G1_DERIVATIVE_IDENTITY_TOLERANCE
        )
        if run.config.run_kind is G1RunKind.TAYLOR_GREEN:
            assert maximum_lu_doering is not None
            if maximum_kinetic_budget is None or maximum_enstrophy_budget is None:
                scientific_passed = False
            else:
                scientific_passed = (
                    scientific_passed
                    and maximum_kinetic_budget < G1_BUDGET_LIMIT
                    and maximum_enstrophy_budget < G1_BUDGET_LIMIT
                    and maximum_lu_doering <= G1_LU_DOERING_CEILING
                )
        return G1ComparisonRow(
            run_id=run.config.run_id,
            rung="G1",
            run_kind=run.config.run_kind,
            final_time=run.config.final_time,
            viscosity=run.config.viscosity,
            grid_size=run.config.grid_size,
            time_step=run.config.time_step,
            dealias_convention=DealiasConvention.STRICT_COMPONENTWISE_ONE_THIRD,
            execution_completed=run.execution_completed,
            maximum_stage_cfl=maximum_stage_cfl,
            maximum_divergence_relative_error=maximum_divergence,
            maximum_derivative_identity_relative_error=maximum_derivative_error,
            maximum_kinetic_budget_residual=maximum_kinetic_budget,
            maximum_enstrophy_budget_residual=maximum_enstrophy_budget,
            maximum_lu_doering_ratio=maximum_lu_doering,
            wall_time_seconds=run.wall_time_seconds,
            status=RunStatus.PASSED if scientific_passed else RunStatus.FAILED,
        )

    @model_validator(mode="after")
    def scientific_payload_is_recomputed(self) -> Self:
        configured_runs = (*self.config.taylor_green_runs, *self.config.inviscid_runs)
        if tuple(run.config for run in self.runs) != configured_runs:
            raise ValueError("G1 run ledgers must exactly match configured order")
        if tuple(comparison.run_id for comparison in self.comparisons) != tuple(
            run.config.run_id for run in self.runs
        ):
            raise ValueError("G1 comparisons must exactly match run order")
        for run, comparison in zip(self.runs, self.comparisons, strict=True):
            self._validate_balance_replay(run)
            if comparison != self._expected_comparison(run):
                raise ValueError("G1 comparison row drifted from run evidence")

        provenance_digests = {
            artifact.path: artifact.sha256 for artifact in self.provenance.artifacts
        }
        recorded_run_digests = {
            path: (
                run.archive_sha256 if PurePosixPath(path).suffix == ".npz" else run.metadata_sha256
            )
            for run in self.runs
            for path in run.artifact_paths
        }
        artifact_record_complete = (
            bool(recorded_run_digests)
            and all(run.artifact_paths for run in self.runs)
            and all(
                provenance_digests.get(path) == digest
                for path, digest in recorded_run_digests.items()
            )
        )

        canonical_refinement_keys = (
            (G1RefinementKind.TEMPORAL, G1Quantity.KINETIC_ENERGY, "terminal_difference"),
            (G1RefinementKind.TEMPORAL, G1Quantity.ENSTROPHY, "terminal_difference"),
            (G1RefinementKind.TEMPORAL, G1Quantity.KINETIC_ENERGY, "invariant_defect"),
            (G1RefinementKind.TEMPORAL, G1Quantity.HELICITY, "invariant_defect"),
            (G1RefinementKind.SPATIAL, G1Quantity.KINETIC_ENERGY, "spatial"),
            (G1RefinementKind.SPATIAL, G1Quantity.ENSTROPHY, "spatial"),
        )
        refinement_keys = []
        refinement_flags: dict[tuple[G1RefinementKind, G1Quantity, str], bool] = {}
        run_by_id = {run.config.run_id: run for run in self.runs}
        for row in self.refinements:
            key: tuple[G1RefinementKind, G1Quantity, str]
            if isinstance(row, G1TemporalRefinementRow):
                key = (row.refinement_kind, row.quantity, row.evidence.comparison_kind)
                coarse = run_by_id[row.coarse_run_id]
                medium = run_by_id[row.medium_run_id]
                fine = run_by_id[row.fine_run_id]
                expected_triplet = (
                    ("g1-tg-n64-h", "g1-tg-n64-h2", "g1-tg-n64-h4")
                    if isinstance(row.evidence, G1TerminalDifferenceEvidence)
                    else ("g1-inviscid-h", "g1-inviscid-h2", "g1-inviscid-h4")
                )
                if (row.coarse_run_id, row.medium_run_id, row.fine_run_id) != expected_triplet:
                    raise ValueError("G1 temporal refinement run triplet drifted")
                values = tuple(
                    self._sample_quantity(run.samples[-1], row.quantity)
                    for run in (coarse, medium, fine)
                )
                if isinstance(row.evidence, G1TerminalDifferenceEvidence):
                    initial_values = tuple(
                        self._sample_quantity(run.samples[0], row.quantity)
                        for run in (coarse, medium, fine)
                    )
                    if (
                        initial_values != (initial_values[0],) * 3
                        or row.evidence.initial_scale != initial_values[0]
                    ):
                        raise ValueError("G1 terminal refinement initial scale drifted")
                    if values != (
                        row.evidence.coarse_terminal_value,
                        row.evidence.medium_terminal_value,
                        row.evidence.fine_terminal_value,
                    ):
                        raise ValueError("G1 terminal refinement values drifted")
                else:
                    initial_values = tuple(
                        self._sample_quantity(run.samples[0], row.quantity)
                        for run in (coarse, medium, fine)
                    )
                    initial_value = initial_values[0]
                    if (
                        initial_values != (initial_value,) * 3
                        or row.evidence.initial_value != initial_value
                        or row.evidence.invariant_scale != abs(initial_value)
                    ):
                        raise ValueError("G1 invariant refinement invariant scale drifted")
                    if values != (
                        row.evidence.coarse_terminal_value,
                        row.evidence.medium_terminal_value,
                        row.evidence.fine_terminal_value,
                    ):
                        raise ValueError("G1 invariant refinement values drifted")
                refinement_flags[key] = row.evidence.passed
            else:
                key = (row.refinement_kind, row.quantity, "spatial")
                if (row.reference_run_id, row.comparison_run_id) != (
                    "g1-tg-n128-h",
                    "g1-tg-n64-h",
                ):
                    raise ValueError("G1 spatial refinement run pair drifted")
                reference = run_by_id[row.reference_run_id]
                comparison_run = run_by_id[row.comparison_run_id]
                relative_differences = tuple(
                    abs(
                        self._sample_quantity(reference_sample, row.quantity)
                        - self._sample_quantity(comparison_sample, row.quantity)
                    )
                    / max(
                        abs(self._sample_quantity(reference_sample, row.quantity)),
                        abs(self._sample_quantity(comparison_sample, row.quantity)),
                        G1_DIMENSIONAL_FLOOR_FRACTION
                        * self._sample_quantity(reference.samples[0], row.quantity),
                    )
                    for reference_sample, comparison_sample in zip(
                        reference.samples,
                        comparison_run.samples,
                        strict=True,
                    )
                )
                maximum_difference = max(relative_differences)
                witness_index = relative_differences.index(maximum_difference)
                if (
                    row.maximum_relative_curve_difference != maximum_difference
                    or row.witness_step_index != witness_index
                    or row.witness_physical_time != reference.samples[witness_index].physical_time
                ):
                    raise ValueError("G1 spatial refinement maximum or witness drifted")
                refinement_flags[key] = row.passed
            refinement_keys.append(key)
        if tuple(refinement_keys) != tuple(
            key for key in canonical_refinement_keys if key in refinement_keys
        ):
            raise ValueError("G1 refinement rows must be unique and canonically ordered")
        if (
            all(run.execution_completed for run in self.runs)
            and tuple(refinement_keys) != canonical_refinement_keys
        ):
            raise ValueError("completed G1 payload requires every refinement row")

        taylor_green_runs = self.runs[:4]
        main_run = taylor_green_runs[0]
        inviscid_coarse = self.runs[4]
        fixture = self.fixtures
        completed = all(run.execution_completed for run in self.runs)
        cfl = completed and all(
            sample.maximum_stage_cfl <= self.config.cfl_ceiling
            for run in self.runs
            for sample in run.samples
        )
        projected_divergence = completed and all(
            sample.divergence_relative_error <= self.config.divergence_relative_tolerance
            for run in self.runs
            for sample in run.samples
        )
        kinetic_budget = completed and all(
            run.balances is not None
            and all(
                prefix.kinetic_energy_residual < self.config.kinetic_budget_residual_limit
                for prefix in run.balances.prefixes
            )
            for run in taylor_green_runs
        )
        enstrophy_budget = completed and all(
            run.balances is not None
            and all(
                prefix.enstrophy_residual < self.config.enstrophy_budget_residual_limit
                for prefix in run.balances.prefixes
            )
            for run in taylor_green_runs
        )
        enstrophy_identity = completed and all(
            self._derivative_identity_error(run, sample)
            <= self.config.derivative_identity_relative_tolerance
            for run in self.runs
            for sample in run.samples
        )
        lu_doering = completed and all(
            sample.lu_doering_ratio is not None
            and sample.lu_doering_ratio <= self.config.lu_doering_ratio_ceiling
            for run in taylor_green_runs
            for sample in run.samples
        )

        main_samples = main_run.samples
        saved_indices = range(0, len(main_samples), main_run.config.saved_prefix_stride)
        peak_index = max(
            saved_indices,
            key=lambda index: main_samples[index].enstrophy,
        )
        peak_sample = main_samples[peak_index]
        peak_margin_steps = (
            self.config.nonlinear_peak_side_interval_count * main_run.config.saved_prefix_stride
        )
        derivative_margin = (
            self.config.nonlinear_derivative_margin_fraction
            * main_samples[0].enstrophy
            / main_run.config.final_time
        )
        interior_peak = main_run.execution_completed and 0 < peak_index < main_run.config.step_count
        sign_change = (
            interior_peak
            and any(
                sample.enstrophy_derivative_fourier >= derivative_margin
                for sample in main_samples[: max(peak_index - peak_margin_steps + 1, 0)]
            )
            and any(
                sample.enstrophy_derivative_fourier <= -derivative_margin
                for sample in main_samples[peak_index + peak_margin_steps :]
            )
        )
        off_shell = (
            peak_sample.outside_initial_shell_enstrophy_fraction is not None
            and peak_sample.outside_initial_shell_enstrophy_fraction
            >= self.config.nonlinear_shell_fraction_minimum
        )
        initial_inviscid_helicity = inviscid_coarse.samples[0].helicity
        helicity_floor = (
            self.config.invariant_floor_epsilon_factor
            * float_info.epsilon
            * max(abs(initial_inviscid_helicity), G1_DENOMINATOR_FLOOR)
        )
        taylor_green_parseval = (
            fixture.taylor_green_kinetic_energy_relative_error
            <= self.config.parseval_relative_tolerance
        )
        taylor_green_initial_enstrophy = (
            fixture.taylor_green_enstrophy_relative_error <= self.config.parseval_relative_tolerance
        )
        taylor_green_initial_helicity = (
            fixture.taylor_green_helicity_absolute_error <= self.config.parseval_relative_tolerance
        )
        strict_alias_sentinel = fixture.adversarial_cutoff_alias_magnitude == 0.0
        kinetic_derivative_identity = (
            fixture.kinetic_derivative_fixture_relative_error
            <= self.config.derivative_identity_relative_tolerance
        )
        enstrophy_derivative_identity = (
            fixture.enstrophy_derivative_fixture_relative_error
            <= self.config.derivative_identity_relative_tolerance
            and enstrophy_identity
        )
        temporal_kinetic_energy = refinement_flags.get(
            (
                G1RefinementKind.TEMPORAL,
                G1Quantity.KINETIC_ENERGY,
                "terminal_difference",
            ),
            False,
        )
        temporal_enstrophy = refinement_flags.get(
            (
                G1RefinementKind.TEMPORAL,
                G1Quantity.ENSTROPHY,
                "terminal_difference",
            ),
            False,
        )
        spatial_kinetic_energy = refinement_flags.get(
            (G1RefinementKind.SPATIAL, G1Quantity.KINETIC_ENERGY, "spatial"),
            False,
        )
        spatial_enstrophy = refinement_flags.get(
            (G1RefinementKind.SPATIAL, G1Quantity.ENSTROPHY, "spatial"),
            False,
        )
        enstrophy_peak_growth = (
            main_run.execution_completed
            and peak_sample.enstrophy / main_samples[0].enstrophy
            >= self.config.nonlinear_peak_ratio_minimum
        )
        inviscid_nonzero_helicity = abs(initial_inviscid_helicity) > helicity_floor
        inviscid_energy_conservation = refinement_flags.get(
            (
                G1RefinementKind.TEMPORAL,
                G1Quantity.KINETIC_ENERGY,
                "invariant_defect",
            ),
            False,
        )
        inviscid_helicity_conservation = refinement_flags.get(
            (
                G1RefinementKind.TEMPORAL,
                G1Quantity.HELICITY,
                "invariant_defect",
            ),
            False,
        )
        numerical_gate_margins = self._numerical_gate_margins_are_clear(
            self.config,
            self.fixtures,
            self.runs,
            self.refinements,
        )
        expected_passed = all(
            (
                taylor_green_parseval,
                taylor_green_initial_enstrophy,
                taylor_green_initial_helicity,
                strict_alias_sentinel,
                completed,
                cfl,
                projected_divergence,
                kinetic_budget,
                enstrophy_budget,
                kinetic_derivative_identity,
                enstrophy_derivative_identity,
                lu_doering,
                temporal_kinetic_energy,
                temporal_enstrophy,
                spatial_kinetic_energy,
                spatial_enstrophy,
                interior_peak,
                enstrophy_peak_growth,
                sign_change,
                off_shell,
                inviscid_nonzero_helicity,
                inviscid_energy_conservation,
                inviscid_helicity_conservation,
                numerical_gate_margins,
                artifact_record_complete,
            )
        )
        expected_verdict = G1GateVerdict(
            taylor_green_parseval=taylor_green_parseval,
            taylor_green_initial_enstrophy=taylor_green_initial_enstrophy,
            taylor_green_initial_helicity=taylor_green_initial_helicity,
            strict_alias_sentinel=strict_alias_sentinel,
            finite_states=completed,
            cfl=cfl,
            projected_divergence=projected_divergence,
            kinetic_energy_budget=kinetic_budget,
            enstrophy_budget=enstrophy_budget,
            kinetic_derivative_identity=kinetic_derivative_identity,
            enstrophy_derivative_identity=enstrophy_derivative_identity,
            lu_doering_tripwire=lu_doering,
            temporal_kinetic_energy=temporal_kinetic_energy,
            temporal_enstrophy=temporal_enstrophy,
            spatial_kinetic_energy=spatial_kinetic_energy,
            spatial_enstrophy=spatial_enstrophy,
            interior_enstrophy_peak=interior_peak,
            enstrophy_peak_growth=enstrophy_peak_growth,
            enstrophy_derivative_sign_change=sign_change,
            off_initial_shell_transfer=off_shell,
            inviscid_nonzero_helicity=inviscid_nonzero_helicity,
            inviscid_energy_conservation=inviscid_energy_conservation,
            inviscid_helicity_conservation=inviscid_helicity_conservation,
            numerical_gate_margins=numerical_gate_margins,
            artifact_record_complete=artifact_record_complete,
            passed=expected_passed,
        )
        if self.verdict != expected_verdict:
            raise ValueError("G1 gate verdict drifted from payload evidence")
        return self


class G1CalibrationReport(_StrictFrozenModel):
    schema_version: Literal["g1-taylor-green-calibration-v2"]
    status: RunStatus
    payload: G1CalibrationPayload
    payload_sha256: Sha256Digest

    @model_validator(mode="after")
    def status_and_payload_digest_are_reconstructed(self) -> Self:
        expected_digest = sha256(self.payload.model_dump_json().encode("utf-8")).hexdigest()
        if self.payload_sha256 != expected_digest:
            raise ValueError("G1 report payload digest drifted")
        expected_status = RunStatus.PASSED if self.payload.verdict.passed else RunStatus.FAILED
        if self.status is not expected_status:
            raise ValueError("G1 report status drifted from gate verdict")
        return self


class SpectralInvariantResult(_StrictFrozenModel):
    run: SpectralRunConfig
    evidence_tier: EvidenceTier
    divergence_error: InvariantError
    hermitian_error: InvariantError
    zero_mean_error: InvariantError
    energy_skew_relative_error: InvariantError
    passed: InvariantPassedFlag


class HelicalModeSpec(_StrictFrozenModel):
    mode: FourierMode
    helicity: HelicitySign
    phase_radians: PhaseRadians
    energy_share: ModalEnergyShare

    @model_validator(mode="after")
    def mode_is_nonzero_representative(self) -> Self:
        if self.mode == ZERO_MODE or self.mode != _canonical_representative(self.mode):
            raise ValueError("mode must be a nonzero conjugate representative")
        return self


class ModeNetworkParameters(_StrictFrozenModel):
    genuinely_3d_energy_fraction: GenuinelyThreeDimensionalEnergyFraction
    new_mode_energy_share: NewModeEnergyShare
    relative_phase_radians: PhaseRadians
    vertical_helicity: HelicitySign
    oblique_helicity: HelicitySign


class G1CalibrationConfig(_StrictFrozenModel):
    schema_version: Literal["g1-calibration-config-v2"]
    taylor_green_source: Literal["taylor_green_sin_cos_v1"]
    inviscid_network_parameters: ModeNetworkParameters
    dealias_convention: Literal[DealiasConvention.STRICT_COMPONENTWISE_ONE_THIRD]
    taylor_green_runs: tuple[
        G1IntegrationConfig,
        G1IntegrationConfig,
        G1IntegrationConfig,
        G1IntegrationConfig,
    ]
    inviscid_runs: tuple[
        G1IntegrationConfig,
        G1IntegrationConfig,
        G1IntegrationConfig,
    ]
    parseval_relative_tolerance: GateThreshold
    divergence_relative_tolerance: GateThreshold
    dimensional_floor_fraction: GateThreshold
    denominator_floor: GateThreshold
    kinetic_budget_residual_limit: GateThreshold
    enstrophy_budget_residual_limit: GateThreshold
    derivative_identity_relative_tolerance: GateThreshold
    lu_doering_ratio_ceiling: GateThreshold
    cfl_ceiling: GateThreshold
    temporal_absolute_factor: GateThreshold
    temporal_order_minimum: GateThreshold
    temporal_fine_relative_tolerance: GateThreshold
    spatial_curve_relative_tolerance: GateThreshold
    nonlinear_peak_ratio_minimum: GateThreshold
    nonlinear_derivative_margin_fraction: GateThreshold
    nonlinear_shell_fraction_minimum: GateThreshold
    nonlinear_peak_side_interval_count: IntervalCount
    initial_shell_squared_radius: ShellSquaredRadius
    invariant_floor_epsilon_factor: GateThreshold

    @model_validator(mode="after")
    def production_schedule_and_thresholds_are_frozen(self) -> Self:
        expected_taylor_green = (
            ("g1-tg-n128-h", 128, 0.0025, 3200),
            ("g1-tg-n64-h", 64, 0.0025, 3200),
            ("g1-tg-n64-h2", 64, 0.00125, 6400),
            ("g1-tg-n64-h4", 64, 0.000625, 12800),
        )
        actual_taylor_green = tuple(
            (run.run_id, run.grid_size, run.time_step, run.step_count)
            for run in self.taylor_green_runs
        )
        if actual_taylor_green != expected_taylor_green:
            raise ValueError("Taylor-Green production run schedule drifted")
        if any(
            run.run_kind is not G1RunKind.TAYLOR_GREEN
            or run.viscosity != G1_TAYLOR_GREEN_VISCOSITY
            or run.final_time != G1_TAYLOR_GREEN_FINAL_TIME
            or run.active_bandwidth is not None
            for run in self.taylor_green_runs
        ):
            raise ValueError("Taylor-Green production equation or horizon drifted")

        expected_inviscid = (
            ("g1-inviscid-h", 0.01, 20),
            ("g1-inviscid-h2", 0.005, 40),
            ("g1-inviscid-h4", 0.0025, 80),
        )
        actual_inviscid = tuple(
            (run.run_id, run.time_step, run.step_count) for run in self.inviscid_runs
        )
        if actual_inviscid != expected_inviscid:
            raise ValueError("inviscid production run schedule drifted")
        if any(
            run.run_kind is not G1RunKind.INVISCID_ORACLE
            or run.grid_size != 24
            or run.viscosity != 0.0
            or run.final_time != G1_INVISCID_FINAL_TIME
            or run.active_bandwidth != 1
            for run in self.inviscid_runs
        ):
            raise ValueError("inviscid production equation or horizon drifted")

        parameters = self.inviscid_network_parameters
        if (
            parameters.genuinely_3d_energy_fraction,
            parameters.new_mode_energy_share,
            parameters.relative_phase_radians,
            parameters.vertical_helicity,
            parameters.oblique_helicity,
        ) != (0.2, 0.4, 0.75, HelicitySign.POSITIVE, HelicitySign.NEGATIVE):
            raise ValueError("inviscid connected-network parameters drifted")

        thresholds = (
            self.parseval_relative_tolerance,
            self.divergence_relative_tolerance,
            self.dimensional_floor_fraction,
            self.denominator_floor,
            self.kinetic_budget_residual_limit,
            self.enstrophy_budget_residual_limit,
            self.derivative_identity_relative_tolerance,
            self.lu_doering_ratio_ceiling,
            self.cfl_ceiling,
            self.temporal_absolute_factor,
            self.temporal_order_minimum,
            self.temporal_fine_relative_tolerance,
            self.spatial_curve_relative_tolerance,
            self.nonlinear_peak_ratio_minimum,
            self.nonlinear_derivative_margin_fraction,
            self.nonlinear_shell_fraction_minimum,
            self.nonlinear_peak_side_interval_count,
            self.initial_shell_squared_radius,
            self.invariant_floor_epsilon_factor,
        )
        expected_thresholds = (
            G1_PARSEVAL_TOLERANCE,
            G1_DIVERGENCE_TOLERANCE,
            G1_DIMENSIONAL_FLOOR_FRACTION,
            G1_DENOMINATOR_FLOOR,
            G1_BUDGET_LIMIT,
            G1_BUDGET_LIMIT,
            G1_DERIVATIVE_IDENTITY_TOLERANCE,
            G1_LU_DOERING_CEILING,
            G1_CFL_CEILING,
            G1_TEMPORAL_ABSOLUTE_FACTOR,
            G1_TEMPORAL_ORDER_MINIMUM,
            G1_TEMPORAL_FINE_RELATIVE_TOLERANCE,
            G1_SPATIAL_CURVE_TOLERANCE,
            G1_NONLINEAR_PEAK_RATIO_MINIMUM,
            G1_NONLINEAR_DERIVATIVE_MARGIN_FRACTION,
            G1_NONLINEAR_SHELL_FRACTION_MINIMUM,
            G1_NONLINEAR_PEAK_SIDE_INTERVAL_COUNT,
            G1_INITIAL_SHELL_SQUARED_RADIUS,
            G1_INVARIANT_FLOOR_EPSILON_FACTOR,
        )
        if thresholds != expected_thresholds:
            raise ValueError("G1 production gate thresholds drifted")

        run_ids = tuple(run.run_id for run in (*self.taylor_green_runs, *self.inviscid_runs))
        if len(set(run_ids)) != len(run_ids):
            raise ValueError("G1 production run IDs must be unique")
        return self


class G1FixtureEvidence(_StrictFrozenModel):
    taylor_green_kinetic_energy_relative_error: InvariantError
    taylor_green_enstrophy_relative_error: InvariantError
    taylor_green_helicity_absolute_error: InvariantError
    kinetic_derivative_fixture_relative_error: InvariantError
    enstrophy_derivative_fixture_relative_error: InvariantError
    adversarial_cutoff_alias_magnitude: InvariantError


class ConnectedModeNetwork(_StrictFrozenModel):
    modes: tuple[HelicalModeSpec, ...]
    triads: ModeNetworkTriads
    active_bandwidth: ActiveBandwidth

    @property
    def representative_support(self) -> FourierSupport:
        return _representative_support(self.triads)

    @property
    def conjugate_support(self) -> FourierSupport:
        signed_support = (
            *self.representative_support,
            *((-mode[0], -mode[1], -mode[2]) for mode in self.representative_support),
        )
        return tuple(sorted(signed_support))

    @property
    def support_rank(self) -> LatticeRank:
        return integer_lattice_rank(self.representative_support)

    @property
    def connected(self) -> ModeNetworkConnectedFlag:
        return _triad_graph_is_connected(self.triads)

    @property
    def genuinely_3d_energy_fraction(self) -> GenuinelyThreeDimensionalEnergyFraction:
        base_normal = primitive_integer_normal(self.triads[0])
        assert base_normal is not None
        return fsum(
            mode.energy_share
            for mode in self.modes
            if base_normal[0] * mode.mode[0]
            + base_normal[1] * mode.mode[1]
            + base_normal[2] * mode.mode[2]
            != 0
        )

    @model_validator(mode="after")
    def network_contract_is_exact(self) -> Self:
        if any(mode == ZERO_MODE for triad in self.triads for mode in triad):
            raise ValueError("zero-mean mode networks cannot contain the zero mode")
        if any(not is_closed_triad(triad) for triad in self.triads):
            raise ValueError("every mode-network edge must be a closed triad")
        if any(integer_lattice_rank(triad) != 2 for triad in self.triads):
            raise ValueError("every mode-network edge must have exact rank two")
        canonical_edges = tuple(_canonical_triad_edge(triad) for triad in self.triads)
        if len(set(canonical_edges)) != len(canonical_edges):
            raise ValueError("triad edges must be unique modulo permutation and global sign")
        if not self.connected:
            raise ValueError("triad graph must be connected through representative modes")

        declared_support = tuple(sorted(mode.mode for mode in self.modes))
        if len(set(declared_support)) != len(declared_support):
            raise ValueError("mode specifications must be unique")
        if declared_support != self.representative_support:
            raise ValueError("mode specifications must exactly match triad support")
        if (
            self.support_rank != 3
            or primitive_integer_normal(self.representative_support) is not None
        ):
            raise ValueError("connected mode-network support must have exact rank three")
        if not any(mode[2] != 0 for mode in self.representative_support):
            raise ValueError("rank-three mode-network support must contain a vertical mode")

        exact_bandwidth = max(
            abs(component) for mode in self.representative_support for component in mode
        )
        if self.active_bandwidth != exact_bandwidth:
            raise ValueError("active bandwidth must equal the largest support component")
        if abs(fsum(mode.energy_share for mode in self.modes) - 1.0) > ENERGY_SHARE_SUM_TOLERANCE:
            raise ValueError("modal energy shares must sum to one")
        if self.genuinely_3d_energy_fraction < MINIMUM_GENUINELY_3D_ENERGY_FRACTION:
            raise ValueError("genuinely three-dimensional energy fraction must be at least 0.05")
        return self


class ModeNetworkFamily(_StrictFrozenModel):
    run: SpectralRunConfig
    network: ConnectedModeNetwork

    @model_validator(mode="after")
    def family_fits_quadratic_resolution(self) -> Self:
        if self.run.active_bandwidth != self.network.active_bandwidth:
            raise ValueError("run and mode network must use the same active bandwidth")
        if self.run.grid_size <= QUADRATIC_BANDWIDTH_FACTOR * self.network.active_bandwidth:
            raise ValueError("mode-network family grid size must satisfy N > 6 * active bandwidth")
        return self


class SparseFourierCoefficientEntry(_StrictFrozenModel):
    mode: FourierMode
    coefficient: ExactVectorInterval


class SparseFieldEvaluation(_StrictFrozenModel):
    entries: tuple[SparseFourierCoefficientEntry, ...]
    ordered_pair_count: OrderedModePairCount

    @classmethod
    def from_field(
        cls,
        field: ExactSparseFourierField,
        ordered_pair_count: OrderedModePairCount,
    ) -> Self:
        return cls(
            entries=tuple(
                SparseFourierCoefficientEntry(mode=mode, coefficient=field[mode])
                for mode in sorted(field)
            ),
            ordered_pair_count=ordered_pair_count,
        )

    @property
    def field(self) -> ExactSparseFourierField:
        return {entry.mode: entry.coefficient for entry in self.entries}

    @property
    def generated_support(self) -> FourierSupport:
        return tuple(entry.mode for entry in self.entries)

    @model_validator(mode="after")
    def entries_are_unique_and_ordered(self) -> Self:
        modes = self.generated_support
        if modes != tuple(sorted(set(modes))):
            raise ValueError("sparse coefficient entries must have unique ordered modes")
        return self


class SparseDiagnosticIntervals(_StrictFrozenModel):
    initial_support: FourierSupport
    residual_support: FourierSupport
    linearized_support: FourierSupport
    residual_ordered_pair_count: OrderedModePairCount
    linearized_ordered_pair_count: OrderedModePairCount
    kinetic_energy: RationalIntervalBounds
    h1_squared: RationalIntervalBounds
    h3_squared: RationalIntervalBounds
    h4_squared: RationalIntervalBounds
    h5_squared: RationalIntervalBounds
    residual_h3_squared: RationalIntervalBounds
    enstrophy: RationalIntervalBounds
    enstrophy_production: RationalIntervalBounds
    second_enstrophy_derivative: RationalIntervalBounds
    q: RationalIntervalBounds
    critical_efficiency: RationalIntervalBounds
    critical_efficiency_derivative: RationalIntervalBounds


class CriticalEfficiencyDiagnostics(_StrictFrozenModel):
    kinetic_energy: KineticEnergy
    enstrophy: Enstrophy
    enstrophy_production: EnstrophyProduction
    second_enstrophy_derivative: SecondEnstrophyDerivative
    critical_efficiency: CriticalEfficiency
    critical_efficiency_derivative: CriticalEfficiencyDerivative


class AmplitudeRayCoefficients(_StrictFrozenModel):
    kinetic_energy_quadratic: PositiveRayPolynomialCoefficient
    enstrophy_quadratic: PositiveRayPolynomialCoefficient
    enstrophy_production_cubic: RayPolynomialCoefficient
    enstrophy_production_viscous_quadratic: PositiveRayPolynomialCoefficient
    second_enstrophy_derivative_quartic: RayPolynomialCoefficient
    second_enstrophy_derivative_cubic: RayPolynomialCoefficient
    second_enstrophy_derivative_quadratic: RayPolynomialCoefficient
    critical_efficiency_derivative_constant: RayPolynomialCoefficient
    critical_efficiency_derivative_linear: RayPolynomialCoefficient
    critical_efficiency_derivative_quadratic: RayPolynomialCoefficient


class AmplitudeRayOptimum(_StrictFrozenModel):
    amplitude: RayAmplitude
    coefficients: AmplitudeRayCoefficients
    diagnostics: CriticalEfficiencyDiagnostics


class FixedBandwidthRefinement(_StrictFrozenModel):
    refinement_mode: Literal[RefinementMode.FIXED_BANDWIDTH] = RefinementMode.FIXED_BANDWIDTH
    grid_sizes: GridSchedule
    active_bandwidth: ActiveBandwidth

    @model_validator(mode="after")
    def active_modes_fit_every_grid(self) -> Self:
        if any(3 * self.active_bandwidth >= grid_size for grid_size in self.grid_sizes):
            raise ValueError("fixed active bandwidth must fit every strict grid cutoff")
        return self


class IncreasingBandwidthRefinement(_StrictFrozenModel):
    refinement_mode: Literal[RefinementMode.INCREASING_BANDWIDTH] = (
        RefinementMode.INCREASING_BANDWIDTH
    )
    grid_sizes: GridSchedule
    active_bandwidths: BandwidthSchedule

    @model_validator(mode="after")
    def bandwidth_schedule_matches_grids(self) -> Self:
        if len(self.grid_sizes) != len(self.active_bandwidths):
            raise ValueError("increasing bandwidth schedule must match the grid schedule")
        if any(
            3 * bandwidth >= grid_size
            for grid_size, bandwidth in zip(
                self.grid_sizes,
                self.active_bandwidths,
                strict=True,
            )
        ):
            raise ValueError("every increasing active bandwidth must fit its strict grid cutoff")
        return self


class ViabilityExperimentConfig(_StrictFrozenModel):
    viscosity: Viscosity
    side_length: SideLength
    seed: RandomSeed
    energy_cap: EnergyCap
    candidate_count: CandidateCount
    absolute_tolerance: AbsoluteTolerance
    relative_tolerance: RelativeTolerance
    fixed_bandwidth: FixedBandwidthRefinement
    increasing_bandwidth: IncreasingBandwidthRefinement

    @model_validator(mode="after")
    def refinement_modes_share_grid_schedule(self) -> Self:
        if self.fixed_bandwidth.grid_sizes != self.increasing_bandwidth.grid_sizes:
            raise ValueError("fixed and increasing refinements must use the same grid schedule")
        return self


class ViabilityCliArguments(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        from_attributes=True,
        validate_default=True,
    )

    grid_sizes: GridSchedule
    fixed_bandwidth: ActiveBandwidth
    increasing_bandwidths: BandwidthSchedule
    viscosity: Viscosity
    side_length: SideLength
    seed: RandomSeed
    energy_cap: EnergyCap
    candidate_count: CandidateCount
    absolute_tolerance: AbsoluteTolerance
    relative_tolerance: RelativeTolerance

    @field_validator("grid_sizes", "increasing_bandwidths", mode="before")
    @classmethod
    def list_arguments_become_schedules(cls, value: object) -> object:
        if isinstance(value, list):
            return tuple(value)
        return value


class ViabilitySearchConfig(_StrictFrozenModel):
    run: SpectralRunConfig
    energy_cap: EnergyCap
    candidate_count: CandidateCount

    @model_validator(mode="after")
    def active_bandwidth_is_explicit(self) -> Self:
        if self.run.active_bandwidth is None:
            raise ValueError("viability search requires an explicit active bandwidth")
        return self


class ViabilityCandidate(_StrictFrozenModel):
    candidate_index: CandidateIndex
    ray_amplitude: RayAmplitude
    diagnostics: CriticalEfficiencyDiagnostics


class _FrontierRow(_StrictFrozenModel):
    grid_size: GridSize
    active_bandwidth: ActiveBandwidth
    seed: RandomSeed
    viscosity: Viscosity
    energy_cap: EnergyCap
    absolute_tolerance: AbsoluteTolerance
    relative_tolerance: RelativeTolerance
    feasible: FeasibleFlag
    evidence_tier: EvidenceTier
    candidate_index: CandidateIndex | None = None
    ray_amplitude: RayAmplitude | None = None
    kinetic_energy: KineticEnergy | None = None
    critical_efficiency: CriticalEfficiency | None = None
    critical_efficiency_derivative: CriticalEfficiencyDerivative | None = None

    @model_validator(mode="after")
    def feasibility_controls_frontier_values(self) -> Self:
        frontier_values = (
            self.candidate_index,
            self.ray_amplitude,
            self.kinetic_energy,
            self.critical_efficiency,
            self.critical_efficiency_derivative,
        )
        if self.feasible and any(value is None for value in frontier_values):
            raise ValueError("feasible rows require complete candidate evidence")
        if not self.feasible and any(value is not None for value in frontier_values):
            raise ValueError("infeasible rows cannot report a fabricated frontier candidate")
        expected_tier = EvidenceTier.LEAD if self.feasible else EvidenceTier.NULL_RESULT
        if self.evidence_tier is not expected_tier:
            raise ValueError("frontier evidence tier must match feasibility")
        return self


class FixedBandwidthFrontierRow(_FrontierRow):
    refinement_mode: Literal[RefinementMode.FIXED_BANDWIDTH] = RefinementMode.FIXED_BANDWIDTH


class IncreasingBandwidthFrontierRow(_FrontierRow):
    refinement_mode: Literal[RefinementMode.INCREASING_BANDWIDTH] = (
        RefinementMode.INCREASING_BANDWIDTH
    )


FrontierRow = Annotated[
    FixedBandwidthFrontierRow | IncreasingBandwidthFrontierRow,
    Field(discriminator="refinement_mode"),
]


class ViabilityExperimentResult(_StrictFrozenModel):
    config: ViabilityExperimentConfig
    rows: tuple[FrontierRow, ...]
