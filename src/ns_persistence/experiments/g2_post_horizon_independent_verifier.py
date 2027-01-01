from __future__ import annotations

# NumPy must observe the frozen single-thread environment before import.
# ruff: noqa: I001

import argparse
from collections.abc import Callable, Sequence
import ctypes
import errno
from hashlib import sha256
import logging
from math import copysign, fsum, isfinite, pi, sqrt
import os
from pathlib import Path
import shutil
import subprocess
from sys import float_info
import sys
from time import monotonic
from typing import Annotated, Literal, Protocol, Self

from ns_persistence._numerical_bootstrap import (
    NUMERICAL_THREAD_ENVIRONMENT as NUMERICAL_THREAD_ENVIRONMENT,
)
from ns_persistence._numerical_bootstrap import (
    NUMERICAL_THREAD_VALUES_BEFORE_PACKAGE_NUMPY as NUMERICAL_THREAD_VALUES_BEFORE_PACKAGE_NUMPY,
)
from ns_persistence._numerical_bootstrap import (
    NUMPY_IMPORTED_BEFORE_PACKAGE as NUMPY_IMPORTED_BEFORE_PACKAGE,
)

import numpy as np
from pydantic import BaseModel, ConfigDict, Field, Strict, ValidationError, model_validator


type Scalar = Annotated[float, Strict(), Field(allow_inf_nan=False)]
type NonnegativeScalar = Annotated[float, Strict(), Field(ge=0.0, allow_inf_nan=False)]
type Fraction = Annotated[float, Strict(), Field(ge=0.0, le=1.0, allow_inf_nan=False)]
type Index = Annotated[int, Strict(), Field(ge=0)]
type PositiveIndex = Annotated[int, Strict(), Field(gt=0)]
type ModeIndex = Annotated[int, Strict()]
type GridSize = Annotated[int, Strict(), Field(ge=4)]
type Digest = Annotated[str, Strict(), Field(pattern=r"^[0-9a-f]{64}$")]
type Identifier = Annotated[str, Strict(), Field(pattern=r"^[a-z0-9][a-z0-9._-]*$")]
type NonblankText = Annotated[str, Strict(), Field(min_length=1)]
type AuthorizedSourcePath = Literal[
    "pyproject.toml",
    "uv.lock",
    "research/g2-post-horizon-independent-seal-amendment.md",
    "research/g2-post-horizon-frozen-config.json",
    "research/g2-post-horizon-peak-refinement-plan.md",
    "research/g2-post-horizon-python-design.md",
    "src/ns_persistence/experiments/g2_post_horizon_e2_seal.py",
    "src/ns_persistence/experiments/g2_post_horizon_independent_verifier.py",
    "src/ns_persistence/experiments/g2_post_horizon_peak_refinement.py",
    "tests/test_g2_post_horizon_e2_seal.py",
    "tests/test_g2_post_horizon_independent_verifier.py",
    "tests/test_g2_post_horizon_peak_refinement.py",
]
type FieldRole = Literal["initial_optimizer_field", "accepted_iteration_5_field"]
type TimeStepLabel = Literal["h0", "h1", "h2"]
type ObservableKind = Literal["smooth", "peak_time", "chi", "collocation"]
type ReconstructedStatus = Literal[
    "candidate_resolution_inconclusive",
    "candidate_scientific_failed",
    "candidate_scientific_passed",
]
type ComplexField = np.ndarray[tuple[int, int, int, int], np.dtype[np.complex128]]
type ComplexArray = np.ndarray[tuple[int, ...], np.dtype[np.complex128]]
type RealField = np.ndarray[tuple[int, ...], np.dtype[np.float64]]
type BinaryPayload = bytes
type EvidencePath = Path
type FourierMode = tuple[ModeIndex, ModeIndex, ModeIndex]
type ExitCode = Literal[0, 1]
type LedgerSeries = tuple[PrimaryLedgerRow, ...]
type RunArchiveMap = dict[tuple[Identifier, FieldRole], IndependentRunArchive]
type PublicationPhase = Literal[
    "preflight",
    "source",
    "input",
    "verification",
    "serialization",
    "filesystem",
    "publication",
]


PLAN_SHA256: Digest = "08c1f95bc7f3ddddc25896340d5e50f0cd149c301a3156744ee9df79d43e1056"
DESIGN_SHA256: Digest = "f5b97bd3d5ea7ef1c8d03f51abe467dc3296c3886a23c755587d9c61fd1914ad"
AMENDMENT_SHA256: Digest = "90e87f3901a97879883061fd8d27a05fcb2e3d9502bda46a10af6c5932ec57be"
FROZEN_CONFIG_SHA256: Digest = "d36f9dbbc0fde9d8bbd271e5588ed04484f35bc9d16d8c935f320917406e0068"
SOURCE_TRAJECTORY_DIAGNOSTIC_SHA256: Digest = (
    "2146dcf288e0d5a8e2e1becac8c88adf72414e7a821cfec64cbc78a321916f69"
)
SOURCE_RECONNAISSANCE_RESULT_SHA256: Digest = (
    "dbf43aaca713ef4a1a1896979717b80e5c3d6863887449ea60ad20f36f9be90b"
)
SOURCE_FIXED_FIELD_RESULT_SHA256: Digest = (
    "a39e02a804069bd54cdb73c6d9a0a0b7b1eedd749374c565153cdf2fce06c7db"
)
INITIAL_INTEGRATED_STATE_SHA256: Digest = (
    "4efdefcc7b5a98c9096b510b33bbefc83252a4488c6a1475d3a1ec76b3ccd83d"
)
FIFTH_INTEGRATED_STATE_SHA256: Digest = (
    "f7433b1283fd7c3ca9e4f1070d74a5e23faaf9631bbd2d51b11f2c1ea62156fa"
)
T_POST: Scalar = 0.12
VISCOSITY: Scalar = 0.01
COMMON_STEP: Scalar = 0.0005
COMMON_STATE_COUNT: PositiveIndex = 241
EVENT_START: Scalar = 0.015
EVENT_RIGHT_CEILING: Scalar = 0.105
DECAY_INTERVAL: Scalar = 0.015
DERIVATIVE_MARGIN_FACTOR: Scalar = 1.0e-8
HERMITE_FACTOR: Scalar = 4096.0
SCALAR_RELATIVE_TOLERANCE: Scalar = 1.0e-9
STATE_RELATIVE_TOLERANCE: Scalar = 1.0e-9
CFL_RELATIVE_TOLERANCE: Scalar = 1.0e-9
EVENT_ENSTROPHY_RELATIVE_TOLERANCE: Scalar = 1.0e-9
EVENT_TIME_ABSOLUTE_TOLERANCE: Scalar = 1.0e-8
STRUCTURE_TOLERANCE: Scalar = 1.0e-12
IDENTITY_TOLERANCE: Scalar = 1.0e-10
CHI_IDENTITY_TOLERANCE: Scalar = 1.0e-12
BALANCE_TOLERANCE: Scalar = 1.0e-3
SHARED_STATE_TOLERANCE: Scalar = 1.0e-3
TEMPORAL_ORDER_MINIMUM: Scalar = 3.5
SPATIAL_RELATIVE_CEILING: Scalar = 1.0e-3
TEMPORAL_RELATIVE_CEILING: Scalar = 2.5e-4
CHI_SPATIAL_CEILING: Scalar = 1.0e-3
CHI_TEMPORAL_CEILING: Scalar = 2.5e-4
DENOMINATOR_FLOOR: Scalar = 1.0e-30
LU_NUMERATOR: Scalar = 27.0
LU_DENOMINATOR_FACTOR: Scalar = 8.0
FIELD_ROLES: tuple[FieldRole, FieldRole] = (
    "initial_optimizer_field",
    "accepted_iteration_5_field",
)
CONFIGURATIONS: tuple[tuple[Identifier, GridSize, TimeStepLabel, Scalar], ...] = (
    ("n48-h0", 48, "h0", 0.00025),
    ("n48-h1", 48, "h1", 0.000125),
    ("n48-h2", 48, "h2", 0.0000625),
    ("n96-h0", 96, "h0", 0.00025),
    ("n96-h1", 96, "h1", 0.000125),
    ("n96-h2", 96, "h2", 0.0000625),
)
AUTHORIZED_SOURCE_PATHS: tuple[AuthorizedSourcePath, ...] = (
    "pyproject.toml",
    "research/g2-post-horizon-frozen-config.json",
    "research/g2-post-horizon-independent-seal-amendment.md",
    "research/g2-post-horizon-peak-refinement-plan.md",
    "research/g2-post-horizon-python-design.md",
    "src/ns_persistence/experiments/g2_post_horizon_independent_verifier.py",
    "src/ns_persistence/experiments/g2_post_horizon_peak_refinement.py",
    "src/ns_persistence/experiments/g2_post_horizon_e2_seal.py",
    "tests/test_g2_post_horizon_independent_verifier.py",
    "tests/test_g2_post_horizon_peak_refinement.py",
    "tests/test_g2_post_horizon_e2_seal.py",
    "uv.lock",
)
INDEPENDENT_ATTEMPT_NAME: Literal["attempt.json"] = "attempt.json"
INDEPENDENT_REPORT_NAME: Literal["independent-report.json"] = "independent-report.json"
INDEPENDENT_INDEX_NAME: Literal["artifact-index.json"] = "artifact-index.json"
INDEPENDENT_FAILURE_NAME: Literal["infrastructure-invalid.json"] = "infrastructure-invalid.json"
DISK_PREFLIGHT_MINIMUM_BYTES: PositiveIndex = 64 * 2**30
MEMORY_PREFLIGHT_MINIMUM_BYTES: PositiveIndex = 64 * 2**30
PROCESS_RSS_MAXIMUM_BYTES: PositiveIndex = 16 * 2**30

logger = logging.getLogger(__name__)


class IndependentVerificationError(ValueError):
    pass


class _StrictModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        validate_default=True,
        revalidate_instances="always",
    )


class PrimaryTailRecord(_StrictModel):
    grid_size: GridSize
    radial_tail_enstrophy_fraction: Fraction
    exterior_ball_enstrophy_fraction: Fraction
    buffer_enstrophy_fraction: Fraction
    buffer_palinstrophy_fraction: Fraction
    common_outer_enstrophy_fraction: Fraction | None
    common_outer_palinstrophy_fraction: Fraction | None
    peak_enstrophy_mode: FourierMode
    peak_palinstrophy_mode: FourierMode
    modal_interiority_passed: bool
    passed: bool


class PrimaryLedgerRow(_StrictModel):
    configuration_id: Identifier
    role: FieldRole
    step_index: Index
    physical_time: NonnegativeScalar
    retained_state_sha256: Digest | None
    kinetic_energy: NonnegativeScalar
    enstrophy: NonnegativeScalar
    helicity: Scalar
    palinstrophy: NonnegativeScalar
    signed_stretching: Scalar
    positive_stretching: NonnegativeScalar
    negative_stretching: NonnegativeScalar
    absolute_stretching: NonnegativeScalar
    strain_frobenius_maximum: NonnegativeScalar
    chi_magnitude: Scalar | None
    chi_cancellation: Scalar | None
    chi_stretch: Scalar | None
    kinetic_derivative_fourier: Scalar
    kinetic_derivative_direct: Scalar
    enstrophy_derivative_fourier: Scalar
    enstrophy_derivative_direct: Scalar
    kinetic_derivative_relative_error: NonnegativeScalar
    enstrophy_derivative_relative_error: NonnegativeScalar
    stretching_reconstruction_relative_error: NonnegativeScalar
    chi_product_relative_error: NonnegativeScalar | None
    projection_relative_error: NonnegativeScalar
    hermitian_relative_error: NonnegativeScalar
    divergence_relative_error: NonnegativeScalar
    zero_mean_maximum: NonnegativeScalar
    outside_dealias_mask_maximum: NonnegativeScalar
    rk_stage_cfl_values: (
        tuple[
            NonnegativeScalar,
            NonnegativeScalar,
            NonnegativeScalar,
            NonnegativeScalar,
        ]
        | None
    )
    terminal_cfl: NonnegativeScalar | None
    maximum_stage_cfl: NonnegativeScalar
    lu_doering_ratio: Scalar | None
    tail: PrimaryTailRecord
    structure_passed: bool
    pointwise_identities_passed: bool
    chi_reconstruction_passed: bool
    cfl_passed: bool
    lu_doering_passed: bool
    resolution_passed: bool


class IndependentDiagnostic(_StrictModel):
    kinetic_energy: NonnegativeScalar
    enstrophy: NonnegativeScalar
    helicity: Scalar
    palinstrophy: NonnegativeScalar
    signed_stretching: Scalar
    positive_stretching: NonnegativeScalar
    negative_stretching: NonnegativeScalar
    absolute_stretching: NonnegativeScalar
    strain_frobenius_maximum: NonnegativeScalar
    chi_magnitude: Scalar | None
    chi_cancellation: Scalar | None
    chi_stretch: Scalar | None
    kinetic_derivative_fourier: Scalar
    kinetic_derivative_direct: Scalar
    enstrophy_derivative_fourier: Scalar
    enstrophy_derivative_direct: Scalar
    projection_relative_error: NonnegativeScalar
    hermitian_relative_error: NonnegativeScalar
    divergence_relative_error: NonnegativeScalar
    zero_mean_maximum: NonnegativeScalar
    outside_dealias_mask_maximum: NonnegativeScalar
    endpoint_cfl: NonnegativeScalar
    lu_doering_ratio: Scalar | None
    tail: PrimaryTailRecord


class IndependentPeakPoint(_StrictModel):
    step_index: Index
    physical_time: NonnegativeScalar
    enstrophy: NonnegativeScalar
    stretching: Scalar
    palinstrophy: NonnegativeScalar

    @property
    def derivative(self) -> Scalar:
        return self.stretching - VISCOSITY * self.palinstrophy


class IndependentPeakEvent(_StrictModel):
    left_index: Index
    right_index: Index
    derivative_margin: NonnegativeScalar
    root: Scalar
    peak_time: NonnegativeScalar
    peak_enstrophy: NonnegativeScalar
    second_derivative: Scalar


class ReferenceReintegrationAudit(_StrictModel):
    role: FieldRole
    native_sample_count: PositiveIndex
    common_state_count: PositiveIndex
    maximum_scalar_relative_error: NonnegativeScalar
    maximum_state_relative_error: NonnegativeScalar
    maximum_cfl_relative_error: NonnegativeScalar
    passed: bool

    @model_validator(mode="after")
    def result_reconstructs(self) -> Self:
        expected = (
            self.native_sample_count == 1921
            and self.common_state_count == COMMON_STATE_COUNT
            and self.maximum_scalar_relative_error <= SCALAR_RELATIVE_TOLERANCE
            and self.maximum_state_relative_error <= STATE_RELATIVE_TOLERANCE
            and self.maximum_cfl_relative_error <= CFL_RELATIVE_TOLERANCE
        )
        if self.passed is not expected:
            raise ValueError("reference reintegration pass flag does not reconstruct")
        return self


class IndependentAggregateAudit(_StrictModel):
    event_evaluation_count: Literal[6]
    qualified_event_count: Index
    observable_count: Index
    decomposition_count: Index
    chi_summary_count: Index
    shared_state_count: Index
    archived_aggregate_sha256: Digest | None
    recomputed_aggregate_sha256: Digest | None
    reconstructed_status: ReconstructedStatus
    comparisons_passed: Literal[True]

    @model_validator(mode="after")
    def coverage_reconstructs(self) -> Self:
        has_aggregate = (
            self.archived_aggregate_sha256 is not None
            and self.recomputed_aggregate_sha256 is not None
        )
        aggregate_counts = (
            self.qualified_event_count == 6
            and self.observable_count in (38, 47)
            and self.decomposition_count == 24
            and self.chi_summary_count in (0, 6)
            and (self.observable_count == 47) is (self.chi_summary_count == 6)
            and self.shared_state_count == 2 * COMMON_STATE_COUNT
        )
        empty_counts = (
            self.qualified_event_count < 6
            and self.observable_count == 0
            and self.decomposition_count == 0
            and self.chi_summary_count == 0
            and self.shared_state_count == 0
            and self.archived_aggregate_sha256 is None
            and self.recomputed_aggregate_sha256 is None
        )
        if (has_aggregate and not aggregate_counts) or (not has_aggregate and not empty_counts):
            raise ValueError("independent aggregate coverage does not reconstruct")
        return self


class IndependentVerificationPayload(_StrictModel):
    schema_version: Literal["g2-post-horizon-independent-verification-v1"]
    plan_sha256: Digest
    design_sha256: Digest
    amendment_sha256: Digest
    frozen_config_sha256: Digest
    source_reconnaissance_result_sha256: Digest
    source_fixed_field_result_sha256: Digest
    source_trajectory_diagnostic_sha256: Digest
    initial_integrated_state_sha256: Digest
    fifth_integrated_state_sha256: Digest
    authorized_head_commit: Annotated[str, Strict(), Field(pattern=r"^[0-9a-f]{40}$")]
    source_authorization_before_sha256: Digest
    source_authorization_after_sha256: Digest
    input_checkpoint_tree_sha256: Digest
    input_campaign_report_sha256: Digest
    input_attempt_marker_sha256: Digest
    independent_attempt_marker_sha256: Digest
    verifier_source_sha256: Digest
    verifier_tests_sha256: Digest
    seal_source_sha256: Digest
    seal_tests_sha256: Digest
    audited_run_ids: tuple[Identifier, ...]
    reference_run_ids: tuple[
        Literal["g2-post-n96-h2-initial_optimizer_field"],
        Literal["g2-post-n96-h2-accepted_iteration_5_field"],
    ]
    audited_common_state_count: PositiveIndex
    all_simpson_prefixes_recomputed: Literal[True]
    aggregate_recomputed: Literal[True]
    reference_reintegrations: tuple[ReferenceReintegrationAudit, ReferenceReintegrationAudit]
    aggregate_audit: IndependentAggregateAudit
    reconstructed_status: ReconstructedStatus
    implementation_independent: Literal[True]
    scientific_ceiling: Literal["resolution_stable_spectral_evidence_for_two_fixed_ifrk4_families"]
    clay_door: Literal["none"]
    verification_passed: bool

    @model_validator(mode="after")
    def coverage_reconstructs(self) -> Self:
        expected_references = (
            tuple(item.role for item in self.reference_reintegrations) == FIELD_ROLES
        )
        expected_pass = (
            self.plan_sha256 == PLAN_SHA256
            and self.design_sha256 == DESIGN_SHA256
            and self.amendment_sha256 == AMENDMENT_SHA256
            and self.frozen_config_sha256 == FROZEN_CONFIG_SHA256
            and self.source_reconnaissance_result_sha256 == SOURCE_RECONNAISSANCE_RESULT_SHA256
            and self.source_fixed_field_result_sha256 == SOURCE_FIXED_FIELD_RESULT_SHA256
            and self.source_trajectory_diagnostic_sha256 == SOURCE_TRAJECTORY_DIAGNOSTIC_SHA256
            and self.initial_integrated_state_sha256 == INITIAL_INTEGRATED_STATE_SHA256
            and self.fifth_integrated_state_sha256 == FIFTH_INTEGRATED_STATE_SHA256
            and self.source_authorization_before_sha256 == self.source_authorization_after_sha256
            and self.audited_run_ids == expected_run_ids()
            and self.reference_run_ids == expected_reference_run_ids()
            and self.audited_common_state_count == 12 * COMMON_STATE_COUNT
            and expected_references
            and all(item.passed for item in self.reference_reintegrations)
            and self.aggregate_audit.reconstructed_status == self.reconstructed_status
        )
        if self.verification_passed is not expected_pass:
            raise ValueError("independent verification pass flag does not reconstruct")
        return self


class IndependentVerificationArtifact(_StrictModel):
    kind: Literal["independent_verification"]
    status: Literal["verified"]
    payload: IndependentVerificationPayload
    verification_digest: Digest

    @model_validator(mode="after")
    def digest_reconstructs(self) -> Self:
        expected = sha256(self.payload.model_dump_json().encode("utf-8")).hexdigest()
        if self.verification_digest != expected:
            raise ValueError("independent verification digest does not reconstruct")
        return self


def sign_verification_payload(
    payload: IndependentVerificationPayload,
) -> IndependentVerificationArtifact:
    digest = sha256(payload.model_dump_json().encode("utf-8")).hexdigest()
    return IndependentVerificationArtifact(
        kind="independent_verification",
        status="verified",
        payload=payload,
        verification_digest=digest,
    )


def expected_run_ids() -> tuple[Identifier, ...]:
    return tuple(
        f"g2-post-{configuration_id}-{role}"
        for configuration_id, _grid, _label, _time_step in CONFIGURATIONS
        for role in FIELD_ROLES
    )


