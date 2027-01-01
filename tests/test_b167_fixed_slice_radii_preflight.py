from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
from typing import Annotated, Literal

import numpy as np
import pytest
from pydantic import BaseModel, ConfigDict, Field, Strict, ValidationError

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "research" / "runs" / "b167-fixed-slice"

type ArtifactName = str
type JsonText = str

EXPECTED_ARTIFACT_SHA256: dict[ArtifactName, str] = {
    "README.md": "a0e871f18e6a6ef42a11a10c92a31e744158df62766f938b820c4e5ec4270e9e",
    "b167-gauge-safe-lanczos.json": (
        "59b1dca6009b1e1428e9989a78e909cc6f4f4fe1802cd9e679b574783bc45f7c"
    ),
    "b167-radii-analysis.json": (
        "b39693de4de10673a5d5cd07b12842db92bb50556e4e56535068b81d8d85174c"
    ),
    "b167-radii-analysis.py.txt": (
        "a66191c5ca8cef2ddb3580d324054e9b3cc80e508c9e7fd8011d00d4941c1e66"
    ),
    "b167-resource-manifest.json": (
        "5e890b38b19ece23653bf0c9fa49c3918108af7014c4c402b414c357e51b22f3"
    ),
    "b167-rho12-cholesky-residual-audit.py.txt": (
        "2a93a39f31d01100ae34f41bf50d30d053b1fd5c3af1229d2b8b5ebdcb9764af"
    ),
    "b167-rho12-cross-pilot.py.txt": (
        "ae330c6c2f560dfcf9718361479f94ac1e9f117c7b452b266438df38f1d74d4e"
    ),
    "b167-rho12-cross-tail.json": (
        "509021c5bd4562347c67bfac86cdd439e386cb38d46cf61fa0bd4c2e74ff85b3"
    ),
    "b167-rho12-dense-hessian.py.txt": (
        "ea1fda4edcb69565e93e3557c94003b8d49de64fc671bc929cbca66136639627"
    ),
    "b167-rho12-direct-entries.json": (
        "c7b598969641e903e9f1f3c0b45b34c2749c2d57a820b88a174ee1e454aeef08"
    ),
    "b167-rho12-direct-entries.py.txt": (
        "84409de90e284ac914833667d1bddbc2d6ad44dd23b312218155dc83aaaf7084"
    ),
    "b167-rho12-gauge-safe-lanczos.py.txt": (
        "4a7c21cae7142cf6346d4dbce98aff716f006f6d74073f260f41c5f84f52128a"
    ),
    "b167-rho12-low-hessian.json": (
        "18228f4c6cc750ff03d9531fdd1fc5d5bd81feb23d3807438876242ec8e83187"
    ),
    "b167-ward-gate.json": ("0be4fde26d0154d3217becdd0268ce8c396be10945784c9637f702da5123064b"),
    "b167-ward-gate.py.txt": ("5714ec536b13d19c48530459d4cee24e72374bc7c7021a9a51d7f6ef02775ba8"),
}

FiniteFloat = Annotated[float, Strict(), Field(allow_inf_nan=False)]
PositiveFloat = Annotated[float, Strict(), Field(gt=0.0, allow_inf_nan=False)]
PositiveInt = Annotated[int, Strict(), Field(ge=1)]
Sha256Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]


class StrictEvidence(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)


class ArtifactRecord(StrictEvidence):
    name: ArtifactName
    sha256: Sha256Digest


class Dimensions(StrictEvidence):
    representatives: Literal[3561]
    real_coordinates: Literal[14244]
    gauge_rank: Literal[4]
    slice_coordinates: Literal[14240]


class TruncationTransfer(StrictEvidence):
    radius: Literal[12]
    x_squared_distance: PositiveFloat
    x_distance: PositiveFloat
    rho14_x_squared_outside: PositiveFloat
    global_hessian_lipschitz: PositiveFloat
    hessian_transfer: PositiveFloat
    directed: Literal[False]


class Rho10Correction(StrictEvidence):
    raw_coefficient_squared_outside: PositiveFloat
    x_squared_outside: PositiveFloat
    x_distance: PositiveFloat
    hessian_transfer: PositiveFloat
    lesson: Literal["raw coefficient norm is not the X norm"]


