from __future__ import annotations

from hashlib import sha256
from itertools import product
from math import exp, isclose, log2, pi
from sys import float_info
from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, model_validator

from ns_persistence.models import FixedStepIntegrationConfig, ModeNetworkParameters
from ns_persistence.types import (
    ArtifactPath,
    AwareTimestamp,
    DealiasConvention,
    DerivativeMagnitude,
    DerivativeRelativeError,
    DivergenceDenominatorNorm,
    DivergenceNumeratorNorm,
    Enstrophy,
    FiniteDifferenceEpsilon,
    G2FixtureId,
    G2GitStatusCode,
    G2GitStatusPath,
    G2GitStatusPorcelainV1,
    G2LedgerRowId,
    G2LedgerRowMargin,
    G2LedgerRowValue,
    G2RawScientificGateStabilityRelativeRadius,
    G2RunId,
    G2RunStatus,
    G2SemanticReportReplayRelativeTolerance,
    G2SourceId,
    G2TangentQuantity,
    GatePassedFlag,
    GateThreshold,
    GitRevision,
    InvariantError,
    KineticEnergy,
    MeasuredEnstrophy,
    NonblankText,
    NumericalMargin,
    ObservedOrder,
    Sha256Digest,
    SoftwareVersion,
    TerminalEnstrophyDerivative,
    WorkerCount,
)

G2_RUN_ID: Literal["g2-gradient-oracle-v3"] = "g2-gradient-oracle-v3"
G2_CHECKPOINT_ARTIFACT_DIRECTORY: Literal["research/runs/g2-gradient-oracle-v3"] = (
    "research/runs/g2-gradient-oracle-v3"
)
G2_ATTEMPT_MARKER_PATH: Literal["research/runs/g2-gradient-oracle-v3-attempt.json"] = (
    "research/runs/g2-gradient-oracle-v3-attempt.json"
)
G2_PYCACHE_PREFIX: Literal["/tmp/ns-persistence-g2-gate8a-v3-pycache"] = (
    "/tmp/ns-persistence-g2-gate8a-v3-pycache"
)
G2_CONFIG_FILENAME: Literal["g2-gradient-oracle-v3-config.json"] = (
    "g2-gradient-oracle-v3-config.json"
)
G2_FIXTURE_ARCHIVE_FILENAME: Literal["g2-gradient-oracle-v3-fixtures.npz"] = (
    "g2-gradient-oracle-v3-fixtures.npz"
)
G2_TERMINAL_ARCHIVE_FILENAME: Literal["g2-gradient-oracle-v3-terminals.npz"] = (
    "g2-gradient-oracle-v3-terminals.npz"
)
G2_LEDGER_FILENAME: Literal["g2-gradient-oracle-v3-ledger.md"] = "g2-gradient-oracle-v3-ledger.md"
G2_REPORT_FILENAME: Literal["g2-gradient-oracle-v3-report.json"] = (
    "g2-gradient-oracle-v3-report.json"
)
G2_GRID_SIZE = 32
G2_VISCOSITY = 0.01
G2_SIDE_LENGTH = 1.0
G2_FINAL_TIME = 0.02
G2_TARGET_ENSTROPHY = 100.0
G2_PRIMARY_EPSILON = 1.0e-4
G2_EPSILONS = (1.0e-3, 3.0e-4, 1.0e-4, 3.0e-5, 1.0e-5)
G2_SEMANTIC_REPORT_REPLAY_RELATIVE_TOLERANCE: G2SemanticReportReplayRelativeTolerance = 1.0e-12
G2_RAW_SCIENTIFIC_GATE_STABILITY_RELATIVE_RADIUS: G2RawScientificGateStabilityRelativeRadius = (
    1.0e-14
)
G2_DENOMINATOR_FLOOR = 1.0e-30
G2_EXACT_REFERENCE_FLOOR = 256.0 * float_info.epsilon
G2_DIFFERENCE_FLOOR = 256.0 * float_info.epsilon
G2_TEMPORAL_ORDER_MINIMUM = 3.5
G2_EXACT_FINE_ERROR_CEILING = 1.0e-10
G2_DIFFERENCE_FINE_ERROR_CEILING = 1.0e-6
G2_SHEAR_NORMALIZATION_TOLERANCE = 1.0e-13
G2_INITIAL_ENSTROPHY_TOLERANCE = 1.0e-12
G2_STRUCTURAL_TOLERANCE = 1.0e-12
G2_POLARIZATION_TOLERANCE = 1.0e-12
G2_JVP_PRIMARY_TOLERANCE = 1.0e-10
G2_JVP_SWEEP_TOLERANCE = 1.0e-9
G2_PRIMARY_DERIVATIVE_TOLERANCE = 1.0e-6
G2_ADJACENT_DERIVATIVE_TOLERANCE = 1.0e-5
G2_DERIVATIVE_IDENTITY_TOLERANCE = 1.0e-12
G2_NONVACUITY_FRACTION = 1.0e-10
G2_EXPECTED_SHEAR_DERIVATIVE = (
    2.0 * pi**2 * exp(-2.0 * G2_VISCOSITY * (2.0 * pi) ** 2 * G2_FINAL_TIME)
)

G2_FIXTURE_MEMBER_NAMES = (
    "nonlinear_direction_hat",
    "nonlinear_initial_hat",
    "shear_direction_hat",
    "shear_initial_hat",
)
G2_TERMINAL_MEMBER_NAMES = (
    "nonlinear_minus_epsilon_1e_3",
    "nonlinear_minus_epsilon_3e_4",
    "nonlinear_minus_epsilon_1e_4",
    "nonlinear_minus_epsilon_3e_5",
    "nonlinear_minus_epsilon_1e_5",
    "nonlinear_plus_epsilon_1e_3",
    "nonlinear_plus_epsilon_3e_4",
    "nonlinear_plus_epsilon_1e_4",
    "nonlinear_plus_epsilon_3e_5",
    "nonlinear_plus_epsilon_1e_5",
    "nonlinear_state_dt_5e_4",
    "nonlinear_state_dt_2p5e_4",
    "nonlinear_state_dt_1p25e_4",
    "nonlinear_tangent_dt_5e_4",
    "nonlinear_tangent_dt_2p5e_4",
    "nonlinear_tangent_dt_1p25e_4",
    "shear_state_dt_5e_4",
    "shear_state_dt_2p5e_4",
    "shear_state_dt_1p25e_4",
    "shear_tangent_dt_5e_4",
    "shear_tangent_dt_2p5e_4",
    "shear_tangent_dt_1p25e_4",
)
G2_SOURCE_LOCKS = (
    (
        "ayala-protas-2017-arxiv-1605.05742",
        "sources/arXiv-1605.05742-ayala-protas-2017.tex",
        "55794377814c3787771117dae15e07b6b71925b79ee53b97b944267c6c6caec7",
    ),
    (
        "kang-yun-protas-2020-arxiv-1909.00041",
        "sources/arXiv-1909.00041-kang-yun-protas-2020.tex",
        "d2f28ea33226428a44e526b0766ac151b75d5e3d8d8cb904418084ed79afa384",
    ),
)
G2_RUNTIME_SOURCE_LOCKS = (
    (
        "private-plans/g2-gradient-oracle-gate-v2.md",
        "9887ae62e92d568b28f0f7c29531f20ab763703a787884d6fb04d3fbeee628a2",
    ),
    (
        "private-plans/g2-gradient-oracle-gate-v3.md",
        "f63e8e65f5c6e37c91695fb5574cebc44f2d9d921d73fcecba273d3275610bb3",
    ),
    (
        "private-plans/g2-gradient-oracle-gate.md",
        "4245db8c4ed2a36692bbd9b56ad1316eaee4c95eece10793bd13ac44bb3aa686",
    ),
    (
        "research/g2-gate8a-v1-preproduction-no-go.md",
        "514d38c1d38dd53887879786634bdd8346730ff1ffbb903b7590005fe8042cf5",
    ),
    (
        "research/g2-gate8a-v2-production-invalid.md",
        "afdd08b4f63c4f78a20d30703b4de9e70e6c61de18f11758ab6b3187d041b0e1",
    ),
    (
        "research/runs/g1-taylor-green-calibration/g1-taylor-green-calibration-config.json",
        "0b977b24a000d8b4560c63f08be604ac0a48125d214fe90451044fe88255de6f",
    ),
    (
        "research/runs/g1-taylor-green-calibration/g1-taylor-green-calibration-ledger.md",
        "c1223928ae28824a54ec5ec7fe5757af784b4b0c4dca41ddaee124a54ea35ee8",
    ),
    (
        "research/runs/g1-taylor-green-calibration/g1-taylor-green-calibration-report.json",
        "6fd46352953a7eadff7bfbd7855307360ba0defc4965506c5973779777a7dedf",
    ),
    (
        "research/runs/g2-gradient-oracle/g2-gradient-oracle-config.json",
        "3f43c6049a7fff431939441ed1a6678917e2d1b828608db88dc07cbf4c0c36f4",
    ),
    (
        "research/runs/g2-gradient-oracle/g2-gradient-oracle-fixtures.npz",
        "0906b5dd40ac4439405cd36f90280a590b6b591f14be4a52077a016384138edb",
    ),
    (
        "research/runs/g2-gradient-oracle/g2-gradient-oracle-ledger.md",
        "c436dbe0b71eae9f9103924937643fd6b23b6b615f91dce8f50b088e1ec3c3f4",
    ),
    (
        "research/runs/g2-gradient-oracle/g2-gradient-oracle-report.json",
        "b8ef1c1a286cb5cfb1545241934ba0fad9f7564a6fc95ec3a6c96fa4d6aa33b9",
    ),
    (
        "research/runs/g2-gradient-oracle/g2-gradient-oracle-terminals.npz",
        "0d4227e56b03e1f9a57bee407a9b4188adf89d96b44b463639818b925aa55081",
    ),
    (
        "uv.lock",
        "0229285d7deb169b11dfc5482121f143ee9f39abc6b7f47c94cf80866b3f5492",
    ),
)
G2_SOURCE_CLOSURE_PATHS = (
    "private-plans/g2-gradient-oracle-gate-v2.md",
    "private-plans/g2-gradient-oracle-gate-v3.md",
    "private-plans/g2-gradient-oracle-gate.md",
    "README.md",
    "pyproject.toml",
    "research/g2-gate8a-v1-preproduction-no-go.md",
    "research/g2-gate8a-v2-production-invalid.md",
    "research/g2-primary-source-audit.md",
    "research/runs/g1-taylor-green-calibration/g1-taylor-green-calibration-config.json",
    "research/runs/g1-taylor-green-calibration/g1-taylor-green-calibration-ledger.md",
    "research/runs/g1-taylor-green-calibration/g1-taylor-green-calibration-report.json",
    "research/runs/g2-gradient-oracle/g2-gradient-oracle-config.json",
    "research/runs/g2-gradient-oracle/g2-gradient-oracle-fixtures.npz",
    "research/runs/g2-gradient-oracle/g2-gradient-oracle-ledger.md",
    "research/runs/g2-gradient-oracle/g2-gradient-oracle-report.json",
    "research/runs/g2-gradient-oracle/g2-gradient-oracle-terminals.npz",
    "sources/README.md",
    "sources/arXiv-1605.05742-ayala-protas-2017.tex",
    "sources/arXiv-1909.00041-kang-yun-protas-2020.tex",
    "src/ns_persistence/__init__.py",
    "src/ns_persistence/_numerical_bootstrap.py",
    "src/ns_persistence/diagnostics.py",
    "src/ns_persistence/experiments/__init__.py",
    "src/ns_persistence/experiments/g2_gradient_oracle.py",
    "src/ns_persistence/g2_models.py",
    "src/ns_persistence/lattice.py",
    "src/ns_persistence/mode_networks.py",
    "src/ns_persistence/models.py",
    "src/ns_persistence/optimizers.py",
    "src/ns_persistence/spectral.py",
    "src/ns_persistence/time_integration.py",
    "src/ns_persistence/triads.py",
    "src/ns_persistence/types.py",
    "uv.lock",
)


