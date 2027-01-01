from __future__ import annotations

import argparse
import ctypes
import errno
import logging
import os
import platform
import shutil
import subprocess
import sys
from collections.abc import Sequence
from datetime import UTC, datetime
from hashlib import sha256
from importlib.metadata import version
from io import BytesIO
from math import exp, sqrt, tau
from pathlib import Path, PurePosixPath
from tempfile import mkdtemp
from typing import Literal
from zipfile import ZIP_STORED, ZipFile, ZipInfo

import numpy as np
import pydantic
from pydantic import BaseModel, ConfigDict

from ns_persistence._numerical_bootstrap import (
    NUMERICAL_THREAD_ENVIRONMENT as NUMERICAL_THREAD_ENVIRONMENT,
)
from ns_persistence._numerical_bootstrap import (
    NUMERICAL_THREAD_VALUES_BEFORE_PACKAGE_NUMPY as NUMERICAL_THREAD_VALUES_BEFORE_PACKAGE_NUMPY,
)
from ns_persistence._numerical_bootstrap import (
    NUMPY_IMPORTED_BEFORE_PACKAGE as NUMPY_IMPORTED_BEFORE_PACKAGE,
)
from ns_persistence.g2_models import (
    G2_ADJACENT_DERIVATIVE_TOLERANCE,
    G2_ATTEMPT_MARKER_PATH,
    G2_CHECKPOINT_ARTIFACT_DIRECTORY,
    G2_CONFIG_FILENAME,
    G2_DIFFERENCE_FINE_ERROR_CEILING,
    G2_DIFFERENCE_FLOOR,
    G2_EPSILONS,
    G2_EXACT_FINE_ERROR_CEILING,
    G2_EXACT_REFERENCE_FLOOR,
    G2_FIXTURE_ARCHIVE_FILENAME,
    G2_FIXTURE_MEMBER_NAMES,
    G2_GRID_SIZE,
    G2_INITIAL_ENSTROPHY_TOLERANCE,
    G2_JVP_PRIMARY_TOLERANCE,
    G2_JVP_SWEEP_TOLERANCE,
    G2_LEDGER_FILENAME,
    G2_NONVACUITY_FRACTION,
    G2_POLARIZATION_TOLERANCE,
    G2_PRIMARY_DERIVATIVE_TOLERANCE,
    G2_PRIMARY_EPSILON,
    G2_PYCACHE_PREFIX,
    G2_RAW_SCIENTIFIC_GATE_STABILITY_RELATIVE_RADIUS,
    G2_REPORT_FILENAME,
    G2_RUN_ID,
    G2_RUNTIME_SOURCE_LOCKS,
    G2_SEMANTIC_REPORT_REPLAY_RELATIVE_TOLERANCE,
    G2_SHEAR_NORMALIZATION_TOLERANCE,
    G2_SOURCE_CLOSURE_PATHS,
    G2_SOURCE_LOCKS,
    G2_STRUCTURAL_TOLERANCE,
    G2_TARGET_ENSTROPHY,
    G2_TEMPORAL_ORDER_MINIMUM,
    G2_TERMINAL_ARCHIVE_FILENAME,
    G2_TERMINAL_MEMBER_NAMES,
    G2_VISCOSITY,
    G2ArchiveEvidence,
    G2ArchiveMember,
    G2AttemptMarker,
    G2DerivativeIdentityEvidence,
    G2EnvironmentValue,
    G2EpsilonJvpEvidence,
    G2ExactReferenceEvidence,
    G2FileDigest,
    G2FixtureEvidence,
    G2GateVerdict,
    G2GitStatusSnapshot,
    G2GradientOracleConfig,
    G2GradientOraclePayload,
    G2GradientOracleReport,
    G2IntegrationConfig,
    G2LedgerDocument,
    G2LedgerRow,
    G2NonlinearJvpEvidence,
    G2ProcessEvidence,
    G2Provenance,
    G2Scope,
    G2SignedDerivativeEvidence,
    G2SourceLock,
    G2StructuralEvidence,
    G2StructuralMeasurements,
    G2SupportArtifact,
    G2TerminalDifferenceEvidence,
    required_signed_derivative_gate_margin,
)
from ns_persistence.mode_networks import (
    minimal_connected_rank_three_family,
    normalized_mode_network_hat,
)
from ns_persistence.models import ModeNetworkParameters
from ns_persistence.spectral import SpectralOperators
from ns_persistence.time_integration import FixedStepIntegratingFactorRK4
from ns_persistence.types import (
    ArtifactPath,
    AwareTimestamp,
    CommandOutput,
    DealiasConvention,
    DerivativeMagnitude,
    DerivativeRelativeError,
    Enstrophy,
    EvidenceDirectory,
    ExitCode,
    FourierVelocityField,
    G2GitStatusPath,
    G2LedgerRowId,
    G2LedgerRowValue,
    G2RunStatus,
    G2TangentQuantity,
    GatePassedFlag,
    GitRevision,
    HelicitySign,
    InvariantError,
    KineticEnergy,
    NonblankText,
    NumericalMargin,
    Sha256Digest,
)

logger = logging.getLogger(__name__)

type G2FieldMembers = tuple[tuple[NonblankText, FourierVelocityField], ...]

G2_MODULE_NAME = "ns_persistence.experiments.g2_gradient_oracle"
G2_CANONICAL_CHECKPOINT = G2_CHECKPOINT_ARTIFACT_DIRECTORY
UV_RUN_RECURSION_DEPTH: Literal["1"] = "1"
CONFIG_FILENAME = G2_CONFIG_FILENAME
FIXTURE_ARCHIVE_FILENAME = G2_FIXTURE_ARCHIVE_FILENAME
TERMINAL_ARCHIVE_FILENAME = G2_TERMINAL_ARCHIVE_FILENAME
REPORT_FILENAME = G2_REPORT_FILENAME
LEDGER_FILENAME = G2_LEDGER_FILENAME
ARCHIVE_FORMAT: Literal["npz-stored-deterministic"] = "npz-stored-deterministic"
ARCHIVE_DTYPE = np.dtype("<c16")
ARCHIVE_LAYOUT: Literal["component,kx_index,ky_index,kz_index"] = (
    "component,kx_index,ky_index,kz_index"
)
ARCHIVE_INDEX_ORDER: Literal["numpy_fftfreq"] = "numpy_fftfreq"
ZIP_MEMBER_TIMESTAMP = (1980, 1, 1, 0, 0, 0)
ZIP_EXTERNAL_ATTRIBUTES = 0o600 << 16
ZIP64_VERSION = 45
AT_FDCWD = -100
RENAME_NOREPLACE = 1
HASH_CHUNK_SIZE = 1024 * 1024
PYCACHE_PREFIX = Path(G2_PYCACHE_PREFIX)
ATTEMPT_MARKER_PATH = Path(G2_ATTEMPT_MARKER_PATH)
PROJECT_ROOT = Path(__file__).resolve().parents[3]


class _StrictRunnerModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        validate_default=True,
    )


class _G2CliArguments(_StrictRunnerModel):
    output_directory: EvidenceDirectory


class _G2SourceSnapshot(_StrictRunnerModel):
    git_revision: GitRevision
    branch_or_detached: NonblankText
    tags: tuple[NonblankText, ...]
    git_status: G2GitStatusSnapshot
    dirty_paths: tuple[G2GitStatusPath, ...]
    source_closure: tuple[G2FileDigest, ...]


class _G2ProvenanceInput(_StrictRunnerModel):
    preflight: _G2SourceSnapshot
    prepublication: _G2SourceSnapshot
    checkpoint: ArtifactPath
    staging: ArtifactPath
    timestamp: AwareTimestamp
    artifacts: tuple[
        G2SupportArtifact,
        G2SupportArtifact,
        G2SupportArtifact,
        G2SupportArtifact,
        G2SupportArtifact,
    ]
    process: G2ProcessEvidence


class _G2ScientificEvidence(_StrictRunnerModel):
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


