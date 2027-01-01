from __future__ import annotations

import hashlib
import json
import shutil
from fractions import Fraction
from pathlib import Path

import pytest
from pydantic import TypeAdapter, ValidationError

from ns_persistence.certification.stationary_shape_nse_curvature import (
    CONTINUITY_CURVATURE_FLOOR,
    CONTINUITY_DROP,
    EXPECTED_DEPENDENCIES,
    INITIAL_CURVATURE,
    PROMOTED_ARTIFACT_PATHS,
    ROOT_COERCIVITY,
    SAFE_QUARTER_DROP,
    TRANSVERSALITY_DIVISOR,
    TRANSVERSALITY_SQUARE,
    B179DependencyPaths,
    B179EvidenceSummary,
    B179InitialNSECurvatureCertificate,
    build_b179_initial_nse_curvature,
    build_b179_summary,
    certified_curvature_coefficient,
    certified_local_drop_coefficient,
)

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "research/runs/b179-initial-nse-curvature"
CERTIFICATE = EVIDENCE / "b179-initial-nse-curvature.json"
SUMMARY = EVIDENCE / "b179-summary.json"
PROOF = ROOT / "proofs/b179-initial-nse-curvature.md"
README = EVIDENCE / "README.md"

EXPECTED_CERTIFICATE_SHA256 = "2c609c7f09276a85ca495ed4de17a62a3287c7d78d75c7b0837babfd8824cb5f"
EXPECTED_SUMMARY_SHA256 = "8db13596ac22c73d06bd2dd66d72742eca0175de4fd93f729416d4197c35e74f"
EXPECTED_MATHEMATICAL_SHA256 = "599103d66e8f63273b067180cc17ce11e27b864ff0e2d3c328ec848701dbb2e3"
EXPECTED_ARTIFACT_HASHES = (
    (
        "src/ns_persistence/certification/stationary_shape_nse_curvature.py",
        "148adc9722c6076a0d30a2e9f545910895ab867b33daf8ff32b27cdc5bc9ba75",
    ),
    (
        "proofs/b179-initial-nse-curvature.md",
        "7d7f22e492a491540dc1be3368e4fab6a8bd59d091a24e80ef6b5f46164fd163",
    ),
    (
        "research/runs/b179-initial-nse-curvature/README.md",
        "0e9afdbb0173812f02265eb95580dd5410c1c4fb74e8fa128d2cfed4d0c5246a",
    ),
    (
        "research/runs/b179-initial-nse-curvature/b179-initial-nse-curvature.json",
        "2c609c7f09276a85ca495ed4de17a62a3287c7d78d75c7b0837babfd8824cb5f",
    ),
)

type JsonObject = dict[str, object]
JSON_OBJECT_ADAPTER: TypeAdapter[JsonObject] = TypeAdapter(JsonObject)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _payload() -> JsonObject:
    return JSON_OBJECT_ADAPTER.validate_json(CERTIFICATE.read_text())


def _validate_payload(payload: JsonObject) -> B179InitialNSECurvatureCertificate:
    return B179InitialNSECurvatureCertificate.model_validate_json(json.dumps(payload), strict=True)


def _object(value: object) -> JsonObject:
    if not isinstance(value, dict) or not all(isinstance(key, str) for key in value):
        raise TypeError("the mutated B179 section must be a JSON object")
    return value


def _list(value: object) -> list[object]:
    if not isinstance(value, list):
        raise TypeError("the mutated B179 section must be a JSON array")
    return value


def _section(payload: JsonObject, name: str) -> JsonObject:
    return _object(payload[name])


def _certificate() -> B179InitialNSECurvatureCertificate:
    assert _sha256(CERTIFICATE) == EXPECTED_CERTIFICATE_SHA256
    certificate = B179InitialNSECurvatureCertificate.model_validate_json(
        CERTIFICATE.read_text(), strict=True
    )
    assert certificate.mathematical_sha256 == EXPECTED_MATHEMATICAL_SHA256
    return certificate


def _copy_dependencies(target: Path) -> None:
    for _, relative_path, _ in EXPECTED_DEPENDENCIES:
        destination = target / relative_path
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / relative_path, destination)