def _relative_error(left: float, right: float) -> float:
    return abs(left - right) / max(abs(left), abs(right), G2_DENOMINATOR_FLOOR)


def _same_float(left: float, right: float) -> bool:
    return isclose(left, right, rel_tol=1.0e-14, abs_tol=0.0)


def _uncertainty_interval(value: float, scale: float) -> tuple[float, float]:
    radius = G2_RAW_SCIENTIFIC_GATE_STABILITY_RELATIVE_RADIUS * max(
        abs(value),
        abs(scale),
        G2_DENOMINATOR_FLOOR,
    )
    return value - radius, value + radius


def _cartesian_interval_corners(
    intervals: tuple[tuple[float, float], ...],
) -> tuple[tuple[float, ...], ...]:
    return tuple(product(*intervals))


def _relative_corner_margin(
    left: float,
    right: float,
    threshold: float,
) -> NumericalMargin:
    scale = max(abs(left), abs(right), G2_DENOMINATOR_FLOOR)
    corners = _cartesian_interval_corners(
        (
            _uncertainty_interval(left, scale),
            _uncertainty_interval(right, scale),
        )
    )
    return min(threshold - _relative_error(*corner) for corner in corners)


def _exact_target_corner_margin(
    recorded: float,
    target: float,
    threshold: float,
) -> NumericalMargin:
    scale = max(abs(recorded), abs(target), G2_DENOMINATOR_FLOOR)
    return min(
        threshold - _relative_error(corner, target)
        for corner in _uncertainty_interval(recorded, scale)
    )


def _at_most_margin(value: float, threshold: float) -> NumericalMargin:
    _, upper = _uncertainty_interval(value, threshold)
    return threshold - upper


def _divergence_corner_margin(
    numerator_norm: DivergenceNumeratorNorm,
    denominator_norm: DivergenceDenominatorNorm,
) -> NumericalMargin:
    scale = max(denominator_norm, G2_DENOMINATOR_FLOOR)
    radius = G2_RAW_SCIENTIFIC_GATE_STABILITY_RELATIVE_RADIUS * scale
    numerator_interval = (
        max(0.0, numerator_norm - radius),
        numerator_norm + radius,
    )
    denominator_interval = (
        max(0.0, denominator_norm - radius),
        denominator_norm + radius,
    )
    worst_relative_error = max(
        numerator_corner / max(denominator_corner, G2_DENOMINATOR_FLOOR)
        for numerator_corner, denominator_corner in _cartesian_interval_corners(
            (numerator_interval, denominator_interval)
        )
    )
    return G2_STRUCTURAL_TOLERANCE - worst_relative_error


def _absolute_interval_lower(value: float, scale: float) -> float:
    lower, upper = _uncertainty_interval(value, scale)
    if lower <= 0.0 <= upper:
        return 0.0
    return min(abs(lower), abs(upper))


def _order_interval_margin(
    numerator: float,
    denominator: float,
    floor: float,
) -> NumericalMargin:
    numerator_lower, _ = _uncertainty_interval(numerator, floor)
    _, denominator_upper = _uncertainty_interval(denominator, floor)
    if numerator_lower <= 0.0 or denominator_upper <= 0.0:
        return -G2_TEMPORAL_ORDER_MINIMUM
    return log2(numerator_lower / denominator_upper) - G2_TEMPORAL_ORDER_MINIMUM


def _exact_reference_decision(
    errors: tuple[InvariantError, InvariantError, InvariantError],
) -> tuple[ObservedOrder | None, ObservedOrder | None, NumericalMargin, GatePassedFlag]:
    below = tuple(error <= G2_EXACT_REFERENCE_FLOOR for error in errors)
    if all(below):
        margin = min(_at_most_margin(error, G2_EXACT_REFERENCE_FLOOR) for error in errors)
        return None, None, margin, margin > 0.0
    if any(below):
        return None, None, -min(abs(error - G2_EXACT_REFERENCE_FLOOR) for error in errors), False
    coarse_order = log2(errors[0] / errors[1])
    fine_order = log2(errors[1] / errors[2])
    above_floor_margins = tuple(
        _uncertainty_interval(error, G2_EXACT_REFERENCE_FLOOR)[0] - G2_EXACT_REFERENCE_FLOOR
        for error in errors
    )
    margin = min(
        *above_floor_margins,
        _order_interval_margin(errors[0], errors[1], G2_EXACT_REFERENCE_FLOOR),
        _order_interval_margin(errors[1], errors[2], G2_EXACT_REFERENCE_FLOOR),
        _at_most_margin(errors[2], G2_EXACT_FINE_ERROR_CEILING),
    )
    return coarse_order, fine_order, margin, margin > 0.0


def _terminal_difference_decision(
    differences: tuple[InvariantError, InvariantError],
) -> tuple[ObservedOrder | None, NumericalMargin, GatePassedFlag]:
    below = tuple(difference <= G2_DIFFERENCE_FLOOR for difference in differences)
    if all(below):
        margin = min(_at_most_margin(difference, G2_DIFFERENCE_FLOOR) for difference in differences)
        return None, margin, margin > 0.0
    if any(below):
        return (
            None,
            -min(abs(difference - G2_DIFFERENCE_FLOOR) for difference in differences),
            False,
        )
    observed_order = log2(differences[0] / differences[1])
    margin = min(
        _uncertainty_interval(differences[0], G2_DIFFERENCE_FLOOR)[0] - G2_DIFFERENCE_FLOOR,
        _uncertainty_interval(differences[1], G2_DIFFERENCE_FLOOR)[0] - G2_DIFFERENCE_FLOOR,
        _order_interval_margin(
            differences[0],
            differences[1],
            G2_DIFFERENCE_FLOOR,
        ),
        _at_most_margin(differences[1], G2_DIFFERENCE_FINE_ERROR_CEILING),
    )
    return observed_order, margin, margin > 0.0


class _StrictFrozenModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True, validate_default=True)


class G2IntegrationConfig(FixedStepIntegrationConfig):
    run_id: G2RunId

    @model_validator(mode="after")
    def frozen_schedule_is_exact(self) -> Self:
        schedules = (
            ("g2-dt-5e-4", 5.0e-4, 40),
            ("g2-dt-2p5e-4", 2.5e-4, 80),
            ("g2-dt-1p25e-4", 1.25e-4, 160),
        )
        if (self.run_id, self.time_step, self.step_count) not in schedules:
            raise ValueError("Gate 8A fixed-step schedule drifted")
        if (
            self.grid_size != G2_GRID_SIZE
            or self.viscosity != G2_VISCOSITY
            or self.side_length != G2_SIDE_LENGTH
            or self.seed != 0
            or self.active_bandwidth != 1
            or self.final_time != G2_FINAL_TIME
            or self.absolute_tolerance != G2_STRUCTURAL_TOLERANCE
            or self.relative_tolerance != G2_STRUCTURAL_TOLERANCE
        ):
            raise ValueError("Gate 8A equation or numerical normalization drifted")
        return self