def frozen_g2_gradient_oracle_config() -> G2GradientOracleConfig:
    integrations = (
        G2IntegrationConfig(
            run_id="g2-dt-5e-4",
            grid_size=G2_GRID_SIZE,
            viscosity=G2_VISCOSITY,
            side_length=1.0,
            seed=0,
            active_bandwidth=1,
            absolute_tolerance=G2_STRUCTURAL_TOLERANCE,
            relative_tolerance=G2_STRUCTURAL_TOLERANCE,
            final_time=0.02,
            time_step=5.0e-4,
            step_count=40,
        ),
        G2IntegrationConfig(
            run_id="g2-dt-2p5e-4",
            grid_size=G2_GRID_SIZE,
            viscosity=G2_VISCOSITY,
            side_length=1.0,
            seed=0,
            active_bandwidth=1,
            absolute_tolerance=G2_STRUCTURAL_TOLERANCE,
            relative_tolerance=G2_STRUCTURAL_TOLERANCE,
            final_time=0.02,
            time_step=2.5e-4,
            step_count=80,
        ),
        G2IntegrationConfig(
            run_id="g2-dt-1p25e-4",
            grid_size=G2_GRID_SIZE,
            viscosity=G2_VISCOSITY,
            side_length=1.0,
            seed=0,
            active_bandwidth=1,
            absolute_tolerance=G2_STRUCTURAL_TOLERANCE,
            relative_tolerance=G2_STRUCTURAL_TOLERANCE,
            final_time=0.02,
            time_step=1.25e-4,
            step_count=160,
        ),
    )
    return G2GradientOracleConfig(
        schema_version="g2-gradient-oracle-config-v3",
        run_id=G2_RUN_ID,
        dealias_convention=DealiasConvention.STRICT_COMPONENTWISE_ONE_THIRD,
        integrations=integrations,
        nonlinear_initial_parameters=ModeNetworkParameters(
            genuinely_3d_energy_fraction=0.2,
            new_mode_energy_share=0.4,
            relative_phase_radians=0.75,
            vertical_helicity=HelicitySign.POSITIVE,
            oblique_helicity=HelicitySign.NEGATIVE,
        ),
        nonlinear_direction_parameters=ModeNetworkParameters(
            genuinely_3d_energy_fraction=0.35,
            new_mode_energy_share=0.25,
            relative_phase_radians=1.25,
            vertical_helicity=HelicitySign.NEGATIVE,
            oblique_helicity=HelicitySign.POSITIVE,
        ),
        target_initial_enstrophy=G2_TARGET_ENSTROPHY,
        finite_difference_epsilons=G2_EPSILONS,
        primary_epsilon=G2_PRIMARY_EPSILON,
        semantic_report_replay_relative_tolerance=(G2_SEMANTIC_REPORT_REPLAY_RELATIVE_TOLERANCE),
        raw_scientific_gate_stability_relative_radius=(
            G2_RAW_SCIENTIFIC_GATE_STABILITY_RELATIVE_RADIUS
        ),
        exact_reference_floor=G2_EXACT_REFERENCE_FLOOR,
        difference_floor=G2_DIFFERENCE_FLOOR,
        temporal_order_minimum=G2_TEMPORAL_ORDER_MINIMUM,
        exact_fine_error_ceiling=G2_EXACT_FINE_ERROR_CEILING,
        difference_fine_error_ceiling=G2_DIFFERENCE_FINE_ERROR_CEILING,
        shear_normalization_tolerance=G2_SHEAR_NORMALIZATION_TOLERANCE,
        initial_enstrophy_tolerance=G2_INITIAL_ENSTROPHY_TOLERANCE,
        structural_tolerance=G2_STRUCTURAL_TOLERANCE,
        polarization_tolerance=G2_POLARIZATION_TOLERANCE,
        jvp_primary_tolerance=G2_JVP_PRIMARY_TOLERANCE,
        jvp_sweep_tolerance=G2_JVP_SWEEP_TOLERANCE,
        primary_derivative_tolerance=G2_PRIMARY_DERIVATIVE_TOLERANCE,
        adjacent_derivative_tolerance=G2_ADJACENT_DERIVATIVE_TOLERANCE,
        derivative_identity_tolerance=G2_STRUCTURAL_TOLERANCE,
        nonvacuity_fraction=G2_NONVACUITY_FRACTION,
    )


def _as_canonical_field(field: FourierVelocityField) -> FourierVelocityField:
    canonical = np.array(field, dtype=ARCHIVE_DTYPE, order="C", copy=True)
    canonical[canonical == 0.0] = complex(0.0, 0.0)
    return canonical


def unit_shear_hat(operators: SpectralOperators) -> FourierVelocityField:
    axis = np.linspace(0.0, 1.0, operators.grid_size, endpoint=False)
    _, y, _ = np.meshgrid(axis, axis, axis, indexing="ij")
    zero = np.zeros_like(y)
    velocity = np.stack((np.sin(tau * y), zero, zero))
    return _as_canonical_field(operators.project(operators.forward(velocity)))


def _enstrophy(
    operators: SpectralOperators,
    velocity_hat: FourierVelocityField,
) -> Enstrophy:
    vorticity_hat = operators.curl_hat(operators.project(velocity_hat))
    return 0.5 * operators.energy_inner_product(vorticity_hat, vorticity_hat)


def _kinetic_energy(
    operators: SpectralOperators,
    velocity_hat: FourierVelocityField,
) -> KineticEnergy:
    projected = operators.project(velocity_hat)
    return 0.5 * operators.energy_inner_product(projected, projected)


def _normalize_enstrophy(
    operators: SpectralOperators,
    velocity_hat: FourierVelocityField,
    target: Enstrophy,
) -> FourierVelocityField:
    current = _enstrophy(operators, velocity_hat)
    return _as_canonical_field(operators.project(sqrt(target / current) * velocity_hat))


def build_g2_fixture_members(config: G2GradientOracleConfig) -> G2FieldMembers:
    operators = SpectralOperators(config.integrations[-1])
    shear = unit_shear_hat(operators)
    nonlinear_initial = normalized_mode_network_hat(
        minimal_connected_rank_three_family(
            config.integrations[-1],
            config.nonlinear_initial_parameters,
        )
    )
    nonlinear_direction = normalized_mode_network_hat(
        minimal_connected_rank_three_family(
            config.integrations[-1],
            config.nonlinear_direction_parameters,
        )
    )
    normalized_initial = _normalize_enstrophy(
        operators,
        nonlinear_initial,
        config.target_initial_enstrophy,
    )
    normalized_direction = _normalize_enstrophy(
        operators,
        nonlinear_direction,
        config.target_initial_enstrophy,
    )
    return (
        ("nonlinear_direction_hat", normalized_direction),
        ("nonlinear_initial_hat", normalized_initial),
        ("shear_direction_hat", shear.copy()),
        ("shear_initial_hat", shear),
    )


def _integrate_state_and_tangent(
    config: G2IntegrationConfig,
    initial: FourierVelocityField,
    direction: FourierVelocityField,
) -> tuple[FourierVelocityField, FourierVelocityField]:
    integrator = FixedStepIntegratingFactorRK4(config)
    state = initial.copy()
    tangent = direction.copy()
    for _ in range(config.step_count):
        (state, tangent), _ = integrator.step_with_tangent(state, tangent)
    return _as_canonical_field(state), _as_canonical_field(tangent)


def _integrate_state(
    config: G2IntegrationConfig,
    initial: FourierVelocityField,
) -> FourierVelocityField:
    integrator = FixedStepIntegratingFactorRK4(config)
    state = initial.copy()
    for _ in range(config.step_count):
        state = integrator.step(state)
    return _as_canonical_field(state)


def build_g2_terminal_members(
    config: G2GradientOracleConfig,
    fixture_members: G2FieldMembers,
) -> G2FieldMembers:
    fixtures = dict(fixture_members)
    nonlinear_pairs = tuple(
        _integrate_state_and_tangent(
            integration,
            fixtures["nonlinear_initial_hat"],
            fixtures["nonlinear_direction_hat"],
        )
        for integration in config.integrations
    )
    shear_pairs = tuple(
        _integrate_state_and_tangent(
            integration,
            fixtures["shear_initial_hat"],
            fixtures["shear_direction_hat"],
        )
        for integration in config.integrations
    )
    finest = config.integrations[-1]
    minus = tuple(
        _integrate_state(
            finest,
            fixtures["nonlinear_initial_hat"] - epsilon * fixtures["nonlinear_direction_hat"],
        )
        for epsilon in config.finite_difference_epsilons
    )
    plus = tuple(
        _integrate_state(
            finest,
            fixtures["nonlinear_initial_hat"] + epsilon * fixtures["nonlinear_direction_hat"],
        )
        for epsilon in config.finite_difference_epsilons
    )
    fields = (
        *minus,
        *plus,
        *(pair[0] for pair in nonlinear_pairs),
        *(pair[1] for pair in nonlinear_pairs),
        *(pair[0] for pair in shear_pairs),
        *(pair[1] for pair in shear_pairs),
    )
    return tuple(zip(G2_TERMINAL_MEMBER_NAMES, fields, strict=True))


