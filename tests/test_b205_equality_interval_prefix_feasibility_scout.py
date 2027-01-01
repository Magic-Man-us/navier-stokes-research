import copy
import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest
from pydantic import ValidationError

from ns_persistence.experiments import equality_interval_prefix_feasibility_scout as b205

ROOT = Path(__file__).resolve().parents[1]
PILOT_PATH = ROOT / "research/runs/b205-equality-interval-prefix-feasibility-scout/b205-pilot.json"
PILOT_SHA256 = "c0dad19abff0226236df53c95449a5744c572959a1667c2509fc611a0f5631bf"
TARGET_SOURCE_PATH = "src/ns_persistence/experiments/equality_interval_prefix_feasibility_scout.py"
TARGET_SOURCE_SHA256 = "ddf34d75e58470c17e623a622cbef45bc887c53693695c0495bf7eb93e46cec2"
EXPECTED_EXECUTION_DEPENDENCIES = (
    (
        "src/ns_persistence/__init__.py",
        "3172ab29115e925501591239b3b9f0b3a3761fd9f94b9d7cfb7aee5078878cb4",
    ),
    (
        "src/ns_persistence/diagnostics.py",
        "02212cdc8e1c22cd93f4271aa105dff52dc4dc6cb54c0737e2913fb7bffc9e71",
    ),
    (
        "src/ns_persistence/experiments/__init__.py",
        "5384bfdb2df380b6557cc7a71d16891415bccaa87699406e236f752c6415389f",
    ),
    (
        "src/ns_persistence/lattice.py",
        "facbbaf6fe23d829ce80f0c2ba046640850fc634cb5cbf5e4ecc33f1f52a5b45",
    ),
    (
        "src/ns_persistence/mode_networks.py",
        "167aded3339fcee77788847dde2cdc7af1ea0fe37a4a42ece5b28a6a17122854",
    ),
    (
        "src/ns_persistence/models.py",
        "8e6b754384d82a19afb3028b8e3e5e6801a21019ce9d1bd6f4e7755cca302462",
    ),
    (
        "src/ns_persistence/optimizers.py",
        "12550c00b2fc2b8252915650bc9d02187e12fca10923e50ab2b6c4dda5d3eeff",
    ),
    (
        "src/ns_persistence/spectral.py",
        "37201c33c531ca2962cc0559636c6a8c10f759a40ddbc94ba4dee75534929708",
    ),
    (
        "src/ns_persistence/triads.py",
        "e5adf901ec348bc09d5f3e117f782afc3170aaa1366d6baa22cb5e43de803911",
    ),
    (
        "src/ns_persistence/types.py",
        "6e834b200ebe584fe85f81b12c5d98ba1e7cee2c6b076e35347a47eceb65f416",
    ),
)
COPIED_ROOT_EVIDENCE_PATHS = (
    "src/ns_persistence/certification/finite_support_equality_interval_rigidity.py",
    "proofs/b204-finite-support-equality-interval-rigidity.md",
    "research/runs/b204-finite-support-equality-interval-rigidity/b204-certificate.json",
    "research/runs/b205-equality-interval-prefix-feasibility-scout/b205-pilot.json",
)


def _copy_artifact(source_root: Path, destination_root: Path, relative_path: str) -> None:
    destination = destination_root / relative_path
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source_root / relative_path, destination)


def _run_copied_root_verify(copied_root: Path) -> subprocess.CompletedProcess[str]:
    environment = os.environ.copy()
    environment["PYTHONPATH"] = str(copied_root / "src")
    return subprocess.run(
        (
            sys.executable,
            "-B",
            "-m",
            "ns_persistence.experiments.equality_interval_prefix_feasibility_scout",
            "verify",
            "research/runs/b205-equality-interval-prefix-feasibility-scout/b205-pilot.json",
        ),
        cwd=copied_root,
        env=environment,
        check=False,
        capture_output=True,
        text=True,
    )


