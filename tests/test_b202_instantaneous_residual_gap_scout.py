from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np
import pytest
from pydantic import TypeAdapter, ValidationError

from ns_persistence.experiments import instantaneous_residual_gap_scout as b202

type JsonObject = dict[str, object]

JSON_OBJECT_ADAPTER: TypeAdapter[JsonObject] = TypeAdapter(JsonObject)
ROOT = Path(__file__).resolve().parents[1]
PILOT = ROOT / "research/runs/b202-instantaneous-residual-gap-scout/b202-pilot.json"
PILOT_SHA256 = "c03f3e58f4664bb61cb6569edc418d88b1637e8c25da0fb81b4c9b06cd297326"


def _short_config(workers: int) -> b202.B202PilotConfig:
    return b202.B202PilotConfig(
        candidates=16,
        local_starts=2,
        local_steps=4,
        workers=workers,
    )


def _payload() -> JsonObject:
    return JSON_OBJECT_ADAPTER.validate_json(PILOT.read_text())


def _best_candidate(payload: JsonObject) -> JsonObject:
    search = payload["search"]
    assert isinstance(search, dict)
    candidate = search["best_candidate"]
    assert isinstance(candidate, dict)
    return candidate


def _copied_root(tmp_path: Path) -> Path:
    standalone = tmp_path / "standalone"
    shutil.copytree(ROOT, standalone, ignore=shutil.ignore_patterns(".venv", "__pycache__"))
    return standalone


def _fresh_b202_replay(root: Path) -> subprocess.CompletedProcess[str]:
    environment = dict(os.environ)
    environment["PYTHONPATH"] = str(root / "src")
    return subprocess.run(
        (
            sys.executable,
            "-B",
            "-c",
            "from pathlib import Path\n"
            "from ns_persistence.experiments.instantaneous_residual_gap_scout import (\n"
            "    B202PilotConfig,\n"
            "    run_b202_pilot,\n"
            ")\n"
            "run_b202_pilot(\n"
            "    Path('.'),\n"
            "    B202PilotConfig(candidates=8, local_starts=1, local_steps=1, workers=1),\n"
            ")\n",
        ),
        capture_output=True,
        check=False,
        cwd=root,
        env=environment,
        text=True,
    )


def test_exact_cauchy_geometry_and_episode_optimization_are_independent() -> None:
    w = (Fraction(1), Fraction(2))
    n = (Fraction(3), Fraction(-1))
    pairing = sum(left * right for left, right in zip(w, n, strict=True))
    w_norm = sum(value * value for value in w)
    n_norm = sum(value * value for value in n)
    rho = pairing**2 / (w_norm * n_norm)
    minimizer = pairing / w_norm
    residual = sum((right - minimizer * left) ** 2 for left, right in zip(w, n, strict=True))

    assert rho == Fraction(1, 50)
    assert residual / n_norm == 1 - rho

    ell = Fraction(2)
    kappa = Fraction(1, 2)
    optimizing_y = ell / 2
    toll = (ell + 2 * optimizing_y) ** 2 / (4 * kappa * optimizing_y)
    assert toll == 2 * ell / kappa == 8

    kinetic_energy = Fraction(2)
    enstrophy = Fraction(6)
    dissipation = Fraction(38)
    assert dissipation - 2 * enstrophy**2 / kinetic_energy == 2

    radii = (Fraction(1), Fraction(2))
    weights = (Fraction(1), Fraction(1))
    ordinary_mean_r2 = sum(
        weight * radius**2 for weight, radius in zip(weights, radii, strict=True)
    ) / sum(weights)
    helicity_weighted_mean_r2 = sum(
        weight * radius**3 for weight, radius in zip(weights, radii, strict=True)
    ) / sum(weight * radius for weight, radius in zip(weights, radii, strict=True))
    assert helicity_weighted_mean_r2 > ordinary_mean_r2


def test_default_pilot_records_bounded_numerical_no_go_and_b201_tuning() -> None:
    report = b202.B202PilotReport.model_validate_json(PILOT.read_text(), strict=True)
    best = report.search.best_candidate

    assert report.search.result == "bounded_search_no_near_saturator"
    assert report.search.best_rho_objective == 0.44710800655332616
    assert best.primary.nonlinear_eigen_alignment == 0.4474059567490321
    assert best.b201_tuned_ray.amplitude_over_viscosity == 102.24458419813416
    assert best.b201_tuned_ray.log_x_rate_over_viscosity == 0.10707721374100831
    assert best.b201_tuned_ray.square_residual_over_log_rate == 2.473192093824564
    assert best.audit.support_rank == 3
    assert best.audit.strict_mask_error == 0.0
    assert best.maximum_relative_recomputation_error == 0.0
    assert tuple(row.role for row in report.dependencies) == (
        "b192_source",
        "b192_pilot",
        "b196_source",
        "b196_pilot",
        "b185_source",
        "spectral_source",
    )
    assert report.truth.exact_positive_nondegenerate_eigenstate_certified is False
    assert report.truth.positive_episode_residual_gap_refuted is False