def expected_reference_run_ids() -> tuple[
    Literal["g2-post-n96-h2-initial_optimizer_field"],
    Literal["g2-post-n96-h2-accepted_iteration_5_field"],
]:
    return (
        "g2-post-n96-h2-initial_optimizer_field",
        "g2-post-n96-h2-accepted_iteration_5_field",
    )


def require_all_twelve(run_ids: tuple[Identifier, ...]) -> None:
    if run_ids != expected_run_ids():
        raise IndependentVerificationError("independent twelve-run coverage changed")


class ReferenceRoleVerifier(Protocol):
    def __call__(self, role: FieldRole) -> ReferenceReintegrationAudit: ...


def reintegrate_both_reference_roles(
    verifier: ReferenceRoleVerifier,
) -> tuple[ReferenceReintegrationAudit, ReferenceReintegrationAudit]:
    first = verifier(FIELD_ROLES[0])
    second = verifier(FIELD_ROLES[1])
    audits = (first, second)
    if tuple(item.role for item in audits) != FIELD_ROLES or not all(
        item.passed for item in audits
    ):
        raise IndependentVerificationError("independent reference reintegration mismatch")
    return audits


def _relative_error(left: Scalar, right: Scalar) -> NonnegativeScalar:
    return abs(left - right) / max(abs(left), abs(right), DENOMINATOR_FLOOR)


def _optional_relative_error(left: Scalar | None, right: Scalar | None) -> NonnegativeScalar:
    if left is None or right is None:
        if left is right:
            return 0.0
        return float("inf")
    return _relative_error(left, right)


def _configuration(configuration_id: Identifier) -> tuple[GridSize, Scalar, PositiveIndex, Index]:
    for candidate, grid_size, _label, time_step in CONFIGURATIONS:
        if candidate == configuration_id:
            return grid_size, time_step, round(T_POST / time_step), round(COMMON_STEP / time_step)
    raise IndependentVerificationError("unknown independent-verifier configuration")


def _tail_passes(tail: PrimaryTailRecord) -> bool:
    maximum_mode = (tail.grid_size - 1) // 3
    interior = (
        sum(component**2 for component in tail.peak_enstrophy_mode) < maximum_mode**2
        and sum(component**2 for component in tail.peak_palinstrophy_mode) < maximum_mode**2
    )
    common_shape = (
        tail.common_outer_enstrophy_fraction is None
        and tail.common_outer_palinstrophy_fraction is None
        if tail.grid_size == 48
        else tail.common_outer_enstrophy_fraction is not None
        and tail.common_outer_palinstrophy_fraction is not None
    )
    own_tail = tail.buffer_enstrophy_fraction <= (
        1.0e-4 if tail.grid_size == 48 else 1.0e-8
    ) and tail.buffer_palinstrophy_fraction <= (1.0e-3 if tail.grid_size == 48 else 1.0e-7)
    common_tail = tail.grid_size == 48 or (
        tail.common_outer_enstrophy_fraction is not None
        and tail.common_outer_enstrophy_fraction <= 1.0e-4
        and tail.common_outer_palinstrophy_fraction is not None
        and tail.common_outer_palinstrophy_fraction <= 1.0e-3
    )
    return bool(
        tail.exterior_ball_enstrophy_fraction <= tail.radial_tail_enstrophy_fraction
        and tail.modal_interiority_passed is interior
        and interior
        and common_shape
        and own_tail
        and common_tail
    )


def _expected_chi(row: PrimaryLedgerRow) -> tuple[Scalar | None, Scalar | None, Scalar | None]:
    denominator = 2.0 * row.enstrophy * row.strain_frobenius_maximum
    magnitude = row.absolute_stretching / denominator if denominator > 0.0 else None
    cancellation = (
        row.signed_stretching / row.absolute_stretching if row.absolute_stretching > 0.0 else None
    )
    stretch = row.signed_stretching / denominator if denominator > 0.0 else None
    return magnitude, cancellation, stretch


def audit_ledger_primitive(row: PrimaryLedgerRow) -> None:
    grid_size, time_step, _steps, stride = _configuration(row.configuration_id)
    expected_chi = _expected_chi(row)
    chi_names = ("chi_magnitude", "chi_cancellation", "chi_stretch")
    for name, actual, expected in zip(
        chi_names,
        (row.chi_magnitude, row.chi_cancellation, row.chi_stretch),
        expected_chi,
        strict=True,
    ):
        if _optional_relative_error(actual, expected) > CHI_IDENTITY_TOLERANCE:
            raise IndependentVerificationError(f"ledger {name} does not reconstruct")
    kinetic_direct = -2.0 * VISCOSITY * row.enstrophy
    enstrophy_direct = row.signed_stretching - VISCOSITY * row.palinstrophy
    absolute_error = _relative_error(
        row.absolute_stretching,
        row.positive_stretching + row.negative_stretching,
    )
    signed_error = _relative_error(
        row.signed_stretching,
        row.positive_stretching - row.negative_stretching,
    )
    magnitude, cancellation, stretch = expected_chi
    product_error = (
        _relative_error(stretch, magnitude * cancellation)
        if magnitude is not None and cancellation is not None and stretch is not None
        else None
    )
    kinetic_error = abs(row.kinetic_derivative_fourier - kinetic_direct) / max(
        abs(row.kinetic_derivative_fourier),
        abs(kinetic_direct),
        1.0e-14 * row.kinetic_energy / T_POST,
    )
    enstrophy_error = abs(row.enstrophy_derivative_fourier - enstrophy_direct) / max(
        abs(row.enstrophy_derivative_fourier),
        abs(row.signed_stretching),
        VISCOSITY * row.palinstrophy,
        1.0e-14 * row.enstrophy / T_POST,
    )
    retained = row.step_index % stride == 0
    structure = (
        row.zero_mean_maximum == 0.0
        and row.outside_dealias_mask_maximum == 0.0
        and row.projection_relative_error <= STRUCTURE_TOLERANCE
        and row.hermitian_relative_error <= STRUCTURE_TOLERANCE
        and row.divergence_relative_error <= STRUCTURE_TOLERANCE
    )
    identities = (
        row.kinetic_derivative_direct == kinetic_direct
        and row.enstrophy_derivative_direct == enstrophy_direct
        and kinetic_error <= IDENTITY_TOLERANCE
        and enstrophy_error <= IDENTITY_TOLERANCE
    )
    chi_passed = max(absolute_error, signed_error) <= CHI_IDENTITY_TOLERANCE and (
        product_error is None or product_error <= CHI_IDENTITY_TOLERANCE
    )
    cfl_passed = row.maximum_stage_cfl <= 0.4
    lu_passed = row.lu_doering_ratio is not None and row.lu_doering_ratio <= 1.0
    tail_passed = row.tail.grid_size == grid_size and _tail_passes(row.tail)
    cfl_shape = (
        row.rk_stage_cfl_values is None
        and row.terminal_cfl is None
        and row.maximum_stage_cfl == 0.0
        if row.step_index == 0
        else row.rk_stage_cfl_values is not None
        and row.terminal_cfl is not None
        and row.maximum_stage_cfl == max(*row.rk_stage_cfl_values, row.terminal_cfl)
    )
    resolution = (
        structure and identities and chi_passed and cfl_passed and lu_passed and tail_passed
    )
    exact_checks = (
        row.physical_time == row.step_index * time_step,
        cfl_shape,
        (row.retained_state_sha256 is not None) is retained,
        row.kinetic_derivative_relative_error == kinetic_error,
        row.enstrophy_derivative_relative_error == enstrophy_error,
        row.stretching_reconstruction_relative_error == max(absolute_error, signed_error),
        row.chi_product_relative_error == product_error,
        row.structure_passed is structure,
        row.pointwise_identities_passed is identities,
        row.chi_reconstruction_passed is chi_passed,
        row.cfl_passed is cfl_passed,
        row.lu_doering_passed is lu_passed,
        row.tail.passed is tail_passed,
        row.resolution_passed is resolution,
    )
    if not all(exact_checks):
        raise IndependentVerificationError("ledger primitive or pass flag does not reconstruct")


def synthetic_ledger_row() -> PrimaryLedgerRow:
    enstrophy = 2.0
    palinstrophy = 5.0
    signed = 1.0
    positive = 2.5
    negative = 1.5
    absolute = 4.0
    strain_maximum = 3.0
    kinetic_direct = -2.0 * VISCOSITY * enstrophy
    enstrophy_direct = signed - VISCOSITY * palinstrophy
    lu_denominator = LU_NUMERATOR / (LU_DENOMINATOR_FACTOR * pi**4 * VISCOSITY**3) * enstrophy**3
    tail = PrimaryTailRecord(
        grid_size=96,
        radial_tail_enstrophy_fraction=0.0,
        exterior_ball_enstrophy_fraction=0.0,
        buffer_enstrophy_fraction=0.0,
        buffer_palinstrophy_fraction=0.0,
        common_outer_enstrophy_fraction=0.0,
        common_outer_palinstrophy_fraction=0.0,
        peak_enstrophy_mode=(1, 0, 0),
        peak_palinstrophy_mode=(1, 0, 0),
        modal_interiority_passed=True,
        passed=True,
    )
    return PrimaryLedgerRow(
        configuration_id="n96-h2",
        role="accepted_iteration_5_field",
        step_index=0,
        physical_time=0.0,
        retained_state_sha256="0" * 64,
        kinetic_energy=1.0,
        enstrophy=enstrophy,
        helicity=0.0,
        palinstrophy=palinstrophy,
        signed_stretching=signed,
        positive_stretching=positive,
        negative_stretching=negative,
        absolute_stretching=absolute,
        strain_frobenius_maximum=strain_maximum,
        chi_magnitude=absolute / (2.0 * enstrophy * strain_maximum),
        chi_cancellation=signed / absolute,
        chi_stretch=signed / (2.0 * enstrophy * strain_maximum),
        kinetic_derivative_fourier=kinetic_direct,
        kinetic_derivative_direct=kinetic_direct,
        enstrophy_derivative_fourier=enstrophy_direct,
        enstrophy_derivative_direct=enstrophy_direct,
        kinetic_derivative_relative_error=0.0,
        enstrophy_derivative_relative_error=0.0,
        stretching_reconstruction_relative_error=0.0,
        chi_product_relative_error=0.0,
        projection_relative_error=0.0,
        hermitian_relative_error=0.0,
        divergence_relative_error=0.0,
        zero_mean_maximum=0.0,
        outside_dealias_mask_maximum=0.0,
        rk_stage_cfl_values=None,
        terminal_cfl=None,
        maximum_stage_cfl=0.0,
        lu_doering_ratio=enstrophy_direct / lu_denominator,
        tail=tail,
        structure_passed=True,
        pointwise_identities_passed=True,
        chi_reconstruction_passed=True,
        cfl_passed=True,
        lu_doering_passed=True,
        resolution_passed=True,
    )


class IndependentFourierOperators:
    grid_size: GridSize
    viscosity: Scalar
    time_step: Scalar
    mode_axis: np.ndarray[tuple[int], np.dtype[np.int64]]
    mode_numbers: RealField
    wave_numbers: RealField
    wave_number_squared: RealField
    strict_mask: np.ndarray[tuple[int, int, int], np.dtype[np.bool_]]
    half_heat: RealField
    full_heat: RealField

    def __init__(self, grid_size: GridSize, viscosity: Scalar, time_step: Scalar) -> None:
        self.grid_size = grid_size
        self.viscosity = viscosity
        self.time_step = time_step
        self.mode_axis = np.fft.fftfreq(grid_size, d=1.0 / grid_size).astype(np.int64)
        mode_components = np.meshgrid(self.mode_axis, self.mode_axis, self.mode_axis, indexing="ij")
        self.mode_numbers = np.stack(mode_components).astype(np.float64)
        self.wave_numbers = 2.0 * pi * self.mode_numbers
        self.wave_number_squared = np.sum(self.wave_numbers**2, axis=0)
        self.strict_mask = np.all(np.abs(self.mode_numbers) < grid_size / 3.0, axis=0)
        heat_exponent = viscosity * self.wave_number_squared * time_step
        self.half_heat = np.exp(-0.5 * heat_exponent)
        self.full_heat = np.exp(-heat_exponent)

    def _require_state(self, state: ComplexField) -> None:
        if state.shape != (3, self.grid_size, self.grid_size, self.grid_size):
            raise IndependentVerificationError("independent Fourier state shape changed")
        if not bool(np.all(np.isfinite(state.real)) and np.all(np.isfinite(state.imag))):
            raise IndependentVerificationError("independent Fourier state is nonfinite")

    def forward(self, physical: RealField) -> ComplexField:
        transformed = np.fft.fftn(physical, axes=(-3, -2, -1)) / self.grid_size**3
        return np.asarray(transformed, dtype=np.complex128)

    def inverse(self, fourier: ComplexField) -> RealField:
        transformed = np.fft.ifftn(fourier, axes=(-3, -2, -1)) * self.grid_size**3
        scale = max(1.0, float(np.max(np.abs(transformed.real))))
        if float(np.max(np.abs(transformed.imag))) > 1.0e-12 * scale:
            raise IndependentVerificationError("independent inverse FFT lost Hermitian symmetry")
        return np.asarray(transformed.real, dtype=np.float64)

    def project(self, state: ComplexField) -> ComplexField:
        self._require_state(state)
        masked = np.asarray(state * self.strict_mask, dtype=np.complex128)
        wave_dot = np.sum(self.wave_numbers * masked, axis=0)
        safe_squared = self.wave_number_squared.copy()
        safe_squared[0, 0, 0] = 1.0
        projected = masked - self.wave_numbers * (wave_dot / safe_squared)
        projected[:, 0, 0, 0] = 0.0
        return np.asarray(projected * self.strict_mask, dtype=np.complex128)

    def curl(self, state: ComplexField) -> ComplexField:
        wave = self.wave_numbers
        return np.asarray(
            np.stack(
                (
                    1j * (wave[1] * state[2] - wave[2] * state[1]),
                    1j * (wave[2] * state[0] - wave[0] * state[2]),
                    1j * (wave[0] * state[1] - wave[1] * state[0]),
                )
            ),
            dtype=np.complex128,
        )

    def nonlinear(self, state: ComplexField) -> ComplexField:
        projected = self.project(state)
        velocity = self.inverse(projected)
        gradient = np.stack(
            tuple(
                self.inverse(
                    np.asarray(
                        1j * self.wave_numbers[derivative_axis] * projected,
                        dtype=np.complex128,
                    )
                )
                for derivative_axis in range(3)
            ),
            axis=1,
        )
        advective = np.einsum("j...,ij...->i...", velocity, gradient)
        return -self.project(self.forward(advective))

    def rhs(self, state: ComplexField) -> ComplexField:
        projected = self.project(state)
        return np.asarray(
            self.nonlinear(projected) - self.viscosity * self.wave_number_squared * projected,
            dtype=np.complex128,
        )

    def ifrk4_step(self, state: ComplexField) -> tuple[ComplexField, tuple[ComplexField, ...]]:
        initial = self.project(state)
        nonlinear_1 = self.nonlinear(initial)
        stage_2 = self.project(self.half_heat * (initial + 0.5 * self.time_step * nonlinear_1))
        nonlinear_2 = self.nonlinear(stage_2)
        stage_3 = self.project(self.half_heat * initial + 0.5 * self.time_step * nonlinear_2)
        nonlinear_3 = self.nonlinear(stage_3)
        stage_4 = self.project(
            self.full_heat * initial + self.time_step * self.half_heat * nonlinear_3
        )
        nonlinear_4 = self.nonlinear(stage_4)
        updated = self.full_heat * initial + self.time_step / 6.0 * (
            self.full_heat * nonlinear_1
            + 2.0 * self.half_heat * nonlinear_2
            + 2.0 * self.half_heat * nonlinear_3
            + nonlinear_4
        )
        terminal = self.project(np.asarray(updated, dtype=np.complex128))
        return terminal, (initial, stage_2, stage_3, stage_4)

    def cfl(self, state: ComplexField) -> NonnegativeScalar:
        velocity = self.inverse(self.project(state))
        return float(np.max(np.sqrt(np.sum(velocity**2, axis=0))) * self.time_step * self.grid_size)

    def diagnostic(self, state: ComplexField) -> IndependentDiagnostic:
        projected = self.project(state)
        vorticity_hat = self.curl(projected)
        rhs = self.rhs(projected)
        vorticity_rhs = self.curl(rhs)
        vorticity = self.inverse(vorticity_hat)
        gradient = np.stack(
            tuple(
                self.inverse(
                    np.asarray(
                        1j * self.wave_numbers[axis] * projected,
                        dtype=np.complex128,
                    )
                )
                for axis in range(3)
            ),
            axis=1,
        )
        strain = 0.5 * (gradient + np.swapaxes(gradient, 0, 1))
        stretching_density = np.einsum("i...,j...,ij...->...", vorticity, vorticity, strain)
        positive = float(np.mean(np.maximum(stretching_density, 0.0)))
        negative = float(np.mean(np.maximum(-stretching_density, 0.0)))
        absolute = positive + negative
        signed = float(np.mean(stretching_density))
        strain_maximum = float(np.max(np.sqrt(np.sum(strain**2, axis=(0, 1)))))
        kinetic = 0.5 * float(np.real(np.vdot(projected, projected)))
        enstrophy = 0.5 * float(np.real(np.vdot(vorticity_hat, vorticity_hat)))
        helicity = float(np.real(np.vdot(projected, vorticity_hat)))
        spectral_density = np.sum(np.abs(vorticity_hat) ** 2, axis=0)
        palinstrophy = float(np.sum(self.wave_number_squared * spectral_density))
        kinetic_fourier = float(np.real(np.vdot(projected, rhs)))
        kinetic_direct = -2.0 * self.viscosity * enstrophy
        enstrophy_fourier = float(np.real(np.vdot(vorticity_hat, vorticity_rhs)))
        enstrophy_direct = signed - self.viscosity * palinstrophy
        denominator = 2.0 * enstrophy * strain_maximum
        chi_magnitude = absolute / denominator if denominator > 0.0 else None
        chi_cancellation = signed / absolute if absolute > 0.0 else None
        chi_stretch = signed / denominator if denominator > 0.0 else None
        projection_error = float(np.linalg.norm(projected - state)) / max(
            float(np.linalg.norm(state)), DENOMINATOR_FLOOR
        )
        negative_indices = (-np.arange(self.grid_size)) % self.grid_size
        partner = np.conj(
            state[:, negative_indices][:, :, negative_indices][:, :, :, negative_indices]
        )
        hermitian_error = float(np.linalg.norm(state - partner)) / max(
            float(np.linalg.norm(state)), DENOMINATOR_FLOOR
        )
        divergence = np.sum(self.wave_numbers * state, axis=0)
        weighted = np.sqrt(self.wave_number_squared) * state
        divergence_error = float(np.linalg.norm(divergence)) / max(
            float(np.linalg.norm(weighted)), DENOMINATOR_FLOOR
        )
        lu_denominator = (
            LU_NUMERATOR / (LU_DENOMINATOR_FACTOR * pi**4 * self.viscosity**3) * enstrophy**3
        )
        lu_ratio = enstrophy_fourier / lu_denominator if lu_denominator > 0.0 else None
        return IndependentDiagnostic(
            kinetic_energy=kinetic,
            enstrophy=enstrophy,
            helicity=helicity,
            palinstrophy=palinstrophy,
            signed_stretching=signed,
            positive_stretching=positive,
            negative_stretching=negative,
            absolute_stretching=absolute,
            strain_frobenius_maximum=strain_maximum,
            chi_magnitude=chi_magnitude,
            chi_cancellation=chi_cancellation,
            chi_stretch=chi_stretch,
            kinetic_derivative_fourier=kinetic_fourier,
            kinetic_derivative_direct=kinetic_direct,
            enstrophy_derivative_fourier=enstrophy_fourier,
            enstrophy_derivative_direct=enstrophy_direct,
            projection_relative_error=projection_error,
            hermitian_relative_error=hermitian_error,
            divergence_relative_error=divergence_error,
            zero_mean_maximum=float(np.max(np.abs(state[:, 0, 0, 0]))),
            outside_dealias_mask_maximum=float(
                np.max(np.abs(state[:, ~self.strict_mask]), initial=0.0)
            ),
            endpoint_cfl=self.cfl(state),
            lu_doering_ratio=lu_ratio,
            tail=self.tail(state),
        )

    def tail(self, state: ComplexField) -> PrimaryTailRecord:
        projected = self.project(state)
        vorticity = self.curl(projected)
        enstrophy_density = 0.5 * np.sum(np.abs(vorticity) ** 2, axis=0)
        palinstrophy_density = self.wave_number_squared * np.sum(np.abs(vorticity) ** 2, axis=0)
        enstrophy_total = float(np.sum(enstrophy_density))
        palinstrophy_total = float(np.sum(palinstrophy_density))
        if enstrophy_total <= 0.0 or palinstrophy_total <= 0.0:
            raise IndependentVerificationError("independent modal total is not positive")
        maximum_mode = (self.grid_size - 1) // 3
        radius_squared = np.sum(self.mode_numbers**2, axis=0)
        maximum_axis = np.max(np.abs(self.mode_numbers), axis=0)
        radial_mask = 25.0 * radius_squared >= 16.0 * maximum_mode**2
        exterior_mask = radius_squared > maximum_mode**2
        buffer_mask = maximum_axis >= (12 if self.grid_size == 48 else 25)
        common_mask = maximum_axis > 15
        radial = float(np.sum(enstrophy_density[radial_mask]) / enstrophy_total)
        exterior = float(np.sum(enstrophy_density[exterior_mask]) / enstrophy_total)
        buffer_e = float(np.sum(enstrophy_density[buffer_mask]) / enstrophy_total)
        buffer_p = float(np.sum(palinstrophy_density[buffer_mask]) / palinstrophy_total)
        common_e = (
            float(np.sum(enstrophy_density[common_mask]) / enstrophy_total)
            if self.grid_size == 96
            else None
        )
        common_p = (
            float(np.sum(palinstrophy_density[common_mask]) / palinstrophy_total)
            if self.grid_size == 96
            else None
        )
        peak_e = _peak_mode(self.mode_numbers, enstrophy_density)
        peak_p = _peak_mode(self.mode_numbers, palinstrophy_density)
        interior = (
            sum(component**2 for component in peak_e) < maximum_mode**2
            and sum(component**2 for component in peak_p) < maximum_mode**2
        )
        record = PrimaryTailRecord(
            grid_size=self.grid_size,
            radial_tail_enstrophy_fraction=radial,
            exterior_ball_enstrophy_fraction=exterior,
            buffer_enstrophy_fraction=buffer_e,
            buffer_palinstrophy_fraction=buffer_p,
            common_outer_enstrophy_fraction=common_e,
            common_outer_palinstrophy_fraction=common_p,
            peak_enstrophy_mode=peak_e,
            peak_palinstrophy_mode=peak_p,
            modal_interiority_passed=interior,
            passed=False,
        )
        return record.model_copy(update={"passed": _tail_passes(record)})


