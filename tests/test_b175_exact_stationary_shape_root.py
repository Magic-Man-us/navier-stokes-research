from __future__ import annotations

import copy
import hashlib
import shutil
from collections.abc import Callable
from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest
from pydantic import BaseModel, ValidationError

from ns_persistence.certification import stationary_shape_root as shape_root_module
from ns_persistence.certification.stationary_center_bridge import (
    B170CanonicalCenterBridgeCertificate,
)
from ns_persistence.certification.stationary_shape_root import (
    CENTER_COERCIVITY,
    CENTER_DISTANCE,
    CONTRACTION_BOUND,
    CROSS_NORM,
    D_MINUS_FLOOR,
    DELTA_TARGET,
    DIMENSIONAL_DISCRIMINANT,
    E_MINUS_FLOOR,
    EXPECTED_B171_RESIDUAL_UPPER,
    K3_TARGET,
    LOW_COERCIVITY,
    NORMALIZED_DISCRIMINANT,
    ROOT_COERCIVITY,
    ROOT_RADIUS,
    S_MINUS_FLOOR,
    SCHUR_DETERMINANT,
    SCHUR_RADICAND,
    SCHUR_RATIONAL_LOWER,
    TAIL_COERCIVITY,
    TOTAL_RADIUS,
    TRANSFER_UPPER,
    TWO_Y_Z2,
    UNAPPROVED_SHA256,
    WARD_PERTURBATION_UPPER,
    WARD_SIGMA_GAP,
    Y_TARGET,
    Z2_TARGET,
    B175EvidenceSummary,
    B175StationaryShapeRootCertificate,
    D3Ledger,
    ExactRational,
    FunctionSpaceLedger,
    RadiiLedger,
    ResidualLedger,
    SchurLedger,
    StationarityLedger,
    TransferLedger,
    TruthBoundary,
    WardLedger,
    _spaces_ledger,
    _stationarity_ledger,
    _truth_boundary,
    _validate_b170_distance_semantics,
    build_b175_stationary_shape_root,
    build_b175_summary,
    d3_ledger,
    dependency_artifacts,
    radii_ledger,
    residual_ledger,
    schur_ledger,
    transfer_ledger,
    ward_ledger,
)

ROOT = Path(__file__).resolve().parents[1]
B170_CERTIFICATE = (
    ROOT / "research" / "runs" / "b170-canonical-center" / "b170-canonical-center-bridge.json"
)
PROOF = ROOT / "proofs" / "b175-exact-stationary-shape-root.md"
EVIDENCE = ROOT / "research" / "runs" / "b175-exact-stationary-shape-root"
EVIDENCE_README = EVIDENCE / "README.md"
CERTIFICATE = EVIDENCE / "b175-exact-stationary-shape-root.json"
SUMMARY = EVIDENCE / "b175-summary.json"

