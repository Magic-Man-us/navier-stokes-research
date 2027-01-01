from __future__ import annotations

import hashlib
import json
import math
import os
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np
import pytest
from pydantic import ValidationError

import ns_persistence.experiments.threshold_surface_shooting as b161
from ns_persistence.experiments.threshold_surface_shooting import (
    EXPECTED_LOCAL_IMPORT_SOURCE_PATHS,
    EXPECTED_PROFILE_DIGESTS,
    EXPECTED_RUN_DIGESTS,
    SOURCE_LOCKS,
    B161ThresholdSurfaceShootingCertificate,
    ShootingRunLedger,
    ThresholdProfileLedger,
    ThresholdSurfaceShootingError,
    ThresholdTheoremLedger,
    build_b161_threshold_surface_shooting_certificate,
)

ROOT = Path(__file__).resolve().parents[1]
OWNED_SOURCE_LOCKS: tuple[tuple[str, str], ...] = (
    (
        "src/ns_persistence/experiments/threshold_surface_shooting.py",
        "a9ab345328f0c2487d4aec7a0543511af385c174ad65505698ec55511cdf61e8",
    ),
    (
        "research/b161-python-design.md",
        "abb3f75cb5d9567083d5106cf49dabb31a5a66bfb7ef9c3487802e75ccb3c571",
    ),
    (
        "research/b161-python-findings.md",
        "1ed805ff1ccf6d099e03076d86368805670d05c86fa36738a3b32c34e3186f72",
    ),
)


@pytest.fixture(scope="module")
def certificate() -> B161ThresholdSurfaceShootingCertificate:
    return build_b161_threshold_surface_shooting_certificate()


def test_b161_exact_division_free_theorem_reconstructs(
    certificate: B161ThresholdSurfaceShootingCertificate,
) -> None:
    theorem = certificate.ledger.theorem
    assert theorem.smooth_extension_domain == "E>0,E0>0,1+sigma!=0"
    assert theorem.sample_q == Fraction(7)
    assert theorem.sample_m == Fraction(3)
    assert theorem.sample_b_dot == Fraction(8, 189)
    assert theorem.threshold_sample_b == 0
    assert theorem.threshold_sample_b_dot == Fraction(40, 189)
    assert not theorem.division_by_r_used
    assert "not automatically an extremum" in theorem.m_zero_interpretation
    assert "Q,M scale nu^6" in theorem.viscosity_scaling
    assert "same-torus" in theorem.spatial_dilation_scaling
    assert "positive integers" in theorem.spatial_dilation_scaling
    assert "n^-6" in theorem.spatial_dilation_scaling


def test_b161_exact_threshold_profiles_reconstruct_b159_invariants(
    certificate: B161ThresholdSurfaceShootingCertificate,
) -> None:
    base, mixture = certificate.ledger.profiles
    assert (base.support_count, mixture.support_count) == (8, 16)
    assert (base.dimensionless_threshold_amplitude, mixture.dimensionless_threshold_amplitude) == (
        Fraction(19),
        Fraction(6935, 91),
    )
    assert (base.curvature_ratio, mixture.curvature_ratio) == (
        Fraction(576416),
        Fraction(10279747048864, 1035125),
    )
    assert (base.field_digest, base.threshold_field_digest) == (
        "20d7a356e8e98083af5af5fdd7d89403fa10320aacd164f571509a25dd41f7af",
        "988fdd8d9f563299af2ef46f37b47dfacc47420efa40f416ed868f7b95fefa40",
    )
    assert (mixture.field_digest, mixture.threshold_field_digest) == (
        "dee1b92c9b2bab91c313fff9e3c988d4b21858112ffaf3f5dc0d37e3ce489900",
        "74403419ab4ebf4bd4eab82ab6ef5725372a120bbc9a6a6ad4c794f114605c2c",
    )
    assert all(profile.threshold_r_exactly_zero for profile in (base, mixture))
    assert all(
        profile.radial_regular_value_from_amplitude_derivative_proved for profile in (base, mixture)
    )
    assert all(
        profile.full_pde_dynamical_transversality_from_curvature_proved
        for profile in (base, mixture)
    )
    assert not any(
        profile.support_restricted_vector_field_invariance_proved for profile in (base, mixture)
    )