def _peak_mode(mode_numbers: RealField, density: RealField) -> FourierMode:
    maximum = float(np.max(density))
    candidates: list[tuple[FourierMode, ModeIndex]] = []
    for raw_index in np.argwhere(density == maximum):
        index = tuple(int(component) for component in raw_index)
        mode = (
            int(mode_numbers[0][index]),
            int(mode_numbers[1][index]),
            int(mode_numbers[2][index]),
        )
        candidates.append((mode, sum(component**2 for component in mode)))
    return min(candidates, key=lambda candidate: (-candidate[1], candidate[0]))[0]


def composite_simpson_prefixes(values: Sequence[Scalar], time_step: Scalar) -> tuple[Scalar, ...]:
    if len(values) < 3:
        return ()
    prefixes: list[Scalar] = []
    running = 0.0
    for right in range(2, len(values), 2):
        running = fsum(
            (
                running,
                time_step / 3.0 * (values[right - 2] + 4.0 * values[right - 1] + values[right]),
            )
        )
        prefixes.append(running)
    return tuple(prefixes)


def temporal_order_or_floor(values: tuple[Scalar, Scalar, Scalar], floor: Scalar) -> bool:
    difference_01 = abs(values[0] - values[1])
    difference_12 = abs(values[1] - values[2])
    return bool(
        (difference_01 <= floor and difference_12 <= floor)
        or (difference_01 > floor and difference_12 <= difference_01 / 2.0**TEMPORAL_ORDER_MINIMUM)
    )


def solve_hermite_event(
    points: Sequence[IndependentPeakPoint],
    time_step: Scalar,
) -> IndependentPeakEvent:
    if tuple(point.step_index for point in points) != tuple(range(len(points))):
        raise IndependentVerificationError("independent peak series is not a full ordered prefix")
    derivatives = tuple(point.derivative for point in points)
    first = next(
        (
            index
            for index in range(len(points) - 1)
            if points[index].physical_time >= EVENT_START
            and derivatives[index] > 0.0
            and derivatives[index + 1] <= 0.0
        ),
        None,
    )
    if first is None or first == 0 or first + 2 >= len(points):
        raise IndependentVerificationError("independent first derivative bracket is unavailable")
    scale = max(
        max(abs(point.stretching) for point in points),
        max(VISCOSITY * point.palinstrophy for point in points),
        max(point.enstrophy / T_POST for point in points),
    )
    margin = DERIVATIVE_MARGIN_FACTOR * scale
    if not all(
        (
            derivatives[first - 1] >= margin,
            derivatives[first] >= margin,
            derivatives[first + 1] <= -margin,
            derivatives[first + 2] <= -margin,
        )
    ):
        raise IndependentVerificationError("independent first derivative bracket fails persistence")
    left = points[first]
    right = points[first + 1]
    if right.physical_time > EVENT_RIGHT_CEILING:
        raise IndependentVerificationError("independent event leaves no decay window")
    a = fsum(
        (
            2.0 * left.enstrophy,
            -2.0 * right.enstrophy,
            time_step * left.derivative,
            time_step * right.derivative,
        )
    )
    b = fsum(
        (
            -3.0 * left.enstrophy,
            3.0 * right.enstrophy,
            -2.0 * time_step * left.derivative,
            -time_step * right.derivative,
        )
    )
    c = time_step * left.derivative
    coefficient_a = 3.0 * a
    coefficient_b = 2.0 * b
    coefficient_c = c
    tolerance = (
        HERMITE_FACTOR
        * float_info.epsilon
        * max(abs(coefficient_a), abs(coefficient_b), abs(coefficient_c), time_step * margin)
    )
    roots: tuple[Scalar, ...]
    if abs(coefficient_a) <= tolerance:
        if abs(coefficient_b) <= tolerance:
            raise IndependentVerificationError("independent Hermite derivative is degenerate")
        roots = (-coefficient_c / coefficient_b,)
    else:
        discriminant = coefficient_b**2 - 4.0 * coefficient_a * coefficient_c
        discriminant_tolerance = (
            HERMITE_FACTOR
            * float_info.epsilon
            * max(
                coefficient_b**2,
                abs(4.0 * coefficient_a * coefficient_c),
                (time_step * margin) ** 2,
            )
        )
        if not isfinite(discriminant) or discriminant <= discriminant_tolerance:
            raise IndependentVerificationError("independent Hermite discriminant is ambiguous")
        q_value = -(coefficient_b + copysign(sqrt(discriminant), coefficient_b)) / 2.0
        if not isfinite(q_value) or abs(q_value) <= tolerance / 2.0:
            raise IndependentVerificationError("independent stable Hermite quotient is ambiguous")
        roots = (q_value / coefficient_a, coefficient_c / q_value)
    root_tolerance = HERMITE_FACTOR * float_info.epsilon
    if len(roots) == 2 and abs(roots[0] - roots[1]) <= root_tolerance:
        raise IndependentVerificationError("independent Hermite roots are tied")
    if any(
        not isfinite(root) or abs(root) <= root_tolerance or abs(root - 1.0) <= root_tolerance
        for root in roots
    ):
        raise IndependentVerificationError("independent Hermite root is nonfinite or marginal")
    interior = tuple(root for root in roots if root_tolerance < root < 1.0 - root_tolerance)
    if len(interior) != 1:
        raise IndependentVerificationError("independent Hermite interior root is not unique")
    root = interior[0]
    second = 2.0 * coefficient_a * root + coefficient_b
    curvature_margin = (
        HERMITE_FACTOR
        * float_info.epsilon
        * max(abs(2.0 * coefficient_a * root), abs(coefficient_b), time_step * margin)
    )
    if second >= -curvature_margin:
        raise IndependentVerificationError("independent Hermite event is not a strict maximum")
    peak = ((a * root + b) * root + c) * root + left.enstrophy
    peak_margin = (
        HERMITE_FACTOR * float_info.epsilon * max(1.0, abs(peak), left.enstrophy, right.enstrophy)
    )
    if not isfinite(peak) or peak - max(left.enstrophy, right.enstrophy) <= peak_margin:
        raise IndependentVerificationError("independent Hermite event lacks endpoint dominance")
    return IndependentPeakEvent(
        left_index=left.step_index,
        right_index=right.step_index,
        derivative_margin=margin,
        root=root,
        peak_time=left.physical_time + time_step * root,
        peak_enstrophy=peak,
        second_derivative=second,
    )


class PrimaryConfiguration(_StrictModel):
    configuration_id: Identifier
    grid_size: GridSize
    timestep_label: TimeStepLabel
    time_step: Scalar
    step_count: PositiveIndex
    common_state_stride: PositiveIndex
    maximum_complete_ball_mode: PositiveIndex


class PrimaryProtocol(_StrictModel):
    schema_version: Literal["g2-post-horizon-peak-refinement-v1"]
    plan_sha256: Digest
    run_count: Literal[12]
    roles: tuple[
        Literal["initial_optimizer_field"],
        Literal["accepted_iteration_5_field"],
    ]
    configurations: tuple[
        PrimaryConfiguration,
        PrimaryConfiguration,
        PrimaryConfiguration,
        PrimaryConfiguration,
        PrimaryConfiguration,
        PrimaryConfiguration,
    ]


class PrimaryAuthorizedSourceFile(_StrictModel):
    path: AuthorizedSourcePath
    sha256: Digest


class PrimarySourceAuthorization(_StrictModel):
    head_commit: Annotated[str, Strict(), Field(pattern=r"^[0-9a-f]{40}$")]
    git_status_porcelain: Literal[""]
    files: tuple[PrimaryAuthorizedSourceFile, ...]

    @model_validator(mode="after")
    def source_set_is_exact(self) -> Self:
        if tuple(item.path for item in self.files) != AUTHORIZED_SOURCE_PATHS:
            raise ValueError("primary source authorization set changed")
        return self


class IndependentResourcePreflight(_StrictModel):
    available_disk_bytes: Index
    available_memory_bytes: Index
    prespawn_process_rss_bytes: Index
    requested_workers: Literal[1]
    effective_workers: Literal[0, 1]
    process_id: PositiveIndex
    measured_monotonic: NonnegativeScalar
    passed: bool

    @model_validator(mode="after")
    def result_reconstructs(self) -> Self:
        expected = (
            self.available_disk_bytes >= DISK_PREFLIGHT_MINIMUM_BYTES
            and self.available_memory_bytes >= MEMORY_PREFLIGHT_MINIMUM_BYTES
            and self.prespawn_process_rss_bytes <= PROCESS_RSS_MAXIMUM_BYTES
            and self.effective_workers == 1
        )
        if self.passed is not expected:
            raise ValueError("independent resource preflight does not reconstruct")
        return self


class IndependentAttemptMarker(_StrictModel):
    kind: Literal["independent_attempt"]
    schema_version: Literal["g2-post-horizon-independent-attempt-v1"]
    plan_sha256: Digest
    design_sha256: Digest
    amendment_sha256: Digest
    frozen_config_sha256: Digest
    source_reconnaissance_result_sha256: Digest
    source_fixed_field_result_sha256: Digest
    source_trajectory_diagnostic_sha256: Digest
    initial_integrated_state_sha256: Digest
    fifth_integrated_state_sha256: Digest
    input_checkpoint_tree_sha256: Digest
    input_campaign_report_sha256: Digest
    input_attempt_marker_sha256: Digest
    authorized_head_commit: Annotated[str, Strict(), Field(pattern=r"^[0-9a-f]{40}$")]
    source_authorization_before: PrimarySourceAuthorization
    verifier_source_sha256: Digest
    verifier_tests_sha256: Digest
    seal_source_sha256: Digest
    seal_tests_sha256: Digest
    numerical_thread_environment: tuple[tuple[NonblankText, Literal["1"]], ...]
    command: tuple[NonblankText, ...]
    resource_preflight: IndependentResourcePreflight
    started_monotonic: NonnegativeScalar

    @model_validator(mode="after")
    def authority_reconstructs(self) -> Self:
        source_rows = {item.path: item.sha256 for item in self.source_authorization_before.files}
        expected_environment = tuple((name, "1") for name in NUMERICAL_THREAD_ENVIRONMENT)
        if (
            self.plan_sha256 != PLAN_SHA256
            or self.design_sha256 != DESIGN_SHA256
            or self.amendment_sha256 != AMENDMENT_SHA256
            or self.frozen_config_sha256 != FROZEN_CONFIG_SHA256
            or self.source_reconnaissance_result_sha256 != SOURCE_RECONNAISSANCE_RESULT_SHA256
            or self.source_fixed_field_result_sha256 != SOURCE_FIXED_FIELD_RESULT_SHA256
            or self.source_trajectory_diagnostic_sha256 != SOURCE_TRAJECTORY_DIAGNOSTIC_SHA256
            or self.initial_integrated_state_sha256 != INITIAL_INTEGRATED_STATE_SHA256
            or self.fifth_integrated_state_sha256 != FIFTH_INTEGRATED_STATE_SHA256
            or self.authorized_head_commit != self.source_authorization_before.head_commit
            or tuple(item.path for item in self.source_authorization_before.files)
            != AUTHORIZED_SOURCE_PATHS
            or source_rows["src/ns_persistence/experiments/g2_post_horizon_independent_verifier.py"]
            != self.verifier_source_sha256
            or source_rows["tests/test_g2_post_horizon_independent_verifier.py"]
            != self.verifier_tests_sha256
            or source_rows["src/ns_persistence/experiments/g2_post_horizon_e2_seal.py"]
            != self.seal_source_sha256
            or source_rows["tests/test_g2_post_horizon_e2_seal.py"] != self.seal_tests_sha256
            or self.numerical_thread_environment != expected_environment
            or not self.command
            or not self.resource_preflight.passed
        ):
            raise ValueError("independent attempt authority does not reconstruct")
        return self


class IndependentArtifactTreeEntry(_StrictModel):
    path: Literal["attempt.json", "independent-report.json"]
    byte_count: PositiveIndex
    sha256: Digest


class IndependentArtifactIndexPayload(_StrictModel):
    schema_version: Literal["g2-post-horizon-independent-artifact-index-v1"]
    independent_attempt_marker_sha256: Digest
    independent_report_sha256: Digest
    input_checkpoint_tree_sha256: Digest
    frozen_config_sha256: Digest
    entries: tuple[IndependentArtifactTreeEntry, IndependentArtifactTreeEntry]

    @model_validator(mode="after")
    def entries_reconstruct(self) -> Self:
        paths = tuple(item.path for item in self.entries)
        rows = {item.path: item.sha256 for item in self.entries}
        if (
            paths != (INDEPENDENT_ATTEMPT_NAME, INDEPENDENT_REPORT_NAME)
            or rows[INDEPENDENT_ATTEMPT_NAME] != self.independent_attempt_marker_sha256
            or rows[INDEPENDENT_REPORT_NAME] != self.independent_report_sha256
            or self.frozen_config_sha256 != FROZEN_CONFIG_SHA256
        ):
            raise ValueError("independent artifact-index entries do not reconstruct")
        return self


class IndependentArtifactIndex(_StrictModel):
    payload: IndependentArtifactIndexPayload
    tree_sha256: Digest

    @model_validator(mode="after")
    def digest_reconstructs(self) -> Self:
        if self.tree_sha256 != independent_tree_digest(self.payload):
            raise ValueError("independent artifact tree digest does not reconstruct")
        return self


class IndependentPublishedArchive(_StrictModel):
    directory: EvidencePath
    attempt: IndependentAttemptMarker
    report: IndependentVerificationArtifact
    index: IndependentArtifactIndex


class IndependentFailureSealedChild(_StrictModel):
    path: Literal["artifact-index.json", "attempt.json", "independent-report.json"]
    byte_count: PositiveIndex
    sha256: Digest


class IndependentInfrastructureInvalidPayload(_StrictModel):
    kind: Literal["infrastructure_invalid"]
    schema_version: Literal["g2-post-horizon-independent-infrastructure-invalid-v1"]
    status: Literal["infrastructure_invalid"]
    phase: PublicationPhase
    error_type: NonblankText
    message: NonblankText
    plan_sha256: Digest
    design_sha256: Digest
    amendment_sha256: Digest
    frozen_config_sha256: Digest
    command: tuple[NonblankText, ...]
    input_checkpoint_directory: NonblankText
    output_directory: NonblankText
    staging_path: NonblankText
    staging_exists: bool
    started_monotonic: NonnegativeScalar
    ended_monotonic: NonnegativeScalar
    source_authorization: PrimarySourceAuthorization | None
    resource_preflight: IndependentResourcePreflight | None
    input_checkpoint_tree_sha256: Digest | None
    observed_process_id: PositiveIndex
    sealed_children: tuple[IndependentFailureSealedChild, ...]

    @model_validator(mode="after")
    def evidence_reconstructs(self) -> Self:
        paths = tuple(item.path for item in self.sealed_children)
        if (
            self.plan_sha256 != PLAN_SHA256
            or self.design_sha256 != DESIGN_SHA256
            or self.amendment_sha256 != AMENDMENT_SHA256
            or self.frozen_config_sha256 != FROZEN_CONFIG_SHA256
            or not self.command
            or self.ended_monotonic < self.started_monotonic
            or paths != tuple(sorted(paths))
            or len(paths) != len(set(paths))
        ):
            raise ValueError("independent infrastructure failure evidence is malformed")
        return self


class IndependentInfrastructureInvalidArtifact(_StrictModel):
    payload: IndependentInfrastructureInvalidPayload
    failure_digest: Digest

    @model_validator(mode="after")
    def digest_reconstructs(self) -> Self:
        expected = sha256(self.payload.model_dump_json().encode("utf-8")).hexdigest()
        if self.failure_digest != expected:
            raise ValueError("independent infrastructure failure digest does not reconstruct")
        return self


class PrimaryArtifactLayout(_StrictModel):
    configuration_id: Identifier
    native_ledger_name: Literal["native-ledger.jsonl"]
    balance_prefix_name: Literal["balance-prefixes.jsonl"]
    state_file_name: Literal["states.bin"]
    manifest_name: Literal["run-manifest.json"]
    state_dtype: Literal["<c16"]
    state_order: Literal["C"]
    state_shape: tuple[Literal[3], PositiveIndex, PositiveIndex, PositiveIndex]
    bytes_per_state: PositiveIndex
    completed_state_count: PositiveIndex
    completed_state_bytes: PositiveIndex


class PrimaryRunResources(_StrictModel):
    process_id: PositiveIndex
    started_monotonic: NonnegativeScalar
    ended_monotonic: NonnegativeScalar
    maximum_rss_bytes: Index


class PrimaryResourcePreflight(_StrictModel):
    available_disk_bytes: PositiveIndex
    available_memory_bytes: PositiveIndex
    prespawn_process_tree_rss_bytes: Index
    requested_workers: PositiveIndex
    effective_workers: PositiveIndex
    passed: bool


class PrimaryAttemptMarker(_StrictModel):
    schema_version: Literal["g2-post-horizon-attempt-v1"]
    mode: Literal["run", "replay", "independent"]
    plan_sha256: Digest
    frozen_config_sha256: Digest
    source_reconnaissance_result_sha256: Digest
    source_fixed_field_result_sha256: Digest
    source_trajectory_diagnostic_sha256: Digest
    initial_integrated_state_sha256: Digest
    fifth_integrated_state_sha256: Digest
    protocol: PrimaryProtocol
    initial_n48_sha256: Digest
    fifth_n48_sha256: Digest
    initial_n96_sha256: Digest
    fifth_n96_sha256: Digest
    numerical_thread_environment: tuple[tuple[NonblankText, Literal["1"]], ...]
    resource_preflight: PrimaryResourcePreflight
    source_authorization: PrimarySourceAuthorization
    command: tuple[NonblankText, ...]

    @model_validator(mode="after")
    def frozen_authorities_reconstruct(self) -> Self:
        expected_environment = tuple((name, "1") for name in NUMERICAL_THREAD_ENVIRONMENT)
        if (
            self.plan_sha256 != PLAN_SHA256
            or self.frozen_config_sha256 != FROZEN_CONFIG_SHA256
            or self.source_reconnaissance_result_sha256 != SOURCE_RECONNAISSANCE_RESULT_SHA256
            or self.source_fixed_field_result_sha256 != SOURCE_FIXED_FIELD_RESULT_SHA256
            or self.source_trajectory_diagnostic_sha256 != SOURCE_TRAJECTORY_DIAGNOSTIC_SHA256
            or self.initial_integrated_state_sha256 != INITIAL_INTEGRATED_STATE_SHA256
            or self.fifth_integrated_state_sha256 != FIFTH_INTEGRATED_STATE_SHA256
            or self.initial_n48_sha256 != INITIAL_INTEGRATED_STATE_SHA256
            or self.fifth_n48_sha256 != FIFTH_INTEGRATED_STATE_SHA256
            or self.numerical_thread_environment != expected_environment
            or not self.resource_preflight.passed
            or not self.command
        ):
            raise ValueError("primary attempt frozen authority changed")
        return self


