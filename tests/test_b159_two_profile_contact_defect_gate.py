from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest
from pydantic import ValidationError

import ns_persistence.experiments.two_profile_contact_defect_gate as b159
from ns_persistence.experiments.two_profile_contact_defect_gate import (
    EXPECTED_LOCAL_IMPORT_SOURCE_PATHS,
    EXPECTED_MATHEMATICAL_DIGEST,
    SOURCE_LOCKS,
    B159TwoProfileContactDefectCertificate,
    ContactRow,
    ProfileLedger,
    TwoProfileContactDefectError,
    build_b159_two_profile_contact_defect_certificate,
)

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
PACKET_SOURCE_LOCKS: tuple[tuple[str, str], ...] = (
    (
        "src/ns_persistence/experiments/two_profile_contact_defect_gate.py",
        "9dc4712c76d5dfec47d63d9d1621f1f9c43ce2752d513ff920e7d83fb41fbce4",
    ),
    (
        "research/b159-python-design.md",
        "df4cc4fcfc9cab7cc6ac6f477cab623d0891b2d290a8c878d35368a305bdc17f",
    ),
    (
        "research/b159-python-findings.md",
        "8b920007645abb0ee31bf584f951beed690fcc0962177b76a5849cf18d3f2092",
    ),
)


@pytest.fixture(scope="module")
def certificate() -> B159TwoProfileContactDefectCertificate:
    return build_b159_two_profile_contact_defect_certificate()


def _error_summary(error: ValidationError) -> tuple[tuple[tuple[Any, ...], str], ...]:
    return tuple((tuple(item["loc"]), str(item["msg"])) for item in error.errors())


def test_exact_profiles_reconstruct_requested_invariants(
    certificate: B159TwoProfileContactDefectCertificate,
) -> None:
    ledger = certificate.ledger
    assert (ledger.dilation, ledger.translation, ledger.weights) == (
        2,
        (1, 2, 3),
        (Fraction(3, 5), Fraction(4, 5)),
    )
    assert (
        ledger.base.support_count,
        ledger.base.nonlinear_support_count,
        ledger.base.e,
        ledger.base.s,
        ledger.base.d,
        ledger.base.q4,
        ledger.base.q3,
        ledger.base.q2,
    ) == (
        8,
        24,
        Fraction(72),
        Fraction(8),
        Fraction(152),
        Fraction(1_600),
        Fraction(-80),
        Fraction(336),
    )
    assert (
        ledger.mixture.support_count,
        ledger.mixture.nonlinear_support_count,
        ledger.mixture.e,
        ledger.mixture.s,
        ledger.mixture.d,
        ledger.mixture.q4,
        ledger.mixture.q3,
        ledger.mixture.q2,
    ) == (
        16,
        84,
        Fraction(72),
        Fraction(728, 125),
        Fraction(11_096, 25),
        Fraction(5_349_056, 3_125),
        Fraction(-4_528, 25),
        Fraction(17_808, 5),
    )
    assert ledger.base.mean_zero and ledger.base.hermitian and ledger.base.transverse
    assert ledger.mixture.mean_zero and ledger.mixture.hermitian and ledger.mixture.transverse


def test_directed_constants_and_hard_primary_sign_gate(
    certificate: B159TwoProfileContactDefectCertificate,
) -> None:
    constants = certificate.ledger.transcendentals
    primary = certificate.ledger.primary
    assert Fraction(3) < constants.pi[0] <= constants.pi[1] < Fraction(22, 7)
    assert Fraction(1, 16) < constants.rho[0] <= constants.rho[1] < Fraction(13, 200)
    assert Fraction(3_464, 25) < primary.production_margin[0]
    assert primary.production_margin[1] < Fraction(20_232, 125)
    hard_margin = Fraction(1_600**4 * 769_573_298_112, 625)
    assert primary.curvature_minus_production_square[0] > hard_margin
    assert primary.k[0] > 1
    assert primary.root[0] > 1
    assert primary.lower_root_residual[1] < 0 < primary.upper_root_residual[0]
    assert primary.division_free_defect[1] < 0


def test_complete_material_replay_matches_polynomial_path(
    certificate: B159TwoProfileContactDefectCertificate,
) -> None:
    primary = certificate.ledger.primary
    assert primary.direct_material_replay
    assert primary.direct_support_counts == (16, 105, 361)
    assert primary.direct_pair_counts == (256, 3_360)
    assert primary.direct_contains_polynomial
    assert (
        primary.direct_second_derivative[0]
        <= primary.second_derivative_polynomial[0]
        <= primary.second_derivative_polynomial[1]
        <= primary.direct_second_derivative[1]
    )
    assert primary.material_formula.endswith("<curl u,curl DF(u)[F]>")


def test_contact_and_truth_boundary_are_exactly_scoped(
    certificate: B159TwoProfileContactDefectCertificate,
) -> None:
    primary = certificate.ledger.primary
    control = certificate.ledger.base_control
    assert primary.e0[0] > 0
    assert control.k[0] > 1
    assert control.root[0] > 1
    assert control.division_free_defect[1] < 0
    assert not control.direct_material_replay
    truth = certificate.ledger.truth
    assert truth.exact_base_control_counterexample
    assert truth.exact_two_profile_counterexample
    assert truth.all_state_favorable_defect_inequality_falsified
    assert not truth.mixing_necessary_for_all_state_counterexample
    assert not truth.reachability_proved
    assert not truth.reachable_first_contact_theorem_falsified
    assert not truth.trajectory_tube_proved
    assert not truth.endpoint_bound_proved
    assert not truth.lifespan_proved
    assert not truth.uniqueness_proved
    assert not truth.continuation_proved
    assert not truth.global_regularity_proved
    assert not truth.arbitrary_data_regularity_proved
    assert not truth.clay_solution_proved