def test_prefix_contract_is_full_pde_and_tail_independent_except_a0() -> None:
    contract = b205.build_mathematical_contract()

    assert contract.rate_equation == (
        "sum_(p+q=k,mu_p+mu_q=sigma)_B_k(v_p,v_q)=(2nu/A0)*v_k*sum_(r:mu_k+2r=sigma)_(mu_k-r)*a_r"
    )
    assert contract.prefix_input_bound == (
        "sigma<=Sigma_and_mu_p+mu_q=sigma_imply_mu_p_mu_q<=Sigma-1"
    )
    assert contract.prefix_rhs_bound == (
        "nonzero_rhs_at_sigma<=Sigma_implies_mu_k<=Sigma-2_and_r<=Sigma/2"
    )
    assert contract.only_unresolved_tail_datum == "A0=A_prefix+A_tail_with_A_tail>0"
    assert contract.not_galerkin_closure is True


def test_b204_provenance_hashes_are_current() -> None:
    provenance = b205.build_b204_provenance()

    assert hashlib.sha256((ROOT / provenance.source_path).read_bytes()).hexdigest() == (
        provenance.source_sha256
    )
    assert hashlib.sha256((ROOT / provenance.proof_path).read_bytes()).hexdigest() == (
        provenance.proof_sha256
    )
    assert hashlib.sha256((ROOT / provenance.certificate_path).read_bytes()).hexdigest() == (
        provenance.certificate_sha256
    )


def test_exact_eager_package_execution_closure_is_current() -> None:
    closure = b205.build_execution_closure()
    observed = tuple(
        (dependency.path, dependency.sha256) for dependency in closure.eager_package_dependencies
    )

    assert closure.import_target == TARGET_SOURCE_PATH
    assert hashlib.sha256((ROOT / TARGET_SOURCE_PATH).read_bytes()).hexdigest() == (
        TARGET_SOURCE_SHA256
    )
    assert closure.target_source_sha256 == TARGET_SOURCE_SHA256
    assert observed == EXPECTED_EXECUTION_DEPENDENCIES
    for path, expected in EXPECTED_EXECUTION_DEPENDENCIES:
        assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == expected


def test_copied_root_verify_succeeds_and_dependency_tampering_fails(tmp_path: Path) -> None:
    copied_root = tmp_path / "copied-root"
    for path, _ in EXPECTED_EXECUTION_DEPENDENCIES:
        _copy_artifact(ROOT, copied_root, path)
    _copy_artifact(ROOT, copied_root, TARGET_SOURCE_PATH)
    for path in COPIED_ROOT_EVIDENCE_PATHS:
        _copy_artifact(ROOT, copied_root, path)

    success = _run_copied_root_verify(copied_root)
    assert success.returncode == 0, success.stderr

    target_source = copied_root / TARGET_SOURCE_PATH
    target_source_bytes = target_source.read_bytes()
    target_source.write_bytes(target_source_bytes + b"\n")
    target_mutation = _run_copied_root_verify(copied_root)
    assert target_mutation.returncode != 0
    assert "B205 execution closure drifted" in target_mutation.stderr
    target_source.write_bytes(target_source_bytes)

    mutated_path = copied_root / "src/ns_persistence/types.py"
    original_bytes = mutated_path.read_bytes()
    mutated_path.write_bytes(original_bytes + b"\n")
    mutated = _run_copied_root_verify(copied_root)
    assert mutated.returncode != 0
    assert "execution dependency hash drifted" in mutated.stderr

    mutated_path.write_bytes(original_bytes)
    (copied_root / "src/ns_persistence/triads.py").unlink()
    deleted = _run_copied_root_verify(copied_root)
    assert deleted.returncode != 0
    assert "ns_persistence.triads" in deleted.stderr


@pytest.mark.parametrize("cutoff", (5, 6))
def test_grouped_and_direct_prefix_residuals_agree(cutoff: int) -> None:
    config = b205.B205PilotConfig(
        cutoffs=(cutoff,),
        restarts=1,
        maximum_iterations=1,
        workers=1,
    )
    parameters = b205.initial_parameter_vector(config, cutoff, restart_index=0)
    observation = b205.evaluate_prefix_candidate(config, cutoff, parameters)

    assert observation.maximum_direct_recomputation_error < 5.0e-13
    assert observation.audit.maximum_divergence_error < 5.0e-14
    assert observation.audit.maximum_hermitian_error == 0.0
    assert observation.audit.zero_mode_error == 0.0
    assert observation.prefix_tail_mass > 0.0
    assert 0.0 < observation.prefix_mass_fraction < 1.0