class PrimaryFileDigest(_StrictModel):
    path: Literal[
        "balance-prefixes.jsonl",
        "failure.json",
        "native-ledger.jsonl",
        "states.bin",
    ]
    byte_count: Index
    sha256: Digest


class PrimaryCompletedEnvelope(_StrictModel):
    kind: Literal["completed"]
    run_id: Identifier
    configuration_id: Identifier
    role: FieldRole
    sample_count: PositiveIndex
    state_count: PositiveIndex
    balance_prefix_count: PositiveIndex
    terminal_index: PositiveIndex
    terminal_time: NonnegativeScalar
    resources: PrimaryRunResources
    resolution_passed: bool


class PrimaryFailure(_StrictModel):
    phase: Literal["rk_stage", "terminal", "endpoint_diagnostic"]
    failure_kind: Literal["nonfinite", "stage_cfl", "structural"]
    last_valid_index: Index
    attempted_index: PositiveIndex
    rk_stage_cfl_values: (
        tuple[
            NonnegativeScalar,
            NonnegativeScalar,
            NonnegativeScalar,
            NonnegativeScalar,
        ]
        | None
    )
    terminal_cfl: NonnegativeScalar | None
    offending_value: Scalar | None
    ceiling: Scalar | None


class PrimaryFailedEnvelope(_StrictModel):
    kind: Literal["failed_prefix"]
    run_id: Identifier
    configuration_id: Identifier
    role: FieldRole
    last_valid_index: Index
    attempted_index: PositiveIndex
    failure: PrimaryFailure
    resources: PrimaryRunResources


type PrimaryEnvelope = Annotated[
    PrimaryCompletedEnvelope | PrimaryFailedEnvelope,
    Field(discriminator="kind"),
]


class PrimaryManifestPayload(_StrictModel):
    schema_version: Literal["g2-post-horizon-run-manifest-v1"]
    plan_sha256: Digest
    source_trajectory_diagnostic_sha256: Digest
    attempt_marker_sha256: Digest
    authorized_head_commit: Annotated[str, Strict(), Field(pattern=r"^[0-9a-f]{40}$")]
    initial_state_sha256: Digest
    run_id: Identifier
    configuration: PrimaryConfiguration
    role: FieldRole
    layout: PrimaryArtifactLayout
    envelope: PrimaryEnvelope
    resource_preflight: PrimaryResourcePreflight
    files: tuple[PrimaryFileDigest, ...]


class PrimaryRunManifest(_StrictModel):
    payload: PrimaryManifestPayload
    run_digest: Digest


class PrimaryHermiteEvent(_StrictModel):
    left_index: Index
    right_index: PositiveIndex
    derivative_margin: NonnegativeScalar
    root: Scalar
    peak_time: NonnegativeScalar
    peak_enstrophy: NonnegativeScalar
    second_derivative: Scalar


class PrimaryEventEvaluation(_StrictModel):
    configuration_id: Identifier
    event: PrimaryHermiteEvent | None
    failure: str | None
    passed: bool


class PrimaryPeakInteriority(_StrictModel):
    configuration_id: Identifier
    earliest_global_maximum_index: Index
    event_bracket_contains_global_maximum: bool
    every_competing_sample_separated: bool
    passed: bool


class PrimaryDecomposition(_StrictModel):
    configuration_id: Identifier
    physical_time: NonnegativeScalar
    enstrophy_difference: Scalar
    initial_enstrophy_difference: Scalar
    integrated_stretching_difference: Scalar
    integrated_viscous_difference: Scalar
    relative_residual: NonnegativeScalar
    passed: bool


class PrimaryChiSummary(_StrictModel):
    configuration_id: Identifier
    cancellation_contrast_at_fixed: Scalar
    cancellation_contrast_at_anchor: Scalar
    cancellation_contrast_at_decay: Scalar
    magnitude_contrast_at_fixed: Scalar
    magnitude_contrast_at_anchor: Scalar
    magnitude_contrast_at_decay: Scalar
    mean_cancellation_contrast: Scalar
    mean_magnitude_contrast: Scalar
    mean_difference: Scalar


class PrimaryChiFailure(_StrictModel):
    configuration_id: Identifier
    role: FieldRole
    step_index: Index
    quantity: Literal["chi_cancellation", "chi_magnitude"]


class PrimaryRefinementValues(_StrictModel):
    n48_h0: Scalar
    n48_h1: Scalar
    n48_h2: Scalar
    n96_h0: Scalar
    n96_h1: Scalar
    n96_h2: Scalar

    def canonical(self) -> tuple[Scalar, ...]:
        return (
            self.n48_h0,
            self.n48_h1,
            self.n48_h2,
            self.n96_h0,
            self.n96_h1,
            self.n96_h2,
        )


class PrimaryRefinementRow(_StrictModel):
    observable: Identifier
    kind: Literal["smooth", "peak_time", "chi", "collocation"]
    values: PrimaryRefinementValues
    roundoff_floor: NonnegativeScalar
    temporal_difference: NonnegativeScalar
    spatial_difference: NonnegativeScalar
    uncertainty: NonnegativeScalar
    n48_order_or_floor_passed: bool
    n96_order_or_floor_passed: bool
    refinement_ceiling_passed: bool
    passed: bool


class PrimarySharedComparison(_StrictModel):
    spatial_core_relative_error: NonnegativeScalar
    temporal_core_relative_error: NonnegativeScalar
    spatial_enstrophy_relative_error: NonnegativeScalar
    temporal_enstrophy_relative_error: NonnegativeScalar
    passed: bool


class PrimarySharedAtTime(_StrictModel):
    role: FieldRole
    common_index: Index
    physical_time: NonnegativeScalar
    comparison: PrimarySharedComparison


class PrimaryScientificAggregate(_StrictModel):
    reference_anchor: NonnegativeScalar
    reference_decay_time: NonnegativeScalar
    peak_interiority: tuple[PrimaryPeakInteriority, ...]
    decompositions: tuple[PrimaryDecomposition, ...]
    chi_summaries: tuple[PrimaryChiSummary, ...]
    chi_failure: PrimaryChiFailure | None
    refinement_rows: tuple[PrimaryRefinementRow, ...]
    shared_states: tuple[PrimarySharedAtTime, ...]
    peak_interiority_passed: bool
    amplification_passed: bool
    decay_passed: bool
    scientific_signs_passed: bool


class PrimaryDecision(_StrictModel):
    all_runs_completed: bool
    resolution_passed: bool
    event_passed: bool
    scientific_signs_passed: bool
    public_reintegration_passed: bool
    status: ReconstructedStatus


class PrimaryCampaignResources(_StrictModel):
    requested_workers: PositiveIndex
    effective_workers: Literal[1]
    process_ids: tuple[PositiveIndex, ...]
    started_monotonic: NonnegativeScalar
    ended_monotonic: NonnegativeScalar
    maximum_per_worker_rss_bytes: Index
    maximum_aggregate_rss_bytes: Index
    address_space_guard_supported: Literal[True]


class PrimaryCampaignReport(_StrictModel):
    kind: Literal["campaign"]
    schema_version: Literal["g2-post-horizon-campaign-v1"]
    mode: Literal["run", "replay", "independent"]
    plan_sha256: Digest
    frozen_config_sha256: Digest
    run_manifests: tuple[PrimaryRunManifest, ...]
    event_evaluations: tuple[PrimaryEventEvaluation, ...]
    aggregate: PrimaryScientificAggregate | None
    all_runs_completed: bool
    all_run_resolution_gates_passed: bool
    decision: PrimaryDecision | None
    public_reintegration_passed: bool
    independent_implementation: Literal[False]
    input_checkpoint_tree_sha256: Digest | None
    attempt_marker_sha256: Digest
    source_authorization_after: PrimarySourceAuthorization
    resources: PrimaryCampaignResources


class PrimaryArtifactTreeEntry(_StrictModel):
    path: NonblankText
    byte_count: Index
    sha256: Digest


class PrimaryArtifactIndexPayload(_StrictModel):
    schema_version: Literal["g2-post-horizon-artifact-index-v1"]
    attempt_marker_sha256: Digest
    frozen_config_sha256: Digest
    campaign_report_sha256: Digest
    entries: tuple[PrimaryArtifactTreeEntry, ...]


class PrimaryArtifactIndex(_StrictModel):
    payload: PrimaryArtifactIndexPayload
    tree_sha256: Digest


class PrimaryBalancePrefix(_StrictModel):
    configuration_id: Identifier
    step_index: PositiveIndex
    physical_time: NonnegativeScalar
    initial_kinetic_energy: NonnegativeScalar
    initial_enstrophy: NonnegativeScalar
    kinetic_energy_change: Scalar
    integrated_kinetic_dissipation: NonnegativeScalar
    enstrophy_change: Scalar
    integrated_enstrophy: NonnegativeScalar
    integrated_stretching: Scalar
    integrated_palinstrophy: NonnegativeScalar
    kinetic_relative_residual: NonnegativeScalar
    enstrophy_relative_residual: NonnegativeScalar
    passed: bool


class IndependentRunArchive(_StrictModel):
    directory: EvidencePath
    manifest: PrimaryRunManifest
    samples: LedgerSeries
    balance_prefixes: tuple[PrimaryBalancePrefix, ...]

    def compact_state(self, common_index: Index) -> BinaryPayload:
        layout = self.manifest.payload.layout
        with (self.directory / "states.bin").open("rb") as handle:
            handle.seek(common_index * layout.bytes_per_state)
            payload = handle.read(layout.bytes_per_state)
        if len(payload) != layout.bytes_per_state:
            raise IndependentVerificationError("independent retained state is missing")
        return payload


def _sha256_file(path: EvidencePath) -> Digest:
    digest = sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(1024 * 1024):
            digest.update(chunk)
    return digest.hexdigest()


def independent_tree_digest(payload: IndependentArtifactIndexPayload) -> Digest:
    digest = sha256(payload.model_dump_json().encode("utf-8"))
    for entry in payload.entries:
        digest.update(entry.path.encode("utf-8"))
        digest.update(str(entry.byte_count).encode("ascii"))
        digest.update(entry.sha256.encode("ascii"))
    return digest.hexdigest()


def _source_authorization_digest(authorization: PrimarySourceAuthorization) -> Digest:
    return sha256(authorization.model_dump_json().encode("utf-8")).hexdigest()


def _write_fsynced(path: EvidencePath, payload: BinaryPayload) -> None:
    with path.open("xb") as handle:
        handle.write(payload)
        handle.flush()
        os.fsync(handle.fileno())


def _fsync_directory(path: EvidencePath) -> None:
    descriptor = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def _rename_noreplace(source: EvidencePath, destination: EvidencePath) -> None:
    library = ctypes.CDLL(None, use_errno=True)
    try:
        renameat2 = library.renameat2
    except AttributeError as error:
        raise IndependentVerificationError("atomic no-replace rename is unavailable") from error
    renameat2.argtypes = (
        ctypes.c_int,
        ctypes.c_char_p,
        ctypes.c_int,
        ctypes.c_char_p,
        ctypes.c_uint,
    )
    renameat2.restype = ctypes.c_int
    result = renameat2(-100, os.fsencode(source), -100, os.fsencode(destination), 1)
    if result == 0:
        return
    error_number = ctypes.get_errno()
    if error_number == errno.EEXIST:
        raise FileExistsError(error_number, os.strerror(error_number), destination)
    raise OSError(error_number, os.strerror(error_number), destination)


def _artifact_index_digest(payload: PrimaryArtifactIndexPayload) -> Digest:
    digest = sha256(payload.model_dump_json().encode("utf-8"))
    for entry in payload.entries:
        digest.update(entry.path.encode("utf-8"))
        digest.update(str(entry.byte_count).encode("ascii"))
        digest.update(entry.sha256.encode("ascii"))
    return digest.hexdigest()


def _artifact_tree_entries(checkpoint: EvidencePath) -> tuple[PrimaryArtifactTreeEntry, ...]:
    entries: list[PrimaryArtifactTreeEntry] = []
    for child in sorted(checkpoint.rglob("*")):
        if child.is_symlink():
            raise IndependentVerificationError("independent campaign tree contains a symlink")
        relative = str(child.relative_to(checkpoint))
        if child.is_dir() or relative == "artifact-index.json":
            continue
        entries.append(
            PrimaryArtifactTreeEntry(
                path=relative,
                byte_count=child.stat().st_size,
                sha256=_sha256_file(child),
            )
        )
    return tuple(entries)


def _load_artifact_index(checkpoint: EvidencePath) -> PrimaryArtifactIndex:
    path = checkpoint / "artifact-index.json"
    if path.is_symlink() or not path.is_file():
        raise IndependentVerificationError("independent campaign index is not a real file")
    index = PrimaryArtifactIndex.model_validate_json(path.read_bytes(), strict=True)
    payload = index.payload
    entry_paths = tuple(item.path for item in payload.entries)
    if (
        index.tree_sha256 != _artifact_index_digest(payload)
        or payload.frozen_config_sha256 != FROZEN_CONFIG_SHA256
        or entry_paths != tuple(sorted(entry_paths))
        or len(entry_paths) != len(set(entry_paths))
        or "artifact-index.json" in entry_paths
        or payload.entries != _artifact_tree_entries(checkpoint)
        or payload.attempt_marker_sha256 != _sha256_file(checkpoint / "attempt.json")
        or payload.campaign_report_sha256 != _sha256_file(checkpoint / "campaign-report.json")
    ):
        raise IndependentVerificationError("independent campaign index does not reconstruct")
    return index


def _manifest_digest(payload: PrimaryManifestPayload) -> Digest:
    digest = sha256(payload.model_dump_json().encode("utf-8"))
    for item in payload.files:
        digest.update(item.sha256.encode("ascii"))
    return digest.hexdigest()


def _load_run_archive(directory: EvidencePath) -> IndependentRunArchive:
    if directory.is_symlink() or not directory.is_dir():
        raise IndependentVerificationError("independent run artifact is not a real directory")
    manifest_path = directory / "run-manifest.json"
    manifest = PrimaryRunManifest.model_validate_json(manifest_path.read_bytes(), strict=True)
    payload = manifest.payload
    if manifest.run_digest != _manifest_digest(payload):
        raise IndependentVerificationError("independent run-manifest digest mismatch")
    expected_entries = {"run-manifest.json", *(item.path for item in payload.files)}
    if {item.name for item in directory.iterdir()} != expected_entries:
        raise IndependentVerificationError("independent run artifact entry set changed")
    for item in payload.files:
        path = directory / item.path
        if path.is_symlink() or not path.is_file():
            raise IndependentVerificationError("independent run artifact child is not a real file")
        if path.stat().st_size != item.byte_count or _sha256_file(path) != item.sha256:
            raise IndependentVerificationError("independent run artifact child digest mismatch")
    raw_rows = (directory / "native-ledger.jsonl").read_bytes().splitlines(keepends=True)
    if not raw_rows or any(not row.endswith(b"\n") or row == b"\n" for row in raw_rows):
        raise IndependentVerificationError("independent native ledger framing changed")
    samples = tuple(PrimaryLedgerRow.model_validate_json(row[:-1], strict=True) for row in raw_rows)
    raw_prefixes = (directory / "balance-prefixes.jsonl").read_bytes().splitlines(keepends=True)
    if not raw_prefixes or any(not row.endswith(b"\n") or row == b"\n" for row in raw_prefixes):
        raise IndependentVerificationError("independent balance-prefix framing changed")
    balance_prefixes = tuple(
        PrimaryBalancePrefix.model_validate_json(row[:-1], strict=True) for row in raw_prefixes
    )
    if tuple(sample.step_index for sample in samples) != tuple(range(len(samples))):
        raise IndependentVerificationError("independent native ledger is not contiguous")
    if any(
        sample.configuration_id != payload.configuration.configuration_id
        or sample.role != payload.role
        for sample in samples
    ):
        raise IndependentVerificationError("independent native ledger is misbound")
    if not isinstance(payload.envelope, PrimaryCompletedEnvelope):
        raise IndependentVerificationError("independent E2 audit requires a completed envelope")
    if (
        payload.plan_sha256 != PLAN_SHA256
        or payload.source_trajectory_diagnostic_sha256 != SOURCE_TRAJECTORY_DIAGNOSTIC_SHA256
        or payload.run_id != payload.envelope.run_id
        or payload.configuration.configuration_id != payload.envelope.configuration_id
        or payload.role != payload.envelope.role
        or len(samples) != payload.configuration.step_count + 1
        or payload.envelope.sample_count != len(samples)
        or payload.envelope.state_count != COMMON_STATE_COUNT
        or payload.envelope.balance_prefix_count != len(balance_prefixes)
    ):
        raise IndependentVerificationError("independent run manifest coverage changed")
    with (directory / "states.bin").open("rb") as state_handle:
        initial_compact = state_handle.read(payload.layout.bytes_per_state)
    if (
        len(initial_compact) != payload.layout.bytes_per_state
        or samples[0].retained_state_sha256 != sha256(initial_compact).hexdigest()
        or _authoritative_field_hash(
            _expand_compact_state(initial_compact, payload.configuration.grid_size)
        )
        != payload.initial_state_sha256
    ):
        raise IndependentVerificationError(
            "independent retained initial state does not match its authority hash"
        )
    return IndependentRunArchive(
        directory=directory,
        manifest=manifest,
        samples=samples,
        balance_prefixes=balance_prefixes,
    )