def test_strict_json_round_trip_and_mathematical_digest(
    certificate: B159TwoProfileContactDefectCertificate,
) -> None:
    replayed = B159TwoProfileContactDefectCertificate.model_validate_json(
        certificate.model_dump_json(), strict=True
    )
    assert replayed == certificate
    assert replayed.mathematical_digest == EXPECTED_MATHEMATICAL_DIGEST
    assert (
        replayed.mathematical_digest
        == hashlib.sha256(replayed.ledger.model_dump_json().encode()).hexdigest()
    )


def test_hostile_profile_and_contact_mutations_fail_closed(
    certificate: B159TwoProfileContactDefectCertificate,
) -> None:
    baseline_profile = certificate.ledger.mixture
    assert (
        ProfileLedger.model_validate_json(baseline_profile.model_dump_json(), strict=True)
        == baseline_profile
    )
    profile_data = json.loads(baseline_profile.model_dump_json())
    profile_data["e"] = "73"
    with pytest.raises(ValidationError) as profile_error:
        ProfileLedger.model_validate_json(json.dumps(profile_data), strict=True)
    assert any(
        "exact invariants drifted" in message for _, message in _error_summary(profile_error.value)
    )

    baseline_row = certificate.ledger.primary
    assert (
        ContactRow.model_validate_json(baseline_row.model_dump_json(), strict=True) == baseline_row
    )
    forged_row = baseline_row.model_copy(
        update={
            "division_free_defect": (
                baseline_row.division_free_defect[0] - 1,
                baseline_row.division_free_defect[1] - 1,
            )
        }
    )
    row_data = json.loads(forged_row.model_dump_json())
    row_data["ledger_digest"] = b159._digest(b159._row_payload(forged_row))
    with pytest.raises(ValidationError) as row_error:
        ContactRow.model_validate_json(json.dumps(row_data), strict=True)
    assert any(
        "frozen primary_two_profile digest drifted" in message
        for _, message in _error_summary(row_error.value)
    )


def test_hostile_root_truth_and_instance_mutations_fail_closed(
    certificate: B159TwoProfileContactDefectCertificate,
) -> None:
    row_data = json.loads(certificate.ledger.primary.model_dump_json())
    row_data["lower_root_residual"] = ["0", "1"]
    with pytest.raises(ValidationError) as root_error:
        ContactRow.model_validate_json(json.dumps(row_data), strict=True)
    assert any(
        "root is not bracketed" in message for _, message in _error_summary(root_error.value)
    )

    forged_truth = certificate.ledger.truth.model_copy(update={"reachability_proved": True})
    forged_ledger = certificate.ledger.model_copy(update={"truth": forged_truth})
    forged_certificate = certificate.model_copy(update={"ledger": forged_ledger})
    with pytest.raises(ValidationError) as instance_error:
        B159TwoProfileContactDefectCertificate.model_validate(forged_certificate, strict=True)
    assert any(
        loc[-1:] == ("reachability_proved",) for loc, _ in _error_summary(instance_error.value)
    )


def test_source_locks_are_verified_before_replay(
    certificate: B159TwoProfileContactDefectCertificate,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    assert certificate.ledger.source.source_locks == SOURCE_LOCKS
    for relative_path, expected in SOURCE_LOCKS:
        observed = hashlib.sha256((REPOSITORY_ROOT / relative_path).read_bytes()).hexdigest()
        assert observed == expected
    first_path, _ = SOURCE_LOCKS[0]
    monkeypatch.setattr(b159, "SOURCE_LOCKS", ((first_path, "0" * 64), *SOURCE_LOCKS[1:]))
    with pytest.raises(TwoProfileContactDefectError, match="source lock drifted"):
        build_b159_two_profile_contact_defect_certificate()


def test_fresh_import_manifest_matches_locked_local_closure() -> None:
    script = """
import json
import sys
from pathlib import Path
import ns_persistence.experiments.two_profile_contact_defect_gate
root = Path.cwd().resolve()
paths = set()
for module in tuple(sys.modules.values()):
    raw = getattr(module, '__file__', None)
    if raw is None:
        continue
    try:
        relative = Path(raw).resolve().relative_to(root)
    except ValueError:
        continue
    if relative.suffix == '.py' and relative.parts[:2] == ('src', 'ns_persistence'):
        paths.add(relative.as_posix())
print(json.dumps(sorted(paths)))
"""
    completed = subprocess.run(
        [sys.executable, "-c", script],
        cwd=REPOSITORY_ROOT,
        env={"PYTHONPATH": "src"},
        check=True,
        capture_output=True,
        text=True,
    )
    observed = frozenset(json.loads(completed.stdout))
    assert observed == EXPECTED_LOCAL_IMPORT_SOURCE_PATHS
    imported_locks = {path for path, _ in SOURCE_LOCKS if path.startswith("src/ns_persistence/")}
    assert (
        observed - {"src/ns_persistence/experiments/two_profile_contact_defect_gate.py"}
        == imported_locks
    )


def test_packet_source_locks() -> None:
    for relative_path, expected in PACKET_SOURCE_LOCKS:
        assert expected != "TO_BE_FROZEN"
        observed = hashlib.sha256((REPOSITORY_ROOT / relative_path).read_bytes()).hexdigest()
        assert observed == expected
