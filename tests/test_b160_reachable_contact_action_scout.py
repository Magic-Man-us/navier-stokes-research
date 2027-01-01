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

import ns_persistence.experiments.reachable_contact_action_scout as b160
from ns_persistence.experiments.reachable_contact_action_scout import (
    EXPECTED_LOCAL_IMPORT_SOURCE_PATHS,
    EXPECTED_RUN_DIGESTS,
    SOURCE_LOCKS,
    B160ReachableContactActionScoutCertificate,
    CanonicalLaunchLedger,
    build_b160_reachable_contact_action_scout_certificate,
)

ROOT = Path(__file__).resolve().parents[1]
OWNED_SOURCE_LOCKS: tuple[tuple[str, str], ...] = (
    (
        "src/ns_persistence/experiments/reachable_contact_action_scout.py",
        "ead77327c3fc5b6f547f98499a8298efa95e3217ff70cccc2df3502c5ab2f37f",
    ),
    (
        "research/b160-python-design.md",
        "ae07a96e83cc0efb9d90d40ab98aeeb3508bb7fd9bce63a5637f64def79ec9d6",
    ),
    (
        "research/b160-python-findings.md",
        "2f61bdd26c5734352784d824e8656bf3cff50d33caaf6f29a6b13711a6ec5ae1",
    ),
)


@pytest.fixture(scope="module")
def certificate() -> B160ReachableContactActionScoutCertificate:
    return build_b160_reachable_contact_action_scout_certificate()


def test_b160_reconstructs_exact_action_and_canonical_material_jet(
    certificate: B160ReachableContactActionScoutCertificate,
) -> None:
    assert certificate.schema_version == "b160-reachable-contact-action-scout-v1"
    assert certificate.outcome == "exact_action_boundary_with_observational_first_arc_scout"
    action = certificate.ledger.action
    assert action.sample_log_k_sigma == 1 - action.sample_q
    assert action.sample_zeta_sigma == action.sample_q - 1 / (1 + action.sample_sigma)

    launch = certificate.ledger.launch
    assert launch.material_support_counts == (54, 54, 198, 492)
    assert launch.q_zero == (Fraction(73, 6), Fraction(7, 6))
    assert launch.q_sigma_zero == (
        Fraction(-444751, 360),
        Fraction(-51883, 360),
    )
    assert launch.k_zero_pi_squared_coefficient == (
        Fraction(454653),
        Fraction(53217),
    )
    assert launch.field_digests == (
        "75fc10596f178e9212672cd6f9ad8cf93e3e3b6af6e826db793e78a295f16364",
        "9548911d316d6a99acc417f88788bde1f89c984be5b12e65a29c70b0eeecf0bb",
        "3dc4116c90198bc16546d0d32a37a4d35bbf0ce29d358e2b3e44bb9d2c2a88e1",
        "dce51de407597f7d02a52a5cd76d56cd5d0cfb923e83a67bf345ebc17120ff6b",
    )


def test_b160_observational_rows_are_bounded_and_have_no_theorem_effect(
    certificate: B160ReachableContactActionScoutCertificate,
) -> None:
    first, second = certificate.ledger.runs
    assert tuple(run.grid_size for run in certificate.ledger.runs) == (14, 26)
    assert first.production_zero_event_brackets == second.production_zero_event_brackets == ()
    assert (
        first.q_equals_one_event_brackets
        == second.q_equals_one_event_brackets
        == ((0.02, 0.020200000000000003),)
    )
    assert (
        first.q_equals_barrier_event_brackets
        == second.q_equals_barrier_event_brackets
        == ((0.020200000000000003, 0.0204),)
    )
    assert first.maximum_zeta < -15.85
    assert second.maximum_zeta < -15.85
    assert abs(first.maximum_action - second.maximum_action) < 6.0e-9
    assert max(run.action_identity_max_error for run in certificate.ledger.runs) < 5.1e-6
    assert (
        tuple(run.observational_digest for run in certificate.ledger.runs) == EXPECTED_RUN_DIGESTS
    )

    truth = certificate.ledger.truth
    assert truth.observational_scout_completed
    assert not truth.floating_scout_has_theorem_effect
    assert not truth.later_positive_arcs_excluded
    assert not truth.reachable_contact_excluded
    assert not truth.action_remainder_bound_proved
    assert not truth.global_regularity_proved
    assert not truth.clay_solution_proved


