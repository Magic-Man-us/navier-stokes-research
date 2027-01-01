from __future__ import annotations

import hashlib
import math
import os
import subprocess
import sys
from pathlib import Path
from typing import Annotated, Literal

import pytest
from pydantic import BaseModel, ConfigDict, Field, RootModel, Strict, ValidationError

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "research" / "runs" / "b166-radial-newton"
SOURCE_SNAPSHOT = EVIDENCE / "source-snapshot"

type ArtifactName = str
type JsonText = str

FiniteFloat = Annotated[float, Strict(), Field(allow_inf_nan=False)]
PositiveFloat = Annotated[float, Strict(), Field(gt=0.0, allow_inf_nan=False)]
PositiveInt = Annotated[int, Strict(), Field(ge=1)]
Sha256Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]

EXPECTED_SUMMARY_SHA256 = "83de081940da86412cd80b072184aeda8e6c856acd652c7c47da2648109f770e"
EXPECTED_ARTIFACT_HASHES: dict[ArtifactName, Sha256Digest] = {
    "b164_radial_newton_preflight.py.txt": (
        "bf30386080d1d51831d2752400292443007d2fa3878b7b69f7d5781dde7aa47d"
    ),
    "b164_radial_newton_preflight.json": (
        "c206934575b2b11620630f8de311bcbd8af72b3e60c9857df944de5262d4c3af"
    ),
    "b164_radial_corrected_parameters.json": (
        "46fc4fb472bde8392a31e064559120e96124990d2ca03182ba54441262ddca79"
    ),
    "b164_corrected_tail_check.py.txt": (
        "31e4fbf91ef1078de4e4dd37e070d9fc4e9f348d576f7d660bc29e69485eab12"
    ),
    "b164_corrected_tail_check.json": (
        "c78fa19684dfadda200be426dbd4878d5bacc6048f8157c1b66b459e941cbae9"
    ),
    "b164_continuum_tail_rescue.py.txt": (
        "2a3d471abab1bc4bd909ecde9cd4f5f92472ae977fffbf03a4c4fbaa633f1237"
    ),
    "b166_nested_radial_newton.py.txt": (
        "a0b5548482c00d2f2c57242a03f7008c24160dc3de2454a32eb42a31a49583db"
    ),
    "b166_rho16_parameters.json": (
        "0ed4e1f238e5964a2819127f50a154e89c9285d2b0a0331697714ef3f12c6554"
    ),
    "b166_rho16_report.json": ("de3b7e895e493c09c2d456df8cab3c7ec05e3a9c0f8b86144d6f9d7d99090450"),
    "b166_rho32_parameters.json": (
        "78e8f1ff43bddcf5b585cc9643ada35096c3152c031948b9c6a31f63fdaf9f56"
    ),
    "b166_rho32_report.json": ("a09a307773fa6dfab53e95dfe3bc518fd4c943460786a5566d20bb50296612d2"),
    "b166_rho32_benchmark.py.txt": (
        "d84211150a98aaf1373b6c860f12144faef647863213815fbd42f672609d5240"
    ),
    "b166_gauge_audit.py.txt": ("6d35f81360256885439aa032d2306dcf13a01308da82f0e15fa0c1a84d4c9376"),
    "b166_gauge_audit.jsonl": ("80fe82cbb008e89047cba597effc777b3f378ef5ea51afa4aa3da76eaa006f61"),
    "b166_gradient_hvp_validation.py.txt": (
        "d1758203a2ae5c5b8b010e480a55094f488bff59b9ca7866c3733a465f2a7fba"
    ),
    "b166_gradient_hvp_validation.json": (
        "ca04f3ce28500f1672c245fbc6c47117c517fa2956e3a716427b0430a86a87ac"
    ),
    "environment.json": ("8fcd4ad91c41832fb05bdd5f1e4d964f1300cb233fa46f195c03aea222c28b7c"),
}

