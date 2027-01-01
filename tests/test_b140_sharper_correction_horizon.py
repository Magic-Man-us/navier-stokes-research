from __future__ import annotations

import hashlib
from fractions import Fraction
from pathlib import Path

import pytest
import test_b134_continuous_newton_recenter as b134
from pydantic import ValidationError

from ns_persistence.certification.sharper_correction_horizon import (
    B140SharperCorrectionHorizonCertificate,
    build_b140_sharper_correction_horizon_certificate,
)

type SourceLock = tuple[str, str]

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
EXPECTED_B139_MATHEMATICAL_DIGEST = (
    "d10afb67849d4bf99a225dc83f7baccdd441fefafd1d18eb6fd135813d46d4f3"
)
EXPECTED_MATHEMATICAL_DIGEST = "f661203de99031fd0eb8faff1055d8731f6e14832b288fc863a21c09c63567ed"
EXPECTED_DIGESTS = (
    "04999e416e0bfec3531d3b4cb7bee092bf1a1dc92bf4e18bb57714e95c1fb2a6",
    "b70cde0bf503f3b99a5a176423a31bcf0bfa36868744e3de50fc75f1e0906b72",
    "15168de7acceb3395ff2443038472e547a93b802908d032af1a6faa97ee00c0d",
    "df710aa4ff5859155c958fe9ad3f2d08bb437b7c0b5794451fdce6fee24eddd2",
    "9bc23d4fc9ae577b71659d1adb3dab21ab6c5092408b61cb9d7f2062bafa8c38",
    "255d612b29eeefb14d5398bc4e6e7bb865b89022ff0b276a4cd9ebff39fcf995",
    "6eb5a186b63ef7447aab8fbf88a97ccbb2d121e345fa0a52ae508fdf124fa21c",
)
SOURCE_LOCKS: tuple[SourceLock, ...] = (
    (
        "proofs/b139-extended-correction-horizon.md",
        "4970de279dbd2f9df8c4ffe16d89a9ecfff7bd13f677df1e938884e4af1f9c47",
    ),
    (
        "proofs/b139-extended-correction-horizon-review.md",
        "de49a99f758274b3e1af5db234ea80121cd48df8c5b35967860eea755f6aaf62",
    ),
    (
        "src/ns_persistence/certification/extended_correction_horizon.py",
        "d8dfd3705c2cbff09d8ca720d2d7c1a862508350e618655e2263ad206251112f",
    ),
    (
        "tests/test_b139_extended_correction_horizon.py",
        "8139cdfb69d3bdfcfae39352b95d528afcde0218043c1108049f069f443a2571",
    ),
)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_sharper_radius_strictly_extends_b139_and_b92_b93() -> None:
    certificate = build_b140_sharper_correction_horizon_certificate(b134.reconstruct_launch())
    ledger = certificate.ledger

    assert ledger.b139_mathematical_digest == EXPECTED_B139_MATHEMATICAL_DIGEST
    assert ledger.scale == Fraction(11, 10)
    assert ledger.horizon == Fraction(11, 10**13)
    assert ledger.previous_horizon == Fraction(27, 25 * 10**12)
    assert ledger.horizon_margin == Fraction(1, 50_000_000_000_000)
    assert ledger.b92_b93_horizon_margin == Fraction(109, 1_920_000_000_000_000)
    assert ledger.tree_ratio_upper < ledger.tree_ratio_strict_ceiling == Fraction(23, 50)
    assert ledger.unresolved_tail_upper < Fraction(61, 10_000)
    assert (
        ledger.unresolved_tail_digest,
        ledger.coefficient_digest,
        ledger.center_digest,
        ledger.grade_coefficient_digest,
        ledger.grade_ledger_digest,
        ledger.exterior_pair_digest,
        ledger.exterior_source_digest,
    ) == EXPECTED_DIGESTS
    assert ledger.center_upper < ledger.center_strict_ceiling == 2_231_500
    assert tuple(bound.strict_ceiling for bound in ledger.grade_bounds) == (
        Fraction(3, 4),
        Fraction(13, 6),
        Fraction(2_231_204),
        Fraction(13, 6),
        Fraction(3, 4),
    )
    assert ledger.grade_source_upper == Fraction(61, 8)
    assert ledger.exterior_source_upper < ledger.grade_source_upper
    assert ledger.grade_source_upper < ledger.exterior_source_strict_ceiling == 8
    assert ledger.volterra_square_upper < ledger.volterra_square_strict_ceiling == Fraction(203, 16)
    assert ledger.fractional_exponent == Fraction(11, 16)
    assert ledger.fractional_exponential_upper == Fraction(2_361, 1_184)
    assert ledger.fractional_exponential_upper < 2
    assert ledger.right_inverse_upper < ledger.right_inverse_strict_ceiling == Fraction(117, 800)
    assert ledger.radius == Fraction(3, 2)
    assert ledger.discriminant_lower > 0
    assert ledger.self_map_upper < ledger.radius
    assert ledger.contraction_upper < 1
    assert certificate.mathematical_digest == EXPECTED_MATHEMATICAL_DIGEST