class DenseAudit(StrictEvidence):
    target: PositiveFloat
    reported_residual_infinity: PositiveFloat
    replay_residual_infinity_minimum: PositiveFloat
    replay_residual_infinity_maximum: PositiveFloat
    dot_product_gamma: PositiveFloat
    product_roundoff_infinity: PositiveFloat
    llt_minimum_lower_floating: PositiveFloat
    margin_before_input_hessian_error: PositiveFloat
    interval_directed: Literal[False]


class DenseLowReport(StrictEvidence):
    schema_version: Literal["b167-rho12-low-hessian-v1"]
    scope: Literal["floating_dense_preflight_no_certificate"]
    dimensions: Dimensions
    grid_size: Literal[40]
    workers: Literal[32]
    symmetry_maximum: PositiveFloat
    build_wall_seconds: PositiveFloat
    floating_coercivity_target: PositiveFloat
    floating_cholesky_passed: Literal[True]
    cholesky_minimum_diagonal: PositiveFloat
    audit: DenseAudit
    input_entries_interval_directed: Literal[False]


class CrossPower(StrictEvidence):
    iterations: Literal[40]
    estimate: PositiveFloat
    classification: Literal["lower_estimate_only"]
    upper_bound_proved: Literal[False]


class TailRitz(StrictEvidence):
    steps: Literal[60]
    minimum: FiniteFloat
    maximum: FiniteFloat
    classification: Literal["sampled_not_spectral_bounds"]


class AnalyticTail(StrictEvidence):
    cutoff: Literal[12]
    q: PositiveFloat
    coercivity: PositiveFloat
    formula: Literal["6/D-(6*q)/D+3/(E*K^2)"]
    interval_directed: Literal[False]


class CrossTailReport(StrictEvidence):
    schema_version: Literal["b167-rho12-cross-tail-v1"]
    scope: Literal["floating_power_and_ritz_no_certificate"]
    container_radius: Literal[24]
    container_representatives: Literal[28873]
    container_coordinates: Literal[115492]
    low_coordinates: Literal[14244]
    tail_coordinates: Literal[101248]
    cross_power: CrossPower
    tail_ritz: TailRitz
    analytic_tail: AnalyticTail
    wall_seconds: PositiveFloat


class DirectEntry(StrictEvidence):
    left: int
    right: int
    direct: FiniteFloat
    frozen: FiniteFloat
    absolute_error: FiniteFloat


class DirectEntryReport(StrictEvidence):
    schema_version: Literal["b167-rho12-direct-entries-v1"]
    scope: Literal["selected_floating_entry_comparison_no_interval_enclosure"]
    rows: tuple[DirectEntry, DirectEntry, DirectEntry, DirectEntry]
    all_twenty_row_maximum_absolute_error: PositiveFloat
    input_entries_interval_directed: Literal[False]


class HypotheticalScenario(StrictEvidence):
    low_coercivity: PositiveFloat
    beta_upper: PositiveFloat
    tail_coercivity: PositiveFloat
    two_by_two_coercivity: PositiveFloat
    transferred_coercivity: PositiveFloat
    low_schur_before_transfer: PositiveFloat
    low_schur_after_transfer: PositiveFloat
    beta_ceiling_for_positive_transferred_coercivity: PositiveFloat
    residual: PositiveFloat
    inverse_bound: PositiveFloat
    y: PositiveFloat
    z2: PositiveFloat
    corrected_half_factor_discriminant: PositiveFloat
    lower_radius: PositiveFloat
    contraction_ceiling: PositiveFloat
    premise_is_directed: Literal[False]


class RadiiReport(StrictEvidence):
    schema_version: Literal["b167-fixed-slice-radii-v1"]
    scope: Literal["floating_hypothetical_radii_no_certificate"]
    cubic_embedding_rational: Literal["143/500"]
    global_hessian_lipschitz: PositiveFloat
    final_rho16_residual: PositiveFloat
    denominator_radius_floor: PositiveFloat
    truncation: TruncationTransfer
    rho10_correction: Rho10Correction
    hypothetical: HypotheticalScenario