EXPECTED_SOURCE_SNAPSHOT_HASHES: dict[ArtifactName, Sha256Digest] = {
    "ns_persistence/__init__.py": (
        "3172ab29115e925501591239b3b9f0b3a3761fd9f94b9d7cfb7aee5078878cb4"
    ),
    "ns_persistence/certification/__init__.py": (
        "3c6dbc8a8e403b7bc9c77677d137c8ef51b02f4e6107d13cfdb285285a299213"
    ),
    "ns_persistence/certification/degree_three_storage.py": (
        "14b2176a0c9bd9d4eaeb3d8e29f2da6d76da7cd5c12281249e8b59cf23a8a52c"
    ),
    "ns_persistence/certification/endpoint_restart.py": (
        "10d2c52e3276713f30daceed0848bf38cb66f56c24758b6e5c6fe47dedd8cd13"
    ),
    "ns_persistence/certification/extended_correction_horizon.py": (
        "d8dfd3705c2cbff09d8ca720d2d7c1a862508350e618655e2263ad206251112f"
    ),
    "ns_persistence/certification/first_feedback.py": (
        "01f9880130e88e74ab6b0a709d69dd90f86ede5a0013b1b711504793dfde80a9"
    ),
    "ns_persistence/certification/fock_ladder_resummation.py": (
        "d1297c950306fa7ba2b610c38c2eb53491f19fd84d87e72b004c87e0b0cc83fb"
    ),
    "ns_persistence/certification/fock_residual_obstruction.py": (
        "b56ce9e48869b6cd7213f3f40cc8d7f0d483a13463605899d86bd826a69e3714"
    ),
    "ns_persistence/certification/genuinely_3d.py": (
        "dde05de014b9dcd8c1a2306f3c9d278689c5d6786e4b48d39b83762b48fed422"
    ),
    "ns_persistence/certification/infinite_normal_form_quartic.py": (
        "3ec94b9957e57a3981669892a54e60358aeb4b1addf7007069869ec2ab9d6a72"
    ),
    "ns_persistence/certification/intervals.py": (
        "c51fe17ec80564ea2f27d89b24d138de433b0da2a0573dcc9a566bd09981b480"
    ),
    "ns_persistence/certification/jet_closed_heat_corrector_boundary.py": (
        "85cd22fda3b107d8129fb2bd76673c7bd6e81b3fd3c6df1f23fb2c6076663ce1"
    ),
    "ns_persistence/certification/local_persistence.py": (
        "0df82f9b7b814dd2484e6fdfa67523d5b173d138f3a25b388eb9e1c0b144f76e"
    ),
    "ns_persistence/certification/nonautonomous_affine_response_boundary.py": (
        "17bfced8c532e4f9446ddad42d569bf3ee7ad8595aa34750d6b5840308218062"
    ),
    "ns_persistence/certification/projected_center_correction.py": (
        "0c9dac6365ab2974c9e65464cbc640f3cb0663ebcc2bb05e524e2f4c4aa3f9a3"
    ),
    "ns_persistence/certification/projected_center_tail.py": (
        "7f3c4078b09a65badacc18f89bb65ba6614bd284cb2393e42c7cb600e2340b50"
    ),
    "ns_persistence/certification/reachable_fock_jet_boundary.py": (
        "46106fa4b2fffa7a54331d5e9960a7b38d45859d8edf74fd9476f855a38b6dd3"
    ),
    "ns_persistence/certification/resonance_boundary.py": (
        "2697fd057914b55183e697f44ee3ca1b0dd9c6035e0f4ec3f97129f847bb58a2"
    ),
    "ns_persistence/certification/restart_basin_boundary.py": (
        "9da5565075440bdffad6adea8b9a717d6889ee6a4a6bc9589b8509b480f62807"
    ),
    "ns_persistence/certification/second_feedback.py": (
        "ba78c5ad9b2298eaf724e536cef85099884989c8f7f692b34ca0767c964be2b3"
    ),
    "ns_persistence/certification/sharper_correction_horizon.py": (
        "a317e4300a892ef4ed4aef937835ce99198a277c0d1bd0a0fe1b4e8db8f9f35b"
    ),
    "ns_persistence/certification/signed_energy_adjoint.py": (
        "ad97ad7252dcd23514e868650e54dbee1f3b87341ce4b3d2c19741365ce66903"
    ),
    "ns_persistence/certification/tail_allowance.py": (
        "63106ebb79ec0ed8911982b7048a6db28eeb9b4702504eb6fd1d5d9b92bda793"
    ),
    "ns_persistence/diagnostics.py": (
        "02212cdc8e1c22cd93f4271aa105dff52dc4dc6cb54c0737e2913fb7bffc9e71"
    ),
    "ns_persistence/experiments/__init__.py": (
        "5384bfdb2df380b6557cc7a71d16891415bccaa87699406e236f752c6415389f"
    ),
    "ns_persistence/experiments/b122_spacetime_resource_pilot.py": (
        "d3af98e8da019205dde7e31c5880c1cefec4889a2f957dc4c2b892dc15c23a80"
    ),
    "ns_persistence/experiments/dynamic_frame_observability.py": (
        "0294b16adb3face60522aa23765b86b37a5fc07dafec853d6f104368e2c8d55b"
    ),
    "ns_persistence/experiments/full_bandwidth_stationarity.py": (
        "35cc24f6b201e9d5b0fc3c93cfb9520b16a0359abf3bbe5f4c32a6b3bf39d9c2"
    ),
    "ns_persistence/experiments/reachable_contact_action_scout.py": (
        "ead77327c3fc5b6f547f98499a8298efa95e3217ff70cccc2df3502c5ab2f37f"
    ),
    "ns_persistence/experiments/tangential_stationarity.py": (
        "c5fb3adb723ff97d63a6c4aead70a54602755084f7eed05d0b911e6e0c2521b2"
    ),
    "ns_persistence/experiments/threshold_surface_shooting.py": (
        "a9ab345328f0c2487d4aec7a0543511af385c174ad65505698ec55511cdf61e8"
    ),
    "ns_persistence/experiments/two_profile_contact_defect_gate.py": (
        "9dc4712c76d5dfec47d63d9d1621f1f9c43ce2752d513ff920e7d83fb41fbce4"
    ),
    "ns_persistence/experiments/viability.py": (
        "0de079308d89eca508631dfe4ae48ccf5750bc93c009b0f7047a2e31334564df"
    ),
    "ns_persistence/lattice.py": (
        "facbbaf6fe23d829ce80f0c2ba046640850fc634cb5cbf5e4ecc33f1f52a5b45"
    ),
    "ns_persistence/mode_networks.py": (
        "167aded3339fcee77788847dde2cdc7af1ea0fe37a4a42ece5b28a6a17122854"
    ),
    "ns_persistence/models.py": (
        "8e6b754384d82a19afb3028b8e3e5e6801a21019ce9d1bd6f4e7755cca302462"
    ),
    "ns_persistence/optimizers.py": (
        "12550c00b2fc2b8252915650bc9d02187e12fca10923e50ab2b6c4dda5d3eeff"
    ),
    "ns_persistence/sparse_diagnostics.py": (
        "eff3bc65d228a9ab7bebbc10144c09880280d4a83c73fdf09ac6c3047378e483"
    ),
    "ns_persistence/spectral.py": (
        "37201c33c531ca2962cc0559636c6a8c10f759a40ddbc94ba4dee75534929708"
    ),
    "ns_persistence/triads.py": (
        "e5adf901ec348bc09d5f3e117f782afc3170aaa1366d6baa22cb5e43de803911"
    ),
    "ns_persistence/types.py": ("6e834b200ebe584fe85f81b12c5d98ba1e7cee2c6b076e35347a47eceb65f416"),
}


