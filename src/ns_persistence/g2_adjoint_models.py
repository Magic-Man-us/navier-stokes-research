from __future__ import annotations

import json
from hashlib import sha1, sha256
from itertools import product
from math import exp, isclose, pi, sqrt
from struct import pack
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, TypeAdapter, field_validator, model_validator

from ns_persistence.models import FixedStepIntegrationConfig, ModeNetworkParameters
from ns_persistence.types import (
    ArtifactPath,
    AwareTimestamp,
    BinaryContent,
    DealiasConvention,
    Enstrophy,
    FinalTime,
    FiniteDifferenceEpsilon,
    G2AdjointAbsolutePath,
    G2AdjointAnalyticZeroKind,
    G2AdjointArchiveMemberDisposition,
    G2AdjointArchiveMemberName,
    G2AdjointAuthorizationRecordCount,
    G2AdjointAvailabilityStatus,
    G2AdjointDirectionId,
    G2AdjointDirectionRole,
    G2AdjointExactTargetKind,
    G2AdjointFieldIdentityKind,
    G2AdjointFiniteDifferenceKind,
    G2AdjointFixtureId,
    G2AdjointGateId,
    G2AdjointGitCommitEpoch,
    G2AdjointGitObjectId,
    G2AdjointGitStatusCode,
    G2AdjointGitStatusPath,
    G2AdjointGitStatusPorcelainV1,
    G2AdjointGramSeparation,
    G2AdjointLedgerRowId,
    G2AdjointLedgerValue,
    G2AdjointLengthScale,
    G2AdjointNondegeneracy,
    G2AdjointNonnegativeScalar,
    G2AdjointNorm,
    G2AdjointPairingKind,
    G2AdjointPositiveScalar,
    G2AdjointProbeRole,
    G2AdjointRawScalar,
    G2AdjointRawTagBytes,
    G2AdjointRelativeError,
    G2AdjointRunId,
    G2AdjointRunStatus,
    G2AdjointSourceId,
    G2AdjointStructureArchiveRole,
    G2AdjointStructureId,
    G2AdjointStructureRetentionKind,
    G2AdjointStructureRole,
    G2AdjointTrajectoryEndpointKind,
    GatePassedFlag,
    GateThreshold,
    GitRevision,
    GridSize,
    NonblankText,
    NumericalMargin,
    Sha256Digest,
    ShellSquaredRadius,
    SoftwareVersion,
    StepIndex,
    TimeStep,
    Viscosity,
    WallTimeSeconds,
    WorkerCount,
)

G2_ADJOINT_RUN_ID: Literal["g2-adjoint-manifold-v2"] = "g2-adjoint-manifold-v2"
G2_ADJOINT_CHECKPOINT_DIRECTORY: Literal["research/runs/g2-adjoint-manifold-v2"] = (
    "research/runs/g2-adjoint-manifold-v2"
)
G2_ADJOINT_ATTEMPT_MARKER_PATH: Literal["research/runs/g2-adjoint-manifold-v2-attempt.json"] = (
    "research/runs/g2-adjoint-manifold-v2-attempt.json"
)
G2_ADJOINT_PYCACHE_PREFIX = "/tmp/ns-persistence-g2-adjoint-manifold-v2-pycache"
G2_ADJOINT_CONFIG_FILENAME: Literal["g2-adjoint-manifold-v2-config.json"] = (
    "g2-adjoint-manifold-v2-config.json"
)
G2_ADJOINT_FIXTURE_ARCHIVE_FILENAME: Literal["g2-adjoint-manifold-v2-fixtures.npz"] = (
    "g2-adjoint-manifold-v2-fixtures.npz"
)
G2_ADJOINT_RESULT_ARCHIVE_FILENAME: Literal["g2-adjoint-manifold-v2-results.npz"] = (
    "g2-adjoint-manifold-v2-results.npz"
)
G2_ADJOINT_LEDGER_FILENAME: Literal["g2-adjoint-manifold-v2-ledger.md"] = (
    "g2-adjoint-manifold-v2-ledger.md"
)
G2_ADJOINT_REPORT_FILENAME: Literal["g2-adjoint-manifold-v2-report.json"] = (
    "g2-adjoint-manifold-v2-report.json"
)
G2_ADJOINT_STAGING_DIRECTORY_PREFIX: Literal[".g2-adjoint-manifold-v2-stage-"] = (
    ".g2-adjoint-manifold-v2-stage-"
)
G2_ADJOINT_CONNECTED_RANK_THREE_PROBE_ID = "connected_rank_three_probe"
G2_ADJOINT_GATE8A_H_RAW_DIRECTION_ID = "gate8a_h_raw"
G2_ADJOINT_AUTHORIZATION_SCHEMA_VERSION: Literal[
    "g2-adjoint-manifold-production-authorization-v2"
] = "g2-adjoint-manifold-production-authorization-v2"
G2_ADJOINT_AUTHORIZATION_TAG_NAME: Literal["g2-adjoint-manifold-v2-production-authorization"] = (
    "g2-adjoint-manifold-v2-production-authorization"
)
G2_ADJOINT_AUTHORIZATION_REF: Literal[
    "refs/tags/g2-adjoint-manifold-v2-production-authorization"
] = "refs/tags/g2-adjoint-manifold-v2-production-authorization"
G2_ADJOINT_AUTHORIZATION_TAGGER = (
    "Gate 8B v2 Production Authorization <gate8b-v2-production-authorization@invalid>"
)
G2_ADJOINT_FINAL_LITERALS_AMENDMENT_PATH: Literal[
    "private-plans/g2-adjoint-manifold-v2-final-literals.md"
] = "private-plans/g2-adjoint-manifold-v2-final-literals.md"
G2_ADJOINT_FINAL_LITERALS_AMENDMENT_SHA256: Sha256Digest | None = (
    "3631c4584c204f1f4049912ce4c726bbfb6a3c5e21ccea1a3e0676cfe790e2d9"
)
G2_ADJOINT_FINAL_LITERALS_PAYLOAD_SHA256: Sha256Digest | None = (
    "bcb5a6408a4bcd725da6469f6a852392a521c68de862df16c45b3a75a8f6b2f9"
)
G2_ADJOINT_FINAL_LITERALS_PAYLOAD_LENGTH: G2AdjointAuthorizationRecordCount | None = 1_325_806
G2_ADJOINT_EMPTY_GIT_STATUS_SHA256 = sha256(b"").hexdigest()
G2_ADJOINT_PRODUCTION_ROOT = "/tmp/ns-g2-gate8a-impl"
G2_ADJOINT_VIRTUAL_ENV = "/tmp/ns-g2-gate8a-impl/.venv"
G2_ADJOINT_UV_CACHE_DIRECTORY = "/tmp/ns-g2-uv-cache"
G2_ADJOINT_UV_EXECUTABLE = "/usr/local/bin/uv"
G2_ADJOINT_PYTHON_EXECUTABLE = "/tmp/ns-g2-gate8a-impl/.venv/bin/python3"
G2_ADJOINT_UV_RUN_RECURSION_DEPTH: Literal["1"] = "1"
G2_ADJOINT_PRODUCTION_COMMAND = (
    "env -u VIRTUAL_ENV UV_CACHE_DIR=/tmp/ns-g2-uv-cache OPENBLAS_NUM_THREADS=1 "
    "OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 "
    "PYTHONDONTWRITEBYTECODE=1 "
    "PYTHONPYCACHEPREFIX=/tmp/ns-persistence-g2-adjoint-manifold-v2-pycache "
    "uv run --no-sync python -m ns_persistence.experiments.g2_adjoint_manifold "
    "--output-directory research/runs/g2-adjoint-manifold-v2"
)
G2_ADJOINT_REPLAY_COMMAND = (
    "env -u VIRTUAL_ENV UV_CACHE_DIR=/tmp/ns-g2-uv-cache OPENBLAS_NUM_THREADS=1 "
    "OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 "
    "PYTHONDONTWRITEBYTECODE=1 "
    "PYTHONPYCACHEPREFIX=/tmp/ns-persistence-g2-adjoint-manifold-v2-pycache "
    "uv run --no-sync python -m ns_persistence.experiments.g2_adjoint_manifold "
    "--replay-checkpoint research/runs/g2-adjoint-manifold-v2"
)

G2_ADJOINT_V1_PRODUCTION_COMMIT = "d51ee3641769ed0cd729b90a3b0b6fb1ddd4dfe8"
G2_ADJOINT_V1_EVIDENCE_COMMIT = "ef48842b7cca73feb8440242138f7e5a1e3c2081"
G2_ADJOINT_V1_FINAL_LITERALS_PATH = "private-plans/g2-adjoint-manifold-gate-amendment-8.md"
G2_ADJOINT_V1_FINAL_LITERALS_SHA256 = (
    "3b0c2ac271c3e3b81c252afc5ab265425302a5b6db74af16da68cfd24ff984f2"
)
G2_ADJOINT_V1_FINAL_LITERALS_PAYLOAD_SHA256 = (
    "fc8c76217da21edb5e2aa6bc95e37fe42b372ab54b77793bd3dbafa2d728c107"
)
G2_ADJOINT_V1_FINAL_LITERALS_PAYLOAD_LENGTH = 1_322_716
G2_ADJOINT_V1_MANIFEST_SHA256 = "25e3fa6bf07e9f0a5dc37bc898e4fb2e27a52a93790ca411fb13c4555d03cbc7"
G2_ADJOINT_V1_TAG_OBJECT_ID = "1c843e4145a2cde14960382f4901be553bf00b73"
G2_ADJOINT_V1_RAW_TAG_SHA256 = "35a538bfc1aabbe308860b010ba172a2b7378b9369910b9e0c4c3067f0cd1468"
G2_ADJOINT_V1_AUTHORIZATION_REF = "refs/tags/g2-adjoint-manifold-v1-production-authorization"
G2_ADJOINT_V1_AUTHORIZATION_TAG_NAME = "g2-adjoint-manifold-v1-production-authorization"
G2_ADJOINT_V1_SOURCE_CLOSURE_COUNT = 68
G2_ADJOINT_V1_SOURCE_CLOSURE_SHA256 = (
    "f959064931edc914e6d7b23fe88c591ff8e965e69c61041b8641e64e3d0fea09"
)
G2_ADJOINT_V1_HISTORICAL_STAGING_PATH = ".g2-adjoint-manifold-v1-stage-u50f408h"

G2_ADJOINT_GRID_SIZE = 32
G2_ADJOINT_VISCOSITY = 0.01
G2_ADJOINT_SIDE_LENGTH = 1.0
G2_ADJOINT_FINAL_TIME = 0.02
G2_ADJOINT_TARGET_ENSTROPHY = 100.0
G2_ADJOINT_SEMANTIC_REPLAY_TOLERANCE = 1.0e-12
G2_ADJOINT_RAW_INTERVAL_RADIUS = 1.0e-14
G2_ADJOINT_DENOMINATOR_FLOOR = 1.0e-30
G2_ADJOINT_STRUCTURAL_TOLERANCE = 1.0e-12
G2_ADJOINT_PAIRING_TOLERANCE = 1.0e-12
G2_ADJOINT_TRAJECTORY_PAIRING_TOLERANCE = 1.0e-11
G2_ADJOINT_PRIMARY_FD_TOLERANCE = 1.0e-6
G2_ADJOINT_ADJACENT_FD_TOLERANCE = 1.0e-5
G2_ADJOINT_RETRACTION_PRIMARY_TOLERANCE = 1.0e-8
G2_ADJOINT_RETRACTION_ADJACENT_TOLERANCE = 1.0e-7
G2_ADJOINT_NONDEGENERACY_MINIMUM = 1.0e-10
G2_ADJOINT_GRAM_SEPARATION_MINIMUM = 1.0e-6
G2_ADJOINT_NONVACUITY_MINIMUM = 1.0e-10
G2_ADJOINT_PRIMARY_EPSILON = 1.0e-4
G2_ADJOINT_EPSILONS = (1.0e-3, 3.0e-4, 1.0e-4, 3.0e-5, 1.0e-5)
G2_ADJOINT_ADJACENT_EPSILONS = (3.0e-4, 3.0e-5)
G2_ADJOINT_H1_LENGTHS = (0.0, 1.0 / (2.0 * pi))
G2_ADJOINT_SCHEDULES = (
    ("g2-adjoint-dt-5e-4", 5.0e-4, 40),
    ("g2-adjoint-dt-2p5e-4", 2.5e-4, 80),
    ("g2-adjoint-dt-1p25e-4", 1.25e-4, 160),
)


def _same_scalar(left: G2AdjointRawScalar, right: G2AdjointRawScalar) -> GatePassedFlag:
    return isclose(left, right, rel_tol=1.0e-14, abs_tol=0.0)


def _same_binary64(left: G2AdjointRawScalar, right: G2AdjointRawScalar) -> GatePassedFlag:
    return pack(">d", left) == pack(">d", right)


def _relative_error(
    left: G2AdjointRawScalar,
    right: G2AdjointRawScalar,
) -> G2AdjointRelativeError:
    return abs(left - right) / max(abs(left), abs(right), G2_ADJOINT_DENOMINATOR_FLOOR)


def _uncertainty_interval(
    value: G2AdjointRawScalar,
    scale: G2AdjointNonnegativeScalar,
) -> tuple[G2AdjointRawScalar, G2AdjointRawScalar]:
    radius = G2_ADJOINT_RAW_INTERVAL_RADIUS * max(abs(scale), G2_ADJOINT_DENOMINATOR_FLOOR)
    return value - radius, value + radius


def _nonnegative_interval(
    value: G2AdjointNonnegativeScalar,
    scale: G2AdjointNonnegativeScalar,
) -> tuple[G2AdjointNonnegativeScalar, G2AdjointNonnegativeScalar]:
    lower, upper = _uncertainty_interval(value, scale)
    return max(0.0, lower), upper


def _field_norm_intervals(
    norms: tuple[G2AdjointNorm, ...],
) -> tuple[tuple[G2AdjointNorm, G2AdjointNorm], ...]:
    scale = max(*norms, G2_ADJOINT_DENOMINATOR_FLOOR)
    return tuple(_nonnegative_interval(norm, scale) for norm in norms)


def _positive_field_norm_margin(norms: tuple[G2AdjointNorm, ...]) -> NumericalMargin:
    intervals = _field_norm_intervals(norms)
    return min(
        interval[0] / max(norm, G2_ADJOINT_DENOMINATOR_FLOOR)
        for norm, interval in zip(norms, intervals, strict=True)
    )


def _cartesian_corners(
    intervals: tuple[tuple[G2AdjointRawScalar, G2AdjointRawScalar], ...],
) -> tuple[tuple[G2AdjointRawScalar, ...], ...]:
    return tuple(product(*intervals))


def _expected_pairing_tolerance(kind: G2AdjointPairingKind) -> GateThreshold:
    if kind in {
        G2AdjointPairingKind.TRAJECTORY_TRANSPOSE,
        G2AdjointPairingKind.TERMINAL_ENSTROPHY_TRANSPOSE,
    }:
        return G2_ADJOINT_TRAJECTORY_PAIRING_TOLERANCE
    return G2_ADJOINT_PAIRING_TOLERANCE


def _status_value(passed: GatePassedFlag) -> G2AdjointLedgerValue:
    return "true" if passed else "false"


def _projected_direction_role(
    length_scale: G2AdjointLengthScale,
) -> G2AdjointDirectionRole:
    if length_scale == G2_ADJOINT_H1_LENGTHS[0]:
        return G2AdjointDirectionRole.RETRACTION_D_M_ELL0
    if length_scale == G2_ADJOINT_H1_LENGTHS[1]:
        return G2AdjointDirectionRole.RETRACTION_D_M_ELL1
    raise ValueError("Gate 8B projected-gradient length scale drifted")


def _probe_construction_metrics(
    raw_projected_enstrophy: G2AdjointPositiveScalar,
    normalization_scale: G2AdjointPositiveScalar,
    post_projection_enstrophy: G2AdjointPositiveScalar,
) -> tuple[
    G2AdjointPositiveScalar,
    G2AdjointRelativeError,
    G2AdjointRelativeError,
    G2AdjointRelativeError,
    NumericalMargin,
]:
    target = G2_ADJOINT_TARGET_ENSTROPHY
    scale_formula = sqrt(target / raw_projected_enstrophy)
    mapped_enstrophy = normalization_scale**2 * raw_projected_enstrophy
    scale_error = abs(normalization_scale - scale_formula) / max(
        abs(normalization_scale),
        abs(scale_formula),
        G2_ADJOINT_DENOMINATOR_FLOOR,
    )
    map_error = abs(post_projection_enstrophy - mapped_enstrophy) / max(
        post_projection_enstrophy,
        mapped_enstrophy,
        target,
        G2_ADJOINT_DENOMINATOR_FLOOR,
    )
    target_error = abs(post_projection_enstrophy - target) / max(
        post_projection_enstrophy,
        target,
        G2_ADJOINT_DENOMINATOR_FLOOR,
    )
    enstrophy_scale = max(
        raw_projected_enstrophy,
        post_projection_enstrophy,
        target,
        G2_ADJOINT_DENOMINATOR_FLOOR,
    )
    scale_padding = max(abs(normalization_scale), G2_ADJOINT_DENOMINATOR_FLOOR)
    raw_interval = _nonnegative_interval(raw_projected_enstrophy, enstrophy_scale)
    scale_interval = _nonnegative_interval(normalization_scale, scale_padding)
    post_interval = _nonnegative_interval(post_projection_enstrophy, enstrophy_scale)
    if min(raw_interval[0], scale_interval[0], post_interval[0]) <= 0.0:
        raise ValueError("Gate 8B probe construction has a nonpositive raw corner")
    margins = tuple(
        G2_ADJOINT_STRUCTURAL_TOLERANCE
        - max(
            abs(y - sqrt(target / x))
            / max(abs(y), abs(sqrt(target / x)), G2_ADJOINT_DENOMINATOR_FLOOR),
            abs(z - y**2 * x) / max(z, y**2 * x, target, G2_ADJOINT_DENOMINATOR_FLOOR),
            abs(z - target) / max(z, target, G2_ADJOINT_DENOMINATOR_FLOOR),
        )
        for x, y, z in _cartesian_corners((raw_interval, scale_interval, post_interval))
    )
    return scale_formula, scale_error, map_error, target_error, min(margins)


def _direction_construction_metrics(
    source_tangent_enstrophy: G2AdjointPositiveScalar,
    normalization_scale: G2AdjointPositiveScalar,
    post_projection_enstrophy: G2AdjointPositiveScalar,
) -> tuple[
    G2AdjointPositiveScalar,
    G2AdjointRelativeError,
    G2AdjointRelativeError,
    G2AdjointRelativeError,
    NumericalMargin,
]:
    target = G2_ADJOINT_TARGET_ENSTROPHY
    scale_formula = sqrt(target / source_tangent_enstrophy)
    mapped_enstrophy = normalization_scale**2 * source_tangent_enstrophy
    scale_error = abs(normalization_scale - scale_formula) / max(
        abs(normalization_scale),
        abs(scale_formula),
        G2_ADJOINT_DENOMINATOR_FLOOR,
    )
    map_error = abs(post_projection_enstrophy - mapped_enstrophy) / max(
        post_projection_enstrophy,
        mapped_enstrophy,
        target,
        G2_ADJOINT_DENOMINATOR_FLOOR,
    )
    target_error = abs(post_projection_enstrophy - target) / max(
        post_projection_enstrophy,
        target,
        G2_ADJOINT_DENOMINATOR_FLOOR,
    )
    source_interval = _nonnegative_interval(
        source_tangent_enstrophy,
        max(source_tangent_enstrophy, G2_ADJOINT_DENOMINATOR_FLOOR),
    )
    scale_interval = _nonnegative_interval(
        normalization_scale,
        max(abs(normalization_scale), G2_ADJOINT_DENOMINATOR_FLOOR),
    )
    direction_interval = _nonnegative_interval(
        post_projection_enstrophy,
        max(
            post_projection_enstrophy,
            target,
            G2_ADJOINT_DENOMINATOR_FLOOR,
        ),
    )
    if min(source_interval[0], scale_interval[0], direction_interval[0]) <= 0.0:
        raise ValueError("Gate 8B direction construction has a nonpositive raw corner")
    margins = tuple(
        G2_ADJOINT_STRUCTURAL_TOLERANCE
        - max(
            abs(y - sqrt(target / x))
            / max(abs(y), abs(sqrt(target / x)), G2_ADJOINT_DENOMINATOR_FLOOR),
            abs(z - y**2 * x) / max(z, y**2 * x, target, G2_ADJOINT_DENOMINATOR_FLOOR),
            abs(z - target) / max(z, target, G2_ADJOINT_DENOMINATOR_FLOOR),
        )
        for x, y, z in _cartesian_corners((source_interval, scale_interval, direction_interval))
    )
    return scale_formula, scale_error, map_error, target_error, min(margins)


class _StrictFrozenModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True, validate_default=True)


class G2AdjointFinalLiteralAuthority(_StrictFrozenModel):
    path: ArtifactPath
    amendment_sha256: Sha256Digest
    payload_sha256: Sha256Digest
    payload_length: G2AdjointAuthorizationRecordCount

    @model_validator(mode="after")
    def authority_is_exact(self) -> Self:
        pending = (
            G2_ADJOINT_FINAL_LITERALS_AMENDMENT_SHA256,
            G2_ADJOINT_FINAL_LITERALS_PAYLOAD_SHA256,
            G2_ADJOINT_FINAL_LITERALS_PAYLOAD_LENGTH,
        )
        if pending == (None, None, None):
            if self.path != G2_ADJOINT_FINAL_LITERALS_AMENDMENT_PATH:
                raise ValueError("Gate 8B final-literal authority path drifted")
            return self
        if (
            self.path != G2_ADJOINT_FINAL_LITERALS_AMENDMENT_PATH
            or self.amendment_sha256 != G2_ADJOINT_FINAL_LITERALS_AMENDMENT_SHA256
            or self.payload_sha256 != G2_ADJOINT_FINAL_LITERALS_PAYLOAD_SHA256
            or self.payload_length != G2_ADJOINT_FINAL_LITERALS_PAYLOAD_LENGTH
        ):
            raise ValueError("Gate 8B final-literal authority drifted")
        return self


G2_ADJOINT_FINAL_LITERAL_AUTHORITY: G2AdjointFinalLiteralAuthority | None = None


class G2AdjointIntegrationConfig(FixedStepIntegrationConfig):
    run_id: G2AdjointRunId

    @model_validator(mode="after")
    def frozen_schedule_is_exact(self) -> Self:
        if (self.run_id, self.time_step, self.step_count) not in G2_ADJOINT_SCHEDULES:
            raise ValueError("Gate 8B fixed-step schedule drifted")
        equation = (
            self.grid_size,
            self.viscosity,
            self.side_length,
            self.seed,
            self.active_bandwidth,
            self.final_time,
            self.absolute_tolerance,
            self.relative_tolerance,
        )
        expected = (
            G2_ADJOINT_GRID_SIZE,
            G2_ADJOINT_VISCOSITY,
            G2_ADJOINT_SIDE_LENGTH,
            0,
            1,
            G2_ADJOINT_FINAL_TIME,
            G2_ADJOINT_STRUCTURAL_TOLERANCE,
            G2_ADJOINT_STRUCTURAL_TOLERANCE,
        )
        if equation != expected:
            raise ValueError("Gate 8B equation or structural tolerance drifted")
        return self


class G2AdjointConfig(_StrictFrozenModel):
    schema_version: Literal["g2-adjoint-manifold-config-v2"]
    run_id: Literal["g2-adjoint-manifold-v2"]
    dealias_convention: Literal[DealiasConvention.STRICT_COMPONENTWISE_ONE_THIRD]
    integrations: tuple[
        G2AdjointIntegrationConfig,
        G2AdjointIntegrationConfig,
        G2AdjointIntegrationConfig,
    ]
    finite_difference_epsilons: tuple[
        FiniteDifferenceEpsilon,
        FiniteDifferenceEpsilon,
        FiniteDifferenceEpsilon,
        FiniteDifferenceEpsilon,
        FiniteDifferenceEpsilon,
    ]
    primary_epsilon: FiniteDifferenceEpsilon
    adjacent_epsilons: tuple[FiniteDifferenceEpsilon, FiniteDifferenceEpsilon]
    h1_length_scales: tuple[G2AdjointLengthScale, G2AdjointLengthScale]
    target_enstrophy: Enstrophy
    probe_parameters: ModeNetworkParameters
    retained_gate8a_fixture_archive_sha256: Sha256Digest
    retained_gate8a_report_sha256: Sha256Digest
    retained_gate8a_payload_sha256: Sha256Digest
    semantic_replay_relative_tolerance: GateThreshold
    raw_scientific_stability_radius: GateThreshold
    structural_tolerance: GateThreshold
    pairing_tolerance: GateThreshold
    trajectory_pairing_tolerance: GateThreshold
    primary_finite_difference_tolerance: GateThreshold
    adjacent_finite_difference_tolerance: GateThreshold
    retraction_primary_tolerance: GateThreshold
    retraction_adjacent_tolerance: GateThreshold
    nondegeneracy_minimum: GateThreshold
    gram_separation_minimum: GateThreshold
    nonvacuity_minimum: GateThreshold

    @model_validator(mode="after")
    def complete_frozen_contract_is_exact(self) -> Self:
        schedules = tuple(
            (item.run_id, item.time_step, item.step_count) for item in self.integrations
        )
        if schedules != G2_ADJOINT_SCHEDULES:
            raise ValueError("Gate 8B integration order or schedule drifted")
        if self.finite_difference_epsilons != G2_ADJOINT_EPSILONS:
            raise ValueError("Gate 8B epsilon sweep drifted")
        if (
            self.primary_epsilon != G2_ADJOINT_PRIMARY_EPSILON
            or self.adjacent_epsilons != G2_ADJOINT_ADJACENT_EPSILONS
            or self.h1_length_scales != G2_ADJOINT_H1_LENGTHS
            or self.target_enstrophy != G2_ADJOINT_TARGET_ENSTROPHY
        ):
            raise ValueError("Gate 8B geometry or finite-difference controls drifted")
        probe = self.probe_parameters
        if (
            probe.genuinely_3d_energy_fraction != 0.45
            or probe.new_mode_energy_share != 0.30
            or probe.relative_phase_radians != 1.75
            or probe.vertical_helicity != "+"
            or probe.oblique_helicity != "+"
        ):
            raise ValueError("Gate 8B terminal probe parameters drifted")
        if (
            self.retained_gate8a_fixture_archive_sha256
            != "0906b5dd40ac4439405cd36f90280a590b6b591f14be4a52077a016384138edb"
        ):
            raise ValueError("Gate 8B retained Gate 8A fixture archive lock drifted")
        if (
            self.retained_gate8a_report_sha256
            != "0afa426007c9f8ab823c81d53e43e23d2cb391387f041f5c69d1f7b077803e39"
            or self.retained_gate8a_payload_sha256
            != "a941e36ed16a6ccdcfb4847cf096b0c6e0c19e1212ca96a8ff5731301f6849ec"
        ):
            raise ValueError("Gate 8B retained Gate 8A report lock drifted")
        thresholds = (
            self.semantic_replay_relative_tolerance,
            self.raw_scientific_stability_radius,
            self.structural_tolerance,
            self.pairing_tolerance,
            self.trajectory_pairing_tolerance,
            self.primary_finite_difference_tolerance,
            self.adjacent_finite_difference_tolerance,
            self.retraction_primary_tolerance,
            self.retraction_adjacent_tolerance,
            self.nondegeneracy_minimum,
            self.gram_separation_minimum,
            self.nonvacuity_minimum,
        )
        expected = (
            G2_ADJOINT_SEMANTIC_REPLAY_TOLERANCE,
            G2_ADJOINT_RAW_INTERVAL_RADIUS,
            G2_ADJOINT_STRUCTURAL_TOLERANCE,
            G2_ADJOINT_PAIRING_TOLERANCE,
            G2_ADJOINT_TRAJECTORY_PAIRING_TOLERANCE,
            G2_ADJOINT_PRIMARY_FD_TOLERANCE,
            G2_ADJOINT_ADJACENT_FD_TOLERANCE,
            G2_ADJOINT_RETRACTION_PRIMARY_TOLERANCE,
            G2_ADJOINT_RETRACTION_ADJACENT_TOLERANCE,
            G2_ADJOINT_NONDEGENERACY_MINIMUM,
            G2_ADJOINT_GRAM_SEPARATION_MINIMUM,
            G2_ADJOINT_NONVACUITY_MINIMUM,
        )
        if thresholds != expected:
            raise ValueError("Gate 8B numerical thresholds drifted")
        return self


class G2AdjointPairingPrimitives(_StrictFrozenModel):
    left_pairing: G2AdjointRawScalar
    right_pairing: G2AdjointRawScalar
    left_vector_norm: G2AdjointNorm
    left_covector_norm: G2AdjointNorm
    right_vector_norm: G2AdjointNorm
    right_covector_norm: G2AdjointNorm

    @property
    def scale(self) -> G2AdjointPositiveScalar:
        return max(
            abs(self.left_pairing),
            abs(self.right_pairing),
            self.left_vector_norm * self.left_covector_norm,
            self.right_vector_norm * self.right_covector_norm,
            G2_ADJOINT_DENOMINATOR_FLOOR,
        )

    @property
    def reference_derivative(self) -> G2AdjointRawScalar:
        return self.right_pairing


class G2AdjointPairingEvidence(_StrictFrozenModel):
    gate_id: G2AdjointGateId
    kind: G2AdjointPairingKind
    schedule_run_id: G2AdjointRunId
    step_index: StepIndex | None
    probe_id: G2AdjointFixtureId | None
    probe_role: G2AdjointProbeRole | None
    direction_id: G2AdjointDirectionId
    direction_role: G2AdjointDirectionRole
    primitives: G2AdjointPairingPrimitives
    left_action_norm: G2AdjointNorm
    right_action_norm: G2AdjointNorm
    relative_error: G2AdjointRelativeError
    nondegeneracy: G2AdjointNondegeneracy
    tolerance: GateThreshold
    gate_margin: NumericalMargin
    passed: GatePassedFlag

    @model_validator(mode="after")
    def pairing_gate_is_reconstructed(self) -> Self:
        trajectory_kind = self.kind in {
            G2AdjointPairingKind.TRAJECTORY_TRANSPOSE,
            G2AdjointPairingKind.TERMINAL_ENSTROPHY_TRANSPOSE,
        }
        if trajectory_kind is not (self.step_index is None):
            raise ValueError("Gate 8B transpose-pairing step shape drifted")
        uses_probe = self.kind is not G2AdjointPairingKind.TERMINAL_ENSTROPHY_TRANSPOSE
        if uses_probe and (
            self.probe_id != G2_ADJOINT_CONNECTED_RANK_THREE_PROBE_ID
            or self.probe_role is not G2AdjointProbeRole.CONNECTED_RANK_THREE
        ):
            raise ValueError("Gate 8B transpose-pairing probe role drifted")
        if not uses_probe and (self.probe_id is not None or self.probe_role is not None):
            raise ValueError("Gate 8B terminal-enstrophy pairing has a probe role")
        if (
            self.direction_id != G2_ADJOINT_GATE8A_H_RAW_DIRECTION_ID
            or self.direction_role is not G2AdjointDirectionRole.GATE8A_H_RAW
        ):
            raise ValueError("Gate 8B transpose-pairing direction role drifted")
        expected_tolerance = _expected_pairing_tolerance(self.kind)
        if self.tolerance != expected_tolerance:
            raise ValueError("Gate 8B transpose-pairing tolerance drifted")
        primitives = self.primitives
        expected_error = abs(primitives.left_pairing - primitives.right_pairing) / primitives.scale
        expected_nondegeneracy = (
            min(
                abs(primitives.left_pairing),
                abs(primitives.right_pairing),
            )
            / primitives.scale
        )
        if not _same_scalar(self.relative_error, expected_error):
            raise ValueError("Gate 8B transpose-pairing error drifted")
        if not _same_scalar(self.nondegeneracy, expected_nondegeneracy):
            raise ValueError("Gate 8B transpose-pairing nondegeneracy drifted")
        scale = primitives.scale
        norm_intervals = _field_norm_intervals(
            (
                primitives.left_vector_norm,
                primitives.left_covector_norm,
                primitives.right_vector_norm,
                primitives.right_covector_norm,
            )
        )
        raw_intervals = (
            _uncertainty_interval(primitives.left_pairing, scale),
            _uncertainty_interval(primitives.right_pairing, scale),
            *norm_intervals,
        )
        relative_margins: list[NumericalMargin] = []
        nondegeneracy_margins: list[NumericalMargin] = []
        for corner in _cartesian_corners(raw_intervals):
            left, right, left_vector, left_covector, right_vector, right_covector = corner
            corner_scale = max(
                abs(left),
                abs(right),
                left_vector * left_covector,
                right_vector * right_covector,
                G2_ADJOINT_DENOMINATOR_FLOOR,
            )
            relative_margins.append(expected_tolerance - abs(left - right) / corner_scale)
            nondegeneracy_margins.append(
                min(abs(left), abs(right)) / corner_scale - G2_ADJOINT_NONDEGENERACY_MINIMUM
            )
        action_margins = _positive_field_norm_margin(
            (self.left_action_norm, self.right_action_norm)
        )
        margins: tuple[NumericalMargin, ...] = (
            min(relative_margins),
            action_margins,
        )
        if self.kind is not G2AdjointPairingKind.TERMINAL_ENSTROPHY_TRANSPOSE:
            margins = (*margins, min(nondegeneracy_margins))
        expected_margin = min(margins)
        if not _same_scalar(self.gate_margin, expected_margin):
            raise ValueError("Gate 8B transpose-pairing margin drifted")
        if self.passed is not (expected_margin > 0.0):
            raise ValueError("Gate 8B transpose-pairing verdict drifted")
        return self