def test_b161_observational_rows_are_bounded_and_have_no_theorem_effect(
    certificate: B161ThresholdSurfaceShootingCertificate,
) -> None:
    runs = certificate.ledger.runs
    assert len(runs) == 8
    assert tuple((run.profile, run.grid_size, run.step_size) for run in runs) == tuple(
        (profile, grid, step)
        for profile in ("base", "mixture")
        for grid in (14, 26)
        for step in (0.0001, 0.00005)
    )
    assert all(run.sampled_r_zero_brackets == ((0.0, 0.0),) for run in runs)
    assert all(len(run.sampled_m_zero_brackets) == 1 for run in runs)
    assert all(run.sampled_b_one_brackets == () for run in runs)
    assert max(run.maximum_sampled_b for run in runs[:4]) < 2.5e-11
    assert max(run.maximum_sampled_b for run in runs[4:]) < 4.3e-13
    assert 0.008 <= runs[0].sampled_m_zero_brackets[0][0] <= 0.009
    assert 0.0015 <= runs[4].sampled_m_zero_brackets[0][0] <= 0.002
    assert tuple(run.observational_digest for run in runs) == EXPECTED_RUN_DIGESTS

    truth = certificate.ledger.truth
    assert truth.local_regular_threshold_hypersurfaces_from_radial_derivative_proved
    assert truth.full_pde_dynamical_transversality_at_seeds_from_curvature_proved
    assert not truth.support_restricted_galerkin_invariance_proved
    assert not truth.b_spatial_dilation_invariant
    assert not truth.floating_scout_has_theorem_effect
    assert not truth.continuous_sign_between_samples_proved
    assert not truth.reachable_contact_proved
    assert not truth.global_regularity_proved
    assert not truth.clay_solution_proved


