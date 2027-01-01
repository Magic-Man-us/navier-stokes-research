from __future__ import annotations

import hashlib
from fractions import Fraction
from pathlib import Path

import pytest
import test_b134_continuous_newton_recenter as b134
from pydantic import ValidationError

from ns_persistence.certification.restart_basin_boundary import (
    B142RestartBasinBoundaryCertificate,
    build_b142_restart_basin_boundary_certificate,
)

type SourceLock = tuple[str, str]

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
EXPECTED_B141_MATHEMATICAL_DIGEST = (
    "d4f98925278e8559764a4cc59b7032894dc3c51aa3485f52c635a323ff9979b0"
)
EXPECTED_NO_ENTRY_DIGEST = "eff6027e158a0b72dcab71a611c6ed43e4db8515dcd04552c4afef0b039f4b3f"
EXPECTED_MATHEMATICAL_DIGEST = "4866daf664d79976132b3fa0faae0318fab836711a5ed9cdfdd26d295ad90a01"
SOURCE_LOCKS: tuple[SourceLock, ...] = (
    (
        "proofs/b141-endpoint-restart.md",
        "937c46d1e142e40dff37fe42ee61ea86e6f72c9b2fb088335aa9a6a75a216f46",
    ),
    (
        "proofs/b141-endpoint-restart-review.md",
        "05c94f03690a2df5814b2c51d32f324e49c4d22c4369cd11cb87527fb92f04d2",
    ),
    (
        "src/ns_persistence/certification/endpoint_restart.py",
        "10d2c52e3276713f30daceed0848bf38cb66f56c24758b6e5c6fe47dedd8cd13",
    ),
    (
        "tests/test_b141_endpoint_restart.py",
        "9c0c111781915aa5929641b5aa21217a306af922923cce9bace717ad9f807420",
    ),
    (
        "proofs/b95-lattice-shear-wiener-basin.md",
        "29f3699eeb3b5ed89a5e3bdf3836c1b9e6fa7ef4c6f74356139728cbf270f66e",
    ),
    (
        "tests/test_b95_lattice_shear_wiener_basin.py",
        "7f62fca360d6db6dfe4e2f9431525723378584d72330afda350c0c8cfcdebb04",
    ),
)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_selected_mode_excludes_b95_entry_at_b140_and_b141() -> None:
    certificate = build_b142_restart_basin_boundary_certificate(b134.reconstruct_launch())
    ledger = certificate.ledger

    assert ledger.b141_mathematical_digest == EXPECTED_B141_MATHEMATICAL_DIGEST
    assert ledger.selected_mode == (6_591, 2_197, 0)
    assert ledger.selected_frequency_square == 48_268_090
    assert ledger.selected_coefficient_square > 423_800**2
    assert ledger.selected_coefficient_magnitude_strict_lower == 423_800
    assert ledger.b140_heat_exponent_upper == Fraction(53_094_899, 10**12)
    assert ledger.b140_higher_tree_upper == 88_646
    assert ledger.b140_selected_mode_lower == Fraction(55_739_687_232_997_627, 165_000_000_000)
    assert ledger.b140_selected_mode_lower > 337_000
    assert ledger.restart_heat_exponent_upper == Fraction(142_805, 235_720_765_728)
    assert ledger.restart_nonlinear_increment_upper == Fraction(130_275, 88)
    assert ledger.b141_selected_mode_lower == Fraction(
        13_081_415_315_929_362_377_020_803_721,
        38_893_926_345_120_000_000_000,
    )
    assert ledger.b141_selected_mode_lower > 335_000
    assert ledger.b95_necessary_r_strict_ceiling == 23
    assert ledger.no_entry_digest == EXPECTED_NO_ENTRY_DIGEST