class G2GradientOracleConfig(_StrictFrozenModel):
    schema_version: Literal["g2-gradient-oracle-config-v3"]
    run_id: Literal["g2-gradient-oracle-v3"]
    dealias_convention: Literal[DealiasConvention.STRICT_COMPONENTWISE_ONE_THIRD]
    integrations: tuple[G2IntegrationConfig, G2IntegrationConfig, G2IntegrationConfig]
    nonlinear_initial_parameters: ModeNetworkParameters
    nonlinear_direction_parameters: ModeNetworkParameters
    target_initial_enstrophy: Enstrophy
    finite_difference_epsilons: tuple[
        FiniteDifferenceEpsilon,
        FiniteDifferenceEpsilon,
        FiniteDifferenceEpsilon,
        FiniteDifferenceEpsilon,
        FiniteDifferenceEpsilon,
    ]
    primary_epsilon: FiniteDifferenceEpsilon
    semantic_report_replay_relative_tolerance: G2SemanticReportReplayRelativeTolerance
    raw_scientific_gate_stability_relative_radius: G2RawScientificGateStabilityRelativeRadius
    exact_reference_floor: GateThreshold
    difference_floor: GateThreshold
    temporal_order_minimum: GateThreshold
    exact_fine_error_ceiling: GateThreshold
    difference_fine_error_ceiling: GateThreshold
    shear_normalization_tolerance: GateThreshold
    initial_enstrophy_tolerance: GateThreshold
    structural_tolerance: GateThreshold
    polarization_tolerance: GateThreshold
    jvp_primary_tolerance: GateThreshold
    jvp_sweep_tolerance: GateThreshold
    primary_derivative_tolerance: GateThreshold
    adjacent_derivative_tolerance: GateThreshold
    derivative_identity_tolerance: GateThreshold
    nonvacuity_fraction: GateThreshold

    @model_validator(mode="after")
    def complete_frozen_contract_is_exact(self) -> Self:
        schedule = tuple(
            (integration.run_id, integration.time_step, integration.step_count)
            for integration in self.integrations
        )
        if schedule != (
            ("g2-dt-5e-4", 5.0e-4, 40),
            ("g2-dt-2p5e-4", 2.5e-4, 80),
            ("g2-dt-1p25e-4", 1.25e-4, 160),
        ):
            raise ValueError("Gate 8A integration schedule drifted")
        initial = self.nonlinear_initial_parameters
        direction = self.nonlinear_direction_parameters
        if (
            initial.genuinely_3d_energy_fraction,
            initial.new_mode_energy_share,
            initial.relative_phase_radians,
            initial.vertical_helicity.value,
            initial.oblique_helicity.value,
        ) != (0.2, 0.4, 0.75, "+", "-"):
            raise ValueError("Gate 8A nonlinear initial fixture drifted")
        if (
            direction.genuinely_3d_energy_fraction,
            direction.new_mode_energy_share,
            direction.relative_phase_radians,
            direction.vertical_helicity.value,
            direction.oblique_helicity.value,
        ) != (0.35, 0.25, 1.25, "-", "+"):
            raise ValueError("Gate 8A nonlinear direction fixture drifted")
        if (
            self.target_initial_enstrophy != G2_TARGET_ENSTROPHY
            or self.finite_difference_epsilons != G2_EPSILONS
            or self.primary_epsilon != G2_PRIMARY_EPSILON
        ):
            raise ValueError("Gate 8A target or epsilon schedule drifted")
        thresholds = (
            self.semantic_report_replay_relative_tolerance,
            self.raw_scientific_gate_stability_relative_radius,
            self.exact_reference_floor,
            self.difference_floor,
            self.temporal_order_minimum,
            self.exact_fine_error_ceiling,
            self.difference_fine_error_ceiling,
            self.shear_normalization_tolerance,
            self.initial_enstrophy_tolerance,
            self.structural_tolerance,
            self.polarization_tolerance,
            self.jvp_primary_tolerance,
            self.jvp_sweep_tolerance,
            self.primary_derivative_tolerance,
            self.adjacent_derivative_tolerance,
            self.derivative_identity_tolerance,
            self.nonvacuity_fraction,
        )
        expected = (
            G2_SEMANTIC_REPORT_REPLAY_RELATIVE_TOLERANCE,
            G2_RAW_SCIENTIFIC_GATE_STABILITY_RELATIVE_RADIUS,
            G2_EXACT_REFERENCE_FLOOR,
            G2_DIFFERENCE_FLOOR,
            G2_TEMPORAL_ORDER_MINIMUM,
            G2_EXACT_FINE_ERROR_CEILING,
            G2_DIFFERENCE_FINE_ERROR_CEILING,
            G2_SHEAR_NORMALIZATION_TOLERANCE,
            G2_INITIAL_ENSTROPHY_TOLERANCE,
            G2_STRUCTURAL_TOLERANCE,
            G2_POLARIZATION_TOLERANCE,
            G2_JVP_PRIMARY_TOLERANCE,
            G2_JVP_SWEEP_TOLERANCE,
            G2_PRIMARY_DERIVATIVE_TOLERANCE,
            G2_ADJACENT_DERIVATIVE_TOLERANCE,
            G2_DERIVATIVE_IDENTITY_TOLERANCE,
            G2_NONVACUITY_FRACTION,
        )
        if thresholds != expected:
            raise ValueError("Gate 8A numerical thresholds drifted")
        return self


class G2SourceLock(_StrictFrozenModel):
    source_id: G2SourceId
    path: ArtifactPath
    sha256: Sha256Digest

    @model_validator(mode="after")
    def source_identity_is_locked(self) -> Self:
        if (self.source_id, self.path, self.sha256) not in G2_SOURCE_LOCKS:
            raise ValueError("Gate 8A primary-source identity drifted")
        return self


class G2FileDigest(_StrictFrozenModel):
    path: ArtifactPath
    sha256: Sha256Digest


class G2SupportArtifact(G2FileDigest):
    role: Literal["attempt_marker", "config", "fixtures", "terminals", "ledger"]


class G2ArchiveMember(_StrictFrozenModel):
    name: NonblankText
    shape: tuple[Literal[3], Literal[32], Literal[32], Literal[32]]
    dtype: Literal["<c16"]
    layout: Literal["component,kx_index,ky_index,kz_index"]
    index_order: Literal["numpy_fftfreq"]
    byte_sha256: Sha256Digest


class G2ArchiveEvidence(_StrictFrozenModel):
    role: Literal["fixtures", "terminals"]
    path: ArtifactPath
    archive_format: Literal["npz-stored-deterministic"]
    sha256: Sha256Digest
    members: tuple[G2ArchiveMember, ...]

    @model_validator(mode="after")
    def member_schema_is_exact(self) -> Self:
        expected_names = (
            G2_FIXTURE_MEMBER_NAMES if self.role == "fixtures" else G2_TERMINAL_MEMBER_NAMES
        )
        if tuple(member.name for member in self.members) != expected_names:
            raise ValueError("Gate 8A archive member order drifted")
        expected_filename = (
            G2_FIXTURE_ARCHIVE_FILENAME if self.role == "fixtures" else G2_TERMINAL_ARCHIVE_FILENAME
        )
        if self.path.rsplit("/", maxsplit=1)[-1] != expected_filename:
            raise ValueError("Gate 8A archive role or path drifted")
        return self


class G2FixtureEvidence(_StrictFrozenModel):
    fixture_id: G2FixtureId
    initial_member: NonblankText
    direction_member: NonblankText
    kinetic_energy: KineticEnergy
    initial_enstrophy: MeasuredEnstrophy
    direction_enstrophy: MeasuredEnstrophy
    kinetic_energy_relative_error: InvariantError | None
    initial_enstrophy_relative_error: InvariantError
    direction_enstrophy_relative_error: InvariantError
    gate_margin: NumericalMargin
    passed: GatePassedFlag

    @classmethod
    def from_values(
        cls,
        fixture_id: G2FixtureId,
        kinetic_energy: KineticEnergy,
        initial_enstrophy: MeasuredEnstrophy,
        direction_enstrophy: MeasuredEnstrophy,
    ) -> Self:
        margins: tuple[NumericalMargin, ...]
        if fixture_id == "unit_shear":
            initial_member = "shear_initial_hat"
            direction_member = "shear_direction_hat"
            kinetic_error = _relative_error(kinetic_energy, 0.25)
            initial_error = _relative_error(initial_enstrophy, pi**2)
            direction_error = _relative_error(direction_enstrophy, pi**2)
            margins = (
                _exact_target_corner_margin(
                    kinetic_energy,
                    0.25,
                    G2_SHEAR_NORMALIZATION_TOLERANCE,
                ),
                _exact_target_corner_margin(
                    initial_enstrophy,
                    pi**2,
                    G2_SHEAR_NORMALIZATION_TOLERANCE,
                ),
                _exact_target_corner_margin(
                    direction_enstrophy,
                    pi**2,
                    G2_SHEAR_NORMALIZATION_TOLERANCE,
                ),
            )
        elif fixture_id == "nonlinear_rank_three":
            initial_member = "nonlinear_initial_hat"
            direction_member = "nonlinear_direction_hat"
            kinetic_error = None
            initial_error = _relative_error(initial_enstrophy, G2_TARGET_ENSTROPHY)
            direction_error = _relative_error(direction_enstrophy, G2_TARGET_ENSTROPHY)
            margins = (
                _exact_target_corner_margin(
                    initial_enstrophy,
                    G2_TARGET_ENSTROPHY,
                    G2_INITIAL_ENSTROPHY_TOLERANCE,
                ),
                _exact_target_corner_margin(
                    direction_enstrophy,
                    G2_TARGET_ENSTROPHY,
                    G2_INITIAL_ENSTROPHY_TOLERANCE,
                ),
            )
        else:
            raise ValueError("unknown Gate 8A fixture identity")
        margin = min(margins)
        return cls(
            fixture_id=fixture_id,
            initial_member=initial_member,
            direction_member=direction_member,
            kinetic_energy=kinetic_energy,
            initial_enstrophy=initial_enstrophy,
            direction_enstrophy=direction_enstrophy,
            kinetic_energy_relative_error=kinetic_error,
            initial_enstrophy_relative_error=initial_error,
            direction_enstrophy_relative_error=direction_error,
            gate_margin=margin,
            passed=margin > 0.0,
        )

    @model_validator(mode="after")
    def normalization_gate_is_reconstructed(self) -> Self:
        errors: tuple[float, ...]
        recorded: tuple[float, ...]
        margins: tuple[NumericalMargin, ...]
        if self.fixture_id == "unit_shear":
            expected_members = ("shear_initial_hat", "shear_direction_hat")
            if self.kinetic_energy_relative_error is None:
                raise ValueError("unit shear requires kinetic-energy evidence")
            errors = (
                _relative_error(self.kinetic_energy, 0.25),
                _relative_error(self.initial_enstrophy, pi**2),
                _relative_error(self.direction_enstrophy, pi**2),
            )
            recorded = (
                self.kinetic_energy_relative_error,
                self.initial_enstrophy_relative_error,
                self.direction_enstrophy_relative_error,
            )
            margins = (
                _exact_target_corner_margin(
                    self.kinetic_energy,
                    0.25,
                    G2_SHEAR_NORMALIZATION_TOLERANCE,
                ),
                _exact_target_corner_margin(
                    self.initial_enstrophy,
                    pi**2,
                    G2_SHEAR_NORMALIZATION_TOLERANCE,
                ),
                _exact_target_corner_margin(
                    self.direction_enstrophy,
                    pi**2,
                    G2_SHEAR_NORMALIZATION_TOLERANCE,
                ),
            )
        elif self.fixture_id == "nonlinear_rank_three":
            expected_members = ("nonlinear_initial_hat", "nonlinear_direction_hat")
            if self.kinetic_energy_relative_error is not None:
                raise ValueError("nonlinear fixture has no frozen kinetic-energy target")
            errors = (
                _relative_error(self.initial_enstrophy, G2_TARGET_ENSTROPHY),
                _relative_error(self.direction_enstrophy, G2_TARGET_ENSTROPHY),
            )
            recorded = (
                self.initial_enstrophy_relative_error,
                self.direction_enstrophy_relative_error,
            )
            margins = (
                _exact_target_corner_margin(
                    self.initial_enstrophy,
                    G2_TARGET_ENSTROPHY,
                    G2_INITIAL_ENSTROPHY_TOLERANCE,
                ),
                _exact_target_corner_margin(
                    self.direction_enstrophy,
                    G2_TARGET_ENSTROPHY,
                    G2_INITIAL_ENSTROPHY_TOLERANCE,
                ),
            )
        else:
            raise ValueError("unknown Gate 8A fixture identity")
        if (self.initial_member, self.direction_member) != expected_members:
            raise ValueError("Gate 8A fixture member cross-reference drifted")
        if any(
            not _same_float(actual, expected)
            for actual, expected in zip(recorded, errors, strict=True)
        ):
            raise ValueError("Gate 8A fixture normalization arithmetic drifted")
        expected_margin = min(margins)
        if not _same_float(self.gate_margin, expected_margin):
            raise ValueError("Gate 8A fixture normalization margin drifted")
        if self.passed is not (expected_margin > 0.0):
            raise ValueError("Gate 8A fixture normalization status drifted")
        return self