EXPECTED_MATHEMATICAL_SHA256 = "43fb042749017f833315b72e89af28150ba2bb8916047263378108d429a934c7"
EXPECTED_CERTIFICATE_SHA256 = "03ed25ef00ad8c0a8c6e9c9aca96808e1849cb4b2dc2026d259fb4735f69b1f7"
EXPECTED_SUMMARY_SHA256 = "a184e1334c87de67daad676e3006208ae9b7aff84b9ca5b3a0c09fa9f104e4f9"
EXPECTED_ARTIFACT_HASHES = {
    "src/ns_persistence/certification/stationary_shape_root.py": (
        "db9c90de462679ae5303eab88db86f9253195eb00420ac7616f1f29eb019da30"
    ),
    "proofs/b175-exact-stationary-shape-root.md": (
        "4f72c75c0669def53741ee7a3f2b1517962e1e667a2658c53e914ca988675953"
    ),
    "research/runs/b175-exact-stationary-shape-root/README.md": (
        "fb531320cc8c783c94ef4739ee0b491752139549a29dd67f47f3af670f90991f"
    ),
    "research/runs/b175-exact-stationary-shape-root/b175-exact-stationary-shape-root.json": (
        EXPECTED_CERTIFICATE_SHA256
    ),
}
EXPECTED_DEPENDENCIES = (
    (
        "b168_python_source",
        "src/ns_persistence/certification/stationary_tail_multiplier.py",
        "0833f4e9b003c93369a7a77333eff6dd7b44852a0e5a2ba0d6017ffb1063c815",
    ),
    (
        "b168_certificate",
        "research/runs/b168-directed-tail/b168-directed-tail-multiplier.json",
        "435f5672483dcd7c137bdcb84d755cb92cc0ea8dba402b5cc6fad128f73bb3f7",
    ),
    (
        "b168_summary",
        "research/runs/b168-directed-tail/b168-summary.json",
        "e037d8f80f26aec92f653fd873d9a6278d67b84ff9be58dff7ec936db94fb90e",
    ),
    (
        "b169_python_source",
        "src/ns_persistence/certification/forced_stationary_regularity.py",
        "60d4e7f903ded8b4e876a8c2b74f4b21e10e3de3f657ae93c329efeee22a3cf2",
    ),
    (
        "b169_certificate",
        "research/runs/b169-forced-regularity/b169-forced-regularity-certificate.json",
        "4dc1c6235855c7997a881968d13ddb09ae0f5396e3d1c76003f758442d17246b",
    ),
    (
        "b169_proof",
        "proofs/b169-forced-stationary-shape-regularity.md",
        "8e3a2a772a6278fbf41dfa69e8432f51a7a7fd4d540fe27fba7fac936cbca214",
    ),
    (
        "b170_python_source",
        "src/ns_persistence/certification/stationary_center_bridge.py",
        "dbfd19a0c9a043609e7d22e3f90d8f2ab130163ed7f439b0409723024738e6b6",
    ),
    (
        "b170_certificate",
        "research/runs/b170-canonical-center/b170-canonical-center-bridge.json",
        "80a13e3aa489b52bea2a11a30aba7f88b1d3f6f89d604510c05090430ec06646",
    ),
    (
        "b170_summary",
        "research/runs/b170-canonical-center/b170-summary.json",
        "51bcae41757fca29ea64b94ff4cd972fd72f6945e3040307c7fcc2f8bdfe28a8",
    ),
    (
        "b171_python_source",
        "src/ns_persistence/certification/stationary_restricted_residual.py",
        "9141e44a228c8ac8aaae3b3195813fda4d3925d958ba8962aa57ce0d2ca552bb",
    ),
    (
        "b171_certificate",
        "research/runs/b171-exact-restricted-residual/b171-exact-restricted-residual-certificate.json",
        "621827cbc393ffaf1e08d642a791236ce074e29560fd22457a5c6a8afd0f1391",
    ),
    (
        "b171_summary",
        "research/runs/b171-exact-restricted-residual/b171-summary.json",
        "87a1c7068b7ae5a8b994e489cb8fc03d033831d18b57dc3e609e3698a85ad669",
    ),
    (
        "b172_python_source",
        "src/ns_persistence/certification/stationary_low_block.py",
        "ef668240294471e326d0c90b863b07459f18eee60f249c8545609ce40eb2cae4",
    ),
    (
        "b172_cpp_verifier",
        "research/runs/b172-exact-low-block/b172-direct-low-block.cpp",
        "b29f775fb77157674782cadc3c7206b2956f8399b98c02dd1940fe2df6bb550a",
    ),
    (
        "b172_certificate",
        "research/runs/b172-exact-low-block/b172-exact-low-block-coercivity.json",
        "ffdd4a71f83ce854ab0ce4b321bcd7d690ff6c7c6a110e7743a19d55c2a99251",
    ),
    (
        "b172_summary",
        "research/runs/b172-exact-low-block/b172-summary.json",
        "4456a7d9cad37a2d2bd3a14bcec06c0fea17ace9d4220fe5c728505d926c89ed",
    ),
    (
        "b173_python_source",
        "src/ns_persistence/certification/stationary_low_collar.py",
        "c4a04c6dc76fbe4617873bc1347bd8fe6cea8b058518c8bf58c4052aeafc97f6",
    ),
    (
        "b173_cpp_verifier",
        "research/runs/b173-exact-low-collar/b173-direct-low-collar.cpp",
        "f19cb05e08a1cb13ba320de32631da2680296c79cd1f68a2eb05ccbaaab732a1",
    ),
    (
        "b173_certificate",
        "research/runs/b173-exact-low-collar/b173-exact-low-collar-cross.json",
        "959d52554707877f38be3c29e6345bb7322fa0f7d98e5af36cef1f54530fd04d",
    ),
    (
        "b173_summary",
        "research/runs/b173-exact-low-collar/b173-summary.json",
        "25fb61f334cda40363a5b04b3213024b6b0ae8c02d47be69f21cb1259b2ac8f8",
    ),
    (
        "b174_python_source",
        "src/ns_persistence/certification/stationary_tail_coercivity.py",
        "a6baa3abb509fc0850180b0a6b61c4558e4f14e14c67d021f74dc13971eb7a50",
    ),
    (
        "b174_certificate",
        "research/runs/b174-exact-tail-coercivity/b174-exact-tail-coercivity.json",
        "d6e4fa060bb8d0657f7e09cf665e3f5fcf09513fca590fd7b43657e3366ca405",
    ),
    (
        "b174_summary",
        "research/runs/b174-exact-tail-coercivity/b174-summary.json",
        "98866419ab9eb64b9929c80e30eedb0ebb0252795dfb53223e8b3667433563d4",
    ),
)