def load_all_twelve_archives(
    checkpoint: EvidencePath,
) -> tuple[PrimaryCampaignReport, RunArchiveMap, PrimaryArtifactIndex]:
    if checkpoint.is_symlink() or not checkpoint.is_dir():
        raise IndependentVerificationError("independent checkpoint is not a real directory")
    report_path = checkpoint / "campaign-report.json"
    attempt_path = checkpoint / "attempt.json"
    if report_path.is_symlink() or attempt_path.is_symlink():
        raise IndependentVerificationError("independent checkpoint metadata is a symlink")
    report = PrimaryCampaignReport.model_validate_json(report_path.read_bytes(), strict=True)
    artifact_index = _load_artifact_index(checkpoint)
    attempt = PrimaryAttemptMarker.model_validate_json(attempt_path.read_bytes(), strict=True)
    attempt_digest = _sha256_file(attempt_path)
    expected_environment = tuple((name, "1") for name in NUMERICAL_THREAD_ENVIRONMENT)
    source_authorization = attempt.source_authorization
    source_paths = tuple(item.path for item in source_authorization.files)
    repository_root = Path(__file__).resolve().parents[3]
    source_hashes_match = source_paths == AUTHORIZED_SOURCE_PATHS and all(
        not (repository_root / item.path).is_symlink()
        and (repository_root / item.path).is_file()
        and _sha256_file(repository_root / item.path) == item.sha256
        for item in source_authorization.files
    )
    frozen_authority_files_valid = (
        _sha256_file(repository_root / "research/g2-post-horizon-frozen-config.json")
        == FROZEN_CONFIG_SHA256
        and _sha256_file(repository_root / "research/g2-post-horizon-peak-refinement-plan.md")
        == PLAN_SHA256
        and _sha256_file(repository_root / "research/g2-post-horizon-python-design.md")
        == DESIGN_SHA256
        and _sha256_file(repository_root / "research/g2-post-horizon-independent-seal-amendment.md")
        == AMENDMENT_SHA256
    )
    campaign_resources = report.resources
    attempt_preflight = attempt.resource_preflight
    attempt_preflight_valid = (
        attempt_preflight.available_disk_bytes >= 64 * 2**30
        and attempt_preflight.available_memory_bytes >= 64 * 2**30
        and attempt_preflight.prespawn_process_tree_rss_bytes <= 16 * 2**30
        and 1 <= attempt_preflight.requested_workers <= 6
        and 1 <= attempt_preflight.effective_workers <= attempt_preflight.requested_workers
        and attempt_preflight.effective_workers <= 6
        and attempt_preflight.passed
    )
    resources_valid = (
        1 <= campaign_resources.requested_workers <= 6
        and campaign_resources.requested_workers == attempt_preflight.requested_workers
        and campaign_resources.effective_workers == attempt_preflight.effective_workers
        and len(campaign_resources.process_ids) == campaign_resources.effective_workers
        and campaign_resources.ended_monotonic >= campaign_resources.started_monotonic
        and campaign_resources.maximum_per_worker_rss_bytes
        <= campaign_resources.maximum_aggregate_rss_bytes
        <= 96 * 2**30
        and campaign_resources.maximum_per_worker_rss_bytes <= 16 * 2**30
        and campaign_resources.address_space_guard_supported
    )
    if (
        report.plan_sha256 != PLAN_SHA256
        or report.frozen_config_sha256 != FROZEN_CONFIG_SHA256
        or report.mode != "run"
        or report.input_checkpoint_tree_sha256 is not None
        or report.attempt_marker_sha256 != attempt_digest
        or attempt.mode != report.mode
        or attempt.plan_sha256 != PLAN_SHA256
        or attempt.frozen_config_sha256 != FROZEN_CONFIG_SHA256
        or attempt.source_reconnaissance_result_sha256 != SOURCE_RECONNAISSANCE_RESULT_SHA256
        or attempt.source_fixed_field_result_sha256 != SOURCE_FIXED_FIELD_RESULT_SHA256
        or attempt.source_trajectory_diagnostic_sha256 != SOURCE_TRAJECTORY_DIAGNOSTIC_SHA256
        or attempt.initial_integrated_state_sha256 != INITIAL_INTEGRATED_STATE_SHA256
        or attempt.fifth_integrated_state_sha256 != FIFTH_INTEGRATED_STATE_SHA256
        or attempt.protocol.plan_sha256 != PLAN_SHA256
        or tuple(item.configuration_id for item in attempt.protocol.configurations)
        != tuple(item[0] for item in CONFIGURATIONS)
        or attempt.protocol.roles != FIELD_ROLES
        or attempt.numerical_thread_environment != expected_environment
        or not attempt_preflight_valid
        or not source_hashes_match
        or not frozen_authority_files_valid
        or report.source_authorization_after != source_authorization
        or report.public_reintegration_passed
        or not resources_valid
    ):
        raise IndependentVerificationError("independent checkpoint plan digest changed")
    run_ids = tuple(manifest.payload.run_id for manifest in report.run_manifests)
    require_all_twelve(run_ids)
    archives: RunArchiveMap = {}
    for expected_id, report_manifest in zip(expected_run_ids(), report.run_manifests, strict=True):
        archive = _load_run_archive(checkpoint / expected_id)
        if archive.manifest != report_manifest:
            raise IndependentVerificationError("independent child manifest differs from report")
        key = (
            archive.manifest.payload.configuration.configuration_id,
            archive.manifest.payload.role,
        )
        if key in archives:
            raise IndependentVerificationError("independent run key is duplicated")
        marker = archive.manifest.payload
        expected_state_hash = (
            attempt.initial_n48_sha256
            if marker.configuration.grid_size == 48 and marker.role == "initial_optimizer_field"
            else attempt.fifth_n48_sha256
            if marker.configuration.grid_size == 48
            else attempt.initial_n96_sha256
            if marker.role == "initial_optimizer_field"
            else attempt.fifth_n96_sha256
        )
        if (
            marker.attempt_marker_sha256 != attempt_digest
            or marker.authorized_head_commit != attempt.source_authorization.head_commit
            or marker.initial_state_sha256 != expected_state_hash
            or marker.resource_preflight != attempt.resource_preflight
        ):
            raise IndependentVerificationError("independent run authority binding changed")
        archives[key] = archive
    if len(archives) != 12:
        raise IndependentVerificationError("independent twelve-run archive map is incomplete")
    expected_n96_hashes = {
        "initial_optimizer_field": attempt.initial_n96_sha256,
        "accepted_iteration_5_field": attempt.fifth_n96_sha256,
    }
    for role in FIELD_ROLES:
        n48_state = _expand_compact_state(archives[("n48-h0", role)].compact_state(0), 48)
        n96_state = _expand_compact_state(archives[("n96-h0", role)].compact_state(0), 96)
        transferred = transfer_projected_n48_to_n96(n48_state)
        if (
            transferred.tobytes(order="C") != n96_state.tobytes(order="C")
            or _authoritative_field_hash(transferred) != expected_n96_hashes[role]
        ):
            raise IndependentVerificationError(
                "independent N96 initial state does not reconstruct from N48 authority"
            )
    expected_entries = {
        "artifact-index.json",
        "attempt.json",
        "campaign-report.json",
        *expected_run_ids(),
    }
    if {item.name for item in checkpoint.iterdir()} != expected_entries:
        raise IndependentVerificationError("independent checkpoint entry set changed")
    return report, archives, artifact_index


def _expand_compact_state(payload: BinaryPayload, grid_size: GridSize) -> ComplexField:
    maximum_mode = (grid_size - 1) // 3
    mode_count = 2 * maximum_mode + 1
    expected_bytes = 3 * mode_count**3 * np.dtype("<c16").itemsize
    if len(payload) != expected_bytes:
        raise IndependentVerificationError("independent compact-state size changed")
    compact = np.frombuffer(payload, dtype=np.dtype("<c16")).reshape(
        (3, mode_count, mode_count, mode_count), order="C"
    )
    full = np.zeros((3, grid_size, grid_size, grid_size), dtype=np.complex128, order="C")
    fft_modes = np.fft.fftfreq(grid_size, d=1.0 / grid_size).astype(np.int64)
    lookup = {int(mode): index for index, mode in enumerate(fft_modes)}
    indices = np.asarray(
        [lookup[mode] for mode in range(-maximum_mode, maximum_mode + 1)],
        dtype=np.int64,
    )
    full[np.ix_(np.arange(3), indices, indices, indices)] = compact
    return full


def _authoritative_field_hash(state: ComplexField) -> Digest:
    canonical = np.ascontiguousarray(state, dtype=np.dtype("<c16"))
    return sha256(canonical.tobytes(order="C")).hexdigest()


def transfer_projected_n48_to_n96(source: ComplexField) -> ComplexField:
    if source.shape != (3, 48, 48, 48):
        raise IndependentVerificationError("independent transfer source shape changed")
    source_modes = np.fft.fftfreq(48, d=1.0 / 48).astype(np.int64)
    target_modes = np.fft.fftfreq(96, d=1.0 / 96).astype(np.int64)
    target_lookup = {int(mode): index for index, mode in enumerate(target_modes)}
    source_active = np.flatnonzero(np.abs(source_modes) <= 15)
    target_active = np.asarray(
        [target_lookup[int(source_modes[index])] for index in source_active],
        dtype=np.int64,
    )
    target = np.zeros((3, 96, 96, 96), dtype=np.dtype("<c16"), order="C")
    target[np.ix_(np.arange(3), target_active, target_active, target_active)] = source[
        np.ix_(np.arange(3), source_active, source_active, source_active)
    ]
    target_support = np.zeros((96, 96, 96), dtype=np.bool_)
    target_support[np.ix_(target_active, target_active, target_active)] = True
    if np.count_nonzero(target[:, ~target_support]):
        raise IndependentVerificationError("independent transfer introduced new-mode mass")
    operators = IndependentFourierOperators(96, VISCOSITY, CONFIGURATIONS[3][3])
    return np.ascontiguousarray(operators.project(target), dtype=np.dtype("<c16"))


def _compact_state(state: ComplexField, grid_size: GridSize) -> BinaryPayload:
    maximum_mode = (grid_size - 1) // 3
    fft_modes = np.fft.fftfreq(grid_size, d=1.0 / grid_size).astype(np.int64)
    lookup = {int(mode): index for index, mode in enumerate(fft_modes)}
    indices = np.asarray(
        [lookup[mode] for mode in range(-maximum_mode, maximum_mode + 1)],
        dtype=np.int64,
    )
    compact = np.ascontiguousarray(
        state[np.ix_(np.arange(3), indices, indices, indices)],
        dtype=np.dtype("<c16"),
    )
    return compact.tobytes(order="C")


def _state_relative_error(left: ComplexArray, right: ComplexArray) -> NonnegativeScalar:
    return float(np.linalg.norm(left - right)) / max(
        float(np.linalg.norm(left)),
        float(np.linalg.norm(right)),
        DENOMINATOR_FLOOR,
    )


def _diagnostic_scalar_error(
    diagnostic: IndependentDiagnostic,
    row: PrimaryLedgerRow,
) -> NonnegativeScalar:
    pairs = (
        (diagnostic.kinetic_energy, row.kinetic_energy),
        (diagnostic.enstrophy, row.enstrophy),
        (diagnostic.helicity, row.helicity),
        (diagnostic.palinstrophy, row.palinstrophy),
        (diagnostic.signed_stretching, row.signed_stretching),
        (diagnostic.positive_stretching, row.positive_stretching),
        (diagnostic.negative_stretching, row.negative_stretching),
        (diagnostic.absolute_stretching, row.absolute_stretching),
        (diagnostic.strain_frobenius_maximum, row.strain_frobenius_maximum),
        (diagnostic.kinetic_derivative_fourier, row.kinetic_derivative_fourier),
        (diagnostic.kinetic_derivative_direct, row.kinetic_derivative_direct),
        (diagnostic.enstrophy_derivative_fourier, row.enstrophy_derivative_fourier),
        (diagnostic.enstrophy_derivative_direct, row.enstrophy_derivative_direct),
        (diagnostic.projection_relative_error, row.projection_relative_error),
        (diagnostic.hermitian_relative_error, row.hermitian_relative_error),
        (diagnostic.divergence_relative_error, row.divergence_relative_error),
        (diagnostic.zero_mean_maximum, row.zero_mean_maximum),
        (diagnostic.outside_dealias_mask_maximum, row.outside_dealias_mask_maximum),
    )
    errors = [_relative_error(left, right) for left, right in pairs]
    kinetic_error = abs(
        diagnostic.kinetic_derivative_fourier - diagnostic.kinetic_derivative_direct
    ) / max(
        abs(diagnostic.kinetic_derivative_fourier),
        abs(diagnostic.kinetic_derivative_direct),
        1.0e-14 * diagnostic.kinetic_energy / T_POST,
    )
    enstrophy_error = abs(
        diagnostic.enstrophy_derivative_fourier - diagnostic.enstrophy_derivative_direct
    ) / max(
        abs(diagnostic.enstrophy_derivative_fourier),
        abs(diagnostic.signed_stretching),
        VISCOSITY * diagnostic.palinstrophy,
        1.0e-14 * diagnostic.enstrophy / T_POST,
    )
    absolute_error = _relative_error(
        diagnostic.absolute_stretching,
        diagnostic.positive_stretching + diagnostic.negative_stretching,
    )
    signed_error = _relative_error(
        diagnostic.signed_stretching,
        diagnostic.positive_stretching - diagnostic.negative_stretching,
    )
    product_error = (
        _relative_error(
            diagnostic.chi_stretch,
            diagnostic.chi_magnitude * diagnostic.chi_cancellation,
        )
        if diagnostic.chi_stretch is not None
        and diagnostic.chi_magnitude is not None
        and diagnostic.chi_cancellation is not None
        else None
    )
    errors.extend(
        (
            _relative_error(kinetic_error, row.kinetic_derivative_relative_error),
            _relative_error(enstrophy_error, row.enstrophy_derivative_relative_error),
            _relative_error(
                max(absolute_error, signed_error),
                row.stretching_reconstruction_relative_error,
            ),
        )
    )
    if (product_error is None) is not (row.chi_product_relative_error is None):
        raise IndependentVerificationError("independent chi-product shape mismatch")
    if product_error is not None and row.chi_product_relative_error is not None:
        errors.append(_relative_error(product_error, row.chi_product_relative_error))
    optional_pairs = (
        (diagnostic.chi_magnitude, row.chi_magnitude),
        (diagnostic.chi_cancellation, row.chi_cancellation),
        (diagnostic.chi_stretch, row.chi_stretch),
        (diagnostic.lu_doering_ratio, row.lu_doering_ratio),
    )
    for left, right in optional_pairs:
        if (left is None) is not (right is None):
            raise IndependentVerificationError("independent optional diagnostic shape mismatch")
        if left is not None and right is not None:
            errors.append(_relative_error(left, right))
    independent_tail = diagnostic.tail
    archived_tail = row.tail
    if (
        independent_tail.peak_enstrophy_mode != archived_tail.peak_enstrophy_mode
        or independent_tail.peak_palinstrophy_mode != archived_tail.peak_palinstrophy_mode
        or independent_tail.modal_interiority_passed is not archived_tail.modal_interiority_passed
        or independent_tail.passed is not archived_tail.passed
    ):
        raise IndependentVerificationError("independent modal-tail discrete result mismatch")
    tail_pairs = (
        (
            independent_tail.radial_tail_enstrophy_fraction,
            archived_tail.radial_tail_enstrophy_fraction,
        ),
        (
            independent_tail.exterior_ball_enstrophy_fraction,
            archived_tail.exterior_ball_enstrophy_fraction,
        ),
        (independent_tail.buffer_enstrophy_fraction, archived_tail.buffer_enstrophy_fraction),
        (independent_tail.buffer_palinstrophy_fraction, archived_tail.buffer_palinstrophy_fraction),
    )
    errors.extend(_relative_error(left, right) for left, right in tail_pairs)
    common_pairs = (
        (
            independent_tail.common_outer_enstrophy_fraction,
            archived_tail.common_outer_enstrophy_fraction,
        ),
        (
            independent_tail.common_outer_palinstrophy_fraction,
            archived_tail.common_outer_palinstrophy_fraction,
        ),
    )
    for left, right in common_pairs:
        if (left is None) is not (right is None):
            raise IndependentVerificationError("independent common-tail shape mismatch")
        if left is not None and right is not None:
            errors.append(_relative_error(left, right))
    structure = (
        diagnostic.zero_mean_maximum == 0.0
        and diagnostic.outside_dealias_mask_maximum == 0.0
        and diagnostic.projection_relative_error <= STRUCTURE_TOLERANCE
        and diagnostic.hermitian_relative_error <= STRUCTURE_TOLERANCE
        and diagnostic.divergence_relative_error <= STRUCTURE_TOLERANCE
    )
    identities = kinetic_error <= IDENTITY_TOLERANCE and enstrophy_error <= IDENTITY_TOLERANCE
    chi_passed = max(absolute_error, signed_error) <= CHI_IDENTITY_TOLERANCE and (
        product_error is None or product_error <= CHI_IDENTITY_TOLERANCE
    )
    lu_passed = diagnostic.lu_doering_ratio is not None and diagnostic.lu_doering_ratio <= 1.0
    resolution = (
        structure
        and identities
        and chi_passed
        and row.maximum_stage_cfl <= 0.4
        and lu_passed
        and independent_tail.passed
    )
    if (
        row.structure_passed is not structure
        or row.pointwise_identities_passed is not identities
        or row.chi_reconstruction_passed is not chi_passed
        or row.cfl_passed is not (row.maximum_stage_cfl <= 0.4)
        or row.lu_doering_passed is not lu_passed
        or row.resolution_passed is not resolution
    ):
        raise IndependentVerificationError("independent diagnostic gate mismatch")
    return max(errors, default=0.0)


def _recomputed_balance_prefixes(
    samples: LedgerSeries,
    time_step: Scalar,
) -> tuple[PrimaryBalancePrefix, ...]:
    enstrophy_integrals = composite_simpson_prefixes(
        tuple(sample.enstrophy for sample in samples), time_step
    )
    stretching_integrals = composite_simpson_prefixes(
        tuple(sample.signed_stretching for sample in samples), time_step
    )
    palinstrophy_integrals = composite_simpson_prefixes(
        tuple(sample.palinstrophy for sample in samples), time_step
    )
    prefixes: list[PrimaryBalancePrefix] = []
    for integral_index, step_index in enumerate(range(2, len(samples), 2)):
        terminal = samples[step_index]
        kinetic_change = terminal.kinetic_energy - samples[0].kinetic_energy
        kinetic_dissipation = 2.0 * VISCOSITY * enstrophy_integrals[integral_index]
        kinetic_residual = abs(kinetic_change + kinetic_dissipation) / max(
            abs(kinetic_change),
            abs(kinetic_dissipation),
            1.0e-14 * samples[0].kinetic_energy,
        )
        enstrophy_change = terminal.enstrophy - samples[0].enstrophy
        stretching = stretching_integrals[integral_index]
        viscous = VISCOSITY * palinstrophy_integrals[integral_index]
        enstrophy_residual = abs(enstrophy_change - stretching + viscous) / max(
            abs(enstrophy_change),
            abs(stretching),
            abs(viscous),
            1.0e-14 * samples[0].enstrophy,
        )
        prefixes.append(
            PrimaryBalancePrefix(
                configuration_id=samples[0].configuration_id,
                step_index=step_index,
                physical_time=step_index * time_step,
                initial_kinetic_energy=samples[0].kinetic_energy,
                initial_enstrophy=samples[0].enstrophy,
                kinetic_energy_change=kinetic_change,
                integrated_kinetic_dissipation=kinetic_dissipation,
                enstrophy_change=enstrophy_change,
                integrated_enstrophy=enstrophy_integrals[integral_index],
                integrated_stretching=stretching,
                integrated_palinstrophy=palinstrophy_integrals[integral_index],
                kinetic_relative_residual=kinetic_residual,
                enstrophy_relative_residual=enstrophy_residual,
                passed=kinetic_residual <= BALANCE_TOLERANCE
                and enstrophy_residual <= BALANCE_TOLERANCE,
            )
        )
    return tuple(prefixes)


def _compare_balance_prefixes(
    expected: tuple[PrimaryBalancePrefix, ...],
    archived: tuple[PrimaryBalancePrefix, ...],
) -> None:
    if len(expected) != len(archived):
        raise IndependentVerificationError("independent balance-prefix count mismatch")
    for reconstructed, primary in zip(expected, archived, strict=True):
        if (
            reconstructed.configuration_id != primary.configuration_id
            or reconstructed.step_index != primary.step_index
            or reconstructed.physical_time != primary.physical_time
            or reconstructed.passed is not primary.passed
        ):
            raise IndependentVerificationError("independent balance-prefix shape mismatch")
        scalar_pairs = (
            (reconstructed.initial_kinetic_energy, primary.initial_kinetic_energy),
            (reconstructed.initial_enstrophy, primary.initial_enstrophy),
            (reconstructed.kinetic_energy_change, primary.kinetic_energy_change),
            (
                reconstructed.integrated_kinetic_dissipation,
                primary.integrated_kinetic_dissipation,
            ),
            (reconstructed.enstrophy_change, primary.enstrophy_change),
            (reconstructed.integrated_enstrophy, primary.integrated_enstrophy),
            (reconstructed.integrated_stretching, primary.integrated_stretching),
            (reconstructed.integrated_palinstrophy, primary.integrated_palinstrophy),
            (reconstructed.kinetic_relative_residual, primary.kinetic_relative_residual),
            (
                reconstructed.enstrophy_relative_residual,
                primary.enstrophy_relative_residual,
            ),
        )
        if any(
            _relative_error(reconstructed_value, primary_value) > SCALAR_RELATIVE_TOLERANCE
            for reconstructed_value, primary_value in scalar_pairs
        ):
            raise IndependentVerificationError("independent balance-prefix arithmetic mismatch")


def audit_run_archive(archive: IndependentRunArchive) -> None:
    payload = archive.manifest.payload
    grid_size, time_step, step_count, stride = _configuration(
        payload.configuration.configuration_id
    )
    configuration = payload.configuration
    mode_count = 2 * configuration.maximum_complete_ball_mode + 1
    bytes_per_state = 3 * mode_count**3 * np.dtype("<c16").itemsize
    preflight = payload.resource_preflight
    expected_preflight = (
        preflight.available_disk_bytes >= 64 * 2**30
        and preflight.available_memory_bytes >= 64 * 2**30
        and preflight.prespawn_process_tree_rss_bytes <= 16 * 2**30
        and 1 <= preflight.requested_workers <= 6
        and 1 <= preflight.effective_workers <= preflight.requested_workers
        and preflight.effective_workers <= 6
    )
    if (
        configuration.grid_size != grid_size
        or configuration.time_step != time_step
        or configuration.step_count != step_count
        or configuration.common_state_stride != stride
        or configuration.maximum_complete_ball_mode != (grid_size - 1) // 3
        or payload.layout.configuration_id != configuration.configuration_id
        or payload.layout.state_shape != (3, mode_count, mode_count, mode_count)
        or payload.layout.bytes_per_state != bytes_per_state
        or payload.layout.completed_state_count != COMMON_STATE_COUNT
        or payload.layout.completed_state_bytes != COMMON_STATE_COUNT * bytes_per_state
        or tuple(item.path for item in payload.files)
        != ("balance-prefixes.jsonl", "native-ledger.jsonl", "states.bin")
        or preflight.passed is not expected_preflight
    ):
        raise IndependentVerificationError("independent numerical configuration changed")
    for sample in archive.samples:
        audit_ledger_primitive(sample)
    expected_prefixes = _recomputed_balance_prefixes(archive.samples, time_step)
    _compare_balance_prefixes(expected_prefixes, archive.balance_prefixes)
    prefixes_passed = all(prefix.passed for prefix in expected_prefixes)
    envelope = payload.envelope
    if not isinstance(envelope, PrimaryCompletedEnvelope):
        raise IndependentVerificationError("independent archive is not completed")
    expected_resolution = (
        all(sample.resolution_passed for sample in archive.samples) and prefixes_passed
    )
    if (
        envelope.balance_prefix_count != step_count // 2
        or envelope.terminal_index != step_count
        or envelope.terminal_time != T_POST
        or envelope.resolution_passed is not expected_resolution
        or envelope.resources.ended_monotonic < envelope.resources.started_monotonic
        or envelope.resources.maximum_rss_bytes > 16 * 2**30
    ):
        raise IndependentVerificationError("independent completed envelope does not reconstruct")
    state_file = archive.directory / "states.bin"
    if state_file.stat().st_size != COMMON_STATE_COUNT * payload.layout.bytes_per_state:
        raise IndependentVerificationError("independent completed state file has wrong size")
    initial_state = _expand_compact_state(archive.compact_state(0), grid_size)
    if sha256(initial_state.tobytes(order="C")).hexdigest() != payload.initial_state_sha256:
        raise IndependentVerificationError("independent initial-state digest mismatch")
    operators = IndependentFourierOperators(grid_size, VISCOSITY, time_step)
    for common_index in range(COMMON_STATE_COUNT):
        payload_bytes = archive.compact_state(common_index)
        native_index = common_index * stride
        row = archive.samples[native_index]
        if row.retained_state_sha256 != sha256(payload_bytes).hexdigest():
            raise IndependentVerificationError("independent retained-state digest mismatch")
        state = _expand_compact_state(payload_bytes, grid_size)
        scalar_error = _diagnostic_scalar_error(operators.diagnostic(state), row)
        if scalar_error > SCALAR_RELATIVE_TOLERANCE:
            raise IndependentVerificationError("independent retained-state diagnostic mismatch")
        endpoint_cfl = operators.cfl(state)
        archived_endpoint_cfl = row.terminal_cfl
        if row.step_index > 0 and (
            archived_endpoint_cfl is None
            or _relative_error(endpoint_cfl, archived_endpoint_cfl) > CFL_RELATIVE_TOLERANCE
        ):
            raise IndependentVerificationError("independent retained-state CFL mismatch")