class G2StructuralMeasurements(_StrictFrozenModel):
    divergence_numerator_norm: DivergenceNumeratorNorm
    divergence_denominator_norm: DivergenceDenominatorNorm
    divergence_relative_error: InvariantError
    hermitian_relative_error: InvariantError
    zero_mean_maximum: InvariantError
    outside_mask_maximum: InvariantError
    zero_mean_exact: GatePassedFlag
    outside_mask_exact: GatePassedFlag

    @model_validator(mode="after")
    def divergence_ratio_is_reconstructed(self) -> Self:
        expected = self.divergence_numerator_norm / max(
            self.divergence_denominator_norm,
            G2_DENOMINATOR_FLOOR,
        )
        if self.divergence_relative_error != expected:
            raise ValueError("Gate 8A registered divergence ratio drifted")
        return self


class G2StructuralEvidence(G2StructuralMeasurements):
    member_name: NonblankText
    field_norm: DerivativeMagnitude
    gate_margin: NumericalMargin
    passed: GatePassedFlag

    @classmethod
    def from_values(
        cls,
        member_name: NonblankText,
        field_norm: DerivativeMagnitude,
        measurements: G2StructuralMeasurements,
    ) -> Self:
        error_margins = (
            _divergence_corner_margin(
                measurements.divergence_numerator_norm,
                measurements.divergence_denominator_norm,
            ),
            _at_most_margin(
                measurements.hermitian_relative_error,
                G2_STRUCTURAL_TOLERANCE,
            ),
        )
        exact_margin = (
            G2_STRUCTURAL_TOLERANCE
            if measurements.zero_mean_exact and measurements.outside_mask_exact
            else -max(
                measurements.zero_mean_maximum,
                measurements.outside_mask_maximum,
                float_info.min,
            )
        )
        margin = min(*error_margins, exact_margin)
        return cls(
            member_name=member_name,
            field_norm=field_norm,
            **measurements.model_dump(),
            gate_margin=margin,
            passed=field_norm > 0.0 and margin > 0.0,
        )

    @model_validator(mode="after")
    def structural_gate_is_reconstructed(self) -> Self:
        if self.zero_mean_exact and self.zero_mean_maximum > 0.0:
            raise ValueError("Gate 8A zero-mean maximum conflicts with categorical evidence")
        if self.outside_mask_exact and self.outside_mask_maximum > 0.0:
            raise ValueError("Gate 8A outside-mask maximum conflicts with categorical evidence")
        error_margins = (
            _divergence_corner_margin(
                self.divergence_numerator_norm,
                self.divergence_denominator_norm,
            ),
            _at_most_margin(self.hermitian_relative_error, G2_STRUCTURAL_TOLERANCE),
        )
        exact_margin = (
            G2_STRUCTURAL_TOLERANCE
            if self.zero_mean_exact and self.outside_mask_exact
            else -max(self.zero_mean_maximum, self.outside_mask_maximum, float_info.min)
        )
        expected_margin = min(*error_margins, exact_margin)
        if self.gate_margin != expected_margin:
            raise ValueError("Gate 8A structural margin drifted")
        if self.passed is not (self.field_norm > 0.0 and expected_margin > 0.0):
            raise ValueError("Gate 8A structural status drifted")
        return self


class G2ExactReferenceEvidence(_StrictFrozenModel):
    fixture_id: Literal["unit_shear"]
    quantity: G2TangentQuantity
    errors: tuple[InvariantError, InvariantError, InvariantError]
    roundoff_floor: GateThreshold
    coarse_observed_order: ObservedOrder | None
    fine_observed_order: ObservedOrder | None
    fine_relative_error: InvariantError
    gate_margin: NumericalMargin
    passed: GatePassedFlag

    @classmethod
    def from_errors(
        cls,
        quantity: G2TangentQuantity,
        errors: tuple[InvariantError, InvariantError, InvariantError],
    ) -> Self:
        coarse_order, fine_order, margin, passed = _exact_reference_decision(errors)
        return cls(
            fixture_id="unit_shear",
            quantity=quantity,
            errors=errors,
            roundoff_floor=G2_EXACT_REFERENCE_FLOOR,
            coarse_observed_order=coarse_order,
            fine_observed_order=fine_order,
            fine_relative_error=errors[2],
            gate_margin=margin,
            passed=passed,
        )

    @model_validator(mode="after")
    def order_or_floor_gate_is_reconstructed(self) -> Self:
        if self.roundoff_floor != G2_EXACT_REFERENCE_FLOOR:
            raise ValueError("Gate 8A exact-reference floor drifted")
        coarse_order, fine_order, margin, passed = _exact_reference_decision(self.errors)
        if self.fine_relative_error != self.errors[2]:
            raise ValueError("Gate 8A exact-reference fine error drifted")
        if (
            self.coarse_observed_order != coarse_order
            or self.fine_observed_order != fine_order
            or not _same_float(self.gate_margin, margin)
            or self.passed is not passed
        ):
            raise ValueError("Gate 8A exact-reference decision drifted")
        return self


class G2TerminalDifferenceEvidence(_StrictFrozenModel):
    fixture_id: Literal["nonlinear_rank_three"]
    quantity: G2TangentQuantity
    relative_differences: tuple[InvariantError, InvariantError]
    roundoff_floor: GateThreshold
    observed_order: ObservedOrder | None
    fine_relative_difference: InvariantError
    gate_margin: NumericalMargin
    passed: GatePassedFlag

    @classmethod
    def from_differences(
        cls,
        quantity: G2TangentQuantity,
        differences: tuple[InvariantError, InvariantError],
    ) -> Self:
        observed_order, margin, passed = _terminal_difference_decision(differences)
        return cls(
            fixture_id="nonlinear_rank_three",
            quantity=quantity,
            relative_differences=differences,
            roundoff_floor=G2_DIFFERENCE_FLOOR,
            observed_order=observed_order,
            fine_relative_difference=differences[1],
            gate_margin=margin,
            passed=passed,
        )

    @model_validator(mode="after")
    def order_or_floor_gate_is_reconstructed(self) -> Self:
        if self.roundoff_floor != G2_DIFFERENCE_FLOOR:
            raise ValueError("Gate 8A nonlinear-difference floor drifted")
        observed_order, margin, passed = _terminal_difference_decision(self.relative_differences)
        if self.fine_relative_difference != self.relative_differences[1]:
            raise ValueError("Gate 8A nonlinear fine difference drifted")
        if (
            self.observed_order != observed_order
            or not _same_float(self.gate_margin, margin)
            or self.passed is not passed
        ):
            raise ValueError("Gate 8A nonlinear-difference decision drifted")
        return self


class G2EpsilonJvpEvidence(_StrictFrozenModel):
    epsilon: FiniteDifferenceEpsilon
    relative_error: DerivativeRelativeError
    relative_tolerance: GateThreshold
    gate_margin: NumericalMargin
    passed: GatePassedFlag

    @classmethod
    def from_error(
        cls,
        epsilon: FiniteDifferenceEpsilon,
        relative_error: DerivativeRelativeError,
    ) -> Self:
        tolerance = (
            G2_JVP_PRIMARY_TOLERANCE if epsilon == G2_PRIMARY_EPSILON else G2_JVP_SWEEP_TOLERANCE
        )
        margin = _at_most_margin(relative_error, tolerance)
        return cls(
            epsilon=epsilon,
            relative_error=relative_error,
            relative_tolerance=tolerance,
            gate_margin=margin,
            passed=margin > 0.0,
        )

    @model_validator(mode="after")
    def epsilon_gate_is_reconstructed(self) -> Self:
        expected_tolerance = (
            G2_JVP_PRIMARY_TOLERANCE
            if self.epsilon == G2_PRIMARY_EPSILON
            else G2_JVP_SWEEP_TOLERANCE
        )
        if self.epsilon not in G2_EPSILONS or self.relative_tolerance != expected_tolerance:
            raise ValueError("Gate 8A JVP epsilon or tolerance drifted")
        margin = _at_most_margin(self.relative_error, self.relative_tolerance)
        if not _same_float(self.gate_margin, margin) or self.passed is not (margin > 0.0):
            raise ValueError("Gate 8A JVP epsilon decision drifted")
        return self