def test_lowest_mode_gauge_and_tested_annulus_are_nontrivial() -> None:
    config = b205.B205PilotConfig(
        cutoffs=(5,),
        restarts=1,
        maximum_iterations=1,
        workers=1,
    )
    parameters = b205.initial_parameter_vector(config, 5, restart_index=0)
    observation = b205.evaluate_prefix_candidate(config, 5, parameters)

    assert observation.lowest_mode_gauge_real == 1.0
    assert observation.lowest_mode_gauge_imaginary == 0.0
    assert observation.tested_annular_shell == 2
    assert observation.tested_annular_shell_mass_fraction > 0.0
    assert observation.lowest_shell_mass_fraction > 0.0
    assert math.isfinite(observation.combined_normalized_residual)


def test_low_output_symmetrized_pair_identity_and_bound() -> None:
    config = b205.B205PilotConfig(
        cutoffs=(5,),
        restarts=1,
        maximum_iterations=1,
        workers=1,
    )
    parameters = b205.initial_parameter_vector(config, 5, restart_index=0)
    field, _, _, _, _ = b205._decode_parameters(5, parameters)
    output = (1, 0, 0)
    pairs = b205._rate_pairs(5)[(output, 5)]
    left_mode, right_mode = next(
        (left, right) for left, right in pairs if left != right and (right, left) in pairs
    )
    left = field[left_mode]
    right = field[right_mode]
    symmetrized = b205._projected_bilinear(output, left, right_mode, right) + (
        b205._projected_bilinear(output, right, left_mode, left)
    )
    wave = np.asarray(output, dtype=np.float64)
    raw = -1j * (np.dot(wave, left) * right + np.dot(wave, right) * left)
    expected = raw - wave * np.dot(wave, raw)

    assert np.max(np.abs(symmetrized - expected)) < 2.0e-15
    assert np.linalg.norm(symmetrized) <= (
        2.0 * np.linalg.norm(left) * np.linalg.norm(right) + 2.0e-15
    )


def test_inventory_counts_actual_input_shells_and_structurally_zero_rhs() -> None:
    cutoff = 8
    inventory = b205.build_prefix_inventory(cutoff)
    modes = set(b205._stored_modes(cutoff))
    shells = {b205._eigenvalue(mode) for mode in modes}
    structurally_zero = sum(
        1
        for mode, rate in b205._rate_pairs(cutoff)
        if mode not in modes
        or rate <= b205._eigenvalue(mode)
        or (rate - b205._eigenvalue(mode)) % 2 != 0
        or (rate - b205._eigenvalue(mode)) // 2 not in shells
        or b205._eigenvalue(mode) == (rate - b205._eigenvalue(mode)) // 2
    )

    assert inventory.maximum_pair_input_eigenvalue == 6
    assert inventory.maximum_pair_input_eigenvalue == max(shells)
    assert inventory.zero_right_side_rate_count == structurally_zero


def test_config_rejects_unsorted_or_noninformative_cutoffs() -> None:
    with pytest.raises(ValidationError, match="strictly increasing"):
        b205.B205PilotConfig(cutoffs=(6, 5))
    with pytest.raises(ValidationError, match="greater than or equal to 5"):
        b205.B205PilotConfig(cutoffs=(2,))
    with pytest.raises(ValidationError, match="bounded-search box"):
        b205.B205PilotConfig(coefficient_absolute_bound=4.0)


def test_small_deterministic_report_reconstructs_every_stored_candidate() -> None:
    config = b205.B205PilotConfig(
        cutoffs=(5,),
        restarts=2,
        maximum_iterations=2,
        workers=1,
    )
    report = b205.run_b205_prefix_feasibility(config)
    reparsed = b205.B205PilotReport.model_validate_json(report.model_dump_json())

    assert reparsed == report
    assert len(report.rows) == 1
    assert len(report.rows[0].restarts) == 2
    assert report.truth.numerical_reconnaissance_only is True
    assert report.truth.infinite_support_solution_certified is False
    assert report.truth.clay_problem_solved is False