# Hostile mutation tests intentionally operate on unvalidated serialized trees.
type JsonPayload = dict[str, Any]


def _payload(model: BaseModel) -> JsonPayload:
    payload = model.model_dump(mode="json")
    if not isinstance(payload, dict):
        raise TypeError("the hostile-mutation payload must be a JSON object")
    return copy.deepcopy(payload)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _certificate() -> B175StationaryShapeRootCertificate:
    return B175StationaryShapeRootCertificate.model_validate_json(
        CERTIFICATE.read_text(), strict=True
    )


def _summary() -> B175EvidenceSummary:
    return B175EvidenceSummary.model_validate_json(SUMMARY.read_text(), strict=True)


def _validated_summary(candidate: B175EvidenceSummary | None = None) -> B175EvidenceSummary:
    summary = _summary() if candidate is None else B175EvidenceSummary.model_validate(candidate)
    if {row.path: row.sha256 for row in summary.artifacts} != EXPECTED_ARTIFACT_HASHES:
        raise ValueError("the independently locked B175 artifact map drifted")
    return summary


def test_b175_frozen_certificate_and_summary_reconstruct_from_sealed_bytes() -> None:
    certificate = _certificate()
    summary = _validated_summary()
    replay = build_b175_stationary_shape_root(ROOT)
    replay_summary = build_b175_summary(ROOT, PROOF, EVIDENCE_README, CERTIFICATE)
    assert replay.model_dump() == certificate.model_dump()
    assert replay_summary.model_dump() == summary.model_dump()
    assert certificate.mathematical_sha256 == EXPECTED_MATHEMATICAL_SHA256
    assert summary.mathematical_sha256 == EXPECTED_MATHEMATICAL_SHA256
    assert _sha256(CERTIFICATE) == EXPECTED_CERTIFICATE_SHA256
    assert _sha256(SUMMARY) == EXPECTED_SUMMARY_SHA256
    assert {row.path: row.sha256 for row in summary.artifacts} == EXPECTED_ARTIFACT_HASHES
    for relative_path, expected_sha256 in EXPECTED_ARTIFACT_HASHES.items():
        assert _sha256(ROOT / relative_path) == expected_sha256


def test_b175_frozen_certificate_rejects_dependency_and_digest_mutations() -> None:
    certificate = _certificate()
    forged_dependency = certificate.source.dependencies[0].model_copy(update={"sha256": "0" * 64})
    forged_source = certificate.source.model_copy(
        update={"dependencies": (forged_dependency, *certificate.source.dependencies[1:])}
    )
    forged_certificate = certificate.model_copy(update={"source": forged_source})
    with pytest.raises(ValidationError, match="dependency closure"):
        B175StationaryShapeRootCertificate.model_validate(forged_certificate)

    forged_digest = certificate.model_copy(update={"mathematical_sha256": "0" * 64})
    with pytest.raises(ValidationError, match="mathematical digest"):
        B175StationaryShapeRootCertificate.model_validate(forged_digest)