class FrozenResult(BaseModel):
    # Full-byte SHA locks cover the timer and iteration-history fields outside these gate models.
    model_config = ConfigDict(extra="ignore", frozen=True, strict=True)


class StrictSummary(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)


class PythonEnvironment(StrictSummary):
    implementation: Literal["CPython"]
    version: Literal["3.14.3"]
    compiler: ArtifactName


class PlatformEnvironment(StrictSummary):
    system: Literal["Linux"]
    release: ArtifactName
    machine: Literal["x86_64"]
    libc: tuple[ArtifactName, ArtifactName]


class BlasEnvironment(StrictSummary):
    name: Literal["scipy-openblas"]
    version: Literal["0.3.31.dev"]
    openblas_configuration: ArtifactName


class SnapshotFile(StrictSummary):
    path: ArtifactName
    sha256: Sha256Digest


class SnapshotEnvironment(StrictSummary):
    root: Literal["source-snapshot"]
    file_count: Literal[41]
    files: tuple[SnapshotFile, ...]


class ReplayEnvironment(StrictSummary):
    schema_version: Literal["b166-replay-environment-v1"]
    python: PythonEnvironment
    platform: PlatformEnvironment
    packages: dict[ArtifactName, ArtifactName]
    blas: BlasEnvironment
    thread_environment: dict[ArtifactName, ArtifactName]
    source_snapshot: SnapshotEnvironment


