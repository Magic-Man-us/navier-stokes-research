from __future__ import annotations

import hashlib
from fractions import Fraction
from pathlib import Path

import pytest
from pydantic import TypeAdapter, ValidationError

from ns_persistence.certification.stationary_restricted_residual import (
    load_binary64_dyadics,
    radial_support,
)
from ns_persistence.certification.stationary_shape_nse_no_go import (
    EXPECTED_Q32_SQUARED,
    B177EvidenceSummary,
    B177FixedShapeNSENoGoCertificate,
    build_b177_fixed_shape_nse_no_go,
    canonical_dependency_paths,
    normalized_x_coordinate_square,
)

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "research" / "runs" / "b177-fixed-shape-nse-no-go"
CERTIFICATE = EVIDENCE / "b177-fixed-shape-nse-no-go.json"
SUMMARY = EVIDENCE / "b177-summary.json"
PROOF = ROOT / "proofs" / "b177-fixed-shape-nse-no-go.md"
RHO32 = ROOT / "research" / "runs" / "b166-radial-newton" / "b166_rho32_parameters.json"

EXPECTED_MATHEMATICAL_SHA256 = "ba5edd349d1571e84fd3c446604f125787f8e830bccb727ac56d3514667e50de"
EXPECTED_SUMMARY_SHA256 = "73dd4b10ec6d9f2c2922ed698e8c34ddeef1ddd62e2c35cdf0a5e3ebba0028ed"
EXPECTED_ARTIFACT_HASHES = (
    (
        "src/ns_persistence/certification/stationary_shape_nse_no_go.py",
        "e76ba1864f3983a79e392b85d146b53e2a60f431d0de0a882014c4b1e71bdc6c",
    ),
    (
        "proofs/b177-fixed-shape-nse-no-go.md",
        "9f49860bfa2ed1e5ce006a17a9ace79a9b668bf57506f476fbe9bad6b5a9e7e1",
    ),
    (
        "research/runs/b177-fixed-shape-nse-no-go/README.md",
        "d54e0bd42eb2635ba97eee43b516fb69a8d9860704662c07a9f98ae89e2e2dff",
    ),
    (
        "research/runs/b177-fixed-shape-nse-no-go/b177-fixed-shape-nse-no-go.json",
        "7ccaa0a9053d505edb9f8457305ef7cac7c6a96f05b25dbd3bc9c66cebd34e6b",
    ),
)
EXPECTED_DEPENDENCY_HASHES = (
    (
        "research/runs/b166-radial-newton/b166_rho32_parameters.json",
        "78e8f1ff43bddcf5b585cc9643ada35096c3152c031948b9c6a31f63fdaf9f56",
    ),
    (
        "src/ns_persistence/certification/stationary_restricted_residual.py",
        "9141e44a228c8ac8aaae3b3195813fda4d3925d958ba8962aa57ce0d2ca552bb",
    ),
    (
        "research/runs/b170-canonical-center/b170-canonical-center-bridge.json",
        "80a13e3aa489b52bea2a11a30aba7f88b1d3f6f89d604510c05090430ec06646",
    ),
    (
        "src/ns_persistence/certification/stationary_shape_root.py",
        "db9c90de462679ae5303eab88db86f9253195eb00420ac7616f1f29eb019da30",
    ),
    (
        "proofs/b175-exact-stationary-shape-root.md",
        "4f72c75c0669def53741ee7a3f2b1517962e1e667a2658c53e914ca988675953",
    ),
    (
        "research/runs/b175-exact-stationary-shape-root/b175-exact-stationary-shape-root.json",
        "03ed25ef00ad8c0a8c6e9c9aca96808e1849cb4b2dc2026d259fb4735f69b1f7",
    ),
    (
        "research/runs/b175-exact-stationary-shape-root/b175-summary.json",
        "a184e1334c87de67daad676e3006208ae9b7aff84b9ca5b3a0c09fa9f104e4f9",
    ),
)