class G2NonlinearJvpEvidence(_StrictFrozenModel):
    polarization_relative_error: DerivativeRelativeError
    polarization_gate_margin: NumericalMargin
    epsilon_sweep: tuple[
        G2EpsilonJvpEvidence,
        G2EpsilonJvpEvidence,
        G2EpsilonJvpEvidence,
        G2EpsilonJvpEvidence,
        G2EpsilonJvpEvidence,
    ]
    passed: GatePassedFlag

    @classmethod
    def from_errors(
        cls,
        polarization_relative_error: DerivativeRelativeError,
        epsilon_sweep: tuple[
            G2EpsilonJvpEvidence,
            G2EpsilonJvpEvidence,
            G2EpsilonJvpEvidence,
            G2EpsilonJvpEvidence,
            G2EpsilonJvpEvidence,
        ],
    ) -> Self:
        margin = _at_most_margin(
            polarization_relative_error,
            G2_POLARIZATION_TOLERANCE,
        )
        return cls(
            polarization_relative_error=polarization_relative_error,
            polarization_gate_margin=margin,
            epsilon_sweep=epsilon_sweep,
            passed=margin > 0.0 and all(item.passed for item in epsilon_sweep),
        )

    @model_validator(mode="after")
    def nonlinear_jvp_gate_is_reconstructed(self) -> Self:
        if tuple(item.epsilon for item in self.epsilon_sweep) != G2_EPSILONS:
            raise ValueError("Gate 8A JVP epsilon order drifted")
        margin = _at_most_margin(
            self.polarization_relative_error,
            G2_POLARIZATION_TOLERANCE,
        )
        expected_passed = margin > 0.0 and all(item.passed for item in self.epsilon_sweep)
        if (
            not _same_float(self.polarization_gate_margin, margin)
            or self.passed is not expected_passed
        ):
            raise ValueError("Gate 8A nonlinear JVP status drifted")
        return self


def _signed_derivative_corner_margin(
    epsilon: FiniteDifferenceEpsilon,
    minus_enstrophy: MeasuredEnstrophy,
    plus_enstrophy: MeasuredEnstrophy,
    tangent_derivative: TerminalEnstrophyDerivative,
    terminal_enstrophy: MeasuredEnstrophy,
) -> NumericalMargin:
    centered = (plus_enstrophy - minus_enstrophy) / (2.0 * epsilon)
    derivative_scale = max(abs(centered), abs(tangent_derivative), G2_DENOMINATOR_FLOOR)
    enstrophy_scale = max(
        abs(minus_enstrophy),
        abs(plus_enstrophy),
        G2_DENOMINATOR_FLOOR,
    )
    tolerance = (
        G2_PRIMARY_DERIVATIVE_TOLERANCE
        if epsilon == G2_PRIMARY_EPSILON
        else G2_ADJACENT_DERIVATIVE_TOLERANCE
    )
    intervals = (
        _uncertainty_interval(minus_enstrophy, enstrophy_scale),
        _uncertainty_interval(plus_enstrophy, enstrophy_scale),
        _uncertainty_interval(tangent_derivative, derivative_scale),
        _uncertainty_interval(terminal_enstrophy, abs(terminal_enstrophy)),
    )
    margins = []
    for minus_corner, plus_corner, tangent_corner, terminal_corner in _cartesian_interval_corners(
        intervals
    ):
        centered_corner = (plus_corner - minus_corner) / (2.0 * epsilon)
        minimum_magnitude = G2_NONVACUITY_FRACTION * terminal_corner
        relative_margin = tolerance - _relative_error(centered_corner, tangent_corner)
        magnitude_margin = min(
            abs(centered_corner) - minimum_magnitude,
            abs(tangent_corner) - minimum_magnitude,
        )
        sign_margin = (
            min(abs(centered_corner), abs(tangent_corner))
            if centered_corner * tangent_corner > 0.0
            else -max(abs(centered_corner), abs(tangent_corner))
        )
        margins.append(min(relative_margin, magnitude_margin, sign_margin))
    return min(margins)


class G2SignedDerivativeEvidence(_StrictFrozenModel):
    epsilon: FiniteDifferenceEpsilon
    minus_enstrophy: MeasuredEnstrophy
    plus_enstrophy: MeasuredEnstrophy
    centered_derivative: TerminalEnstrophyDerivative
    tangent_derivative: TerminalEnstrophyDerivative
    terminal_enstrophy: MeasuredEnstrophy
    relative_error: DerivativeRelativeError
    minimum_required_magnitude: DerivativeMagnitude
    relative_tolerance: GateThreshold
    gate_margin: NumericalMargin
    passed: GatePassedFlag

    @classmethod
    def from_values(
        cls,
        epsilon: FiniteDifferenceEpsilon,
        minus_enstrophy: MeasuredEnstrophy,
        plus_enstrophy: MeasuredEnstrophy,
        tangent_derivative: TerminalEnstrophyDerivative,
        terminal_enstrophy: MeasuredEnstrophy,
    ) -> Self:
        centered = (plus_enstrophy - minus_enstrophy) / (2.0 * epsilon)
        relative_error = _relative_error(centered, tangent_derivative)
        minimum_magnitude = G2_NONVACUITY_FRACTION * terminal_enstrophy
        tolerance = (
            G2_PRIMARY_DERIVATIVE_TOLERANCE
            if epsilon == G2_PRIMARY_EPSILON
            else G2_ADJACENT_DERIVATIVE_TOLERANCE
        )
        margin = _signed_derivative_corner_margin(
            epsilon,
            minus_enstrophy,
            plus_enstrophy,
            tangent_derivative,
            terminal_enstrophy,
        )
        return cls(
            epsilon=epsilon,
            minus_enstrophy=minus_enstrophy,
            plus_enstrophy=plus_enstrophy,
            centered_derivative=centered,
            tangent_derivative=tangent_derivative,
            terminal_enstrophy=terminal_enstrophy,
            relative_error=relative_error,
            minimum_required_magnitude=minimum_magnitude,
            relative_tolerance=tolerance,
            gate_margin=margin,
            passed=margin > 0.0,
        )

    @model_validator(mode="after")
    def signed_derivative_gate_is_reconstructed(self) -> Self:
        centered = (self.plus_enstrophy - self.minus_enstrophy) / (2.0 * self.epsilon)
        relative_error = _relative_error(centered, self.tangent_derivative)
        minimum_magnitude = G2_NONVACUITY_FRACTION * self.terminal_enstrophy
        expected_tolerance = (
            G2_PRIMARY_DERIVATIVE_TOLERANCE
            if self.epsilon == G2_PRIMARY_EPSILON
            else G2_ADJACENT_DERIVATIVE_TOLERANCE
        )
        if (
            self.epsilon not in G2_EPSILONS
            or self.relative_tolerance != expected_tolerance
            or not _same_float(self.centered_derivative, centered)
            or not _same_float(self.relative_error, relative_error)
            or not _same_float(self.minimum_required_magnitude, minimum_magnitude)
        ):
            raise ValueError("Gate 8A signed derivative arithmetic drifted")
        margin = _signed_derivative_corner_margin(
            self.epsilon,
            self.minus_enstrophy,
            self.plus_enstrophy,
            self.tangent_derivative,
            self.terminal_enstrophy,
        )
        if not _same_float(self.gate_margin, margin) or self.passed is not (margin > 0.0):
            raise ValueError("Gate 8A signed derivative decision drifted")
        return self


def required_signed_derivative_gate_margin(
    derivatives: tuple[
        G2SignedDerivativeEvidence,
        G2SignedDerivativeEvidence,
        G2SignedDerivativeEvidence,
        G2SignedDerivativeEvidence,
        G2SignedDerivativeEvidence,
    ],
) -> NumericalMargin:
    primary = derivatives[G2_EPSILONS.index(G2_PRIMARY_EPSILON)]
    adjacent_margin = max(derivatives[1].gate_margin, derivatives[3].gate_margin)
    return min(primary.gate_margin, adjacent_margin)


def _ratio_interval_corners(
    numerator: TerminalEnstrophyDerivative,
    denominator: TerminalEnstrophyDerivative,
) -> tuple[TerminalEnstrophyDerivative, ...] | None:
    scale = max(abs(numerator), abs(denominator), G2_DENOMINATOR_FLOOR)
    corners = _cartesian_interval_corners(
        (
            _uncertainty_interval(numerator, scale),
            _uncertainty_interval(denominator, scale),
        )
    )
    if any(abs(denominator_corner) <= G2_DENOMINATOR_FLOOR for _, denominator_corner in corners):
        return None
    return tuple(
        numerator_corner / denominator_corner for numerator_corner, denominator_corner in corners
    )


def _identity_gate_margins(
    curl_pairing: TerminalEnstrophyDerivative,
    negative_laplacian_pairing: TerminalEnstrophyDerivative,
    positive_laplacian_pairing: TerminalEnstrophyDerivative,
    expected_shear_derivative: TerminalEnstrophyDerivative | None,
) -> tuple[NumericalMargin, NumericalMargin, NumericalMargin]:
    curl_interval = _uncertainty_interval(curl_pairing, abs(curl_pairing))
    denominator_margin = min(abs(corner) for corner in curl_interval) - G2_DENOMINATOR_FLOOR
    negative_relative_margin = _relative_corner_margin(
        curl_pairing,
        negative_laplacian_pairing,
        G2_DERIVATIVE_IDENTITY_TOLERANCE,
    )
    rho_minus_corners = _ratio_interval_corners(
        negative_laplacian_pairing,
        curl_pairing,
    )
    if rho_minus_corners is None:
        rho_minus_margin = -G2_DERIVATIVE_IDENTITY_TOLERANCE
    else:
        rho_minus_margin = min(
            min(
                rho_minus - (1.0 - G2_DERIVATIVE_IDENTITY_TOLERANCE),
                (1.0 + G2_DERIVATIVE_IDENTITY_TOLERANCE) - rho_minus,
            )
            for rho_minus in rho_minus_corners
        )
    curl_negative_margin = min(
        denominator_margin,
        negative_relative_margin,
        rho_minus_margin,
    )
    rho_plus_corners = _ratio_interval_corners(
        positive_laplacian_pairing,
        curl_pairing,
    )
    positive_laplacian_margin = (
        -G2_DERIVATIVE_IDENTITY_TOLERANCE
        if rho_plus_corners is None
        else min(-rho_plus for rho_plus in rho_plus_corners)
    )
    positive_laplacian_margin = min(denominator_margin, positive_laplacian_margin)
    shear_margin = (
        G2_DERIVATIVE_IDENTITY_TOLERANCE
        if expected_shear_derivative is None
        else min(
            denominator_margin,
            _exact_target_corner_margin(
                curl_pairing,
                expected_shear_derivative,
                G2_DERIVATIVE_IDENTITY_TOLERANCE,
            ),
        )
    )
    return shear_margin, curl_negative_margin, positive_laplacian_margin


