from __future__ import annotations

import os
import shutil
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import pytest
import test_b46_hgamma_sign_reversal_bracket as b52
import test_b46_sixth_order_h2_tail_residence as b51
from pydantic import TypeAdapter, ValidationError

from ns_persistence.certification import b182_semigroup_range_frontier as b183
from ns_persistence.certification import periodized_gaussian_ray_optimum as b182

type JsonObject = dict[str, object]

JSON_OBJECT_ADAPTER: TypeAdapter[JsonObject] = TypeAdapter(JsonObject)

ROOT = Path(__file__).resolve().parents[1]
PROOF = ROOT / "proofs/b183-b182-semigroup-range-frontier.md"
RESEARCH = ROOT / "research/b183-b182-semigroup-range-frontier.md"
EVIDENCE = ROOT / "research/runs/b183-b182-semigroup-range-frontier"
CERTIFICATE = EVIDENCE / "b183-b182-semigroup-range-frontier.json"
SUMMARY = EVIDENCE / "b183-summary.json"
EXPECTED_MATHEMATICAL_SHA256 = "f4d1f76e620042bef4e048e1b2bdd749ac183bdf48eb7db981c6a2f7d1737aa8"
EXPECTED_EXTERNAL_EVIDENCE_HASHES: tuple[tuple[b183.EvidenceRole, str], ...] = (
    ("python_source", "7c71e771745be9f513f4aede380890d13e73cf30f00a664d94d56f2740bb1e26"),
    ("proof", "32c524045c4fadbe15ea05c1c3bb6b4b0d12829653d32955ee2fc8f6104ac801"),
    ("research_record", "58a597c228fcd40d60dacae3923dc4719c2207f64ba33078aa00e65f1830434e"),
    ("evidence_readme", "f7096beb8de6d19f19e6d4fbae892403c58a5a9a63fff1ee12d9a9b59bd8128d"),
    ("certificate", "a90386db73e3b3795a8564167f2bd8f8ee16240db253ab8ed3bb24c83367e32d"),
)


def _certificate() -> b183.B183SemigroupRangeFrontierCertificate:
    return b183.build_b183_semigroup_range_frontier(b183.B183DependencyPaths(root=ROOT))


def _payload() -> JsonObject:
    return JSON_OBJECT_ADAPTER.validate_json(CERTIFICATE.read_text())


def _summary_payload() -> JsonObject:
    return JSON_OBJECT_ADAPTER.validate_json(SUMMARY.read_text())


def _write_json_object(path: Path, payload: JsonObject) -> None:
    path.write_bytes(JSON_OBJECT_ADAPTER.dump_json(payload, indent=2))


def _section(payload: JsonObject, name: str) -> JsonObject:
    value = payload[name]
    assert isinstance(value, dict)
    return value


def test_b183_reconstructs_sealed_dependencies_and_mathematical_digest() -> None:
    certificate = _certificate()
    expected = tuple(
        b183.DependencyArtifact(role=role, path=path, sha256=digest)
        for role, path, digest in b183.EXPECTED_DEPENDENCIES
    )
    assert certificate.source.dependencies == expected
    payload = b183.MathematicalPayload.model_validate(
        certificate.model_dump(exclude={"schema_version", "mathematical_sha256"})
    )
    assert certificate.mathematical_sha256 == b183.mathematical_digest(payload)
    assert certificate.mathematical_sha256 == EXPECTED_MATHEMATICAL_SHA256


def test_frozen_external_evidence_hashes_are_independently_locked() -> None:
    summary = b183.B183EvidenceSummary.model_validate_json(SUMMARY.read_text(), strict=True)
    observed = tuple((artifact.role, artifact.sha256) for artifact in summary.artifacts[:-1])
    assert observed == EXPECTED_EXTERNAL_EVIDENCE_HASHES


def test_scale_free_backward_reduction_retains_exact_critical_normalization() -> None:
    ledger = _certificate().scale_free_target
    assert ledger.concentration == 10_000_000
    assert ledger.terminal_state == "u_star(x)=nu*lambda*U_lambda(lambda*(x-x0))"
    assert ledger.backward_clock == "sigma=nu*lambda^2*(t_star-t)"
    assert ledger.backward_equation == "v_sigma+Delta_v=Q(v,v)"
    assert (
        ledger.retained_concentration_dependence
        == "U_lambda_and_the_2*pi*lambda_torus_retain_lambda_dependence"
    )
    assert not ledger.increasing_lambda_cannot_improve_reachability_certified