JsonObject = dict[str, object]
JSON_OBJECT_ADAPTER = TypeAdapter(JsonObject)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _payload() -> JsonObject:
    return JSON_OBJECT_ADAPTER.validate_json(CERTIFICATE.read_text())


def _object(value: object) -> JsonObject:
    if not isinstance(value, dict) or not all(isinstance(key, str) for key in value):
        raise TypeError("the mutated certificate section must be a JSON object")
    return value


def _list(value: object) -> list[object]:
    if not isinstance(value, list):
        raise TypeError("the mutated certificate section must be a JSON array")
    return value


def _section(payload: JsonObject, name: str) -> JsonObject:
    return _object(payload[name])


def _load_certificate() -> B177FixedShapeNSENoGoCertificate:
    return B177FixedShapeNSENoGoCertificate.model_validate_json(
        CERTIFICATE.read_text(),
        strict=True,
    )


def test_b177_frozen_certificate_strictly_reconstructs() -> None:
    frozen = _load_certificate()
    replay = build_b177_fixed_shape_nse_no_go(canonical_dependency_paths())
    assert replay.model_dump() == frozen.model_dump()
    assert replay.mathematical_sha256 == EXPECTED_MATHEMATICAL_SHA256
    assert tuple((row.path, row.sha256) for row in replay.source.artifacts) == (
        EXPECTED_DEPENDENCY_HASHES
    )


def test_b177_semantic_rho32_witnesses_and_indices_are_exact() -> None:
    certificate = _load_certificate()
    support32 = radial_support(32)
    support12 = radial_support(12)
    expected = (
        ((1, 0, 0), 0, 3_204, 12_816, 1_744),
        ((1, -1, 0), 2, 3_141, 12_566, 1_654),
    )
    for witness, (mode, component, rep32, index32, index12) in zip(
        certificate.contradiction.witnesses,
        expected,
        strict=True,
    ):
        assert support32.index(mode) == rep32
        assert 4 * support32.index(mode) + component == index32
        assert 4 * support12.index(mode) + component == index12
        assert index32 != index12
        assert witness.mode == mode
        assert witness.component == component
        assert witness.rho32_representative_index == rep32
        assert witness.rho32_parameter_index == index32
        assert witness.rho12_parameter_index == index12


def test_b177_raw_dyadic_normalization_and_coordinate_squares_reconstruct() -> None:
    certificate = _load_certificate()
    values = load_binary64_dyadics(RHO32)
    raw_norm_squared = sum((value * value for value in values), start=Fraction(0))
    assert raw_norm_squared == EXPECTED_Q32_SQUARED
    assert certificate.normalization.raw_norm_squared.as_fraction() == raw_norm_squared
    for witness in certificate.contradiction.witnesses:
        coordinate = values[witness.rho32_parameter_index]
        assert coordinate == witness.raw_dyadic_coordinate.as_fraction()
        square = normalized_x_coordinate_square(
            coordinate,
            raw_norm_squared,
            witness.shell_squared,
        )
        assert square == witness.normalized_x_coordinate_squared.as_fraction()
        assert square - Fraction(1, 5) == witness.strict_margin.as_fraction()
        assert square > Fraction(1, 5)


def test_b177_root_radius_and_two_shell_contradiction_are_exact() -> None:
    certificate = _load_certificate()
    radius = certificate.contradiction.root_radius
    assert radius.root_radius.as_fraction() == Fraction(3, 250_000_000_000)
    assert radius.root_radius_squared.as_fraction() == Fraction(9, 62_500_000_000_000_000_000_000)
    assert radius.root_radius_squared.as_fraction() < Fraction(1, 5)
    assert tuple(row.shell_squared for row in certificate.contradiction.witnesses) == (1, 2)
    assert certificate.contradiction.actual_root_has_two_occupied_shells is True
    assert certificate.contradiction.fixed_shape_nse_trajectory_through_b175_root_excluded is True