class GaugeAuditResult(StrictSummary):
    radius: Literal[16, 32]
    parameter_norm: PositiveFloat
    gauge_rank: Literal[4]
    gauge_orthonormal_defect: PositiveFloat
    projected_gauge_components: tuple[FiniteFloat, FiniteFloat, FiniteFloat, FiniteFloat]
    raw_gauge_components: tuple[FiniteFloat, FiniteFloat, FiniteFloat, FiniteFloat]
    d_over_s: PositiveFloat
    enstrophy: PositiveFloat
    dissipation: PositiveFloat
    stretching: PositiveFloat


class ParameterVector(RootModel[tuple[FiniteFloat, ...]]):
    model_config = ConfigDict(frozen=True, strict=True)


class CompleteResidual(FrozenResult):
    E_star_complete: PositiveFloat
    E_star_low: PositiveFloat
    E_star_outer: PositiveFloat
    X_star_complete: PositiveFloat
    X_star_low: PositiveFloat
    X_star_outer: PositiveFloat
    enstrophy: PositiveFloat
    stretching: PositiveFloat
    dissipation: PositiveFloat
    grid_size: PositiveInt
    maximum_coefficient_outside_pair_support: PositiveFloat
    zero_mode_norm: FiniteFloat


class TailCheck(FrozenResult):
    q_frobenius_upper: PositiveFloat
    q_operator_upper: PositiveFloat
    q_frobenius_passes: Literal[True]
    q_operator_passes: Literal[True]
    m_frobenius_upper: PositiveFloat
    m_operator_upper: PositiveFloat
    interpolation_allowance: PositiveFloat
    input_allowance: PositiveFloat


class LanczosRow(FrozenResult):
    seed: Literal[16450, 16451, 16452]
    steps: Literal[45]
    minimum_ritz: FiniteFloat
    maximum_ritz: FiniteFloat
    minimum_absolute_ritz: PositiveFloat
    condition_estimate: PositiveFloat
    symmetry_recurrence_defect: PositiveFloat


class NestedReport(FrozenResult):
    scope: Literal["floating_nested_radial_newton_no_proof"]
    driver_sha256: Sha256Digest
    source_sha256: Sha256Digest
    parameters_sha256: Sha256Digest
    radius: Literal[16, 32]
    low_grid: Literal[52, 100]
    complete_grid: Literal[100, 196]
    low_representatives: PositiveInt
    low_real_coordinates: PositiveInt
    gauge_rank: Literal[4]
    quotient_dimension: PositiveInt
    initial_low_X_star_residual: PositiveFloat
    final_low_X_star_residual: PositiveFloat
    lanczos: tuple[LanczosRow, LanczosRow, LanczosRow]
    newton: tuple[object, ...]
    termination: Literal["low_residual_tolerance"]
    complete_residual: CompleteResidual
    tail_check: TailCheck
    hard_verdict: Literal["GO_FLOATING_PREFLIGHT_ONLY"]


class Rho8CompleteResidual(FrozenResult):
    X_star_complete: PositiveFloat
    X_star_low_radial: PositiveFloat
    X_star_outer: PositiveFloat


class Rho8Report(FrozenResult):
    scope: Literal["floating_matrix_free_preflight_no_proof"]
    driver_sha256: Sha256Digest
    corrected_parameters_sha256: Sha256Digest
    low_representatives: Literal[1051]
    low_real_coordinates: Literal[4204]
    gauge_rank: Literal[4]
    quotient_dimension: Literal[4200]
    initial_low_X_star_residual: PositiveFloat
    final_low_X_star_residual: PositiveFloat
    complete_residual: Rho8CompleteResidual
    hard_verdict: Literal["GO_FLOATING_PREFLIGHT_ONLY"]


class Rho8Tail(FrozenResult):
    parameters_sha256: Sha256Digest
    q8_frobenius_upper: PositiveFloat
    q8_operator_upper: PositiveFloat
    q8_frobenius_passes: Literal[True]
    q8_operator_passes: Literal[True]
    truth_boundary: Literal[
        "floating grid with explicit engineering roundoff allowance; no interval theorem"
    ]


class FiniteDifferenceRow(FrozenResult):
    step: PositiveFloat
    absolute_error: PositiveFloat
    relative_error: PositiveFloat