def test_b179_certificate_and_summary_rebuild_byte_identically() -> None:
    certificate = _certificate()
    replay = build_b179_initial_nse_curvature(B179DependencyPaths(root=ROOT))
    assert replay == certificate
    assert replay.model_dump_json(indent=2) + "\n" == CERTIFICATE.read_text()
    assert tuple((row.role, row.path, row.sha256) for row in replay.source.dependencies) == (
        EXPECTED_DEPENDENCIES
    )

    assert _sha256(SUMMARY) == EXPECTED_SUMMARY_SHA256
    summary = B179EvidenceSummary.model_validate_json(SUMMARY.read_text(), strict=True)
    rebuilt_summary = build_b179_summary(ROOT, PROOF, README, CERTIFICATE)
    assert rebuilt_summary == summary
    assert rebuilt_summary.model_dump_json(indent=2) + "\n" == SUMMARY.read_text()
    assert tuple((row.path, row.sha256) for row in summary.artifacts) == (EXPECTED_ARTIFACT_HASHES)
    assert tuple(PROMOTED_ARTIFACT_PATHS) == tuple(row[0] for row in EXPECTED_ARTIFACT_HASHES)
    for relative_path, expected_sha256 in EXPECTED_ARTIFACT_HASHES:
        assert _sha256(ROOT / relative_path) == expected_sha256


def test_b179_unmodified_mutation_payload_crosses_the_strict_json_boundary() -> None:
    assert _validate_payload(_payload()) == _certificate()


def test_b179_dependency_closure_rejects_missing_and_changed_bytes(tmp_path: Path) -> None:
    _copy_dependencies(tmp_path)
    missing = tmp_path / EXPECTED_DEPENDENCIES[2][1]
    missing.unlink()
    with pytest.raises(FileNotFoundError, match="dependency is missing"):
        build_b179_initial_nse_curvature(B179DependencyPaths(root=tmp_path))

    _copy_dependencies(tmp_path)
    changed = tmp_path / EXPECTED_DEPENDENCIES[-1][1]
    changed.write_bytes(changed.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="dependency drifted"):
        build_b179_initial_nse_curvature(B179DependencyPaths(root=tmp_path))


def test_b179_exact_variation_and_elliptic_bootstrap() -> None:
    certificate = _certificate()
    variation = certificate.first_variation
    bootstrap = certificate.smooth_bootstrap
    assert variation.stretching_log_factor.as_fraction() == 4
    assert variation.enstrophy_log_factor.as_fraction() == -3
    assert variation.dissipation_log_factor.as_fraction() == -6
    assert variation.f_s == (
        "F_S(w)=curl((omega_dot_grad)w)+curl((grad_w)^T*omega)-div(omega_tensor_omega)"
    )
    assert variation.projection.endswith("with_zero_mode_set_to_zero")
    assert variation.projected_elliptic_equation == (
        "Lambda^2*w=(2D/(3S))*Pi_0*F_S(w)-(D/(2e))*Lambda*w"
    )
    assert bootstrap.starting_regularity == "w_in_H3_from_B169_before_iteration"
    assert bootstrap.gain == "w_in_H^s_implies_w_in_H^(s+2)_for_every_integer_s>=3"
    assert bootstrap.every_finite_sobolev_order_certified
    assert bootstrap.spatial_c_infinity_certified
    assert not bootstrap.analyticity_certified


@pytest.mark.parametrize(
    ("field", "forged"),
    (
        ("projection", "P_is_Leray_inverse_at_every_mode"),
        ("f_s", "F_S(w)=curl((omega_dot_grad)w)"),
        (
            "f_s",
            "F_S(w)=curl((omega_dot_grad)w)-curl((grad_w)^T*omega)-div(omega_tensor_omega)",
        ),
        (
            "f_s",
            "F_S(w)=curl((omega_dot_grad)w)+curl((grad_w)^T*omega)+div(omega_tensor_omega)",
        ),
        ("f_s_third_term_identity", "-div(omega_tensor_omega)=0"),
        ("stretching_variation", "DS(w)[h]=L2_pair(F_S(w),curl(h))"),
        ("enstrophy_variation", "De(w)[h]=2*(w,h)E"),
        ("dissipation_variation", "DD(w)[h]=(h,Lambda*w)E"),
        ("stretching_log_factor", {"numerator": -4, "denominator": 1}),
        ("enstrophy_log_factor", {"numerator": 3, "denominator": 1}),
        ("dissipation_log_factor", {"numerator": -3, "denominator": 1}),
        (
            "projected_elliptic_equation",
            "Lambda^2*w=-(2D/(3S))*Pi_0*F_S(w)-(D/(2e))*Lambda*w",
        ),
    ),
)
def test_b179_rejects_first_variation_term_factor_projection_and_sign_mutations(
    field: str,
    forged: object,
) -> None:
    payload = _payload()
    _section(payload, "first_variation")[field] = forged
    with pytest.raises(ValidationError):
        _validate_payload(payload)