class WardReport(StrictEvidence):
    schema_version: Literal["b167-fixed-slice-ward-v1"]
    scope: Literal["floating_ward_invertibility_no_certificate"]
    fixed_slice: Literal["rho12 gauges extended to rho16"]
    gauge_orthonormal_defect: PositiveFloat
    ward_matrix: tuple[
        tuple[FiniteFloat, FiniteFloat, FiniteFloat, FiniteFloat],
        tuple[FiniteFloat, FiniteFloat, FiniteFloat, FiniteFloat],
        tuple[FiniteFloat, FiniteFloat, FiniteFloat, FiniteFloat],
        tuple[FiniteFloat, FiniteFloat, FiniteFloat, FiniteFloat],
    ]
    ward_sigma_minimum: PositiveFloat
    ward_norm: PositiveFloat
    raw_lipschitz_frobenius_bound: PositiveFloat
    normalized_lipschitz_bound: PositiveFloat
    normalized_safe_radius: PositiveFloat
    interval_directed: Literal[False]


class LanczosReport(StrictEvidence):
    schema_version: Literal["b167-gauge-safe-lanczos-v1"]
    scope: Literal["floating_gauge_safe_lanczos_no_spectral_certificate"]
    steps: PositiveInt
    minimum_ritz: FiniteFloat
    maximum_ritz: FiniteFloat
    maximum_ritz_residual: PositiveFloat
    maximum_gauge_component: PositiveFloat
    reprojects_after_reorthogonalization: Literal[True]
    leaking_run_gauge_component: PositiveFloat
    leakage_failure_mode: Literal[
        "unprojected roundoff isolates exact gauge zero after physical spectrum converges"
    ]


class ScratchResource(StrictEvidence):
    path: Literal["/tmp/b167_rho12_hessian.npy"]
    bytes: Literal[1623132416]
    sha256: Sha256Digest
    tracked: Literal[False]
    reproducible_scratch_only: Literal[True]
    required_for_portable_evidence_validation: Literal[False]
    builder: Literal["b167-rho12-dense-hessian.py.txt"]


class ResourceManifest(StrictEvidence):
    schema_version: Literal["b167-resource-manifest-v1"]
    resources: tuple[ScratchResource]


class ProofBlockers(StrictEvidence):
    low_hessian_entries_interval_directed: Literal[False]
    low_cholesky_interval_directed: Literal[False]
    beta_upper_interval_directed: Literal[False]
    analytic_tail_interval_directed: Literal[False]
    center_transfer_interval_directed: Literal[False]
    final_residual_interval_directed: Literal[False]
    forced_h2_to_h3_bootstrap_proved: Literal[False]
    ward_gate_interval_directed: Literal[False]


class TruthBoundary(StrictEvidence):
    numerical_architecture_viable: Literal[True]
    fixed_slice_stationary_point_certified: Literal[False]
    coercivity_certified: Literal[False]
    radii_polynomial_certified: Literal[False]
    ward_multiplier_elimination_certified: Literal[False]
    local_maximum_certified: Literal[False]
    global_maximizer_certified: Literal[False]
    sharp_constant_certified: Literal[False]
    trajectory_theorem_proved: Literal[False]
    regularity_theorem_proved: Literal[False]
    clay_problem_solved: Literal[False]
    verdict: Literal["STOP_DIRECTED_BOUNDS_REQUIRED"]


class SummaryReport(StrictEvidence):
    schema_version: Literal["b167-fixed-slice-radii-preflight-v1"]
    scope: Literal["fixed_slice_floating_preflight_no_proof"]
    artifacts: tuple[ArtifactRecord, ...]
    dimensions: Dimensions
    proof_blockers: ProofBlockers
    truth_boundary: TruthBoundary


def _read(name: ArtifactName) -> JsonText:
    return (EVIDENCE / name).read_text()


def test_b167_all_json_is_strict_and_all_tracked_artifacts_are_hash_locked() -> None:
    summary = SummaryReport.model_validate_json(_read("b167-summary.json"), strict=True)
    expected = {row.name: row.sha256 for row in summary.artifacts}
    assert len(expected) == len(summary.artifacts)
    assert expected == EXPECTED_ARTIFACT_SHA256
    for name, digest in EXPECTED_ARTIFACT_SHA256.items():
        assert hashlib.sha256((EVIDENCE / name).read_bytes()).hexdigest() == digest

    DenseLowReport.model_validate_json(_read("b167-rho12-low-hessian.json"), strict=True)
    CrossTailReport.model_validate_json(_read("b167-rho12-cross-tail.json"), strict=True)
    DirectEntryReport.model_validate_json(_read("b167-rho12-direct-entries.json"), strict=True)
    RadiiReport.model_validate_json(_read("b167-radii-analysis.json"), strict=True)
    WardReport.model_validate_json(_read("b167-ward-gate.json"), strict=True)
    LanczosReport.model_validate_json(_read("b167-gauge-safe-lanczos.json"), strict=True)
    ResourceManifest.model_validate_json(_read("b167-resource-manifest.json"), strict=True)