class BilinearSymmetry(FrozenResult):
    left_pair: PositiveFloat
    right_pair: PositiveFloat
    absolute_defect: PositiveFloat
    relative_defect: PositiveFloat


class AmplitudeCovariance(FrozenResult):
    amplitude: PositiveFloat
    enstrophy_relative_error: FiniteFloat
    stretching_relative_error: FiniteFloat
    dissipation_relative_error: FiniteFloat
    gradient_relative_error: PositiveFloat
    hvp_relative_error: PositiveFloat


class DerivativeValidation(FrozenResult):
    scope: Literal["floating_direct_gradient_hvp_validation_no_proof"]
    driver_sha256: Sha256Digest
    base_driver_sha256: Sha256Digest
    nested_driver_sha256: Sha256Digest
    parameters_sha256: Sha256Digest
    radius: Literal[16]
    grid_size: Literal[52]
    real_coordinates: Literal[34140]
    gauge_rank: Literal[4]
    analytic_hvp_norm: PositiveFloat
    finite_differences: tuple[FiniteDifferenceRow, FiniteDifferenceRow, FiniteDifferenceRow]
    bilinear_symmetry: BilinearSymmetry
    amplitude_covariance: AmplitudeCovariance
    truth_boundary: Literal[
        "floating deterministic validation of promoted formulas; no interval derivative or "
        "inverse enclosure"
    ]


class ArtifactRecord(StrictSummary):
    name: ArtifactName
    sha256: Sha256Digest


class DriverProvenance(StrictSummary):
    rho16_report_embedded_driver_sha256: Sha256Digest
    promoted_nested_driver_sha256: Sha256Digest
    embedded_driver_matches_promoted_bytes: Literal[True]
    rho32_report_embedded_driver_sha256: Sha256Digest


class GaugeRow(StrictSummary):
    radius: Literal[16, 32]
    parameter_norm: PositiveFloat
    gauge_rank: Literal[4]
    gauge_orthonormal_defect: PositiveFloat
    maximum_projected_gauge_component: PositiveFloat


class RadiusStage(StrictSummary):
    radius: Literal[8, 16, 32]
    representatives: PositiveInt
    real_coordinates: PositiveInt
    quotient_dimension: PositiveInt
    complete_X_star_residual: PositiveFloat
    low_X_star_residual: PositiveFloat
    outer_X_star_residual: PositiveFloat
    q_frobenius_upper: PositiveFloat
    q_operator_upper: PositiveFloat


class RadiiScenario(StrictSummary):
    stage: Literal["rho16_input", "rho16_final", "rho32_final"]
    lipschitz_bound: Literal["center_specific", "global_sobolev"]
    inverse_bound: Literal["sampled_ritz_reciprocal", "coarse_14"]
    defect: PositiveFloat
    a_F: PositiveFloat
    L3: PositiveFloat
    Y_upper: PositiveFloat
    Z2: PositiveFloat
    discriminant: FiniteFloat
    viable_at_floating_scale: bool
    lower_root: FiniteFloat | None
    contraction_ceiling: PositiveFloat


class TruthBoundary(StrictSummary):
    floating_evidence_for_full_H2_stationary_shape: Literal[True]
    stationary_point_certified: Literal[False]
    local_maximum_certified: Literal[False]
    sharp_constant_certified: Literal[False]
    trajectory_theorem_proved: Literal[False]
    regularity_theorem_proved: Literal[False]
    clay_problem_solved: Literal[False]
    recommendation: Literal["STOP_NESTING_BEGIN_DIRECTED_INVERSE"]


class SummaryEvidence(StrictSummary):
    schema_version: Literal["b166-radial-newton-stationary-preflight-v2"]
    scope: Literal["floating_numerical_reconnaissance_no_proof"]
    artifacts: tuple[ArtifactRecord, ...]
    driver_provenance: DriverProvenance
    stages: tuple[RadiusStage, RadiusStage, RadiusStage]
    gauge_audit: tuple[GaugeRow, GaugeRow]
    radii_scenarios: tuple[RadiiScenario, ...]
    truth_boundary: TruthBoundary


def _read(name: ArtifactName) -> JsonText:
    return (EVIDENCE / name).read_text()