def _reference_reintegration(archive: IndependentRunArchive) -> ReferenceReintegrationAudit:
    payload = archive.manifest.payload
    if payload.configuration.configuration_id != "n96-h2":
        raise IndependentVerificationError("independent reference run is not N96/h2")
    operators = IndependentFourierOperators(96, VISCOSITY, 0.0000625)
    state = _expand_compact_state(archive.compact_state(0), 96)
    maximum_scalar_error = 0.0
    maximum_state_error = 0.0
    maximum_cfl_error = 0.0
    common_count = 0
    for step_index, row in enumerate(archive.samples):
        cfl_errors: tuple[Scalar, ...]
        if step_index == 0:
            maximum_cfl = 0.0
            cfl_errors = (_relative_error(maximum_cfl, row.maximum_stage_cfl),)
            if row.rk_stage_cfl_values is not None or row.terminal_cfl is not None:
                raise IndependentVerificationError("independent initial CFL shape mismatch")
        else:
            state, stages = operators.ifrk4_step(state)
            stage_cfl_values = tuple(operators.cfl(candidate) for candidate in stages)
            terminal_cfl = operators.cfl(state)
            maximum_cfl = max(*stage_cfl_values, terminal_cfl)
            if row.rk_stage_cfl_values is None or row.terminal_cfl is None:
                raise IndependentVerificationError("independent native CFL tuple is absent")
            cfl_errors = (
                *(
                    _relative_error(independent, primary)
                    for independent, primary in zip(
                        stage_cfl_values,
                        row.rk_stage_cfl_values,
                        strict=True,
                    )
                ),
                _relative_error(terminal_cfl, row.terminal_cfl),
                _relative_error(maximum_cfl, row.maximum_stage_cfl),
            )
        diagnostic = operators.diagnostic(state)
        maximum_scalar_error = max(
            maximum_scalar_error,
            _diagnostic_scalar_error(diagnostic, row),
        )
        maximum_cfl_error = max(
            maximum_cfl_error,
            *cfl_errors,
        )
        if step_index % payload.configuration.common_state_stride == 0:
            archived_compact = np.frombuffer(
                archive.compact_state(common_count), dtype=np.dtype("<c16")
            )
            integrated_compact = np.frombuffer(_compact_state(state, 96), dtype=np.dtype("<c16"))
            maximum_state_error = max(
                maximum_state_error,
                _state_relative_error(integrated_compact, archived_compact),
            )
            common_count += 1
    passed = (
        len(archive.samples) == 1921
        and common_count == COMMON_STATE_COUNT
        and maximum_scalar_error <= SCALAR_RELATIVE_TOLERANCE
        and maximum_state_error <= STATE_RELATIVE_TOLERANCE
        and maximum_cfl_error <= CFL_RELATIVE_TOLERANCE
    )
    return ReferenceReintegrationAudit(
        role=payload.role,
        native_sample_count=len(archive.samples),
        common_state_count=common_count,
        maximum_scalar_relative_error=maximum_scalar_error,
        maximum_state_relative_error=maximum_state_error,
        maximum_cfl_relative_error=maximum_cfl_error,
        passed=passed,
    )


def _sample_at_time(
    samples: LedgerSeries,
    configuration_id: Identifier,
    physical_time: NonnegativeScalar,
) -> PrimaryLedgerRow:
    _grid, time_step, _steps, _stride = _configuration(configuration_id)
    index = round(physical_time / time_step)
    if index >= len(samples) or samples[index].physical_time != physical_time:
        raise IndependentVerificationError("independent aggregate time is not a native endpoint")
    return samples[index]


def _simpson_integral(
    samples: LedgerSeries,
    configuration_id: Identifier,
    physical_time: NonnegativeScalar,
    selector: Callable[[PrimaryLedgerRow], Scalar],
    start_time: NonnegativeScalar = 0.0,
) -> Scalar:
    _grid, time_step, _steps, _stride = _configuration(configuration_id)
    start = round(start_time / time_step)
    end = round(physical_time / time_step)
    if (
        start < 0
        or end >= len(samples)
        or end <= start
        or (end - start) % 2
        or samples[start].physical_time != start_time
        or samples[end].physical_time != physical_time
    ):
        raise IndependentVerificationError("independent Simpson interval changed")
    values = tuple(selector(sample) for sample in samples[start : end + 1])
    return composite_simpson_prefixes(values, time_step)[-1]


def _analysis_anchor(event_time: NonnegativeScalar) -> NonnegativeScalar:
    quotient = event_time / COMMON_STEP
    nearest = round(quotient)
    if event_time == nearest * COMMON_STEP:
        return event_time
    return (int(np.floor(quotient)) + 1) * COMMON_STEP


def _decomposition(
    configuration_id: Identifier,
    initial: LedgerSeries,
    fifth: LedgerSeries,
    physical_time: NonnegativeScalar,
) -> PrimaryDecomposition:
    initial_endpoint = _sample_at_time(initial, configuration_id, physical_time)
    fifth_endpoint = _sample_at_time(fifth, configuration_id, physical_time)
    enstrophy_difference = fifth_endpoint.enstrophy - initial_endpoint.enstrophy
    initial_difference = fifth[0].enstrophy - initial[0].enstrophy
    stretching = _simpson_integral(
        fifth,
        configuration_id,
        physical_time,
        lambda sample: sample.signed_stretching,
    ) - _simpson_integral(
        initial,
        configuration_id,
        physical_time,
        lambda sample: sample.signed_stretching,
    )
    viscous = -VISCOSITY * (
        _simpson_integral(
            fifth,
            configuration_id,
            physical_time,
            lambda sample: sample.palinstrophy,
        )
        - _simpson_integral(
            initial,
            configuration_id,
            physical_time,
            lambda sample: sample.palinstrophy,
        )
    )
    residual = abs(enstrophy_difference - initial_difference - stretching - viscous) / max(
        abs(enstrophy_difference),
        abs(initial_difference),
        abs(stretching),
        abs(viscous),
        1.0e-14,
    )
    return PrimaryDecomposition(
        configuration_id=configuration_id,
        physical_time=physical_time,
        enstrophy_difference=enstrophy_difference,
        initial_enstrophy_difference=initial_difference,
        integrated_stretching_difference=stretching,
        integrated_viscous_difference=viscous,
        relative_residual=residual,
        passed=residual <= BALANCE_TOLERANCE,
    )


def _required_chi(sample: PrimaryLedgerRow) -> tuple[Scalar, Scalar]:
    if sample.chi_cancellation is None or sample.chi_magnitude is None:
        raise IndependentVerificationError("independent required chi diagnostic is undefined")
    return sample.chi_cancellation, sample.chi_magnitude


def _chi_summary(
    configuration_id: Identifier,
    initial: LedgerSeries,
    fifth: LedgerSeries,
    anchor: NonnegativeScalar,
    decay: NonnegativeScalar,
) -> PrimaryChiSummary:
    cancellation: list[Scalar] = []
    magnitude: list[Scalar] = []
    for physical_time in (EVENT_START, anchor, decay):
        initial_chi = _required_chi(_sample_at_time(initial, configuration_id, physical_time))
        fifth_chi = _required_chi(_sample_at_time(fifth, configuration_id, physical_time))
        cancellation.append(fifth_chi[0] - initial_chi[0])
        magnitude.append(initial_chi[1] - fifth_chi[1])
    _grid, time_step, _steps, _stride = _configuration(configuration_id)
    start_index = round(EVENT_START / time_step)
    end_index = round(anchor / time_step)
    cancellation_series: list[Scalar] = []
    magnitude_series: list[Scalar] = []
    for index in range(start_index, end_index + 1):
        initial_chi = _required_chi(initial[index])
        fifth_chi = _required_chi(fifth[index])
        cancellation_series.append(fifth_chi[0] - initial_chi[0])
        magnitude_series.append(initial_chi[1] - fifth_chi[1])
    duration = anchor - EVENT_START
    if duration <= 0.0 or (end_index - start_index) % 2:
        raise IndependentVerificationError("independent chi-average interval changed")
    mean_cancellation = composite_simpson_prefixes(cancellation_series, time_step)[-1] / duration
    mean_magnitude = composite_simpson_prefixes(magnitude_series, time_step)[-1] / duration
    return PrimaryChiSummary(
        configuration_id=configuration_id,
        cancellation_contrast_at_fixed=cancellation[0],
        cancellation_contrast_at_anchor=cancellation[1],
        cancellation_contrast_at_decay=cancellation[2],
        magnitude_contrast_at_fixed=magnitude[0],
        magnitude_contrast_at_anchor=magnitude[1],
        magnitude_contrast_at_decay=magnitude[2],
        mean_cancellation_contrast=mean_cancellation,
        mean_magnitude_contrast=mean_magnitude,
        mean_difference=mean_cancellation - mean_magnitude,
    )


def _first_chi_failure(
    archives: RunArchiveMap,
    anchor: NonnegativeScalar,
    decay: NonnegativeScalar,
) -> PrimaryChiFailure | None:
    for configuration_id, _grid, _label, time_step in CONFIGURATIONS:
        start_index = round(EVENT_START / time_step)
        anchor_index = round(anchor / time_step)
        decay_index = round(decay / time_step)
        required_indices = (*range(start_index, anchor_index + 1), decay_index)
        for role in FIELD_ROLES:
            samples = archives[(configuration_id, role)].samples
            for step_index in required_indices:
                sample = samples[step_index]
                quantities: tuple[
                    tuple[Literal["chi_cancellation", "chi_magnitude"], Scalar | None],
                    ...,
                ] = (
                    ("chi_cancellation", sample.chi_cancellation),
                    ("chi_magnitude", sample.chi_magnitude),
                )
                for quantity, value in quantities:
                    if value is None:
                        return PrimaryChiFailure(
                            configuration_id=configuration_id,
                            role=role,
                            step_index=step_index,
                            quantity=quantity,
                        )
    return None


def _refinement_values(values: dict[Identifier, Scalar]) -> PrimaryRefinementValues:
    expected = tuple(configuration_id for configuration_id, *_rest in CONFIGURATIONS)
    if tuple(values) != expected:
        raise IndependentVerificationError("independent refinement values changed order")
    return PrimaryRefinementValues(
        n48_h0=values["n48-h0"],
        n48_h1=values["n48-h1"],
        n48_h2=values["n48-h2"],
        n96_h0=values["n96-h0"],
        n96_h1=values["n96-h1"],
        n96_h2=values["n96-h2"],
    )


def _refinement_row(
    observable: Identifier,
    kind: ObservableKind,
    values: PrimaryRefinementValues,
) -> PrimaryRefinementRow:
    canonical = values.canonical()
    floor = 256.0 * float_info.epsilon * max(1.0, *(abs(value) for value in canonical))
    temporal = max(abs(values.n48_h2 - values.n48_h1), abs(values.n96_h2 - values.n96_h1))
    spatial = max(abs(values.n96_h1 - values.n48_h1), abs(values.n96_h2 - values.n48_h2))
    uncertainty = temporal + spatial + floor
    skips_order = kind in ("chi", "collocation")
    n48_order = skips_order or temporal_order_or_floor(
        (values.n48_h0, values.n48_h1, values.n48_h2), floor
    )
    n96_order = skips_order or temporal_order_or_floor(
        (values.n96_h0, values.n96_h1, values.n96_h2), floor
    )
    if kind in ("chi", "collocation"):
        refinement = spatial <= CHI_SPATIAL_CEILING and temporal <= CHI_TEMPORAL_CEILING
    elif kind == "peak_time":
        uncertainty += 0.0000625
        refinement = uncertainty <= 0.0005
    else:
        scale = max(abs(values.n96_h2), floor)
        refinement = (
            spatial / scale <= SPATIAL_RELATIVE_CEILING
            and temporal / scale <= TEMPORAL_RELATIVE_CEILING
        )
    return PrimaryRefinementRow(
        observable=observable,
        kind=kind,
        values=values,
        roundoff_floor=floor,
        temporal_difference=temporal,
        spatial_difference=spatial,
        uncertainty=uncertainty,
        n48_order_or_floor_passed=n48_order,
        n96_order_or_floor_passed=n96_order,
        refinement_ceiling_passed=refinement,
        passed=n48_order and n96_order and refinement,
    )


def _shared_comparison(
    n48_payload: BinaryPayload,
    n96_h1_payload: BinaryPayload,
    n96_h2_payload: BinaryPayload,
) -> PrimarySharedComparison:
    n48 = np.frombuffer(n48_payload, dtype=np.dtype("<c16")).reshape((3, 31, 31, 31))
    n96_h1 = np.frombuffer(n96_h1_payload, dtype=np.dtype("<c16")).reshape((3, 63, 63, 63))
    n96_h2 = np.frombuffer(n96_h2_payload, dtype=np.dtype("<c16")).reshape((3, 63, 63, 63))

    def compact_curl(field: ComplexField, maximum_mode: PositiveIndex) -> ComplexField:
        modes = np.arange(-maximum_mode, maximum_mode + 1, dtype=np.float64)
        kx, ky, kz = np.meshgrid(modes, modes, modes, indexing="ij")
        factor = 2j * pi
        return np.stack(
            (
                factor * (ky * field[2] - kz * field[1]),
                factor * (kz * field[0] - kx * field[2]),
                factor * (kx * field[1] - ky * field[0]),
            )
        )

    omega_48 = compact_curl(n48, 15)
    omega_96_h1 = compact_curl(n96_h1, 31)
    omega_96_h2 = compact_curl(n96_h2, 31)
    shared_96 = omega_96_h2[:, 16:47, 16:47, 16:47]
    spatial_core = sqrt(
        float(np.sum(np.abs(shared_96 - omega_48) ** 2))
        / max(float(np.sum(np.abs(shared_96) ** 2)), DENOMINATOR_FLOOR)
    )
    temporal_core = sqrt(
        float(np.sum(np.abs(omega_96_h2 - omega_96_h1) ** 2))
        / max(float(np.sum(np.abs(omega_96_h2) ** 2)), DENOMINATOR_FLOOR)
    )
    enstrophy_48 = 0.5 * float(np.sum(np.abs(omega_48) ** 2))
    enstrophy_96_h1 = 0.5 * float(np.sum(np.abs(omega_96_h1) ** 2))
    enstrophy_96_h2 = 0.5 * float(np.sum(np.abs(omega_96_h2) ** 2))
    spatial_enstrophy = _relative_error(enstrophy_96_h2, enstrophy_48)
    temporal_enstrophy = _relative_error(enstrophy_96_h2, enstrophy_96_h1)
    passed = all(
        value <= SHARED_STATE_TOLERANCE
        for value in (spatial_core, temporal_core, spatial_enstrophy, temporal_enstrophy)
    )
    return PrimarySharedComparison(
        spatial_core_relative_error=spatial_core,
        temporal_core_relative_error=temporal_core,
        spatial_enstrophy_relative_error=spatial_enstrophy,
        temporal_enstrophy_relative_error=temporal_enstrophy,
        passed=passed,
    )


def _compare_events(
    expected: tuple[IndependentPeakEvent, ...],
    archived: tuple[PrimaryEventEvaluation, ...],
) -> None:
    configuration_ids = tuple(item[0] for item in CONFIGURATIONS)
    if tuple(item.configuration_id for item in archived) != configuration_ids:
        raise IndependentVerificationError("independent event coverage changed")
    for independent, evaluation in zip(expected, archived, strict=True):
        _compare_event(independent, evaluation)


def _compare_event(
    independent: IndependentPeakEvent,
    evaluation: PrimaryEventEvaluation,
) -> None:
    primary = evaluation.event
    if not evaluation.passed or primary is None or evaluation.failure is not None:
        raise IndependentVerificationError("independent qualified event is absent")
    if (
        independent.left_index != primary.left_index
        or independent.right_index != primary.right_index
        or abs(independent.peak_time - primary.peak_time) > EVENT_TIME_ABSOLUTE_TOLERANCE
        or _relative_error(independent.peak_enstrophy, primary.peak_enstrophy)
        > EVENT_ENSTROPHY_RELATIVE_TOLERANCE
        or _relative_error(independent.derivative_margin, primary.derivative_margin)
        > SCALAR_RELATIVE_TOLERANCE
        or _relative_error(independent.root, primary.root) > SCALAR_RELATIVE_TOLERANCE
        or _relative_error(independent.second_derivative, primary.second_derivative)
        > SCALAR_RELATIVE_TOLERANCE
    ):
        raise IndependentVerificationError("independent Hermite event mismatch")


def _compare_decomposition(
    expected: PrimaryDecomposition,
    archived: PrimaryDecomposition,
) -> None:
    if (
        expected.configuration_id != archived.configuration_id
        or expected.physical_time != archived.physical_time
        or expected.passed is not archived.passed
    ):
        raise IndependentVerificationError("independent decomposition shape mismatch")
    pairs = (
        (expected.enstrophy_difference, archived.enstrophy_difference),
        (expected.initial_enstrophy_difference, archived.initial_enstrophy_difference),
        (
            expected.integrated_stretching_difference,
            archived.integrated_stretching_difference,
        ),
        (expected.integrated_viscous_difference, archived.integrated_viscous_difference),
        (expected.relative_residual, archived.relative_residual),
    )
    if any(_relative_error(left, right) > SCALAR_RELATIVE_TOLERANCE for left, right in pairs):
        raise IndependentVerificationError("independent decomposition arithmetic mismatch")


def _compare_chi(expected: PrimaryChiSummary, archived: PrimaryChiSummary) -> None:
    if expected.configuration_id != archived.configuration_id:
        raise IndependentVerificationError("independent chi-summary configuration mismatch")
    pairs = (
        (expected.cancellation_contrast_at_fixed, archived.cancellation_contrast_at_fixed),
        (expected.cancellation_contrast_at_anchor, archived.cancellation_contrast_at_anchor),
        (expected.cancellation_contrast_at_decay, archived.cancellation_contrast_at_decay),
        (expected.magnitude_contrast_at_fixed, archived.magnitude_contrast_at_fixed),
        (expected.magnitude_contrast_at_anchor, archived.magnitude_contrast_at_anchor),
        (expected.magnitude_contrast_at_decay, archived.magnitude_contrast_at_decay),
        (expected.mean_cancellation_contrast, archived.mean_cancellation_contrast),
        (expected.mean_magnitude_contrast, archived.mean_magnitude_contrast),
        (expected.mean_difference, archived.mean_difference),
    )
    if any(_relative_error(left, right) > SCALAR_RELATIVE_TOLERANCE for left, right in pairs):
        raise IndependentVerificationError("independent chi-summary arithmetic mismatch")