def test_b161_phi_recurrence_strict_mask_and_event_points_recompute() -> None:
    rate = np.asarray([0.0, 1.0, 1000.0], dtype=np.float64)
    phi_one, phi_two = b161._phi_arrays(rate, 0.0001)
    assert phi_one[0] == 0.0001
    assert phi_two[0] == 0.00005
    x = rate[1:] * 0.0001
    np.testing.assert_allclose(phi_one[1:], -np.expm1(-x) / rate[1:], rtol=0.0, atol=2.0e-19)
    np.testing.assert_allclose(
        phi_two[1:],
        (np.expm1(-x) + x) / (rate[1:] * x),
        rtol=0.0,
        atol=5.0e-17,
    )
    for grid_size, retained in ((14, tuple(range(-4, 5))), (26, tuple(range(-8, 9)))):
        assert (
            tuple(
                value
                for value in range(-grid_size // 2, grid_size // 2)
                if 3 * abs(value) < grid_size
            )
            == retained
        )
    assert b161._crossing_brackets([0.0, 0.1], [0.0, 1.0]) == ((0.0, 0.0),)
    assert b161._crossing_brackets([0.0, 0.1], [1.0, -1.0]) == ((0.0, 0.1),)


def test_b161_coordinated_theorem_mutation_fails_frozen_owner(
    certificate: B161ThresholdSurfaceShootingCertificate,
) -> None:
    theorem = certificate.ledger.theorem
    changed_second = theorem.sample_e_second + 1
    changed_q = theorem.sample_e * changed_second - 2 * theorem.sample_r**2
    changed_m = (1 + theorem.sample_sigma) * changed_q - theorem.sample_r**2
    changed_b_dot = (
        theorem.sample_nu**3
        * changed_m
        / (
            theorem.sample_gamma
            * theorem.sample_e0
            * theorem.sample_e**3
            * (1 + theorem.sample_sigma) ** 2
        )
    )
    mutated = theorem.model_copy(
        update={
            "sample_e_second": changed_second,
            "sample_q": changed_q,
            "sample_m": changed_m,
            "sample_b_dot": changed_b_dot,
        }
    )
    coordinated = mutated.model_copy(
        update={"ledger_digest": b161._digest(b161._theorem_payload(mutated))}
    )
    with pytest.raises(ValidationError) as error:
        ThresholdTheoremLedger.model_validate(coordinated, strict=True)
    assert error.value.errors()[0]["loc"] == ()
    assert "frozen threshold theorem digest drifted" in error.value.errors()[0]["msg"]


def test_b161_coordinated_profile_mutation_fails_exact_reconstruction(
    certificate: B161ThresholdSurfaceShootingCertificate,
) -> None:
    profile = certificate.ledger.profiles[0]
    changed_q4 = profile.q4 + 1
    changed_curvature = (
        changed_q4 * profile.dimensionless_threshold_amplitude**2
        + profile.q3 * profile.dimensionless_threshold_amplitude
        + profile.q2
    )
    mutated = profile.model_copy(update={"q4": changed_q4, "curvature_ratio": changed_curvature})
    coordinated = mutated.model_copy(
        update={"ledger_digest": b161._digest(b161._profile_payload(mutated))}
    )
    with pytest.raises(ValidationError) as error:
        ThresholdProfileLedger.model_validate(coordinated, strict=True)
    assert error.value.errors()[0]["loc"] == ()
    assert "sealed B159 threshold profile drifted" in error.value.errors()[0]["msg"]


def test_b161_json_truth_mutation_is_nonvacuous_and_fail_closed(
    certificate: B161ThresholdSurfaceShootingCertificate,
) -> None:
    baseline = certificate.model_dump_json()
    assert (
        B161ThresholdSurfaceShootingCertificate.model_validate_json(baseline, strict=True)
        == certificate
    )
    payload = json.loads(baseline)
    payload["ledger"]["truth"]["floating_scout_has_theorem_effect"] = True
    with pytest.raises(ValidationError) as error:
        B161ThresholdSurfaceShootingCertificate.model_validate_json(
            json.dumps(payload), strict=True
        )
    assert error.value.errors()[0]["loc"] == (
        "ledger",
        "truth",
        "floating_scout_has_theorem_effect",
    )
    assert "Input should be False" in error.value.errors()[0]["msg"]


def test_b161_top_digest_rejects_coordinated_observational_mutation(
    certificate: B161ThresholdSurfaceShootingCertificate,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    first, *remainder = certificate.ledger.runs
    mutated = first.model_copy(
        update={"maximum_sampled_b": b161._canonical_float(first.maximum_sampled_b + 1.0)}
    )
    coordinated = mutated.model_copy(
        update={"observational_digest": b161._digest(b161._run_payload(mutated))}
    )
    monkeypatch.setattr(
        b161,
        "EXPECTED_RUN_DIGESTS",
        (coordinated.observational_digest, *EXPECTED_RUN_DIGESTS[1:]),
    )
    validated = b161.ShootingRunLedger.model_validate(coordinated, strict=True)
    changed_ledger = certificate.ledger.model_copy(update={"runs": (validated, *remainder)})
    candidate = certificate.model_copy(update={"ledger": changed_ledger})
    with pytest.raises(ValidationError) as error:
        B161ThresholdSurfaceShootingCertificate.model_validate(candidate, strict=True)
    assert error.value.errors()[0]["loc"] == ()
    assert "complete B161 certificate digest did not reconstruct" in error.value.errors()[0]["msg"]


def test_b161_run_rejects_within_bucket_maximum_b_mutation(
    certificate: B161ThresholdSurfaceShootingCertificate,
) -> None:
    run = certificate.ledger.runs[0]
    mutated = run.model_copy(update={"maximum_sampled_b": run.maximum_sampled_b * (1.0 + 1.0e-8)})
    assert b161._run_payload(mutated) == b161._run_payload(run)
    assert b161._digest(b161._run_payload(mutated)) == run.observational_digest
    with pytest.raises(ValidationError) as error:
        ShootingRunLedger.model_validate(mutated, strict=True)
    assert error.value.errors()[0]["loc"] == ()
    assert "canonical" in error.value.errors()[0]["msg"]


def test_b161_run_rejects_within_bucket_bracket_endpoint_mutation(
    certificate: B161ThresholdSurfaceShootingCertificate,
) -> None:
    run = certificate.ledger.runs[0]
    left, right = run.sampled_m_zero_brackets[0]
    mutated = run.model_copy(update={"sampled_m_zero_brackets": ((left * (1.0 + 1.0e-8), right),)})
    assert b161._run_payload(mutated) == b161._run_payload(run)
    assert b161._digest(b161._run_payload(mutated)) == run.observational_digest
    with pytest.raises(ValidationError) as error:
        ShootingRunLedger.model_validate(mutated, strict=True)
    assert error.value.errors()[0]["loc"] == ()
    assert "canonical" in error.value.errors()[0]["msg"]


def test_b161_repeated_public_build_rechecks_source_locks_before_construction(
    certificate: B161ThresholdSurfaceShootingCertificate,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    assert certificate.schema_version == b161.SCHEMA_VERSION
    first_path, first_digest = b161.SOURCE_LOCKS[0]
    monkeypatch.setattr(
        b161,
        "SOURCE_LOCKS",
        ((first_path, "0" * len(first_digest)), *b161.SOURCE_LOCKS[1:]),
    )

    def forbidden_predecessor_construction() -> None:
        pytest.fail("predecessor construction ran before source-lock validation")

    monkeypatch.setattr(b161, "_validated_b159", forbidden_predecessor_construction)
    with pytest.raises(ThresholdSurfaceShootingError, match="source lock drifted"):
        build_b161_threshold_surface_shooting_certificate()


def test_b161_source_locks_and_fresh_import_closure_are_exact() -> None:
    assert len(SOURCE_LOCKS) == len(set(SOURCE_LOCKS))
    for relative_path, expected in (*SOURCE_LOCKS, *OWNED_SOURCE_LOCKS):
        observed = hashlib.sha256((ROOT / relative_path).read_bytes()).hexdigest()
        assert observed == expected, relative_path

    code = """
import json
import sys
from pathlib import Path
root = Path.cwd().resolve()
import ns_persistence.experiments.threshold_surface_shooting
paths = []
for module in sys.modules.values():
    source = getattr(module, '__file__', None)
    if source is None:
        continue
    path = Path(source).resolve()
    try:
        relative = path.relative_to(root)
    except ValueError:
        continue
    if relative.parts[0] == 'src' and relative.suffix == '.py':
        paths.append(relative.as_posix())
print(json.dumps(sorted(set(paths))))
"""
    result = subprocess.run(
        [sys.executable, "-c", code],
        cwd=ROOT,
        env={"PYTHONPATH": "src"},
        check=True,
        capture_output=True,
        text=True,
    )
    assert frozenset(json.loads(result.stdout)) == EXPECTED_LOCAL_IMPORT_SOURCE_PATHS


def test_b161_observational_digests_are_fresh_process_reproducible() -> None:
    code = """
import json
from ns_persistence.experiments.threshold_surface_shooting import (
    build_b161_threshold_surface_shooting_certificate,
)
certificate = build_b161_threshold_surface_shooting_certificate()
print(json.dumps([
    certificate.certificate_digest,
    [run.observational_digest for run in certificate.ledger.runs],
]))
"""
    default_environment = os.environ | {"PYTHONPATH": "src:tests"}
    for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
        default_environment.pop(variable, None)
    one_thread_environment = default_environment | {
        "OPENBLAS_NUM_THREADS": "1",
        "OMP_NUM_THREADS": "1",
        "MKL_NUM_THREADS": "1",
    }
    outputs = tuple(
        subprocess.run(
            [sys.executable, "-c", code],
            cwd=ROOT,
            env=environment,
            check=True,
            capture_output=True,
            text=True,
        ).stdout
        for environment in (default_environment, one_thread_environment)
    )
    assert outputs[0] == outputs[1]
    assert json.loads(outputs[0]) == [
        b161.EXPECTED_CERTIFICATE_DIGEST,
        list(b161.EXPECTED_RUN_DIGESTS),
    ]


def test_b161_docs_preserve_exact_observational_boundary() -> None:
    prose = " ".join(
        " ".join((ROOT / path).read_text().split())
        for path in (
            "research/b161-python-design.md",
            "research/b161-python-findings.md",
        )
    )
    for statement in (
        "Status: proven",
        "M=(1+sigma)Q-R^2",
        "not automatically an extremum",
        "H^m",
        "support-restricted",
        "n^-6",
        "sampled",
        "no theorem effect",
        "Clay",
    ):
        assert statement in prose


def test_b161_digests_are_frozen(
    certificate: B161ThresholdSurfaceShootingCertificate,
) -> None:
    assert certificate.ledger.theorem.ledger_digest == b161.EXPECTED_THEOREM_DIGEST
    assert tuple(profile.ledger_digest for profile in certificate.ledger.profiles) == (
        EXPECTED_PROFILE_DIGESTS
    )
    assert certificate.mathematical_digest == b161.EXPECTED_MATHEMATICAL_DIGEST
    assert certificate.certificate_digest == b161.EXPECTED_CERTIFICATE_DIGEST
    assert len(certificate.mathematical_digest) == 64
    assert all(math.isfinite(run.maximum_sampled_b) for run in certificate.ledger.runs)