def test_sharper_certificate_is_strict_frozen_and_json_roundtrippable() -> None:
    certificate = build_b140_sharper_correction_horizon_certificate(b134.reconstruct_launch())
    rebuilt = B140SharperCorrectionHorizonCertificate.model_validate_json(
        certificate.model_dump_json(),
        strict=True,
    )

    assert rebuilt == certificate
    schema = B140SharperCorrectionHorizonCertificate.model_json_schema()
    assert schema["additionalProperties"] is False
    assert schema["required"] == ["ledger", "mathematical_digest"]

    with pytest.raises(ValidationError) as extra_error:
        B140SharperCorrectionHorizonCertificate.model_validate(
            {
                "ledger": certificate.ledger,
                "mathematical_digest": certificate.mathematical_digest,
                "unexpected": True,
            },
            strict=True,
        )
    assert extra_error.value.errors(include_input=False)[0]["type"] == "extra_forbidden"

    with pytest.raises(ValidationError, match="frozen"):
        certificate.ledger.scale = Fraction(1)  # type: ignore[misc]


def test_named_tree_exponential_and_radius_forgeries_fail() -> None:
    certificate = build_b140_sharper_correction_horizon_certificate(b134.reconstruct_launch())
    ledger = certificate.ledger
    for forged in (
        ledger.model_copy(update={"scale": Fraction(1)}),
        ledger.model_copy(update={"previous_horizon": Fraction(1, 10**12)}),
        ledger.model_copy(update={"unresolved_tail_upper": Fraction(1, 1_000)}),
        ledger.model_copy(update={"grade_bounds": ledger.grade_bounds[1:]}),
        ledger.model_copy(update={"exterior_pairs": ledger.exterior_pairs[:-1]}),
        ledger.model_copy(update={"exterior_source_strict_ceiling": Fraction(9)}),
        ledger.model_copy(update={"fractional_exponential_upper": Fraction(2)}),
        ledger.model_copy(update={"right_inverse_upper": Fraction(1, 10)}),
        ledger.model_copy(update={"radius": Fraction(1)}),
    ):
        with pytest.raises(ValidationError):
            type(ledger).model_validate_json(forged.model_dump_json(), strict=True)


def test_b139_source_locks_are_current_and_no_temporary_dependency_exists() -> None:
    assert (
        tuple(
            (relative_path, _sha256(REPOSITORY_ROOT / relative_path))
            for relative_path, _ in SOURCE_LOCKS
        )
        == SOURCE_LOCKS
    )
    for relative_path in (
        "src/ns_persistence/certification/sharper_correction_horizon.py",
        "tests/test_b140_sharper_correction_horizon.py",
    ):
        source = (REPOSITORY_ROOT / relative_path).read_text(encoding="utf-8")
        assert ("/" + "tmp/") not in source