def test_b175_summary_rejects_missing_artifact_and_changed_digest() -> None:
    summary = _summary()
    missing = summary.model_copy(update={"artifacts": summary.artifacts[:-1]})
    with pytest.raises(ValidationError):
        _validated_summary(missing)

    changed_row = summary.artifacts[0].model_copy(update={"sha256": "0" * 64})
    changed = summary.model_copy(update={"artifacts": (changed_row, *summary.artifacts[1:])})
    with pytest.raises(ValueError, match="independently locked"):
        _validated_summary(changed)


def test_b175_independently_locks_every_sealed_dependency() -> None:
    certificate = _certificate()
    observed = tuple((row.role, row.path, row.sha256) for row in certificate.source.dependencies)
    assert observed == EXPECTED_DEPENDENCIES
    for _, relative_path, expected_sha256 in EXPECTED_DEPENDENCIES:
        assert _sha256(ROOT / relative_path) == expected_sha256


def test_b175_dependency_gate_rejects_missing_changed_and_unapproved_bytes(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    with pytest.raises(FileNotFoundError, match="dependency is missing"):
        dependency_artifacts(tmp_path)

    for _, relative_path, _ in EXPECTED_DEPENDENCIES:
        destination = tmp_path / relative_path
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / relative_path, destination)
    changed_path = tmp_path / EXPECTED_DEPENDENCIES[0][1]
    changed_path.write_bytes(changed_path.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="dependency drifted"):
        dependency_artifacts(tmp_path)

    unapproved = (
        (*EXPECTED_DEPENDENCIES[0][:2], UNAPPROVED_SHA256),
        *EXPECTED_DEPENDENCIES[1:],
    )
    monkeypatch.setattr(shape_root_module, "EXPECTED_DEPENDENCIES", unapproved)
    with pytest.raises(ValueError, match="dependency is not approved"):
        dependency_artifacts(ROOT)


def test_b175_schur_and_one_time_transfer_are_exact() -> None:
    schur = schur_ledger()
    transfer = transfer_ledger()
    assert schur.low_coercivity.as_fraction() == LOW_COERCIVITY == Fraction(19, 125)
    assert schur.cross_norm.as_fraction() == CROSS_NORM == Fraction(3, 20)
    assert schur.tail_coercivity.as_fraction() == TAIL_COERCIVITY == Fraction(11, 25)
    assert schur.determinant.as_fraction() == SCHUR_DETERMINANT == Fraction(2219, 50_000)
    assert schur.radicand.as_fraction() == SCHUR_RADICAND == Fraction(10_809, 62_500)
    assert schur.rational_lower.as_fraction() == SCHUR_RATIONAL_LOWER == Fraction(11, 125)
    assert schur.sqrt_numerator < schur.sqrt_integer_upper**2
    assert transfer.subtraction_count == 1
    assert transfer.center_transfer.as_fraction() == TRANSFER_UPPER == Fraction(93, 20_000)
    assert transfer.center_coercivity.as_fraction() == CENTER_COERCIVITY == Fraction(1667, 20_000)
    assert CENTER_COERCIVITY - Fraction(1, 12) == Fraction(1, 60_000)


def test_b175_extended_d3_bound_covers_the_whole_root_ball() -> None:
    ledger = d3_ledger()
    assert ledger.center_distance.as_fraction() == CENTER_DISTANCE
    assert ledger.root_radius.as_fraction() == ROOT_RADIUS
    assert ledger.total_radius.as_fraction() == TOTAL_RADIUS
    assert CENTER_DISTANCE + ROOT_RADIUS == TOTAL_RADIUS == Fraction(1917, 10**12)
    assert ledger.enstrophy_minus.lower.as_fraction() > E_MINUS_FLOOR
    assert ledger.dissipation_minus.lower.as_fraction() > D_MINUS_FLOOR
    assert ledger.stretching_minus.lower.as_fraction() > S_MINUS_FLOOR
    assert ledger.k3.upper.as_fraction() < K3_TARGET
    assert Fraction(2_438_940) < ledger.k3.upper.as_fraction() < Fraction(2_438_941)