def test_b160_phi_recurrence_and_strict_mask_are_recomputed() -> None:
    rate = np.asarray([0.0, 1.0, 1000.0], dtype=np.float64)
    phi_one, phi_two = b160._phi_arrays(rate, b160.STEP_SIZE)
    assert phi_one[0] == b160.STEP_SIZE
    assert phi_two[0] == b160.STEP_SIZE / 2.0
    x = rate[1:] * b160.STEP_SIZE
    expected_one = -np.expm1(-x) / rate[1:]
    expected_two = (np.expm1(-x) + x) / (rate[1:] * x)
    np.testing.assert_allclose(phi_one[1:], expected_one, rtol=0.0, atol=2.0e-19)
    np.testing.assert_allclose(phi_two[1:], expected_two, rtol=0.0, atol=5.0e-17)

    for grid_size, retained in (
        (14, tuple(range(-4, 5))),
        (26, tuple(range(-8, 9))),
    ):
        assert (
            tuple(
                value
                for value in range(-grid_size // 2, grid_size // 2)
                if 3 * abs(value) < grid_size
            )
            == retained
        )


def test_b160_production_exit_endpoint_is_recorded_before_arc_stop() -> None:
    times: list[float] = []
    productions: list[float] = []
    assert b160._record_production_sample(times, productions, 0.0, 2.0)
    assert not b160._record_production_sample(times, productions, 0.1, -1.0)
    assert b160._crossing_brackets(times, productions) == ((0.0, 0.1),)


def test_b160_coordinated_exact_jet_mutation_fails_at_launch_owner(
    certificate: B160ReachableContactActionScoutCertificate,
) -> None:
    launch = certificate.ledger.launch
    mutated = launch.model_copy(update={"q_zero": (launch.q_zero[0] + 1, launch.q_zero[1])})
    coordinated = mutated.model_copy(
        update={"ledger_digest": b160._digest(b160._launch_payload(mutated))}
    )
    with pytest.raises(ValidationError) as error:
        CanonicalLaunchLedger.model_validate(coordinated, strict=True)
    assert error.value.errors()[0]["loc"] == ()
    assert "canonical material jet drifted" in error.value.errors()[0]["msg"]


def test_b160_coordinated_k_zero_mutation_fails_reconstruction(
    certificate: B160ReachableContactActionScoutCertificate,
) -> None:
    launch = certificate.ledger.launch
    mutated = launch.model_copy(
        update={
            "k_zero_pi_squared_coefficient": (
                launch.k_zero_pi_squared_coefficient[0] + 1,
                launch.k_zero_pi_squared_coefficient[1],
            )
        }
    )
    coordinated = mutated.model_copy(
        update={"ledger_digest": b160._digest(b160._launch_payload(mutated))}
    )
    with pytest.raises(ValidationError) as error:
        CanonicalLaunchLedger.model_validate(coordinated, strict=True)
    assert error.value.errors()[0]["loc"] == ()
    assert "K0/pi^2 did not reconstruct" in error.value.errors()[0]["msg"]


def test_b160_json_truth_mutations_are_nonvacuous_and_fail_closed(
    certificate: B160ReachableContactActionScoutCertificate,
) -> None:
    baseline = certificate.model_dump_json()
    assert (
        B160ReachableContactActionScoutCertificate.model_validate_json(baseline, strict=True)
        == certificate
    )
    payload = json.loads(baseline)
    payload["ledger"]["truth"]["floating_scout_has_theorem_effect"] = True
    with pytest.raises(ValidationError) as error:
        B160ReachableContactActionScoutCertificate.model_validate_json(
            json.dumps(payload), strict=True
        )
    assert error.value.errors()[0]["loc"] == (
        "ledger",
        "truth",
        "floating_scout_has_theorem_effect",
    )
    assert "Input should be False" in error.value.errors()[0]["msg"]


def test_b160_top_digest_rejects_coordinated_observational_mutation(
    certificate: B160ReachableContactActionScoutCertificate,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    first, second = certificate.ledger.runs
    mutated = first.model_copy(update={"maximum_action": first.maximum_action + 1.0})
    coordinated = mutated.model_copy(
        update={"observational_digest": b160._digest(b160._run_payload(mutated))}
    )
    monkeypatch.setattr(
        b160,
        "EXPECTED_RUN_DIGESTS",
        (coordinated.observational_digest, second.observational_digest),
    )
    validated_run = b160.ScoutRunLedger.model_validate(coordinated, strict=True)
    mutated_ledger = certificate.ledger.model_copy(update={"runs": (validated_run, second)})
    candidate = certificate.model_copy(update={"ledger": mutated_ledger})
    with pytest.raises(ValidationError) as error:
        B160ReachableContactActionScoutCertificate.model_validate(candidate, strict=True)
    assert error.value.errors()[0]["loc"] == ()
    assert "complete B160 certificate digest did not reconstruct" in error.value.errors()[0]["msg"]


def test_b160_source_locks_and_fresh_import_closure_are_exact() -> None:
    for relative_path, expected in (*SOURCE_LOCKS, *OWNED_SOURCE_LOCKS):
        observed = hashlib.sha256((ROOT / relative_path).read_bytes()).hexdigest()
        assert observed == expected, relative_path

    code = """
import json
import sys
from pathlib import Path
root = Path.cwd().resolve()
import ns_persistence.experiments.reachable_contact_action_scout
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


def test_b160_observational_digests_are_fresh_process_reproducible() -> None:
    code = """
import json
from ns_persistence.experiments.reachable_contact_action_scout import (
    build_b160_reachable_contact_action_scout_certificate,
)
certificate = build_b160_reachable_contact_action_scout_certificate()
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
        b160.EXPECTED_CERTIFICATE_DIGEST,
        list(b160.EXPECTED_RUN_DIGESTS),
    ]


def test_b160_docs_preserve_exact_observational_boundary() -> None:
    prose = " ".join(
        " ".join((ROOT / path).read_text().split())
        for path in (
            "research/b160-python-design.md",
            "research/b160-python-findings.md",
        )
    )
    for statement in (
        "Status: proven",
        "54/54/198/492",
        "d log K/d sigma=1-q",
        "no theorem effect",
        "later positive",
        "action remainder bound",
        "Clay",
    ):
        assert statement in prose


def test_b160_digests_are_frozen(
    certificate: B160ReachableContactActionScoutCertificate,
) -> None:
    assert certificate.ledger.action.ledger_digest == b160.EXPECTED_ACTION_DIGEST
    assert certificate.ledger.launch.ledger_digest == b160.EXPECTED_LAUNCH_DIGEST
    assert certificate.mathematical_digest == b160.EXPECTED_MATHEMATICAL_DIGEST
    assert certificate.certificate_digest == b160.EXPECTED_CERTIFICATE_DIGEST
    assert len(certificate.mathematical_digest) == 64
    assert math.isfinite(certificate.ledger.runs[1].maximum_action)