def test_b177_theorem_records_the_complete_projected_nse_derivation() -> None:
    certificate = _load_certificate()
    nse = certificate.projected_nse
    theorem = certificate.fixed_shape_theorem
    assert nse.equation == "u_t=N(u)-nu*Lambda*u"
    assert nse.nonlinearity == "N(u)=P(u_cross_curl_u)"
    assert nse.pressure_handling == "Leray_projection_removes_pressure_not_energy_dissipation"
    assert nse.divided_ansatz_equation.startswith("a*N(w)-nu*Lambda*w=")
    assert nse.q_prime_may_vary is True
    assert theorem.amplitude_identity == "a_prime/a=-nu*lambda"
    assert theorem.comparison_does_not_assume_constant_q_prime is True
    assert theorem.euler_relative_equilibrium == "N(w)=-b_dot_grad_w_for_some_b_in_R3"
    assert theorem.conclusion == "all_occupied_modes_lie_on_one_Laplacian_shell"
    assert theorem.constant_positive_amplitude_impossible is True


def test_b177_summary_independently_locks_artifacts_and_truth() -> None:
    assert _sha256(SUMMARY) == EXPECTED_SUMMARY_SHA256
    summary = B177EvidenceSummary.model_validate_json(SUMMARY.read_text(), strict=True)
    assert summary.mathematical_sha256 == EXPECTED_MATHEMATICAL_SHA256
    assert tuple((row.path, row.sha256) for row in summary.artifacts) == (EXPECTED_ARTIFACT_HASHES)
    for relative_path, expected_sha256 in EXPECTED_ARTIFACT_HASHES:
        assert _sha256(ROOT / relative_path) == expected_sha256
    assert summary.truth_boundary.general_nse_trajectories_excluded is False
    assert summary.truth_boundary.blowup_proved is False
    assert summary.truth_boundary.nse_regularity_proved is False
    assert summary.truth_boundary.clay_problem_solved is False


@pytest.mark.parametrize(
    ("field", "forged"),
    (
        ("fundamental_wave_number", 2),
        ("field_class", "real_divergence_free_H2"),
        ("equation", "u_t=-N(u)-nu*Lambda*u"),
        ("nonlinearity", "N(u)=u_cross_curl_u"),
        ("laplacian", "Lambda=Delta"),
        ("pressure_handling", "pressure_is_zero"),
        ("forcing", "nonzero"),
        ("viscosity", "nu>=0"),
        ("interval", "single_time"),
        ("ansatz", "u(t,x)=w(x-q(t))"),
        ("amplitude", "a_is_nonnegative_C1"),
        ("translation", "q_is_constant"),
        ("ansatz_derivative", "u_t=a_prime*w-q_prime_dot_grad_w"),
        ("translated_homogeneity", "N(a*tau_q*w)=a*tau_q*N(w)"),
        ("divided_ansatz_equation", "N(w)-nu*Lambda*w=(a_prime/a)*w"),
        ("kinetic_skew", "L2_pair(w,N(w))=1"),
        ("translation_skew", "L2_pair(w,q_prime_dot_grad_w)=1"),
        ("q_prime_may_vary", False),
    ),
)
def test_b177_rejects_projected_nse_factor_sign_and_hypothesis_mutations(
    field: str,
    forged: object,
) -> None:
    payload = _payload()
    _section(payload, "projected_nse")[field] = forged
    with pytest.raises(ValidationError):
        B177FixedShapeNSENoGoCertificate.model_validate(payload, strict=True)