class G2DerivativeIdentityEvidence(_StrictFrozenModel):
    fixture_id: G2FixtureId
    curl_pairing: TerminalEnstrophyDerivative
    negative_laplacian_pairing: TerminalEnstrophyDerivative
    positive_laplacian_pairing: TerminalEnstrophyDerivative
    expected_shear_derivative: TerminalEnstrophyDerivative | None
    shear_relative_error: DerivativeRelativeError | None
    negative_laplacian_relative_error: DerivativeRelativeError
    rho_minus: TerminalEnstrophyDerivative | None
    rho_plus: TerminalEnstrophyDerivative | None
    shear_gate_margin: NumericalMargin
    curl_negative_laplacian_gate_margin: NumericalMargin
    positive_laplacian_gate_margin: NumericalMargin
    gate_margin: NumericalMargin
    passed: GatePassedFlag

    @classmethod
    def from_pairings(
        cls,
        fixture_id: G2FixtureId,
        curl_pairing: TerminalEnstrophyDerivative,
        negative_laplacian_pairing: TerminalEnstrophyDerivative,
        positive_laplacian_pairing: TerminalEnstrophyDerivative,
    ) -> Self:
        negative_error = _relative_error(curl_pairing, negative_laplacian_pairing)
        denominator_is_vacuous = abs(curl_pairing) <= G2_DENOMINATOR_FLOOR
        rho_minus = None if denominator_is_vacuous else negative_laplacian_pairing / curl_pairing
        rho_plus = None if denominator_is_vacuous else positive_laplacian_pairing / curl_pairing
        expected_shear_derivative = (
            G2_EXPECTED_SHEAR_DERIVATIVE if fixture_id == "unit_shear" else None
        )
        shear_error = (
            None
            if expected_shear_derivative is None
            else _relative_error(curl_pairing, expected_shear_derivative)
        )
        shear_margin, curl_negative_margin, positive_margin = _identity_gate_margins(
            curl_pairing,
            negative_laplacian_pairing,
            positive_laplacian_pairing,
            expected_shear_derivative,
        )
        margin = min(shear_margin, curl_negative_margin, positive_margin)
        return cls(
            fixture_id=fixture_id,
            curl_pairing=curl_pairing,
            negative_laplacian_pairing=negative_laplacian_pairing,
            positive_laplacian_pairing=positive_laplacian_pairing,
            expected_shear_derivative=expected_shear_derivative,
            shear_relative_error=shear_error,
            negative_laplacian_relative_error=negative_error,
            rho_minus=rho_minus,
            rho_plus=rho_plus,
            shear_gate_margin=shear_margin,
            curl_negative_laplacian_gate_margin=curl_negative_margin,
            positive_laplacian_gate_margin=positive_margin,
            gate_margin=margin,
            passed=margin > 0.0,
        )

    @model_validator(mode="after")
    def sign_and_identity_gates_are_reconstructed(self) -> Self:
        negative_error = _relative_error(
            self.curl_pairing,
            self.negative_laplacian_pairing,
        )
        denominator_is_vacuous = abs(self.curl_pairing) <= G2_DENOMINATOR_FLOOR
        rho_minus = (
            None if denominator_is_vacuous else self.negative_laplacian_pairing / self.curl_pairing
        )
        rho_plus = (
            None if denominator_is_vacuous else self.positive_laplacian_pairing / self.curl_pairing
        )
        if (
            not _same_float(self.negative_laplacian_relative_error, negative_error)
            or (self.rho_minus is None) is not (rho_minus is None)
            or (self.rho_plus is None) is not (rho_plus is None)
            or (
                self.rho_minus is not None
                and rho_minus is not None
                and not _same_float(self.rho_minus, rho_minus)
            )
            or (
                self.rho_plus is not None
                and rho_plus is not None
                and not _same_float(self.rho_plus, rho_plus)
            )
        ):
            raise ValueError("Gate 8A derivative identity arithmetic drifted")
        if self.fixture_id == "unit_shear":
            if self.expected_shear_derivative is None or self.shear_relative_error is None:
                raise ValueError("unit shear requires its exact derivative control")
            if self.expected_shear_derivative != G2_EXPECTED_SHEAR_DERIVATIVE:
                raise ValueError("Gate 8A frozen shear derivative drifted")
            shear_error = _relative_error(
                self.curl_pairing,
                self.expected_shear_derivative,
            )
            if not _same_float(self.shear_relative_error, shear_error):
                raise ValueError("Gate 8A exact shear derivative arithmetic drifted")
        elif self.fixture_id == "nonlinear_rank_three":
            if self.expected_shear_derivative is not None or self.shear_relative_error is not None:
                raise ValueError("nonlinear identity cannot carry a shear exact control")
        else:
            raise ValueError("unknown Gate 8A derivative identity fixture")
        shear_margin, curl_negative_margin, positive_margin = _identity_gate_margins(
            self.curl_pairing,
            self.negative_laplacian_pairing,
            self.positive_laplacian_pairing,
            self.expected_shear_derivative,
        )
        margin = min(shear_margin, curl_negative_margin, positive_margin)
        if (
            not _same_float(self.shear_gate_margin, shear_margin)
            or not _same_float(
                self.curl_negative_laplacian_gate_margin,
                curl_negative_margin,
            )
            or not _same_float(self.positive_laplacian_gate_margin, positive_margin)
            or not _same_float(self.gate_margin, margin)
            or self.passed is not (margin > 0.0)
        ):
            raise ValueError("Gate 8A derivative identity status drifted")
        return self

    @property
    def shear_gate_passed(self) -> GatePassedFlag:
        return self.shear_gate_margin > 0.0

    @property
    def curl_negative_laplacian_gate_passed(self) -> GatePassedFlag:
        return self.curl_negative_laplacian_gate_margin > 0.0

    @property
    def positive_laplacian_gate_passed(self) -> GatePassedFlag:
        return self.positive_laplacian_gate_margin > 0.0


class G2EnvironmentValue(_StrictFrozenModel):
    name: NonblankText
    value: NonblankText


class G2ProcessEvidence(_StrictFrozenModel):
    working_directory: NonblankText
    python_executable: NonblankText
    original_argv: tuple[NonblankText, ...]
    process_argv: tuple[NonblankText, ...]
    uv_executable: NonblankText
    uv_run_recursion_depth: Literal["1"]


def _require_process_for_checkpoint(
    process: G2ProcessEvidence,
    checkpoint: ArtifactPath,
) -> None:
    expected_arguments = ("--output-directory", checkpoint)
    expected_original_arguments = (
        "-m",
        "ns_persistence.experiments.g2_gradient_oracle",
        *expected_arguments,
    )
    if (
        not process.original_argv
        or not process.process_argv
        or not process.working_directory.startswith("/")
        or not process.python_executable.startswith("/")
        or process.original_argv[0] != process.python_executable
        or process.original_argv[1:] != expected_original_arguments
        or process.process_argv[1:] != expected_arguments
        or process.uv_executable.rsplit("/", maxsplit=1)[-1] != "uv"
    ):
        raise ValueError("Gate 8A observed process invocation drifted")


def _expected_environment() -> tuple[tuple[NonblankText, NonblankText], ...]:
    return (
        ("OPENBLAS_NUM_THREADS", "1"),
        ("OMP_NUM_THREADS", "1"),
        ("MKL_NUM_THREADS", "1"),
        ("NUMEXPR_NUM_THREADS", "1"),
        ("PYTHONDONTWRITEBYTECODE", "1"),
        ("PYTHONPYCACHEPREFIX", G2_PYCACHE_PREFIX),
    )


class G2AttemptMarker(_StrictFrozenModel):
    schema_version: Literal["g2-gradient-oracle-attempt-v3"]
    run_id: Literal["g2-gradient-oracle-v3"]
    checkpoint_artifact_directory: ArtifactPath
    started_at: AwareTimestamp
    process: G2ProcessEvidence
    environment: tuple[
        G2EnvironmentValue,
        G2EnvironmentValue,
        G2EnvironmentValue,
        G2EnvironmentValue,
        G2EnvironmentValue,
        G2EnvironmentValue,
    ]

    @model_validator(mode="after")
    def identity_and_invocation_are_exact(self) -> Self:
        if self.checkpoint_artifact_directory != G2_CHECKPOINT_ARTIFACT_DIRECTORY:
            raise ValueError("Gate 8A attempt checkpoint path drifted")
        if tuple((item.name, item.value) for item in self.environment) != _expected_environment():
            raise ValueError("Gate 8A attempt environment drifted")
        _require_process_for_checkpoint(self.process, self.checkpoint_artifact_directory)
        return self


def _status_path_is_within(path: G2GitStatusPath, prefix: ArtifactPath) -> bool:
    return path == prefix or path.startswith(f"{prefix}/")