def test_linear_inverse_heat_radius_is_sharp_on_an_explicit_axis() -> None:
    ledger = _certificate().linear_inverse_heat
    concentration = b183.CONCENTRATION
    assert ledger.radius.as_fraction() == Fraction(1, 4)
    assert b183._two_adic_valuation(6 * concentration**2) == 15
    assert all(n**2 != 6 * concentration**2 for n in (1, concentration, 2 * concentration))
    assert ledger.fixed_gaussian_weight_not_convolution_algebra
    assert not ledger.nonlinear_backward_solution_certified
    assert not ledger.forward_range_obstruction_certified


def test_b182_theta_bounds_force_the_new_root_and_enstrophy_gap() -> None:
    ledger = _certificate().enstrophy_drop
    b182_theta_lower, b182_theta_upper = b182._certified_theta_bounds()
    assert ledger.theta_lower.as_fraction() == b182_theta_lower == b183.THETA_LOWER
    assert ledger.theta_upper.as_fraction() == b182_theta_upper == b183.THETA_UPPER
    assert b183.THETA_UPPER < 33 * Fraction(4, 11) ** 32
    assert ledger.root_interval == "32<z_star<100"
    assert ledger.required_relative_drop == "1-E_ref/E_star>1-2^(-32)"


def test_backward_endpoint_slope_reconstructs_from_b182_moments() -> None:
    ledger = _certificate().enstrophy_drop
    expected_ratio = (
        Fraction(99, 100)
        * b183.EUCLIDEAN_DISSIPATION_RATIO
        / (Fraction(101, 100) * b183.EUCLIDEAN_ENSTROPHY_RATIO)
    )
    expected_slope = -expected_ratio / 3
    expected_ratio_upper = (
        Fraction(101, 100)
        * b183.EUCLIDEAN_DISSIPATION_RATIO
        / (Fraction(99, 100) * b183.EUCLIDEAN_ENSTROPHY_RATIO)
    )
    expected_slope_lower = -expected_ratio_upper / 3
    assert expected_ratio == Fraction(9_657_406, 325_927)
    assert ledger.dissipation_ratio_lower.as_fraction() == expected_ratio
    assert ledger.dissipation_ratio_upper.as_fraction() == expected_ratio_upper
    assert ledger.backward_log_enstrophy_slope_upper.as_fraction() == expected_slope
    assert ledger.backward_log_enstrophy_slope_lower.as_fraction() == expected_slope_lower
    assert expected_slope == -Fraction(9_657_406, 977_781)
    assert expected_slope_lower == -Fraction(88_672_546, 8_625_771)
    assert ledger.frozen_slope_time_lower.as_fraction() == Fraction(138_012_336, 44_336_273)
    assert ledger.frozen_slope_time_upper.as_fraction() == Fraction(15_644_496, 4_828_703)
    assert ledger.frozen_slope_comparison_is_diagnostic_only


def test_heat_ray_contact_is_exact_actual_reference_but_negative_sector() -> None:
    ledger = _certificate().heat_ray_contact
    contact_time = Fraction(3, 2)
    kappa_times_exponential = Fraction(1, 2)
    normalized_gap = contact_time - 1 - kappa_times_exponential
    normalized_gap_derivative = 1 - kappa_times_exponential
    assert normalized_gap == 0
    assert normalized_gap_derivative == Fraction(1, 2)
    assert ledger.first_upward_crossing
    assert ledger.negative_production_sector_only
    assert not ledger.dangerous_nonnegative_gap_sector_addressed


def test_two_d_three_c_amplitude_derivative_is_exact_quadratic() -> None:
    values = b183.AmplitudeInvariants(
        Ev=Fraction(7, 3),
        Eb=Fraction(11, 5),
        Hv=Fraction(13, 7),
        Hb=Fraction(17, 11),
        Rv=Fraction(-19, 13),
        Rb=Fraction(23, 17),
    )
    coefficients = b183.amplitude_gate_polynomial(values)
    for amplitude_squared in (Fraction(), Fraction(2, 9), Fraction(31, 7)):
        assert b183.polynomial_value(
            coefficients, amplitude_squared
        ) == b183.amplitude_gate_numerator(values, amplitude_squared)
    assert _certificate().two_d_three_c_amplitude_gate.polynomial_degree == 2