@pytest.mark.parametrize("field", ("target", "strict_target_proved"))
def test_b175_rejects_a_forged_b170_distance_contract(field: str) -> None:
    center = B170CanonicalCenterBridgeCertificate.model_validate_json(
        B170_CERTIFICATE.read_text(), strict=True
    )
    update: dict[str, object]
    if field == "target":
        update = {"target": center.distance.target.model_copy(update={"numerator": 1})}
    else:
        update = {"strict_target_proved": False}
    forged_distance = center.distance.model_copy(update=update)
    forged_center = center.model_copy(update={"distance": forged_distance})
    with pytest.raises(ValueError, match="strict center-distance target"):
        _validate_b170_distance_semantics(forged_center)


def test_b175_residual_and_radii_polynomial_close_exactly() -> None:
    residual = residual_ledger()
    radii = radii_ledger()
    assert residual.b171_directed_upper.as_fraction() == EXPECTED_B171_RESIDUAL_UPPER
    assert EXPECTED_B171_RESIDUAL_UPPER < DELTA_TARGET == Fraction(1, 10**12)
    assert radii.y_target.as_fraction() == Y_TARGET == Fraction(1, 83_350_000_000)
    assert radii.z2_target.as_fraction() == Z2_TARGET == Fraction(48_780_000_000, 1667)
    assert radii.two_y_z2.as_fraction() == TWO_Y_Z2 == Fraction(9756, 13_894_445)
    assert radii.dimensional_discriminant.as_fraction() == DIMENSIONAL_DISCRIMINANT
    assert radii.normalized_discriminant.as_fraction() == NORMALIZED_DISCRIMINANT
    assert radii.lower_polynomial_value.as_fraction() > 0
    assert radii.upper_polynomial_value.as_fraction() < 0
    assert radii.root_lower.as_fraction() < radii.root_upper.as_fraction() == ROOT_RADIUS
    assert radii.contraction_bound.as_fraction() == CONTRACTION_BOUND < 1
    assert radii.root_coercivity.as_fraction() == ROOT_COERCIVITY > 0


def test_b175_spaces_and_ward_gate_use_the_semantic_slice() -> None:
    spaces = _spaces_ledger()
    ward = ward_ledger()
    observed_rows = tuple(
        (row.mode, row.component, row.rho12_index, row.rho32_index) for row in spaces.fixed_rows
    )
    assert observed_rows == (
        ((0, 0, 1), 0, 0, 0),
        ((0, 1, 0), 2, 90, 250),
        ((1, 0, 0), 1, 1745, 12817),
        ((1, 0, 0), 0, 1744, 12816),
    )
    assert ward.total_radius.as_fraction() == TOTAL_RADIUS
    assert ward.perturbation_upper.as_fraction() == WARD_PERTURBATION_UPPER
    assert ward.remaining_sigma_lower.as_fraction() == WARD_SIGMA_GAP > 0


def test_b175_stationarity_sequence_is_noncircular_and_narrow() -> None:
    stationarity = _stationarity_ledger()
    truth = _truth_boundary()
    assert stationarity.proof_order == (
        "restricted_root",
        "annihilator_multiplier",
        "noncircular_B169_bootstrap",
        "amplitude_and_translation_Ward",
        "actual_root_Ward_rank",
        "multiplier_zero",
    )
    assert stationarity.multiplier_eliminated is True
    assert truth.exact_stationary_shape_exists is True
    assert truth.fixed_slice_local_coercivity_certified is True
    assert truth.quotient_local_maximality_certified is False
    assert truth.global_maximality_certified is False
    assert truth.navier_stokes_stationary_solution_certified is False
    assert truth.nse_regularity_proved is False
    assert truth.clay_problem_solved is False


@pytest.mark.parametrize(
    ("field", "forged"),
    (
        ("low_coercivity", {"numerator": 3, "denominator": 20}),
        ("cross_norm", {"numerator": 149, "denominator": 1000}),
        ("tail_coercivity", {"numerator": 43, "denominator": 100}),
        ("quadratic_form", "cL*L^2-beta*L*T+cT*T^2"),
        ("determinant", {"numerator": 1, "denominator": 20}),
        ("eigenvalue_formula", "mu12=37/125+sqrt(10809)/500"),
        ("sqrt_integer_upper", 103),
        ("rational_lower", {"numerator": 9, "denominator": 100}),
    ),
)
def test_b175_rejects_schur_mutations(field: str, forged: object) -> None:
    payload = _payload(schur_ledger())
    payload[field] = forged
    with pytest.raises(ValidationError):
        SchurLedger.model_validate(payload, strict=True)