def _compare_refinement(
    expected: PrimaryRefinementRow,
    archived: PrimaryRefinementRow,
) -> None:
    if (
        expected.observable != archived.observable
        or expected.kind != archived.kind
        or expected.n48_order_or_floor_passed is not archived.n48_order_or_floor_passed
        or expected.n96_order_or_floor_passed is not archived.n96_order_or_floor_passed
        or expected.refinement_ceiling_passed is not archived.refinement_ceiling_passed
        or expected.passed is not archived.passed
    ):
        raise IndependentVerificationError("independent refinement classification mismatch")
    pairs = (
        *zip(expected.values.canonical(), archived.values.canonical(), strict=True),
        (expected.roundoff_floor, archived.roundoff_floor),
        (expected.temporal_difference, archived.temporal_difference),
        (expected.spatial_difference, archived.spatial_difference),
        (expected.uncertainty, archived.uncertainty),
    )
    if any(_relative_error(left, right) > SCALAR_RELATIVE_TOLERANCE for left, right in pairs):
        raise IndependentVerificationError("independent refinement arithmetic mismatch")


def _compare_shared(
    expected: PrimarySharedAtTime,
    archived: PrimarySharedAtTime,
) -> None:
    if (
        expected.role != archived.role
        or expected.common_index != archived.common_index
        or expected.physical_time != archived.physical_time
        or expected.comparison.passed is not archived.comparison.passed
    ):
        raise IndependentVerificationError("independent shared-state shape mismatch")
    pairs = (
        (
            expected.comparison.spatial_core_relative_error,
            archived.comparison.spatial_core_relative_error,
        ),
        (
            expected.comparison.temporal_core_relative_error,
            archived.comparison.temporal_core_relative_error,
        ),
        (
            expected.comparison.spatial_enstrophy_relative_error,
            archived.comparison.spatial_enstrophy_relative_error,
        ),
        (
            expected.comparison.temporal_enstrophy_relative_error,
            archived.comparison.temporal_enstrophy_relative_error,
        ),
    )
    if any(_relative_error(left, right) > SCALAR_RELATIVE_TOLERANCE for left, right in pairs):
        raise IndependentVerificationError("independent shared-state arithmetic mismatch")


def _decision_status(
    completed: bool,
    resolution: bool,
    event_passed: bool,
    scientific_signs: bool,
) -> ReconstructedStatus:
    if not completed or not resolution:
        return "candidate_resolution_inconclusive"
    if not event_passed or not scientific_signs:
        return "candidate_scientific_failed"
    return "candidate_scientific_passed"


def _compare_decision(
    report: PrimaryCampaignReport,
    resolution: bool,
    event_passed: bool,
    scientific_signs: bool,
) -> ReconstructedStatus:
    completed = all(
        isinstance(manifest.payload.envelope, PrimaryCompletedEnvelope)
        for manifest in report.run_manifests
    )
    status = _decision_status(completed, resolution, event_passed, scientific_signs)
    decision = report.decision
    if (
        decision is None
        or decision.all_runs_completed is not completed
        or decision.resolution_passed is not resolution
        or decision.event_passed is not event_passed
        or decision.scientific_signs_passed is not scientific_signs
        or decision.public_reintegration_passed is not report.public_reintegration_passed
        or decision.status != status
        or report.all_runs_completed is not completed
        or report.all_run_resolution_gates_passed is not resolution
    ):
        raise IndependentVerificationError("independent campaign status mismatch")
    return status


def audit_scientific_aggregate(
    report: PrimaryCampaignReport,
    archives: RunArchiveMap,
) -> IndependentAggregateAudit:
    event_results: list[IndependentPeakEvent | None] = []
    for configuration_id, _grid, _label, time_step in CONFIGURATIONS:
        series = archives[(configuration_id, FIELD_ROLES[1])].samples
        points = tuple(
            IndependentPeakPoint(
                step_index=sample.step_index,
                physical_time=sample.physical_time,
                enstrophy=sample.enstrophy,
                stretching=sample.signed_stretching,
                palinstrophy=sample.palinstrophy,
            )
            for sample in series
        )
        try:
            event_results.append(solve_hermite_event(points, time_step))
        except IndependentVerificationError:
            event_results.append(None)
    archived_event_shape = tuple(item.configuration_id for item in report.event_evaluations)
    if archived_event_shape != tuple(item[0] for item in CONFIGURATIONS):
        raise IndependentVerificationError("independent event-evaluation coverage changed")
    for expected, archived in zip(event_results, report.event_evaluations, strict=True):
        if archived.passed is not (expected is not None):
            raise IndependentVerificationError("independent event classification mismatch")
        if expected is None:
            if archived.event is not None or archived.failure is None:
                raise IndependentVerificationError("independent failed-event shape mismatch")
        else:
            _compare_event(expected, archived)
    run_resolution = all(
        isinstance(manifest.payload.envelope, PrimaryCompletedEnvelope)
        and manifest.payload.envelope.resolution_passed
        for manifest in report.run_manifests
    )
    event_passed = all(event is not None for event in event_results)
    if not event_passed:
        if report.aggregate is not None:
            raise IndependentVerificationError(
                "independent failed event unexpectedly has aggregate"
            )
        status = _compare_decision(report, run_resolution, False, False)
        return IndependentAggregateAudit(
            event_evaluation_count=6,
            qualified_event_count=sum(event is not None for event in event_results),
            observable_count=0,
            decomposition_count=0,
            chi_summary_count=0,
            shared_state_count=0,
            archived_aggregate_sha256=None,
            recomputed_aggregate_sha256=None,
            reconstructed_status=status,
            comparisons_passed=True,
        )
    events = tuple(event for event in event_results if event is not None)
    _compare_events(events, report.event_evaluations)
    aggregate = report.aggregate
    if aggregate is None:
        raise IndependentVerificationError("independent qualified events lack aggregate")
    reference_anchor = _analysis_anchor(events[-1].peak_time)
    reference_decay = reference_anchor + DECAY_INTERVAL
    if (
        aggregate.reference_anchor != reference_anchor
        or aggregate.reference_decay_time != reference_decay
        or reference_decay > T_POST
    ):
        raise IndependentVerificationError("independent reference anchor or decay mismatch")

    observable_values: dict[Identifier, tuple[ObservableKind, dict[Identifier, Scalar]]] = {}

    def add_observable(
        name: Identifier,
        kind: ObservableKind,
        configuration_id: Identifier,
        value: Scalar,
    ) -> None:
        existing = observable_values.setdefault(name, (kind, {}))
        if existing[0] != kind or configuration_id in existing[1]:
            raise IndependentVerificationError("independent observable is duplicated")
        existing[1][configuration_id] = value

    expected_decompositions: list[PrimaryDecomposition] = []
    expected_chi: list[PrimaryChiSummary] = []
    expected_chi_failure = _first_chi_failure(
        archives,
        reference_anchor,
        reference_decay,
    )
    chi_failed = expected_chi_failure is not None
    decay_values: dict[Identifier, Scalar] = {}
    peak_values: dict[Identifier, Scalar] = {}
    for configuration_index, configuration in enumerate(CONFIGURATIONS):
        configuration_id = configuration[0]
        initial = archives[(configuration_id, FIELD_ROLES[0])].samples
        fifth = archives[(configuration_id, FIELD_ROLES[1])].samples
        event = events[configuration_index]
        decay_sample = _sample_at_time(fifth, configuration_id, reference_decay)
        anchor_initial = _sample_at_time(initial, configuration_id, reference_anchor)
        anchor_fifth = _sample_at_time(fifth, configuration_id, reference_anchor)
        terminal_initial = _sample_at_time(initial, configuration_id, T_POST)
        terminal_fifth = _sample_at_time(fifth, configuration_id, T_POST)
        amplification = event.peak_enstrophy / fifth[0].enstrophy
        decay_value = event.peak_enstrophy - decay_sample.enstrophy
        decay_values[configuration_id] = decay_value
        peak_values[configuration_id] = event.peak_enstrophy
        primary_values: tuple[tuple[Identifier, ObservableKind, Scalar], ...] = (
            ("peak-time", "peak_time", event.peak_time),
            ("peak-enstrophy", "smooth", event.peak_enstrophy),
            ("peak-amplification", "smooth", amplification),
            ("postpeak-decay", "smooth", decay_value),
            (
                "anchor-enstrophy-advantage",
                "smooth",
                anchor_fifth.enstrophy - anchor_initial.enstrophy,
            ),
            (
                "terminal-enstrophy-advantage",
                "smooth",
                terminal_fifth.enstrophy - terminal_initial.enstrophy,
            ),
        )
        for name, kind, value in primary_values:
            add_observable(name, kind, configuration_id, value)
        for role_name, series in (("initial", initial), ("fifth", fifth)):
            for label, physical_time in (("fixed", EVENT_START), ("terminal", T_POST)):
                sample = _sample_at_time(series, configuration_id, physical_time)
                primitives = (
                    ("kinetic-energy", sample.kinetic_energy),
                    ("enstrophy", sample.enstrophy),
                    ("helicity", sample.helicity),
                    ("palinstrophy", sample.palinstrophy),
                    ("stretching", sample.signed_stretching),
                )
                for primitive, value in primitives:
                    add_observable(
                        f"{role_name}-{primitive}-{label}",
                        "smooth",
                        configuration_id,
                        value,
                    )
        for label, physical_time in (
            ("fixed", EVENT_START),
            ("anchor", reference_anchor),
            ("decay", reference_decay),
            ("terminal", T_POST),
        ):
            decomposition = _decomposition(configuration_id, initial, fifth, physical_time)
            expected_decompositions.append(decomposition)
            for term, value in (
                ("stretching", decomposition.integrated_stretching_difference),
                ("viscous", decomposition.integrated_viscous_difference),
                ("enstrophy", decomposition.enstrophy_difference),
            ):
                add_observable(f"decomposition-{term}-{label}", "smooth", configuration_id, value)
        if not chi_failed:
            chi = _chi_summary(
                configuration_id,
                initial,
                fifth,
                reference_anchor,
                reference_decay,
            )
            expected_chi.append(chi)
            chi_values = (
                ("chi-cancel-fixed", chi.cancellation_contrast_at_fixed),
                ("chi-cancel-anchor", chi.cancellation_contrast_at_anchor),
                ("chi-cancel-decay", chi.cancellation_contrast_at_decay),
                ("chi-magnitude-fixed", chi.magnitude_contrast_at_fixed),
                ("chi-magnitude-anchor", chi.magnitude_contrast_at_anchor),
                ("chi-magnitude-decay", chi.magnitude_contrast_at_decay),
                ("chi-cancel-mean", chi.mean_cancellation_contrast),
                ("chi-magnitude-mean", chi.mean_magnitude_contrast),
                ("chi-mean-difference", chi.mean_difference),
            )
            for name, value in chi_values:
                add_observable(name, "chi", configuration_id, value)
    if chi_failed:
        for name in tuple(observable_values):
            if name.startswith("chi-"):
                del observable_values[name]
    expected_rows = tuple(
        _refinement_row(name, kind, _refinement_values(values))
        for name, (kind, values) in observable_values.items()
    )
    if len(expected_rows) != len(aggregate.refinement_rows):
        raise IndependentVerificationError("independent refinement row count mismatch")
    for expected_row, archived_row in zip(expected_rows, aggregate.refinement_rows, strict=True):
        _compare_refinement(expected_row, archived_row)
    if len(expected_decompositions) != len(aggregate.decompositions):
        raise IndependentVerificationError("independent decomposition count mismatch")
    for expected_decomposition, archived_decomposition in zip(
        expected_decompositions, aggregate.decompositions, strict=True
    ):
        _compare_decomposition(expected_decomposition, archived_decomposition)
    if chi_failed:
        if aggregate.chi_failure != expected_chi_failure or aggregate.chi_summaries:
            raise IndependentVerificationError("independent undefined-chi classification mismatch")
    else:
        if aggregate.chi_failure is not None or len(aggregate.chi_summaries) != 6:
            raise IndependentVerificationError("independent chi-summary coverage mismatch")
        for expected_summary, archived_summary in zip(
            expected_chi, aggregate.chi_summaries, strict=True
        ):
            _compare_chi(expected_summary, archived_summary)
    row_by_name = {row.observable: row for row in expected_rows}
    peak_uncertainty = row_by_name["peak-enstrophy"].uncertainty
    expected_interiority: list[PrimaryPeakInteriority] = []
    for configuration_index, configuration in enumerate(CONFIGURATIONS):
        configuration_id = configuration[0]
        series = archives[(configuration_id, FIELD_ROLES[1])].samples
        event = events[configuration_index]
        maximum = max(sample.enstrophy for sample in series)
        earliest = next(sample.step_index for sample in series if sample.enstrophy == maximum)
        bracket_contains = (
            event.peak_time > EVENT_START
            and series[event.right_index].physical_time <= EVENT_RIGHT_CEILING
            and earliest in (event.left_index, event.right_index)
        )
        competitors = all(
            event.peak_enstrophy - sample.enstrophy > peak_uncertainty
            for sample in series
            if sample.step_index not in (event.left_index, event.right_index)
        )
        expected_interiority.append(
            PrimaryPeakInteriority(
                configuration_id=configuration_id,
                earliest_global_maximum_index=earliest,
                event_bracket_contains_global_maximum=bracket_contains,
                every_competing_sample_separated=competitors,
                passed=bracket_contains and competitors,
            )
        )
    if tuple(expected_interiority) != aggregate.peak_interiority:
        raise IndependentVerificationError("independent peak-interiority mismatch")
    expected_shared: list[PrimarySharedAtTime] = []
    for role in FIELD_ROLES:
        n48 = archives[("n48-h2", role)]
        n96_h1 = archives[("n96-h1", role)]
        n96_h2 = archives[("n96-h2", role)]
        for common_index in range(COMMON_STATE_COUNT):
            expected_shared.append(
                PrimarySharedAtTime(
                    role=role,
                    common_index=common_index,
                    physical_time=common_index * COMMON_STEP,
                    comparison=_shared_comparison(
                        n48.compact_state(common_index),
                        n96_h1.compact_state(common_index),
                        n96_h2.compact_state(common_index),
                    ),
                )
            )
    if len(expected_shared) != len(aggregate.shared_states):
        raise IndependentVerificationError("independent shared-state count mismatch")
    for expected_state, archived_state in zip(
        expected_shared, aggregate.shared_states, strict=True
    ):
        _compare_shared(expected_state, archived_state)
    decay_uncertainty = row_by_name["postpeak-decay"].uncertainty
    decay_passed = all(
        decay_values[configuration_id] > decay_uncertainty
        and decay_values[configuration_id] >= 1.0e-3 * peak_values[configuration_id]
        for configuration_id, *_rest in CONFIGURATIONS
    )

    def every_above(name: Identifier, threshold: Scalar = 0.0) -> bool:
        row = row_by_name[name]
        return all(value - threshold > row.uncertainty for value in row.values.canonical())

    def every_below(name: Identifier) -> bool:
        row = row_by_name[name]
        return all(value < -row.uncertainty for value in row.values.canonical())

    amplification_passed = every_above("peak-amplification", 1.0)
    sign_checks = [
        every_above("anchor-enstrophy-advantage"),
        every_above("terminal-enstrophy-advantage"),
    ]
    for label in ("fixed", "anchor", "decay", "terminal"):
        sign_checks.extend(
            (
                every_above(f"decomposition-stretching-{label}"),
                every_below(f"decomposition-viscous-{label}"),
                every_above(f"decomposition-enstrophy-{label}"),
            )
        )
    if chi_failed:
        sign_checks.append(False)
    else:
        sign_checks.extend(
            every_above(name)
            for name in (
                "chi-cancel-fixed",
                "chi-cancel-anchor",
                "chi-cancel-decay",
                "chi-magnitude-fixed",
                "chi-magnitude-anchor",
                "chi-magnitude-decay",
                "chi-cancel-mean",
                "chi-magnitude-mean",
                "chi-mean-difference",
            )
        )
    scientific_signs = all(sign_checks)
    peak_interiority_passed = all(item.passed for item in expected_interiority)
    if (
        aggregate.peak_interiority_passed is not peak_interiority_passed
        or aggregate.amplification_passed is not amplification_passed
        or aggregate.decay_passed is not decay_passed
        or aggregate.scientific_signs_passed is not scientific_signs
    ):
        raise IndependentVerificationError("independent aggregate conjunction mismatch")
    aggregate_resolution = (
        all(row.passed for row in expected_rows)
        and all(item.passed for item in expected_decompositions)
        and all(item.comparison.passed for item in expected_shared)
    )
    resolution = run_resolution and aggregate_resolution
    final_scientific = (
        peak_interiority_passed and amplification_passed and decay_passed and scientific_signs
    )
    status = _compare_decision(report, resolution, True, final_scientific)
    reconstructed_aggregate = PrimaryScientificAggregate(
        reference_anchor=reference_anchor,
        reference_decay_time=reference_decay,
        peak_interiority=tuple(expected_interiority),
        decompositions=tuple(expected_decompositions),
        chi_summaries=tuple(expected_chi),
        chi_failure=expected_chi_failure,
        refinement_rows=expected_rows,
        shared_states=tuple(expected_shared),
        peak_interiority_passed=peak_interiority_passed,
        amplification_passed=amplification_passed,
        decay_passed=decay_passed,
        scientific_signs_passed=scientific_signs,
    )
    return IndependentAggregateAudit(
        event_evaluation_count=6,
        qualified_event_count=6,
        observable_count=len(expected_rows),
        decomposition_count=len(expected_decompositions),
        chi_summary_count=len(expected_chi),
        shared_state_count=len(expected_shared),
        archived_aggregate_sha256=sha256(aggregate.model_dump_json().encode("utf-8")).hexdigest(),
        recomputed_aggregate_sha256=sha256(
            reconstructed_aggregate.model_dump_json().encode("utf-8")
        ).hexdigest(),
        reconstructed_status=status,
        comparisons_passed=True,
    )


def _available_memory_bytes() -> Index:
    values: dict[str, int] = {}
    for line in Path("/proc/meminfo").read_text(encoding="utf-8").splitlines():
        key, raw = line.split(":", maxsplit=1)
        values[key] = int(raw.strip().split()[0]) * 1024
    if "MemAvailable" not in values:
        raise IndependentVerificationError("MemAvailable is absent from /proc/meminfo")
    return values["MemAvailable"]


def _process_rss_bytes() -> Index:
    for line in Path("/proc/self/status").read_text(encoding="utf-8").splitlines():
        if line.startswith("VmRSS:"):
            return int(line.split(":", maxsplit=1)[1].strip().split()[0]) * 1024
    raise IndependentVerificationError("VmRSS is absent from /proc/self/status")


def capture_independent_resource_preflight(
    output_parent: EvidencePath,
) -> IndependentResourcePreflight:
    available_disk = shutil.disk_usage(output_parent).free
    available_memory = _available_memory_bytes()
    process_rss = _process_rss_bytes()
    passed = (
        available_disk >= DISK_PREFLIGHT_MINIMUM_BYTES
        and available_memory >= MEMORY_PREFLIGHT_MINIMUM_BYTES
        and process_rss <= PROCESS_RSS_MAXIMUM_BYTES
    )
    return IndependentResourcePreflight(
        available_disk_bytes=available_disk,
        available_memory_bytes=available_memory,
        prespawn_process_rss_bytes=process_rss,
        requested_workers=1,
        effective_workers=1 if passed else 0,
        process_id=os.getpid(),
        measured_monotonic=monotonic(),
        passed=passed,
    )


def recapture_source_authorization(
    expected: PrimarySourceAuthorization,
    allowed_untracked_roots: tuple[EvidencePath, ...] = (),
) -> PrimarySourceAuthorization:
    repository_root = Path(__file__).resolve().parents[3]
    completed = subprocess.run(
        ("git", "-C", str(repository_root), "rev-parse", "HEAD"),
        check=False,
        capture_output=True,
        text=True,
    )
    head_commit = completed.stdout.strip()
    if completed.returncode != 0 or len(head_commit) != 40:
        raise IndependentVerificationError("independent source HEAD cannot be reconstructed")
    tracked = subprocess.run(
        ("git", "-C", str(repository_root), "diff", "--quiet", "HEAD", "--"),
        check=False,
        capture_output=True,
    )
    if tracked.returncode != 0:
        raise IndependentVerificationError("independent tracked source state changed")
    tracked_sources = subprocess.run(
        (
            "git",
            "-C",
            str(repository_root),
            "ls-files",
            "--error-unmatch",
            *(item.path for item in expected.files),
        ),
        check=False,
        capture_output=True,
    )
    if tracked_sources.returncode != 0:
        raise IndependentVerificationError("independent source closure is not committed")
    status = subprocess.run(
        (
            "git",
            "-C",
            str(repository_root),
            "status",
            "--porcelain=v1",
            "-z",
            "--untracked-files=all",
        ),
        check=False,
        capture_output=True,
    )
    if status.returncode != 0:
        raise IndependentVerificationError("independent source status cannot be reconstructed")
    allowed_relative_roots = tuple(
        str(path.resolve().relative_to(repository_root.resolve()))
        for path in allowed_untracked_roots
        if path.resolve().is_relative_to(repository_root.resolve())
    )
    for raw_record in status.stdout.split(b"\0"):
        if not raw_record:
            continue
        record = raw_record.decode("utf-8")
        if not record.startswith("?? "):
            raise IndependentVerificationError("independent committed source state changed")
        changed_path = record[3:]
        if not any(
            changed_path == allowed or changed_path.startswith(f"{allowed}/")
            for allowed in allowed_relative_roots
        ):
            raise IndependentVerificationError("independent untracked source state changed")
    authorization = PrimarySourceAuthorization(
        head_commit=head_commit,
        git_status_porcelain="",
        files=tuple(
            PrimaryAuthorizedSourceFile(
                path=item.path,
                sha256=_sha256_file(repository_root / item.path),
            )
            for item in expected.files
        ),
    )
    if authorization != expected:
        raise IndependentVerificationError("independent source snapshot changed")
    return authorization