def test_b46_b52_full_horizon_replay_excludes_every_scalar_amplitude() -> None:
    horizon = b52.COMMON_HORIZON
    domain = (Fraction(), horizon)
    values = b51._functionals()
    palinstrophy_center = b51._polynomial_interval(values.palinstrophy_scalar, domain)
    stretching_quotient = b51._multiply_intervals(
        b51._exponential_negative_interval(10, domain),
        b51._polynomial_interval(b51._remove_quadratic_zero(values.stretching_scalar, "T"), domain),
    )
    oracle = b52._horizon_oracle(horizon)
    center = b51._slab_center(domain)
    transport, commutator = b51._operator_constants()
    errors = b51._diagnostic_errors(
        center,
        b51.DiagnosticErrorInputs(
            upper_time=horizon,
            error_coefficient=oracle.error_coefficient,
            center_cap=oracle.center_cap,
            transport_constant=transport,
            commutator_constant=commutator,
        ),
    )
    scale_squared = Fraction(400)
    palinstrophy_lower = (
        palinstrophy_center[0] - horizon**2 * errors.palinstrophy_over_s2
    ) / scale_squared
    stretching_upper = (
        horizon**2 * (stretching_quotient[1] + errors.stretching_over_s2) / scale_squared
    )
    ledger = _certificate().b46_amplitude_orbit_no_go
    palinstrophy_gate = ledger.scalar_unit_palinstrophy_lower.as_fraction()
    stretching_gate = ledger.scalar_unit_stretching_upper.as_fraction()
    production_gate = ledger.scalar_unit_production_upper.as_fraction()
    assert palinstrophy_lower > palinstrophy_gate
    assert stretching_upper < stretching_gate
    assert stretching_upper - palinstrophy_lower < production_gate
    assert production_gate == stretching_gate - palinstrophy_gate
    assert ledger.dangerous_contact_excluded_on_slab
    assert not ledger.outside_slab_decided


def test_b46_stationary_quadratic_has_only_a_positive_minimum() -> None:
    dilation = 2197
    ledger = _certificate().b46_amplitude_orbit_no_go
    scalar_enstrophy = Fraction(dilation**2 * 65 * 5560, 2)
    scalar_kinetic = Fraction(5560, 2)
    stationary_upper = (
        40 * dilation**2 * ledger.scalar_enstrophy_upper.as_fraction()
        + 200 * dilation**4 * ledger.scalar_kinetic_upper.as_fraction()
    )
    assert scalar_enstrophy == 872_204_386_300 < ledger.scalar_enstrophy_upper.as_fraction()
    assert scalar_kinetic == 2780 < ledger.scalar_kinetic_upper.as_fraction()
    assert stationary_upper == ledger.stationary_coarse_upper.as_fraction()
    assert stationary_upper < -ledger.scalar_unit_production_upper.as_fraction()
    assert (
        ledger.stationary_quadratic_geometry
        == "one_negative_root_and_one_positive_root_with_positive_root_a_strict_minimum"
    )


def test_certificate_rejects_radius_dependency_and_truth_mutations() -> None:
    payload = _payload()
    linear = _section(payload, "linear_inverse_heat")
    radius = _section(linear, "radius")
    radius["denominator"] = 5
    with pytest.raises(ValidationError, match="one quarter"):
        b183.B183SemigroupRangeFrontierCertificate.model_validate(payload)

    payload = _payload()
    source = _section(payload, "source")
    dependencies = source["dependencies"]
    assert isinstance(dependencies, list)
    first = dependencies[0]
    assert isinstance(first, dict)
    first["sha256"] = "0" * 64
    with pytest.raises(ValidationError, match="dependencies or execution closure drifted"):
        b183.B183SemigroupRangeFrontierCertificate.model_validate(payload)

    payload = _payload()
    truth = _section(payload, "truth")
    truth["b182_forward_preimage_certified"] = True
    with pytest.raises(ValidationError):
        b183.B183SemigroupRangeFrontierCertificate.model_validate(payload)


def test_certificate_rejects_b46_bound_and_decision_mutations() -> None:
    payload = _payload()
    b46 = _section(payload, "b46_amplitude_orbit_no_go")
    palinstrophy = _section(b46, "scalar_unit_palinstrophy_lower")
    palinstrophy["numerator"] = 10**30
    with pytest.raises(ValidationError, match="palinstrophy coarse lower bound drifted"):
        b183.B183SemigroupRangeFrontierCertificate.model_validate(payload)

    payload = _payload()
    gate = _section(payload, "two_d_three_c_amplitude_gate")
    gate["b46_all_amplitudes_decided_on_b52_slab"] = False
    with pytest.raises(ValidationError):
        b183.B183SemigroupRangeFrontierCertificate.model_validate(payload)

    payload = _payload()
    b46 = _section(payload, "b46_amplitude_orbit_no_go")
    b46["outside_slab_decided"] = True
    with pytest.raises(ValidationError):
        b183.B183SemigroupRangeFrontierCertificate.model_validate(payload)