def test_b167_dimensions_transfer_tail_schur_and_corrected_radii_arithmetic() -> None:
    summary = SummaryReport.model_validate_json(_read("b167-summary.json"), strict=True)
    assert summary.dimensions.real_coordinates == 4 * summary.dimensions.representatives
    assert summary.dimensions.slice_coordinates == (
        summary.dimensions.real_coordinates - summary.dimensions.gauge_rank
    )

    radii = RadiiReport.model_validate_json(_read("b167-radii-analysis.json"), strict=True)
    truncation = radii.truncation
    low_report = DenseLowReport.model_validate_json(
        _read("b167-rho12-low-hessian.json"),
        strict=True,
    )
    assert low_report.floating_coercivity_target == 0.5
    assert low_report.audit.target == 0.1
    assert truncation.x_distance**2 == pytest.approx(
        truncation.x_squared_distance,
        rel=2e-15,
    )

    rho16_values = np.asarray(
        json.loads(
            (
                ROOT / "research" / "runs" / "b166-radial-newton" / "b166_rho16_parameters.json"
            ).read_text()
        ),
        dtype=np.float64,
    )
    rho16_support = tuple(
        mode
        for mode in (
            (first, second, third)
            for first in range(-15, 16)
            for second in range(-15, 16)
            for third in range(-15, 16)
            if (first, second, third) != (0, 0, 0)
            and first * first + second * second + third * third < 16**2
        )
        if next(component for component in mode if component != 0) > 0
    )
    retained_indices = np.asarray(
        [
            coordinate
            for index, mode in enumerate(rho16_support)
            if sum(component * component for component in mode) < 12**2
            for coordinate in range(4 * index, 4 * index + 4)
        ],
        dtype=np.int64,
    )
    normalized_truncation = np.zeros_like(rho16_values)
    normalized_truncation[retained_indices] = rho16_values[retained_indices] / np.linalg.norm(
        rho16_values[retained_indices]
    )
    x_weights = np.repeat(
        np.asarray(
            [
                math.sqrt(2.0) * sum(component * component for component in mode)
                for mode in rho16_support
            ],
            dtype=np.float64,
        ),
        4,
    )
    weighted_difference = x_weights * (rho16_values - normalized_truncation)
    reconstructed_distance_squared = float(np.dot(weighted_difference, weighted_difference))
    assert truncation.x_squared_distance == reconstructed_distance_squared
    assert truncation.hessian_transfer == pytest.approx(
        truncation.global_hessian_lipschitz * truncation.x_distance,
        rel=2e-15,
    )

    cross = CrossTailReport.model_validate_json(_read("b167-rho12-cross-tail.json"), strict=True)
    assert cross.analytic_tail.coercivity == pytest.approx(
        6.0 / 3.332932259456328
        - 6.0 * cross.analytic_tail.q / 3.332932259456328
        + 3.0 / (1.1947897158271594 * 12.0**2),
        rel=2e-15,
    )
    assert cross.cross_power.classification == "lower_estimate_only"
    assert not cross.cross_power.upper_bound_proved

    scenario = radii.hypothetical
    assert scenario.low_coercivity == 0.1
    assert scenario.beta_upper == 0.2
    mu = 0.5 * (
        scenario.low_coercivity
        + scenario.tail_coercivity
        - math.sqrt(
            (scenario.low_coercivity - scenario.tail_coercivity) ** 2 + 4.0 * scenario.beta_upper**2
        )
    )
    assert scenario.two_by_two_coercivity == pytest.approx(mu, rel=2e-15)
    assert scenario.transferred_coercivity == pytest.approx(
        mu - truncation.hessian_transfer,
        rel=2e-15,
    )
    assert scenario.low_schur_before_transfer == pytest.approx(
        scenario.low_coercivity - scenario.beta_upper**2 / scenario.tail_coercivity,
        rel=2e-15,
    )
    assert scenario.low_schur_after_transfer == pytest.approx(
        scenario.low_coercivity
        - truncation.hessian_transfer
        - scenario.beta_upper**2 / (scenario.tail_coercivity - truncation.hessian_transfer),
        rel=2e-15,
    )
    assert scenario.beta_ceiling_for_positive_transferred_coercivity == pytest.approx(
        math.sqrt(
            (scenario.low_coercivity - truncation.hessian_transfer)
            * (scenario.tail_coercivity - truncation.hessian_transfer)
        ),
        rel=2e-15,
    )
    assert scenario.inverse_bound == pytest.approx(1.0 / scenario.transferred_coercivity)
    assert scenario.y == pytest.approx(scenario.residual / scenario.transferred_coercivity)
    assert scenario.z2 == pytest.approx(
        radii.global_hessian_lipschitz / scenario.transferred_coercivity
    )
    discriminant = 1.0 - 2.0 * scenario.y * scenario.z2
    assert scenario.corrected_half_factor_discriminant == pytest.approx(discriminant)
    assert scenario.lower_radius == pytest.approx(
        2.0 * scenario.y / (1.0 + math.sqrt(discriminant)),
        rel=2e-15,
    )
    assert scenario.contraction_ceiling == pytest.approx(1.0 / scenario.z2)


