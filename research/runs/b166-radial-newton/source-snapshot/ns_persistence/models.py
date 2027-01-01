from __future__ import annotations

from math import fsum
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
    BandwidthSchedule,
    CandidateCount,
    CandidateIndex,
    CriticalEfficiency,
    CriticalEfficiencyDerivative,
    EnergyCap,
    Enstrophy,
    EnstrophyProduction,
    EvidenceTier,
    ExactSparseFourierField,
    ExactVectorInterval,
    FeasibleFlag,
    FourierMode,
    FourierSupport,
    FourierTriad,
    GenuinelyThreeDimensionalEnergyFraction,
    GridSchedule,
    GridSize,
    HelicitySign,
    InvariantError,
    InvariantPassedFlag,
    KineticEnergy,
    LatticeRank,
    ModalEnergyShare,
    ModeNetworkConnectedFlag,
    ModeNetworkTriads,
    NewModeEnergyShare,
    OrderedModePairCount,
    PhaseRadians,
    PositiveRayPolynomialCoefficient,
    RandomSeed,
    RationalIntervalBounds,
    RayAmplitude,
    RayPolynomialCoefficient,
    RefinementMode,
    RelativeTolerance,
    SecondEnstrophyDerivative,
    SideLength,
    Viscosity,
)

ZERO_MODE: FourierMode = (0, 0, 0)
ENERGY_SHARE_SUM_TOLERANCE = 1.0e-12
QUADRATIC_BANDWIDTH_FACTOR = 6


def _canonical_representative(mode: FourierMode) -> FourierMode:
    first_nonzero = next((component for component in mode if component != 0), None)
    if first_nonzero is None or first_nonzero > 0:
        return mode
    return (-mode[0], -mode[1], -mode[2])


def _representative_support(triads: ModeNetworkTriads) -> FourierSupport:
    return tuple(
        sorted({_canonical_representative(mode) for triad in triads for mode in triad})
    )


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
            if candidate not in visited and (
                representative_triads[current] & representative_triad
            ):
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
        if (
            self.active_bandwidth is not None
            and 3 * self.active_bandwidth >= self.grid_size
        ):
            raise ValueError("active bandwidth must satisfy 3 * bandwidth < grid size")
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
            *(
                (-mode[0], -mode[1], -mode[2])
                for mode in self.representative_support
            ),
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
    refinement_mode: Literal[RefinementMode.FIXED_BANDWIDTH] = (
        RefinementMode.FIXED_BANDWIDTH
    )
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
    refinement_mode: Literal[RefinementMode.FIXED_BANDWIDTH] = (
        RefinementMode.FIXED_BANDWIDTH
    )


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