def test_every_adaptive_scalar_self_map_has_finite_total_time_cap() -> None:
    ledger = build_b142_restart_basin_boundary_certificate(b134.reconstruct_launch()).ledger

    assert ledger.adaptive_ratio_derivative_coefficients == (2, 8, 8, 2)
    assert ledger.adaptive_ratio_strict_ceiling == Fraction(4, 3)
    assert ledger.exponential_strict_ceiling == Fraction(87, 32)
    assert ledger.telescoping_multiplier_strict_ceiling == Fraction(87, 768)
    assert ledger.adaptive_initial_norm_cap == 2_231_502
    assert ledger.adaptive_total_time_upper == Fraction(29, 1_274_777_901_057_024)
    assert ledger.adaptive_horizon_supremum_upper == Fraction(
        13_977_106_359_011,
        12_449_002_940_010_000_000_000_000,
    )
    assert ledger.adaptive_total_time_upper > ledger.b141.ledger.restart_duration
    assert ledger.adaptive_horizon_supremum_upper < Fraction(2, 10**12)


def test_every_variable_ball_scalar_self_map_has_finite_total_time_cap() -> None:
    ledger = build_b142_restart_basin_boundary_certificate(b134.reconstruct_launch()).ledger

    assert ledger.variable_ball_e_coefficient_strict_ceiling == Fraction(1, 16)
    assert ledger.variable_ball_telescoping_multiplier_strict_ceiling == Fraction(87, 512)
    assert ledger.variable_ball_total_time_upper == Fraction(29, 849_851_934_038_016)
    assert ledger.variable_ball_horizon_supremum_upper == Fraction(
        4_706_235_973_837,
        4_149_667_646_670_000_000_000_000,
    )
    assert ledger.variable_ball_total_time_upper > ledger.adaptive_total_time_upper
    assert ledger.variable_ball_horizon_supremum_upper < Fraction(2, 10**12)


def test_boundary_certificate_is_strict_frozen_and_rejects_forgery() -> None:
    certificate = build_b142_restart_basin_boundary_certificate(b134.reconstruct_launch())
    rebuilt = B142RestartBasinBoundaryCertificate.model_validate_json(
        certificate.model_dump_json(),
        strict=True,
    )

    assert rebuilt == certificate
    assert certificate.mathematical_digest == EXPECTED_MATHEMATICAL_DIGEST
    schema = B142RestartBasinBoundaryCertificate.model_json_schema()
    assert schema["additionalProperties"] is False
    assert schema["required"] == ["ledger", "mathematical_digest"]

    with pytest.raises(ValidationError, match="frozen"):
        certificate.ledger.selected_frequency_square = 1  # type: ignore[misc]

    ledger = certificate.ledger
    for forged in (
        ledger.model_copy(update={"selected_mode": (6_591, 2_197, 1)}),
        ledger.model_copy(update={"b140_heat_exponent_upper": Fraction(1, 100)}),
        ledger.model_copy(update={"b140_higher_tree_upper": 88_645}),
        ledger.model_copy(update={"b140_correction_upper": Fraction(1)}),
        ledger.model_copy(update={"restart_duration": Fraction(1, 10**12)}),
        ledger.model_copy(update={"restart_frequency_strict_upper": 6_947}),
        ledger.model_copy(update={"restart_nonlinear_increment_upper": Fraction(1)}),
        ledger.model_copy(update={"b95_necessary_r_strict_ceiling": 24}),
        ledger.model_copy(update={"adaptive_ratio_strict_ceiling": Fraction(3, 2)}),
        ledger.model_copy(update={"adaptive_total_time_upper": Fraction(1)}),
        ledger.model_copy(update={"variable_ball_e_coefficient_strict_ceiling": Fraction(1, 15)}),
        ledger.model_copy(update={"variable_ball_total_time_upper": Fraction(1)}),
    ):
        with pytest.raises(ValidationError):
            type(ledger).model_validate_json(forged.model_dump_json(), strict=True)


def test_b141_and_b95_source_locks_are_current_and_no_temporary_dependency_exists() -> None:
    assert (
        tuple(
            (relative_path, _sha256(REPOSITORY_ROOT / relative_path))
            for relative_path, _ in SOURCE_LOCKS
        )
        == SOURCE_LOCKS
    )
    for relative_path in (
        "src/ns_persistence/certification/restart_basin_boundary.py",
        "tests/test_b142_restart_basin_boundary.py",
    ):
        source = (REPOSITORY_ROOT / relative_path).read_text(encoding="utf-8")
        assert ("/" + "tmp/") not in source