def _sha256(path: Path) -> Sha256Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _radial_representatives(radius: int) -> int:
    signed = sum(
        1
        for first in range(-radius + 1, radius)
        for second in range(-radius + 1, radius)
        for third in range(-radius + 1, radius)
        if (first, second, third) != (0, 0, 0)
        and first * first + second * second + third * third < radius * radius
    )
    assert signed % 2 == 0
    return signed // 2


def test_b166_frozen_artifact_hashes_and_parameter_censuses() -> None:
    summary = SummaryEvidence.model_validate_json(_read("b166-summary.json"), strict=True)
    assert _sha256(EVIDENCE / "b166-summary.json") == EXPECTED_SUMMARY_SHA256
    assert {row.name: row.sha256 for row in summary.artifacts} == EXPECTED_ARTIFACT_HASHES
    for name, digest in EXPECTED_ARTIFACT_HASHES.items():
        assert _sha256(EVIDENCE / name) == digest

    rho8 = ParameterVector.model_validate_json(
        _read("b164_radial_corrected_parameters.json"), strict=True
    ).root
    rho16 = ParameterVector.model_validate_json(
        _read("b166_rho16_parameters.json"), strict=True
    ).root
    rho32 = ParameterVector.model_validate_json(
        _read("b166_rho32_parameters.json"), strict=True
    ).root
    assert tuple(map(len, (rho8, rho16, rho32))) == (4204, 34140, 274116)
    for values in (rho8, rho16, rho32):
        assert math.fsum(float(value) ** 2 for value in values) == pytest.approx(1.0, abs=5e-16)

    assert tuple(_radial_representatives(radius) for radius in (8, 16, 32)) == (
        1051,
        8535,
        68529,
    )


def test_b166_source_snapshot_and_environment_are_exactly_locked() -> None:
    environment = ReplayEnvironment.model_validate_json(_read("environment.json"), strict=True)
    actual_snapshot = {
        path.relative_to(SOURCE_SNAPSHOT).as_posix(): _sha256(path)
        for path in SOURCE_SNAPSHOT.rglob("*")
        if path.is_file()
    }
    assert actual_snapshot == EXPECTED_SOURCE_SNAPSHOT_HASHES
    assert {
        row.path: row.sha256 for row in environment.source_snapshot.files
    } == EXPECTED_SOURCE_SNAPSHOT_HASHES
    assert environment.source_snapshot.file_count == len(EXPECTED_SOURCE_SNAPSHOT_HASHES)
    assert environment.packages == {
        "numpy": "2.4.3",
        "pydantic": "2.12.5",
        "pydantic-core": "2.41.5",
        "typing-extensions": "4.16.0",
    }
    assert environment.thread_environment == {
        "OPENBLAS_NUM_THREADS": "1",
        "OMP_NUM_THREADS": "1",
        "MKL_NUM_THREADS": "1",
        "NUMEXPR_NUM_THREADS": "1",
        "PYTHONDONTWRITEBYTECODE": "1",
    }


def test_b166_nested_newton_residuals_tail_scaling_and_hessian_rows() -> None:
    rho8 = Rho8Report.model_validate_json(_read("b164_radial_newton_preflight.json"), strict=True)
    tail8 = Rho8Tail.model_validate_json(_read("b164_corrected_tail_check.json"), strict=True)
    rho16 = NestedReport.model_validate_json(_read("b166_rho16_report.json"), strict=True)
    rho32 = NestedReport.model_validate_json(_read("b166_rho32_report.json"), strict=True)

    assert rho8.corrected_parameters_sha256 == tail8.parameters_sha256
    assert rho16.source_sha256 == rho8.corrected_parameters_sha256
    assert rho32.source_sha256 == rho16.parameters_sha256
    assert rho16.initial_low_X_star_residual == pytest.approx(
        rho8.complete_residual.X_star_complete, rel=1e-12
    )
    assert rho16.complete_residual.X_star_complete == pytest.approx(8.708719587109944e-13)
    assert rho32.complete_residual.X_star_complete == pytest.approx(8.71435486671344e-13)
    assert rho16.complete_residual.X_star_complete == pytest.approx(
        math.hypot(
            rho16.complete_residual.X_star_low,
            rho16.complete_residual.X_star_outer,
        ),
        abs=2e-27,
    )
    assert rho32.complete_residual.X_star_complete == pytest.approx(
        math.hypot(
            rho32.complete_residual.X_star_low,
            rho32.complete_residual.X_star_outer,
        ),
        abs=2e-27,
    )
    assert len(rho16.newton) == 1
    assert not rho32.newton
    assert tail8.q8_frobenius_upper == pytest.approx(0.9405458271328493)
    assert rho16.tail_check.q_frobenius_upper == pytest.approx(0.23513679617207744)
    assert rho32.tail_check.q_frobenius_upper == pytest.approx(0.058784199043019486)
    assert rho16.tail_check.q_frobenius_upper == pytest.approx(
        tail8.q8_frobenius_upper / 4.0, rel=4e-6
    )
    assert rho32.tail_check.q_frobenius_upper == pytest.approx(
        rho16.tail_check.q_frobenius_upper / 4.0, rel=2e-15
    )
    for report in (rho16, rho32):
        assert all(row.minimum_ritz < -8.4 for row in report.lanczos)
        assert all(-0.594 < row.maximum_ritz < -0.593 for row in report.lanczos)
        assert all(row.symmetry_recurrence_defect < 2e-14 for row in report.lanczos)