@pytest.mark.parametrize(
    ("field", "forged"),
    (
        ("center_transfer", {"numerator": 92, "denominator": 20_000}),
        ("subtraction_count", 2),
        ("center_coercivity", {"numerator": 1, "denominator": 12}),
        ("center_coercivity_formula", "c0=mu12-2*eta"),
    ),
)
def test_b175_rejects_transfer_mutations(field: str, forged: object) -> None:
    payload = _payload(transfer_ledger())
    payload[field] = forged
    with pytest.raises(ValidationError):
        TransferLedger.model_validate(payload, strict=True)


@pytest.mark.parametrize(
    ("field", "forged"),
    (
        ("center_distance", {"numerator": 381, "denominator": 2_000_000_000_000}),
        ("root_radius", {"numerator": 1, "denominator": 100_000_000_000}),
        ("total_radius", {"numerator": 1905, "denominator": 10**12}),
        ("cubic_constant", {"numerator": 7, "denominator": 25}),
        ("radius_identity", "R=epsilon"),
        ("stable_stretching_loss", "Ccub*((sqrt(D)+R)^3-D^(3/2))"),
        ("third_derivative_formula", "K3=4*s3/S+3*e+/e^2+3*x+/D^2"),
        ("operator_statement", "abs(D3f)<=K3"),
        ("hessian_lipschitz_statement", "sampled_Hessian_drift"),
        ("enstrophy_floor", {"numerator": 6, "denominator": 5}),
        ("dissipation_floor", {"numerator": 10, "denominator": 3}),
        ("stretching_floor", {"numerator": 43, "denominator": 1000}),
        ("k3_target", 2_438_000),
    ),
)
def test_b175_rejects_extended_d3_mutations(field: str, forged: object) -> None:
    payload = _payload(d3_ledger())
    payload[field] = forged
    with pytest.raises(ValidationError):
        D3Ledger.model_validate(payload, strict=True)


@pytest.mark.parametrize(
    ("model_type", "ledger", "field", "forged"),
    (
        (
            ResidualLedger,
            residual_ledger,
            "residual_space",
            "full_X*_rather_than_restricted_K*",
        ),
        (
            ResidualLedger,
            residual_ledger,
            "b171_directed_upper",
            {"numerator": 0, "denominator": 1},
        ),
        (ResidualLedger, residual_ledger, "target", {"numerator": 1, "denominator": 10**11}),
        (
            RadiiLedger,
            radii_ledger,
            "signed_linearization",
            "H0=DF(0)=D2f(v32)|K_is_positive",
        ),
        (
            RadiiLedger,
            radii_ledger,
            "signed_inverse",
            "DF(0)^-1=H0^-1",
        ),
        (
            RadiiLedger,
            radii_ledger,
            "newton_map",
            "T(h)=h-H0^-1F(h)",
        ),
        (
            RadiiLedger,
            radii_ledger,
            "inverse_bound",
            {"numerator": 12, "denominator": 1},
        ),
        (RadiiLedger, radii_ledger, "polynomial", "p(r)=Y+Z2*r^2-r"),
        (
            RadiiLedger,
            radii_ledger,
            "dimensional_polynomial",
            "q(r)=K3*r^2-c0*r+delta",
        ),
        (RadiiLedger, radii_ledger, "k3_target", 2_438_000),
        (
            RadiiLedger,
            radii_ledger,
            "dimensional_discriminant",
            {"numerator": 1, "denominator": 1},
        ),
        (
            RadiiLedger,
            radii_ledger,
            "root_upper",
            {"numerator": 1, "denominator": 100_000_000_000},
        ),
        (
            RadiiLedger,
            radii_ledger,
            "small_root_formula",
            "r_minus=delta/(c0+sqrt(discriminant))",
        ),
        (
            RadiiLedger,
            radii_ledger,
            "contraction_bound",
            {"numerator": 1, "denominator": 1},
        ),
        (RadiiLedger, radii_ledger, "fixed_slice_root_exists", False),
        (
            RadiiLedger,
            radii_ledger,
            "root_coercivity",
            {"numerator": 0, "denominator": 1},
        ),
    ),
)
def test_b175_rejects_residual_and_radii_mutations(
    model_type: type[BaseModel],
    ledger: Callable[[], BaseModel],
    field: str,
    forged: object,
) -> None:
    payload = _payload(ledger())
    payload[field] = forged
    with pytest.raises(ValidationError):
        model_type.model_validate(payload, strict=True)