def _field_norm(
    operators: SpectralOperators,
    field: FourierVelocityField,
) -> DerivativeMagnitude:
    return sqrt(operators.volume * float(np.sum(np.abs(field) ** 2)))


def _field_relative_error(
    operators: SpectralOperators,
    left: FourierVelocityField,
    right: FourierVelocityField,
) -> DerivativeRelativeError:
    return _field_norm(operators, left - right) / max(
        _field_norm(operators, left),
        _field_norm(operators, right),
        1.0e-30,
    )


def _exact_field_relative_error(
    operators: SpectralOperators,
    actual: FourierVelocityField,
    exact: FourierVelocityField,
) -> InvariantError:
    return _field_norm(operators, actual - exact) / max(
        _field_norm(operators, exact),
        1.0e-30,
    )


def _terminal_relative_differences(
    operators: SpectralOperators,
    fields: tuple[FourierVelocityField, FourierVelocityField, FourierVelocityField],
) -> tuple[InvariantError, InvariantError]:
    scale = max(*(_field_norm(operators, field) for field in fields), 1.0e-30)
    return (
        _field_norm(operators, fields[0] - fields[1]) / scale,
        _field_norm(operators, fields[1] - fields[2]) / scale,
    )


def _is_bitwise_positive_zero(coefficients: FourierVelocityField) -> GatePassedFlag:
    canonical = np.ascontiguousarray(coefficients, dtype=ARCHIVE_DTYPE)
    canonical_bytes = canonical.tobytes(order="C")
    positive_zero_bytes = np.zeros_like(canonical).tobytes(order="C")
    return canonical_bytes == positive_zero_bytes


def _structural_evidence(
    operators: SpectralOperators,
    member_name: NonblankText,
    field: FourierVelocityField,
) -> G2StructuralEvidence:
    divergence_numerator_norm, divergence_denominator_norm = operators.registered_divergence_norms(
        field
    )
    divergence = divergence_numerator_norm / max(divergence_denominator_norm, 1.0e-30)
    physical = np.fft.ifftn(field, axes=(-3, -2, -1)) * operators.grid_size**3
    hermitian = float(np.max(np.abs(physical.imag))) / max(
        float(np.max(np.abs(physical.real))),
        1.0e-30,
    )
    zero_mean = float(np.max(np.abs(field[:, 0, 0, 0])))
    outside_mask = float(np.max(np.abs(field[:, ~operators.dealias_mask])))
    zero_mean_exact = _is_bitwise_positive_zero(field[:, 0, 0, 0])
    outside_mask_exact = _is_bitwise_positive_zero(field[:, ~operators.dealias_mask])
    measurements = G2StructuralMeasurements(
        divergence_numerator_norm=divergence_numerator_norm,
        divergence_denominator_norm=divergence_denominator_norm,
        divergence_relative_error=divergence,
        hermitian_relative_error=hermitian,
        zero_mean_maximum=zero_mean,
        outside_mask_maximum=outside_mask,
        zero_mean_exact=zero_mean_exact,
        outside_mask_exact=outside_mask_exact,
    )
    return G2StructuralEvidence.from_values(
        member_name,
        _field_norm(operators, field),
        measurements,
    )


def _jvp_evidence(
    operators: SpectralOperators,
    initial: FourierVelocityField,
    direction: FourierVelocityField,
) -> G2NonlinearJvpEvidence:
    tangent = operators.linearized_nonlinear_hat(initial, direction)
    polarization = operators.nonlinear_hat(initial + direction) - operators.nonlinear_hat(
        initial - direction
    )
    polarization_error = _field_relative_error(operators, polarization, 2.0 * tangent)
    sweep = tuple(
        G2EpsilonJvpEvidence.from_error(
            epsilon,
            _field_relative_error(
                operators,
                (
                    operators.nonlinear_hat(initial + epsilon * direction)
                    - operators.nonlinear_hat(initial - epsilon * direction)
                )
                / (2.0 * epsilon),
                tangent,
            ),
        )
        for epsilon in G2_EPSILONS
    )
    return G2NonlinearJvpEvidence.from_errors(
        polarization_error,
        (sweep[0], sweep[1], sweep[2], sweep[3], sweep[4]),
    )


def _identity_evidence(
    operators: SpectralOperators,
    fixture_id: Literal["unit_shear", "nonlinear_rank_three"],
    state: FourierVelocityField,
    tangent: FourierVelocityField,
) -> G2DerivativeIdentityEvidence:
    curl_state = operators.curl_hat(state)
    curl_tangent = operators.curl_hat(tangent)
    curl_pairing = operators.energy_inner_product(curl_state, curl_tangent)
    negative_laplacian = operators.wave_number_squared * state
    negative_pairing = operators.energy_inner_product(negative_laplacian, tangent)
    positive_pairing = operators.energy_inner_product(-negative_laplacian, tangent)
    return G2DerivativeIdentityEvidence.from_pairings(
        fixture_id,
        curl_pairing,
        negative_pairing,
        positive_pairing,
    )


def build_g2_scientific_evidence(
    config: G2GradientOracleConfig,
    fixture_members: G2FieldMembers,
    terminal_members: G2FieldMembers,
) -> _G2ScientificEvidence:
    fixtures = dict(fixture_members)
    terminals = dict(terminal_members)
    operators = SpectralOperators(config.integrations[-1])
    shear_fixture = G2FixtureEvidence.from_values(
        "unit_shear",
        _kinetic_energy(operators, fixtures["shear_initial_hat"]),
        _enstrophy(operators, fixtures["shear_initial_hat"]),
        _enstrophy(operators, fixtures["shear_direction_hat"]),
    )
    nonlinear_fixture = G2FixtureEvidence.from_values(
        "nonlinear_rank_three",
        _kinetic_energy(operators, fixtures["nonlinear_initial_hat"]),
        _enstrophy(operators, fixtures["nonlinear_initial_hat"]),
        _enstrophy(operators, fixtures["nonlinear_direction_hat"]),
    )
    all_members = (*fixture_members, *terminal_members)
    structures = tuple(_structural_evidence(operators, name, field) for name, field in all_members)
    decay = exp(-G2_VISCOSITY * tau**2 * 0.02)
    shear_exact = decay * fixtures["shear_initial_hat"]
    shear_state_errors = tuple(
        _exact_field_relative_error(operators, terminals[name], shear_exact)
        for name in (
            "shear_state_dt_5e_4",
            "shear_state_dt_2p5e_4",
            "shear_state_dt_1p25e_4",
        )
    )
    shear_tangent_errors = tuple(
        _exact_field_relative_error(operators, terminals[name], shear_exact)
        for name in (
            "shear_tangent_dt_5e_4",
            "shear_tangent_dt_2p5e_4",
            "shear_tangent_dt_1p25e_4",
        )
    )
    nonlinear_states = tuple(
        terminals[name]
        for name in (
            "nonlinear_state_dt_5e_4",
            "nonlinear_state_dt_2p5e_4",
            "nonlinear_state_dt_1p25e_4",
        )
    )
    nonlinear_tangents = tuple(
        terminals[name]
        for name in (
            "nonlinear_tangent_dt_5e_4",
            "nonlinear_tangent_dt_2p5e_4",
            "nonlinear_tangent_dt_1p25e_4",
        )
    )
    finest_state = nonlinear_states[-1]
    finest_tangent = nonlinear_tangents[-1]
    tangent_derivative = operators.energy_inner_product(
        operators.curl_hat(finest_state),
        operators.curl_hat(finest_tangent),
    )
    terminal_enstrophy = _enstrophy(operators, finest_state)
    minus_names = G2_TERMINAL_MEMBER_NAMES[:5]
    plus_names = G2_TERMINAL_MEMBER_NAMES[5:10]
    derivatives = tuple(
        G2SignedDerivativeEvidence.from_values(
            epsilon,
            _enstrophy(operators, terminals[minus_name]),
            _enstrophy(operators, terminals[plus_name]),
            tangent_derivative,
            terminal_enstrophy,
        )
        for epsilon, minus_name, plus_name in zip(
            config.finite_difference_epsilons,
            minus_names,
            plus_names,
            strict=True,
        )
    )
    return _G2ScientificEvidence(
        fixtures=(shear_fixture, nonlinear_fixture),
        structures=structures,
        exact_refinements=(
            G2ExactReferenceEvidence.from_errors(
                G2TangentQuantity.STATE,
                (shear_state_errors[0], shear_state_errors[1], shear_state_errors[2]),
            ),
            G2ExactReferenceEvidence.from_errors(
                G2TangentQuantity.TANGENT,
                (shear_tangent_errors[0], shear_tangent_errors[1], shear_tangent_errors[2]),
            ),
        ),
        nonlinear_refinements=(
            G2TerminalDifferenceEvidence.from_differences(
                G2TangentQuantity.STATE,
                _terminal_relative_differences(
                    operators,
                    (nonlinear_states[0], nonlinear_states[1], nonlinear_states[2]),
                ),
            ),
            G2TerminalDifferenceEvidence.from_differences(
                G2TangentQuantity.TANGENT,
                _terminal_relative_differences(
                    operators,
                    (
                        nonlinear_tangents[0],
                        nonlinear_tangents[1],
                        nonlinear_tangents[2],
                    ),
                ),
            ),
        ),
        nonlinear_jvp=_jvp_evidence(
            operators,
            fixtures["nonlinear_initial_hat"],
            fixtures["nonlinear_direction_hat"],
        ),
        derivatives=(
            derivatives[0],
            derivatives[1],
            derivatives[2],
            derivatives[3],
            derivatives[4],
        ),
        identities=(
            _identity_evidence(
                operators,
                "unit_shear",
                terminals["shear_state_dt_1p25e_4"],
                terminals["shear_tangent_dt_1p25e_4"],
            ),
            _identity_evidence(
                operators,
                "nonlinear_rank_three",
                finest_state,
                finest_tangent,
            ),
        ),
    )