class G2AdjointTangencyEvidence(_StrictFrozenModel):
    gate_id: G2AdjointGateId
    schedule_run_id: G2AdjointRunId
    length_scale: G2AdjointLengthScale | None
    normal_pairing: G2AdjointRawScalar
    normal_norm: G2AdjointNorm
    direction_norm: G2AdjointNorm
    normalized_error: G2AdjointRelativeError
    gate_margin: NumericalMargin
    passed: GatePassedFlag

    @model_validator(mode="after")
    def tangency_gate_is_reconstructed(self) -> Self:
        scale = max(
            self.normal_norm * self.direction_norm,
            G2_ADJOINT_DENOMINATOR_FLOOR,
        )
        expected_error = abs(self.normal_pairing) / scale
        if not _same_scalar(self.normalized_error, expected_error):
            raise ValueError("Gate 8B tangency error drifted")
        normal_interval, direction_interval = _field_norm_intervals(
            (self.normal_norm, self.direction_norm)
        )
        margins = tuple(
            G2_ADJOINT_STRUCTURAL_TOLERANCE
            - abs(pairing) / max(normal_norm * direction_norm, G2_ADJOINT_DENOMINATOR_FLOOR)
            for pairing, normal_norm, direction_norm in _cartesian_corners(
                (
                    _uncertainty_interval(self.normal_pairing, scale),
                    normal_interval,
                    direction_interval,
                )
            )
        )
        norm_margin = _positive_field_norm_margin((self.normal_norm, self.direction_norm))
        expected_margin = min(*margins, norm_margin)
        if not _same_scalar(self.gate_margin, expected_margin):
            raise ValueError("Gate 8B tangency margin drifted")
        if self.passed is not (expected_margin > 0.0):
            raise ValueError("Gate 8B tangency verdict drifted")
        return self


class G2AdjointRieszEvidence(_StrictFrozenModel):
    gate_id: G2AdjointGateId
    schedule_run_id: G2AdjointRunId
    length_scale: G2AdjointLengthScale
    direction_id: G2AdjointDirectionId
    direction_role: G2AdjointDirectionRole
    primitives: G2AdjointPairingPrimitives
    relative_error: G2AdjointRelativeError
    gate_margin: NumericalMargin
    passed: GatePassedFlag

    @model_validator(mode="after")
    def riesz_gate_is_reconstructed(self) -> Self:
        if self.direction_role not in {
            G2AdjointDirectionRole.RETRACTION_D_RAW,
            G2AdjointDirectionRole.RETRACTION_D_M_ELL0,
            G2AdjointDirectionRole.RETRACTION_D_M_ELL1,
        }:
            raise ValueError("Gate 8B Riesz direction role drifted")
        primitives = self.primitives
        expected_error = abs(primitives.left_pairing - primitives.right_pairing) / primitives.scale
        if not _same_scalar(self.relative_error, expected_error):
            raise ValueError("Gate 8B Riesz relative error drifted")
        scale = primitives.scale
        norm_intervals = _field_norm_intervals(
            (
                primitives.left_vector_norm,
                primitives.left_covector_norm,
                primitives.right_vector_norm,
                primitives.right_covector_norm,
            )
        )
        margins = tuple(
            G2_ADJOINT_STRUCTURAL_TOLERANCE
            - abs(left - right)
            / max(
                abs(left),
                abs(right),
                left_vector * left_covector,
                right_vector * right_covector,
                G2_ADJOINT_DENOMINATOR_FLOOR,
            )
            for left, right, left_vector, left_covector, right_vector, right_covector in (
                _cartesian_corners(
                    (
                        _uncertainty_interval(primitives.left_pairing, scale),
                        _uncertainty_interval(primitives.right_pairing, scale),
                        *norm_intervals,
                    )
                )
            )
        )
        norm_margin = _positive_field_norm_margin(
            (
                primitives.left_vector_norm,
                primitives.left_covector_norm,
                primitives.right_vector_norm,
                primitives.right_covector_norm,
            )
        )
        expected_margin = min(*margins, norm_margin)
        if not _same_scalar(self.gate_margin, expected_margin):
            raise ValueError("Gate 8B Riesz margin drifted")
        if self.passed is not (expected_margin > 0.0):
            raise ValueError("Gate 8B Riesz verdict drifted")
        return self


class G2AdjointFieldIdentityEvidence(_StrictFrozenModel):
    gate_id: G2AdjointGateId
    kind: G2AdjointFieldIdentityKind
    schedule_run_id: G2AdjointRunId
    length_scale: G2AdjointLengthScale | None
    error_norm: G2AdjointNorm
    left_norm: G2AdjointNorm
    right_norm: G2AdjointNorm
    relative_error: G2AdjointRelativeError
    tolerance: GateThreshold
    gate_margin: NumericalMargin
    passed: GatePassedFlag

    @model_validator(mode="after")
    def field_identity_gate_is_reconstructed(self) -> Self:
        if self.kind is G2AdjointFieldIdentityKind.UNIT_SHEAR_ADJOINT:
            if self.length_scale is not None:
                raise ValueError("Gate 8B exact-shear identity has a length scale")
        elif self.kind is G2AdjointFieldIdentityKind.TANGENT_PROJECTION:
            if self.length_scale not in G2_ADJOINT_H1_LENGTHS:
                raise ValueError("Gate 8B tangent-projection length scale drifted")
        elif self.length_scale not in (None, *G2_ADJOINT_H1_LENGTHS):
            raise ValueError("Gate 8B retraction-derivative length scale drifted")
        if self.tolerance != G2_ADJOINT_STRUCTURAL_TOLERANCE:
            raise ValueError("Gate 8B field-identity tolerance drifted")
        scale = max(self.left_norm, self.right_norm, G2_ADJOINT_DENOMINATOR_FLOOR)
        expected_error = self.error_norm / scale
        if not _same_scalar(self.relative_error, expected_error):
            raise ValueError("Gate 8B field-identity error drifted")
        error_interval, left_interval, right_interval = _field_norm_intervals(
            (self.error_norm, self.left_norm, self.right_norm)
        )
        margins = tuple(
            self.tolerance - error_norm / max(left_norm, right_norm, G2_ADJOINT_DENOMINATOR_FLOOR)
            for error_norm, left_norm, right_norm in _cartesian_corners(
                (
                    error_interval,
                    left_interval,
                    right_interval,
                )
            )
        )
        norm_margin = min(
            left_interval[0] / max(self.left_norm, G2_ADJOINT_DENOMINATOR_FLOOR),
            right_interval[0] / max(self.right_norm, G2_ADJOINT_DENOMINATOR_FLOOR),
        )
        expected_margin = min(*margins, norm_margin)
        if not _same_scalar(self.gate_margin, expected_margin):
            raise ValueError("Gate 8B field-identity margin drifted")
        if self.passed is not (expected_margin > 0.0):
            raise ValueError("Gate 8B field-identity verdict drifted")
        return self


class G2AdjointAnalyticZeroEvidence(_StrictFrozenModel):
    gate_id: G2AdjointGateId
    kind: G2AdjointAnalyticZeroKind
    schedule_run_id: G2AdjointRunId
    length_scale: G2AdjointLengthScale | None
    numerator: G2AdjointNonnegativeScalar
    denominator_left_norm: G2AdjointNorm
    denominator_right_norm: G2AdjointNorm | None
    normalized_value: G2AdjointRelativeError
    gate_margin: NumericalMargin
    passed: GatePassedFlag

    @model_validator(mode="after")
    def analytic_zero_gate_is_reconstructed(self) -> Self:
        if self.kind is G2AdjointAnalyticZeroKind.QUADRATURE_DERIVATIVE:
            if self.denominator_right_norm is None or self.length_scale is not None:
                raise ValueError("Gate 8B quadrature-zero evidence shape drifted")
            denominator_scale = max(
                self.denominator_left_norm * self.denominator_right_norm,
                G2_ADJOINT_DENOMINATOR_FLOOR,
            )
        else:
            if self.denominator_right_norm is not None:
                raise ValueError("Gate 8B analytic-zero field evidence has an extra norm")
            if (
                self.kind is G2AdjointAnalyticZeroKind.CONSTRAINED_GRADIENT
                and self.length_scale not in G2_ADJOINT_H1_LENGTHS
            ):
                raise ValueError("Gate 8B constrained-gradient length scale drifted")
            if (
                self.kind is G2AdjointAnalyticZeroKind.RADIAL_RETRACTION_DERIVATIVE
                and self.length_scale is not None
            ):
                raise ValueError("Gate 8B radial-zero length-scale shape drifted")
            denominator_scale = max(
                self.denominator_left_norm,
                G2_ADJOINT_DENOMINATOR_FLOOR,
            )
        expected_value = self.numerator / denominator_scale
        if not _same_scalar(self.normalized_value, expected_value):
            raise ValueError("Gate 8B analytic-zero normalized value drifted")
        numerator_interval = _nonnegative_interval(self.numerator, denominator_scale)
        left_interval = _nonnegative_interval(
            self.denominator_left_norm,
            self.denominator_left_norm,
        )
        if self.denominator_right_norm is None:
            margins = tuple(
                G2_ADJOINT_STRUCTURAL_TOLERANCE
                - numerator / max(left_norm, G2_ADJOINT_DENOMINATOR_FLOOR)
                for numerator, left_norm in _cartesian_corners((numerator_interval, left_interval))
            )
        else:
            right_interval = _nonnegative_interval(
                self.denominator_right_norm,
                self.denominator_right_norm,
            )
            margins = tuple(
                G2_ADJOINT_STRUCTURAL_TOLERANCE
                - numerator / max(left_norm * right_norm, G2_ADJOINT_DENOMINATOR_FLOOR)
                for numerator, left_norm, right_norm in _cartesian_corners(
                    (numerator_interval, left_interval, right_interval)
                )
            )
        denominator_margins: tuple[NumericalMargin, ...] = (
            _nonnegative_interval(
                self.denominator_left_norm,
                self.denominator_left_norm,
            )[0]
            / max(self.denominator_left_norm, G2_ADJOINT_DENOMINATOR_FLOOR),
        )
        if self.denominator_right_norm is not None:
            denominator_margins = (
                *denominator_margins,
                _nonnegative_interval(
                    self.denominator_right_norm,
                    self.denominator_right_norm,
                )[0]
                / max(self.denominator_right_norm, G2_ADJOINT_DENOMINATOR_FLOOR),
            )
        expected_margin = min(*margins, *denominator_margins)
        if not _same_scalar(self.gate_margin, expected_margin):
            raise ValueError("Gate 8B analytic-zero margin drifted")
        if self.passed is not (expected_margin > 0.0):
            raise ValueError("Gate 8B analytic-zero verdict drifted")
        return self