class G2GitStatusEntry(_StrictFrozenModel):
    index_status: G2GitStatusCode
    worktree_status: G2GitStatusCode
    path: G2GitStatusPath
    source_path: G2GitStatusPath | None

    @model_validator(mode="after")
    def rename_or_copy_pair_is_exact(self) -> Self:
        paired = self.index_status in {"R", "C"} or self.worktree_status in {"R", "C"}
        if paired is not (self.source_path is not None):
            raise ValueError("Gate 8A Git rename/copy source-path structure drifted")
        if self.index_status in {"?", "!"} or self.worktree_status in {"?", "!"}:
            if self.index_status != self.worktree_status:
                raise ValueError("Gate 8A Git untracked/ignored status pair drifted")
        return self

    def paths(self) -> tuple[G2GitStatusPath, ...]:
        if self.source_path is None:
            return (self.path,)
        return (self.path, self.source_path)

    def porcelain_v1_z(self) -> G2GitStatusPorcelainV1:
        payload = f"{self.index_status}{self.worktree_status} {self.path}\0"
        if self.source_path is not None:
            payload += f"{self.source_path}\0"
        return payload


class G2GitStatusSnapshot(_StrictFrozenModel):
    entries: tuple[G2GitStatusEntry, ...]
    porcelain_v1_z: G2GitStatusPorcelainV1
    porcelain_v1_z_sha256: Sha256Digest

    @classmethod
    def from_entries(cls, entries: tuple[G2GitStatusEntry, ...]) -> Self:
        payload = "".join(entry.porcelain_v1_z() for entry in entries)
        return cls(
            entries=entries,
            porcelain_v1_z=payload,
            porcelain_v1_z_sha256=sha256(
                payload.encode("utf-8", errors="surrogateescape")
            ).hexdigest(),
        )

    @classmethod
    def from_porcelain_v1_z(cls, payload: G2GitStatusPorcelainV1) -> Self:
        if payload and not payload.endswith("\0"):
            raise ValueError("Gate 8A Git status payload is not NUL terminated")
        tokens = payload.split("\0")[:-1] if payload else []
        entries: list[G2GitStatusEntry] = []
        index = 0
        while index < len(tokens):
            token = tokens[index]
            if len(token) < 4 or token[2] != " ":
                raise ValueError("Gate 8A Git status entry is malformed")
            index_status = token[0]
            worktree_status = token[1]
            paired = index_status in {"R", "C"} or worktree_status in {"R", "C"}
            source_path = None
            if paired:
                index += 1
                if index >= len(tokens):
                    raise ValueError("Gate 8A Git rename/copy source path is missing")
                source_path = tokens[index]
            entries.append(
                G2GitStatusEntry.model_validate(
                    {
                        "index_status": index_status,
                        "worktree_status": worktree_status,
                        "path": token[3:],
                        "source_path": source_path,
                    },
                    strict=True,
                )
            )
            index += 1
        return cls.from_entries(tuple(entries))

    @model_validator(mode="after")
    def payload_and_digest_are_reconstructed(self) -> Self:
        payload = "".join(entry.porcelain_v1_z() for entry in self.entries)
        digest = sha256(payload.encode("utf-8", errors="surrogateescape")).hexdigest()
        if self.porcelain_v1_z != payload or self.porcelain_v1_z_sha256 != digest:
            raise ValueError("Gate 8A Git status payload or digest drifted")
        return self

    def excluding(self, prefixes: tuple[ArtifactPath, ...]) -> Self:
        retained = tuple(
            entry
            for entry in self.entries
            if not all(
                any(_status_path_is_within(path, prefix) for prefix in prefixes)
                for path in entry.paths()
            )
        )
        return type(self).from_entries(retained)


class G2Provenance(_StrictFrozenModel):
    checkpoint_run_id: Literal["g2-gradient-oracle-v3"]
    checkpoint_artifact_directory: ArtifactPath
    timestamp: AwareTimestamp
    git_revision: GitRevision
    branch_or_detached: NonblankText
    tags: tuple[NonblankText, ...]
    preflight_git_status: G2GitStatusSnapshot
    prepublication_git_status: G2GitStatusSnapshot
    staging_artifact_directory: ArtifactPath
    dirty_paths: tuple[G2GitStatusPath, ...]
    python_version: SoftwareVersion
    numpy_version: SoftwareVersion
    pydantic_version: SoftwareVersion
    project_version: SoftwareVersion
    requested_worker_count: WorkerCount
    worker_count: WorkerCount
    replay_command: NonblankText
    process: G2ProcessEvidence
    environment: tuple[
        G2EnvironmentValue,
        G2EnvironmentValue,
        G2EnvironmentValue,
        G2EnvironmentValue,
        G2EnvironmentValue,
        G2EnvironmentValue,
    ]
    source_closure: tuple[G2FileDigest, ...]
    artifacts: tuple[
        G2SupportArtifact,
        G2SupportArtifact,
        G2SupportArtifact,
        G2SupportArtifact,
        G2SupportArtifact,
    ]

    @model_validator(mode="after")
    def provenance_graph_is_complete_and_acyclic(self) -> Self:
        if self.checkpoint_artifact_directory != G2_CHECKPOINT_ARTIFACT_DIRECTORY:
            raise ValueError("Gate 8A checkpoint path drifted")
        if self.tags != tuple(sorted(set(self.tags))):
            raise ValueError("Gate 8A provenance tags must be unique and sorted")
        if self.dirty_paths != tuple(sorted(set(self.dirty_paths))):
            raise ValueError("Gate 8A dirty paths must be unique and sorted")
        status_paths = tuple(
            sorted({path for entry in self.preflight_git_status.entries for path in entry.paths()})
        )
        if self.dirty_paths != status_paths:
            raise ValueError("Gate 8A dirty paths drifted from the full preflight status")
        marker_entries = tuple(
            entry
            for entry in self.preflight_git_status.entries
            if entry.path == G2_ATTEMPT_MARKER_PATH
        )
        if (
            len(marker_entries) != 1
            or marker_entries[0].index_status != "?"
            or marker_entries[0].worktree_status != "?"
            or marker_entries[0].source_path is not None
        ):
            raise ValueError("Gate 8A attempt marker is absent from preflight Git status")
        owned_paths = (
            self.checkpoint_artifact_directory,
            self.staging_artifact_directory,
            G2_ATTEMPT_MARKER_PATH,
        )
        if self.preflight_git_status.excluding(owned_paths) != (
            self.prepublication_git_status.excluding(owned_paths)
        ):
            raise ValueError("Gate 8A Git status changed before report publication")
        environment = tuple((item.name, item.value) for item in self.environment)
        if environment != _expected_environment():
            raise ValueError("Gate 8A numerical environment drifted")
        if self.requested_worker_count != 1 or self.worker_count != 1:
            raise ValueError("Gate 8A production is frozen to one worker")
        expected_command = (
            "OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 "
            "NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 "
            f"PYTHONPYCACHEPREFIX={G2_PYCACHE_PREFIX} "
            "uv run python -m ns_persistence.experiments.g2_gradient_oracle "
            f"--output-directory {self.checkpoint_artifact_directory}"
        )
        if self.replay_command != expected_command:
            raise ValueError("Gate 8A replay command drifted")
        _require_process_for_checkpoint(self.process, self.checkpoint_artifact_directory)
        closure_paths = tuple(item.path for item in self.source_closure)
        if closure_paths != tuple(sorted(set(closure_paths))):
            raise ValueError("Gate 8A source closure must be unique and sorted")
        if closure_paths != G2_SOURCE_CLOSURE_PATHS:
            raise ValueError("Gate 8A source closure differs from the frozen runtime closure")
        closure_by_path = {item.path: item.sha256 for item in self.source_closure}
        if any(closure_by_path.get(path) != digest for path, digest in G2_RUNTIME_SOURCE_LOCKS):
            raise ValueError("Gate 8A immutable runtime source lock drifted")
        artifact_paths = tuple(item.path for item in self.artifacts)
        expected_artifacts = (
            G2_ATTEMPT_MARKER_PATH,
            f"{self.checkpoint_artifact_directory}/{G2_CONFIG_FILENAME}",
            f"{self.checkpoint_artifact_directory}/{G2_FIXTURE_ARCHIVE_FILENAME}",
            f"{self.checkpoint_artifact_directory}/{G2_LEDGER_FILENAME}",
            f"{self.checkpoint_artifact_directory}/{G2_TERMINAL_ARCHIVE_FILENAME}",
        )
        expected_roles = ("attempt_marker", "config", "fixtures", "ledger", "terminals")
        if (
            artifact_paths != expected_artifacts
            or tuple(item.role for item in self.artifacts) != expected_roles
        ):
            raise ValueError("Gate 8A support artifact graph drifted")
        return self


class G2Scope(_StrictFrozenModel):
    claim: Literal["terminal-enstrophy tangent derivative on frozen Gate 8A fixtures"]
    evidence_level: Literal["E2"]
    clay_door: Literal["none"]
    classification: Literal["calibration"]
    equation: Literal["unforced 3D incompressible Navier-Stokes"]
    domain: Literal["periodic unit cube [0,1)^3"]
    derivative: Literal["exact tangent of strict-dealiased fixed-step IFRK4 map"]
    adjoint_certified: Literal[False]
    optimizer_certified: Literal[False]
    scaling_reproduced: Literal[False]
    continuum_theorem_proved: Literal[False]
    clay_problem_solved: Literal[False]


class G2GateVerdict(_StrictFrozenModel):
    source_locks: GatePassedFlag
    unit_shear_normalization: GatePassedFlag
    nonlinear_normalization: GatePassedFlag
    structural_invariants: GatePassedFlag
    nonlinear_jvp: GatePassedFlag
    shear_forward: GatePassedFlag
    shear_tangent: GatePassedFlag
    nonlinear_state: GatePassedFlag
    nonlinear_tangent: GatePassedFlag
    primary_derivative: GatePassedFlag
    epsilon_adjacency: GatePassedFlag
    shear_derivative: GatePassedFlag
    curl_negative_laplacian: GatePassedFlag
    positive_laplacian_rejected: GatePassedFlag
    numerical_gate_margins: GatePassedFlag
    archive_links_complete: GatePassedFlag
    passed: GatePassedFlag

    @model_validator(mode="after")
    def overall_verdict_is_exact_conjunction(self) -> Self:
        components = tuple(value for name, value in self if name != "passed")
        if self.passed is not all(components):
            raise ValueError("Gate 8A passed verdict must equal every frozen gate")
        return self