@pytest.mark.parametrize(
    ("model_type", "ledger", "field", "forged"),
    (
        (FunctionSpaceLedger, _spaces_ledger, "x_space", "X=dot_H1"),
        (FunctionSpaceLedger, _spaces_ledger, "k_dual", "K*=full_X*"),
        (FunctionSpaceLedger, _spaces_ledger, "residual_map", "F(h)=DlogTheta(v12+h)"),
        (WardLedger, ward_ledger, "center_rank_statement", "sampled_sigma>1/2"),
        (
            WardLedger,
            ward_ledger,
            "perturbation_statement",
            "||B*Gamma_drift||<=||w-v12||X",
        ),
        (WardLedger, ward_ledger, "sqrt_two_strict_upper", {"numerator": 1, "denominator": 1}),
        (WardLedger, ward_ledger, "total_radius", {"numerator": 1, "denominator": 10**12}),
        (
            WardLedger,
            ward_ledger,
            "remaining_sigma_lower",
            {"numerator": 1, "denominator": 3},
        ),
        (WardLedger, ward_ledger, "actual_root_ward_matrix_invertible", False),
        (StationarityLedger, _stationarity_ledger, "annihilator_identity", "ann(K)=K"),
        (
            StationarityLedger,
            _stationarity_ledger,
            "lambda_h2_bound",
            "|lambda|2<=ward_matrix_bound",
        ),
        (
            StationarityLedger,
            _stationarity_ledger,
            "ward_identity_used_in_lambda_bound",
            True,
        ),
        (
            StationarityLedger,
            _stationarity_ledger,
            "noncircular_bootstrap",
            "translation_Ward_before_H3",
        ),
        (
            StationarityLedger,
            _stationarity_ledger,
            "translation_differentiability",
            "w_in_H2_implies_partial_j*w_in_H2",
        ),
        (StationarityLedger, _stationarity_ledger, "multiplier_eliminated", False),
    ),
)
def test_b175_rejects_space_ward_and_stationarity_mutations(
    model_type: type[BaseModel],
    ledger: Callable[[], BaseModel],
    field: str,
    forged: object,
) -> None:
    payload = _payload(ledger())
    payload[field] = forged
    with pytest.raises(ValidationError):
        model_type.model_validate(payload, strict=True)


def test_b175_rejects_a_forged_semantic_container_index() -> None:
    spaces = _spaces_ledger()
    forged_row = spaces.fixed_rows[1].model_copy(update={"rho32_index": 999})
    forged = spaces.model_copy(
        update={"fixed_rows": (spaces.fixed_rows[0], forged_row, *spaces.fixed_rows[2:])}
    )
    with pytest.raises(ValidationError, match="semantic slice rows"):
        FunctionSpaceLedger.model_validate(forged, strict=True)


@pytest.mark.parametrize(
    ("field", "forged"),
    (
        ("exact_stationary_shape_exists", False),
        ("quotient_local_maximality_certified", True),
        ("global_maximality_certified", True),
        ("sharp_constant_certified", True),
        ("navier_stokes_stationary_solution_certified", True),
        ("navier_stokes_trajectory_theorem_proved", True),
        ("nse_regularity_proved", True),
        ("clay_problem_solved", True),
        ("verdict", "CLAY_PROBLEM_SOLVED"),
    ),
)
def test_b175_rejects_false_proof_truth_mutations(field: str, forged: object) -> None:
    payload = _payload(_truth_boundary())
    payload[field] = forged
    with pytest.raises(ValidationError):
        TruthBoundary.model_validate(payload, strict=True)


def test_b175_nested_models_revalidate_instances() -> None:
    forged = ExactRational.model_construct(numerator=1, denominator=0)
    payload = _payload(radii_ledger())
    payload["delta_target"] = forged
    with pytest.raises(ValidationError):
        RadiiLedger.model_validate(payload, strict=True)