@pytest.mark.parametrize(
    ("field", "forged"),
    (
        ("kinetic_ratio", "lambda=||w||_2^2/||grad*w||_2^2"),
        ("poincare_sign", "lambda>=0"),
        ("amplitude_identity", "a_prime/a=nu*lambda"),
        ("amplitude_solution", "a(t)=a(t0)*exp(nu*lambda*(t-t0))"),
        ("amplitude_is_nonconstant", False),
        ("comparison_uses_two_distinct_times", False),
        ("comparison_does_not_assume_constant_q_prime", False),
        ("euler_relative_equilibrium", "N(w)=b_dot_grad_w_for_some_b_in_R3"),
        ("residual_translation_identity", "nu*(Lambda-lambda)*w=0"),
        ("fourier_identity", "nu*(|k|^2-lambda)*w_hat_k=0"),
        ("real_imaginary_split", "w_hat_k!=0_implies_|k|^2>=lambda"),
        ("conclusion", "sampled_modes_lie_on_one_shell"),
        ("constant_positive_amplitude_impossible", False),
        ("pressure_or_leray_term_not_dropped_before_projection", False),
    ),
)
def test_b177_rejects_fixed_shape_theorem_mutations(field: str, forged: object) -> None:
    payload = _payload()
    _section(payload, "fixed_shape_theorem")[field] = forged
    with pytest.raises(ValidationError):
        B177FixedShapeNSENoGoCertificate.model_validate(payload, strict=True)


@pytest.mark.parametrize(
    ("field", "forged"),
    (
        ("rho32_representatives", 3_561),
        ("rho32_real_coordinates", 14_244),
        ("rho32_support_sha256", "0" * 64),
        ("raw_norm_squared", {"numerator": 1, "denominator": 1}),
        ("normalized_parameter", "p=q"),
        ("x_coordinate", "x=|k|^2*p"),
        ("x_coordinate_square", "x^2=|k|^4*q^2/Q32"),
        ("hermitian_real_coordinate_factor", 1),
        ("side_length", "1"),
        ("volume_cancels_from_normalized_X_coordinates", False),
        ("rho32_is_exact_rho16_embedding", False),
        ("rho32_outer_coordinates_are_zero", False),
    ),
)
def test_b177_rejects_normalization_and_factor_mutations(field: str, forged: object) -> None:
    payload = _payload()
    _section(payload, "normalization")[field] = forged
    with pytest.raises(ValidationError):
        B177FixedShapeNSENoGoCertificate.model_validate(payload, strict=True)


@pytest.mark.parametrize(
    ("field", "forged"),
    (
        ("mode", [0, 1, 0]),
        ("component", 1),
        ("shell_squared", 1),
        ("rho32_representative_index", 413),
        ("rho32_parameter_index", 1_654),
        ("rho12_parameter_index", 12_566),
        ("raw_dyadic_coordinate", {"numerator": -1, "denominator": 1}),
        ("normalized_x_coordinate_squared", {"numerator": 1, "denominator": 5}),
        ("threshold", {"numerator": 1, "denominator": 4}),
        ("strict_margin", {"numerator": 1, "denominator": 100}),
        ("coordinate_square_above_threshold", False),
        ("semantic_mode_lookup_used", False),
        ("rho12_index_rejected_for_rho32_lookup", False),
    ),
)
def test_b177_rejects_second_witness_and_rho12_index_mutations(
    field: str,
    forged: object,
) -> None:
    payload = _payload()
    contradiction = _section(payload, "contradiction")
    witnesses = _list(contradiction["witnesses"])
    _object(witnesses[1])[field] = forged
    with pytest.raises(ValidationError):
        B177FixedShapeNSENoGoCertificate.model_validate(payload, strict=True)


@pytest.mark.parametrize(
    ("field", "forged"),
    (
        ("x_distance_statement", "||w-v12||_X<r0"),
        ("root_radius", {"numerator": 1, "denominator": 1}),
        ("root_radius_squared", {"numerator": 1, "denominator": 5}),
        ("threshold", {"numerator": 1, "denominator": 4}),
        ("strict_margin_below_threshold", {"numerator": 1, "denominator": 10}),
        ("root_radius_square_below_threshold", False),
        ("coordinate_functional_bound", "abs(x(h))<=2*||h||_X"),
    ),
)
def test_b177_rejects_root_radius_mutations(field: str, forged: object) -> None:
    payload = _payload()
    contradiction = _section(payload, "contradiction")
    _object(contradiction["root_radius"])[field] = forged
    with pytest.raises(ValidationError):
        B177FixedShapeNSENoGoCertificate.model_validate(payload, strict=True)