def sha256_file(path: EvidenceDirectory) -> Sha256Digest:
    digest = sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(HASH_CHUNK_SIZE):
            digest.update(chunk)
    return digest.hexdigest()


def _member_digest(field: FourierVelocityField) -> Sha256Digest:
    return sha256(field.tobytes(order="C")).hexdigest()


def _write_array_member(
    archive: ZipFile,
    name: NonblankText,
    field: FourierVelocityField,
) -> None:
    member = ZipInfo(f"{name}.npy", date_time=ZIP_MEMBER_TIMESTAMP)
    member.compress_type = ZIP_STORED
    member.create_system = 3
    member.external_attr = ZIP_EXTERNAL_ATTRIBUTES
    with archive.open(member, mode="w", force_zip64=True) as destination:
        np.save(destination, field, allow_pickle=False)


def write_canonical_g2_archive(
    path: EvidenceDirectory,
    role: Literal["fixtures", "terminals"],
    artifact_path: ArtifactPath,
    members: G2FieldMembers,
) -> G2ArchiveEvidence:
    expected_names = G2_FIXTURE_MEMBER_NAMES if role == "fixtures" else G2_TERMINAL_MEMBER_NAMES
    if tuple(name for name, _ in members) != expected_names:
        raise ValueError("Gate 8A archive writer received a noncanonical member order")
    if path.exists() or path.is_symlink():
        raise FileExistsError(f"Gate 8A archive already exists: {path}")
    if any(
        field.shape != (3, G2_GRID_SIZE, G2_GRID_SIZE, G2_GRID_SIZE)
        or field.dtype.str != "<c16"
        or not field.flags.c_contiguous
        for _, field in members
    ):
        raise ValueError("Gate 8A archive field shape, dtype, endian, or layout drifted")
    archive_members = []
    with ZipFile(path, mode="x", compression=ZIP_STORED, allowZip64=True) as archive:
        for name, field in members:
            _write_array_member(archive, name, field)
            archive_members.append(
                G2ArchiveMember(
                    name=name,
                    shape=(3, 32, 32, 32),
                    dtype="<c16",
                    layout=ARCHIVE_LAYOUT,
                    index_order=ARCHIVE_INDEX_ORDER,
                    byte_sha256=_member_digest(field),
                )
            )
    with path.open("rb") as handle:
        os.fsync(handle.fileno())
    return G2ArchiveEvidence(
        role=role,
        path=artifact_path,
        archive_format=ARCHIVE_FORMAT,
        sha256=sha256_file(path),
        members=tuple(archive_members),
    )


def read_and_verify_g2_archive(
    evidence: G2ArchiveEvidence,
    path: EvidenceDirectory,
) -> G2FieldMembers:
    if path.is_symlink() or not path.is_file() or sha256_file(path) != evidence.sha256:
        raise RuntimeError("Gate 8A archive digest or file identity drifted")
    expected_zip_names = tuple(f"{member.name}.npy" for member in evidence.members)
    with ZipFile(path, mode="r") as raw_archive:
        archive_members = tuple(raw_archive.infolist())
        if tuple(member.filename for member in archive_members) != expected_zip_names:
            raise RuntimeError("Gate 8A archive ZIP member order drifted")
        if raw_archive.comment or any(
            member.compress_type != ZIP_STORED
            or member.date_time != ZIP_MEMBER_TIMESTAMP
            or member.create_system != 3
            or member.external_attr != ZIP_EXTERNAL_ATTRIBUTES
            or member.create_version != ZIP64_VERSION
            or member.extract_version != ZIP64_VERSION
            or member.flag_bits != 0
            or member.extra
            or member.comment
            or member.internal_attr != 0
            for member in archive_members
        ):
            raise RuntimeError("Gate 8A archive ZIP metadata drifted")
    loaded_members = []
    with np.load(path, allow_pickle=False) as archive:
        if tuple(archive.files) != tuple(member.name for member in evidence.members):
            raise RuntimeError("Gate 8A archive NumPy member order drifted")
        for member in evidence.members:
            field = archive[member.name]
            if (
                field.shape != member.shape
                or field.dtype.str != member.dtype
                or not field.flags.c_contiguous
                or _member_digest(field) != member.byte_sha256
            ):
                raise RuntimeError("Gate 8A archive member schema or coefficient digest drifted")
            loaded_members.append((member.name, field.copy()))
    canonical_bytes = BytesIO()
    with ZipFile(canonical_bytes, mode="w", compression=ZIP_STORED, allowZip64=True) as archive:
        for name, field in loaded_members:
            _write_array_member(archive, name, field)
    if sha256(canonical_bytes.getvalue()).hexdigest() != evidence.sha256:
        raise RuntimeError("Gate 8A archive is not the canonical byte representation")
    return tuple(loaded_members)