@pytest.mark.parametrize(
    ("field", "forged"),
    (
        ("starting_regularity", "w_in_H2"),
        ("integer_index", "integer_s>=2"),
        ("algebra_input", "H^(s-2)_is_a_Banach_algebra"),
        ("factor_regularities", "omega_and_grad(w)_in_H^(s-2)"),
        ("three_term_regularities", "F_S_lies_in_H^(s-1)"),
        ("projection_order", "Pi_0_loses_one_derivative"),
        ("lower_order_term", "Lambda*w_in_H^s"),
        ("elliptic_inverse", "Lambda^(-1)_gains_four_derivatives"),
        ("gain", "w_in_H^s_implies_w_in_H^(s+1)"),
        ("induction", "H3_directly_implies_analyticity"),
        ("every_finite_sobolev_order_certified", False),
        ("spatial_c_infinity_certified", False),
        ("analyticity_certified", True),
    ),
)
def test_b179_rejects_derivative_order_threshold_and_analyticity_mutations(
    field: str,
    forged: object,
) -> None:
    payload = _payload()
    _section(payload, "smooth_bootstrap")[field] = forged
    with pytest.raises(ValidationError):
        _validate_payload(payload)


def test_b179_nse_scaling_transverse_norm_chain_and_curvature_are_exact() -> None:
    certificate = _certificate()
    dynamics = certificate.nse_dynamics
    curvature = certificate.curvature
    assert dynamics.residual == "r=A*N(w)-nu*Lambda*w"
    assert dynamics.initial_velocity == "u_t(0)=A*r"
    assert dynamics.derivative_scaling == "Df(A*w)=A^(-1)*Df(w)=0"
    assert dynamics.scaled_hessian_identity == "D2f(Aw)[Ar,Ar]=D2f(w)[r,r]"
    assert curvature.b178_coefficient_choice == "a=A"
    assert curvature.norm_chain == "nu/26<dist_L2(r,G_w)<=||k||L2<=||k||X"
    assert ROOT_COERCIVITY == Fraction(20_830_183, 250_000_000)
    assert TRANSVERSALITY_DIVISOR == 26
    assert TRANSVERSALITY_SQUARE == 676
    assert certified_curvature_coefficient() == INITIAL_CURVATURE
    assert INITIAL_CURVATURE == Fraction(20_830_183, 169_000_000_000)
    assert curvature.curvature_coefficient.as_fraction() == INITIAL_CURVATURE


@pytest.mark.parametrize(
    ("section", "field", "forged"),
    (
        ("nse_dynamics", "parameters", "A_in_R_and_nu>=0"),
        ("nse_dynamics", "nonlinearity", "N(u)=u_cross_curl(u)"),
        ("nse_dynamics", "initial_data", "u(0)=w"),
        ("nse_dynamics", "positive_component", "S(u(t))>0_globally"),
        ("nse_dynamics", "residual", "r=N(w)-nu*Lambda*w"),
        ("nse_dynamics", "quadratic_scaling", "N(A*w)=A*N(w)"),
        ("nse_dynamics", "initial_velocity", "u_t(0)=r"),
        ("nse_dynamics", "derivative_scaling", "Df(A*w)=A*Df(w)=0"),
        ("nse_dynamics", "hessian_scaling", "D2f(A*w)=A^2*D2f(w)"),
        ("nse_dynamics", "scaled_hessian_identity", "D2f(Aw)[Ar,Ar]=A^2*D2f(w)[r,r]"),
        ("curvature", "direct_sum", "X=K_orthogonal_sum_G_w"),
        ("curvature", "b178_coefficient_choice", "a=1"),
        ("curvature", "b178_distance", "dist_X(r,G_w)>nu/26"),
        ("curvature", "norm_chain", "nu/26<||k||X<=||k||L2"),
        ("curvature", "l2_to_x_reason", "L2_dominates_X"),
        ("curvature", "transversality_divisor", 25),
        ("curvature", "squared_divisor", 26),
        (
            "curvature",
            "curvature_coefficient",
            {"numerator": 20_830_183, "denominator": 6_500_000_000},
        ),
    ),
)
def test_b179_rejects_nse_scaling_hessian_norm_and_square_mutations(
    section: str,
    field: str,
    forged: object,
) -> None:
    payload = _payload()
    _section(payload, section)[field] = forged
    with pytest.raises(ValidationError):
        _validate_payload(payload)


def test_b179_exact_nonquantitative_local_drop_arithmetic() -> None:
    local = _certificate().local_drop
    assert local.peano_half_factor.as_fraction() == Fraction(1, 2)
    assert certified_local_drop_coefficient() == SAFE_QUARTER_DROP
    assert SAFE_QUARTER_DROP == Fraction(20_830_183, 676_000_000_000)
    assert INITIAL_CURVATURE > CONTINUITY_CURVATURE_FLOOR == Fraction(1, 8_788)
    assert CONTINUITY_DROP == Fraction(1, 17_576)
    assert local.coarse_integrated_drop.as_fraction() == CONTINUITY_DROP
    assert local.time_interval_is_nonquantitative
    assert not local.explicit_time_horizon_certified