def test_coordinated_metric_forgery_is_rejected() -> None:
    config = b205.B205PilotConfig(
        cutoffs=(5,),
        restarts=1,
        maximum_iterations=1,
        workers=1,
    )
    payload = b205.run_b205_prefix_feasibility(config).model_dump(mode="json")
    row = payload["rows"][0]
    restart = row["restarts"][0]
    restart["observation"]["combined_normalized_residual"] += 1.0
    restart["observation"]["coefficient_normalized_rms"] += 1.0
    row["best_observation"]["combined_normalized_residual"] += 1.0
    row["best_observation"]["coefficient_normalized_rms"] += 1.0

    with pytest.raises(ValidationError, match="stored candidate diagnostics drifted"):
        b205.B205PilotReport.model_validate_json(json.dumps(payload), strict=True)


def test_duplicate_restart_indexes_are_rejected() -> None:
    payload = json.loads(PILOT_PATH.read_text())
    for row in payload["rows"]:
        row["restarts"] = [
            copy.deepcopy(row["restarts"][0]) for _ in range(payload["config"]["restarts"])
        ]
        row["best_restart_index"] = row["restarts"][0]["restart_index"]
        row["best_observation"] = copy.deepcopy(row["restarts"][0]["observation"])
    payload["summary"]["best_residuals"] = [
        row["best_observation"]["combined_normalized_residual"] for row in payload["rows"]
    ]
    payload["summary"]["direct_recomputation_maximum"] = max(
        row["best_observation"]["maximum_direct_recomputation_error"] for row in payload["rows"]
    )

    with pytest.raises(ValidationError, match="restart indexes"):
        b205.B205PilotReport.model_validate_json(json.dumps(payload), strict=True)


@pytest.mark.parametrize(
    ("parameter_index", "replacement"),
    (
        (0, 4.0),
        (-3, 9.0),
        (-2, 5.0),
        (-1, 6.0),
    ),
)
def test_coordinated_parameter_box_forgery_is_rejected(
    parameter_index: int,
    replacement: float,
) -> None:
    payload = json.loads(PILOT_PATH.read_text())
    config = b205.B205PilotConfig.model_validate_json(
        json.dumps(payload["config"]),
        strict=True,
    )
    row = payload["rows"][0]
    restart = next(
        candidate
        for candidate in row["restarts"]
        if candidate["restart_index"] != row["best_restart_index"]
    )
    restart["parameters"][parameter_index] = replacement
    restart["observation"] = b205.evaluate_prefix_candidate(
        config,
        row["cutoff"],
        tuple(restart["parameters"]),
    ).model_dump(mode="json")

    with pytest.raises(ValidationError, match="parameter box"):
        b205.B205PilotReport.model_validate_json(json.dumps(payload), strict=True)


@pytest.mark.parametrize(
    ("field", "replacement"),
    (
        ("iterations_completed", 19),
        ("accepted_steps", 19),
    ),
)
def test_restart_accounting_forgery_is_rejected(field: str, replacement: int) -> None:
    payload = json.loads(PILOT_PATH.read_text())
    payload["rows"][0]["restarts"][0][field] = replacement

    with pytest.raises(ValidationError, match=r"restart (iteration|accepted-step)"):
        b205.B205PilotReport.model_validate_json(json.dumps(payload), strict=True)


def test_checked_in_pilot_is_strict_and_byte_replayable() -> None:
    payload = PILOT_PATH.read_text()
    assert hashlib.sha256(payload.encode()).hexdigest() == PILOT_SHA256
    report = b205.B205PilotReport.model_validate_json(payload, strict=True)
    fresh = b205.run_b205_prefix_feasibility(report.config)

    assert fresh.model_dump_json(indent=2) + "\n" == payload


@pytest.mark.parametrize(
    ("section", "field", "replacement", "message"),
    (
        ("contract", "not_galerkin_closure", False, "literal_error"),
        ("b204_provenance", "source_sha256", "0" * 64, "literal_error"),
        ("truth", "infinite_support_solution_certified", True, "literal_error"),
        ("summary", "result", "bounded_prefix_ladder_feasible", "summary drifted"),
    ),
)
def test_pilot_scope_and_provenance_mutations_fail(
    section: str,
    field: str,
    replacement: object,
    message: str,
) -> None:
    payload = json.loads(PILOT_PATH.read_text())
    payload[section][field] = replacement

    with pytest.raises(ValidationError, match=message):
        b205.B205PilotReport.model_validate_json(json.dumps(payload), strict=True)