def _assert_derivative_validation_is_stable(validation: DerivativeValidation) -> None:
    coarse, medium, fine = validation.finite_differences
    assert (coarse.step, medium.step, fine.step) == (2.0e-4, 1.0e-4, 5.0e-5)
    assert 3.95 < coarse.absolute_error / medium.absolute_error < 4.05
    assert 3.95 < medium.absolute_error / fine.absolute_error < 4.05
    assert fine.relative_error < 8e-10
    assert 1.8 < validation.analytic_hvp_norm < 1.9
    assert validation.bilinear_symmetry.relative_defect < 1e-13
    covariance = validation.amplitude_covariance
    assert covariance.amplitude == 1.25
    assert covariance.enstrophy_relative_error < 1e-13
    assert covariance.stretching_relative_error < 1e-13
    assert covariance.dissipation_relative_error < 1e-13
    assert covariance.gradient_relative_error < 5e-11
    assert covariance.hvp_relative_error < 1e-13


def test_b166_promoted_gradient_and_hvp_validation_converges() -> None:
    validation = DerivativeValidation.model_validate_json(
        _read("b166_gradient_hvp_validation.json"), strict=True
    )
    assert (
        validation.driver_sha256 == EXPECTED_ARTIFACT_HASHES["b166_gradient_hvp_validation.py.txt"]
    )
    assert (
        validation.base_driver_sha256
        == EXPECTED_ARTIFACT_HASHES["b164_radial_newton_preflight.py.txt"]
    )
    assert (
        validation.nested_driver_sha256
        == EXPECTED_ARTIFACT_HASHES["b166_nested_radial_newton.py.txt"]
    )
    assert validation.parameters_sha256 == EXPECTED_ARTIFACT_HASHES["b166_rho16_parameters.json"]
    _assert_derivative_validation_is_stable(validation)


def test_b166_fresh_derivative_replay_meets_robust_comparison_gates(tmp_path: Path) -> None:
    output = tmp_path / "b166-gradient-hvp-fresh.json"
    environment = os.environ.copy()
    environment.update(
        {
            "OPENBLAS_NUM_THREADS": "1",
            "OMP_NUM_THREADS": "1",
            "MKL_NUM_THREADS": "1",
            "NUMEXPR_NUM_THREADS": "1",
            "PYTHONDONTWRITEBYTECODE": "1",
            "PYTHONPATH": str(SOURCE_SNAPSHOT),
        }
    )
    subprocess.run(
        [
            sys.executable,
            str(EVIDENCE / "b166_gradient_hvp_validation.py.txt"),
            "--output",
            str(output),
        ],
        cwd=ROOT,
        env=environment,
        check=True,
        capture_output=True,
        text=True,
        timeout=30,
    )
    fresh = DerivativeValidation.model_validate_json(output.read_text(), strict=True)
    frozen = DerivativeValidation.model_validate_json(
        _read("b166_gradient_hvp_validation.json"), strict=True
    )
    _assert_derivative_validation_is_stable(fresh)
    assert fresh.driver_sha256 == frozen.driver_sha256
    assert fresh.base_driver_sha256 == frozen.base_driver_sha256
    assert fresh.nested_driver_sha256 == frozen.nested_driver_sha256
    assert fresh.parameters_sha256 == frozen.parameters_sha256
    assert fresh.analytic_hvp_norm == pytest.approx(frozen.analytic_hvp_norm, rel=1e-10)
    for fresh_row, frozen_row in zip(
        fresh.finite_differences, frozen.finite_differences, strict=True
    ):
        assert fresh_row.step == frozen_row.step
        assert fresh_row.absolute_error == pytest.approx(frozen_row.absolute_error, rel=0.02)