def _git_output(arguments: tuple[NonblankText, ...]) -> CommandOutput:
    completed = subprocess.run(
        ("git", *arguments),
        cwd=PROJECT_ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    return completed.stdout


def _regular_file_digest(path: ArtifactPath) -> G2FileDigest:
    actual = PROJECT_ROOT.joinpath(*PurePosixPath(path).parts)
    if actual.is_symlink() or not actual.is_file():
        raise FileNotFoundError(f"Gate 8A source dependency is not a regular file: {actual}")
    return G2FileDigest(path=path, sha256=sha256_file(actual))


def _git_status() -> G2GitStatusSnapshot:
    completed = subprocess.run(
        ("git", "status", "--porcelain=v1", "-z", "--untracked-files=all"),
        cwd=PROJECT_ROOT,
        check=True,
        capture_output=True,
    )
    payload = completed.stdout.decode("utf-8", errors="surrogateescape")
    return G2GitStatusSnapshot.from_porcelain_v1_z(payload)


def _source_snapshot() -> _G2SourceSnapshot:
    git_status = _git_status()
    dirty_paths = tuple(sorted({path for entry in git_status.entries for path in entry.paths()}))
    return _G2SourceSnapshot(
        git_revision=_git_output(("rev-parse", "HEAD")).strip(),
        branch_or_detached=_git_output(("rev-parse", "--abbrev-ref", "HEAD")).strip(),
        tags=tuple(sorted(filter(None, _git_output(("tag", "--points-at", "HEAD")).splitlines()))),
        git_status=git_status,
        dirty_paths=dirty_paths,
        source_closure=tuple(_regular_file_digest(path) for path in G2_SOURCE_CLOSURE_PATHS),
    )


def _is_package_bytecode(path: G2GitStatusPath) -> GatePassedFlag:
    parts = PurePosixPath(path).parts
    return "__pycache__" in parts or path.endswith(".pyc")


def require_clean_g2_source_closure(snapshot: _G2SourceSnapshot) -> GatePassedFlag:
    closure_paths = tuple(item.path for item in snapshot.source_closure)
    if closure_paths != G2_SOURCE_CLOSURE_PATHS:
        raise RuntimeError("Gate 8A source closure membership or order drifted")
    authoritative_dirty = {path for path in snapshot.dirty_paths if not _is_package_bytecode(path)}
    if authoritative_dirty.intersection(G2_SOURCE_CLOSURE_PATHS):
        raise RuntimeError("Gate 8A runtime dependency differs from the committed revision")
    return True


def require_frozen_g2_source_locks(snapshot: _G2SourceSnapshot) -> GatePassedFlag:
    source_by_path = {item.path: item.sha256 for item in snapshot.source_closure}
    primary_locks = tuple((path, digest) for _, path, digest in G2_SOURCE_LOCKS)
    if any(
        source_by_path.get(path) != expected_digest
        for path, expected_digest in (*primary_locks, *G2_RUNTIME_SOURCE_LOCKS)
    ):
        raise RuntimeError("Gate 8A frozen source lock failed before numerical execution")
    return True


def require_unchanged_g2_source_state(
    preflight: _G2SourceSnapshot,
    current: _G2SourceSnapshot,
    owned_paths: tuple[ArtifactPath, ...],
) -> GatePassedFlag:
    if (
        current.git_revision != preflight.git_revision
        or current.branch_or_detached != preflight.branch_or_detached
        or current.tags != preflight.tags
        or current.source_closure != preflight.source_closure
        or current.git_status.excluding(owned_paths) != preflight.git_status.excluding(owned_paths)
    ):
        raise RuntimeError("source checkout changed during Gate 8A execution")
    return True


def require_frozen_g2_runtime_environment() -> GatePassedFlag:
    frozen_values = tuple("1" for _ in NUMERICAL_THREAD_ENVIRONMENT)
    live_values = tuple(os.environ.get(name) for name in NUMERICAL_THREAD_ENVIRONMENT)
    if (
        NUMPY_IMPORTED_BEFORE_PACKAGE
        or NUMERICAL_THREAD_VALUES_BEFORE_PACKAGE_NUMPY != frozen_values
        or live_values != frozen_values
        or os.environ.get("PYTHONDONTWRITEBYTECODE") != "1"
        or os.environ.get("PYTHONPYCACHEPREFIX") != str(PYCACHE_PREFIX)
        or PYCACHE_PREFIX.exists()
        or PYCACHE_PREFIX.is_symlink()
    ):
        raise RuntimeError("Gate 8A production runtime environment is not frozen")
    return True


def _observed_process() -> G2ProcessEvidence:
    uv_executable = os.environ.get("UV")
    uv_run_recursion_depth = os.environ.get("UV_RUN_RECURSION_DEPTH")
    if uv_executable is None or uv_run_recursion_depth != UV_RUN_RECURSION_DEPTH:
        raise RuntimeError("Gate 8A uv launcher observation is incomplete")
    return G2ProcessEvidence(
        working_directory=Path.cwd().resolve().as_posix(),
        python_executable=sys.executable,
        original_argv=tuple(sys.orig_argv),
        process_argv=tuple(sys.argv),
        uv_executable=uv_executable,
        uv_run_recursion_depth=UV_RUN_RECURSION_DEPTH,
    )


def require_frozen_g2_invocation(
    output_directory: EvidenceDirectory,
    process: G2ProcessEvidence,
) -> GatePassedFlag:
    expected_arguments = ("--output-directory", G2_CANONICAL_CHECKPOINT)
    expected_original_arguments = ("-m", G2_MODULE_NAME, *expected_arguments)
    if (
        output_directory != Path(G2_CANONICAL_CHECKPOINT)
        or process.working_directory != PROJECT_ROOT.resolve().as_posix()
        or process.original_argv[1:] != expected_original_arguments
        or process.process_argv[1:] != expected_arguments
        or Path(process.original_argv[0]).resolve() != Path(process.python_executable).resolve()
        or Path(process.uv_executable).name != "uv"
    ):
        raise RuntimeError("Gate 8A production invocation is not frozen")
    return True


def _write_text_file(path: EvidenceDirectory, content: NonblankText) -> None:
    with path.open("x", encoding="utf-8") as handle:
        handle.write(content)
        handle.flush()
        os.fsync(handle.fileno())


def _frozen_environment() -> tuple[
    G2EnvironmentValue,
    G2EnvironmentValue,
    G2EnvironmentValue,
    G2EnvironmentValue,
    G2EnvironmentValue,
    G2EnvironmentValue,
]:
    return (
        G2EnvironmentValue(name="OPENBLAS_NUM_THREADS", value="1"),
        G2EnvironmentValue(name="OMP_NUM_THREADS", value="1"),
        G2EnvironmentValue(name="MKL_NUM_THREADS", value="1"),
        G2EnvironmentValue(name="NUMEXPR_NUM_THREADS", value="1"),
        G2EnvironmentValue(name="PYTHONDONTWRITEBYTECODE", value="1"),
        G2EnvironmentValue(name="PYTHONPYCACHEPREFIX", value=str(PYCACHE_PREFIX)),
    )


def _build_attempt_marker(
    checkpoint: ArtifactPath,
    started_at: AwareTimestamp,
    process: G2ProcessEvidence,
) -> G2AttemptMarker:
    return G2AttemptMarker(
        schema_version="g2-gradient-oracle-attempt-v3",
        run_id=G2_RUN_ID,
        checkpoint_artifact_directory=checkpoint,
        started_at=started_at,
        process=process,
        environment=_frozen_environment(),
    )


def create_g2_attempt_marker(
    path: EvidenceDirectory,
    marker: G2AttemptMarker,
) -> G2SupportArtifact:
    descriptor = os.open(
        path,
        os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
        0o600,
    )
    with os.fdopen(descriptor, mode="w", encoding="utf-8") as handle:
        handle.write(marker.model_dump_json(indent=2) + "\n")
        handle.flush()
        os.fsync(handle.fileno())
    replayed = G2AttemptMarker.model_validate_json(
        path.read_text(encoding="utf-8"),
        strict=True,
    )
    if replayed != marker:
        raise RuntimeError("strict Gate 8A attempt-marker replay changed the marker")
    _fsync_directory(path.parent)
    return G2SupportArtifact(
        role="attempt_marker",
        path=G2_ATTEMPT_MARKER_PATH,
        sha256=sha256_file(path),
    )


def _ledger_boolean(value: GatePassedFlag) -> G2LedgerRowValue:
    return "true" if value else "false"


def _ledger_row(
    row_id: G2LedgerRowId,
    passed: GatePassedFlag,
    margin: NumericalMargin | None,
) -> G2LedgerRow:
    return G2LedgerRow(row_id=row_id, value=_ledger_boolean(passed), margin=margin)


def build_g2_ledger_document(
    scientific: _G2ScientificEvidence,
    verdict: G2GateVerdict,
    status: G2RunStatus,
) -> G2LedgerDocument:
    if status is G2RunStatus.INFRASTRUCTURE_FAILURE:
        raise ValueError("Gate 8A ledger cannot represent an infrastructure failure")
    status_value: G2LedgerRowValue = "passed" if status is G2RunStatus.PASSED else "failed"
    rows = [
        *(
            _ledger_row(f"fixture:{item.fixture_id}", item.passed, item.gate_margin)
            for item in scientific.fixtures
        ),
        *(
            _ledger_row(f"structure:{item.member_name}", item.passed, item.gate_margin)
            for item in scientific.structures
        ),
        *(
            _ledger_row(
                f"refinement:{item.fixture_id}:{item.quantity.value}",
                item.passed,
                item.gate_margin,
            )
            for item in (*scientific.exact_refinements, *scientific.nonlinear_refinements)
        ),
        _ledger_row(
            "nonlinear_jvp:polarization",
            scientific.nonlinear_jvp.polarization_gate_margin > 0.0,
            scientific.nonlinear_jvp.polarization_gate_margin,
        ),
        *(
            _ledger_row(
                f"nonlinear_jvp:epsilon:{item.epsilon:.17g}",
                item.passed,
                item.gate_margin,
            )
            for item in scientific.nonlinear_jvp.epsilon_sweep
        ),
        _ledger_row("nonlinear_jvp:aggregate", scientific.nonlinear_jvp.passed, None),
        *(
            _ledger_row(
                f"derivative:{item.epsilon:.17g}",
                item.passed,
                item.gate_margin,
            )
            for item in scientific.derivatives
        ),
        *(
            _ledger_row(f"identity:{item.fixture_id}", item.passed, item.gate_margin)
            for item in scientific.identities
        ),
        _ledger_row(
            "identity:unit_shear:exact",
            scientific.identities[0].shear_gate_passed,
            scientific.identities[0].shear_gate_margin,
        ),
        *(
            _ledger_row(
                f"identity:{item.fixture_id}:curl_negative_laplacian",
                item.curl_negative_laplacian_gate_passed,
                item.curl_negative_laplacian_gate_margin,
            )
            for item in scientific.identities
        ),
        *(
            _ledger_row(
                f"identity:{item.fixture_id}:positive_laplacian",
                item.positive_laplacian_gate_passed,
                item.positive_laplacian_gate_margin,
            )
            for item in scientific.identities
        ),
        _ledger_row("verdict:source_locks", verdict.source_locks, None),
        _ledger_row(
            "verdict:unit_shear_normalization",
            verdict.unit_shear_normalization,
            None,
        ),
        _ledger_row(
            "verdict:nonlinear_normalization",
            verdict.nonlinear_normalization,
            None,
        ),
        _ledger_row("verdict:structural_invariants", verdict.structural_invariants, None),
        _ledger_row("verdict:nonlinear_jvp", verdict.nonlinear_jvp, None),
        _ledger_row("verdict:shear_forward", verdict.shear_forward, None),
        _ledger_row("verdict:shear_tangent", verdict.shear_tangent, None),
        _ledger_row("verdict:nonlinear_state", verdict.nonlinear_state, None),
        _ledger_row("verdict:nonlinear_tangent", verdict.nonlinear_tangent, None),
        _ledger_row("verdict:primary_derivative", verdict.primary_derivative, None),
        _ledger_row("verdict:epsilon_adjacency", verdict.epsilon_adjacency, None),
        _ledger_row("verdict:shear_derivative", verdict.shear_derivative, None),
        _ledger_row(
            "verdict:curl_negative_laplacian",
            verdict.curl_negative_laplacian,
            None,
        ),
        _ledger_row(
            "verdict:positive_laplacian_rejected",
            verdict.positive_laplacian_rejected,
            None,
        ),
        _ledger_row("verdict:numerical_gate_margins", verdict.numerical_gate_margins, None),
        _ledger_row("verdict:archive_links_complete", verdict.archive_links_complete, None),
        _ledger_row("verdict:passed", verdict.passed, None),
        G2LedgerRow(row_id="report:status", value=status_value, margin=None),
    ]
    return G2LedgerDocument(
        schema_version="g2-gradient-oracle-ledger-v3",
        rows=tuple(rows),
    )


def render_g2_ledger(document: G2LedgerDocument) -> NonblankText:
    lines: list[NonblankText] = [
        f"# {document.schema_version}",
        "",
        "| row_id | value | margin |",
        "|---|---:|---:|",
    ]
    for row in document.rows:
        margin = "null" if row.margin is None else f"{row.margin:.17g}"
        lines.append(f"| {row.row_id} | {row.value} | {margin} |")
    return "\n".join(lines) + "\n"


def _write_ledger(path: EvidenceDirectory, document: G2LedgerDocument) -> None:
    _write_text_file(path, render_g2_ledger(document))


def _artifact_path(
    checkpoint: ArtifactPath,
    filename: NonblankText,
) -> ArtifactPath:
    return f"{checkpoint}/{filename}"


def _build_provenance(provenance_input: _G2ProvenanceInput) -> G2Provenance:
    environment = _frozen_environment()
    replay_command = (
        "OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 "
        "NUMEXPR_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 "
        f"PYTHONPYCACHEPREFIX={PYCACHE_PREFIX} "
        "uv run python -m ns_persistence.experiments.g2_gradient_oracle "
        f"--output-directory {provenance_input.checkpoint}"
    )
    return G2Provenance(
        checkpoint_run_id=G2_RUN_ID,
        checkpoint_artifact_directory=provenance_input.checkpoint,
        timestamp=provenance_input.timestamp,
        git_revision=provenance_input.preflight.git_revision,
        branch_or_detached=provenance_input.preflight.branch_or_detached,
        tags=provenance_input.preflight.tags,
        preflight_git_status=provenance_input.preflight.git_status,
        prepublication_git_status=provenance_input.prepublication.git_status,
        staging_artifact_directory=provenance_input.staging,
        dirty_paths=provenance_input.preflight.dirty_paths,
        python_version=platform.python_version(),
        numpy_version=np.__version__,
        pydantic_version=pydantic.__version__,
        project_version=version("ns-persistence"),
        requested_worker_count=1,
        worker_count=1,
        replay_command=replay_command,
        process=provenance_input.process,
        environment=environment,
        source_closure=provenance_input.preflight.source_closure,
        artifacts=provenance_input.artifacts,
    )


def _derive_verdict(
    scientific: _G2ScientificEvidence,
    source_snapshot: _G2SourceSnapshot,
    archives: tuple[G2ArchiveEvidence, G2ArchiveEvidence],
    sources: tuple[G2SourceLock, G2SourceLock],
    archive_artifacts: tuple[G2SupportArtifact, G2SupportArtifact],
) -> G2GateVerdict:
    source_by_path = {item.path: item.sha256 for item in source_snapshot.source_closure}
    source_locks = all(source_by_path.get(item.path) == item.sha256 for item in sources) and all(
        source_by_path.get(path) == digest for path, digest in G2_RUNTIME_SOURCE_LOCKS
    )
    archive_links_complete = (
        tuple(item.role for item in archive_artifacts) == ("fixtures", "terminals")
        and tuple(item.path for item in archive_artifacts) == tuple(item.path for item in archives)
        and tuple(item.sha256 for item in archive_artifacts)
        == tuple(item.sha256 for item in archives)
    )
    primary = scientific.derivatives[G2_EPSILONS.index(G2_PRIMARY_EPSILON)]
    adjacency = scientific.derivatives[1].passed or scientific.derivatives[3].passed
    shear_derivative = scientific.identities[0].shear_gate_passed
    curl_negative_laplacian = all(
        item.curl_negative_laplacian_gate_passed for item in scientific.identities
    )
    positive_laplacian_rejected = all(
        item.positive_laplacian_gate_passed for item in scientific.identities
    )
    margins = (
        *(item.gate_margin for item in scientific.fixtures),
        *(item.gate_margin for item in scientific.structures),
        *(item.gate_margin for item in scientific.exact_refinements),
        *(item.gate_margin for item in scientific.nonlinear_refinements),
        scientific.nonlinear_jvp.polarization_gate_margin,
        *(item.gate_margin for item in scientific.nonlinear_jvp.epsilon_sweep),
        required_signed_derivative_gate_margin(scientific.derivatives),
        *(item.gate_margin for item in scientific.identities),
    )
    numerical_margins = all(margin > 0.0 for margin in margins)
    components = (
        source_locks,
        scientific.fixtures[0].passed,
        scientific.fixtures[1].passed,
        all(item.passed for item in scientific.structures),
        scientific.nonlinear_jvp.passed,
        scientific.exact_refinements[0].passed,
        scientific.exact_refinements[1].passed,
        scientific.nonlinear_refinements[0].passed,
        scientific.nonlinear_refinements[1].passed,
        primary.passed,
        adjacency,
        shear_derivative,
        curl_negative_laplacian,
        positive_laplacian_rejected,
        numerical_margins,
        archive_links_complete,
    )
    return G2GateVerdict(
        source_locks=source_locks,
        unit_shear_normalization=scientific.fixtures[0].passed,
        nonlinear_normalization=scientific.fixtures[1].passed,
        structural_invariants=all(item.passed for item in scientific.structures),
        nonlinear_jvp=scientific.nonlinear_jvp.passed,
        shear_forward=scientific.exact_refinements[0].passed,
        shear_tangent=scientific.exact_refinements[1].passed,
        nonlinear_state=scientific.nonlinear_refinements[0].passed,
        nonlinear_tangent=scientific.nonlinear_refinements[1].passed,
        primary_derivative=primary.passed,
        epsilon_adjacency=adjacency,
        shear_derivative=shear_derivative,
        curl_negative_laplacian=curl_negative_laplacian,
        positive_laplacian_rejected=positive_laplacian_rejected,
        numerical_gate_margins=numerical_margins,
        archive_links_complete=archive_links_complete,
        passed=all(components),
    )


def _scope() -> G2Scope:
    return G2Scope(
        claim="terminal-enstrophy tangent derivative on frozen Gate 8A fixtures",
        evidence_level="E2",
        clay_door="none",
        classification="calibration",
        equation="unforced 3D incompressible Navier-Stokes",
        domain="periodic unit cube [0,1)^3",
        derivative="exact tangent of strict-dealiased fixed-step IFRK4 map",
        adjoint_certified=False,
        optimizer_certified=False,
        scaling_reproduced=False,
        continuum_theorem_proved=False,
        clay_problem_solved=False,
    )


def _sources() -> tuple[G2SourceLock, G2SourceLock]:
    return (
        G2SourceLock(
            source_id=G2_SOURCE_LOCKS[0][0],
            path=G2_SOURCE_LOCKS[0][1],
            sha256=G2_SOURCE_LOCKS[0][2],
        ),
        G2SourceLock(
            source_id=G2_SOURCE_LOCKS[1][0],
            path=G2_SOURCE_LOCKS[1][1],
            sha256=G2_SOURCE_LOCKS[1][2],
        ),
    )


def _semantic_match(left: object, right: object) -> GatePassedFlag:
    if isinstance(left, float) and isinstance(right, float):
        return abs(left - right) <= G2_SEMANTIC_REPORT_REPLAY_RELATIVE_TOLERANCE * max(
            abs(left),
            abs(right),
            1.0e-30,
        )
    if isinstance(left, dict) and isinstance(right, dict):
        return left.keys() == right.keys() and all(
            _semantic_match(left[key], right[key]) for key in left
        )
    if isinstance(left, (list, tuple)) and isinstance(right, (list, tuple)):
        return len(left) == len(right) and all(
            _semantic_match(left_item, right_item)
            for left_item, right_item in zip(left, right, strict=True)
        )
    return left == right


def _require_exact_replayed_members(
    retained: G2FieldMembers,
    reconstructed: G2FieldMembers,
    archive_role: Literal["fixture", "terminal"],
) -> None:
    retained_names = tuple(name for name, _ in retained)
    reconstructed_names = tuple(name for name, _ in reconstructed)
    if retained_names != reconstructed_names:
        raise RuntimeError(f"Gate 8A {archive_role} coefficient replay drifted")
    for (_, retained_field), (_, reconstructed_field) in zip(
        retained,
        reconstructed,
        strict=True,
    ):
        exact_layout = (
            retained_field.shape == reconstructed_field.shape
            and retained_field.dtype.str == reconstructed_field.dtype.str
            and retained_field.flags.c_contiguous
            and reconstructed_field.flags.c_contiguous
        )
        if not exact_layout or retained_field.tobytes(order="C") != reconstructed_field.tobytes(
            order="C"
        ):
            raise RuntimeError(f"Gate 8A {archive_role} coefficient replay drifted")


def _require_frozen_g2_replay_runtime(provenance: G2Provenance) -> GatePassedFlag:
    frozen_thread_values = tuple("1" for _ in NUMERICAL_THREAD_ENVIRONMENT)
    live_thread_values = tuple(os.environ.get(name) for name in NUMERICAL_THREAD_ENVIRONMENT)
    if (
        NUMPY_IMPORTED_BEFORE_PACKAGE
        or NUMERICAL_THREAD_VALUES_BEFORE_PACKAGE_NUMPY != frozen_thread_values
        or live_thread_values != frozen_thread_values
        or os.environ.get("PYTHONDONTWRITEBYTECODE") != "1"
        or os.environ.get("PYTHONPYCACHEPREFIX") != str(PYCACHE_PREFIX)
        or PYCACHE_PREFIX.exists()
        or PYCACHE_PREFIX.is_symlink()
    ):
        raise RuntimeError("Gate 8A replay runtime environment is not frozen")
    live_versions = (
        platform.python_version(),
        np.__version__,
        pydantic.__version__,
        version("ns-persistence"),
    )
    recorded_versions = (
        provenance.python_version,
        provenance.numpy_version,
        provenance.pydantic_version,
        provenance.project_version,
    )
    if live_versions != recorded_versions:
        raise RuntimeError("Gate 8A replay runtime version drifted")
    return True


def _resolved_support_path(
    artifact: G2SupportArtifact,
    report: G2GradientOracleReport,
    repository_root: EvidenceDirectory,
    checkpoint_directory: EvidenceDirectory | None,
) -> EvidenceDirectory:
    checkpoint = PurePosixPath(report.payload.provenance.checkpoint_artifact_directory)
    artifact_path = PurePosixPath(artifact.path)
    is_checkpoint_artifact = artifact_path == checkpoint or checkpoint in artifact_path.parents
    if checkpoint_directory is not None and is_checkpoint_artifact:
        relative = artifact_path.relative_to(checkpoint)
        return checkpoint_directory.joinpath(*relative.parts)
    return repository_root.joinpath(*artifact_path.parts)


def replay_g2_report(
    report: G2GradientOracleReport,
    repository_root: EvidenceDirectory,
    checkpoint_directory: EvidenceDirectory | None = None,
) -> GatePassedFlag:
    _require_frozen_g2_replay_runtime(report.payload.provenance)
    for item in report.payload.provenance.source_closure:
        path = repository_root.joinpath(*PurePosixPath(item.path).parts)
        if path.is_symlink() or not path.is_file() or sha256_file(path) != item.sha256:
            raise RuntimeError("Gate 8A source-closure replay failed")
    support_by_role = {item.role: item for item in report.payload.provenance.artifacts}
    for artifact in report.payload.provenance.artifacts:
        path = _resolved_support_path(
            artifact,
            report,
            repository_root,
            checkpoint_directory,
        )
        if path.is_symlink() or not path.is_file() or sha256_file(path) != artifact.sha256:
            raise RuntimeError("Gate 8A support-artifact replay failed")
    marker_path = _resolved_support_path(
        support_by_role["attempt_marker"],
        report,
        repository_root,
        checkpoint_directory,
    )
    replayed_marker = G2AttemptMarker.model_validate_json(
        marker_path.read_text(encoding="utf-8"),
        strict=True,
    )
    expected_marker = _build_attempt_marker(
        report.payload.provenance.checkpoint_artifact_directory,
        report.payload.provenance.timestamp,
        report.payload.provenance.process,
    )
    if replayed_marker != expected_marker:
        raise RuntimeError("Gate 8A attempt-marker replay drifted")
    config_path = _resolved_support_path(
        support_by_role["config"],
        report,
        repository_root,
        checkpoint_directory,
    )
    replayed_config = G2GradientOracleConfig.model_validate_json(
        config_path.read_text(encoding="utf-8"),
        strict=True,
    )
    if replayed_config != report.payload.config:
        raise RuntimeError("Gate 8A config replay drifted")
    fixture_path = _resolved_support_path(
        support_by_role["fixtures"],
        report,
        repository_root,
        checkpoint_directory,
    )
    terminal_path = _resolved_support_path(
        support_by_role["terminals"],
        report,
        repository_root,
        checkpoint_directory,
    )
    fixtures = read_and_verify_g2_archive(report.payload.archives[0], fixture_path)
    terminals = read_and_verify_g2_archive(report.payload.archives[1], terminal_path)
    reconstructed_fixtures = build_g2_fixture_members(replayed_config)
    _require_exact_replayed_members(fixtures, reconstructed_fixtures, "fixture")
    fixture_digests = tuple(_member_digest(field) for _, field in reconstructed_fixtures)
    reconstructed_terminals = build_g2_terminal_members(
        replayed_config,
        reconstructed_fixtures,
    )
    if fixture_digests != tuple(_member_digest(field) for _, field in reconstructed_fixtures):
        raise RuntimeError("Gate 8A terminal reconstruction mutated deterministic fixtures")
    _require_exact_replayed_members(terminals, reconstructed_terminals, "terminal")
    scientific = build_g2_scientific_evidence(replayed_config, fixtures, terminals)
    recorded = _G2ScientificEvidence(
        fixtures=report.payload.fixtures,
        structures=report.payload.structures,
        exact_refinements=report.payload.exact_refinements,
        nonlinear_refinements=report.payload.nonlinear_refinements,
        nonlinear_jvp=report.payload.nonlinear_jvp,
        derivatives=report.payload.derivatives,
        identities=report.payload.identities,
    )
    if not _semantic_match(scientific.model_dump(), recorded.model_dump()):
        raise RuntimeError("Gate 8A coefficient or semantic replay drifted")
    ledger_path = _resolved_support_path(
        support_by_role["ledger"],
        report,
        repository_root,
        checkpoint_directory,
    )
    expected_ledger = build_g2_ledger_document(
        recorded,
        report.payload.verdict,
        report.status,
    )
    if ledger_path.read_bytes() != render_g2_ledger(expected_ledger).encode("utf-8"):
        raise RuntimeError("Gate 8A semantic ledger replay drifted")
    return True


def _fsync_directory(directory: EvidenceDirectory) -> None:
    descriptor = os.open(directory, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def _rename_directory_no_replace(
    source: EvidenceDirectory,
    destination: EvidenceDirectory,
) -> None:
    libc = ctypes.CDLL(None, use_errno=True)
    try:
        renameat2 = libc.renameat2
    except AttributeError as error:
        raise RuntimeError("Gate 8A atomic no-replace publication is unavailable") from error
    renameat2.argtypes = (
        ctypes.c_int,
        ctypes.c_char_p,
        ctypes.c_int,
        ctypes.c_char_p,
        ctypes.c_uint,
    )
    renameat2.restype = ctypes.c_int
    result = renameat2(
        AT_FDCWD,
        os.fsencode(source),
        AT_FDCWD,
        os.fsencode(destination),
        RENAME_NOREPLACE,
    )
    if result == 0:
        return
    error_number = ctypes.get_errno()
    if error_number == errno.EEXIST:
        raise FileExistsError(
            error_number,
            f"Gate 8A checkpoint directory already exists: {destination}",
            destination,
        )
    raise OSError(error_number, os.strerror(error_number), destination)


def publish_g2_checkpoint(
    staging_directory: EvidenceDirectory,
    output_directory: EvidenceDirectory,
) -> None:
    if output_directory.exists() or output_directory.is_symlink():
        raise FileExistsError(f"Gate 8A checkpoint directory already exists: {output_directory}")
    _rename_directory_no_replace(staging_directory, output_directory)
    try:
        _fsync_directory(output_directory.parent)
    except OSError:
        _rename_directory_no_replace(output_directory, staging_directory)
        raise


def run_g2_gradient_oracle(
    output_directory: EvidenceDirectory,
    timestamp: AwareTimestamp | None = None,
) -> G2GradientOracleReport:
    require_frozen_g2_runtime_environment()
    process = _observed_process()
    require_frozen_g2_invocation(output_directory, process)
    if output_directory.exists() or output_directory.is_symlink():
        raise FileExistsError(f"Gate 8A checkpoint directory already exists: {output_directory}")
    resolved_output = output_directory.resolve()
    try:
        checkpoint = resolved_output.relative_to(PROJECT_ROOT.resolve()).as_posix()
    except ValueError as error:
        raise ValueError("Gate 8A output must be inside the repository") from error
    output_directory.parent.mkdir(parents=True, exist_ok=True)
    started_at = timestamp or datetime.now(UTC)
    marker_path = PROJECT_ROOT.joinpath(*ATTEMPT_MARKER_PATH.parts)
    marker = _build_attempt_marker(checkpoint, started_at, process)
    marker_artifact = create_g2_attempt_marker(marker_path, marker)
    staging_directory: EvidenceDirectory | None = None
    try:
        preflight = _source_snapshot()
        require_clean_g2_source_closure(preflight)
        require_frozen_g2_source_locks(preflight)
        staging_directory = Path(
            mkdtemp(prefix=f".{output_directory.name}-", dir=output_directory.parent)
        )
        staging_relative = (
            staging_directory.resolve().relative_to(PROJECT_ROOT.resolve()).as_posix()
        )
        owned_paths = (checkpoint, staging_relative, G2_ATTEMPT_MARKER_PATH)
        config = frozen_g2_gradient_oracle_config()
        config_path = staging_directory / CONFIG_FILENAME
        _write_text_file(config_path, config.model_dump_json(indent=2) + "\n")
        fixture_members = build_g2_fixture_members(config)
        terminal_members = build_g2_terminal_members(config, fixture_members)
        fixture_archive = write_canonical_g2_archive(
            staging_directory / FIXTURE_ARCHIVE_FILENAME,
            "fixtures",
            _artifact_path(checkpoint, FIXTURE_ARCHIVE_FILENAME),
            fixture_members,
        )
        terminal_archive = write_canonical_g2_archive(
            staging_directory / TERMINAL_ARCHIVE_FILENAME,
            "terminals",
            _artifact_path(checkpoint, TERMINAL_ARCHIVE_FILENAME),
            terminal_members,
        )
        read_and_verify_g2_archive(fixture_archive, staging_directory / FIXTURE_ARCHIVE_FILENAME)
        read_and_verify_g2_archive(terminal_archive, staging_directory / TERMINAL_ARCHIVE_FILENAME)
        scientific = build_g2_scientific_evidence(config, fixture_members, terminal_members)
        sources = _sources()
        archives = (fixture_archive, terminal_archive)
        archive_artifacts = (
            G2SupportArtifact(
                role="fixtures",
                path=fixture_archive.path,
                sha256=fixture_archive.sha256,
            ),
            G2SupportArtifact(
                role="terminals",
                path=terminal_archive.path,
                sha256=terminal_archive.sha256,
            ),
        )
        verdict = _derive_verdict(scientific, preflight, archives, sources, archive_artifacts)
        status = G2RunStatus.PASSED if verdict.passed else G2RunStatus.FAILED
        ledger_document = build_g2_ledger_document(scientific, verdict, status)
        ledger_path = staging_directory / LEDGER_FILENAME
        _write_ledger(ledger_path, ledger_document)
        support_artifacts = (
            marker_artifact,
            G2SupportArtifact(
                role="config",
                path=_artifact_path(checkpoint, CONFIG_FILENAME),
                sha256=sha256_file(config_path),
            ),
            archive_artifacts[0],
            G2SupportArtifact(
                role="ledger",
                path=_artifact_path(checkpoint, LEDGER_FILENAME),
                sha256=sha256_file(ledger_path),
            ),
            archive_artifacts[1],
        )
        prepublication = _source_snapshot()
        require_unchanged_g2_source_state(preflight, prepublication, owned_paths)
        provenance_input = _G2ProvenanceInput(
            preflight=preflight,
            prepublication=prepublication,
            checkpoint=checkpoint,
            staging=staging_relative,
            timestamp=started_at,
            artifacts=support_artifacts,
            process=process,
        )
        provenance = _build_provenance(provenance_input)
        payload = G2GradientOraclePayload(
            scope=_scope(),
            config=config,
            sources=sources,
            archives=archives,
            fixtures=scientific.fixtures,
            structures=scientific.structures,
            exact_refinements=scientific.exact_refinements,
            nonlinear_refinements=scientific.nonlinear_refinements,
            nonlinear_jvp=scientific.nonlinear_jvp,
            derivatives=scientific.derivatives,
            identities=scientific.identities,
            verdict=verdict,
            provenance=provenance,
        )
        report = G2GradientOracleReport(
            schema_version="g2-gradient-oracle-report-v3",
            status=status,
            payload=payload,
            payload_sha256=sha256(payload.model_dump_json().encode("utf-8")).hexdigest(),
        )
        report_path = staging_directory / REPORT_FILENAME
        _write_text_file(report_path, report.model_dump_json(indent=2) + "\n")
        replayed = G2GradientOracleReport.model_validate_json(
            report_path.read_text(encoding="utf-8"),
            strict=True,
        )
        if replayed != report:
            raise RuntimeError("strict Gate 8A report replay changed the report")
        replay_g2_report(replayed, PROJECT_ROOT, staging_directory)
        _fsync_directory(staging_directory)
        final_snapshot = _source_snapshot()
        require_unchanged_g2_source_state(preflight, final_snapshot, owned_paths)
        require_clean_g2_source_closure(final_snapshot)
        require_frozen_g2_source_locks(final_snapshot)
        publish_g2_checkpoint(staging_directory, output_directory)
        return report
    except Exception:
        if staging_directory is not None and staging_directory.exists():
            shutil.rmtree(staging_directory)
        raise


def parse_cli_arguments(
    arguments: Sequence[NonblankText] | None = None,
) -> _G2CliArguments:
    parser = argparse.ArgumentParser(description="Run the frozen G2 Gate 8A gradient oracle")
    parser.add_argument(
        "--output-directory",
        type=Path,
        default=Path(G2_CANONICAL_CHECKPOINT),
    )
    return _G2CliArguments.model_validate(vars(parser.parse_args(arguments)), strict=True)


def report_exit_code(status: G2RunStatus) -> ExitCode:
    if status is G2RunStatus.PASSED:
        return 0
    if status is G2RunStatus.FAILED:
        return 1
    return 2


def main(arguments: Sequence[NonblankText] | None = None) -> ExitCode:
    logging.basicConfig(level=logging.INFO)
    try:
        cli = parse_cli_arguments(arguments)
        report = run_g2_gradient_oracle(cli.output_directory)
    except Exception:
        logger.exception("Gate 8A infrastructure failure")
        return 2
    return report_exit_code(report.status)


if __name__ == "__main__":
    raise SystemExit(main())