class G2AdjointStructureCoordinate(_StrictFrozenModel):
    role: G2AdjointStructureRole
    fixture_id: G2AdjointFixtureId | None = None
    schedule_run_id: G2AdjointRunId | None = None
    step_index: StepIndex | None = None
    length_scale: G2AdjointLengthScale | None = None
    direction_id: G2AdjointDirectionId | None = None
    direction_role: G2AdjointDirectionRole | None = None
    epsilon: FiniteDifferenceEpsilon | None = None
    sign: Literal["minus", "plus"] | None = None

    @model_validator(mode="after")
    def semantic_indices_match_role(self) -> Self:
        global_fixtures = {
            G2AdjointStructureRole.GATE8A_PHYSICAL_FIXTURE: {
                "nonlinear_direction_hat",
                "nonlinear_initial_hat",
                "shear_direction_hat",
                "shear_initial_hat",
            },
            G2AdjointStructureRole.CONNECTED_RANK_THREE_PROBE: {
                G2_ADJOINT_CONNECTED_RANK_THREE_PROBE_ID
            },
            G2AdjointStructureRole.SPARSE_SHEAR_FIXTURE: {
                "sparse_sine_shear",
                "sparse_cosine_shear",
            },
        }
        if self.role in global_fixtures:
            if self.fixture_id not in global_fixtures[self.role] or any(
                item is not None
                for item in (
                    self.schedule_run_id,
                    self.step_index,
                    self.length_scale,
                    self.direction_id,
                    self.direction_role,
                    self.epsilon,
                    self.sign,
                )
            ):
                raise ValueError("Gate 8B global structural coordinate drifted")
            return self
        schedule_steps = {run_id: count for run_id, _, count in G2_ADJOINT_SCHEDULES}
        if self.fixture_id is not None or self.schedule_run_id not in schedule_steps:
            raise ValueError("Gate 8B schedule structural coordinate drifted")
        step_count = schedule_steps[self.schedule_run_id]
        inclusive_step_roles = {
            G2AdjointStructureRole.FORWARD_STATE,
            G2AdjointStructureRole.FORWARD_TANGENT,
            G2AdjointStructureRole.ARBITRARY_REVERSE_COVECTOR,
            G2AdjointStructureRole.OBJECTIVE_REVERSE_COVECTOR,
            G2AdjointStructureRole.SHEAR_FORWARD_STATE,
            G2AdjointStructureRole.SHEAR_FORWARD_TANGENT,
            G2AdjointStructureRole.SHEAR_REVERSE_COVECTOR,
        }
        reverse_step_roles = {
            G2AdjointStructureRole.ARBITRARY_RECOMPUTED_TERMINAL,
            G2AdjointStructureRole.OBJECTIVE_RECOMPUTED_TERMINAL,
            G2AdjointStructureRole.SHEAR_RECOMPUTED_TERMINAL,
        }
        local_step_roles = {
            G2AdjointStructureRole.LOCAL_ONE_STEP_TANGENT_TERMINAL,
            G2AdjointStructureRole.LOCAL_ONE_STEP_INITIAL_COVECTOR,
        }
        if self.role in inclusive_step_roles:
            valid_step = self.step_index is not None and self.step_index <= step_count
        elif self.role in reverse_step_roles:
            valid_step = self.step_index is not None and self.step_index < step_count
        elif self.role in local_step_roles:
            valid_step = self.step_index in {0, step_count // 2}
        else:
            valid_step = self.step_index is None
        if not valid_step:
            raise ValueError("Gate 8B structural step coordinate drifted")
        geometry_roles = {
            G2AdjointStructureRole.RIESZ_GRADIENT,
            G2AdjointStructureRole.RIESZ_NORMAL,
            G2AdjointStructureRole.PROJECTED_GRADIENT,
            G2AdjointStructureRole.PROJECTED_TANGENT,
        }
        if self.role in geometry_roles:
            expected_direction_role = (
                _projected_direction_role(self.length_scale)
                if self.length_scale in G2_ADJOINT_H1_LENGTHS
                else None
            )
            if (
                expected_direction_role is None
                or self.direction_role is not expected_direction_role
                or self.direction_id is not None
            ):
                raise ValueError("Gate 8B structural geometry coordinate drifted")
        elif self.role in {
            G2AdjointStructureRole.RAW_TANGENT,
            G2AdjointStructureRole.NORMALIZED_DIRECTION,
            G2AdjointStructureRole.RETRACTION_ENDPOINT,
        }:
            direction_lengths = {
                G2AdjointDirectionRole.RETRACTION_D_RAW: None,
                G2AdjointDirectionRole.RETRACTION_D_M_ELL0: G2_ADJOINT_H1_LENGTHS[0],
                G2AdjointDirectionRole.RETRACTION_D_M_ELL1: G2_ADJOINT_H1_LENGTHS[1],
            }
            if (
                self.direction_role is None
                or self.direction_role not in direction_lengths
                or self.direction_id is None
            ):
                raise ValueError("Gate 8B structural direction coordinate drifted")
            expected_length = direction_lengths[self.direction_role]
            if self.length_scale != expected_length:
                raise ValueError("Gate 8B structural direction length scale drifted")
            if (
                self.role is G2AdjointStructureRole.RAW_TANGENT
                and self.direction_role is not G2AdjointDirectionRole.RETRACTION_D_RAW
            ):
                raise ValueError("Gate 8B raw-tangent structural role drifted")
        elif any(
            item is not None for item in (self.length_scale, self.direction_id, self.direction_role)
        ):
            raise ValueError("Gate 8B structural direction indices are extraneous")
        is_endpoint = self.role is G2AdjointStructureRole.RETRACTION_ENDPOINT
        if is_endpoint is not (self.epsilon in G2_ADJOINT_EPSILONS and self.sign is not None):
            raise ValueError("Gate 8B structural retraction coordinate drifted")
        return self


class G2AdjointArchivedStructureRetention(_StrictFrozenModel):
    retention: Literal[G2AdjointStructureRetentionKind.ARCHIVED]
    archive_role: G2AdjointStructureArchiveRole
    member_name: G2AdjointArchiveMemberName
    member_byte_sha256: Sha256Digest


class G2AdjointRegeneratedOnlyStructureRetention(_StrictFrozenModel):
    retention: Literal[G2AdjointStructureRetentionKind.REGENERATED_ONLY]


G2AdjointStructureRetention = Annotated[
    G2AdjointArchivedStructureRetention | G2AdjointRegeneratedOnlyStructureRetention,
    Field(discriminator="retention"),
]


class G2AdjointStructureEvidence(_StrictFrozenModel):
    structure_id: G2AdjointStructureId
    coordinate: G2AdjointStructureCoordinate
    coefficient_byte_sha256: Sha256Digest
    retention: G2AdjointStructureRetention
    field_norm: G2AdjointNorm
    divergence_numerator_norm: G2AdjointNorm
    divergence_denominator_norm: G2AdjointNorm
    divergence_relative_error: G2AdjointRelativeError
    hermitian_numerator_norm: G2AdjointNorm
    hermitian_denominator_norm: G2AdjointNorm
    hermitian_relative_error: G2AdjointRelativeError
    zero_mean_maximum: G2AdjointNonnegativeScalar
    outside_mask_maximum: G2AdjointNonnegativeScalar
    zero_mean_exact: GatePassedFlag
    outside_mask_exact: GatePassedFlag
    shape: tuple[Literal[3], Literal[32], Literal[32], Literal[32]]
    dtype: Literal["<c16"]
    layout: Literal["C"]
    gate_margin: NumericalMargin
    passed: GatePassedFlag

    @model_validator(mode="after")
    def structure_gate_is_reconstructed(self) -> Self:
        if (
            isinstance(self.retention, G2AdjointArchivedStructureRetention)
            and self.retention.member_byte_sha256 != self.coefficient_byte_sha256
        ):
            raise ValueError("Gate 8B archived structural coefficient digest drifted")
        divergence_denominator = max(
            self.divergence_denominator_norm,
            G2_ADJOINT_DENOMINATOR_FLOOR,
        )
        hermitian_denominator = max(
            self.hermitian_denominator_norm,
            G2_ADJOINT_DENOMINATOR_FLOOR,
        )
        expected_divergence = self.divergence_numerator_norm / divergence_denominator
        expected_hermitian = self.hermitian_numerator_norm / hermitian_denominator
        if not _same_scalar(self.divergence_relative_error, expected_divergence):
            raise ValueError("Gate 8B divergence ratio drifted")
        if not _same_scalar(self.hermitian_relative_error, expected_hermitian):
            raise ValueError("Gate 8B Hermitian ratio drifted")
        divergence_margins = tuple(
            G2_ADJOINT_STRUCTURAL_TOLERANCE
            - numerator / max(denominator, G2_ADJOINT_DENOMINATOR_FLOOR)
            for numerator, denominator in _cartesian_corners(
                (
                    _nonnegative_interval(
                        self.divergence_numerator_norm,
                        max(
                            self.divergence_numerator_norm,
                            self.divergence_denominator_norm,
                            G2_ADJOINT_DENOMINATOR_FLOOR,
                        ),
                    ),
                    _nonnegative_interval(
                        self.divergence_denominator_norm,
                        max(
                            self.divergence_numerator_norm,
                            self.divergence_denominator_norm,
                            G2_ADJOINT_DENOMINATOR_FLOOR,
                        ),
                    ),
                )
            )
        )
        hermitian_margins = tuple(
            G2_ADJOINT_STRUCTURAL_TOLERANCE
            - numerator / max(denominator, G2_ADJOINT_DENOMINATOR_FLOOR)
            for numerator, denominator in _cartesian_corners(
                (
                    _nonnegative_interval(
                        self.hermitian_numerator_norm,
                        max(
                            self.hermitian_numerator_norm,
                            self.hermitian_denominator_norm,
                            G2_ADJOINT_DENOMINATOR_FLOOR,
                        ),
                    ),
                    _nonnegative_interval(
                        self.hermitian_denominator_norm,
                        max(
                            self.hermitian_numerator_norm,
                            self.hermitian_denominator_norm,
                            G2_ADJOINT_DENOMINATOR_FLOOR,
                        ),
                    ),
                )
            )
        )
        exact_margin = (
            G2_ADJOINT_STRUCTURAL_TOLERANCE
            if self.zero_mean_exact and self.outside_mask_exact
            else -max(
                self.zero_mean_maximum,
                self.outside_mask_maximum,
                G2_ADJOINT_DENOMINATOR_FLOOR,
            )
        )
        expected_margin = min(
            *divergence_margins,
            *hermitian_margins,
            exact_margin,
        )
        if self.zero_mean_exact and self.zero_mean_maximum != 0.0:
            raise ValueError("Gate 8B zero-mean bytes conflict with measured maximum")
        if self.outside_mask_exact and self.outside_mask_maximum != 0.0:
            raise ValueError("Gate 8B outside-mask bytes conflict with measured maximum")
        if not _same_scalar(self.gate_margin, expected_margin):
            raise ValueError("Gate 8B structural margin drifted")
        if self.passed is not (expected_margin > 0.0):
            raise ValueError("Gate 8B structural verdict drifted")
        return self


class G2AdjointGramEvidence(_StrictFrozenModel):
    gate_id: G2AdjointGateId
    probe_id: G2AdjointFixtureId
    probe_role: G2AdjointProbeRole
    direction_pairing: G2AdjointRawScalar
    first_norm: G2AdjointNorm
    second_norm: G2AdjointNorm
    separation: G2AdjointGramSeparation
    gate_margin: NumericalMargin
    passed: GatePassedFlag

    @model_validator(mode="after")
    def gram_separation_gate_is_reconstructed(self) -> Self:
        if (
            self.probe_id != G2_ADJOINT_CONNECTED_RANK_THREE_PROBE_ID
            or self.probe_role is not G2AdjointProbeRole.CONNECTED_RANK_THREE
        ):
            raise ValueError("Gate 8B Gram probe role drifted")
        denominator = max(
            self.first_norm**2 * self.second_norm**2,
            G2_ADJOINT_DENOMINATOR_FLOOR,
        )
        expected_separation = 1.0 - self.direction_pairing**2 / denominator
        if not _same_scalar(self.separation, expected_separation):
            raise ValueError("Gate 8B Gram separation drifted")
        scale = max(
            abs(self.direction_pairing),
            self.first_norm * self.second_norm,
            G2_ADJOINT_DENOMINATOR_FLOOR,
        )
        first_interval, second_interval = _field_norm_intervals((self.first_norm, self.second_norm))
        margins = tuple(
            1.0
            - pairing**2 / max(first_norm**2 * second_norm**2, G2_ADJOINT_DENOMINATOR_FLOOR)
            - G2_ADJOINT_GRAM_SEPARATION_MINIMUM
            for pairing, first_norm, second_norm in _cartesian_corners(
                (
                    _uncertainty_interval(self.direction_pairing, scale),
                    first_interval,
                    second_interval,
                )
            )
        )
        norm_margin = _positive_field_norm_margin((self.first_norm, self.second_norm))
        expected_margin = min(*margins, norm_margin)
        if not _same_scalar(self.gate_margin, expected_margin):
            raise ValueError("Gate 8B Gram-separation margin drifted")
        if self.passed is not (expected_margin > 0.0):
            raise ValueError("Gate 8B Gram-separation verdict drifted")
        return self


class G2AdjointGradientNonvacuityEvidence(_StrictFrozenModel):
    gate_id: G2AdjointGateId
    schedule_run_id: G2AdjointRunId
    length_scale: G2AdjointLengthScale
    projected_gradient_norm: G2AdjointNorm
    riesz_gradient_norm: G2AdjointNorm
    normalized_ratio: G2AdjointNonnegativeScalar
    gate_margin: NumericalMargin
    passed: GatePassedFlag

    @model_validator(mode="after")
    def projected_gradient_gate_is_reconstructed(self) -> Self:
        denominator = max(self.riesz_gradient_norm**2, G2_ADJOINT_DENOMINATOR_FLOOR)
        expected_ratio = self.projected_gradient_norm**2 / denominator
        if not _same_scalar(self.normalized_ratio, expected_ratio):
            raise ValueError("Gate 8B projected-gradient nonvacuity ratio drifted")
        norm_scale = max(
            self.projected_gradient_norm,
            self.riesz_gradient_norm,
            G2_ADJOINT_DENOMINATOR_FLOOR,
        )
        margins = tuple(
            projected_norm**2 / max(riesz_norm**2, G2_ADJOINT_DENOMINATOR_FLOOR)
            - G2_ADJOINT_NONVACUITY_MINIMUM
            for projected_norm, riesz_norm in _cartesian_corners(
                (
                    _nonnegative_interval(
                        self.projected_gradient_norm,
                        norm_scale,
                    ),
                    _nonnegative_interval(self.riesz_gradient_norm, norm_scale),
                )
            )
        )
        expected_margin = min(margins)
        if not _same_scalar(self.gate_margin, expected_margin):
            raise ValueError("Gate 8B projected-gradient nonvacuity margin drifted")
        if self.passed is not (expected_margin > 0.0):
            raise ValueError("Gate 8B projected-gradient nonvacuity verdict drifted")
        return self


class G2AdjointFieldArchiveLink(_StrictFrozenModel):
    member_name: G2AdjointArchiveMemberName
    byte_sha256: Sha256Digest


class G2AdjointProjectedGradientFields(_StrictFrozenModel):
    schedule_run_id: G2AdjointRunId
    length_scale: G2AdjointLengthScale
    direction_role: G2AdjointDirectionRole
    riesz_gradient: G2AdjointFieldArchiveLink
    projected_gradient: G2AdjointFieldArchiveLink
    projected_tangent: G2AdjointFieldArchiveLink
    projected_tangent_enstrophy: G2AdjointNonnegativeScalar
    recomputed_projected_tangent_enstrophy: G2AdjointNonnegativeScalar

    @model_validator(mode="after")
    def field_roles_and_links_are_exact(self) -> Self:
        if self.direction_role is not _projected_direction_role(self.length_scale):
            raise ValueError("Gate 8B projected-gradient field role drifted")
        member_names = (
            self.riesz_gradient.member_name,
            self.projected_gradient.member_name,
            self.projected_tangent.member_name,
        )
        if len(set(member_names)) != len(member_names):
            raise ValueError("Gate 8B projected-gradient field links overlap")
        if not _same_binary64(
            self.projected_tangent_enstrophy,
            self.recomputed_projected_tangent_enstrophy,
        ):
            raise ValueError("Gate 8B projected-tangent member enstrophy link drifted")
        return self


class G2AdjointRawTangentFields(_StrictFrozenModel):
    schedule_run_id: G2AdjointRunId
    normalized_direction_id: G2AdjointDirectionId
    direction_role: Literal[G2AdjointDirectionRole.RETRACTION_D_RAW]
    source_tangent: G2AdjointFieldArchiveLink
    source_tangent_enstrophy: G2AdjointPositiveScalar
    recomputed_source_tangent_enstrophy: G2AdjointPositiveScalar

    @model_validator(mode="after")
    def raw_tangent_member_enstrophy_is_exact(self) -> Self:
        if not _same_binary64(
            self.source_tangent_enstrophy,
            self.recomputed_source_tangent_enstrophy,
        ):
            raise ValueError("Gate 8B raw-tangent member enstrophy link drifted")
        return self


class G2AdjointAvailableProjectedGradient(_StrictFrozenModel):
    schedule_run_id: G2AdjointRunId
    length_scale: G2AdjointLengthScale
    direction_role: G2AdjointDirectionRole
    availability: Literal[G2AdjointAvailabilityStatus.AVAILABLE]
    projected_tangent_enstrophy: G2AdjointPositiveScalar
    normalized_direction_id: G2AdjointDirectionId

    @model_validator(mode="after")
    def available_role_is_exact(self) -> Self:
        if self.direction_role is not _projected_direction_role(self.length_scale):
            raise ValueError("Gate 8B available projected-gradient role drifted")
        return self


class G2AdjointUnavailableProjectedGradient(_StrictFrozenModel):
    schedule_run_id: G2AdjointRunId
    length_scale: G2AdjointLengthScale
    direction_role: G2AdjointDirectionRole
    availability: Literal[G2AdjointAvailabilityStatus.UNAVAILABLE_EXACT_ZERO]
    projected_tangent_enstrophy: G2AdjointNonnegativeScalar

    @model_validator(mode="after")
    def unavailable_role_and_zero_are_exact(self) -> Self:
        if self.direction_role is not _projected_direction_role(self.length_scale):
            raise ValueError("Gate 8B unavailable projected-gradient role drifted")
        if self.projected_tangent_enstrophy != 0.0:
            raise ValueError("Gate 8B unavailable projected gradient is not exact zero")
        return self


G2AdjointProjectedGradientAvailability = Annotated[
    G2AdjointAvailableProjectedGradient | G2AdjointUnavailableProjectedGradient,
    Field(discriminator="availability"),
]


def _availability_row_id(
    value: G2AdjointProjectedGradientAvailability,
) -> G2AdjointLedgerRowId:
    return f"availability:{value.schedule_run_id}:{value.direction_role.value}"


class G2AdjointNormalizedDirectionEvidence(_StrictFrozenModel):
    schedule_run_id: G2AdjointRunId
    length_scale: G2AdjointLengthScale | None
    direction_id: G2AdjointDirectionId
    direction_role: G2AdjointDirectionRole
    source_tangent_archive_link: G2AdjointFieldArchiveLink
    source_tangent_enstrophy: G2AdjointPositiveScalar
    recomputed_source_tangent_enstrophy: G2AdjointPositiveScalar
    normalization_scale: G2AdjointPositiveScalar
    scale_formula: G2AdjointPositiveScalar
    normalized_direction_archive_link: G2AdjointFieldArchiveLink
    post_projection_enstrophy: G2AdjointPositiveScalar
    recomputed_member_enstrophy: G2AdjointPositiveScalar
    target_enstrophy: Enstrophy = G2_ADJOINT_TARGET_ENSTROPHY
    scale_relative_error: G2AdjointRelativeError
    map_relative_error: G2AdjointRelativeError
    target_relative_error: G2AdjointRelativeError
    gate_margin: NumericalMargin
    normalized_to_target_enstrophy: Literal[True] = True
    construction_passed: Literal[True] = True

    @model_validator(mode="after")
    def normalized_direction_construction_is_exact(self) -> Self:
        expected_role = (
            G2AdjointDirectionRole.RETRACTION_D_RAW
            if self.length_scale is None
            else _projected_direction_role(self.length_scale)
        )
        if self.direction_role is not expected_role:
            raise ValueError("Gate 8B normalized-direction role drifted")
        if self.source_tangent_archive_link.member_name == (
            self.normalized_direction_archive_link.member_name
        ):
            raise ValueError("Gate 8B direction source and result archive links overlap")
        if self.target_enstrophy != G2_ADJOINT_TARGET_ENSTROPHY:
            raise ValueError("Gate 8B normalized-direction target enstrophy drifted")
        expected = _direction_construction_metrics(
            self.source_tangent_enstrophy,
            self.normalization_scale,
            self.post_projection_enstrophy,
        )
        if not _same_binary64(self.normalization_scale, expected[0]):
            raise ValueError("Gate 8B direction normalization scale drifted")
        if not _same_binary64(
            self.source_tangent_enstrophy,
            self.recomputed_source_tangent_enstrophy,
        ):
            raise ValueError("Gate 8B direction source enstrophy link drifted")
        if not _same_binary64(self.scale_formula, expected[0]):
            raise ValueError("Gate 8B direction scale formula drifted")
        if not _same_binary64(
            self.post_projection_enstrophy,
            self.recomputed_member_enstrophy,
        ):
            raise ValueError("Gate 8B direction member enstrophy link drifted")
        recorded_errors = (
            self.scale_relative_error,
            self.map_relative_error,
            self.target_relative_error,
        )
        if any(
            not _same_binary64(recorded, reconstructed)
            for recorded, reconstructed in zip(recorded_errors, expected[1:4], strict=True)
        ):
            raise ValueError("Gate 8B direction construction error drifted")
        if not _same_binary64(self.gate_margin, expected[4]):
            raise ValueError("Gate 8B direction construction margin drifted")
        if expected[4] <= 0.0:
            raise ValueError("Gate 8B direction construction did not pass")
        return self


class G2AdjointRetractionEndpointEvidence(_StrictFrozenModel):
    gate_id: G2AdjointGateId
    epsilon: FiniteDifferenceEpsilon
    sign: Literal["minus", "plus"]
    terminal_enstrophy: G2AdjointNonnegativeScalar
    target_enstrophy: Enstrophy
    padding_scale: G2AdjointPositiveScalar
    relative_error: G2AdjointRelativeError
    gate_margin: NumericalMargin
    passed: GatePassedFlag

    @model_validator(mode="after")
    def endpoint_enstrophy_gate_is_reconstructed(self) -> Self:
        if self.epsilon not in G2_ADJOINT_EPSILONS:
            raise ValueError("Gate 8B retraction epsilon drifted")
        if self.target_enstrophy != G2_ADJOINT_TARGET_ENSTROPHY:
            raise ValueError("Gate 8B retraction enstrophy target drifted")
        expected_error = _relative_error(self.terminal_enstrophy, self.target_enstrophy)
        if not _same_scalar(self.relative_error, expected_error):
            raise ValueError("Gate 8B retraction enstrophy error drifted")
        margins = tuple(
            G2_ADJOINT_STRUCTURAL_TOLERANCE - _relative_error(enstrophy, self.target_enstrophy)
            for enstrophy in _nonnegative_interval(
                self.terminal_enstrophy,
                self.padding_scale,
            )
        )
        expected_margin = min(margins)
        if not _same_scalar(self.gate_margin, expected_margin):
            raise ValueError("Gate 8B retraction enstrophy margin drifted")
        if self.passed is not (expected_margin > 0.0):
            raise ValueError("Gate 8B retraction enstrophy verdict drifted")
        return self


class G2AdjointRetractionDerivativeSample(_StrictFrozenModel):
    gate_id: G2AdjointGateId
    epsilon: FiniteDifferenceEpsilon
    error_norm: G2AdjointNorm
    centered_norm: G2AdjointNorm
    target_norm: G2AdjointNorm
    relative_error: G2AdjointRelativeError
    tolerance: GateThreshold
    gate_margin: NumericalMargin
    passed: GatePassedFlag

    @model_validator(mode="after")
    def centered_derivative_gate_is_reconstructed(self) -> Self:
        if self.epsilon not in G2_ADJOINT_EPSILONS:
            raise ValueError("Gate 8B centered-retraction epsilon drifted")
        expected_tolerance = (
            G2_ADJOINT_RETRACTION_PRIMARY_TOLERANCE
            if self.epsilon == G2_ADJOINT_PRIMARY_EPSILON
            else G2_ADJOINT_RETRACTION_ADJACENT_TOLERANCE
        )
        if self.tolerance != expected_tolerance:
            raise ValueError("Gate 8B centered-retraction tolerance drifted")
        scale = max(self.centered_norm, self.target_norm, G2_ADJOINT_DENOMINATOR_FLOOR)
        expected_error = self.error_norm / scale
        if not _same_scalar(self.relative_error, expected_error):
            raise ValueError("Gate 8B centered-retraction error drifted")
        error_interval, centered_interval, target_interval = _field_norm_intervals(
            (self.error_norm, self.centered_norm, self.target_norm)
        )
        margins = tuple(
            expected_tolerance
            - error_norm / max(centered_norm, target_norm, G2_ADJOINT_DENOMINATOR_FLOOR)
            for error_norm, centered_norm, target_norm in _cartesian_corners(
                (
                    error_interval,
                    centered_interval,
                    target_interval,
                )
            )
        )
        norm_margin = min(
            centered_interval[0] / max(self.centered_norm, G2_ADJOINT_DENOMINATOR_FLOOR),
            target_interval[0] / max(self.target_norm, G2_ADJOINT_DENOMINATOR_FLOOR),
        )
        expected_margin = min(*margins, norm_margin)
        if not _same_scalar(self.gate_margin, expected_margin):
            raise ValueError("Gate 8B centered-retraction margin drifted")
        if self.passed is not (expected_margin > 0.0):
            raise ValueError("Gate 8B centered-retraction verdict drifted")
        return self


class G2AdjointRetractionEvidence(_StrictFrozenModel):
    gate_id: G2AdjointGateId
    schedule_run_id: G2AdjointRunId
    direction_id: G2AdjointDirectionId
    direction_role: G2AdjointDirectionRole
    length_scale: G2AdjointLengthScale | None
    analytic_derivative: G2AdjointFieldIdentityEvidence
    endpoints: tuple[G2AdjointRetractionEndpointEvidence, ...]
    centered_derivatives: tuple[G2AdjointRetractionDerivativeSample, ...]
    gate_margin: NumericalMargin
    passed: GatePassedFlag

    @model_validator(mode="after")
    def retraction_family_is_reconstructed(self) -> Self:
        expected_role = {
            None: G2AdjointDirectionRole.RETRACTION_D_RAW,
            G2_ADJOINT_H1_LENGTHS[0]: G2AdjointDirectionRole.RETRACTION_D_M_ELL0,
            G2_ADJOINT_H1_LENGTHS[1]: G2AdjointDirectionRole.RETRACTION_D_M_ELL1,
        }.get(self.length_scale)
        if self.direction_role is not expected_role:
            raise ValueError("Gate 8B retraction direction role drifted")
        if (
            self.analytic_derivative.kind is not G2AdjointFieldIdentityKind.RETRACTION_DERIVATIVE
            or self.analytic_derivative.schedule_run_id != self.schedule_run_id
            or self.analytic_derivative.length_scale != self.length_scale
        ):
            raise ValueError("Gate 8B retraction analytic derivative cross-reference drifted")
        expected_endpoints = tuple(
            (epsilon, sign) for epsilon in G2_ADJOINT_EPSILONS for sign in ("minus", "plus")
        )
        if tuple((item.epsilon, item.sign) for item in self.endpoints) != expected_endpoints:
            raise ValueError("Gate 8B retraction endpoint order drifted")
        if tuple(item.epsilon for item in self.centered_derivatives) != G2_ADJOINT_EPSILONS:
            raise ValueError("Gate 8B centered-retraction sweep drifted")
        for epsilon in G2_ADJOINT_EPSILONS:
            epsilon_endpoints = tuple(item for item in self.endpoints if item.epsilon == epsilon)
            padding_scale = max(
                *(item.terminal_enstrophy for item in epsilon_endpoints),
                G2_ADJOINT_TARGET_ENSTROPHY,
                G2_ADJOINT_DENOMINATOR_FLOOR,
            )
            if any(
                not _same_scalar(item.padding_scale, padding_scale) for item in epsilon_endpoints
            ):
                raise ValueError("Gate 8B retraction enstrophy padding scale drifted")
        primary = self.centered_derivatives[G2_ADJOINT_EPSILONS.index(G2_ADJOINT_PRIMARY_EPSILON)]
        adjacent = tuple(
            item
            for item in self.centered_derivatives
            if item.epsilon in G2_ADJOINT_ADJACENT_EPSILONS
        )
        expected_margin = min(
            self.analytic_derivative.gate_margin,
            *(item.gate_margin for item in self.endpoints),
            primary.gate_margin,
            max(item.gate_margin for item in adjacent),
        )
        if not _same_scalar(self.gate_margin, expected_margin):
            raise ValueError("Gate 8B retraction-family margin drifted")
        if self.passed is not (expected_margin > 0.0):
            raise ValueError("Gate 8B retraction-family verdict drifted")
        return self


class G2AdjointExactTargetEvidence(_StrictFrozenModel):
    gate_id: G2AdjointGateId
    kind: G2AdjointExactTargetKind
    fixture_id: G2AdjointFixtureId
    schedule_run_id: G2AdjointRunId
    length_scale: G2AdjointLengthScale | None
    mode_squared_radius: ShellSquaredRadius | None
    recorded_value: G2AdjointRawScalar
    analytic_target: G2AdjointRawScalar
    relative_error: G2AdjointRelativeError
    tolerance: GateThreshold
    gate_margin: NumericalMargin
    passed: GatePassedFlag

    @model_validator(mode="after")
    def exact_target_gate_is_reconstructed(self) -> Self:
        if self.kind is G2AdjointExactTargetKind.UNIT_SHEAR_ADJOINT:
            if (
                self.fixture_id != "unit_shear"
                or self.length_scale is not None
                or self.mode_squared_radius is not None
            ):
                raise ValueError("Gate 8B exact-shear target shape drifted")
            expected_target = (
                2.0
                * pi**2
                * exp(-2.0 * G2_ADJOINT_VISCOSITY * (2.0 * pi) ** 2 * G2_ADJOINT_FINAL_TIME)
            )
        elif self.kind is G2AdjointExactTargetKind.SPARSE_SHEAR_ENSTROPHY:
            if (
                self.fixture_id not in {"sparse_sine_shear", "sparse_cosine_shear"}
                or self.length_scale is not None
                or self.mode_squared_radius is not None
            ):
                raise ValueError("Gate 8B sparse-shear target shape drifted")
            expected_target = pi**2
        else:
            if self.fixture_id != "h1_multiplier":
                raise ValueError("Gate 8B multiplier fixture identity drifted")
            if self.length_scale not in G2_ADJOINT_H1_LENGTHS:
                raise ValueError("Gate 8B multiplier length scale drifted")
            if self.mode_squared_radius is None:
                raise ValueError("Gate 8B multiplier target lacks a Fourier radius")
            expected_target = 1.0 + self.length_scale**2 * (2.0 * pi) ** 2 * (
                self.mode_squared_radius
            )
        if self.analytic_target != expected_target:
            raise ValueError("Gate 8B analytic target drifted")
        if self.tolerance != G2_ADJOINT_STRUCTURAL_TOLERANCE:
            raise ValueError("Gate 8B exact-target tolerance drifted")
        expected_error = _relative_error(self.recorded_value, self.analytic_target)
        if not _same_scalar(self.relative_error, expected_error):
            raise ValueError("Gate 8B exact-target relative error drifted")
        scale = max(
            abs(self.recorded_value),
            abs(self.analytic_target),
            G2_ADJOINT_DENOMINATOR_FLOOR,
        )
        margins = tuple(
            self.tolerance - _relative_error(recorded, self.analytic_target)
            for recorded in _uncertainty_interval(self.recorded_value, scale)
        )
        expected_margin = min(margins)
        if not _same_scalar(self.gate_margin, expected_margin):
            raise ValueError("Gate 8B exact-target margin drifted")
        if self.passed is not (expected_margin > 0.0):
            raise ValueError("Gate 8B exact-target verdict drifted")
        return self


class G2AdjointFiniteDifferenceSample(_StrictFrozenModel):
    gate_id: G2AdjointGateId
    kind: G2AdjointFiniteDifferenceKind
    epsilon: FiniteDifferenceEpsilon
    plus_functional: G2AdjointRawScalar
    minus_functional: G2AdjointRawScalar
    reference_derivative: G2AdjointRawScalar
    padding_scale: G2AdjointPositiveScalar
    finite_difference_derivative: G2AdjointRawScalar
    relative_error: G2AdjointRelativeError
    tolerance: GateThreshold
    gate_margin: NumericalMargin
    passed: GatePassedFlag

    @model_validator(mode="after")
    def finite_difference_sample_is_reconstructed(self) -> Self:
        if self.epsilon not in G2_ADJOINT_EPSILONS:
            raise ValueError("Gate 8B finite-difference epsilon drifted")
        expected_tolerance = (
            G2_ADJOINT_PRIMARY_FD_TOLERANCE
            if self.epsilon == G2_ADJOINT_PRIMARY_EPSILON
            else G2_ADJOINT_ADJACENT_FD_TOLERANCE
        )
        if self.tolerance != expected_tolerance:
            raise ValueError("Gate 8B finite-difference tolerance drifted")
        expected_derivative = (self.plus_functional - self.minus_functional) / (2.0 * self.epsilon)
        expected_error = _relative_error(expected_derivative, self.reference_derivative)
        if not _same_scalar(self.finite_difference_derivative, expected_derivative):
            raise ValueError("Gate 8B centered finite difference drifted")
        if not _same_scalar(self.relative_error, expected_error):
            raise ValueError("Gate 8B finite-difference relative error drifted")
        corners = _cartesian_corners(
            (
                _uncertainty_interval(self.plus_functional, self.padding_scale),
                _uncertainty_interval(self.minus_functional, self.padding_scale),
                _uncertainty_interval(self.reference_derivative, self.padding_scale),
            )
        )
        margins = tuple(
            expected_tolerance
            - _relative_error(
                (plus_value - minus_value) / (2.0 * self.epsilon),
                reference,
            )
            for plus_value, minus_value, reference in corners
        )
        sign_margins: tuple[NumericalMargin, ...] = ()
        if self.kind is G2AdjointFiniteDifferenceKind.MANIFOLD_H1_DIRECTION:
            sign_margins = tuple(
                min(
                    (plus_value - minus_value) / (2.0 * self.epsilon),
                    reference,
                )
                / self.padding_scale
                for plus_value, minus_value, reference in corners
            )
        expected_margin = min(*margins, *sign_margins)
        if not _same_scalar(self.gate_margin, expected_margin):
            raise ValueError("Gate 8B finite-difference margin drifted")
        if self.passed is not (expected_margin > 0.0):
            raise ValueError("Gate 8B finite-difference sample verdict drifted")
        return self


class G2AdjointFiniteDifferenceFamily(_StrictFrozenModel):
    gate_id: G2AdjointGateId
    kind: G2AdjointFiniteDifferenceKind
    schedule_run_id: G2AdjointRunId
    step_index: StepIndex | None
    pairing_gate_id: G2AdjointGateId | None
    direction_id: G2AdjointDirectionId
    direction_role: G2AdjointDirectionRole
    length_scale: G2AdjointLengthScale | None
    terminal_enstrophy: G2AdjointNonnegativeScalar | None
    operator_pairing_scale: G2AdjointPositiveScalar | None
    samples: tuple[
        G2AdjointFiniteDifferenceSample,
        G2AdjointFiniteDifferenceSample,
        G2AdjointFiniteDifferenceSample,
        G2AdjointFiniteDifferenceSample,
        G2AdjointFiniteDifferenceSample,
    ]
    nonvacuity_ratio: G2AdjointNonnegativeScalar | None
    nonvacuity_margin: NumericalMargin | None
    gate_margin: NumericalMargin
    passed: GatePassedFlag

    @model_validator(mode="after")
    def finite_difference_family_is_reconstructed(self) -> Self:
        if tuple(item.epsilon for item in self.samples) != G2_ADJOINT_EPSILONS:
            raise ValueError("Gate 8B finite-difference family order drifted")
        if any(item.kind is not self.kind for item in self.samples):
            raise ValueError("Gate 8B finite-difference family kind drifted")
        if self.kind is G2AdjointFiniteDifferenceKind.NONLINEAR_TRANSPOSE:
            schedule_counts = {run_id: count for run_id, _, count in G2_ADJOINT_SCHEDULES}
            if self.schedule_run_id not in schedule_counts or self.step_index not in {
                0,
                schedule_counts[self.schedule_run_id] // 2,
            }:
                raise ValueError("Gate 8B operator finite-difference step drifted")
            if self.length_scale is not None:
                raise ValueError("Gate 8B operator finite difference has a length scale")
            if self.pairing_gate_id is None:
                raise ValueError("Gate 8B operator finite difference lacks its pairing gate")
        elif self.step_index is not None:
            raise ValueError("Gate 8B objective finite difference has a step index")
        elif self.pairing_gate_id is not None:
            raise ValueError("Gate 8B objective finite difference has a pairing gate")
        if self.kind is G2AdjointFiniteDifferenceKind.MANIFOLD_H1_DIRECTION:
            if self.length_scale not in G2_ADJOINT_H1_LENGTHS:
                raise ValueError("Gate 8B H1 manifold finite-difference length drifted")
        elif self.length_scale is not None:
            raise ValueError("Gate 8B finite-difference length-scale shape drifted")
        expected_role = {
            G2AdjointFiniteDifferenceKind.NONLINEAR_TRANSPOSE: (
                G2AdjointDirectionRole.GATE8A_H_RAW
            ),
            G2AdjointFiniteDifferenceKind.UNCONSTRAINED_OBJECTIVE: (
                G2AdjointDirectionRole.GATE8A_H_RAW
            ),
            G2AdjointFiniteDifferenceKind.MANIFOLD_RAW_DIRECTION: (
                G2AdjointDirectionRole.RETRACTION_D_RAW
            ),
            G2AdjointFiniteDifferenceKind.MANIFOLD_H1_DIRECTION: (
                G2AdjointDirectionRole.RETRACTION_D_M_ELL0
                if self.length_scale == G2_ADJOINT_H1_LENGTHS[0]
                else G2AdjointDirectionRole.RETRACTION_D_M_ELL1
            ),
        }[self.kind]
        if self.direction_role is not expected_role:
            raise ValueError("Gate 8B finite-difference direction role drifted")
        if (
            expected_role is G2AdjointDirectionRole.GATE8A_H_RAW
            and self.direction_id != G2_ADJOINT_GATE8A_H_RAW_DIRECTION_ID
        ):
            raise ValueError("Gate 8B Gate 8A direction identity drifted")
        primary = self.samples[G2_ADJOINT_EPSILONS.index(G2_ADJOINT_PRIMARY_EPSILON)]
        adjacent = tuple(
            item for item in self.samples if item.epsilon in G2_ADJOINT_ADJACENT_EPSILONS
        )
        requires_nondegeneracy = self.kind is not G2AdjointFiniteDifferenceKind.NONLINEAR_TRANSPOSE
        if requires_nondegeneracy:
            if self.terminal_enstrophy is None or self.operator_pairing_scale is not None:
                raise ValueError("Gate 8B objective derivative requires terminal enstrophy")
            expected_padding_scales = tuple(
                max(
                    abs(item.finite_difference_derivative),
                    abs(item.reference_derivative),
                    self.terminal_enstrophy,
                    G2_ADJOINT_DENOMINATOR_FLOOR,
                )
                for item in self.samples
            )
            if any(
                not _same_scalar(item.padding_scale, expected_scale)
                for item, expected_scale in zip(
                    self.samples,
                    expected_padding_scales,
                    strict=True,
                )
            ):
                raise ValueError("Gate 8B objective finite-difference padding scale drifted")
            expected_ratio = abs(primary.reference_derivative) / max(
                self.terminal_enstrophy,
                G2_ADJOINT_DENOMINATOR_FLOOR,
            )
            nonvacuity_margins = tuple(
                abs(reference) / max(enstrophy, G2_ADJOINT_DENOMINATOR_FLOOR)
                - G2_ADJOINT_NONVACUITY_MINIMUM
                for reference, enstrophy in _cartesian_corners(
                    (
                        _uncertainty_interval(
                            primary.reference_derivative,
                            primary.padding_scale,
                        ),
                        _nonnegative_interval(
                            self.terminal_enstrophy,
                            self.terminal_enstrophy,
                        ),
                    )
                )
            )
            expected_nondegeneracy_margin = min(nonvacuity_margins)
            if self.nonvacuity_ratio is None or self.nonvacuity_margin is None:
                raise ValueError("Gate 8B objective derivative lacks nonvacuity evidence")
            if not _same_scalar(self.nonvacuity_ratio, expected_ratio):
                raise ValueError("Gate 8B derivative nonvacuity ratio drifted")
            if not _same_scalar(self.nonvacuity_margin, expected_nondegeneracy_margin):
                raise ValueError("Gate 8B derivative nonvacuity margin drifted")
        else:
            if (
                self.terminal_enstrophy is not None
                or self.nonvacuity_ratio is not None
                or self.nonvacuity_margin is not None
                or self.operator_pairing_scale is None
            ):
                raise ValueError("Gate 8B operator difference has objective-only evidence")
            if any(
                not _same_scalar(item.padding_scale, self.operator_pairing_scale)
                for item in self.samples
            ):
                raise ValueError("Gate 8B operator finite-difference padding scale drifted")
            expected_nondegeneracy_margin = G2_ADJOINT_PRIMARY_FD_TOLERANCE
        expected_margin = min(
            primary.gate_margin,
            max(item.gate_margin for item in adjacent),
            expected_nondegeneracy_margin,
        )
        if not _same_scalar(self.gate_margin, expected_margin):
            raise ValueError("Gate 8B finite-difference family margin drifted")
        if self.passed is not (expected_margin > 0.0):
            raise ValueError("Gate 8B finite-difference family verdict drifted")
        return self


class G2AdjointPairingPrimitivesInput(_StrictFrozenModel):
    gate_id: G2AdjointGateId
    kind: G2AdjointPairingKind
    schedule_run_id: G2AdjointRunId
    step_index: StepIndex | None
    probe_id: G2AdjointFixtureId | None
    probe_role: G2AdjointProbeRole | None
    direction_id: G2AdjointDirectionId
    direction_role: G2AdjointDirectionRole
    primitives: G2AdjointPairingPrimitives
    left_action_norm: G2AdjointNorm
    right_action_norm: G2AdjointNorm


class G2AdjointTangencyPrimitives(_StrictFrozenModel):
    gate_id: G2AdjointGateId
    schedule_run_id: G2AdjointRunId
    length_scale: G2AdjointLengthScale | None
    normal_pairing: G2AdjointRawScalar
    normal_norm: G2AdjointNorm
    direction_norm: G2AdjointNorm


class G2AdjointRieszPrimitives(_StrictFrozenModel):
    gate_id: G2AdjointGateId
    schedule_run_id: G2AdjointRunId
    length_scale: G2AdjointLengthScale
    direction_id: G2AdjointDirectionId
    direction_role: G2AdjointDirectionRole
    primitives: G2AdjointPairingPrimitives


class G2AdjointFieldIdentityPrimitives(_StrictFrozenModel):
    gate_id: G2AdjointGateId
    kind: G2AdjointFieldIdentityKind
    schedule_run_id: G2AdjointRunId
    length_scale: G2AdjointLengthScale | None
    error_norm: G2AdjointNorm
    left_norm: G2AdjointNorm
    right_norm: G2AdjointNorm


class G2AdjointAnalyticZeroPrimitives(_StrictFrozenModel):
    gate_id: G2AdjointGateId
    kind: G2AdjointAnalyticZeroKind
    schedule_run_id: G2AdjointRunId
    length_scale: G2AdjointLengthScale | None
    numerator: G2AdjointNonnegativeScalar
    denominator_left_norm: G2AdjointNorm
    denominator_right_norm: G2AdjointNorm | None


class G2AdjointStructurePrimitives(_StrictFrozenModel):
    structure_id: G2AdjointStructureId
    coordinate: G2AdjointStructureCoordinate
    coefficient_byte_sha256: Sha256Digest
    retention: G2AdjointStructureRetention
    field_norm: G2AdjointNorm
    divergence_numerator_norm: G2AdjointNorm
    divergence_denominator_norm: G2AdjointNorm
    hermitian_numerator_norm: G2AdjointNorm
    hermitian_denominator_norm: G2AdjointNorm
    zero_mean_maximum: G2AdjointNonnegativeScalar
    outside_mask_maximum: G2AdjointNonnegativeScalar
    zero_mean_exact: GatePassedFlag
    outside_mask_exact: GatePassedFlag
    shape: tuple[Literal[3], Literal[32], Literal[32], Literal[32]]
    dtype: Literal["<c16"]
    layout: Literal["C"]


class G2AdjointGramPrimitives(_StrictFrozenModel):
    gate_id: G2AdjointGateId
    probe_id: G2AdjointFixtureId
    probe_role: G2AdjointProbeRole
    direction_pairing: G2AdjointRawScalar
    first_norm: G2AdjointNorm
    second_norm: G2AdjointNorm


class G2AdjointGradientNonvacuityPrimitives(_StrictFrozenModel):
    gate_id: G2AdjointGateId
    schedule_run_id: G2AdjointRunId
    length_scale: G2AdjointLengthScale
    projected_gradient_norm: G2AdjointNorm
    riesz_gradient_norm: G2AdjointNorm


class G2AdjointRetractionEndpointPrimitives(_StrictFrozenModel):
    gate_id: G2AdjointGateId
    epsilon: FiniteDifferenceEpsilon
    sign: Literal["minus", "plus"]
    terminal_enstrophy: G2AdjointNonnegativeScalar
    target_enstrophy: Enstrophy
    padding_scale: G2AdjointPositiveScalar


class G2AdjointRetractionDerivativePrimitives(_StrictFrozenModel):
    gate_id: G2AdjointGateId
    epsilon: FiniteDifferenceEpsilon
    error_norm: G2AdjointNorm
    centered_norm: G2AdjointNorm
    target_norm: G2AdjointNorm


class G2AdjointRetractionPrimitives(_StrictFrozenModel):
    gate_id: G2AdjointGateId
    schedule_run_id: G2AdjointRunId
    direction_id: G2AdjointDirectionId
    direction_role: G2AdjointDirectionRole
    length_scale: G2AdjointLengthScale | None
    analytic_derivative: G2AdjointFieldIdentityEvidence
    endpoints: tuple[G2AdjointRetractionEndpointEvidence, ...]
    centered_derivatives: tuple[G2AdjointRetractionDerivativeSample, ...]


class G2AdjointExactTargetPrimitives(_StrictFrozenModel):
    gate_id: G2AdjointGateId
    kind: G2AdjointExactTargetKind
    fixture_id: G2AdjointFixtureId
    schedule_run_id: G2AdjointRunId
    length_scale: G2AdjointLengthScale | None
    mode_squared_radius: ShellSquaredRadius | None
    recorded_value: G2AdjointRawScalar


class G2AdjointFiniteDifferenceSamplePrimitives(_StrictFrozenModel):
    gate_id: G2AdjointGateId
    kind: G2AdjointFiniteDifferenceKind
    epsilon: FiniteDifferenceEpsilon
    plus_functional: G2AdjointRawScalar
    minus_functional: G2AdjointRawScalar
    reference_derivative: G2AdjointRawScalar
    padding_scale: G2AdjointPositiveScalar


class G2AdjointFiniteDifferenceFamilyPrimitives(_StrictFrozenModel):
    gate_id: G2AdjointGateId
    kind: G2AdjointFiniteDifferenceKind
    schedule_run_id: G2AdjointRunId
    step_index: StepIndex | None
    pairing_gate_id: G2AdjointGateId | None
    direction_id: G2AdjointDirectionId
    direction_role: G2AdjointDirectionRole
    length_scale: G2AdjointLengthScale | None
    terminal_enstrophy: G2AdjointNonnegativeScalar | None
    operator_pairing_scale: G2AdjointPositiveScalar | None
    samples: tuple[
        G2AdjointFiniteDifferenceSample,
        G2AdjointFiniteDifferenceSample,
        G2AdjointFiniteDifferenceSample,
        G2AdjointFiniteDifferenceSample,
        G2AdjointFiniteDifferenceSample,
    ]


class G2AdjointProjectedGradientAvailabilityPrimitives(_StrictFrozenModel):
    schedule_run_id: G2AdjointRunId
    length_scale: G2AdjointLengthScale
    direction_role: G2AdjointDirectionRole
    projected_tangent_enstrophy: G2AdjointRawScalar
    recomputed_projected_tangent_enstrophy: G2AdjointRawScalar
    normalized_direction_id: G2AdjointDirectionId | None

    @model_validator(mode="after")
    def branch_inputs_are_exact(self) -> Self:
        if self.direction_role is not _projected_direction_role(self.length_scale):
            raise ValueError("Gate 8B projected-gradient availability role drifted")
        if not _same_binary64(
            self.projected_tangent_enstrophy,
            self.recomputed_projected_tangent_enstrophy,
        ):
            raise ValueError("Gate 8B projected-gradient enstrophy recomputation drifted")
        if self.projected_tangent_enstrophy < 0.0:
            raise ValueError("Gate 8B projected-gradient enstrophy is negative")
        if (self.projected_tangent_enstrophy == 0.0) is not (self.normalized_direction_id is None):
            raise ValueError("Gate 8B projected-gradient branch inputs disagree")
        return self


class G2AdjointNormalizedDirectionPrimitives(_StrictFrozenModel):
    schedule_run_id: G2AdjointRunId
    length_scale: G2AdjointLengthScale | None
    direction_id: G2AdjointDirectionId
    direction_role: G2AdjointDirectionRole
    source_tangent_archive_link: G2AdjointFieldArchiveLink
    source_tangent_enstrophy: G2AdjointPositiveScalar
    recomputed_source_tangent_enstrophy: G2AdjointPositiveScalar
    normalization_scale: G2AdjointPositiveScalar
    normalized_direction_archive_link: G2AdjointFieldArchiveLink
    post_projection_enstrophy: G2AdjointPositiveScalar
    recomputed_member_enstrophy: G2AdjointPositiveScalar

    @model_validator(mode="after")
    def raw_construction_is_exact_and_stable(self) -> Self:
        expected_role = (
            G2AdjointDirectionRole.RETRACTION_D_RAW
            if self.length_scale is None
            else _projected_direction_role(self.length_scale)
        )
        if self.direction_role is not expected_role:
            raise ValueError("Gate 8B normalized-direction primitive role drifted")
        if self.source_tangent_archive_link.member_name == (
            self.normalized_direction_archive_link.member_name
        ):
            raise ValueError("Gate 8B direction source and result archive links overlap")
        metrics = _direction_construction_metrics(
            self.source_tangent_enstrophy,
            self.normalization_scale,
            self.post_projection_enstrophy,
        )
        if not _same_binary64(self.normalization_scale, metrics[0]):
            raise ValueError("Gate 8B direction normalization scale drifted")
        if not _same_binary64(
            self.source_tangent_enstrophy,
            self.recomputed_source_tangent_enstrophy,
        ):
            raise ValueError("Gate 8B direction source enstrophy link drifted")
        if not _same_binary64(
            self.post_projection_enstrophy,
            self.recomputed_member_enstrophy,
        ):
            raise ValueError("Gate 8B direction member enstrophy link drifted")
        if metrics[4] <= 0.0:
            raise ValueError("Gate 8B direction construction is numerically unstable")
        return self


class G2AdjointProbePrimitives(_StrictFrozenModel):
    probe_id: G2AdjointFixtureId
    probe_role: G2AdjointProbeRole
    fixture_member_name: G2AdjointArchiveMemberName
    byte_sha256: Sha256Digest
    raw_projected_enstrophy: G2AdjointPositiveScalar
    recomputed_raw_projected_enstrophy: G2AdjointPositiveScalar
    normalization_scale: G2AdjointPositiveScalar
    post_projection_enstrophy: G2AdjointPositiveScalar
    recomputed_member_enstrophy: G2AdjointPositiveScalar

    @model_validator(mode="after")
    def raw_construction_is_exact_and_stable(self) -> Self:
        if (
            self.probe_id != G2_ADJOINT_CONNECTED_RANK_THREE_PROBE_ID
            or self.probe_role is not G2AdjointProbeRole.CONNECTED_RANK_THREE
        ):
            raise ValueError("Gate 8B connected-rank-three probe identity drifted")
        metrics = _probe_construction_metrics(
            self.raw_projected_enstrophy,
            self.normalization_scale,
            self.post_projection_enstrophy,
        )
        if not _same_binary64(self.normalization_scale, metrics[0]):
            raise ValueError("Gate 8B probe normalization scale drifted")
        if not _same_binary64(
            self.raw_projected_enstrophy,
            self.recomputed_raw_projected_enstrophy,
        ):
            raise ValueError("Gate 8B raw projected probe enstrophy link drifted")
        if not _same_binary64(
            self.post_projection_enstrophy,
            self.recomputed_member_enstrophy,
        ):
            raise ValueError("Gate 8B probe member enstrophy link drifted")
        if metrics[4] <= 0.0:
            raise ValueError("Gate 8B probe construction is numerically unstable")
        return self


class G2AdjointCategoricalCoefficientPrimitives(_StrictFrozenModel):
    gate_id: G2AdjointGateId
    fixture_id: G2AdjointFixtureId
    recorded_coefficient_bytes_sha256: Sha256Digest
    analytic_coefficient_bytes_sha256: Sha256Digest
    outside_support_positive_zero: GatePassedFlag


class G2AdjointEvidenceFactory:
    @staticmethod
    def normalized_direction(
        value: G2AdjointNormalizedDirectionPrimitives,
    ) -> G2AdjointNormalizedDirectionEvidence:
        scale_formula, scale_error, map_error, target_error, margin = (
            _direction_construction_metrics(
                value.source_tangent_enstrophy,
                value.normalization_scale,
                value.post_projection_enstrophy,
            )
        )
        return G2AdjointNormalizedDirectionEvidence(
            schedule_run_id=value.schedule_run_id,
            length_scale=value.length_scale,
            direction_id=value.direction_id,
            direction_role=value.direction_role,
            source_tangent_archive_link=value.source_tangent_archive_link,
            source_tangent_enstrophy=value.source_tangent_enstrophy,
            recomputed_source_tangent_enstrophy=(value.recomputed_source_tangent_enstrophy),
            normalization_scale=value.normalization_scale,
            scale_formula=scale_formula,
            normalized_direction_archive_link=(value.normalized_direction_archive_link),
            post_projection_enstrophy=value.post_projection_enstrophy,
            recomputed_member_enstrophy=value.recomputed_member_enstrophy,
            scale_relative_error=scale_error,
            map_relative_error=map_error,
            target_relative_error=target_error,
            gate_margin=margin,
        )

    @staticmethod
    def probe(value: G2AdjointProbePrimitives) -> G2AdjointProbeEvidence:
        scale_formula, scale_error, map_error, target_error, margin = _probe_construction_metrics(
            value.raw_projected_enstrophy,
            value.normalization_scale,
            value.post_projection_enstrophy,
        )
        return G2AdjointProbeEvidence(
            probe_id=value.probe_id,
            probe_role=value.probe_role,
            fixture_member_name=value.fixture_member_name,
            byte_sha256=value.byte_sha256,
            raw_projected_enstrophy=value.raw_projected_enstrophy,
            recomputed_raw_projected_enstrophy=value.recomputed_raw_projected_enstrophy,
            normalization_scale=value.normalization_scale,
            scale_formula=scale_formula,
            post_projection_enstrophy=value.post_projection_enstrophy,
            recomputed_member_enstrophy=value.recomputed_member_enstrophy,
            scale_relative_error=scale_error,
            map_relative_error=map_error,
            target_relative_error=target_error,
            gate_margin=margin,
        )

    @staticmethod
    def projected_gradient_availability(
        value: G2AdjointProjectedGradientAvailabilityPrimitives,
    ) -> G2AdjointProjectedGradientAvailability:
        if value.projected_tangent_enstrophy == 0.0:
            return G2AdjointUnavailableProjectedGradient(
                schedule_run_id=value.schedule_run_id,
                length_scale=value.length_scale,
                direction_role=value.direction_role,
                availability=G2AdjointAvailabilityStatus.UNAVAILABLE_EXACT_ZERO,
                projected_tangent_enstrophy=value.projected_tangent_enstrophy,
            )
        if value.normalized_direction_id is None:
            raise ValueError("Gate 8B available projected gradient lacks a direction identity")
        return G2AdjointAvailableProjectedGradient(
            schedule_run_id=value.schedule_run_id,
            length_scale=value.length_scale,
            direction_role=value.direction_role,
            availability=G2AdjointAvailabilityStatus.AVAILABLE,
            projected_tangent_enstrophy=value.projected_tangent_enstrophy,
            normalized_direction_id=value.normalized_direction_id,
        )

    @staticmethod
    def pairing(value: G2AdjointPairingPrimitivesInput) -> G2AdjointPairingEvidence:
        primitives = value.primitives
        scale = primitives.scale
        relative_error = abs(primitives.left_pairing - primitives.right_pairing) / scale
        nondegeneracy = (
            min(
                abs(primitives.left_pairing),
                abs(primitives.right_pairing),
            )
            / scale
        )
        tolerance = _expected_pairing_tolerance(value.kind)
        relative_margins: list[NumericalMargin] = []
        nondegeneracy_margins: list[NumericalMargin] = []
        norm_intervals = _field_norm_intervals(
            (
                primitives.left_vector_norm,
                primitives.left_covector_norm,
                primitives.right_vector_norm,
                primitives.right_covector_norm,
            )
        )
        intervals = (
            _uncertainty_interval(primitives.left_pairing, scale),
            _uncertainty_interval(primitives.right_pairing, scale),
            *norm_intervals,
        )
        for corner in _cartesian_corners(intervals):
            left, right, left_vector, left_covector, right_vector, right_covector = corner
            corner_scale = max(
                abs(left),
                abs(right),
                left_vector * left_covector,
                right_vector * right_covector,
                G2_ADJOINT_DENOMINATOR_FLOOR,
            )
            relative_margins.append(tolerance - abs(left - right) / corner_scale)
            nondegeneracy_margins.append(
                min(abs(left), abs(right)) / corner_scale - G2_ADJOINT_NONDEGENERACY_MINIMUM
            )
        margins = [
            min(relative_margins),
            _positive_field_norm_margin((value.left_action_norm, value.right_action_norm)),
        ]
        if value.kind is not G2AdjointPairingKind.TERMINAL_ENSTROPHY_TRANSPOSE:
            margins.append(min(nondegeneracy_margins))
        margin = min(margins)
        return G2AdjointPairingEvidence(
            gate_id=value.gate_id,
            kind=value.kind,
            schedule_run_id=value.schedule_run_id,
            step_index=value.step_index,
            probe_id=value.probe_id,
            probe_role=value.probe_role,
            direction_id=value.direction_id,
            direction_role=value.direction_role,
            primitives=primitives,
            left_action_norm=value.left_action_norm,
            right_action_norm=value.right_action_norm,
            relative_error=relative_error,
            nondegeneracy=nondegeneracy,
            tolerance=tolerance,
            gate_margin=margin,
            passed=margin > 0.0,
        )

    @staticmethod
    def tangency(value: G2AdjointTangencyPrimitives) -> G2AdjointTangencyEvidence:
        scale = max(value.normal_norm * value.direction_norm, G2_ADJOINT_DENOMINATOR_FLOOR)
        relative_error = abs(value.normal_pairing) / scale
        normal_interval, direction_interval = _field_norm_intervals(
            (value.normal_norm, value.direction_norm)
        )
        margins = tuple(
            G2_ADJOINT_STRUCTURAL_TOLERANCE
            - abs(pairing) / max(normal_norm * direction_norm, G2_ADJOINT_DENOMINATOR_FLOOR)
            for pairing, normal_norm, direction_norm in _cartesian_corners(
                (
                    _uncertainty_interval(value.normal_pairing, scale),
                    normal_interval,
                    direction_interval,
                )
            )
        )
        norm_margin = _positive_field_norm_margin((value.normal_norm, value.direction_norm))
        margin = min(*margins, norm_margin)
        return G2AdjointTangencyEvidence(
            gate_id=value.gate_id,
            schedule_run_id=value.schedule_run_id,
            length_scale=value.length_scale,
            normal_pairing=value.normal_pairing,
            normal_norm=value.normal_norm,
            direction_norm=value.direction_norm,
            normalized_error=relative_error,
            gate_margin=margin,
            passed=margin > 0.0,
        )

    @staticmethod
    def riesz(value: G2AdjointRieszPrimitives) -> G2AdjointRieszEvidence:
        primitives = value.primitives
        scale = primitives.scale
        relative_error = abs(primitives.left_pairing - primitives.right_pairing) / scale
        norm_intervals = _field_norm_intervals(
            (
                primitives.left_vector_norm,
                primitives.left_covector_norm,
                primitives.right_vector_norm,
                primitives.right_covector_norm,
            )
        )
        margins = tuple(
            G2_ADJOINT_STRUCTURAL_TOLERANCE
            - abs(left - right)
            / max(
                abs(left),
                abs(right),
                left_vector * left_covector,
                right_vector * right_covector,
                G2_ADJOINT_DENOMINATOR_FLOOR,
            )
            for left, right, left_vector, left_covector, right_vector, right_covector in (
                _cartesian_corners(
                    (
                        _uncertainty_interval(primitives.left_pairing, scale),
                        _uncertainty_interval(primitives.right_pairing, scale),
                        *norm_intervals,
                    )
                )
            )
        )
        norm_margin = _positive_field_norm_margin(
            (
                primitives.left_vector_norm,
                primitives.left_covector_norm,
                primitives.right_vector_norm,
                primitives.right_covector_norm,
            )
        )
        margin = min(*margins, norm_margin)
        return G2AdjointRieszEvidence(
            gate_id=value.gate_id,
            schedule_run_id=value.schedule_run_id,
            length_scale=value.length_scale,
            direction_id=value.direction_id,
            direction_role=value.direction_role,
            primitives=primitives,
            relative_error=relative_error,
            gate_margin=margin,
            passed=margin > 0.0,
        )

    @staticmethod
    def field_identity(
        value: G2AdjointFieldIdentityPrimitives,
    ) -> G2AdjointFieldIdentityEvidence:
        scale = max(value.left_norm, value.right_norm, G2_ADJOINT_DENOMINATOR_FLOOR)
        relative_error = value.error_norm / scale
        error_interval, left_interval, right_interval = _field_norm_intervals(
            (value.error_norm, value.left_norm, value.right_norm)
        )
        margins = tuple(
            G2_ADJOINT_STRUCTURAL_TOLERANCE
            - error_norm / max(left_norm, right_norm, G2_ADJOINT_DENOMINATOR_FLOOR)
            for error_norm, left_norm, right_norm in _cartesian_corners(
                (
                    error_interval,
                    left_interval,
                    right_interval,
                )
            )
        )
        norm_margin = min(
            left_interval[0] / max(value.left_norm, G2_ADJOINT_DENOMINATOR_FLOOR),
            right_interval[0] / max(value.right_norm, G2_ADJOINT_DENOMINATOR_FLOOR),
        )
        margin = min(*margins, norm_margin)
        return G2AdjointFieldIdentityEvidence(
            gate_id=value.gate_id,
            kind=value.kind,
            schedule_run_id=value.schedule_run_id,
            length_scale=value.length_scale,
            error_norm=value.error_norm,
            left_norm=value.left_norm,
            right_norm=value.right_norm,
            relative_error=relative_error,
            tolerance=G2_ADJOINT_STRUCTURAL_TOLERANCE,
            gate_margin=margin,
            passed=margin > 0.0,
        )

    @staticmethod
    def analytic_zero(
        value: G2AdjointAnalyticZeroPrimitives,
    ) -> G2AdjointAnalyticZeroEvidence:
        right_norm = value.denominator_right_norm
        denominator_scale = (
            max(
                value.denominator_left_norm * right_norm,
                G2_ADJOINT_DENOMINATOR_FLOOR,
            )
            if right_norm is not None
            else max(value.denominator_left_norm, G2_ADJOINT_DENOMINATOR_FLOOR)
        )
        normalized_value = value.numerator / denominator_scale
        numerator_interval = _nonnegative_interval(value.numerator, denominator_scale)
        left_interval = _nonnegative_interval(
            value.denominator_left_norm,
            value.denominator_left_norm,
        )
        denominator_margins: tuple[NumericalMargin, ...]
        if right_norm is None:
            margins = tuple(
                G2_ADJOINT_STRUCTURAL_TOLERANCE
                - numerator / max(left_norm, G2_ADJOINT_DENOMINATOR_FLOOR)
                for numerator, left_norm in _cartesian_corners((numerator_interval, left_interval))
            )
            denominator_margins = (
                left_interval[0] / max(value.denominator_left_norm, G2_ADJOINT_DENOMINATOR_FLOOR),
            )
        else:
            right_interval = _nonnegative_interval(right_norm, right_norm)
            margins = tuple(
                G2_ADJOINT_STRUCTURAL_TOLERANCE
                - numerator / max(left_norm * right_corner, G2_ADJOINT_DENOMINATOR_FLOOR)
                for numerator, left_norm, right_corner in _cartesian_corners(
                    (numerator_interval, left_interval, right_interval)
                )
            )
            denominator_margins = (
                left_interval[0] / max(value.denominator_left_norm, G2_ADJOINT_DENOMINATOR_FLOOR),
                right_interval[0] / max(right_norm, G2_ADJOINT_DENOMINATOR_FLOOR),
            )
        margin = min(*margins, *denominator_margins)
        return G2AdjointAnalyticZeroEvidence(
            gate_id=value.gate_id,
            kind=value.kind,
            schedule_run_id=value.schedule_run_id,
            length_scale=value.length_scale,
            numerator=value.numerator,
            denominator_left_norm=value.denominator_left_norm,
            denominator_right_norm=right_norm,
            normalized_value=normalized_value,
            gate_margin=margin,
            passed=margin > 0.0,
        )

    @staticmethod
    def structure(value: G2AdjointStructurePrimitives) -> G2AdjointStructureEvidence:
        divergence_scale = max(
            value.divergence_numerator_norm,
            value.divergence_denominator_norm,
            G2_ADJOINT_DENOMINATOR_FLOOR,
        )
        hermitian_scale = max(
            value.hermitian_numerator_norm,
            value.hermitian_denominator_norm,
            G2_ADJOINT_DENOMINATOR_FLOOR,
        )
        divergence_error = value.divergence_numerator_norm / max(
            value.divergence_denominator_norm,
            G2_ADJOINT_DENOMINATOR_FLOOR,
        )
        hermitian_error = value.hermitian_numerator_norm / max(
            value.hermitian_denominator_norm,
            G2_ADJOINT_DENOMINATOR_FLOOR,
        )
        divergence_margins = tuple(
            G2_ADJOINT_STRUCTURAL_TOLERANCE
            - numerator / max(denominator, G2_ADJOINT_DENOMINATOR_FLOOR)
            for numerator, denominator in _cartesian_corners(
                (
                    _nonnegative_interval(value.divergence_numerator_norm, divergence_scale),
                    _nonnegative_interval(
                        value.divergence_denominator_norm,
                        divergence_scale,
                    ),
                )
            )
        )
        hermitian_margins = tuple(
            G2_ADJOINT_STRUCTURAL_TOLERANCE
            - numerator / max(denominator, G2_ADJOINT_DENOMINATOR_FLOOR)
            for numerator, denominator in _cartesian_corners(
                (
                    _nonnegative_interval(value.hermitian_numerator_norm, hermitian_scale),
                    _nonnegative_interval(value.hermitian_denominator_norm, hermitian_scale),
                )
            )
        )
        exact_margin = (
            G2_ADJOINT_STRUCTURAL_TOLERANCE
            if value.zero_mean_exact and value.outside_mask_exact
            else -max(
                value.zero_mean_maximum,
                value.outside_mask_maximum,
                G2_ADJOINT_DENOMINATOR_FLOOR,
            )
        )
        margin = min(*divergence_margins, *hermitian_margins, exact_margin)
        return G2AdjointStructureEvidence(
            structure_id=value.structure_id,
            coordinate=value.coordinate,
            coefficient_byte_sha256=value.coefficient_byte_sha256,
            retention=value.retention,
            field_norm=value.field_norm,
            divergence_numerator_norm=value.divergence_numerator_norm,
            divergence_denominator_norm=value.divergence_denominator_norm,
            divergence_relative_error=divergence_error,
            hermitian_numerator_norm=value.hermitian_numerator_norm,
            hermitian_denominator_norm=value.hermitian_denominator_norm,
            hermitian_relative_error=hermitian_error,
            zero_mean_maximum=value.zero_mean_maximum,
            outside_mask_maximum=value.outside_mask_maximum,
            zero_mean_exact=value.zero_mean_exact,
            outside_mask_exact=value.outside_mask_exact,
            shape=value.shape,
            dtype=value.dtype,
            layout=value.layout,
            gate_margin=margin,
            passed=margin > 0.0,
        )

    @staticmethod
    def gram(value: G2AdjointGramPrimitives) -> G2AdjointGramEvidence:
        denominator = max(
            value.first_norm**2 * value.second_norm**2,
            G2_ADJOINT_DENOMINATOR_FLOOR,
        )
        separation = 1.0 - value.direction_pairing**2 / denominator
        scale = max(
            abs(value.direction_pairing),
            value.first_norm * value.second_norm,
            G2_ADJOINT_DENOMINATOR_FLOOR,
        )
        first_interval, second_interval = _field_norm_intervals(
            (value.first_norm, value.second_norm)
        )
        margins = tuple(
            1.0
            - pairing**2 / max(first_norm**2 * second_norm**2, G2_ADJOINT_DENOMINATOR_FLOOR)
            - G2_ADJOINT_GRAM_SEPARATION_MINIMUM
            for pairing, first_norm, second_norm in _cartesian_corners(
                (
                    _uncertainty_interval(value.direction_pairing, scale),
                    first_interval,
                    second_interval,
                )
            )
        )
        norm_margin = _positive_field_norm_margin((value.first_norm, value.second_norm))
        margin = min(*margins, norm_margin)
        return G2AdjointGramEvidence(
            gate_id=value.gate_id,
            probe_id=value.probe_id,
            probe_role=value.probe_role,
            direction_pairing=value.direction_pairing,
            first_norm=value.first_norm,
            second_norm=value.second_norm,
            separation=separation,
            gate_margin=margin,
            passed=margin > 0.0,
        )

    @staticmethod
    def gradient_nonvacuity(
        value: G2AdjointGradientNonvacuityPrimitives,
    ) -> G2AdjointGradientNonvacuityEvidence:
        ratio = value.projected_gradient_norm**2 / max(
            value.riesz_gradient_norm**2,
            G2_ADJOINT_DENOMINATOR_FLOOR,
        )
        scale = max(
            value.projected_gradient_norm,
            value.riesz_gradient_norm,
            G2_ADJOINT_DENOMINATOR_FLOOR,
        )
        margins = tuple(
            projected_norm**2 / max(riesz_norm**2, G2_ADJOINT_DENOMINATOR_FLOOR)
            - G2_ADJOINT_NONVACUITY_MINIMUM
            for projected_norm, riesz_norm in _cartesian_corners(
                (
                    _nonnegative_interval(value.projected_gradient_norm, scale),
                    _nonnegative_interval(value.riesz_gradient_norm, scale),
                )
            )
        )
        margin = min(margins)
        return G2AdjointGradientNonvacuityEvidence(
            gate_id=value.gate_id,
            schedule_run_id=value.schedule_run_id,
            length_scale=value.length_scale,
            projected_gradient_norm=value.projected_gradient_norm,
            riesz_gradient_norm=value.riesz_gradient_norm,
            normalized_ratio=ratio,
            gate_margin=margin,
            passed=margin > 0.0,
        )

    @staticmethod
    def retraction_endpoint(
        value: G2AdjointRetractionEndpointPrimitives,
    ) -> G2AdjointRetractionEndpointEvidence:
        relative_error = _relative_error(value.terminal_enstrophy, value.target_enstrophy)
        margins = tuple(
            G2_ADJOINT_STRUCTURAL_TOLERANCE - _relative_error(enstrophy, value.target_enstrophy)
            for enstrophy in _nonnegative_interval(
                value.terminal_enstrophy,
                value.padding_scale,
            )
        )
        margin = min(margins)
        return G2AdjointRetractionEndpointEvidence(
            gate_id=value.gate_id,
            epsilon=value.epsilon,
            sign=value.sign,
            terminal_enstrophy=value.terminal_enstrophy,
            target_enstrophy=value.target_enstrophy,
            padding_scale=value.padding_scale,
            relative_error=relative_error,
            gate_margin=margin,
            passed=margin > 0.0,
        )

    @staticmethod
    def retraction_derivative(
        value: G2AdjointRetractionDerivativePrimitives,
    ) -> G2AdjointRetractionDerivativeSample:
        tolerance = (
            G2_ADJOINT_RETRACTION_PRIMARY_TOLERANCE
            if value.epsilon == G2_ADJOINT_PRIMARY_EPSILON
            else G2_ADJOINT_RETRACTION_ADJACENT_TOLERANCE
        )
        scale = max(value.centered_norm, value.target_norm, G2_ADJOINT_DENOMINATOR_FLOOR)
        relative_error = value.error_norm / scale
        error_interval, centered_interval, target_interval = _field_norm_intervals(
            (value.error_norm, value.centered_norm, value.target_norm)
        )
        margins = tuple(
            tolerance - error_norm / max(centered_norm, target_norm, G2_ADJOINT_DENOMINATOR_FLOOR)
            for error_norm, centered_norm, target_norm in _cartesian_corners(
                (
                    error_interval,
                    centered_interval,
                    target_interval,
                )
            )
        )
        norm_margin = min(
            centered_interval[0] / max(value.centered_norm, G2_ADJOINT_DENOMINATOR_FLOOR),
            target_interval[0] / max(value.target_norm, G2_ADJOINT_DENOMINATOR_FLOOR),
        )
        margin = min(*margins, norm_margin)
        return G2AdjointRetractionDerivativeSample(
            gate_id=value.gate_id,
            epsilon=value.epsilon,
            error_norm=value.error_norm,
            centered_norm=value.centered_norm,
            target_norm=value.target_norm,
            relative_error=relative_error,
            tolerance=tolerance,
            gate_margin=margin,
            passed=margin > 0.0,
        )

    @staticmethod
    def retraction(value: G2AdjointRetractionPrimitives) -> G2AdjointRetractionEvidence:
        primary = value.centered_derivatives[G2_ADJOINT_EPSILONS.index(G2_ADJOINT_PRIMARY_EPSILON)]
        adjacent = tuple(
            item
            for item in value.centered_derivatives
            if item.epsilon in G2_ADJOINT_ADJACENT_EPSILONS
        )
        margin = min(
            value.analytic_derivative.gate_margin,
            *(item.gate_margin for item in value.endpoints),
            primary.gate_margin,
            max(item.gate_margin for item in adjacent),
        )
        return G2AdjointRetractionEvidence(
            gate_id=value.gate_id,
            schedule_run_id=value.schedule_run_id,
            direction_id=value.direction_id,
            direction_role=value.direction_role,
            length_scale=value.length_scale,
            analytic_derivative=value.analytic_derivative,
            endpoints=value.endpoints,
            centered_derivatives=value.centered_derivatives,
            gate_margin=margin,
            passed=margin > 0.0,
        )

    @staticmethod
    def exact_target(value: G2AdjointExactTargetPrimitives) -> G2AdjointExactTargetEvidence:
        if value.kind is G2AdjointExactTargetKind.UNIT_SHEAR_ADJOINT:
            target = (
                2.0
                * pi**2
                * exp(-2.0 * G2_ADJOINT_VISCOSITY * (2.0 * pi) ** 2 * G2_ADJOINT_FINAL_TIME)
            )
        elif value.kind is G2AdjointExactTargetKind.SPARSE_SHEAR_ENSTROPHY:
            target = pi**2
        elif value.length_scale is not None and value.mode_squared_radius is not None:
            target = 1.0 + value.length_scale**2 * (2.0 * pi) ** 2 * (value.mode_squared_radius)
        else:
            raise ValueError("Gate 8B multiplier target primitives are incomplete")
        relative_error = _relative_error(value.recorded_value, target)
        scale = max(abs(value.recorded_value), abs(target), G2_ADJOINT_DENOMINATOR_FLOOR)
        margins = tuple(
            G2_ADJOINT_STRUCTURAL_TOLERANCE - _relative_error(recorded, target)
            for recorded in _uncertainty_interval(value.recorded_value, scale)
        )
        margin = min(margins)
        return G2AdjointExactTargetEvidence(
            gate_id=value.gate_id,
            kind=value.kind,
            fixture_id=value.fixture_id,
            schedule_run_id=value.schedule_run_id,
            length_scale=value.length_scale,
            mode_squared_radius=value.mode_squared_radius,
            recorded_value=value.recorded_value,
            analytic_target=target,
            relative_error=relative_error,
            tolerance=G2_ADJOINT_STRUCTURAL_TOLERANCE,
            gate_margin=margin,
            passed=margin > 0.0,
        )

    @staticmethod
    def finite_difference_sample(
        value: G2AdjointFiniteDifferenceSamplePrimitives,
    ) -> G2AdjointFiniteDifferenceSample:
        tolerance = (
            G2_ADJOINT_PRIMARY_FD_TOLERANCE
            if value.epsilon == G2_ADJOINT_PRIMARY_EPSILON
            else G2_ADJOINT_ADJACENT_FD_TOLERANCE
        )
        derivative = (value.plus_functional - value.minus_functional) / (2.0 * value.epsilon)
        relative_error = _relative_error(derivative, value.reference_derivative)
        corners = _cartesian_corners(
            (
                _uncertainty_interval(value.plus_functional, value.padding_scale),
                _uncertainty_interval(value.minus_functional, value.padding_scale),
                _uncertainty_interval(value.reference_derivative, value.padding_scale),
            )
        )
        margins = tuple(
            tolerance
            - _relative_error(
                (plus_value - minus_value) / (2.0 * value.epsilon),
                reference,
            )
            for plus_value, minus_value, reference in corners
        )
        sign_margins: tuple[NumericalMargin, ...] = ()
        if value.kind is G2AdjointFiniteDifferenceKind.MANIFOLD_H1_DIRECTION:
            sign_margins = tuple(
                min(
                    (plus_value - minus_value) / (2.0 * value.epsilon),
                    reference,
                )
                / value.padding_scale
                for plus_value, minus_value, reference in corners
            )
        margin = min(*margins, *sign_margins)
        return G2AdjointFiniteDifferenceSample(
            gate_id=value.gate_id,
            kind=value.kind,
            epsilon=value.epsilon,
            plus_functional=value.plus_functional,
            minus_functional=value.minus_functional,
            reference_derivative=value.reference_derivative,
            padding_scale=value.padding_scale,
            finite_difference_derivative=derivative,
            relative_error=relative_error,
            tolerance=tolerance,
            gate_margin=margin,
            passed=margin > 0.0,
        )

    @staticmethod
    def finite_difference_family(
        value: G2AdjointFiniteDifferenceFamilyPrimitives,
    ) -> G2AdjointFiniteDifferenceFamily:
        primary = value.samples[G2_ADJOINT_EPSILONS.index(G2_ADJOINT_PRIMARY_EPSILON)]
        adjacent = tuple(
            item for item in value.samples if item.epsilon in G2_ADJOINT_ADJACENT_EPSILONS
        )
        if value.terminal_enstrophy is None:
            nonvacuity_ratio = None
            nonvacuity_margin = None
            required_margin = G2_ADJOINT_PRIMARY_FD_TOLERANCE
        else:
            nonvacuity_ratio = abs(primary.reference_derivative) / max(
                value.terminal_enstrophy,
                G2_ADJOINT_DENOMINATOR_FLOOR,
            )
            nonvacuity_margins = tuple(
                abs(reference) / max(enstrophy, G2_ADJOINT_DENOMINATOR_FLOOR)
                - G2_ADJOINT_NONVACUITY_MINIMUM
                for reference, enstrophy in _cartesian_corners(
                    (
                        _uncertainty_interval(
                            primary.reference_derivative,
                            primary.padding_scale,
                        ),
                        _nonnegative_interval(
                            value.terminal_enstrophy,
                            value.terminal_enstrophy,
                        ),
                    )
                )
            )
            nonvacuity_margin = min(nonvacuity_margins)
            required_margin = nonvacuity_margin
        margin = min(
            primary.gate_margin,
            max(item.gate_margin for item in adjacent),
            required_margin,
        )
        return G2AdjointFiniteDifferenceFamily(
            gate_id=value.gate_id,
            kind=value.kind,
            schedule_run_id=value.schedule_run_id,
            step_index=value.step_index,
            pairing_gate_id=value.pairing_gate_id,
            direction_id=value.direction_id,
            direction_role=value.direction_role,
            length_scale=value.length_scale,
            terminal_enstrophy=value.terminal_enstrophy,
            operator_pairing_scale=value.operator_pairing_scale,
            samples=value.samples,
            nonvacuity_ratio=nonvacuity_ratio,
            nonvacuity_margin=nonvacuity_margin,
            gate_margin=margin,
            passed=margin > 0.0,
        )

    @staticmethod
    def categorical_coefficient(
        value: G2AdjointCategoricalCoefficientPrimitives,
    ) -> G2AdjointCategoricalCoefficientEvidence:
        exact = (
            value.recorded_coefficient_bytes_sha256 == value.analytic_coefficient_bytes_sha256
            and value.outside_support_positive_zero
        )
        margin = G2_ADJOINT_STRUCTURAL_TOLERANCE if exact else -G2_ADJOINT_DENOMINATOR_FLOOR
        return G2AdjointCategoricalCoefficientEvidence(
            gate_id=value.gate_id,
            fixture_id=value.fixture_id,
            recorded_coefficient_bytes_sha256=value.recorded_coefficient_bytes_sha256,
            analytic_coefficient_bytes_sha256=value.analytic_coefficient_bytes_sha256,
            outside_support_positive_zero=value.outside_support_positive_zero,
            gate_margin=margin,
            passed=exact,
        )


class G2AdjointFileDigest(_StrictFrozenModel):
    path: ArtifactPath
    sha256: Sha256Digest


class G2AdjointSourceLock(G2AdjointFileDigest):
    source_id: G2AdjointSourceId


class G2AdjointSupportArtifact(G2AdjointFileDigest):
    role: Literal["attempt_marker", "config", "fixtures", "results", "ledger"]


class G2AdjointGate8AFixtureArchiveMember(_StrictFrozenModel):
    name: G2AdjointArchiveMemberName
    shape: tuple[Literal[3], Literal[32], Literal[32], Literal[32]]
    dtype: Literal["<c16"]
    layout: Literal["component,kx_index,ky_index,kz_index"]
    index_order: Literal["numpy_fftfreq"]
    contiguity: Literal["C"]
    byte_sha256: Sha256Digest


class G2AdjointGate8AFixtureArchiveEvidence(_StrictFrozenModel):
    role: Literal["gate8a_fixtures"]
    path: ArtifactPath
    archive_format: Literal["npz-stored-deterministic"]
    sha256: Sha256Digest
    members: tuple[
        G2AdjointGate8AFixtureArchiveMember,
        G2AdjointGate8AFixtureArchiveMember,
        G2AdjointGate8AFixtureArchiveMember,
        G2AdjointGate8AFixtureArchiveMember,
    ]

    @model_validator(mode="after")
    def retained_archive_identity_is_exact(self) -> Self:
        expected_path, expected_sha256 = G2_ADJOINT_GATE8A_DEPENDENCY_LOCKS[3]
        if self.path != expected_path or self.sha256 != expected_sha256:
            raise ValueError("Gate 8B retained Gate 8A fixture archive identity drifted")
        if tuple(item.name for item in self.members) != G2_ADJOINT_GATE8A_FIXTURE_MEMBERS:
            raise ValueError("Gate 8B retained Gate 8A fixture member order drifted")
        if (
            tuple(item.byte_sha256 for item in self.members)
            != G2_ADJOINT_GATE8A_FIXTURE_MEMBER_HASHES
        ):
            raise ValueError("Gate 8B retained Gate 8A fixture member bytes drifted")
        return self

    def matches_config(self, config: G2AdjointConfig) -> GatePassedFlag:
        return self.sha256 == config.retained_gate8a_fixture_archive_sha256


class G2AdjointArchiveMember(_StrictFrozenModel):
    name: G2AdjointArchiveMemberName
    disposition: G2AdjointArchiveMemberDisposition
    shape: tuple[Literal[3], Literal[32], Literal[32], Literal[32]]
    dtype: Literal["<c16"]
    layout: Literal["component,kx_index,ky_index,kz_index"]
    index_order: Literal["numpy_fftfreq"]
    contiguity: Literal["C"]
    byte_sha256: Sha256Digest


class G2AdjointArchiveEvidence(_StrictFrozenModel):
    role: Literal["fixtures", "results"]
    path: ArtifactPath
    archive_format: Literal["npz-stored-deterministic"]
    sha256: Sha256Digest
    members: tuple[G2AdjointArchiveMember, ...]

    @model_validator(mode="after")
    def archive_member_graph_is_exact(self) -> Self:
        names = tuple(item.name for item in self.members)
        if not names or len(names) != len(set(names)):
            raise ValueError("Gate 8B archive members must be nonempty and unique")
        expected_filename = (
            G2_ADJOINT_FIXTURE_ARCHIVE_FILENAME
            if self.role == "fixtures"
            else G2_ADJOINT_RESULT_ARCHIVE_FILENAME
        )
        if self.path != f"{G2_ADJOINT_CHECKPOINT_DIRECTORY}/{expected_filename}":
            raise ValueError("Gate 8B archive role or path drifted")
        return self


class G2AdjointAcceptedStateDigest(_StrictFrozenModel):
    step_index: StepIndex
    state_sha256: Sha256Digest


class G2AdjointReverseStepDigest(_StrictFrozenModel):
    step_index: StepIndex
    recomputed_terminal_sha256: Sha256Digest
    incoming_covector_sha256: Sha256Digest
    initial_covector_sha256: Sha256Digest


class G2AdjointTrajectoryEndpointAnchor(_StrictFrozenModel):
    kind: G2AdjointTrajectoryEndpointKind
    member_name: G2AdjointArchiveMemberName
    byte_sha256: Sha256Digest
    probe_id: G2AdjointFixtureId | None
    probe_role: G2AdjointProbeRole | None

    @model_validator(mode="after")
    def probe_role_is_exact(self) -> Self:
        is_probe = self.kind is G2AdjointTrajectoryEndpointKind.TERMINAL_ARBITRARY_PROBE
        if is_probe and (
            self.probe_id != G2_ADJOINT_CONNECTED_RANK_THREE_PROBE_ID
            or self.probe_role is not G2AdjointProbeRole.CONNECTED_RANK_THREE
        ):
            raise ValueError("Gate 8B trajectory endpoint probe identity drifted")
        if not is_probe and (self.probe_id is not None or self.probe_role is not None):
            raise ValueError("Gate 8B non-probe trajectory endpoint has a probe role")
        return self


class G2AdjointTrajectoryDigest(_StrictFrozenModel):
    schedule_run_id: G2AdjointRunId
    covector_kind: G2AdjointPairingKind
    accepted_states: tuple[G2AdjointAcceptedStateDigest, ...]
    reverse_steps: tuple[G2AdjointReverseStepDigest, ...]
    initial_state_anchor: G2AdjointTrajectoryEndpointAnchor
    terminal_state_anchor: G2AdjointTrajectoryEndpointAnchor
    terminal_covector_anchor: G2AdjointTrajectoryEndpointAnchor
    initial_covector_anchor: G2AdjointTrajectoryEndpointAnchor

    @model_validator(mode="after")
    def stride_one_digest_graph_is_exact(self) -> Self:
        schedule_by_id = {run_id: count for run_id, _, count in G2_ADJOINT_SCHEDULES}
        if self.schedule_run_id not in schedule_by_id:
            raise ValueError("Gate 8B trajectory digest schedule drifted")
        if self.covector_kind not in {
            G2AdjointPairingKind.TRAJECTORY_TRANSPOSE,
            G2AdjointPairingKind.TERMINAL_ENSTROPHY_TRANSPOSE,
        }:
            raise ValueError("Gate 8B trajectory digest covector kind drifted")
        step_count = schedule_by_id[self.schedule_run_id]
        if tuple(item.step_index for item in self.accepted_states) != tuple(range(step_count + 1)):
            raise ValueError("Gate 8B accepted-state digest order drifted")
        if tuple(item.step_index for item in self.reverse_steps) != tuple(
            range(step_count - 1, -1, -1)
        ):
            raise ValueError("Gate 8B reverse-step digest order drifted")
        accepted_by_step = {item.step_index: item.state_sha256 for item in self.accepted_states}
        if any(
            item.recomputed_terminal_sha256 != accepted_by_step[item.step_index + 1]
            for item in self.reverse_steps
        ):
            raise ValueError("Gate 8B recomputed terminal digest drifted")
        if any(
            current.initial_covector_sha256 != following.incoming_covector_sha256
            for current, following in zip(
                self.reverse_steps[:-1],
                self.reverse_steps[1:],
                strict=True,
            )
        ):
            raise ValueError("Gate 8B reverse-covector digest continuity drifted")
        expected_terminal_kind = (
            G2AdjointTrajectoryEndpointKind.TERMINAL_ARBITRARY_PROBE
            if self.covector_kind is G2AdjointPairingKind.TRAJECTORY_TRANSPOSE
            else G2AdjointTrajectoryEndpointKind.TERMINAL_K_U_M
        )
        endpoint_kinds = (
            self.initial_state_anchor.kind,
            self.terminal_state_anchor.kind,
            self.terminal_covector_anchor.kind,
            self.initial_covector_anchor.kind,
        )
        if endpoint_kinds != (
            G2AdjointTrajectoryEndpointKind.INITIAL_GATE8A_STATE,
            G2AdjointTrajectoryEndpointKind.TERMINAL_STATE,
            expected_terminal_kind,
            G2AdjointTrajectoryEndpointKind.INITIAL_COVECTOR,
        ):
            raise ValueError("Gate 8B trajectory endpoint role drifted")
        endpoint_hashes = (
            self.initial_state_anchor.byte_sha256,
            self.terminal_state_anchor.byte_sha256,
            self.terminal_covector_anchor.byte_sha256,
            self.initial_covector_anchor.byte_sha256,
        )
        if endpoint_hashes != (
            self.accepted_states[0].state_sha256,
            self.accepted_states[-1].state_sha256,
            self.reverse_steps[0].incoming_covector_sha256,
            self.reverse_steps[-1].initial_covector_sha256,
        ):
            raise ValueError("Gate 8B trajectory endpoint digest drifted")
        return self

    def result_anchors(
        self,
    ) -> tuple[
        G2AdjointTrajectoryEndpointAnchor,
        G2AdjointTrajectoryEndpointAnchor,
        G2AdjointTrajectoryEndpointAnchor,
    ]:
        return (
            self.terminal_state_anchor,
            self.terminal_covector_anchor,
            self.initial_covector_anchor,
        )


type G2AdjointObservedRuntimeValue = str | None


class G2AdjointEnvironmentValue(_StrictFrozenModel):
    name: NonblankText
    value: G2AdjointObservedRuntimeValue


class G2AdjointProcessEvidence(_StrictFrozenModel):
    working_directory: NonblankText
    python_executable: NonblankText
    original_argv: tuple[NonblankText, ...]
    process_argv: tuple[NonblankText, ...]
    uv_executable: G2AdjointObservedRuntimeValue
    uv_run_recursion_depth: G2AdjointObservedRuntimeValue


def _status_path_is_within(
    path: G2AdjointGitStatusPath,
    prefix: ArtifactPath,
) -> GatePassedFlag:
    return path == prefix or path.startswith(f"{prefix}/")


def _artifact_paths_overlap(left: ArtifactPath, right: ArtifactPath) -> GatePassedFlag:
    return left == right or left.startswith(f"{right}/") or right.startswith(f"{left}/")


class G2AdjointGitStatusEntry(_StrictFrozenModel):
    index_status: G2AdjointGitStatusCode
    worktree_status: G2AdjointGitStatusCode
    path: G2AdjointGitStatusPath
    source_path: G2AdjointGitStatusPath | None

    @model_validator(mode="after")
    def rename_or_copy_pair_is_exact(self) -> Self:
        paired = self.index_status in {"R", "C"} or self.worktree_status in {"R", "C"}
        if paired is not (self.source_path is not None):
            raise ValueError("Gate 8B Git rename/copy source-path structure drifted")
        if self.index_status in {"?", "!"} or self.worktree_status in {"?", "!"}:
            if self.index_status != self.worktree_status:
                raise ValueError("Gate 8B Git untracked/ignored status pair drifted")
        return self

    def paths(self) -> tuple[G2AdjointGitStatusPath, ...]:
        if self.source_path is None:
            return (self.path,)
        return (self.path, self.source_path)

    def porcelain(self) -> G2AdjointGitStatusPorcelainV1:
        payload = f"{self.index_status}{self.worktree_status} {self.path}\0"
        if self.source_path is not None:
            payload += f"{self.source_path}\0"
        return payload


class G2AdjointGitStatusSnapshot(_StrictFrozenModel):
    entries: tuple[G2AdjointGitStatusEntry, ...]
    porcelain_v1_z: G2AdjointGitStatusPorcelainV1
    porcelain_v1_z_sha256: Sha256Digest

    @classmethod
    def from_entries(cls, entries: tuple[G2AdjointGitStatusEntry, ...]) -> Self:
        payload = "".join(entry.porcelain() for entry in entries)
        return cls(
            entries=entries,
            porcelain_v1_z=payload,
            porcelain_v1_z_sha256=sha256(
                payload.encode("utf-8", errors="surrogateescape")
            ).hexdigest(),
        )

    @classmethod
    def from_porcelain_v1_z(cls, payload: G2AdjointGitStatusPorcelainV1) -> Self:
        if payload and not payload.endswith("\0"):
            raise ValueError("Gate 8B Git status payload is not NUL terminated")
        tokens = payload.split("\0")[:-1] if payload else []
        entries: list[G2AdjointGitStatusEntry] = []
        index = 0
        while index < len(tokens):
            token = tokens[index]
            if len(token) < 4 or token[2] != " ":
                raise ValueError("Gate 8B Git status entry is malformed")
            index_status = token[0]
            worktree_status = token[1]
            paired = index_status in {"R", "C"} or worktree_status in {"R", "C"}
            source_path = None
            if paired:
                index += 1
                if index >= len(tokens):
                    raise ValueError("Gate 8B Git rename/copy source path is missing")
                source_path = tokens[index]
            entries.append(
                G2AdjointGitStatusEntry.model_validate(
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
        payload = "".join(entry.porcelain() for entry in self.entries)
        digest = sha256(payload.encode("utf-8", errors="surrogateescape")).hexdigest()
        if self.porcelain_v1_z != payload or self.porcelain_v1_z_sha256 != digest:
            raise ValueError("Gate 8B Git status payload or digest drifted")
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


class G2AdjointSourceSnapshot(_StrictFrozenModel):
    git_revision: GitRevision
    branch_or_detached: NonblankText
    tags: tuple[NonblankText, ...]
    git_status: G2AdjointGitStatusSnapshot
    source_closure: tuple[G2AdjointFileDigest, ...]

    @model_validator(mode="after")
    def source_snapshot_is_canonical(self) -> Self:
        if self.tags != tuple(sorted(set(self.tags))):
            raise ValueError("Gate 8B source tags must be unique and sorted")
        paths = tuple(item.path for item in self.source_closure)
        if paths != G2_ADJOINT_AUTHORIZATION_SOURCE_CLOSURE_PATHS:
            raise ValueError("Gate 8B source closure path sequence drifted")
        return self


G2_ADJOINT_PRIMARY_SOURCE_LOCKS = (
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
G2_ADJOINT_PREREGISTRATION_LOCKS = (
    (
        "private-plans/g2-adjoint-manifold-gate.md",
        "e81f2b987b4dbfc54881158e5a40f5159b0f5a89e704222ac9bd633bf5fef2f2",
    ),
    (
        "private-plans/g2-adjoint-manifold-gate-amendment-1.md",
        "573e4b44637abe8d9a9b3c5292b68076d23d30535383c530aa029e5cdcd0a39c",
    ),
    (
        "private-plans/g2-adjoint-manifold-gate-amendment-2.md",
        "f5564bfae9f24ac4c935910ae8b536a496145c5ee76bfcadc537f598d1487dd5",
    ),
    (
        "private-plans/g2-adjoint-manifold-gate-amendment-3.md",
        "c771d438adcd11955a9f06b91ad455d10792a39d86af1d361a4f75e4494031da",
    ),
    (
        "private-plans/g2-adjoint-manifold-gate-amendment-4.md",
        "472aaf1dfd66c4629491a70d294fae72c1af3df6a66a64331b35ac7b578e0b60",
    ),
    (
        "private-plans/g2-adjoint-manifold-gate-amendment-5.md",
        "4eb8e85439ad3235251f593bce796f4e692f0c8a9efd8cae303acfff97792ab3",
    ),
    (
        "private-plans/g2-adjoint-manifold-gate-amendment-6.md",
        "282083e16a747471ae2e6eb48dbfc70092d4aa67c291c5e39b31da59cc9be9dd",
    ),
    (
        "private-plans/g2-adjoint-manifold-gate-amendment-7.md",
        "a77dc82a6c12dd39774520f665ce5228fb961999913007ab2cbe177ecefb8ba0",
    ),
    (
        "private-plans/g2-adjoint-manifold-gate-amendment-8.md",
        "3b0c2ac271c3e3b81c252afc5ab265425302a5b6db74af16da68cfd24ff984f2",
    ),
    (
        "private-plans/g2-adjoint-manifold-v2-gate.md",
        "cbb71b327eee2a826aee375a2cea569201e0f39ace21f91d10371b3f8f6e2af5",
    ),
)
G2_ADJOINT_AUTHORIZATION_SOURCE_CLOSURE_PATHS = (
    "private-plans/g2-adjoint-manifold-gate-amendment-1.md",
    "private-plans/g2-adjoint-manifold-gate-amendment-2.md",
    "private-plans/g2-adjoint-manifold-gate-amendment-3.md",
    "private-plans/g2-adjoint-manifold-gate-amendment-4.md",
    "private-plans/g2-adjoint-manifold-gate-amendment-5.md",
    "private-plans/g2-adjoint-manifold-gate-amendment-6.md",
    "private-plans/g2-adjoint-manifold-gate-amendment-7.md",
    "private-plans/g2-adjoint-manifold-gate-amendment-8.md",
    "private-plans/g2-adjoint-manifold-gate.md",
    "private-plans/g2-adjoint-manifold-v2-final-literals.md",
    "private-plans/g2-adjoint-manifold-v2-gate.md",
    "private-plans/g2-gradient-oracle-gate-v2.md",
    "private-plans/g2-gradient-oracle-gate-v3.md",
    "private-plans/g2-gradient-oracle-gate.md",
    "README.md",
    "proofs/dynamic-frame-finite-observability-obstruction.md",
    "pyproject.toml",
    "research/g2-gate8a-v1-preproduction-no-go.md",
    "research/g2-gate8a-v2-production-invalid.md",
    "research/g2-gate8a-v3-production.md",
    "research/g2-gate8b-v1-production-invalid.md",
    "research/g2-primary-source-audit.md",
    "research/runs/g1-taylor-green-calibration/g1-taylor-green-calibration-config.json",
    "research/runs/g1-taylor-green-calibration/g1-taylor-green-calibration-ledger.md",
    "research/runs/g1-taylor-green-calibration/g1-taylor-green-calibration-report.json",
    "research/runs/g2-adjoint-manifold-v1-attempt.json",
    "research/runs/g2-adjoint-manifold-v1/g2-adjoint-manifold-v1-config.json",
    "research/runs/g2-adjoint-manifold-v1/g2-adjoint-manifold-v1-fixtures.npz",
    "research/runs/g2-adjoint-manifold-v1/g2-adjoint-manifold-v1-ledger.md",
    "research/runs/g2-adjoint-manifold-v1/g2-adjoint-manifold-v1-report.json",
    "research/runs/g2-adjoint-manifold-v1/g2-adjoint-manifold-v1-results.npz",
    "research/runs/g2-gradient-oracle-v3-attempt.json",
    "research/runs/g2-gradient-oracle-v3/g2-gradient-oracle-v3-config.json",
    "research/runs/g2-gradient-oracle-v3/g2-gradient-oracle-v3-fixtures.npz",
    "research/runs/g2-gradient-oracle-v3/g2-gradient-oracle-v3-ledger.md",
    "research/runs/g2-gradient-oracle-v3/g2-gradient-oracle-v3-report.json",
    "research/runs/g2-gradient-oracle-v3/g2-gradient-oracle-v3-terminals.npz",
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
    "src/ns_persistence/experiments/dynamic_frame_observability.py",
    "src/ns_persistence/experiments/full_bandwidth_stationarity.py",
    "src/ns_persistence/experiments/g1_taylor_green_calibration.py",
    "src/ns_persistence/experiments/g2_adjoint_manifold.py",
    "src/ns_persistence/experiments/g2_gradient_oracle.py",
    "src/ns_persistence/experiments/tangential_stationarity.py",
    "src/ns_persistence/g2_adjoint_models.py",
    "src/ns_persistence/g2_models.py",
    "src/ns_persistence/lattice.py",
    "src/ns_persistence/mode_networks.py",
    "src/ns_persistence/models.py",
    "src/ns_persistence/optimizers.py",
    "src/ns_persistence/spectral.py",
    "src/ns_persistence/time_integration.py",
    "src/ns_persistence/triads.py",
    "src/ns_persistence/types.py",
    "tests/test_diagnostics.py",
    "tests/test_dynamic_frame_observability.py",
    "tests/test_finite_support_clean_edge_obstruction.py",
    "tests/test_g1_taylor_green_calibration.py",
    "tests/test_g2_adjoint_manifold.py",
    "tests/test_g2_gradient_oracle.py",
    "tests/test_mode_networks.py",
    "tests/test_optimizers.py",
    "tests/test_spectral.py",
    "tests/test_tangential_stationarity.py",
    "tests/test_time_integration.py",
    "uv.lock",
)
G2_ADJOINT_V1_PRESERVED_FILE_LOCKS = (
    (
        "research/g2-gate8b-v1-production-invalid.md",
        11_708,
        "683b2724e322f45c5b4c22c4fdae40963072050d9222024436634680c2390403",
    ),
    (
        "research/runs/g2-adjoint-manifold-v1-attempt.json",
        2_219,
        "bb17242ea1b752b99dfff6250e9ff6da74003c8ab3494994ba3a563bcc2ecb6e",
    ),
    (
        "research/runs/g2-adjoint-manifold-v1/g2-adjoint-manifold-v1-config.json",
        2_401,
        "b727fb4b3fde40b749c38a122cd0dc40949d9e17945fdc5996cacaf47ec899ba",
    ),
    (
        "research/runs/g2-adjoint-manifold-v1/g2-adjoint-manifold-v1-fixtures.npz",
        15_731_460,
        "f4115ab507af28f3c83ff99df1c9ed7ed5a47c26d554c2efc6601eaafe3f7efd",
    ),
    (
        "research/runs/g2-adjoint-manifold-v1/g2-adjoint-manifold-v1-ledger.md",
        349_735,
        "751bc49b6120775c42103382547ae7ec73b70ee20c37b997e466448b08fc0fd9",
    ),
    (
        "research/runs/g2-adjoint-manifold-v1/g2-adjoint-manifold-v1-report.json",
        5_564_989,
        "447999e7c405b4cc1e70b1aeb2e6b600d37b109714774e55e0155b9af3c63c79",
    ),
    (
        "research/runs/g2-adjoint-manifold-v1/g2-adjoint-manifold-v1-results.npz",
        245_419_778,
        "6005463620285dd9e52be657ecb4a3ee3d388fc9467cd7ce6f6c6d933fcab7a1",
    ),
)
G2_ADJOINT_GATE8A_DEPENDENCY_LOCKS = (
    (
        "research/g2-gate8a-v3-production.md",
        "e3fa3ca65f97fc5af7e2bf37d7f41f36e43b4c88505c615c2326e873179b1818",
    ),
    (
        "research/runs/g2-gradient-oracle-v3-attempt.json",
        "a3c1916dee380a5a77d8b09c7ad5f0d5cf07ebc50482f14b6729fa3b67c6ecd5",
    ),
    (
        "research/runs/g2-gradient-oracle-v3/g2-gradient-oracle-v3-config.json",
        "85d9f374e1fbbc9a0c9f6acf58883a08c858aea2b3fbd07d6af347c2c7b01204",
    ),
    (
        "research/runs/g2-gradient-oracle-v3/g2-gradient-oracle-v3-fixtures.npz",
        "0906b5dd40ac4439405cd36f90280a590b6b591f14be4a52077a016384138edb",
    ),
    (
        "research/runs/g2-gradient-oracle-v3/g2-gradient-oracle-v3-ledger.md",
        "e13c4ae4c02cf8f8da4c5fddd4b940df57fa35fe30650081fe0c73e0263793a8",
    ),
    (
        "research/runs/g2-gradient-oracle-v3/g2-gradient-oracle-v3-report.json",
        "0afa426007c9f8ab823c81d53e43e23d2cb391387f041f5c69d1f7b077803e39",
    ),
    (
        "research/runs/g2-gradient-oracle-v3/g2-gradient-oracle-v3-terminals.npz",
        "0d4227e56b03e1f9a57bee407a9b4188adf89d96b44b463639818b925aa55081",
    ),
)
G2_ADJOINT_GATE8A_FIXTURE_MEMBERS = (
    "nonlinear_direction_hat",
    "nonlinear_initial_hat",
    "shear_direction_hat",
    "shear_initial_hat",
)
G2_ADJOINT_GATE8A_FIXTURE_MEMBER_HASHES = (
    "80796c731fd53d2d428f283a364c967a0858d3cfa92ac151fddd65d6bc6f7567",
    "06d96d157a90be1d8cfb7cbe146043a4f89142fd99bc5beb3af9f83774624c74",
    "2ce0dc8c37feeb741a8435e6423962dec2f918e4a24adc48c6de33dc8f062062",
    "2ce0dc8c37feeb741a8435e6423962dec2f918e4a24adc48c6de33dc8f062062",
)


class G2AdjointTerminalEnstrophyEvidence(_StrictFrozenModel):
    schedule_run_id: G2AdjointRunId
    initial_enstrophy: Enstrophy
    terminal_enstrophy: Enstrophy

    @model_validator(mode="after")
    def frozen_initial_enstrophy_is_exact(self) -> Self:
        if self.initial_enstrophy != G2_ADJOINT_TARGET_ENSTROPHY:
            raise ValueError("Gate 8B nonlinear initial enstrophy drifted")
        return self


class G2AdjointProbeEvidence(_StrictFrozenModel):
    probe_id: G2AdjointFixtureId
    probe_role: G2AdjointProbeRole
    fixture_member_name: G2AdjointArchiveMemberName
    byte_sha256: Sha256Digest
    raw_projected_enstrophy: G2AdjointPositiveScalar
    recomputed_raw_projected_enstrophy: G2AdjointPositiveScalar
    normalization_scale: G2AdjointPositiveScalar
    scale_formula: G2AdjointPositiveScalar
    post_projection_enstrophy: G2AdjointPositiveScalar
    recomputed_member_enstrophy: G2AdjointPositiveScalar
    target_enstrophy: Enstrophy = G2_ADJOINT_TARGET_ENSTROPHY
    scale_relative_error: G2AdjointRelativeError
    map_relative_error: G2AdjointRelativeError
    target_relative_error: G2AdjointRelativeError
    gate_margin: NumericalMargin
    projected: Literal[True] = True
    normalized_to_target_enstrophy: Literal[True] = True
    construction_passed: Literal[True] = True

    @model_validator(mode="after")
    def projected_probe_construction_is_exact(self) -> Self:
        if (
            self.probe_id != G2_ADJOINT_CONNECTED_RANK_THREE_PROBE_ID
            or self.probe_role is not G2AdjointProbeRole.CONNECTED_RANK_THREE
        ):
            raise ValueError("Gate 8B connected-rank-three probe identity drifted")
        if self.target_enstrophy != G2_ADJOINT_TARGET_ENSTROPHY:
            raise ValueError("Gate 8B probe target enstrophy drifted")
        expected = _probe_construction_metrics(
            self.raw_projected_enstrophy,
            self.normalization_scale,
            self.post_projection_enstrophy,
        )
        if not _same_binary64(self.normalization_scale, expected[0]):
            raise ValueError("Gate 8B probe normalization scale drifted")
        if not _same_binary64(
            self.raw_projected_enstrophy,
            self.recomputed_raw_projected_enstrophy,
        ):
            raise ValueError("Gate 8B raw projected probe enstrophy link drifted")
        if not _same_binary64(self.scale_formula, expected[0]):
            raise ValueError("Gate 8B probe scale formula drifted")
        if not _same_binary64(
            self.post_projection_enstrophy,
            self.recomputed_member_enstrophy,
        ):
            raise ValueError("Gate 8B probe member enstrophy link drifted")
        recorded_errors = (
            self.scale_relative_error,
            self.map_relative_error,
            self.target_relative_error,
        )
        if any(
            not _same_binary64(recorded, reconstructed)
            for recorded, reconstructed in zip(recorded_errors, expected[1:4], strict=True)
        ):
            raise ValueError("Gate 8B probe construction error drifted")
        if not _same_binary64(self.gate_margin, expected[4]):
            raise ValueError("Gate 8B probe construction margin drifted")
        if expected[4] <= 0.0:
            raise ValueError("Gate 8B probe construction did not pass")
        return self


class G2AdjointCategoricalCoefficientEvidence(_StrictFrozenModel):
    gate_id: G2AdjointGateId
    fixture_id: G2AdjointFixtureId
    recorded_coefficient_bytes_sha256: Sha256Digest
    analytic_coefficient_bytes_sha256: Sha256Digest
    outside_support_positive_zero: GatePassedFlag
    gate_margin: NumericalMargin
    passed: GatePassedFlag

    @model_validator(mode="after")
    def coefficient_bytes_gate_is_reconstructed(self) -> Self:
        exact = (
            self.recorded_coefficient_bytes_sha256 == self.analytic_coefficient_bytes_sha256
            and self.outside_support_positive_zero
        )
        expected_margin = (
            G2_ADJOINT_STRUCTURAL_TOLERANCE if exact else -G2_ADJOINT_DENOMINATOR_FLOOR
        )
        if not _same_scalar(self.gate_margin, expected_margin):
            raise ValueError("Gate 8B categorical coefficient margin drifted")
        if self.passed is not exact:
            raise ValueError("Gate 8B categorical coefficient verdict drifted")
        return self


G2AdjointDirectGateEvidence = (
    G2AdjointPairingEvidence
    | G2AdjointTangencyEvidence
    | G2AdjointRieszEvidence
    | G2AdjointFieldIdentityEvidence
    | G2AdjointAnalyticZeroEvidence
    | G2AdjointCategoricalCoefficientEvidence
    | G2AdjointGradientNonvacuityEvidence
    | G2AdjointExactTargetEvidence
)
G2AdjointNestedRetractionEvidence = (
    G2AdjointFieldIdentityEvidence
    | G2AdjointRetractionEndpointEvidence
    | G2AdjointRetractionDerivativeSample
    | G2AdjointRetractionEvidence
)
G2AdjointNestedFiniteDifferenceEvidence = (
    G2AdjointFiniteDifferenceSample | G2AdjointFiniteDifferenceFamily
)


def _global_structure_coordinates() -> tuple[G2AdjointStructureCoordinate, ...]:
    return (
        *(
            G2AdjointStructureCoordinate(
                role=G2AdjointStructureRole.GATE8A_PHYSICAL_FIXTURE,
                fixture_id=fixture_id,
            )
            for fixture_id in G2_ADJOINT_GATE8A_FIXTURE_MEMBERS
        ),
        G2AdjointStructureCoordinate(
            role=G2AdjointStructureRole.CONNECTED_RANK_THREE_PROBE,
            fixture_id=G2_ADJOINT_CONNECTED_RANK_THREE_PROBE_ID,
        ),
        G2AdjointStructureCoordinate(
            role=G2AdjointStructureRole.SPARSE_SHEAR_FIXTURE,
            fixture_id="sparse_sine_shear",
        ),
        G2AdjointStructureCoordinate(
            role=G2AdjointStructureRole.SPARSE_SHEAR_FIXTURE,
            fixture_id="sparse_cosine_shear",
        ),
    )


def _schedule_structure_coordinates(
    schedule_run_id: G2AdjointRunId,
    step_count: StepIndex,
    directions: tuple[G2AdjointStructureCoordinate, ...],
) -> tuple[G2AdjointStructureCoordinate, ...]:
    coordinates: list[G2AdjointStructureCoordinate] = []
    for role in (
        G2AdjointStructureRole.FORWARD_STATE,
        G2AdjointStructureRole.FORWARD_TANGENT,
        G2AdjointStructureRole.ARBITRARY_REVERSE_COVECTOR,
    ):
        coordinates.extend(
            G2AdjointStructureCoordinate(
                role=role,
                schedule_run_id=schedule_run_id,
                step_index=step_index,
            )
            for step_index in range(step_count + 1)
        )
    coordinates.extend(
        G2AdjointStructureCoordinate(
            role=G2AdjointStructureRole.ARBITRARY_RECOMPUTED_TERMINAL,
            schedule_run_id=schedule_run_id,
            step_index=step_index,
        )
        for step_index in range(step_count - 1, -1, -1)
    )
    coordinates.extend(
        G2AdjointStructureCoordinate(
            role=G2AdjointStructureRole.OBJECTIVE_REVERSE_COVECTOR,
            schedule_run_id=schedule_run_id,
            step_index=step_index,
        )
        for step_index in range(step_count + 1)
    )
    coordinates.extend(
        G2AdjointStructureCoordinate(
            role=G2AdjointStructureRole.OBJECTIVE_RECOMPUTED_TERMINAL,
            schedule_run_id=schedule_run_id,
            step_index=step_index,
        )
        for step_index in range(step_count - 1, -1, -1)
    )
    for step_index in (0, step_count // 2):
        coordinates.extend(
            (
                G2AdjointStructureCoordinate(
                    role=G2AdjointStructureRole.LOCAL_ONE_STEP_TANGENT_TERMINAL,
                    schedule_run_id=schedule_run_id,
                    step_index=step_index,
                ),
                G2AdjointStructureCoordinate(
                    role=G2AdjointStructureRole.LOCAL_ONE_STEP_INITIAL_COVECTOR,
                    schedule_run_id=schedule_run_id,
                    step_index=step_index,
                ),
            )
        )
    for role in (
        G2AdjointStructureRole.SHEAR_FORWARD_STATE,
        G2AdjointStructureRole.SHEAR_FORWARD_TANGENT,
        G2AdjointStructureRole.SHEAR_REVERSE_COVECTOR,
    ):
        coordinates.extend(
            G2AdjointStructureCoordinate(
                role=role,
                schedule_run_id=schedule_run_id,
                step_index=step_index,
            )
            for step_index in range(step_count + 1)
        )
    coordinates.extend(
        G2AdjointStructureCoordinate(
            role=G2AdjointStructureRole.SHEAR_RECOMPUTED_TERMINAL,
            schedule_run_id=schedule_run_id,
            step_index=step_index,
        )
        for step_index in range(step_count - 1, -1, -1)
    )
    raw_direction = directions[0]
    coordinates.extend(
        (
            G2AdjointStructureCoordinate(
                role=G2AdjointStructureRole.RAW_TANGENT,
                schedule_run_id=schedule_run_id,
                direction_id=raw_direction.direction_id,
                direction_role=raw_direction.direction_role,
            ),
            G2AdjointStructureCoordinate(
                role=G2AdjointStructureRole.NORMALIZED_DIRECTION,
                schedule_run_id=schedule_run_id,
                direction_id=raw_direction.direction_id,
                direction_role=raw_direction.direction_role,
            ),
        )
    )
    projected_by_length = {
        direction.length_scale: direction
        for direction in directions
        if direction.length_scale is not None
    }
    for length_scale in G2_ADJOINT_H1_LENGTHS:
        direction_role = _projected_direction_role(length_scale)
        coordinates.extend(
            G2AdjointStructureCoordinate(
                role=role,
                schedule_run_id=schedule_run_id,
                length_scale=length_scale,
                direction_role=direction_role,
            )
            for role in (
                G2AdjointStructureRole.RIESZ_GRADIENT,
                G2AdjointStructureRole.RIESZ_NORMAL,
                G2AdjointStructureRole.PROJECTED_GRADIENT,
                G2AdjointStructureRole.PROJECTED_TANGENT,
            )
        )
        direction = projected_by_length.get(length_scale)
        if direction is not None:
            coordinates.append(direction)
    for direction in directions:
        for epsilon in G2_ADJOINT_EPSILONS:
            for sign in ("minus", "plus"):
                coordinates.append(
                    G2AdjointStructureCoordinate(
                        role=G2AdjointStructureRole.RETRACTION_ENDPOINT,
                        schedule_run_id=schedule_run_id,
                        length_scale=direction.length_scale,
                        direction_id=direction.direction_id,
                        direction_role=direction.direction_role,
                        epsilon=epsilon,
                        sign=sign,
                    )
                )
    expected_count = 10 * step_count + 31 + 11 * (len(directions) - 1)
    if len(coordinates) != expected_count:
        raise ValueError("Gate 8B schedule structural count construction drifted")
    return tuple(coordinates)


def _structure_coordinate_is_archived(
    coordinate: G2AdjointStructureCoordinate,
    step_count: StepIndex | None,
) -> GatePassedFlag:
    if coordinate.schedule_run_id is None:
        return True
    if step_count is None:
        raise ValueError("Gate 8B scheduled structure lacks its step count")
    if coordinate.role in {
        G2AdjointStructureRole.FORWARD_STATE,
        G2AdjointStructureRole.FORWARD_TANGENT,
    }:
        return coordinate.step_index == step_count
    if coordinate.role in {
        G2AdjointStructureRole.ARBITRARY_REVERSE_COVECTOR,
        G2AdjointStructureRole.OBJECTIVE_REVERSE_COVECTOR,
        G2AdjointStructureRole.SHEAR_REVERSE_COVECTOR,
    }:
        return coordinate.step_index in {0, step_count}
    if coordinate.role in {
        G2AdjointStructureRole.SHEAR_FORWARD_STATE,
        G2AdjointStructureRole.SHEAR_FORWARD_TANGENT,
    }:
        return coordinate.step_index == step_count
    return coordinate.role in {
        G2AdjointStructureRole.RAW_TANGENT,
        G2AdjointStructureRole.RIESZ_GRADIENT,
        G2AdjointStructureRole.RIESZ_NORMAL,
        G2AdjointStructureRole.PROJECTED_GRADIENT,
        G2AdjointStructureRole.PROJECTED_TANGENT,
        G2AdjointStructureRole.NORMALIZED_DIRECTION,
        G2AdjointStructureRole.RETRACTION_ENDPOINT,
    }


def _structure_digest_for_coordinate(
    structures: tuple[G2AdjointStructureEvidence, ...],
    coordinate: G2AdjointStructureCoordinate,
) -> Sha256Digest:
    matches = tuple(
        item.coefficient_byte_sha256 for item in structures if item.coordinate == coordinate
    )
    if len(matches) != 1:
        raise ValueError("Gate 8B structural coordinate digest link is not unique")
    return matches[0]


def _archived_structure_retention(
    structure: G2AdjointStructureEvidence,
) -> G2AdjointArchivedStructureRetention:
    if not isinstance(structure.retention, G2AdjointArchivedStructureRetention):
        raise ValueError("Gate 8B archived structure lacks an archived retention link")
    return structure.retention


def _require_finite_difference_reference_link(
    family: G2AdjointFiniteDifferenceFamily,
    pairings: tuple[G2AdjointPairingEvidence, ...],
    riesz_identities: tuple[G2AdjointRieszEvidence, ...],
    terminal_enstrophy: Enstrophy,
) -> None:
    references: tuple[G2AdjointRawScalar, ...]
    if family.kind is G2AdjointFiniteDifferenceKind.NONLINEAR_TRANSPOSE:
        pairing_matches = tuple(
            item
            for item in pairings
            if item.gate_id == family.pairing_gate_id
            and item.schedule_run_id == family.schedule_run_id
            and item.step_index == family.step_index
            and item.kind is G2AdjointPairingKind.NONLINEAR_TRANSPOSE
            and item.direction_id == family.direction_id
            and item.direction_role is family.direction_role
        )
        if (
            len(pairing_matches) != 1
            or family.operator_pairing_scale is None
            or not _same_scalar(
                family.operator_pairing_scale,
                pairing_matches[0].primitives.scale,
            )
        ):
            raise ValueError("Gate 8B operator finite-difference pairing link drifted")
        references = (pairing_matches[0].primitives.reference_derivative,)
    elif family.kind is G2AdjointFiniteDifferenceKind.UNCONSTRAINED_OBJECTIVE:
        pairing_matches = tuple(
            item
            for item in pairings
            if item.schedule_run_id == family.schedule_run_id
            and item.kind is G2AdjointPairingKind.TERMINAL_ENSTROPHY_TRANSPOSE
            and item.direction_id == family.direction_id
            and item.direction_role is family.direction_role
        )
        if len(pairing_matches) != 1:
            raise ValueError("Gate 8B unconstrained objective transpose link drifted")
        references = (pairing_matches[0].primitives.reference_derivative,)
    else:
        riesz_matches = tuple(
            item
            for item in riesz_identities
            if item.schedule_run_id == family.schedule_run_id
            and item.direction_id == family.direction_id
            and item.direction_role is family.direction_role
            and (
                family.kind is G2AdjointFiniteDifferenceKind.MANIFOLD_RAW_DIRECTION
                or item.length_scale == family.length_scale
            )
        )
        expected_match_count = (
            len(G2_ADJOINT_H1_LENGTHS)
            if family.kind is G2AdjointFiniteDifferenceKind.MANIFOLD_RAW_DIRECTION
            else 1
        )
        if len(riesz_matches) != expected_match_count:
            raise ValueError("Gate 8B manifold Riesz derivative link drifted")
        references = tuple(item.primitives.reference_derivative for item in riesz_matches)
    if (
        family.kind is not G2AdjointFiniteDifferenceKind.NONLINEAR_TRANSPOSE
        and family.terminal_enstrophy != terminal_enstrophy
    ):
        raise ValueError("Gate 8B objective finite-difference terminal link drifted")
    if any(
        sample.reference_derivative != reference
        for sample in family.samples
        for reference in references
    ):
        raise ValueError("Gate 8B finite-difference raw derivative link drifted")


class G2AdjointScientificEvidence(_StrictFrozenModel):
    probe: G2AdjointProbeEvidence
    gram_separation: G2AdjointGramEvidence
    pairings: tuple[G2AdjointPairingEvidence, ...]
    tangencies: tuple[G2AdjointTangencyEvidence, ...]
    riesz_identities: tuple[G2AdjointRieszEvidence, ...]
    field_identities: tuple[G2AdjointFieldIdentityEvidence, ...]
    analytic_zero_controls: tuple[G2AdjointAnalyticZeroEvidence, ...]
    categorical_coefficients: tuple[
        G2AdjointCategoricalCoefficientEvidence,
        G2AdjointCategoricalCoefficientEvidence,
    ]
    structures: tuple[G2AdjointStructureEvidence, ...]
    projected_gradient_fields: tuple[
        G2AdjointProjectedGradientFields,
        G2AdjointProjectedGradientFields,
        G2AdjointProjectedGradientFields,
        G2AdjointProjectedGradientFields,
        G2AdjointProjectedGradientFields,
        G2AdjointProjectedGradientFields,
    ]
    projected_gradient_nonvacuities: tuple[
        G2AdjointGradientNonvacuityEvidence,
        ...,
    ]
    projected_gradient_availabilities: tuple[
        G2AdjointProjectedGradientAvailability,
        G2AdjointProjectedGradientAvailability,
        G2AdjointProjectedGradientAvailability,
        G2AdjointProjectedGradientAvailability,
        G2AdjointProjectedGradientAvailability,
        G2AdjointProjectedGradientAvailability,
    ]
    raw_tangent_fields: tuple[
        G2AdjointRawTangentFields,
        G2AdjointRawTangentFields,
        G2AdjointRawTangentFields,
    ]
    normalized_directions: tuple[G2AdjointNormalizedDirectionEvidence, ...]
    retractions: tuple[G2AdjointRetractionEvidence, ...]
    finite_differences: tuple[G2AdjointFiniteDifferenceFamily, ...]
    exact_targets: tuple[G2AdjointExactTargetEvidence, ...]
    terminal_enstrophies: tuple[
        G2AdjointTerminalEnstrophyEvidence,
        G2AdjointTerminalEnstrophyEvidence,
        G2AdjointTerminalEnstrophyEvidence,
    ]

    def gate_projections(self) -> tuple[G2AdjointLedgerRow, ...]:
        rows = [
            G2AdjointLedgerRow(
                row_id=f"gate:{self.gram_separation.gate_id}",
                value=_status_value(self.gram_separation.passed),
                margin=self.gram_separation.gate_margin,
            )
        ]
        direct_groups: tuple[tuple[G2AdjointDirectGateEvidence, ...], ...] = (
            self.pairings,
            self.tangencies,
            self.riesz_identities,
            self.field_identities,
            self.analytic_zero_controls,
            self.categorical_coefficients,
        )
        for group in direct_groups:
            rows.extend(
                G2AdjointLedgerRow(
                    row_id=f"gate:{item.gate_id}",
                    value=_status_value(item.passed),
                    margin=item.gate_margin,
                )
                for item in group
            )
        rows.extend(
            G2AdjointLedgerRow(
                row_id=f"gate:structure:{item.structure_id}",
                value=_status_value(item.passed),
                margin=item.gate_margin,
            )
            for item in self.structures
        )
        rows.extend(
            G2AdjointLedgerRow(
                row_id=f"gate:{item.gate_id}",
                value=_status_value(item.passed),
                margin=item.gate_margin,
            )
            for item in self.projected_gradient_nonvacuities
        )
        rows.extend(
            G2AdjointLedgerRow(
                row_id=_availability_row_id(item),
                value=item.availability.value,
                margin=None,
            )
            for item in self.projected_gradient_availabilities
        )
        rows.extend(
            G2AdjointLedgerRow(
                row_id=f"gate:{item.gate_id}",
                value=_status_value(item.passed),
                margin=item.gate_margin,
            )
            for item in self.exact_targets
        )
        for retraction in self.retractions:
            mandatory_nested: tuple[G2AdjointNestedRetractionEvidence, ...] = (
                retraction.analytic_derivative,
                *retraction.endpoints,
            )
            rows.extend(
                G2AdjointLedgerRow(
                    row_id=f"gate:{item.gate_id}",
                    value=_status_value(item.passed),
                    margin=item.gate_margin,
                )
                for item in mandatory_nested
            )
            rows.extend(
                G2AdjointLedgerRow(
                    row_id=(
                        f"gate:{item.gate_id}"
                        if item.epsilon == G2_ADJOINT_PRIMARY_EPSILON
                        else f"diagnostic:{item.gate_id}"
                    ),
                    value=_status_value(item.passed),
                    margin=item.gate_margin,
                )
                for item in retraction.centered_derivatives
            )
            rows.append(
                G2AdjointLedgerRow(
                    row_id=f"gate:{retraction.gate_id}",
                    value=_status_value(retraction.passed),
                    margin=retraction.gate_margin,
                )
            )
        for family in self.finite_differences:
            rows.extend(
                G2AdjointLedgerRow(
                    row_id=(
                        f"gate:{item.gate_id}"
                        if item.epsilon == G2_ADJOINT_PRIMARY_EPSILON
                        else f"diagnostic:{item.gate_id}"
                    ),
                    value=_status_value(item.passed),
                    margin=item.gate_margin,
                )
                for item in family.samples
            )
            rows.append(
                G2AdjointLedgerRow(
                    row_id=f"gate:{family.gate_id}",
                    value=_status_value(family.passed),
                    margin=family.gate_margin,
                )
            )
        return tuple(rows)

    def mandatory_gate_projections(self) -> tuple[G2AdjointLedgerRow, ...]:
        all_rows = {row.row_id: row for row in self.gate_projections()}
        mandatory_ids = [
            f"gate:{self.gram_separation.gate_id}",
            *(
                f"gate:{item.gate_id}"
                for group in (
                    self.pairings,
                    self.tangencies,
                    self.riesz_identities,
                    self.field_identities,
                    self.analytic_zero_controls,
                    self.categorical_coefficients,
                    self.projected_gradient_nonvacuities,
                    self.exact_targets,
                )
                for item in group
            ),
            *(f"gate:structure:{item.structure_id}" for item in self.structures),
        ]
        primary_index = G2_ADJOINT_EPSILONS.index(G2_ADJOINT_PRIMARY_EPSILON)
        for retraction in self.retractions:
            mandatory_ids.extend(
                (
                    f"gate:{retraction.analytic_derivative.gate_id}",
                    *(f"gate:{item.gate_id}" for item in retraction.endpoints),
                    f"gate:{retraction.centered_derivatives[primary_index].gate_id}",
                    f"gate:{retraction.gate_id}",
                )
            )
        for family in self.finite_differences:
            mandatory_ids.extend(
                (
                    f"gate:{family.samples[primary_index].gate_id}",
                    f"gate:{family.gate_id}",
                )
            )
        return tuple(all_rows[row_id] for row_id in mandatory_ids)

    @model_validator(mode="after")
    def schedule_matrix_and_gate_graph_are_exact(self) -> Self:
        schedule_counts = {run_id: count for run_id, _, count in G2_ADJOINT_SCHEDULES}
        schedule_ids = tuple(schedule_counts)
        if tuple(item.schedule_run_id for item in self.terminal_enstrophies) != schedule_ids:
            raise ValueError("Gate 8B terminal-enstrophy schedule order drifted")
        if tuple(item.schedule_run_id for item in self.raw_tangent_fields) != schedule_ids:
            raise ValueError("Gate 8B raw-tangent field schedule order drifted")
        schedule_groups = (
            self.pairings,
            self.tangencies,
            self.riesz_identities,
            self.field_identities,
            self.analytic_zero_controls,
            self.projected_gradient_fields,
            self.projected_gradient_nonvacuities,
            self.projected_gradient_availabilities,
            self.raw_tangent_fields,
            self.normalized_directions,
            self.retractions,
            self.finite_differences,
            self.exact_targets,
        )
        if any(
            item.schedule_run_id not in schedule_counts
            for group in schedule_groups
            for item in group
        ):
            raise ValueError("Gate 8B evidence references an unknown schedule")
        schedule_rank = {run_id: index for index, run_id in enumerate(schedule_ids)}
        if any(
            tuple(schedule_rank[item.schedule_run_id] for item in group)
            != tuple(sorted(schedule_rank[item.schedule_run_id] for item in group))
            for group in schedule_groups
        ):
            raise ValueError("Gate 8B evidence schedule-block order drifted")
        expected_availability_keys = tuple(
            (run_id, length_scale, _projected_direction_role(length_scale))
            for run_id in schedule_ids
            for length_scale in G2_ADJOINT_H1_LENGTHS
        )
        observed_availability_keys = tuple(
            (item.schedule_run_id, item.length_scale, item.direction_role)
            for item in self.projected_gradient_availabilities
        )
        if observed_availability_keys != expected_availability_keys:
            raise ValueError("Gate 8B projected-gradient availability order drifted")
        observed_field_keys = tuple(
            (item.schedule_run_id, item.length_scale, item.direction_role)
            for item in self.projected_gradient_fields
        )
        if observed_field_keys != expected_availability_keys:
            raise ValueError("Gate 8B projected-gradient field order drifted")
        for availability, fields in zip(
            self.projected_gradient_availabilities,
            self.projected_gradient_fields,
            strict=True,
        ):
            if not _same_binary64(
                availability.projected_tangent_enstrophy,
                fields.projected_tangent_enstrophy,
            ):
                raise ValueError("Gate 8B projected-gradient enstrophy link drifted")
        projected_member_names = tuple(
            link.member_name
            for fields in self.projected_gradient_fields
            for link in (
                fields.riesz_gradient,
                fields.projected_gradient,
                fields.projected_tangent,
            )
        )
        if len(projected_member_names) != len(set(projected_member_names)):
            raise ValueError("Gate 8B projected-gradient archive links are not unique")
        probe_identity = (self.probe.probe_id, self.probe.probe_role)
        if (
            self.gram_separation.probe_id,
            self.gram_separation.probe_role,
        ) != probe_identity or any(
            (item.probe_id, item.probe_role) != probe_identity
            for item in self.pairings
            if item.kind is not G2AdjointPairingKind.TERMINAL_ENSTROPHY_TRANSPOSE
        ):
            raise ValueError("Gate 8B projected probe identity drifted across scientific roles")
        terminal_by_schedule = {
            item.schedule_run_id: item.terminal_enstrophy for item in self.terminal_enstrophies
        }
        for run_id, step_count in schedule_counts.items():
            schedule_availabilities = tuple(
                item
                for item in self.projected_gradient_availabilities
                if item.schedule_run_id == run_id
            )
            available_directions = tuple(
                item
                for item in schedule_availabilities
                if isinstance(item, G2AdjointAvailableProjectedGradient)
            )
            schedule_projected_fields = tuple(
                item for item in self.projected_gradient_fields if item.schedule_run_id == run_id
            )
            available_source_fields = tuple(
                fields
                for availability, fields in zip(
                    schedule_availabilities,
                    schedule_projected_fields,
                    strict=True,
                )
                if isinstance(availability, G2AdjointAvailableProjectedGradient)
            )
            expected_pairings = (
                (G2AdjointPairingKind.NONLINEAR_TRANSPOSE, 0),
                (G2AdjointPairingKind.NONLINEAR_TRANSPOSE, step_count // 2),
                (G2AdjointPairingKind.ONE_STEP_TRANSPOSE, 0),
                (G2AdjointPairingKind.ONE_STEP_TRANSPOSE, step_count // 2),
                (G2AdjointPairingKind.TRAJECTORY_TRANSPOSE, None),
                (G2AdjointPairingKind.TERMINAL_ENSTROPHY_TRANSPOSE, None),
            )
            observed_pairings = tuple(
                (item.kind, item.step_index)
                for item in self.pairings
                if item.schedule_run_id == run_id
            )
            if observed_pairings != expected_pairings:
                raise ValueError("Gate 8B transpose-pairing schedule matrix drifted")
            expected_lengths = (None, *G2_ADJOINT_H1_LENGTHS)
            observed_tangencies = tuple(
                item.length_scale for item in self.tangencies if item.schedule_run_id == run_id
            )
            if observed_tangencies != expected_lengths:
                raise ValueError("Gate 8B tangency schedule matrix drifted")
            observed_nonvacuities = tuple(
                item.length_scale
                for item in self.projected_gradient_nonvacuities
                if item.schedule_run_id == run_id
            )
            if observed_nonvacuities != G2_ADJOINT_H1_LENGTHS:
                raise ValueError("Gate 8B projected-gradient schedule matrix drifted")
            expected_direction_roles = (
                G2AdjointDirectionRole.RETRACTION_D_RAW,
                *(item.direction_role for item in available_directions),
            )
            expected_direction_lengths = (
                None,
                *(item.length_scale for item in available_directions),
            )
            schedule_directions = tuple(
                item for item in self.normalized_directions if item.schedule_run_id == run_id
            )
            if tuple(
                (item.length_scale, item.direction_role) for item in schedule_directions
            ) != tuple(zip(expected_direction_lengths, expected_direction_roles, strict=True)):
                raise ValueError("Gate 8B normalized-direction schedule matrix drifted")
            if len({item.direction_id for item in schedule_directions}) != len(schedule_directions):
                raise ValueError("Gate 8B frozen tangent identities are not distinct")
            raw_tangent = self.raw_tangent_fields[schedule_rank[run_id]]
            raw_direction = schedule_directions[0]
            if (
                raw_tangent.normalized_direction_id != raw_direction.direction_id
                or raw_tangent.direction_role is not raw_direction.direction_role
                or raw_tangent.source_tangent != raw_direction.source_tangent_archive_link
                or not _same_binary64(
                    raw_tangent.source_tangent_enstrophy,
                    raw_direction.source_tangent_enstrophy,
                )
            ):
                raise ValueError("Gate 8B raw-direction source-tangent link drifted")
            for availability, source_fields, direction in zip(
                available_directions,
                available_source_fields,
                schedule_directions[1:],
                strict=True,
            ):
                if (
                    availability.normalized_direction_id != direction.direction_id
                    or not _same_binary64(
                        availability.projected_tangent_enstrophy,
                        direction.source_tangent_enstrophy,
                    )
                    or source_fields.projected_tangent != direction.source_tangent_archive_link
                ):
                    raise ValueError("Gate 8B available normalized-direction link drifted")
            schedule_retractions = tuple(
                item for item in self.retractions if item.schedule_run_id == run_id
            )
            observed_retractions = tuple(
                (item.length_scale, item.direction_role, item.direction_id)
                for item in schedule_retractions
            )
            expected_retractions = tuple(
                (item.length_scale, item.direction_role, item.direction_id)
                for item in schedule_directions
            )
            if observed_retractions != expected_retractions:
                raise ValueError("Gate 8B retraction schedule matrix drifted")
            expected_riesz = tuple(
                (
                    length_scale,
                    direction.direction_role,
                    direction.direction_id,
                )
                for length_scale in G2_ADJOINT_H1_LENGTHS
                for direction in schedule_directions
            )
            observed_riesz = tuple(
                (item.length_scale, item.direction_role, item.direction_id)
                for item in self.riesz_identities
                if item.schedule_run_id == run_id
            )
            if observed_riesz != expected_riesz:
                raise ValueError("Gate 8B Riesz tangent schedule matrix drifted")
            observed_differences = tuple(
                (
                    item.kind,
                    item.step_index,
                    item.length_scale,
                    item.direction_role,
                    item.direction_id,
                )
                for item in self.finite_differences
                if item.schedule_run_id == run_id
            )
            expected_differences = (
                (
                    G2AdjointFiniteDifferenceKind.NONLINEAR_TRANSPOSE,
                    0,
                    None,
                    G2AdjointDirectionRole.GATE8A_H_RAW,
                    G2_ADJOINT_GATE8A_H_RAW_DIRECTION_ID,
                ),
                (
                    G2AdjointFiniteDifferenceKind.NONLINEAR_TRANSPOSE,
                    step_count // 2,
                    None,
                    G2AdjointDirectionRole.GATE8A_H_RAW,
                    G2_ADJOINT_GATE8A_H_RAW_DIRECTION_ID,
                ),
                (
                    G2AdjointFiniteDifferenceKind.UNCONSTRAINED_OBJECTIVE,
                    None,
                    None,
                    G2AdjointDirectionRole.GATE8A_H_RAW,
                    G2_ADJOINT_GATE8A_H_RAW_DIRECTION_ID,
                ),
                (
                    G2AdjointFiniteDifferenceKind.MANIFOLD_RAW_DIRECTION,
                    None,
                    None,
                    G2AdjointDirectionRole.RETRACTION_D_RAW,
                    schedule_directions[0].direction_id,
                ),
                *(
                    (
                        G2AdjointFiniteDifferenceKind.MANIFOLD_H1_DIRECTION,
                        None,
                        item.length_scale,
                        item.direction_role,
                        item.direction_id,
                    )
                    for item in schedule_directions[1:]
                ),
            )
            if observed_differences != expected_differences:
                raise ValueError("Gate 8B finite-difference schedule matrix drifted")
            for family in self.finite_differences:
                if family.schedule_run_id != run_id:
                    continue
                if family.kind is G2AdjointFiniteDifferenceKind.NONLINEAR_TRANSPOSE:
                    _require_finite_difference_reference_link(
                        family,
                        self.pairings,
                        self.riesz_identities,
                        terminal_by_schedule[run_id],
                    )
                    continue
                if family.kind is G2AdjointFiniteDifferenceKind.UNCONSTRAINED_OBJECTIVE:
                    expected_direction = G2_ADJOINT_GATE8A_H_RAW_DIRECTION_ID
                else:
                    role_index = expected_direction_roles.index(family.direction_role)
                    expected_direction = schedule_directions[role_index].direction_id
                if family.direction_id != expected_direction:
                    raise ValueError("Gate 8B objective finite-difference direction link drifted")
                _require_finite_difference_reference_link(
                    family,
                    self.pairings,
                    self.riesz_identities,
                    terminal_by_schedule[run_id],
                )
            observed_zero_controls = tuple(
                (item.kind, item.length_scale)
                for item in self.analytic_zero_controls
                if item.schedule_run_id == run_id
            )
            expected_zero_controls = (
                (G2AdjointAnalyticZeroKind.QUADRATURE_DERIVATIVE, None),
                (G2AdjointAnalyticZeroKind.CONSTRAINED_GRADIENT, 0.0),
                (
                    G2AdjointAnalyticZeroKind.CONSTRAINED_GRADIENT,
                    G2_ADJOINT_H1_LENGTHS[1],
                ),
                (G2AdjointAnalyticZeroKind.RADIAL_RETRACTION_DERIVATIVE, None),
            )
            if observed_zero_controls != expected_zero_controls:
                raise ValueError("Gate 8B analytic-zero schedule matrix drifted")
            observed_field_identities = tuple(
                (item.kind, item.length_scale)
                for item in self.field_identities
                if item.schedule_run_id == run_id
            )
            expected_field_identities = (
                (G2AdjointFieldIdentityKind.UNIT_SHEAR_ADJOINT, None),
                (G2AdjointFieldIdentityKind.TANGENT_PROJECTION, G2_ADJOINT_H1_LENGTHS[0]),
                (G2AdjointFieldIdentityKind.TANGENT_PROJECTION, G2_ADJOINT_H1_LENGTHS[1]),
            )
            if observed_field_identities != expected_field_identities:
                raise ValueError("Gate 8B field-identity schedule matrix drifted")
            observed_exact_targets = tuple(
                (item.kind, item.fixture_id, item.length_scale)
                for item in self.exact_targets
                if item.schedule_run_id == run_id
            )
            expected_exact_targets = (
                (G2AdjointExactTargetKind.UNIT_SHEAR_ADJOINT, "unit_shear", None),
                (
                    G2AdjointExactTargetKind.SPARSE_SHEAR_ENSTROPHY,
                    "sparse_sine_shear",
                    None,
                ),
                (
                    G2AdjointExactTargetKind.SPARSE_SHEAR_ENSTROPHY,
                    "sparse_cosine_shear",
                    None,
                ),
                (
                    G2AdjointExactTargetKind.H1_MULTIPLIER,
                    "h1_multiplier",
                    G2_ADJOINT_H1_LENGTHS[0],
                ),
                (
                    G2AdjointExactTargetKind.H1_MULTIPLIER,
                    "h1_multiplier",
                    G2_ADJOINT_H1_LENGTHS[1],
                ),
            )
            if observed_exact_targets != expected_exact_targets:
                raise ValueError("Gate 8B exact-target schedule matrix drifted")
        expected_structure_coordinates = (
            *_global_structure_coordinates(),
            *(
                coordinate
                for run_id, _, step_count in G2_ADJOINT_SCHEDULES
                for coordinate in _schedule_structure_coordinates(
                    run_id,
                    step_count,
                    tuple(
                        G2AdjointStructureCoordinate(
                            role=G2AdjointStructureRole.NORMALIZED_DIRECTION,
                            schedule_run_id=item.schedule_run_id,
                            length_scale=item.length_scale,
                            direction_id=item.direction_id,
                            direction_role=item.direction_role,
                        )
                        for item in self.normalized_directions
                        if item.schedule_run_id == run_id
                    ),
                )
            ),
        )
        observed_structure_coordinates = tuple(item.coordinate for item in self.structures)
        if observed_structure_coordinates != expected_structure_coordinates:
            raise ValueError("Gate 8B structural coordinate enumeration drifted")
        structure_ids = tuple(item.structure_id for item in self.structures)
        if len(structure_ids) != len(set(structure_ids)):
            raise ValueError("Gate 8B structural occurrence identities are not unique")
        archived_links: list[G2AdjointArchivedStructureRetention] = []
        for structure in self.structures:
            coordinate = structure.coordinate
            coordinate_step_count = (
                schedule_counts[coordinate.schedule_run_id]
                if coordinate.schedule_run_id is not None
                else None
            )
            should_archive = _structure_coordinate_is_archived(coordinate, coordinate_step_count)
            if should_archive:
                if not isinstance(structure.retention, G2AdjointArchivedStructureRetention):
                    raise ValueError("Gate 8B retained structural occurrence is not archived")
                expected_archive_role = (
                    G2AdjointStructureArchiveRole.FIXTURES
                    if coordinate.schedule_run_id is None
                    else G2AdjointStructureArchiveRole.RESULTS
                )
                if structure.retention.archive_role is not expected_archive_role:
                    raise ValueError("Gate 8B structural archive role drifted")
                archived_links.append(structure.retention)
            elif not isinstance(structure.retention, G2AdjointRegeneratedOnlyStructureRetention):
                raise ValueError("Gate 8B intermediate structural occurrence was archived")
        archived_member_names = tuple(item.member_name for item in archived_links)
        if len(archived_member_names) != len(set(archived_member_names)):
            raise ValueError("Gate 8B archived structural member links are not unique")
        projections = self.gate_projections()
        available_count = sum(
            isinstance(item, G2AdjointAvailableProjectedGradient)
            for item in self.projected_gradient_availabilities
        )
        expected_projection_count = 207 + len(self.structures) + 25 * available_count
        if len(projections) != expected_projection_count:
            raise ValueError("Gate 8B conditional ledger evidence count drifted")
        expected_mandatory_count = 141 + len(self.structures) + 17 * available_count
        if len(self.mandatory_gate_projections()) != expected_mandatory_count:
            raise ValueError("Gate 8B conditional mandatory-gate count drifted")
        if tuple(item.fixture_id for item in self.categorical_coefficients) != (
            "sparse_sine_shear",
            "sparse_cosine_shear",
        ):
            raise ValueError("Gate 8B categorical shear coefficient order drifted")
        row_ids = tuple(item.row_id for item in projections)
        if not row_ids or len(row_ids) != len(set(row_ids)):
            raise ValueError("Gate 8B scientific gate identities must be nonempty and unique")
        return self


def _expected_environment() -> tuple[tuple[NonblankText, NonblankText], ...]:
    return (
        ("VIRTUAL_ENV", G2_ADJOINT_VIRTUAL_ENV),
        ("UV_CACHE_DIR", G2_ADJOINT_UV_CACHE_DIRECTORY),
        ("UV", G2_ADJOINT_UV_EXECUTABLE),
        ("OPENBLAS_NUM_THREADS", "1"),
        ("OMP_NUM_THREADS", "1"),
        ("MKL_NUM_THREADS", "1"),
        ("NUMEXPR_NUM_THREADS", "1"),
        ("PYTHONDONTWRITEBYTECODE", "1"),
        ("PYTHONPYCACHEPREFIX", G2_ADJOINT_PYCACHE_PREFIX),
    )


def _require_process_for_checkpoint(
    process: G2AdjointProcessEvidence,
    checkpoint: ArtifactPath,
) -> None:
    expected_process_arguments = ("--output-directory", checkpoint)
    expected_original_arguments = (
        "-m",
        "ns_persistence.experiments.g2_adjoint_manifold",
        *expected_process_arguments,
    )
    if (
        not process.original_argv
        or not process.process_argv
        or not process.working_directory.startswith("/")
        or not process.python_executable.startswith("/")
        or process.original_argv[0] != process.python_executable
        or process.original_argv[1:] != expected_original_arguments
        or process.process_argv[1:] != expected_process_arguments
        or process.uv_executable != G2_ADJOINT_UV_EXECUTABLE
        or process.uv_run_recursion_depth != G2_ADJOINT_UV_RUN_RECURSION_DEPTH
    ):
        raise ValueError("Gate 8B observed process invocation drifted")


class G2AdjointAuthorizationPlanLock(_StrictFrozenModel):
    path: ArtifactPath
    sha256: Sha256Digest


class G2AdjointAuthorizationSourceFile(_StrictFrozenModel):
    path: ArtifactPath
    sha256: Sha256Digest


class G2AdjointV1PreservedFile(_StrictFrozenModel):
    path: ArtifactPath
    byte_length: G2AdjointAuthorizationRecordCount
    sha256: Sha256Digest


class G2AdjointV1PreservationLocks(_StrictFrozenModel):
    production_commit: GitRevision
    evidence_commit: GitRevision
    final_literals_path: ArtifactPath
    final_literals_sha256: Sha256Digest
    final_literals_payload_sha256: Sha256Digest
    final_literals_payload_length: G2AdjointAuthorizationRecordCount
    manifest_sha256: Sha256Digest
    authorization_ref: ArtifactPath
    authorization_tag_name: NonblankText
    tag_object_id: G2AdjointGitObjectId
    raw_tag_sha256: Sha256Digest
    source_closure_count: G2AdjointAuthorizationRecordCount
    source_closure_sha256: Sha256Digest
    historical_staging_path: ArtifactPath
    preserved_files: tuple[
        G2AdjointV1PreservedFile,
        G2AdjointV1PreservedFile,
        G2AdjointV1PreservedFile,
        G2AdjointV1PreservedFile,
        G2AdjointV1PreservedFile,
        G2AdjointV1PreservedFile,
        G2AdjointV1PreservedFile,
    ]

    @classmethod
    def frozen(cls) -> Self:
        files = tuple(
            G2AdjointV1PreservedFile(path=path, byte_length=length, sha256=digest)
            for path, length, digest in G2_ADJOINT_V1_PRESERVED_FILE_LOCKS
        )
        return cls(
            production_commit=G2_ADJOINT_V1_PRODUCTION_COMMIT,
            evidence_commit=G2_ADJOINT_V1_EVIDENCE_COMMIT,
            final_literals_path=G2_ADJOINT_V1_FINAL_LITERALS_PATH,
            final_literals_sha256=G2_ADJOINT_V1_FINAL_LITERALS_SHA256,
            final_literals_payload_sha256=G2_ADJOINT_V1_FINAL_LITERALS_PAYLOAD_SHA256,
            final_literals_payload_length=G2_ADJOINT_V1_FINAL_LITERALS_PAYLOAD_LENGTH,
            manifest_sha256=G2_ADJOINT_V1_MANIFEST_SHA256,
            authorization_ref=G2_ADJOINT_V1_AUTHORIZATION_REF,
            authorization_tag_name=G2_ADJOINT_V1_AUTHORIZATION_TAG_NAME,
            tag_object_id=G2_ADJOINT_V1_TAG_OBJECT_ID,
            raw_tag_sha256=G2_ADJOINT_V1_RAW_TAG_SHA256,
            source_closure_count=G2_ADJOINT_V1_SOURCE_CLOSURE_COUNT,
            source_closure_sha256=G2_ADJOINT_V1_SOURCE_CLOSURE_SHA256,
            historical_staging_path=G2_ADJOINT_V1_HISTORICAL_STAGING_PATH,
            preserved_files=(files[0], files[1], files[2], files[3], files[4], files[5], files[6]),
        )

    @model_validator(mode="after")
    def preservation_graph_is_exact(self) -> Self:
        observed = (
            self.production_commit,
            self.evidence_commit,
            self.final_literals_path,
            self.final_literals_sha256,
            self.final_literals_payload_sha256,
            self.final_literals_payload_length,
            self.manifest_sha256,
            self.authorization_ref,
            self.authorization_tag_name,
            self.tag_object_id,
            self.raw_tag_sha256,
            self.source_closure_count,
            self.source_closure_sha256,
            self.historical_staging_path,
            tuple((item.path, item.byte_length, item.sha256) for item in self.preserved_files),
        )
        expected = (
            G2_ADJOINT_V1_PRODUCTION_COMMIT,
            G2_ADJOINT_V1_EVIDENCE_COMMIT,
            G2_ADJOINT_V1_FINAL_LITERALS_PATH,
            G2_ADJOINT_V1_FINAL_LITERALS_SHA256,
            G2_ADJOINT_V1_FINAL_LITERALS_PAYLOAD_SHA256,
            G2_ADJOINT_V1_FINAL_LITERALS_PAYLOAD_LENGTH,
            G2_ADJOINT_V1_MANIFEST_SHA256,
            G2_ADJOINT_V1_AUTHORIZATION_REF,
            G2_ADJOINT_V1_AUTHORIZATION_TAG_NAME,
            G2_ADJOINT_V1_TAG_OBJECT_ID,
            G2_ADJOINT_V1_RAW_TAG_SHA256,
            G2_ADJOINT_V1_SOURCE_CLOSURE_COUNT,
            G2_ADJOINT_V1_SOURCE_CLOSURE_SHA256,
            G2_ADJOINT_V1_HISTORICAL_STAGING_PATH,
            G2_ADJOINT_V1_PRESERVED_FILE_LOCKS,
        )
        if observed != expected:
            raise ValueError("Gate 8B v1 preservation locks drifted")
        return self


G2_ADJOINT_AUTHORIZATION_SOURCE_CLOSURE_ADAPTER = TypeAdapter(
    tuple[G2AdjointAuthorizationSourceFile, ...]
)


def _authorization_source_closure_sha256(
    source_closure: tuple[G2AdjointAuthorizationSourceFile, ...],
) -> Sha256Digest:
    return sha256(
        G2_ADJOINT_AUTHORIZATION_SOURCE_CLOSURE_ADAPTER.dump_json(source_closure)
    ).hexdigest()


class G2AdjointAuthorizationProductionCommand(_StrictFrozenModel):
    working_directory: G2AdjointAbsolutePath
    operator_launcher: NonblankText
    python_executable: G2AdjointAbsolutePath
    argv_suffix: tuple[NonblankText, ...]
    orig_argv_suffix: tuple[NonblankText, ...]
    module: Literal["ns_persistence.experiments.g2_adjoint_manifold"]
    output_path: Literal["research/runs/g2-adjoint-manifold-v2"]

    @model_validator(mode="after")
    def invocation_shape_is_exact(self) -> Self:
        expected_argv_suffix = (
            "--output-directory",
            self.output_path,
        )
        expected_orig_suffix = ("-m", self.module, *expected_argv_suffix)
        if (
            self.working_directory != G2_ADJOINT_PRODUCTION_ROOT
            or self.operator_launcher != G2_ADJOINT_PRODUCTION_COMMAND
            or self.python_executable != G2_ADJOINT_PYTHON_EXECUTABLE
            or self.argv_suffix != expected_argv_suffix
            or self.orig_argv_suffix != expected_orig_suffix
        ):
            raise ValueError("Gate 8B authorization production command drifted")
        return self


class G2AdjointAuthorizationRuntimeLocks(_StrictFrozenModel):
    python_version: SoftwareVersion
    numpy_version: SoftwareVersion
    pydantic_version: SoftwareVersion
    project_version: SoftwareVersion
    numerical_thread_environment: tuple[
        G2AdjointEnvironmentValue,
        G2AdjointEnvironmentValue,
        G2AdjointEnvironmentValue,
        G2AdjointEnvironmentValue,
    ]
    virtual_environment: G2AdjointAbsolutePath
    uv_cache_directory: G2AdjointAbsolutePath
    uv_executable: G2AdjointAbsolutePath
    uv_run_recursion_depth: Literal["1"]
    python_dont_write_bytecode: Literal["1"]
    python_pycache_prefix: G2AdjointAbsolutePath
    requested_worker_count: Literal[1]
    effective_worker_count: Literal[1]
    platform_identifier: NonblankText
    machine_identifier: NonblankText
    git_object_format: Literal["sha1"]

    @model_validator(mode="after")
    def deterministic_runtime_is_exact(self) -> Self:
        expected_threads = _expected_environment()[3:7]
        observed_threads = tuple(
            (item.name, item.value) for item in self.numerical_thread_environment
        )
        if observed_threads != expected_threads:
            raise ValueError("Gate 8B authorization numerical thread environment drifted")
        if (
            self.virtual_environment != G2_ADJOINT_VIRTUAL_ENV
            or self.uv_cache_directory != G2_ADJOINT_UV_CACHE_DIRECTORY
            or self.uv_executable != G2_ADJOINT_UV_EXECUTABLE
            or self.uv_run_recursion_depth != G2_ADJOINT_UV_RUN_RECURSION_DEPTH
            or self.python_pycache_prefix != G2_ADJOINT_PYCACHE_PREFIX
        ):
            raise ValueError("Gate 8B authorization runtime lock drifted")
        return self


class G2AdjointAuthorizationGitPreconditions(_StrictFrozenModel):
    detached_head: Literal[True]
    pre_attempt_porcelain_v1_z_sha256: Sha256Digest
    replace_objects_disabled: Literal[True]
    grafts_absent: Literal[True]
    git_config_overrides_absent: Literal[True]
    tags_pointing_at_target: tuple[Literal["g2-adjoint-manifold-v2-production-authorization"]]

    @model_validator(mode="after")
    def clean_git_preconditions_are_exact(self) -> Self:
        if self.pre_attempt_porcelain_v1_z_sha256 != G2_ADJOINT_EMPTY_GIT_STATUS_SHA256:
            raise ValueError("Gate 8B authorization pre-attempt Git status is not empty")
        return self


class G2AdjointAuthorizationArtifactGraph(_StrictFrozenModel):
    attempt_marker_path: Literal["research/runs/g2-adjoint-manifold-v2-attempt.json"]
    checkpoint_directory: Literal["research/runs/g2-adjoint-manifold-v2"]
    root_staging_prefix: Literal[".g2-adjoint-manifold-v2-stage-"]
    pycache_path: G2AdjointAbsolutePath
    checkpoint_filenames: tuple[
        Literal["g2-adjoint-manifold-v2-config.json"],
        Literal["g2-adjoint-manifold-v2-fixtures.npz"],
        Literal["g2-adjoint-manifold-v2-results.npz"],
        Literal["g2-adjoint-manifold-v2-ledger.md"],
        Literal["g2-adjoint-manifold-v2-report.json"],
    ]
    support_role_order: tuple[
        Literal["attempt_marker"],
        Literal["config"],
        Literal["fixtures"],
        Literal["results"],
        Literal["ledger"],
    ]
    absent_repository_paths: tuple[ArtifactPath, ArtifactPath]
    absent_root_prefixes: tuple[ArtifactPath]
    absent_absolute_paths: tuple[G2AdjointAbsolutePath]
    nonzero_after_sealing_paths: tuple[ArtifactPath, ...]

    @model_validator(mode="after")
    def artifact_paths_and_orders_are_exact(self) -> Self:
        expected_nonzero = (
            G2_ADJOINT_ATTEMPT_MARKER_PATH,
            *(
                f"{G2_ADJOINT_CHECKPOINT_DIRECTORY}/{filename}"
                for filename in self.checkpoint_filenames
            ),
        )
        if (
            self.pycache_path != G2_ADJOINT_PYCACHE_PREFIX
            or self.absent_repository_paths
            != (G2_ADJOINT_ATTEMPT_MARKER_PATH, G2_ADJOINT_CHECKPOINT_DIRECTORY)
            or self.absent_root_prefixes != (G2_ADJOINT_STAGING_DIRECTORY_PREFIX,)
            or self.absent_absolute_paths != (G2_ADJOINT_PYCACHE_PREFIX,)
            or self.nonzero_after_sealing_paths != expected_nonzero
        ):
            raise ValueError("Gate 8B authorization artifact graph drifted")
        return self


class G2AdjointAuthorizationAvailableProjectedGradient(_StrictFrozenModel):
    schedule_run_id: G2AdjointRunId
    length_scale: G2AdjointLengthScale
    direction_role: G2AdjointDirectionRole
    availability: Literal[G2AdjointAvailabilityStatus.AVAILABLE]
    projected_tangent_enstrophy: G2AdjointPositiveScalar
    normalized_direction_id: G2AdjointDirectionId

    @model_validator(mode="after")
    def available_role_is_exact(self) -> Self:
        if self.direction_role is not _projected_direction_role(self.length_scale):
            raise ValueError("Gate 8B authorization availability role drifted")
        return self


class G2AdjointAuthorizationUnavailableProjectedGradient(_StrictFrozenModel):
    schedule_run_id: G2AdjointRunId
    length_scale: G2AdjointLengthScale
    direction_role: G2AdjointDirectionRole
    availability: Literal[G2AdjointAvailabilityStatus.UNAVAILABLE_EXACT_ZERO]
    projected_tangent_enstrophy: G2AdjointNonnegativeScalar

    @model_validator(mode="after")
    def unavailable_role_and_zero_are_exact(self) -> Self:
        if self.direction_role is not _projected_direction_role(self.length_scale):
            raise ValueError("Gate 8B authorization unavailability role drifted")
        if self.projected_tangent_enstrophy != 0.0:
            raise ValueError("Gate 8B authorization unavailable branch is not exact zero")
        return self


G2AdjointAuthorizationAvailabilityRecord = Annotated[
    G2AdjointAuthorizationAvailableProjectedGradient
    | G2AdjointAuthorizationUnavailableProjectedGradient,
    Field(discriminator="availability"),
]


class _G2AdjointAuthorizationArchiveMember(_StrictFrozenModel):
    name: G2AdjointArchiveMemberName
    shape: tuple[Literal[3], Literal[32], Literal[32], Literal[32]]
    dtype: Literal["<c16"]
    layout: Literal["component,kx_index,ky_index,kz_index"]
    index_order: Literal["numpy_fftfreq"]
    contiguity: Literal["C"]


class G2AdjointAuthorizationPhysicalArchiveMember(_G2AdjointAuthorizationArchiveMember):
    disposition: Literal[G2AdjointArchiveMemberDisposition.PHYSICAL_FIELD]
    coordinate: G2AdjointStructureCoordinate


class G2AdjointAuthorizationRawContaminationArchiveMember(_G2AdjointAuthorizationArchiveMember):
    disposition: Literal[G2AdjointArchiveMemberDisposition.RAW_CONTAMINATION]


G2AdjointAuthorizationArchiveMember = Annotated[
    G2AdjointAuthorizationPhysicalArchiveMember
    | G2AdjointAuthorizationRawContaminationArchiveMember,
    Field(discriminator="disposition"),
]


class G2AdjointAuthorizationArchivedStructureRetention(_StrictFrozenModel):
    retention: Literal[G2AdjointStructureRetentionKind.ARCHIVED]
    archive_role: G2AdjointStructureArchiveRole
    member_name: G2AdjointArchiveMemberName


class G2AdjointAuthorizationRegeneratedStructureRetention(_StrictFrozenModel):
    retention: Literal[G2AdjointStructureRetentionKind.REGENERATED_ONLY]


G2AdjointAuthorizationStructureRetention = Annotated[
    G2AdjointAuthorizationArchivedStructureRetention
    | G2AdjointAuthorizationRegeneratedStructureRetention,
    Field(discriminator="retention"),
]


class G2AdjointAuthorizationStructureRecord(_StrictFrozenModel):
    structure_id: G2AdjointStructureId
    coordinate: G2AdjointStructureCoordinate
    retention: G2AdjointAuthorizationStructureRetention


class G2AdjointAuthorizationRunRow(_StrictFrozenModel):
    run_id: G2AdjointRunId
    wall_time_disposition: Literal["exogenous"]


class G2AdjointAuthorizationScope(_StrictFrozenModel):
    evidence_level: Literal["E2"]
    classification: Literal["calibration"]
    optimizer_certified: Literal[False]
    continuum_theorem_proved: Literal[False]
    clay_door: Literal["none"]


class G2AdjointFinalLiteralSerialization(_StrictFrozenModel):
    config_schema_version: Literal["g2-adjoint-manifold-config-v2"]
    authorization_schema_version: Literal["g2-adjoint-manifold-production-authorization-v2"]
    candidate_schema_version: Literal["g2-adjoint-manifold-final-literals-candidate-v2"]
    attempt_marker_schema_version: Literal["g2-adjoint-manifold-attempt-v2"]
    report_schema_version: Literal["g2-adjoint-manifold-report-v2"]
    ledger_schema_version: Literal["g2-adjoint-manifold-ledger-v2"]
    archive_format: Literal["npz-stored-deterministic"]
    archive_shape: tuple[Literal[3], Literal[32], Literal[32], Literal[32]]
    archive_dtype: Literal["<c16"]
    archive_layout: Literal["component,kx_index,ky_index,kz_index"]
    archive_index_order: Literal["numpy_fftfreq"]
    archive_contiguity: Literal["C"]
    json_encoding: Literal["UTF-8"]
    json_layout: Literal["compact-model-field-order"]
    line_terminator: Literal["LF"]


class G2AdjointFinalLiteralGraph(_StrictFrozenModel):
    availability_records: tuple[
        G2AdjointAuthorizationAvailabilityRecord,
        G2AdjointAuthorizationAvailabilityRecord,
        G2AdjointAuthorizationAvailabilityRecord,
        G2AdjointAuthorizationAvailabilityRecord,
        G2AdjointAuthorizationAvailabilityRecord,
        G2AdjointAuthorizationAvailabilityRecord,
    ]
    fixture_archive_members: tuple[G2AdjointAuthorizationArchiveMember, ...]
    result_archive_members: tuple[G2AdjointAuthorizationArchiveMember, ...]
    structure_records: tuple[G2AdjointAuthorizationStructureRecord, ...]
    ledger_row_ids: tuple[G2AdjointLedgerRowId, ...]
    ledger_row_count: G2AdjointAuthorizationRecordCount
    mandatory_ledger_row_count: G2AdjointAuthorizationRecordCount
    run_row_ids: tuple[
        G2AdjointAuthorizationRunRow,
        G2AdjointAuthorizationRunRow,
        G2AdjointAuthorizationRunRow,
    ]
    scientific_scope: G2AdjointAuthorizationScope

    @model_validator(mode="after")
    def literal_graph_is_exact(self) -> Self:
        expected_availability_keys = tuple(
            (run_id, length_scale, _projected_direction_role(length_scale))
            for run_id, _, _ in G2_ADJOINT_SCHEDULES
            for length_scale in G2_ADJOINT_H1_LENGTHS
        )
        observed_availability_keys = tuple(
            (item.schedule_run_id, item.length_scale, item.direction_role)
            for item in self.availability_records
        )
        if observed_availability_keys != expected_availability_keys:
            raise ValueError("Gate 8B authorization availability order drifted")
        expected_structure_coordinates = (
            *_global_structure_coordinates(),
            *(
                coordinate
                for run_id, _, step_count in G2_ADJOINT_SCHEDULES
                for coordinate in _schedule_structure_coordinates(
                    run_id,
                    step_count,
                    _authorization_direction_coordinates(
                        run_id,
                        self.structure_records,
                        self.availability_records,
                    ),
                )
            ),
        )
        if tuple(item.coordinate for item in self.structure_records) != (
            expected_structure_coordinates
        ):
            raise ValueError("Gate 8B authorization structural enumeration drifted")
        structure_ids = tuple(item.structure_id for item in self.structure_records)
        if len(structure_ids) != len(set(structure_ids)):
            raise ValueError("Gate 8B authorization structure identities are not unique")
        schedule_counts = {run_id: count for run_id, _, count in G2_ADJOINT_SCHEDULES}
        for item in self.structure_records:
            step_count = (
                schedule_counts[item.coordinate.schedule_run_id]
                if item.coordinate.schedule_run_id is not None
                else None
            )
            should_archive = _structure_coordinate_is_archived(item.coordinate, step_count)
            if should_archive is not isinstance(
                item.retention,
                G2AdjointAuthorizationArchivedStructureRetention,
            ):
                raise ValueError("Gate 8B authorization structure retention drifted")
            if isinstance(item.retention, G2AdjointAuthorizationArchivedStructureRetention):
                expected_role = (
                    G2AdjointStructureArchiveRole.FIXTURES
                    if item.coordinate.schedule_run_id is None
                    else G2AdjointStructureArchiveRole.RESULTS
                )
                if item.retention.archive_role is not expected_role:
                    raise ValueError("Gate 8B authorization structure archive role drifted")
        _authorization_archive_graph_is_exact(
            self.fixture_archive_members,
            self.result_archive_members,
            self.structure_records,
        )
        available_count = sum(
            isinstance(item, G2AdjointAuthorizationAvailableProjectedGradient)
            for item in self.availability_records
        )
        expected_total_count = (
            207
            + len(self.structure_records)
            + 25 * available_count
            + len(G2AdjointGateVerdict.model_fields)
            + 1
        )
        expected_mandatory_count = 141 + len(self.structure_records) + 17 * available_count
        if (
            self.ledger_row_count != len(self.ledger_row_ids)
            or self.ledger_row_count != expected_total_count
            or self.mandatory_ledger_row_count != expected_mandatory_count
            or self.mandatory_ledger_row_count
            != sum(item.startswith("gate:") for item in self.ledger_row_ids)
            or len(self.ledger_row_ids) != len(set(self.ledger_row_ids))
        ):
            raise ValueError("Gate 8B authorization ledger counts or identities drifted")
        structure_row_ids = tuple(f"gate:structure:{item}" for item in structure_ids)
        observed_structure_rows = tuple(
            item for item in self.ledger_row_ids if item.startswith("gate:structure:")
        )
        availability_row_ids = tuple(
            f"availability:{item.schedule_run_id}:{item.direction_role.value}"
            for item in self.availability_records
        )
        observed_availability_rows = tuple(
            item for item in self.ledger_row_ids if item.startswith("availability:")
        )
        expected_ledger_tail = (
            *(f"verdict:{name}" for name in G2AdjointGateVerdict.model_fields),
            "report:status",
        )
        structure_positions = tuple(
            index
            for index, item in enumerate(self.ledger_row_ids)
            if item.startswith("gate:structure:")
        )
        expected_structure_positions = tuple(
            range(structure_positions[0], structure_positions[0] + len(structure_positions))
        )
        typed_rows = all(
            item.startswith(("gate:", "diagnostic:", "availability:", "verdict:"))
            or item == "report:status"
            for item in self.ledger_row_ids
        )
        if (
            observed_structure_rows != structure_row_ids
            or observed_availability_rows != availability_row_ids
            or structure_positions != expected_structure_positions
            or tuple(item for item in self.ledger_row_ids if item.startswith("verdict:"))
            != expected_ledger_tail[:-1]
            or sum(item == "report:status" for item in self.ledger_row_ids) != 1
            or self.ledger_row_ids[-len(expected_ledger_tail) :] != expected_ledger_tail
            or not typed_rows
        ):
            raise ValueError("Gate 8B authorization ledger semantic projection drifted")
        expected_run_ids = tuple(run_id for run_id, _, _ in G2_ADJOINT_SCHEDULES)
        if tuple(item.run_id for item in self.run_row_ids) != expected_run_ids:
            raise ValueError("Gate 8B authorization run-row order drifted")
        return self


def _reject_duplicate_final_literal_json_pairs(
    pairs: list[tuple[NonblankText, object]],
) -> dict[NonblankText, object]:
    result: dict[NonblankText, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _reject_nonfinite_final_literal_json_constant(value: NonblankText) -> None:
    raise ValueError(f"nonfinite JSON constant: {value}")


class G2AdjointV1ProductionCommand(_StrictFrozenModel):
    working_directory: G2AdjointAbsolutePath
    operator_launcher: NonblankText
    python_executable: G2AdjointAbsolutePath
    argv_suffix: tuple[NonblankText, ...]
    orig_argv_suffix: tuple[NonblankText, ...]
    module: Literal["ns_persistence.experiments.g2_adjoint_manifold"]
    output_path: Literal["research/runs/g2-adjoint-manifold-v1"]


class G2AdjointV1RuntimeLocks(_StrictFrozenModel):
    python_version: SoftwareVersion
    numpy_version: SoftwareVersion
    pydantic_version: SoftwareVersion
    project_version: SoftwareVersion
    numerical_thread_environment: tuple[
        G2AdjointEnvironmentValue,
        G2AdjointEnvironmentValue,
        G2AdjointEnvironmentValue,
        G2AdjointEnvironmentValue,
    ]
    virtual_environment: G2AdjointAbsolutePath
    uv_cache_directory: G2AdjointAbsolutePath
    uv_executable: G2AdjointAbsolutePath
    uv_run_recursion_depth: Literal["1"]
    python_dont_write_bytecode: Literal["1"]
    python_pycache_prefix: G2AdjointAbsolutePath
    requested_worker_count: Literal[1]
    effective_worker_count: Literal[1]
    platform_identifier: NonblankText
    machine_identifier: NonblankText
    git_object_format: Literal["sha1"]


class G2AdjointV1GitPreconditions(_StrictFrozenModel):
    detached_head: Literal[True]
    pre_attempt_porcelain_v1_z_sha256: Sha256Digest
    replace_objects_disabled: Literal[True]
    grafts_absent: Literal[True]
    git_config_overrides_absent: Literal[True]
    tags_pointing_at_target: tuple[Literal["g2-adjoint-manifold-v1-production-authorization"]]


class G2AdjointV1ArtifactGraph(_StrictFrozenModel):
    attempt_marker_path: Literal["research/runs/g2-adjoint-manifold-v1-attempt.json"]
    checkpoint_directory: Literal["research/runs/g2-adjoint-manifold-v1"]
    root_staging_prefix: Literal[".g2-adjoint-manifold-v1-stage-"]
    pycache_path: G2AdjointAbsolutePath
    checkpoint_filenames: tuple[
        Literal["g2-adjoint-manifold-v1-config.json"],
        Literal["g2-adjoint-manifold-v1-fixtures.npz"],
        Literal["g2-adjoint-manifold-v1-results.npz"],
        Literal["g2-adjoint-manifold-v1-ledger.md"],
        Literal["g2-adjoint-manifold-v1-report.json"],
    ]
    support_role_order: tuple[
        Literal["attempt_marker"],
        Literal["config"],
        Literal["fixtures"],
        Literal["results"],
        Literal["ledger"],
    ]
    absent_repository_paths: tuple[ArtifactPath, ArtifactPath]
    absent_root_prefixes: tuple[ArtifactPath]
    absent_absolute_paths: tuple[G2AdjointAbsolutePath]
    nonzero_after_sealing_paths: tuple[ArtifactPath, ...]


class G2AdjointV1FinalLiteralSerialization(_StrictFrozenModel):
    config_schema_version: Literal["g2-adjoint-manifold-config-v1"]
    authorization_schema_version: Literal["g2-adjoint-manifold-production-authorization-v1"]
    candidate_schema_version: Literal["g2-adjoint-manifold-final-literals-candidate-v1"]
    attempt_marker_schema_version: Literal["g2-adjoint-manifold-attempt-v1"]
    report_schema_version: Literal["g2-adjoint-manifold-report-v1"]
    ledger_schema_version: Literal["g2-adjoint-manifold-ledger-v1"]
    archive_format: Literal["npz-stored-deterministic"]
    archive_shape: tuple[Literal[3], Literal[32], Literal[32], Literal[32]]
    archive_dtype: Literal["<c16"]
    archive_layout: Literal["component,kx_index,ky_index,kz_index"]
    archive_index_order: Literal["numpy_fftfreq"]
    archive_contiguity: Literal["C"]
    json_encoding: Literal["UTF-8"]
    json_layout: Literal["compact-model-field-order"]
    line_terminator: Literal["LF"]


class G2AdjointV1FinalLiteralCandidate(_StrictFrozenModel):
    schema_version: Literal["g2-adjoint-manifold-final-literals-candidate-v1"]
    run_id: Literal["g2-adjoint-manifold-v1"]
    config: G2AdjointConfig
    source_closure_paths: tuple[ArtifactPath, ...]
    effective_plan_prefix_locks: tuple[G2AdjointAuthorizationPlanLock, ...]
    final_literals_amendment_path: Literal["private-plans/g2-adjoint-manifold-gate-amendment-8.md"]
    production_command: G2AdjointV1ProductionCommand
    retained_replay_command: NonblankText
    runtime_locks: G2AdjointV1RuntimeLocks
    git_preconditions: G2AdjointV1GitPreconditions
    artifact_graph: G2AdjointV1ArtifactGraph
    literal_graph: G2AdjointFinalLiteralGraph
    serialization_literals: G2AdjointV1FinalLiteralSerialization

    @field_validator("config", mode="before")
    @classmethod
    def project_v1_config_identity_to_v2(cls, value: object) -> object:
        if not isinstance(value, dict):
            return value
        projected = value.copy()
        if (
            projected.get("schema_version") != "g2-adjoint-manifold-config-v1"
            or projected.get("run_id") != "g2-adjoint-manifold-v1"
        ):
            raise ValueError("Gate 8B v1 config identity drifted")
        projected["schema_version"] = "g2-adjoint-manifold-config-v2"
        projected["run_id"] = "g2-adjoint-manifold-v2"
        for field_name in (
            "integrations",
            "finite_difference_epsilons",
            "adjacent_epsilons",
            "h1_length_scales",
        ):
            field_value = projected.get(field_name)
            if not isinstance(field_value, list):
                raise ValueError("Gate 8B v1 config tuple representation drifted")
            projected[field_name] = tuple(field_value)
        return projected

    @classmethod
    def from_canonical_json_line(cls, payload: BinaryContent) -> Self:
        if not payload.endswith(b"\n") or payload.endswith(b"\n\n") or b"\r" in payload:
            raise ValueError("Gate 8B v1 final-literal candidate framing drifted")
        json.loads(
            payload[:-1],
            object_pairs_hook=_reject_duplicate_final_literal_json_pairs,
            parse_constant=_reject_nonfinite_final_literal_json_constant,
        )
        candidate = cls.model_validate_json(payload[:-1], strict=True)
        return candidate


class G2AdjointFinalLiteralCandidate(_StrictFrozenModel):
    schema_version: Literal["g2-adjoint-manifold-final-literals-candidate-v2"]
    run_id: Literal["g2-adjoint-manifold-v2"]
    config: G2AdjointConfig
    source_closure_paths: tuple[ArtifactPath, ...]
    effective_plan_prefix_locks: tuple[G2AdjointAuthorizationPlanLock, ...]
    final_literals_amendment_path: Literal["private-plans/g2-adjoint-manifold-v2-final-literals.md"]
    v1_preservation: G2AdjointV1PreservationLocks
    production_command: G2AdjointAuthorizationProductionCommand
    retained_replay_command: NonblankText
    runtime_locks: G2AdjointAuthorizationRuntimeLocks
    git_preconditions: G2AdjointAuthorizationGitPreconditions
    artifact_graph: G2AdjointAuthorizationArtifactGraph
    literal_graph: G2AdjointFinalLiteralGraph
    serialization_literals: G2AdjointFinalLiteralSerialization

    def canonical_json_line(self) -> BinaryContent:
        return self.model_dump_json().encode("utf-8") + b"\n"

    @classmethod
    def from_canonical_json_line(cls, payload: BinaryContent) -> Self:
        if not payload.endswith(b"\n") or payload.endswith(b"\n\n") or b"\r" in payload:
            raise ValueError("Gate 8B final-literal candidate framing drifted")
        json.loads(
            payload[:-1],
            object_pairs_hook=_reject_duplicate_final_literal_json_pairs,
            parse_constant=_reject_nonfinite_final_literal_json_constant,
        )
        candidate = cls.model_validate_json(payload[:-1], strict=True)
        if candidate.canonical_json_line() != payload:
            raise ValueError("Gate 8B final-literal candidate JSON is not canonical")
        return candidate

    @model_validator(mode="after")
    def candidate_is_complete_and_precommit_only(self) -> Self:
        expected_field_order = (
            "schema_version",
            "run_id",
            "config",
            "source_closure_paths",
            "effective_plan_prefix_locks",
            "final_literals_amendment_path",
            "v1_preservation",
            "production_command",
            "retained_replay_command",
            "runtime_locks",
            "git_preconditions",
            "artifact_graph",
            "literal_graph",
            "serialization_literals",
        )
        expected_plan_locks = tuple(
            G2AdjointAuthorizationPlanLock(path=path, sha256=digest)
            for path, digest in G2_ADJOINT_PREREGISTRATION_LOCKS
        )
        if tuple(type(self).model_fields) != expected_field_order:
            raise ValueError("Gate 8B final-literal candidate field order drifted")
        if self.source_closure_paths != G2_ADJOINT_AUTHORIZATION_SOURCE_CLOSURE_PATHS:
            raise ValueError("Gate 8B final-literal source closure path sequence drifted")
        if self.effective_plan_prefix_locks != expected_plan_locks:
            raise ValueError("Gate 8B final-literal plan-prefix locks drifted")
        if self.final_literals_amendment_path != G2_ADJOINT_FINAL_LITERALS_AMENDMENT_PATH:
            raise ValueError("Gate 8B final-literal amendment path drifted")
        if self.v1_preservation != G2AdjointV1PreservationLocks.frozen():
            raise ValueError("Gate 8B final-literal v1 preservation graph drifted")
        if self.retained_replay_command != G2_ADJOINT_REPLAY_COMMAND:
            raise ValueError("Gate 8B final-literal replay command drifted")
        return self


def _authorization_direction_coordinates(
    schedule_run_id: G2AdjointRunId,
    structure_records: tuple[G2AdjointAuthorizationStructureRecord, ...],
    availability_records: tuple[G2AdjointAuthorizationAvailabilityRecord, ...],
) -> tuple[G2AdjointStructureCoordinate, ...]:
    raw_tangents = tuple(
        item.coordinate
        for item in structure_records
        if item.coordinate.schedule_run_id == schedule_run_id
        and item.coordinate.role is G2AdjointStructureRole.RAW_TANGENT
    )
    if len(raw_tangents) != 1:
        raise ValueError("Gate 8B authorization raw-tangent structure is not unique")
    raw_tangent = raw_tangents[0]
    raw_direction = G2AdjointStructureCoordinate(
        role=G2AdjointStructureRole.NORMALIZED_DIRECTION,
        schedule_run_id=schedule_run_id,
        direction_id=raw_tangent.direction_id,
        direction_role=raw_tangent.direction_role,
    )
    projected_directions = tuple(
        G2AdjointStructureCoordinate(
            role=G2AdjointStructureRole.NORMALIZED_DIRECTION,
            schedule_run_id=schedule_run_id,
            length_scale=item.length_scale,
            direction_id=item.normalized_direction_id,
            direction_role=item.direction_role,
        )
        for item in availability_records
        if item.schedule_run_id == schedule_run_id
        and isinstance(item, G2AdjointAuthorizationAvailableProjectedGradient)
    )
    return (raw_direction, *projected_directions)


def _authorization_archive_graph_is_exact(
    fixture_members: tuple[G2AdjointAuthorizationArchiveMember, ...],
    result_members: tuple[G2AdjointAuthorizationArchiveMember, ...],
    structure_records: tuple[G2AdjointAuthorizationStructureRecord, ...],
) -> GatePassedFlag:
    names = tuple(item.name for item in (*fixture_members, *result_members))
    if not names or len(names) != len(set(names)):
        raise ValueError("Gate 8B authorization archive member identities drifted")
    physical_members = tuple(
        (archive_role, item)
        for archive_role, members in (
            (G2AdjointStructureArchiveRole.FIXTURES, fixture_members),
            (G2AdjointStructureArchiveRole.RESULTS, result_members),
        )
        for item in members
        if isinstance(item, G2AdjointAuthorizationPhysicalArchiveMember)
    )
    if any(
        (archive_role is G2AdjointStructureArchiveRole.FIXTURES)
        is not (item.coordinate.schedule_run_id is None)
        for archive_role, item in physical_members
    ):
        raise ValueError("Gate 8B authorization archive role coordinate drifted")
    archived_structures = tuple(
        item
        for item in structure_records
        if isinstance(item.retention, G2AdjointAuthorizationArchivedStructureRetention)
    )
    structure_links = tuple(
        (item.retention.archive_role, item.retention.member_name, item.coordinate)
        for item in archived_structures
        if isinstance(item.retention, G2AdjointAuthorizationArchivedStructureRetention)
    )
    member_links = tuple(
        (archive_role, item.name, item.coordinate) for archive_role, item in physical_members
    )
    if structure_links != member_links:
        raise ValueError("Gate 8B authorization physical archive subset drifted")
    return True


class G2AdjointAuthorizationManifest(_StrictFrozenModel):
    schema_version: Literal["g2-adjoint-manifold-production-authorization-v2"]
    run_id: Literal["g2-adjoint-manifold-v2"]
    target_commit: GitRevision
    git_object_format: Literal["sha1"]
    authorization_ref: Literal["refs/tags/g2-adjoint-manifold-v2-production-authorization"]
    authorization_tag_name: Literal["g2-adjoint-manifold-v2-production-authorization"]
    final_literals_amendment_path: Literal["private-plans/g2-adjoint-manifold-v2-final-literals.md"]
    final_literals_amendment_sha256: Sha256Digest
    v1_preservation: G2AdjointV1PreservationLocks
    effective_plan_locks: tuple[G2AdjointAuthorizationPlanLock, ...]
    source_closure: tuple[G2AdjointAuthorizationSourceFile, ...]
    source_closure_sha256: Sha256Digest
    production_command: G2AdjointAuthorizationProductionCommand
    runtime_locks: G2AdjointAuthorizationRuntimeLocks
    git_preconditions: G2AdjointAuthorizationGitPreconditions
    artifact_graph: G2AdjointAuthorizationArtifactGraph
    availability_records: tuple[
        G2AdjointAuthorizationAvailabilityRecord,
        G2AdjointAuthorizationAvailabilityRecord,
        G2AdjointAuthorizationAvailabilityRecord,
        G2AdjointAuthorizationAvailabilityRecord,
        G2AdjointAuthorizationAvailabilityRecord,
        G2AdjointAuthorizationAvailabilityRecord,
    ]
    fixture_archive_members: tuple[G2AdjointAuthorizationArchiveMember, ...]
    result_archive_members: tuple[G2AdjointAuthorizationArchiveMember, ...]
    structure_records: tuple[G2AdjointAuthorizationStructureRecord, ...]
    ledger_row_ids: tuple[G2AdjointLedgerRowId, ...]
    ledger_row_count: G2AdjointAuthorizationRecordCount
    mandatory_ledger_row_count: G2AdjointAuthorizationRecordCount
    run_row_ids: tuple[
        G2AdjointAuthorizationRunRow,
        G2AdjointAuthorizationRunRow,
        G2AdjointAuthorizationRunRow,
    ]
    scientific_scope: G2AdjointAuthorizationScope

    @classmethod
    def from_final_literals(
        cls,
        target_commit: GitRevision,
        source_closure: tuple[G2AdjointAuthorizationSourceFile, ...],
        final_literals: G2AdjointFinalLiteralCandidate,
        final_literals_sha256: Sha256Digest,
    ) -> Self:
        literal_graph = final_literals.literal_graph
        return cls(
            schema_version=G2_ADJOINT_AUTHORIZATION_SCHEMA_VERSION,
            run_id=G2_ADJOINT_RUN_ID,
            target_commit=target_commit,
            git_object_format="sha1",
            authorization_ref=G2_ADJOINT_AUTHORIZATION_REF,
            authorization_tag_name=G2_ADJOINT_AUTHORIZATION_TAG_NAME,
            final_literals_amendment_path=G2_ADJOINT_FINAL_LITERALS_AMENDMENT_PATH,
            final_literals_amendment_sha256=final_literals_sha256,
            v1_preservation=final_literals.v1_preservation,
            effective_plan_locks=(
                *final_literals.effective_plan_prefix_locks,
                G2AdjointAuthorizationPlanLock(
                    path=G2_ADJOINT_FINAL_LITERALS_AMENDMENT_PATH,
                    sha256=final_literals_sha256,
                ),
            ),
            source_closure=source_closure,
            source_closure_sha256=_authorization_source_closure_sha256(source_closure),
            production_command=final_literals.production_command,
            runtime_locks=final_literals.runtime_locks,
            git_preconditions=final_literals.git_preconditions,
            artifact_graph=final_literals.artifact_graph,
            availability_records=literal_graph.availability_records,
            fixture_archive_members=literal_graph.fixture_archive_members,
            result_archive_members=literal_graph.result_archive_members,
            structure_records=literal_graph.structure_records,
            ledger_row_ids=literal_graph.ledger_row_ids,
            ledger_row_count=literal_graph.ledger_row_count,
            mandatory_ledger_row_count=literal_graph.mandatory_ledger_row_count,
            run_row_ids=literal_graph.run_row_ids,
            scientific_scope=literal_graph.scientific_scope,
        )

    def canonical_json_bytes(self) -> BinaryContent:
        return self.model_dump_json().encode("utf-8")

    def source_closure_count(self) -> G2AdjointAuthorizationRecordCount:
        return len(self.source_closure)

    def raw_tag_bytes(self, commit_epoch: G2AdjointGitCommitEpoch) -> G2AdjointRawTagBytes:
        headers = (
            f"object {self.target_commit}\n"
            "type commit\n"
            f"tag {G2_ADJOINT_AUTHORIZATION_TAG_NAME}\n"
            f"tagger {G2_ADJOINT_AUTHORIZATION_TAGGER} {commit_epoch} +0000\n"
            "\n"
        ).encode()
        return headers + self.canonical_json_bytes() + b"\n"

    def final_literal_graph(self) -> G2AdjointFinalLiteralGraph:
        return G2AdjointFinalLiteralGraph(
            availability_records=self.availability_records,
            fixture_archive_members=self.fixture_archive_members,
            result_archive_members=self.result_archive_members,
            structure_records=self.structure_records,
            ledger_row_ids=self.ledger_row_ids,
            ledger_row_count=self.ledger_row_count,
            mandatory_ledger_row_count=self.mandatory_ledger_row_count,
            run_row_ids=self.run_row_ids,
            scientific_scope=self.scientific_scope,
        )

    @model_validator(mode="after")
    def canonical_authorization_graph_is_exact(self) -> Self:
        expected_field_order = (
            "schema_version",
            "run_id",
            "target_commit",
            "git_object_format",
            "authorization_ref",
            "authorization_tag_name",
            "final_literals_amendment_path",
            "final_literals_amendment_sha256",
            "v1_preservation",
            "effective_plan_locks",
            "source_closure",
            "source_closure_sha256",
            "production_command",
            "runtime_locks",
            "git_preconditions",
            "artifact_graph",
            "availability_records",
            "fixture_archive_members",
            "result_archive_members",
            "structure_records",
            "ledger_row_ids",
            "ledger_row_count",
            "mandatory_ledger_row_count",
            "run_row_ids",
            "scientific_scope",
        )
        if tuple(type(self).model_fields) != expected_field_order:
            raise ValueError("Gate 8B canonical authorization manifest field order drifted")
        expected_plan_prefix = tuple(
            G2AdjointAuthorizationPlanLock(path=path, sha256=digest)
            for path, digest in G2_ADJOINT_PREREGISTRATION_LOCKS
        )
        expected_final_lock = G2AdjointAuthorizationPlanLock(
            path=G2_ADJOINT_FINAL_LITERALS_AMENDMENT_PATH,
            sha256=self.final_literals_amendment_sha256,
        )
        if self.v1_preservation != G2AdjointV1PreservationLocks.frozen():
            raise ValueError("Gate 8B authorization v1 preservation graph drifted")
        if self.effective_plan_locks != (*expected_plan_prefix, expected_final_lock):
            raise ValueError("Gate 8B authorization effective-plan lock order drifted")
        closure_paths = tuple(item.path for item in self.source_closure)
        if closure_paths != G2_ADJOINT_AUTHORIZATION_SOURCE_CLOSURE_PATHS:
            raise ValueError("Gate 8B authorization source closure path sequence drifted")
        closure_by_path = {item.path: item.sha256 for item in self.source_closure}
        required_closure = (
            *((path, digest) for _, path, digest in G2_ADJOINT_PRIMARY_SOURCE_LOCKS),
            *G2_ADJOINT_PREREGISTRATION_LOCKS,
            (
                G2_ADJOINT_FINAL_LITERALS_AMENDMENT_PATH,
                self.final_literals_amendment_sha256,
            ),
            *G2_ADJOINT_GATE8A_DEPENDENCY_LOCKS,
        )
        if any(closure_by_path.get(path) != digest for path, digest in required_closure):
            raise ValueError("Gate 8B authorization source closure omitted an immutable lock")
        expected_closure_digest = _authorization_source_closure_sha256(self.source_closure)
        if self.source_closure_sha256 != expected_closure_digest:
            raise ValueError("Gate 8B authorization source-closure digest drifted")
        if self.runtime_locks.git_object_format != self.git_object_format:
            raise ValueError("Gate 8B authorization Git object-format locks disagree")
        self.final_literal_graph()
        return self


class G2AdjointAuthorizationObservation(_StrictFrozenModel):
    authorization_ref: Literal["refs/tags/g2-adjoint-manifold-v2-production-authorization"]
    tag_object_id: G2AdjointGitObjectId
    raw_tag_sha256: Sha256Digest
    target_commit: GitRevision
    manifest_sha256: Sha256Digest
    final_literals_amendment_sha256: Sha256Digest
    source_closure_sha256: Sha256Digest

    @classmethod
    def from_raw_tag(cls, raw_tag: G2AdjointAuthorizationRawTagIdentity) -> Self:
        manifest = raw_tag.manifest
        return cls(
            authorization_ref=manifest.authorization_ref,
            tag_object_id=raw_tag.tag_object_id,
            raw_tag_sha256=raw_tag.raw_tag_sha256,
            target_commit=manifest.target_commit,
            manifest_sha256=sha256(manifest.canonical_json_bytes()).hexdigest(),
            final_literals_amendment_sha256=manifest.final_literals_amendment_sha256,
            source_closure_sha256=manifest.source_closure_sha256,
        )


class G2AdjointAuthorizationRawTagIdentity(_StrictFrozenModel):
    manifest: G2AdjointAuthorizationManifest
    target_commit_epoch: G2AdjointGitCommitEpoch
    raw_tag_bytes: G2AdjointRawTagBytes
    tag_object_id: G2AdjointGitObjectId
    raw_tag_sha256: Sha256Digest
    direct_target_commit: GitRevision
    peeled_target_commit: GitRevision

    @model_validator(mode="after")
    def raw_annotated_tag_identity_is_exact(self) -> Self:
        expected_raw_tag = self.manifest.raw_tag_bytes(self.target_commit_epoch)
        object_header = f"tag {len(expected_raw_tag)}\0".encode("ascii")
        expected_object_id = sha1(
            object_header + expected_raw_tag,
            usedforsecurity=False,
        ).hexdigest()
        if (
            self.raw_tag_bytes != expected_raw_tag
            or self.raw_tag_sha256 != sha256(expected_raw_tag).hexdigest()
            or self.tag_object_id != expected_object_id
            or self.direct_target_commit != self.manifest.target_commit
            or self.peeled_target_commit != self.manifest.target_commit
        ):
            raise ValueError("Gate 8B raw authorization tag identity drifted")
        return self


class G2AdjointAuthorizationEvidence(_StrictFrozenModel):
    raw_tag: G2AdjointAuthorizationRawTagIdentity
    observation: G2AdjointAuthorizationObservation

    @model_validator(mode="after")
    def observation_is_derived_from_raw_tag(self) -> Self:
        if self.observation != G2AdjointAuthorizationObservation.from_raw_tag(self.raw_tag):
            raise ValueError("Gate 8B authorization observation drifted from raw tag")
        return self


class G2AdjointAttemptMarker(_StrictFrozenModel):
    schema_version: Literal["g2-adjoint-manifold-attempt-v2"]
    run_id: Literal["g2-adjoint-manifold-v2"]
    checkpoint_artifact_directory: ArtifactPath
    started_at: AwareTimestamp
    process: G2AdjointProcessEvidence
    environment: tuple[
        G2AdjointEnvironmentValue,
        G2AdjointEnvironmentValue,
        G2AdjointEnvironmentValue,
        G2AdjointEnvironmentValue,
        G2AdjointEnvironmentValue,
        G2AdjointEnvironmentValue,
        G2AdjointEnvironmentValue,
        G2AdjointEnvironmentValue,
        G2AdjointEnvironmentValue,
    ]

    @model_validator(mode="after")
    def marker_claim_shape_is_exact(self) -> Self:
        if self.checkpoint_artifact_directory != G2_ADJOINT_CHECKPOINT_DIRECTORY:
            raise ValueError("Gate 8B attempt checkpoint path drifted")
        if tuple(item.name for item in self.environment) != tuple(
            name for name, _ in _expected_environment()
        ):
            raise ValueError("Gate 8B attempt environment name order drifted")
        return self


class G2AdjointScheduleWallTime(_StrictFrozenModel):
    schedule_run_id: G2AdjointRunId
    wall_time: WallTimeSeconds


class G2AdjointProvenance(_StrictFrozenModel):
    checkpoint_run_id: Literal["g2-adjoint-manifold-v2"]
    checkpoint_artifact_directory: ArtifactPath
    timestamp: AwareTimestamp
    authorization_preflight: G2AdjointAuthorizationObservation
    authorization_prepublication: G2AdjointAuthorizationObservation
    preflight_snapshot: G2AdjointSourceSnapshot
    prepublication_snapshot: G2AdjointSourceSnapshot
    final_snapshot: G2AdjointSourceSnapshot
    staging_artifact_directory: ArtifactPath
    python_version: SoftwareVersion
    numpy_version: SoftwareVersion
    pydantic_version: SoftwareVersion
    project_version: SoftwareVersion
    requested_worker_count: WorkerCount
    worker_count: WorkerCount
    replay_command: NonblankText
    process: G2AdjointProcessEvidence
    environment: tuple[
        G2AdjointEnvironmentValue,
        G2AdjointEnvironmentValue,
        G2AdjointEnvironmentValue,
        G2AdjointEnvironmentValue,
        G2AdjointEnvironmentValue,
        G2AdjointEnvironmentValue,
        G2AdjointEnvironmentValue,
        G2AdjointEnvironmentValue,
        G2AdjointEnvironmentValue,
    ]
    schedule_wall_times: tuple[
        G2AdjointScheduleWallTime,
        G2AdjointScheduleWallTime,
        G2AdjointScheduleWallTime,
    ]
    artifacts: tuple[
        G2AdjointSupportArtifact,
        G2AdjointSupportArtifact,
        G2AdjointSupportArtifact,
        G2AdjointSupportArtifact,
        G2AdjointSupportArtifact,
    ]

    @model_validator(mode="after")
    def provenance_graph_is_complete_and_acyclic(self) -> Self:
        checkpoint = self.checkpoint_artifact_directory
        if checkpoint != G2_ADJOINT_CHECKPOINT_DIRECTORY:
            raise ValueError("Gate 8B checkpoint path drifted")
        staging = self.staging_artifact_directory
        if (
            not staging.startswith(G2_ADJOINT_STAGING_DIRECTORY_PREFIX)
            or staging == G2_ADJOINT_STAGING_DIRECTORY_PREFIX
            or "/" in staging
        ):
            raise ValueError("Gate 8B staging path is outside its dedicated prefix")
        protected_paths = (
            "src",
            "research",
            checkpoint,
            G2_ADJOINT_ATTEMPT_MARKER_PATH,
        )
        if any(_artifact_paths_overlap(staging, path) for path in protected_paths):
            raise ValueError("Gate 8B staging path collides with source or retained evidence")
        environment = tuple((item.name, item.value) for item in self.environment)
        if environment != _expected_environment():
            raise ValueError("Gate 8B numerical environment drifted")
        if self.requested_worker_count != 1 or self.worker_count != 1:
            raise ValueError("Gate 8B production is frozen to one worker")
        if self.replay_command != G2_ADJOINT_REPLAY_COMMAND:
            raise ValueError("Gate 8B replay command drifted")
        _require_process_for_checkpoint(self.process, checkpoint)
        if tuple(item.schedule_run_id for item in self.schedule_wall_times) != tuple(
            run_id for run_id, _, _ in G2_ADJOINT_SCHEDULES
        ):
            raise ValueError("Gate 8B wall-time schedule order drifted")
        snapshots = (
            self.preflight_snapshot,
            self.prepublication_snapshot,
            self.final_snapshot,
        )
        if self.authorization_preflight != self.authorization_prepublication:
            raise ValueError("Gate 8B authorization changed before publication")
        authorization = self.authorization_preflight
        authorization_closure = tuple(
            G2AdjointAuthorizationSourceFile.model_validate(item.model_dump())
            for item in self.final_snapshot.source_closure
        )
        if (
            any(item.git_revision != authorization.target_commit for item in snapshots)
            or any(item.tags != (G2_ADJOINT_AUTHORIZATION_TAG_NAME,) for item in snapshots)
            or _authorization_source_closure_sha256(authorization_closure)
            != authorization.source_closure_sha256
            or not any(
                item.path == G2_ADJOINT_FINAL_LITERALS_AMENDMENT_PATH
                and item.sha256 == authorization.final_literals_amendment_sha256
                for item in authorization_closure
            )
        ):
            raise ValueError("Gate 8B provenance authorization links drifted")
        revision_graph = tuple(
            (
                item.git_revision,
                item.branch_or_detached,
                item.tags,
                item.source_closure,
            )
            for item in snapshots
        )
        if len(set(revision_graph)) != 1:
            raise ValueError("Gate 8B revision or source closure changed during production")
        marker_entry = G2AdjointGitStatusEntry(
            index_status="?",
            worktree_status="?",
            path=G2_ADJOINT_ATTEMPT_MARKER_PATH,
            source_path=None,
        )
        if self.preflight_snapshot.git_status.entries != (marker_entry,):
            raise ValueError("Gate 8B preflight Git status is not marker-only")
        if self.prepublication_snapshot.git_status.entries != (marker_entry,):
            raise ValueError("Gate 8B prepublication Git status is not marker-only")
        expected_staged_entries = tuple(
            G2AdjointGitStatusEntry(
                index_status="?",
                worktree_status="?",
                path=f"{staging}/{name}",
                source_path=None,
            )
            for name in (
                G2_ADJOINT_CONFIG_FILENAME,
                G2_ADJOINT_FIXTURE_ARCHIVE_FILENAME,
                G2_ADJOINT_LEDGER_FILENAME,
                G2_ADJOINT_RESULT_ARCHIVE_FILENAME,
            )
        )
        if self.final_snapshot.git_status.entries != (*expected_staged_entries, marker_entry):
            raise ValueError("Gate 8B final Git status is not exact staging plus marker")
        artifact_paths = tuple(item.path for item in self.artifacts)
        expected_artifacts = (
            G2_ADJOINT_ATTEMPT_MARKER_PATH,
            f"{checkpoint}/{G2_ADJOINT_CONFIG_FILENAME}",
            f"{checkpoint}/{G2_ADJOINT_FIXTURE_ARCHIVE_FILENAME}",
            f"{checkpoint}/{G2_ADJOINT_RESULT_ARCHIVE_FILENAME}",
            f"{checkpoint}/{G2_ADJOINT_LEDGER_FILENAME}",
        )
        expected_roles = ("attempt_marker", "config", "fixtures", "results", "ledger")
        if (
            artifact_paths != expected_artifacts
            or tuple(item.role for item in self.artifacts) != expected_roles
        ):
            raise ValueError("Gate 8B support artifact graph drifted")
        return self


class G2AdjointScope(_StrictFrozenModel):
    claim: Literal[
        "For the frozen Gate 8B fixtures and schedule, the implemented reverse-stage map is "
        "the real-inner-product transpose of the implemented strict-dealiased fixed-step "
        "IFRK4 tangent; its terminal-enstrophy covector gives the same directional derivative "
        "as the Gate 8A tangent and independent centered finite differences; and the "
        "implemented H1 Riesz projection gives the derivative of the terminal objective on "
        "the frozen fixed-enstrophy manifold arcs."
    ]
    evidence_level: Literal["E2"]
    clay_door: Literal["none"]
    classification: Literal["calibration"]
    equation: Literal["unforced 3D incompressible Navier-Stokes"]
    domain: Literal["periodic unit cube [0,1)^3"]
    discrete_map: Literal["strict-dealiased fixed-step IFRK4"]
    adjoint_limited_to_frozen_map: Literal[True]
    optimizer_certified: Literal[False]
    stationary_point_certified: Literal[False]
    scaling_reproduced: Literal[False]
    continuum_theorem_proved: Literal[False]
    clay_problem_solved: Literal[False]


class G2AdjointGateVerdict(_StrictFrozenModel):
    source_locks: Literal[True]
    gate8a_fixture_replay: Literal[True]
    structural_invariants: GatePassedFlag
    gram_separation: GatePassedFlag
    nonlinear_transpose: GatePassedFlag
    nonlinear_scalar_finite_difference: GatePassedFlag
    one_step_transpose: GatePassedFlag
    trajectory_transpose: GatePassedFlag
    terminal_enstrophy_transpose: GatePassedFlag
    unit_shear_exact: GatePassedFlag
    unconstrained_finite_difference: GatePassedFlag
    retraction: GatePassedFlag
    tangency: GatePassedFlag
    h1_riesz: GatePassedFlag
    h1_projection: GatePassedFlag
    manifold_finite_difference: GatePassedFlag
    analytic_zero_controls: GatePassedFlag
    nonlinear_nonvacuity: GatePassedFlag
    trajectory_digests: Literal[True]
    numerical_gate_margins: GatePassedFlag
    archive_links_complete: Literal[True]
    passed: GatePassedFlag

    @model_validator(mode="after")
    def overall_verdict_is_exact_conjunction(self) -> Self:
        components = tuple(value for name, value in self if name != "passed")
        if self.passed is not all(components):
            raise ValueError("Gate 8B passed verdict must equal every frozen gate")
        return self


class G2AdjointLedgerRow(_StrictFrozenModel):
    row_id: G2AdjointLedgerRowId
    value: G2AdjointLedgerValue
    margin: NumericalMargin | None

    @model_validator(mode="after")
    def row_value_and_margin_shape_are_exact(self) -> Self:
        scientific_gate = self.row_id.startswith("gate:")
        diagnostic = self.row_id.startswith("diagnostic:")
        availability = self.row_id.startswith("availability:")
        verdict = self.row_id.startswith("verdict:")
        report_status = self.row_id == "report:status"
        if report_status:
            if self.value not in {"passed", "failed"} or self.margin is not None:
                raise ValueError("Gate 8B report-status ledger row drifted")
        elif scientific_gate or diagnostic:
            if self.value not in {"true", "false"} or self.margin is None:
                raise ValueError("Gate 8B scientific ledger row shape drifted")
        elif availability:
            if self.value not in {item.value for item in G2AdjointAvailabilityStatus}:
                raise ValueError("Gate 8B availability ledger value drifted")
            if self.margin is not None:
                raise ValueError("Gate 8B availability ledger row has a margin")
        elif verdict:
            if self.value not in {"true", "false"} or self.margin is not None:
                raise ValueError("Gate 8B verdict ledger row drifted")
        else:
            raise ValueError("Gate 8B ledger row identity is not typed")
        return self


class G2AdjointRunLedgerRow(_StrictFrozenModel):
    run_id: G2AdjointRunId
    rung: Literal["G2-Gate8B"]
    initial_enstrophy: Enstrophy
    final_time: FinalTime
    viscosity: Viscosity
    grid_size: GridSize
    time_step: TimeStep
    dealias_convention: Literal[DealiasConvention.STRICT_COMPONENTWISE_ONE_THIRD]
    optimizer: Literal["none"]
    iterations: Literal[0]
    wall_time: WallTimeSeconds
    terminal_enstrophy: Enstrophy
    normalized_terminal_enstrophy: G2AdjointNonnegativeScalar
    status: G2AdjointRunStatus

    @model_validator(mode="after")
    def common_run_row_is_reconstructed(self) -> Self:
        schedules = {run_id: time_step for run_id, time_step, _ in G2_ADJOINT_SCHEDULES}
        if self.run_id not in schedules or self.time_step != schedules[self.run_id]:
            raise ValueError("Gate 8B common run-row schedule drifted")
        fixed_values = (
            self.initial_enstrophy,
            self.final_time,
            self.viscosity,
            self.grid_size,
        )
        if fixed_values != (
            G2_ADJOINT_TARGET_ENSTROPHY,
            G2_ADJOINT_FINAL_TIME,
            G2_ADJOINT_VISCOSITY,
            G2_ADJOINT_GRID_SIZE,
        ):
            raise ValueError("Gate 8B common run-row equation drifted")
        expected_ratio = self.terminal_enstrophy / self.initial_enstrophy**1.5
        if not _same_scalar(self.normalized_terminal_enstrophy, expected_ratio):
            raise ValueError("Gate 8B common run-row diagnostic ratio drifted")
        return self


class G2AdjointLedgerDocument(_StrictFrozenModel):
    schema_version: Literal["g2-adjoint-manifold-ledger-v2"]
    rows: tuple[G2AdjointLedgerRow, ...]
    run_rows: tuple[
        G2AdjointRunLedgerRow,
        G2AdjointRunLedgerRow,
        G2AdjointRunLedgerRow,
    ]
    status: G2AdjointRunStatus

    @model_validator(mode="after")
    def ledger_is_canonical(self) -> Self:
        row_ids = tuple(item.row_id for item in self.rows)
        if not row_ids or len(row_ids) != len(set(row_ids)):
            raise ValueError("Gate 8B ledger rows must be nonempty and unique")
        if tuple(item.run_id for item in self.run_rows) != tuple(
            run_id for run_id, _, _ in G2_ADJOINT_SCHEDULES
        ):
            raise ValueError("Gate 8B common run-row order drifted")
        if any(item.status is not self.status for item in self.run_rows):
            raise ValueError("Gate 8B common run-row status drifted")
        if self.rows[-1] != G2AdjointLedgerRow(
            row_id="report:status",
            value=self.status.value,
            margin=None,
        ):
            raise ValueError("Gate 8B ledger report-status projection drifted")
        return self


class G2AdjointPayload(_StrictFrozenModel):
    scope: G2AdjointScope
    config: G2AdjointConfig
    attempt_marker: G2AdjointAttemptMarker
    sources: tuple[G2AdjointSourceLock, G2AdjointSourceLock]
    gate8a_fixture_dependency: G2AdjointGate8AFixtureArchiveEvidence
    archives: tuple[G2AdjointArchiveEvidence, G2AdjointArchiveEvidence]
    evidence: G2AdjointScientificEvidence
    trajectory_digests: tuple[
        G2AdjointTrajectoryDigest,
        G2AdjointTrajectoryDigest,
        G2AdjointTrajectoryDigest,
        G2AdjointTrajectoryDigest,
        G2AdjointTrajectoryDigest,
        G2AdjointTrajectoryDigest,
    ]
    verdict: G2AdjointGateVerdict
    status: G2AdjointRunStatus
    ledger: G2AdjointLedgerDocument
    provenance: G2AdjointProvenance

    @model_validator(mode="after")
    def evidence_verdict_status_and_ledger_are_reconstructed(self) -> Self:
        source_triplets = tuple((item.source_id, item.path, item.sha256) for item in self.sources)
        if source_triplets != G2_ADJOINT_PRIMARY_SOURCE_LOCKS:
            raise ValueError("Gate 8B primary source locks drifted")
        gate8a_fixture_replay = self.gate8a_fixture_dependency.matches_config(self.config)
        if not gate8a_fixture_replay:
            raise ValueError("Gate 8B retained Gate 8A fixture/config link drifted")
        if tuple(item.role for item in self.archives) != ("fixtures", "results"):
            raise ValueError("Gate 8B archive role order drifted")
        fixture_archive, result_archive = self.archives
        archive_members = (*fixture_archive.members, *result_archive.members)
        archive_member_names = tuple(item.name for item in archive_members)
        if len(archive_member_names) != len(set(archive_member_names)):
            raise ValueError("Gate 8B archive member identities overlap")
        physical_members = tuple(
            (G2AdjointStructureArchiveRole(archive.role), item)
            for archive in self.archives
            for item in archive.members
            if item.disposition is G2AdjointArchiveMemberDisposition.PHYSICAL_FIELD
        )
        archived_structures = tuple(
            item
            for item in self.evidence.structures
            if isinstance(item.retention, G2AdjointArchivedStructureRetention)
        )
        archived_links = tuple(_archived_structure_retention(item) for item in archived_structures)
        if tuple((item.archive_role, item.member_name) for item in archived_links) != tuple(
            (archive_role, member.name) for archive_role, member in physical_members
        ):
            raise ValueError("Gate 8B physical structural/archive projection drifted")
        if any(
            structure.shape != member.shape
            or structure.dtype != member.dtype
            or structure.layout != member.contiguity
            or structure.coefficient_byte_sha256 != member.byte_sha256
            or link.member_byte_sha256 != member.byte_sha256
            for structure, link, (_, member) in zip(
                archived_structures,
                archived_links,
                physical_members,
                strict=True,
            )
        ):
            raise ValueError("Gate 8B physical structural/archive metadata drifted")
        fixture_members = {item.name: item for item in fixture_archive.members}
        probe_member = fixture_members.get(self.evidence.probe.fixture_member_name)
        if (
            probe_member is None
            or probe_member.disposition is not G2AdjointArchiveMemberDisposition.PHYSICAL_FIELD
            or probe_member.byte_sha256 != self.evidence.probe.byte_sha256
        ):
            raise ValueError("Gate 8B projected probe fixture link drifted")
        result_members = {item.name: item for item in result_archive.members}
        projected_links = tuple(
            link
            for fields in self.evidence.projected_gradient_fields
            for link in (
                fields.riesz_gradient,
                fields.projected_gradient,
                fields.projected_tangent,
            )
        )
        source_tangent_links = tuple(
            item.source_tangent_archive_link for item in self.evidence.normalized_directions
        )
        raw_tangent_links = tuple(item.source_tangent for item in self.evidence.raw_tangent_fields)
        normalized_links = tuple(
            item.normalized_direction_archive_link for item in self.evidence.normalized_directions
        )
        linked_member_names = tuple(
            item.member_name for item in (*projected_links, *normalized_links)
        )
        if len(linked_member_names) != len(set(linked_member_names)):
            raise ValueError("Gate 8B gradient archive links overlap")
        if any(
            (member := result_members.get(link.member_name)) is None
            or member.disposition is not G2AdjointArchiveMemberDisposition.PHYSICAL_FIELD
            or member.byte_sha256 != link.byte_sha256
            for link in (
                *projected_links,
                *source_tangent_links,
                *raw_tangent_links,
                *normalized_links,
            )
        ):
            raise ValueError("Gate 8B gradient archive member link drifted")
        gate8a_structure_hashes = tuple(
            _structure_digest_for_coordinate(
                self.evidence.structures,
                G2AdjointStructureCoordinate(
                    role=G2AdjointStructureRole.GATE8A_PHYSICAL_FIXTURE,
                    fixture_id=fixture_id,
                ),
            )
            for fixture_id in G2_ADJOINT_GATE8A_FIXTURE_MEMBERS
        )
        if gate8a_structure_hashes != G2_ADJOINT_GATE8A_FIXTURE_MEMBER_HASHES:
            raise ValueError("Gate 8B regenerated Gate 8A structure bytes drifted")
        probe_structure_hash = _structure_digest_for_coordinate(
            self.evidence.structures,
            G2AdjointStructureCoordinate(
                role=G2AdjointStructureRole.CONNECTED_RANK_THREE_PROBE,
                fixture_id=G2_ADJOINT_CONNECTED_RANK_THREE_PROBE_ID,
            ),
        )
        if probe_structure_hash != self.evidence.probe.byte_sha256:
            raise ValueError("Gate 8B connected-probe structure bytes drifted")
        schedule_ids = tuple(run_id for run_id, _, _ in G2_ADJOINT_SCHEDULES)
        initial_structure_links = (
            (G2AdjointStructureRole.FORWARD_STATE, G2_ADJOINT_GATE8A_FIXTURE_MEMBER_HASHES[1]),
            (G2AdjointStructureRole.FORWARD_TANGENT, G2_ADJOINT_GATE8A_FIXTURE_MEMBER_HASHES[0]),
            (
                G2AdjointStructureRole.SHEAR_FORWARD_STATE,
                G2_ADJOINT_GATE8A_FIXTURE_MEMBER_HASHES[3],
            ),
            (
                G2AdjointStructureRole.SHEAR_FORWARD_TANGENT,
                G2_ADJOINT_GATE8A_FIXTURE_MEMBER_HASHES[2],
            ),
        )
        if any(
            _structure_digest_for_coordinate(
                self.evidence.structures,
                G2AdjointStructureCoordinate(
                    role=role,
                    schedule_run_id=run_id,
                    step_index=0,
                ),
            )
            != expected_digest
            for run_id in schedule_ids
            for role, expected_digest in initial_structure_links
        ):
            raise ValueError("Gate 8B regenerated initial structure bytes drifted")
        expected_trajectory_keys = tuple(
            (run_id, kind)
            for run_id in schedule_ids
            for kind in (
                G2AdjointPairingKind.TRAJECTORY_TRANSPOSE,
                G2AdjointPairingKind.TERMINAL_ENSTROPHY_TRANSPOSE,
            )
        )
        if (
            tuple((item.schedule_run_id, item.covector_kind) for item in self.trajectory_digests)
            != expected_trajectory_keys
        ):
            raise ValueError("Gate 8B trajectory-digest schedule order drifted")
        for trajectory in self.trajectory_digests:
            accepted_hashes = tuple(
                _structure_digest_for_coordinate(
                    self.evidence.structures,
                    G2AdjointStructureCoordinate(
                        role=G2AdjointStructureRole.FORWARD_STATE,
                        schedule_run_id=trajectory.schedule_run_id,
                        step_index=item.step_index,
                    ),
                )
                for item in trajectory.accepted_states
            )
            if accepted_hashes != tuple(item.state_sha256 for item in trajectory.accepted_states):
                raise ValueError("Gate 8B accepted-state structural digest link drifted")
            covector_role = (
                G2AdjointStructureRole.ARBITRARY_REVERSE_COVECTOR
                if trajectory.covector_kind is G2AdjointPairingKind.TRAJECTORY_TRANSPOSE
                else G2AdjointStructureRole.OBJECTIVE_REVERSE_COVECTOR
            )
            recomputed_role = (
                G2AdjointStructureRole.ARBITRARY_RECOMPUTED_TERMINAL
                if trajectory.covector_kind is G2AdjointPairingKind.TRAJECTORY_TRANSPOSE
                else G2AdjointStructureRole.OBJECTIVE_RECOMPUTED_TERMINAL
            )
            initial_by_step = {
                item.step_index: item.initial_covector_sha256 for item in trajectory.reverse_steps
            }
            step_count = len(trajectory.reverse_steps)
            expected_covector_hashes = (
                *(initial_by_step[step_index] for step_index in range(step_count)),
                trajectory.reverse_steps[0].incoming_covector_sha256,
            )
            observed_covector_hashes = tuple(
                _structure_digest_for_coordinate(
                    self.evidence.structures,
                    G2AdjointStructureCoordinate(
                        role=covector_role,
                        schedule_run_id=trajectory.schedule_run_id,
                        step_index=step_index,
                    ),
                )
                for step_index in range(step_count + 1)
            )
            if observed_covector_hashes != expected_covector_hashes:
                raise ValueError("Gate 8B reverse-covector structural digest link drifted")
            observed_recomputed_hashes = tuple(
                _structure_digest_for_coordinate(
                    self.evidence.structures,
                    G2AdjointStructureCoordinate(
                        role=recomputed_role,
                        schedule_run_id=trajectory.schedule_run_id,
                        step_index=item.step_index,
                    ),
                )
                for item in trajectory.reverse_steps
            )
            if observed_recomputed_hashes != tuple(
                item.recomputed_terminal_sha256 for item in trajectory.reverse_steps
            ):
                raise ValueError("Gate 8B recomputed-terminal structural digest link drifted")
        for arbitrary, terminal in zip(
            self.trajectory_digests[::2],
            self.trajectory_digests[1::2],
            strict=True,
        ):
            if arbitrary.accepted_states != terminal.accepted_states:
                raise ValueError("Gate 8B paired trajectory state digests drifted")
            if tuple(item.recomputed_terminal_sha256 for item in arbitrary.reverse_steps) != tuple(
                item.recomputed_terminal_sha256 for item in terminal.reverse_steps
            ):
                raise ValueError("Gate 8B paired recomputed terminal digests drifted")
            if (
                arbitrary.initial_state_anchor != terminal.initial_state_anchor
                or arbitrary.terminal_state_anchor != terminal.terminal_state_anchor
            ):
                raise ValueError("Gate 8B paired trajectory state endpoint links drifted")
        gate8a_members = {item.name: item for item in self.gate8a_fixture_dependency.members}
        for trajectory in self.trajectory_digests:
            initial_state = gate8a_members.get(trajectory.initial_state_anchor.member_name)
            if (
                initial_state is None
                or initial_state.name != "nonlinear_initial_hat"
                or initial_state.byte_sha256 != trajectory.initial_state_anchor.byte_sha256
            ):
                raise ValueError("Gate 8B trajectory initial Gate 8A state link drifted")
            for anchor in trajectory.result_anchors():
                member = result_members.get(anchor.member_name)
                if (
                    member is None
                    or member.disposition is not G2AdjointArchiveMemberDisposition.PHYSICAL_FIELD
                    or member.byte_sha256 != anchor.byte_sha256
                ):
                    raise ValueError("Gate 8B trajectory result endpoint link drifted")
            if trajectory.covector_kind is G2AdjointPairingKind.TRAJECTORY_TRANSPOSE and (
                trajectory.terminal_covector_anchor.probe_id != self.evidence.probe.probe_id
                or trajectory.terminal_covector_anchor.probe_role
                is not self.evidence.probe.probe_role
                or trajectory.terminal_covector_anchor.byte_sha256
                != self.evidence.probe.byte_sha256
            ):
                raise ValueError("Gate 8B arbitrary terminal covector probe link drifted")
        if self.attempt_marker.started_at != self.provenance.timestamp:
            raise ValueError("Gate 8B marker/provenance timestamp drifted")
        if (
            self.attempt_marker.process != self.provenance.process
            or self.attempt_marker.environment != self.provenance.environment
        ):
            raise ValueError("Gate 8B marker/provenance runtime evidence drifted")
        closure_by_path = {
            item.path: item.sha256 for item in self.provenance.final_snapshot.source_closure
        }
        source_locks = all(
            closure_by_path.get(item.path) == item.sha256 for item in self.sources
        ) and all(
            closure_by_path.get(path) == digest
            for path, digest in (
                *G2_ADJOINT_PREREGISTRATION_LOCKS,
                *G2_ADJOINT_GATE8A_DEPENDENCY_LOCKS,
            )
        )
        if not source_locks:
            raise ValueError("Gate 8B immutable source closure drifted")
        support_by_role = {item.role: item for item in self.provenance.artifacts}
        archive_links = (
            support_by_role["fixtures"].path == fixture_archive.path
            and support_by_role["fixtures"].sha256 == fixture_archive.sha256
            and support_by_role["results"].path == result_archive.path
            and support_by_role["results"].sha256 == result_archive.sha256
        )
        if not archive_links:
            raise ValueError("Gate 8B support/archive hash link drifted")
        pairing_groups = {
            kind: tuple(item for item in self.evidence.pairings if item.kind is kind)
            for kind in G2AdjointPairingKind
        }
        difference_groups = {
            kind: tuple(item for item in self.evidence.finite_differences if item.kind is kind)
            for kind in G2AdjointFiniteDifferenceKind
        }
        field_groups = {
            kind: tuple(item for item in self.evidence.field_identities if item.kind is kind)
            for kind in G2AdjointFieldIdentityKind
        }
        objective_differences = tuple(
            item
            for item in self.evidence.finite_differences
            if item.kind is not G2AdjointFiniteDifferenceKind.NONLINEAR_TRANSPOSE
        )
        all_projected_directions_available = all(
            item.availability is G2AdjointAvailabilityStatus.AVAILABLE
            for item in self.evidence.projected_gradient_availabilities
        )
        gate_rows = self.evidence.gate_projections()
        numerical_margins = all(
            item.margin is not None and item.margin > 0.0 and item.value == "true"
            for item in self.evidence.mandatory_gate_projections()
        )
        trajectory_digests = len(self.trajectory_digests) == 2 * len(G2_ADJOINT_SCHEDULES)
        if not trajectory_digests:
            raise ValueError("Gate 8B trajectory digest graph is incomplete")
        component_values = (
            source_locks,
            gate8a_fixture_replay,
            all(item.passed for item in self.evidence.structures),
            self.evidence.gram_separation.passed,
            all(item.passed for item in pairing_groups[G2AdjointPairingKind.NONLINEAR_TRANSPOSE]),
            all(
                item.passed
                for item in difference_groups[G2AdjointFiniteDifferenceKind.NONLINEAR_TRANSPOSE]
            ),
            all(item.passed for item in pairing_groups[G2AdjointPairingKind.ONE_STEP_TRANSPOSE]),
            all(item.passed for item in pairing_groups[G2AdjointPairingKind.TRAJECTORY_TRANSPOSE]),
            all(
                item.passed
                for item in pairing_groups[G2AdjointPairingKind.TERMINAL_ENSTROPHY_TRANSPOSE]
            ),
            all(item.passed for item in field_groups[G2AdjointFieldIdentityKind.UNIT_SHEAR_ADJOINT])
            and all(
                item.passed
                for item in self.evidence.exact_targets
                if item.kind is G2AdjointExactTargetKind.UNIT_SHEAR_ADJOINT
            ),
            all(
                item.passed
                for item in difference_groups[G2AdjointFiniteDifferenceKind.UNCONSTRAINED_OBJECTIVE]
            ),
            all(item.passed for item in self.evidence.retractions),
            all(item.passed for item in self.evidence.tangencies),
            all(item.passed for item in self.evidence.riesz_identities),
            all(
                item.passed for item in field_groups[G2AdjointFieldIdentityKind.TANGENT_PROJECTION]
            ),
            all(
                item.passed
                for kind in (
                    G2AdjointFiniteDifferenceKind.MANIFOLD_RAW_DIRECTION,
                    G2AdjointFiniteDifferenceKind.MANIFOLD_H1_DIRECTION,
                )
                for item in difference_groups[kind]
            ),
            all(item.passed for item in self.evidence.analytic_zero_controls)
            and all(item.passed for item in self.evidence.categorical_coefficients),
            all(
                item.nonvacuity_margin is not None and item.nonvacuity_margin > 0.0
                for item in objective_differences
            )
            and all(item.passed for item in self.evidence.projected_gradient_nonvacuities)
            and all_projected_directions_available,
            trajectory_digests,
            numerical_margins,
            archive_links,
        )
        expected_verdict = G2AdjointGateVerdict(
            source_locks=component_values[0],
            gate8a_fixture_replay=component_values[1],
            structural_invariants=component_values[2],
            gram_separation=component_values[3],
            nonlinear_transpose=component_values[4],
            nonlinear_scalar_finite_difference=component_values[5],
            one_step_transpose=component_values[6],
            trajectory_transpose=component_values[7],
            terminal_enstrophy_transpose=component_values[8],
            unit_shear_exact=component_values[9],
            unconstrained_finite_difference=component_values[10],
            retraction=component_values[11],
            tangency=component_values[12],
            h1_riesz=component_values[13],
            h1_projection=component_values[14],
            manifold_finite_difference=component_values[15],
            analytic_zero_controls=component_values[16],
            nonlinear_nonvacuity=component_values[17],
            trajectory_digests=component_values[18],
            numerical_gate_margins=component_values[19],
            archive_links_complete=component_values[20],
            passed=all(component_values),
        )
        if self.verdict != expected_verdict:
            raise ValueError("Gate 8B verdict drifted from the scientific evidence graph")
        expected_status = (
            G2AdjointRunStatus.PASSED if expected_verdict.passed else G2AdjointRunStatus.FAILED
        )
        if expected_status is G2AdjointRunStatus.PASSED and any(
            row.row_id.startswith("gate:") and row.value != "true" for row in gate_rows
        ):
            raise ValueError("Gate 8B passed report contains a failed mandatory gate row")
        if self.status is not expected_status or self.ledger.status is not expected_status:
            raise ValueError("Gate 8B status drifted from the aggregate verdict")
        verdict_rows = tuple(
            G2AdjointLedgerRow(
                row_id=f"verdict:{name}",
                value=_status_value(value),
                margin=None,
            )
            for name, value in expected_verdict
        )
        expected_rows = (
            *gate_rows,
            *verdict_rows,
            G2AdjointLedgerRow(
                row_id="report:status",
                value=expected_status.value,
                margin=None,
            ),
        )
        if self.ledger.rows != expected_rows:
            raise ValueError("Gate 8B ledger is not the exact scientific projection")
        wall_by_run = {
            item.schedule_run_id: item.wall_time for item in self.provenance.schedule_wall_times
        }
        terminal_by_run = {
            item.schedule_run_id: item for item in self.evidence.terminal_enstrophies
        }
        integration_by_run = {item.run_id: item for item in self.config.integrations}
        expected_run_rows = tuple(
            G2AdjointRunLedgerRow(
                run_id=run_id,
                rung="G2-Gate8B",
                initial_enstrophy=terminal_by_run[run_id].initial_enstrophy,
                final_time=integration_by_run[run_id].final_time,
                viscosity=integration_by_run[run_id].viscosity,
                grid_size=integration_by_run[run_id].grid_size,
                time_step=integration_by_run[run_id].time_step,
                dealias_convention=self.config.dealias_convention,
                optimizer="none",
                iterations=0,
                wall_time=wall_by_run[run_id],
                terminal_enstrophy=terminal_by_run[run_id].terminal_enstrophy,
                normalized_terminal_enstrophy=(
                    terminal_by_run[run_id].terminal_enstrophy
                    / terminal_by_run[run_id].initial_enstrophy ** 1.5
                ),
                status=expected_status,
            )
            for run_id in schedule_ids
        )
        if self.ledger.run_rows != expected_run_rows:
            raise ValueError("Gate 8B common run rows drifted from retained evidence")
        return self


class G2AdjointReport(_StrictFrozenModel):
    schema_version: Literal["g2-adjoint-manifold-report-v2"]
    status: G2AdjointRunStatus
    payload: G2AdjointPayload
    payload_sha256: Sha256Digest

    @model_validator(mode="after")
    def status_and_payload_digest_are_reconstructed(self) -> Self:
        expected_digest = sha256(self.payload.model_dump_json().encode("utf-8")).hexdigest()
        if self.payload_sha256 != expected_digest:
            raise ValueError("Gate 8B payload digest drifted")
        if self.status is not self.payload.status:
            raise ValueError("Gate 8B report status drifted from payload")
        return self