G2_LEDGER_ROW_IDS = (
    "fixture:unit_shear",
    "fixture:nonlinear_rank_three",
    *(f"structure:{name}" for name in (*G2_FIXTURE_MEMBER_NAMES, *G2_TERMINAL_MEMBER_NAMES)),
    "refinement:unit_shear:state",
    "refinement:unit_shear:tangent",
    "refinement:nonlinear_rank_three:state",
    "refinement:nonlinear_rank_three:tangent",
    "nonlinear_jvp:polarization",
    *(f"nonlinear_jvp:epsilon:{epsilon:.17g}" for epsilon in G2_EPSILONS),
    "nonlinear_jvp:aggregate",
    *(f"derivative:{epsilon:.17g}" for epsilon in G2_EPSILONS),
    "identity:unit_shear",
    "identity:nonlinear_rank_three",
    "identity:unit_shear:exact",
    "identity:unit_shear:curl_negative_laplacian",
    "identity:nonlinear_rank_three:curl_negative_laplacian",
    "identity:unit_shear:positive_laplacian",
    "identity:nonlinear_rank_three:positive_laplacian",
    *(f"verdict:{name}" for name in G2GateVerdict.model_fields if name != "passed"),
    "verdict:passed",
    "report:status",
)
G2_LEDGER_MARGIN_ROW_IDS = frozenset((*G2_LEDGER_ROW_IDS[:38], *G2_LEDGER_ROW_IDS[39:51]))


class G2LedgerRow(_StrictFrozenModel):
    row_id: G2LedgerRowId
    value: G2LedgerRowValue
    margin: G2LedgerRowMargin | None


class G2LedgerDocument(_StrictFrozenModel):
    schema_version: Literal["g2-gradient-oracle-ledger-v3"]
    rows: tuple[G2LedgerRow, ...]

    @model_validator(mode="after")
    def row_projection_is_exact(self) -> Self:
        row_ids = tuple(row.row_id for row in self.rows)
        if row_ids != G2_LEDGER_ROW_IDS:
            raise ValueError("Gate 8A ledger row membership or order drifted")
        for row in self.rows:
            status_row = row.row_id == "report:status"
            if status_row is not (row.value in {"passed", "failed"}):
                raise ValueError("Gate 8A ledger row value kind drifted")
            if (row.row_id in G2_LEDGER_MARGIN_ROW_IDS) is not (row.margin is not None):
                raise ValueError("Gate 8A ledger row margin shape drifted")
        return self


class G2GradientOraclePayload(_StrictFrozenModel):
    scope: G2Scope
    config: G2GradientOracleConfig
    sources: tuple[G2SourceLock, G2SourceLock]
    archives: tuple[G2ArchiveEvidence, G2ArchiveEvidence]
    fixtures: tuple[G2FixtureEvidence, G2FixtureEvidence]
    structures: tuple[G2StructuralEvidence, ...]
    exact_refinements: tuple[G2ExactReferenceEvidence, G2ExactReferenceEvidence]
    nonlinear_refinements: tuple[
        G2TerminalDifferenceEvidence,
        G2TerminalDifferenceEvidence,
    ]
    nonlinear_jvp: G2NonlinearJvpEvidence
    derivatives: tuple[
        G2SignedDerivativeEvidence,
        G2SignedDerivativeEvidence,
        G2SignedDerivativeEvidence,
        G2SignedDerivativeEvidence,
        G2SignedDerivativeEvidence,
    ]
    identities: tuple[G2DerivativeIdentityEvidence, G2DerivativeIdentityEvidence]
    verdict: G2GateVerdict
    provenance: G2Provenance

    @model_validator(mode="after")
    def evidence_graph_and_verdict_are_reconstructed(self) -> Self:
        source_lock_triplets = tuple(
            (item.source_id, item.path, item.sha256) for item in self.sources
        )
        if source_lock_triplets != G2_SOURCE_LOCKS:
            raise ValueError("Gate 8A source-lock order drifted")
        if tuple(archive.role for archive in self.archives) != ("fixtures", "terminals"):
            raise ValueError("Gate 8A archive role order drifted")
        checkpoint = self.provenance.checkpoint_artifact_directory
        expected_archive_paths = (
            f"{checkpoint}/{G2_FIXTURE_ARCHIVE_FILENAME}",
            f"{checkpoint}/{G2_TERMINAL_ARCHIVE_FILENAME}",
        )
        if tuple(archive.path for archive in self.archives) != expected_archive_paths:
            raise ValueError("Gate 8A archive paths drifted from provenance")
        expected_members = (*G2_FIXTURE_MEMBER_NAMES, *G2_TERMINAL_MEMBER_NAMES)
        if tuple(structure.member_name for structure in self.structures) != expected_members:
            raise ValueError("Gate 8A structural evidence cross-reference drifted")
        if tuple(fixture.fixture_id for fixture in self.fixtures) != (
            "unit_shear",
            "nonlinear_rank_three",
        ):
            raise ValueError("Gate 8A fixture order drifted")
        if tuple(item.quantity for item in self.exact_refinements) != (
            G2TangentQuantity.STATE,
            G2TangentQuantity.TANGENT,
        ):
            raise ValueError("Gate 8A exact-reference quantity order drifted")
        if tuple(item.quantity for item in self.nonlinear_refinements) != (
            G2TangentQuantity.STATE,
            G2TangentQuantity.TANGENT,
        ):
            raise ValueError("Gate 8A nonlinear quantity order drifted")
        if (
            tuple(item.epsilon for item in self.derivatives)
            != self.config.finite_difference_epsilons
        ):
            raise ValueError("Gate 8A derivative epsilon cross-reference drifted")
        if tuple(item.fixture_id for item in self.identities) != (
            "unit_shear",
            "nonlinear_rank_three",
        ):
            raise ValueError("Gate 8A derivative identity order drifted")
        support_by_role = {item.role: item for item in self.provenance.artifacts}
        archive_links_complete = (
            support_by_role["fixtures"].path == self.archives[0].path
            and support_by_role["fixtures"].sha256 == self.archives[0].sha256
            and support_by_role["terminals"].path == self.archives[1].path
            and support_by_role["terminals"].sha256 == self.archives[1].sha256
        )
        source_by_path = {item.path: item.sha256 for item in self.provenance.source_closure}
        source_locks_passed = all(
            source_by_path.get(source.path) == source.sha256 for source in self.sources
        ) and all(source_by_path.get(path) == digest for path, digest in G2_RUNTIME_SOURCE_LOCKS)
        primary = self.derivatives[G2_EPSILONS.index(G2_PRIMARY_EPSILON)]
        adjacent_indices = (1, 3)
        epsilon_adjacency = any(self.derivatives[index].passed for index in adjacent_indices)
        shear_derivative = self.identities[0].shear_gate_passed
        curl_negative_laplacian = all(
            item.curl_negative_laplacian_gate_passed for item in self.identities
        )
        positive_laplacian_rejected = all(
            item.positive_laplacian_gate_passed for item in self.identities
        )
        numerical_margins = all(
            margin > 0.0
            for margin in (
                *(item.gate_margin for item in self.fixtures),
                *(item.gate_margin for item in self.structures),
                *(item.gate_margin for item in self.exact_refinements),
                *(item.gate_margin for item in self.nonlinear_refinements),
                self.nonlinear_jvp.polarization_gate_margin,
                *(item.gate_margin for item in self.nonlinear_jvp.epsilon_sweep),
                required_signed_derivative_gate_margin(self.derivatives),
                *(item.gate_margin for item in self.identities),
            )
        )
        expected = G2GateVerdict(
            source_locks=source_locks_passed,
            unit_shear_normalization=self.fixtures[0].passed,
            nonlinear_normalization=self.fixtures[1].passed,
            structural_invariants=all(item.passed for item in self.structures),
            nonlinear_jvp=self.nonlinear_jvp.passed,
            shear_forward=self.exact_refinements[0].passed,
            shear_tangent=self.exact_refinements[1].passed,
            nonlinear_state=self.nonlinear_refinements[0].passed,
            nonlinear_tangent=self.nonlinear_refinements[1].passed,
            primary_derivative=primary.passed,
            epsilon_adjacency=epsilon_adjacency,
            shear_derivative=shear_derivative,
            curl_negative_laplacian=curl_negative_laplacian,
            positive_laplacian_rejected=positive_laplacian_rejected,
            numerical_gate_margins=numerical_margins,
            archive_links_complete=archive_links_complete,
            passed=all(
                (
                    source_locks_passed,
                    self.fixtures[0].passed,
                    self.fixtures[1].passed,
                    all(item.passed for item in self.structures),
                    self.nonlinear_jvp.passed,
                    self.exact_refinements[0].passed,
                    self.exact_refinements[1].passed,
                    self.nonlinear_refinements[0].passed,
                    self.nonlinear_refinements[1].passed,
                    primary.passed,
                    epsilon_adjacency,
                    shear_derivative,
                    curl_negative_laplacian,
                    positive_laplacian_rejected,
                    numerical_margins,
                    archive_links_complete,
                )
            ),
        )
        if self.verdict != expected:
            raise ValueError("Gate 8A verdict drifted from evidence graph")
        return self


class G2GradientOracleReport(_StrictFrozenModel):
    schema_version: Literal["g2-gradient-oracle-report-v3"]
    status: G2RunStatus
    payload: G2GradientOraclePayload
    payload_sha256: Sha256Digest

    @model_validator(mode="after")
    def status_and_payload_digest_are_reconstructed(self) -> Self:
        digest = sha256(self.payload.model_dump_json().encode("utf-8")).hexdigest()
        if self.payload_sha256 != digest:
            raise ValueError("Gate 8A payload digest drifted")
        expected_status = G2RunStatus.PASSED if self.payload.verdict.passed else G2RunStatus.FAILED
        if self.status is not expected_status:
            raise ValueError("Gate 8A report status drifted from verdict")
        return self