def test_serialized_certificate_and_summary_rebuild_exactly(tmp_path: Path) -> None:
    certificate_path = tmp_path / "certificate.json"
    certificate_path.write_text(_certificate().model_dump_json(indent=2) + "\n")
    assert certificate_path.read_bytes() == CERTIFICATE.read_bytes()
    rebuilt_summary = b183.build_b183_summary(
        ROOT,
        (
            ROOT / "src/ns_persistence/certification/b182_semigroup_range_frontier.py",
            PROOF,
            RESEARCH,
            EVIDENCE / "README.md",
            CERTIFICATE,
            ROOT / "tests/test_b183_b182_semigroup_range_frontier.py",
        ),
    )
    assert rebuilt_summary.model_dump_json(indent=2) + "\n" == SUMMARY.read_text()
    assert b183.verify_b183_summary(b183.B183DependencyPaths(root=ROOT), SUMMARY) == rebuilt_summary


def test_literal_fresh_module_build_is_byte_identical(tmp_path: Path) -> None:
    output = tmp_path / "fresh.json"
    subprocess.run(
        (
            sys.executable,
            "-B",
            "-m",
            "ns_persistence.certification.b182_semigroup_range_frontier",
            "build",
            ".",
            str(output),
        ),
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    assert output.read_bytes() == CERTIFICATE.read_bytes()


def _fresh_local_imports(module_name: str, python_path: str) -> set[str]:
    script = (
        "import sys; from pathlib import Path; root=Path('.').resolve(); "
        f"import {module_name}; "
        "paths=sorted({Path(m.__file__).resolve().relative_to(root).as_posix() "
        "for m in tuple(sys.modules.values()) if getattr(m,'__file__',None) "
        "and Path(m.__file__).resolve().is_relative_to(root) "
        "and '.venv' not in str(Path(m.__file__).resolve())}); "
        "sys.stdout.write('\\n'.join(paths)+'\\n')"
    )
    environment = os.environ.copy()
    environment["PYTHONPATH"] = python_path
    completed = subprocess.run(
        (sys.executable, "-B", "-c", script),
        cwd=ROOT,
        env=environment,
        check=True,
        capture_output=True,
        text=True,
    )
    return set(completed.stdout.splitlines())


def test_fresh_execution_and_b46_replay_closures_are_complete() -> None:
    expected_build = {
        "src/ns_persistence/__init__.py",
        "src/ns_persistence/certification/__init__.py",
        "src/ns_persistence/certification/b182_semigroup_range_frontier.py",
        "src/ns_persistence/certification/genuinely_3d.py",
        "src/ns_persistence/certification/intervals.py",
        "src/ns_persistence/certification/local_persistence.py",
        "src/ns_persistence/diagnostics.py",
        "src/ns_persistence/lattice.py",
        "src/ns_persistence/mode_networks.py",
        "src/ns_persistence/models.py",
        "src/ns_persistence/optimizers.py",
        "src/ns_persistence/sparse_diagnostics.py",
        "src/ns_persistence/spectral.py",
        "src/ns_persistence/triads.py",
        "src/ns_persistence/types.py",
    }
    expected_b46 = {
        "src/ns_persistence/__init__.py",
        "src/ns_persistence/diagnostics.py",
        "src/ns_persistence/lattice.py",
        "src/ns_persistence/mode_networks.py",
        "src/ns_persistence/models.py",
        "src/ns_persistence/optimizers.py",
        "src/ns_persistence/spectral.py",
        "src/ns_persistence/triads.py",
        "src/ns_persistence/types.py",
        "tests/test_b46_hgamma_sign_reversal_bracket.py",
        "tests/test_b46_paired_wiener_five_residence.py",
        "tests/test_b46_scalar_scale_residence_optimization.py",
        "tests/test_b46_sixth_order_h2_tail_residence.py",
        "tests/test_b46_time_weighted_wiener_four_residence.py",
        "tests/test_b46_wiener_residence_majorant.py",
        "tests/test_balanced_multiseed_second_jet_obstruction.py",
        "tests/test_dilated_phase_balanced_depth_three_launch.py",
        "tests/test_finite_support_clean_edge_obstruction.py",
        "tests/test_h1_compact_h2_bounded_p1_neighborhood.py",
        "tests/test_moving_normal_residual_sign_obstruction.py",
        "tests/test_temporal_bernstein_initial_jet_obstruction.py",
    }
    build_imports = _fresh_local_imports(
        "ns_persistence.certification.b182_semigroup_range_frontier", "src"
    )
    b46_imports = _fresh_local_imports("test_b46_hgamma_sign_reversal_bracket", "tests:src")
    assert build_imports == expected_build
    assert b46_imports == expected_b46
    locked = {row.path for row in _certificate().source.dependencies}
    assert (
        expected_build - {"src/ns_persistence/certification/b182_semigroup_range_frontier.py"}
        <= locked
    )
    assert expected_b46 <= locked


def test_summary_rejects_truth_and_artifact_shape_mutations() -> None:
    payload: JsonObject = TypeAdapter(JsonObject).validate_json(SUMMARY.read_text())
    truth = _section(payload, "truth_boundary")
    truth["b182_forward_preimage_certified"] = True
    with pytest.raises(ValidationError):
        b183.B183EvidenceSummary.model_validate(payload)

    payload = JSON_OBJECT_ADAPTER.validate_json(SUMMARY.read_text())
    artifacts: object = payload["artifacts"]
    assert isinstance(artifacts, list)
    artifacts.pop()
    with pytest.raises(ValidationError):
        b183.B183EvidenceSummary.model_validate(payload)


def test_standalone_summary_verifier_rejects_forged_hashes_and_paths(tmp_path: Path) -> None:
    for index in range(6):
        payload = _summary_payload()
        artifacts = payload["artifacts"]
        assert isinstance(artifacts, list)
        artifact = artifacts[index]
        assert isinstance(artifact, dict)
        role = artifact["role"]
        assert isinstance(role, str)
        artifact["sha256"] = "0" * 64
        forged = tmp_path / f"artifact-{index}.json"
        _write_json_object(forged, payload)
        with pytest.raises(ValueError, match=f"artifact digest mismatch: {role}"):
            b183.verify_b183_summary(b183.B183DependencyPaths(root=ROOT), forged)

    payload = _summary_payload()
    payload["mathematical_sha256"] = "0" * 64
    forged = tmp_path / "mathematical-digest.json"
    _write_json_object(forged, payload)
    with pytest.raises(ValueError, match="summary mathematical digest mismatch"):
        b183.verify_b183_summary(b183.B183DependencyPaths(root=ROOT), forged)

    payload = _summary_payload()
    path_artifacts = payload["artifacts"]
    assert isinstance(path_artifacts, list)
    source = path_artifacts[0]
    assert isinstance(source, dict)
    source["path"] = "README.md"
    forged = tmp_path / "artifact-path.json"
    _write_json_object(forged, payload)
    with pytest.raises(ValidationError, match="artifact roles or paths drifted"):
        b183.verify_b183_summary(b183.B183DependencyPaths(root=ROOT), forged)


def test_standalone_summary_verifier_rehashes_transitive_dependencies(tmp_path: Path) -> None:
    summary = b183.B183EvidenceSummary.model_validate_json(SUMMARY.read_text(), strict=True)
    certificate = _certificate()
    standalone_root = tmp_path / "standalone"
    relative_paths = {
        *(artifact.path for artifact in summary.artifacts),
        *(dependency.path for dependency in certificate.source.dependencies),
    }
    for relative_path in relative_paths:
        destination = standalone_root / relative_path
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / relative_path, destination)
    standalone_summary = standalone_root / SUMMARY.relative_to(ROOT)
    standalone_summary.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(SUMMARY, standalone_summary)
    paths = b183.B183DependencyPaths(root=standalone_root)
    assert b183.verify_b183_summary(paths, standalone_summary) == summary

    dependency = certificate.source.dependencies[0]
    copied_dependency = standalone_root / dependency.path
    copied_dependency.unlink()
    with pytest.raises(ValueError, match=f"dependency missing: {dependency.role}"):
        b183.verify_b183_summary(paths, standalone_summary)

    shutil.copy2(ROOT / dependency.path, copied_dependency)
    copied_dependency.write_bytes(copied_dependency.read_bytes() + b"\n")
    with pytest.raises(ValueError, match=f"dependency digest mismatch: {dependency.role}"):
        b183.verify_b183_summary(paths, standalone_summary)


def test_proof_and_research_keep_the_strict_truth_boundary() -> None:
    proof = PROOF.read_text()
    research = RESEARCH.read_text()
    required = (
        "linear heat range only",
        "It is not a range obstruction for Navier--Stokes",
        "It does not construct a nonlinear backward solution",
        "The 3D Navier--Stokes Clay problem remains unsolved",
    )
    assert all(phrase in proof for phrase in required)
    assert "q dot u_p=1" in proof
    assert "P_(p+q)u_q=u_q" in proof
    assert "exp(2an^2)" in proof
    assert "B183 proves a range obstruction for Navier--Stokes" not in proof
    assert "B183 proves a forward preimage" not in proof
    assert "reconnaissance only" in research
    assert "Do not claim a B182 preimage or a range obstruction" in research