def test_b167_external_dense_matrix_is_manifested_but_not_required_or_tracked() -> None:
    manifest = ResourceManifest.model_validate_json(
        _read("b167-resource-manifest.json"),
        strict=True,
    )
    resource = manifest.resources[0]
    assert resource.sha256 == "3a320c6d755ece03246647abfdbad7a97c41b719fd2d2acce1080274ce7aebaf"
    assert not resource.tracked
    assert resource.reproducible_scratch_only
    assert not resource.required_for_portable_evidence_validation
    assert not any(path.suffix == ".npy" for path in EVIDENCE.iterdir())


def test_b167_false_proof_and_false_beta_upper_mutations_are_rejected() -> None:
    summary_text = _read("b167-summary.json")
    summary = SummaryReport.model_validate_json(summary_text, strict=True)
    assert summary.truth_boundary.numerical_architecture_viable
    assert summary.truth_boundary.verdict == "STOP_DIRECTED_BOUNDS_REQUIRED"
    assert all(
        value is False for value in summary.proof_blockers.model_dump(mode="python").values()
    )
    assert all(
        value is False
        for name, value in summary.truth_boundary.model_dump(mode="python").items()
        if name not in {"numerical_architecture_viable", "verdict"}
    )

    false_stationary = summary_text.replace(
        '"fixed_slice_stationary_point_certified": false',
        '"fixed_slice_stationary_point_certified": true',
    )
    false_global = summary_text.replace(
        '"global_maximizer_certified": false',
        '"global_maximizer_certified": true',
    )
    false_bootstrap = summary_text.replace(
        '"forced_h2_to_h3_bootstrap_proved": false',
        '"forced_h2_to_h3_bootstrap_proved": true',
    )
    unknown_proof = summary_text.replace(
        '"clay_problem_solved": false',
        '"clay_problem_solved": false, "proof_obtained": true',
    )
    for mutation in (false_stationary, false_global, false_bootstrap, unknown_proof):
        with pytest.raises(ValidationError):
            SummaryReport.model_validate_json(mutation, strict=True)

    cross_text = _read("b167-rho12-cross-tail.json")
    false_upper = cross_text.replace('"upper_bound_proved": false', '"upper_bound_proved": true')
    with pytest.raises(ValidationError):
        CrossTailReport.model_validate_json(false_upper, strict=True)


def test_b167_prose_keeps_the_numerical_and_proof_boundaries_explicit() -> None:
    dossier = (ROOT / "research" / "b167-fixed-slice-radii-preflight.md").read_text()
    readme = (EVIDENCE / "README.md").read_text()
    combined = dossier + "\n" + readme
    required_phrases = (
        "HARD STOP",
        "lower estimate, not an upper bound",
        "corrected factor `1/2`",
        "no stationary point",
        "no local maximum",
        "no global maximizer",
        "not self-contained bytes",
        "gauge leakage",
    )
    for phrase in required_phrases:
        assert phrase in combined