@pytest.mark.parametrize(
    ("field", "forged"),
    (
        ("first_derivative", "d_dt_f(u(t))|0+=1"),
        ("peano_taylor", "f(u(t))=f(Aw)+f_second(0+)*t^2"),
        ("peano_half_factor", {"numerator": 1, "denominator": 4}),
        (
            "safe_quarter_coefficient",
            {"numerator": 20_830_183, "denominator": 338_000_000_000},
        ),
        ("exact_safe_drop", "there_exists_explicit_T=1"),
        ("curvature_exceeds_coarse_floor", "20830183/169000000000<1/8788"),
        ("coarse_curvature_floor", {"numerator": 1, "denominator": 8_000}),
        ("coarse_integrated_drop", {"numerator": 1, "denominator": 35_152}),
        ("sharper_drop", "f(u(t))<f(Aw)-nu^2*t^2/35152"),
        ("time_interval_is_nonquantitative", False),
        ("explicit_time_horizon_certified", True),
    ),
)
def test_b179_rejects_half_quarter_17576_and_time_horizon_mutations(
    field: str,
    forged: object,
) -> None:
    payload = _payload()
    _section(payload, "local_drop")[field] = forged
    with pytest.raises(ValidationError):
        _validate_payload(payload)


@pytest.mark.parametrize(
    ("field", "forged"),
    (
        ("b175_full_stationary_shape_used", False),
        ("b169_to_all_finite_sobolev_bootstrap_certified", False),
        ("stationary_shape_spatially_smooth", False),
        ("stationary_shape_analyticity_certified", True),
        ("exact_initial_nse_curvature_certified", False),
        ("nonquantitative_short_time_drop_certified", False),
        ("explicit_short_time_horizon_certified", True),
        ("local_projected_nse_solution_only", False),
        ("global_trajectory_control_certified", True),
        ("global_continuation_certified", True),
        ("blowup_certified", True),
        ("nse_regularity_certified", True),
        ("clay_problem_solved", True),
        ("verdict", "NAVIER_STOKES_SOLVED"),
    ),
)
def test_b179_rejects_false_analyticity_trajectory_global_and_clay_mutations(
    field: str,
    forged: object,
) -> None:
    payload = _payload()
    _section(payload, "truth")[field] = forged
    with pytest.raises(ValidationError):
        _validate_payload(payload)


@pytest.mark.parametrize(
    ("section", "field", "forged"),
    (
        ("first_variation", "f_s", "F_S(w)=0"),
        ("smooth_bootstrap", "analyticity_certified", True),
        ("nse_dynamics", "initial_velocity", "u_t(0)=r"),
        ("curvature", "norm_chain", "nu/26<||k||X<=||k||L2"),
        ("local_drop", "explicit_time_horizon_certified", True),
        ("truth", "clay_problem_solved", True),
    ),
)
def test_b179_representative_mutations_fail_at_the_intended_field(
    section: str,
    field: str,
    forged: object,
) -> None:
    payload = _payload()
    _section(payload, section)[field] = forged
    with pytest.raises(ValidationError) as exc_info:
        _validate_payload(payload)
    locations = tuple(tuple(error["loc"]) for error in exc_info.value.errors())
    assert (section, field) in locations


def test_b179_rejects_dependency_digest_and_extra_field_mutations() -> None:
    for field, forged in (
        ("role", "b178_summary"),
        ("path", "proofs/forged.md"),
        ("sha256", "0" * 64),
    ):
        payload = _payload()
        dependencies = _list(_section(payload, "source")["dependencies"])
        _object(dependencies[0])[field] = forged
        with pytest.raises(ValidationError):
            _validate_payload(payload)

    payload = _payload()
    _section(payload, "source")["sealed_b178_commit"] = "4f5602d"
    with pytest.raises(ValidationError):
        _validate_payload(payload)

    payload = _payload()
    payload["unexpected"] = True
    with pytest.raises(ValidationError):
        _validate_payload(payload)

    payload = _payload()
    payload["mathematical_sha256"] = "0" * 64
    with pytest.raises(ValidationError):
        _validate_payload(payload)


def test_b179_proof_and_evidence_keep_the_truth_boundary_explicit() -> None:
    proof = PROOF.read_text()
    evidence = README.read_text()
    assert "Pi_0" in proof
    assert "every finite `H^m`" in proof
    assert "does not prove analyticity" in proof
    assert "20830183/169000000000" in proof
    assert "20830183/676000000000" in proof
    assert "17576" in proof
    for forbidden in (
        "proves global regularity",
        "proves blowup",
        "solves the Clay problem",
        "explicit T=",
    ):
        assert forbidden not in proof
        assert forbidden not in evidence