@pytest.mark.parametrize(
    ("field", "forged"),
    (
        ("witness_shells", [1, 1]),
        ("distinct_shells", False),
        ("each_center_coordinate_square_above_one_fifth", False),
        ("root_radius_square_below_one_fifth", False),
        ("both_actual_root_coordinates_nonzero", False),
        ("actual_root_has_two_occupied_shells", False),
        ("contradicts_fixed_shape_one_shell_necessity", False),
        ("fixed_shape_nse_trajectory_through_b175_root_excluded", False),
    ),
)
def test_b177_rejects_shell_contradiction_mutations(field: str, forged: object) -> None:
    payload = _payload()
    _section(payload, "contradiction")[field] = forged
    with pytest.raises(ValidationError):
        B177FixedShapeNSENoGoCertificate.model_validate(payload, strict=True)


@pytest.mark.parametrize(
    ("field", "forged"),
    (
        ("b175_exact_stationary_shape_root_used", False),
        ("amplitude_translation_fixed_shape_nse_trajectory_excluded", False),
        ("one_shell_necessity_certified", False),
        ("euler_relative_equilibrium_necessity_certified", False),
        ("unforced_viscous_side_2pi_projected_nse_only", False),
        ("nu_zero_case_excluded", True),
        ("forced_nse_case_excluded", True),
        ("zero_field_case_excluded", True),
        ("nonzero_constant_mean_case_excluded", True),
        ("general_nse_trajectories_excluded", True),
        ("navier_stokes_stationary_solution_constructed", True),
        ("blowup_proved", True),
        ("nse_regularity_proved", True),
        ("clay_problem_solved", True),
        ("verdict", "GENERAL_NSE_TRAJECTORY_NO_GO"),
    ),
)
def test_b177_rejects_false_generalization_and_truth_mutations(
    field: str,
    forged: object,
) -> None:
    payload = _payload()
    _section(payload, "truth")[field] = forged
    with pytest.raises(ValidationError):
        B177FixedShapeNSENoGoCertificate.model_validate(payload, strict=True)


def test_b177_rejects_dependency_hash_path_role_and_seal_mutations() -> None:
    for field, forged in (
        ("role", "b175_summary"),
        ("path", "research/runs/b166-radial-newton/b166_rho12_parameters.json"),
        ("sha256", "0" * 64),
    ):
        payload = _payload()
        artifacts = _list(_section(payload, "source")["artifacts"])
        _object(artifacts[0])[field] = forged
        with pytest.raises(ValidationError):
            B177FixedShapeNSENoGoCertificate.model_validate(payload, strict=True)
    payload = _payload()
    _section(payload, "source")["b175_sealed_commit"] = "dc64fd8"
    with pytest.raises(ValidationError):
        B177FixedShapeNSENoGoCertificate.model_validate(payload, strict=True)


def test_b177_strict_schema_digest_and_nested_instance_revalidation() -> None:
    certificate = _load_certificate()
    payload = _payload()
    payload["unexpected"] = True
    with pytest.raises(ValidationError):
        B177FixedShapeNSENoGoCertificate.model_validate(payload, strict=True)

    payload = _payload()
    payload["mathematical_sha256"] = "0" * 64
    with pytest.raises(ValidationError):
        B177FixedShapeNSENoGoCertificate.model_validate(payload, strict=True)

    bad_truth = certificate.truth.model_copy(update={"general_nse_trajectories_excluded": True})
    bypassed = certificate.model_copy(update={"truth": bad_truth})
    with pytest.raises(ValidationError):
        B177FixedShapeNSENoGoCertificate.model_validate(bypassed)


def test_b177_proof_preserves_the_narrow_truth_boundary() -> None:
    text = PROOF.read_text()
    assert "without assuming that `q'` is constant" in text
    assert "Every occupied mode therefore lies on one Laplacian shell" in text
    assert "does not exclude a general NSE trajectory through the root" in text
    assert "proves neither blowup, NSE regularity, nor the Clay Millennium problem" in text