def build_independent_attempt_marker(
    checkpoint: EvidencePath,
    command: tuple[NonblankText, ...],
    resource_preflight: IndependentResourcePreflight,
    started_monotonic: NonnegativeScalar,
) -> IndependentAttemptMarker:
    if not resource_preflight.passed:
        raise IndependentVerificationError("independent resource preflight failed")
    expected_thread_values = tuple("1" for _name in NUMERICAL_THREAD_ENVIRONMENT)
    if (
        NUMPY_IMPORTED_BEFORE_PACKAGE
        or NUMERICAL_THREAD_VALUES_BEFORE_PACKAGE_NUMPY != expected_thread_values
    ):
        raise IndependentVerificationError("independent numerical bootstrap changed")
    index = _load_artifact_index(checkpoint)
    attempt_path = checkpoint / "attempt.json"
    report_path = checkpoint / "campaign-report.json"
    primary_attempt = PrimaryAttemptMarker.model_validate_json(
        attempt_path.read_bytes(), strict=True
    )
    report = PrimaryCampaignReport.model_validate_json(report_path.read_bytes(), strict=True)
    attempt_digest = _sha256_file(attempt_path)
    source_authorization = recapture_source_authorization(primary_attempt.source_authorization)
    if (
        primary_attempt.mode != "run"
        or report.mode != "run"
        or report.input_checkpoint_tree_sha256 is not None
        or report.attempt_marker_sha256 != attempt_digest
        or report.source_authorization_after != source_authorization
        or index.payload.attempt_marker_sha256 != attempt_digest
        or index.payload.campaign_report_sha256 != _sha256_file(report_path)
    ):
        raise IndependentVerificationError("independent input authority changed")
    source_rows = {item.path: item.sha256 for item in source_authorization.files}
    return IndependentAttemptMarker(
        kind="independent_attempt",
        schema_version="g2-post-horizon-independent-attempt-v1",
        plan_sha256=PLAN_SHA256,
        design_sha256=DESIGN_SHA256,
        amendment_sha256=AMENDMENT_SHA256,
        frozen_config_sha256=FROZEN_CONFIG_SHA256,
        source_reconnaissance_result_sha256=SOURCE_RECONNAISSANCE_RESULT_SHA256,
        source_fixed_field_result_sha256=SOURCE_FIXED_FIELD_RESULT_SHA256,
        source_trajectory_diagnostic_sha256=SOURCE_TRAJECTORY_DIAGNOSTIC_SHA256,
        initial_integrated_state_sha256=INITIAL_INTEGRATED_STATE_SHA256,
        fifth_integrated_state_sha256=FIFTH_INTEGRATED_STATE_SHA256,
        input_checkpoint_tree_sha256=index.tree_sha256,
        input_campaign_report_sha256=_sha256_file(report_path),
        input_attempt_marker_sha256=attempt_digest,
        authorized_head_commit=source_authorization.head_commit,
        source_authorization_before=source_authorization,
        verifier_source_sha256=source_rows[
            "src/ns_persistence/experiments/g2_post_horizon_independent_verifier.py"
        ],
        verifier_tests_sha256=source_rows["tests/test_g2_post_horizon_independent_verifier.py"],
        seal_source_sha256=source_rows["src/ns_persistence/experiments/g2_post_horizon_e2_seal.py"],
        seal_tests_sha256=source_rows["tests/test_g2_post_horizon_e2_seal.py"],
        numerical_thread_environment=tuple((name, "1") for name in NUMERICAL_THREAD_ENVIRONMENT),
        command=command,
        resource_preflight=resource_preflight,
        started_monotonic=started_monotonic,
    )


def verify_checkpoint(
    checkpoint: EvidencePath,
    independent_attempt: IndependentAttemptMarker,
    independent_attempt_marker_sha256: Digest,
    allowed_untracked_roots: tuple[EvidencePath, ...],
) -> IndependentVerificationArtifact:
    report, archives, artifact_index = load_all_twelve_archives(checkpoint)
    if (
        independent_attempt.input_checkpoint_tree_sha256 != artifact_index.tree_sha256
        or independent_attempt.input_campaign_report_sha256
        != _sha256_file(checkpoint / "campaign-report.json")
        or independent_attempt.input_attempt_marker_sha256
        != _sha256_file(checkpoint / "attempt.json")
        or independent_attempt.source_authorization_before != report.source_authorization_after
    ):
        raise IndependentVerificationError("independent attempt input binding changed")
    for configuration_id, _grid, _label, _time_step in CONFIGURATIONS:
        for role in FIELD_ROLES:
            audit_run_archive(archives[(configuration_id, role)])
    aggregate_audit = audit_scientific_aggregate(report, archives)
    reintegrations = reintegrate_both_reference_roles(
        lambda role: _reference_reintegration(archives[("n96-h2", role)])
    )
    source_authorization_after = recapture_source_authorization(
        independent_attempt.source_authorization_before,
        allowed_untracked_roots,
    )
    payload = IndependentVerificationPayload(
        schema_version="g2-post-horizon-independent-verification-v1",
        plan_sha256=PLAN_SHA256,
        design_sha256=DESIGN_SHA256,
        amendment_sha256=AMENDMENT_SHA256,
        frozen_config_sha256=FROZEN_CONFIG_SHA256,
        source_reconnaissance_result_sha256=SOURCE_RECONNAISSANCE_RESULT_SHA256,
        source_fixed_field_result_sha256=SOURCE_FIXED_FIELD_RESULT_SHA256,
        source_trajectory_diagnostic_sha256=SOURCE_TRAJECTORY_DIAGNOSTIC_SHA256,
        initial_integrated_state_sha256=INITIAL_INTEGRATED_STATE_SHA256,
        fifth_integrated_state_sha256=FIFTH_INTEGRATED_STATE_SHA256,
        authorized_head_commit=independent_attempt.authorized_head_commit,
        source_authorization_before_sha256=_source_authorization_digest(
            independent_attempt.source_authorization_before
        ),
        source_authorization_after_sha256=_source_authorization_digest(source_authorization_after),
        input_checkpoint_tree_sha256=artifact_index.tree_sha256,
        input_campaign_report_sha256=_sha256_file(checkpoint / "campaign-report.json"),
        input_attempt_marker_sha256=_sha256_file(checkpoint / "attempt.json"),
        independent_attempt_marker_sha256=independent_attempt_marker_sha256,
        verifier_source_sha256=independent_attempt.verifier_source_sha256,
        verifier_tests_sha256=independent_attempt.verifier_tests_sha256,
        seal_source_sha256=independent_attempt.seal_source_sha256,
        seal_tests_sha256=independent_attempt.seal_tests_sha256,
        audited_run_ids=expected_run_ids(),
        reference_run_ids=expected_reference_run_ids(),
        audited_common_state_count=12 * COMMON_STATE_COUNT,
        all_simpson_prefixes_recomputed=True,
        aggregate_recomputed=True,
        reference_reintegrations=reintegrations,
        aggregate_audit=aggregate_audit,
        reconstructed_status=aggregate_audit.reconstructed_status,
        implementation_independent=True,
        scientific_ceiling=("resolution_stable_spectral_evidence_for_two_fixed_ifrk4_families"),
        clay_door="none",
        verification_passed=True,
    )
    return sign_verification_payload(payload)


def _independent_tree_entries(
    directory: EvidencePath,
) -> tuple[IndependentArtifactTreeEntry, IndependentArtifactTreeEntry]:
    return (
        IndependentArtifactTreeEntry(
            path=INDEPENDENT_ATTEMPT_NAME,
            byte_count=(directory / INDEPENDENT_ATTEMPT_NAME).stat().st_size,
            sha256=_sha256_file(directory / INDEPENDENT_ATTEMPT_NAME),
        ),
        IndependentArtifactTreeEntry(
            path=INDEPENDENT_REPORT_NAME,
            byte_count=(directory / INDEPENDENT_REPORT_NAME).stat().st_size,
            sha256=_sha256_file(directory / INDEPENDENT_REPORT_NAME),
        ),
    )


def build_independent_artifact_index(directory: EvidencePath) -> IndependentArtifactIndex:
    entries = _independent_tree_entries(directory)
    attempt = IndependentAttemptMarker.model_validate_json(
        (directory / INDEPENDENT_ATTEMPT_NAME).read_bytes(), strict=True
    )
    payload = IndependentArtifactIndexPayload(
        schema_version="g2-post-horizon-independent-artifact-index-v1",
        independent_attempt_marker_sha256=entries[0].sha256,
        independent_report_sha256=entries[1].sha256,
        input_checkpoint_tree_sha256=attempt.input_checkpoint_tree_sha256,
        frozen_config_sha256=FROZEN_CONFIG_SHA256,
        entries=entries,
    )
    return IndependentArtifactIndex(
        payload=payload,
        tree_sha256=independent_tree_digest(payload),
    )


def load_independent_publication(directory: EvidencePath) -> IndependentPublishedArchive:
    if directory.is_symlink() or not directory.is_dir():
        raise IndependentVerificationError("independent publication is not a real directory")
    expected_entries = {
        INDEPENDENT_ATTEMPT_NAME,
        INDEPENDENT_REPORT_NAME,
        INDEPENDENT_INDEX_NAME,
    }
    children = tuple(directory.iterdir())
    if {item.name for item in children} != expected_entries or any(
        item.is_symlink() or not item.is_file() for item in children
    ):
        raise IndependentVerificationError("independent publication entry set changed")
    attempt_path = directory / INDEPENDENT_ATTEMPT_NAME
    report_path = directory / INDEPENDENT_REPORT_NAME
    index_path = directory / INDEPENDENT_INDEX_NAME
    attempt = IndependentAttemptMarker.model_validate_json(attempt_path.read_bytes(), strict=True)
    report = IndependentVerificationArtifact.model_validate_json(
        report_path.read_bytes(), strict=True
    )
    index = IndependentArtifactIndex.model_validate_json(index_path.read_bytes(), strict=True)
    expected_index = build_independent_artifact_index(directory)
    attempt_sha256 = _sha256_file(attempt_path)
    report_payload = report.payload
    if (
        index != expected_index
        or index.payload.independent_attempt_marker_sha256 != attempt_sha256
        or index.payload.independent_report_sha256 != _sha256_file(report_path)
        or index.payload.input_checkpoint_tree_sha256 != attempt.input_checkpoint_tree_sha256
        or report_payload.independent_attempt_marker_sha256 != attempt_sha256
        or report_payload.input_checkpoint_tree_sha256 != attempt.input_checkpoint_tree_sha256
        or report_payload.input_campaign_report_sha256 != attempt.input_campaign_report_sha256
        or report_payload.input_attempt_marker_sha256 != attempt.input_attempt_marker_sha256
        or report_payload.authorized_head_commit != attempt.authorized_head_commit
        or report_payload.source_authorization_before_sha256
        != _source_authorization_digest(attempt.source_authorization_before)
        or report_payload.verifier_source_sha256 != attempt.verifier_source_sha256
        or report_payload.verifier_tests_sha256 != attempt.verifier_tests_sha256
        or report_payload.seal_source_sha256 != attempt.seal_source_sha256
        or report_payload.seal_tests_sha256 != attempt.seal_tests_sha256
    ):
        raise IndependentVerificationError("independent publication binding changed")
    return IndependentPublishedArchive(
        directory=directory,
        attempt=attempt,
        report=report,
        index=index,
    )


def _validate_publication_destination(destination: EvidencePath) -> None:
    parent = destination.parent
    staging = parent / f"{destination.name}.partial"
    if (
        not destination.is_absolute()
        or destination == Path("/")
        or parent.is_symlink()
        or not parent.is_dir()
        or destination.exists()
        or destination.is_symlink()
        or staging.exists()
        or staging.is_symlink()
    ):
        raise IndependentVerificationError(
            "independent verification destination is not publishable"
        )


def publish_independent_verification(
    checkpoint: EvidencePath,
    destination: EvidencePath,
    command: tuple[NonblankText, ...],
    started_monotonic: NonnegativeScalar,
    resource_preflight: IndependentResourcePreflight,
) -> IndependentPublishedArchive:
    _validate_publication_destination(destination)
    staging = destination.parent / f"{destination.name}.partial"
    attempt = build_independent_attempt_marker(
        checkpoint,
        command,
        resource_preflight,
        started_monotonic,
    )
    staging.mkdir(mode=0o700)
    attempt_path = staging / INDEPENDENT_ATTEMPT_NAME
    _write_fsynced(attempt_path, attempt.model_dump_json().encode("utf-8") + b"\n")
    strict_attempt = IndependentAttemptMarker.model_validate_json(
        attempt_path.read_bytes(), strict=True
    )
    if strict_attempt != attempt:
        raise IndependentVerificationError("independent attempt strict reload changed")
    report = verify_checkpoint(
        checkpoint,
        attempt,
        _sha256_file(attempt_path),
        (staging,),
    )
    report_path = staging / INDEPENDENT_REPORT_NAME
    _write_fsynced(report_path, report.model_dump_json().encode("utf-8") + b"\n")
    strict_report = IndependentVerificationArtifact.model_validate_json(
        report_path.read_bytes(), strict=True
    )
    if strict_report != report:
        raise IndependentVerificationError("independent report strict reload changed")
    index = build_independent_artifact_index(staging)
    index_path = staging / INDEPENDENT_INDEX_NAME
    _write_fsynced(index_path, index.model_dump_json().encode("utf-8") + b"\n")
    strict_index = IndependentArtifactIndex.model_validate_json(
        index_path.read_bytes(), strict=True
    )
    if strict_index != index:
        raise IndependentVerificationError("independent index strict reload changed")
    recapture_source_authorization(attempt.source_authorization_before, (staging,))
    _fsync_directory(staging)
    _rename_noreplace(staging, destination)
    _fsync_directory(destination.parent)
    return load_independent_publication(destination)


def _failure_phase(error: Exception) -> PublicationPhase:
    message = str(error).lower()
    if isinstance(error, FileExistsError) or "rename" in message or "publish" in message:
        return "publication"
    if isinstance(error, OSError):
        return "filesystem"
    if "preflight" in message or "memory" in message or "rss" in message or "disk" in message:
        return "preflight"
    if "source" in message or "head" in message or "author" in message:
        return "source"
    if "checkpoint" in message or "input" in message or "archive" in message:
        return "input"
    if isinstance(error, ValidationError) or "serial" in message or "digest" in message:
        return "serialization"
    return "verification"


def _sealed_staging_children(staging: EvidencePath) -> tuple[IndependentFailureSealedChild, ...]:
    children: list[IndependentFailureSealedChild] = []
    if staging.is_dir() and not staging.is_symlink():
        for name in (
            INDEPENDENT_INDEX_NAME,
            INDEPENDENT_ATTEMPT_NAME,
            INDEPENDENT_REPORT_NAME,
        ):
            path = staging / name
            if path.is_file() and not path.is_symlink():
                children.append(
                    IndependentFailureSealedChild(
                        path=name,
                        byte_count=path.stat().st_size,
                        sha256=_sha256_file(path),
                    )
                )
    return tuple(children)


def publish_independent_infrastructure_invalid(
    checkpoint: EvidencePath,
    destination: EvidencePath,
    command: tuple[NonblankText, ...],
    error: Exception,
    started_monotonic: NonnegativeScalar,
    resource_preflight: IndependentResourcePreflight | None,
    source_authorization: PrimarySourceAuthorization | None,
    input_checkpoint_tree_sha256: Digest | None,
) -> IndependentInfrastructureInvalidArtifact:
    parent = destination.parent
    failure_destination = parent / f"{destination.name}.infrastructure-invalid"
    failure_staging = parent / f"{destination.name}.infrastructure-invalid.partial"
    scientific_staging = parent / f"{destination.name}.partial"
    if (
        not destination.is_absolute()
        or parent.is_symlink()
        or not parent.is_dir()
        or failure_destination.exists()
        or failure_destination.is_symlink()
        or failure_staging.exists()
        or failure_staging.is_symlink()
    ):
        raise IndependentVerificationError(
            "independent infrastructure-invalid destination is not publishable"
        )
    payload = IndependentInfrastructureInvalidPayload(
        kind="infrastructure_invalid",
        schema_version="g2-post-horizon-independent-infrastructure-invalid-v1",
        status="infrastructure_invalid",
        phase=_failure_phase(error),
        error_type=type(error).__name__,
        message=str(error) or type(error).__name__,
        plan_sha256=PLAN_SHA256,
        design_sha256=DESIGN_SHA256,
        amendment_sha256=AMENDMENT_SHA256,
        frozen_config_sha256=FROZEN_CONFIG_SHA256,
        command=command,
        input_checkpoint_directory=str(checkpoint),
        output_directory=str(destination),
        staging_path=str(scientific_staging),
        staging_exists=scientific_staging.exists(),
        started_monotonic=started_monotonic,
        ended_monotonic=monotonic(),
        source_authorization=source_authorization,
        resource_preflight=resource_preflight,
        input_checkpoint_tree_sha256=input_checkpoint_tree_sha256,
        observed_process_id=os.getpid(),
        sealed_children=_sealed_staging_children(scientific_staging),
    )
    artifact = IndependentInfrastructureInvalidArtifact(
        payload=payload,
        failure_digest=sha256(payload.model_dump_json().encode("utf-8")).hexdigest(),
    )
    failure_staging.mkdir(mode=0o700)
    failure_path = failure_staging / INDEPENDENT_FAILURE_NAME
    _write_fsynced(failure_path, artifact.model_dump_json().encode("utf-8") + b"\n")
    strict = IndependentInfrastructureInvalidArtifact.model_validate_json(
        failure_path.read_bytes(), strict=True
    )
    if strict != artifact:
        raise IndependentVerificationError(
            "independent infrastructure-invalid strict reload changed"
        )
    _fsync_directory(failure_staging)
    _rename_noreplace(failure_staging, failure_destination)
    _fsync_directory(parent)
    return artifact


def _parse_arguments(arguments: Sequence[NonblankText]) -> tuple[EvidencePath, EvidencePath]:
    parser = argparse.ArgumentParser(
        description="Independently verify a frozen G2 post-horizon checkpoint."
    )
    parser.add_argument("checkpoint", type=Path)
    parser.add_argument("output", type=Path)
    parsed = parser.parse_args(arguments)
    return parsed.checkpoint, parsed.output


def main(arguments: Sequence[NonblankText] | None = None) -> ExitCode:
    raw_arguments = tuple(sys.argv[1:] if arguments is None else arguments)
    checkpoint, output = _parse_arguments(raw_arguments)
    command = (
        tuple(sys.argv)
        if arguments is None
        else (
            "g2-post-horizon-independent-verifier",
            *raw_arguments,
        )
    )
    started_monotonic = monotonic()
    resource_preflight: IndependentResourcePreflight | None = None
    source_authorization: PrimarySourceAuthorization | None = None
    input_tree_sha256: Digest | None = None
    try:
        if output.resolve().is_relative_to(checkpoint.resolve()):
            raise IndependentVerificationError(
                "verification output must be outside the input checkpoint"
            )
        _validate_publication_destination(output)
        resource_preflight = capture_independent_resource_preflight(output.parent)
        if not resource_preflight.passed:
            raise IndependentVerificationError("independent resource preflight failed")
        input_index = _load_artifact_index(checkpoint)
        input_tree_sha256 = input_index.tree_sha256
        primary_attempt = PrimaryAttemptMarker.model_validate_json(
            (checkpoint / "attempt.json").read_bytes(), strict=True
        )
        source_authorization = primary_attempt.source_authorization
        publish_independent_verification(
            checkpoint,
            output,
            command,
            started_monotonic,
            resource_preflight,
        )
    except Exception as error:
        logger.error("Independent post-horizon verification failed: %s", error)
        try:
            publish_independent_infrastructure_invalid(
                checkpoint,
                output,
                command,
                error,
                started_monotonic,
                resource_preflight,
                source_authorization,
                input_tree_sha256,
            )
        except Exception as publication_error:
            logger.error(
                "Independent infrastructure-invalid publication failed: %s",
                publication_error,
            )
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