def test_pinned_b192_and_b196_rho_values_are_locked() -> None:
    report = b202.B202PilotReport.model_validate_json(PILOT.read_text(), strict=True)
    observed = {row.label: row.primary.rho for row in report.pinned_observations}

    assert observed == {
        "b192_lambda1.5_N48": 0.010584793205429472,
        "b192_lambda2_N48": 0.010801456614997736,
        "b196_fine_t0": 0.010584793205429472,
        "b196_fine_T": 0.1866561849214257,
    }


def test_fixed_shape_rho_is_amplitude_invariant_and_orientation_independent() -> None:
    config = _short_config(workers=1)
    operators = b202._operators(config.grid_size, config)
    parameters = b202._random_parameters(config.seed + 71, 71)
    field = b202._field(operators, parameters)
    diagnostics = []
    for amplitude in (0.5, 1.0, 2.0, -1.0):
        scaled = amplitude * field
        diagnostics.append(b202._diagnostics(operators, scaled, operators.nonlinear_hat(scaled)))

    assert [row.rho for row in diagnostics] == pytest.approx(
        [diagnostics[1].rho] * 4,
        rel=2.0e-13,
        abs=2.0e-15,
    )
    assert diagnostics[3].centered_transfer == pytest.approx(
        -diagnostics[1].centered_transfer,
        rel=2.0e-13,
        abs=2.0e-15,
    )


def test_serial_and_threaded_search_are_deterministic() -> None:
    serial = b202._search(_short_config(workers=1)).model_dump()
    threaded = b202._search(_short_config(workers=2)).model_dump()
    threaded["workers"] = 1

    assert serial == threaded


def test_default_normalization_and_full_quadratic_support_are_enforced() -> None:
    with pytest.raises(ValueError, match="unit-viscosity"):
        b202.B202PilotConfig(viscosity=0.5)
    with pytest.raises(ValueError, match="side-2pi"):
        b202.B202PilotConfig(side_length=6.0)
    config = b202.B202PilotConfig()
    assert 6 * config.active_bandwidth < config.grid_size


@pytest.mark.parametrize(
    ("mutation", "message"),
    [
        ("dependency", "dependency digests drifted"),
        ("rho", "residual ratio drifted"),
        ("tuning", "B201-tuned ray diagnostics drifted"),
        ("objective", "rho objective drifted"),
        ("truth", "Input should be False"),
    ],
)
def test_checked_in_report_rejects_hostile_mutations(mutation: str, message: str) -> None:
    payload = _payload()
    candidate = _best_candidate(payload)
    search = payload["search"]
    assert isinstance(search, dict)
    if mutation == "dependency":
        dependencies = payload["dependencies"]
        assert isinstance(dependencies, list)
        first = dependencies[0]
        assert isinstance(first, dict)
        first["sha256"] = "0" * 64
    elif mutation == "rho":
        primary = candidate["primary"]
        assert isinstance(primary, dict)
        primary["rho"] = 0.5
    elif mutation == "tuning":
        tuning = candidate["b201_tuned_ray"]
        assert isinstance(tuning, dict)
        tuning["square_residual_over_log_rate"] = 0.0
    elif mutation == "objective":
        search["best_rho_objective"] = 0.5
    else:
        assert mutation == "truth"
        truth = payload["truth"]
        assert isinstance(truth, dict)
        truth["positive_episode_residual_gap_refuted"] = True

    with pytest.raises(ValidationError, match=message):
        b202.B202PilotReport.model_validate_json(
            JSON_OBJECT_ADAPTER.dump_json(payload), strict=True
        )


def test_checked_in_pilot_hash_and_fresh_byte_replay() -> None:
    assert hashlib.sha256(PILOT.read_bytes()).hexdigest() == PILOT_SHA256
    checked_in = b202.B202PilotReport.model_validate_json(PILOT.read_text(), strict=True)
    replay = b202.run_b202_pilot(ROOT, checked_in.config)

    assert replay.model_dump_json(indent=2) + "\n" == PILOT.read_text()
    assert json.loads(PILOT.read_text())["truth"]["numerical_reconnaissance_only_for_uniform_gap"]


@pytest.mark.parametrize(
    ("mutation", "message"),
    [
        ("missing", "B202 dependency missing: b185_source"),
        ("mutated", "B202 dependency digest mismatch: b185_source"),
    ],
)
def test_b185_dependency_closure_fails_before_replay(
    tmp_path: Path, mutation: str, message: str
) -> None:
    standalone = _copied_root(tmp_path)
    dependency = (
        standalone / "src/ns_persistence/experiments/genuine_3d_accumulated_action_search.py"
    )
    if mutation == "missing":
        dependency.unlink()
    else:
        assert mutation == "mutated"
        dependency.write_bytes(dependency.read_bytes() + b"\n")

    result = _fresh_b202_replay(standalone)

    assert result.returncode != 0
    assert result.stdout == ""
    assert message in result.stderr


def test_b201_tuned_ratio_formula_tends_to_zero_only_as_rho_tends_to_one() -> None:
    rho_values = np.asarray((0.5, 0.9, 0.99, 0.999), dtype=np.float64)
    ratios = 2.0 * (1.0 - rho_values) / rho_values

    assert np.all(np.diff(ratios) < 0.0)
    assert ratios[-1] == pytest.approx(2.0 / 999.0)