def test_b166_radii_polynomials_and_gauges_are_arithmetically_consistent() -> None:
    summary = SummaryEvidence.model_validate_json(_read("b166-summary.json"), strict=True)
    assert tuple(stage.radius for stage in summary.stages) == (8, 16, 32)
    for stage in summary.stages:
        assert stage.representatives == _radial_representatives(stage.radius)
        assert stage.real_coordinates == 4 * stage.representatives
        assert stage.quotient_dimension == stage.real_coordinates - 4

    for scenario in summary.radii_scenarios:
        assert scenario.Y_upper == pytest.approx(scenario.a_F * scenario.defect, rel=2e-15)
        assert scenario.Z2 == pytest.approx(scenario.a_F * scenario.L3, rel=2e-15)
        assert scenario.discriminant == pytest.approx(1.0 - 2.0 * scenario.Z2 * scenario.Y_upper)
        assert scenario.contraction_ceiling == pytest.approx(1.0 / scenario.Z2)
        assert scenario.viable_at_floating_scale == (scenario.discriminant > 0.0)
        if scenario.viable_at_floating_scale:
            assert scenario.lower_root == pytest.approx(
                2.0 * scenario.Y_upper / (1.0 + math.sqrt(scenario.discriminant)),
                rel=2e-15,
                abs=1e-30,
            )
        else:
            assert scenario.lower_root is None

    gauge_results = tuple(
        GaugeAuditResult.model_validate_json(line, strict=True)
        for line in _read("b166_gauge_audit.jsonl").splitlines()
    )
    assert tuple(row.radius for row in gauge_results) == (16, 32)
    for summary_row, result_row in zip(summary.gauge_audit, gauge_results, strict=True):
        assert summary_row.radius == result_row.radius
        assert summary_row.parameter_norm == result_row.parameter_norm
        assert summary_row.gauge_rank == result_row.gauge_rank
        assert summary_row.gauge_orthonormal_defect == result_row.gauge_orthonormal_defect
        assert summary_row.maximum_projected_gauge_component == max(
            abs(value) for value in result_row.projected_gauge_components
        )
    assert all(row.gauge_rank == 4 for row in summary.gauge_audit)
    assert all(row.gauge_orthonormal_defect <= 1e-15 for row in summary.gauge_audit)
    assert all(row.maximum_projected_gauge_component < 2e-28 for row in summary.gauge_audit)
    assert summary.driver_provenance.embedded_driver_matches_promoted_bytes
    assert (
        summary.driver_provenance.rho16_report_embedded_driver_sha256
        == summary.driver_provenance.promoted_nested_driver_sha256
    )
    assert (
        summary.driver_provenance.rho32_report_embedded_driver_sha256
        == summary.driver_provenance.promoted_nested_driver_sha256
    )


def test_b166_false_proof_mutations_are_rejected() -> None:
    summary_text = _read("b166-summary.json")
    summary = SummaryEvidence.model_validate_json(summary_text, strict=True)
    boundary = summary.truth_boundary
    assert boundary.floating_evidence_for_full_H2_stationary_shape
    assert not boundary.stationary_point_certified
    assert not boundary.local_maximum_certified
    assert not boundary.sharp_constant_certified
    assert not boundary.trajectory_theorem_proved
    assert not boundary.regularity_theorem_proved
    assert not boundary.clay_problem_solved
    assert boundary.recommendation == "STOP_NESTING_BEGIN_DIRECTED_INVERSE"

    false_stationary = summary_text.replace(
        '"stationary_point_certified": false', '"stationary_point_certified": true'
    )
    false_clay = summary_text.replace('"clay_problem_solved": false', '"clay_problem_solved": true')
    unknown_proof = summary_text.replace(
        '"clay_problem_solved": false',
        '"clay_problem_solved": false, "proof_obtained": true',
    )
    for mutation in (false_stationary, false_clay, unknown_proof):
        with pytest.raises(ValidationError):
            SummaryEvidence.model_validate_json(mutation, strict=True)
