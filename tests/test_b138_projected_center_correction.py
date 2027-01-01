from __future__ import annotations

import hashlib
from fractions import Fraction
from pathlib import Path

import pytest
import test_b134_continuous_newton_recenter as b134
from pydantic import ValidationError

from ns_persistence.certification.projected_center_correction import (
    B138ProjectedCenterCorrectionCertificate,
    build_b138_projected_center_correction_certificate,
)

type SourceLock = tuple[str, str]

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
EXPECTED_B137_MATHEMATICAL_DIGEST = (
    "a3436eb30e1427885014a7509ce3b43dc8f6172249049426503c12c94bcce37c"
)
EXPECTED_MATHEMATICAL_DIGEST = "6a254207a17ee900fa198f25c7ac156634f9c9463be9f56881c175949d43754f"
EXPECTED_GRADE_COEFFICIENT_DIGEST = (
    "a1a80fb20d63dd8ec6347ebf08c5a7f8e45a934ba2e1f42872ffce3af8023806"
)
EXPECTED_GRADE_LEDGER_DIGEST = "4c56fb22e7b6a74cd6981f7a3abed4cd6a7dc991a78b8ebd9121c938a2d00c0e"
EXPECTED_EXTERIOR_PAIR_DIGEST = "2381a33feb9cef7c60a879b23c6a6d217b108f099b42b1cea34d3a8f80ae0d0b"
EXPECTED_EXTERIOR_SOURCE_DIGEST = "019c911845f9557ff41a71cb239b20711a87048bde8e5159be5c2341adbc3b20"
SOURCE_LOCKS: tuple[SourceLock, ...] = (
    (
        "proofs/b137-projected-center-finite-ancestry-tail.md",
        "f111030046c4ddb35d18198c6036a789a4600029460ec2026386db6abaffed7a",
    ),
    (
        "proofs/b137-projected-center-finite-ancestry-tail-review.md",
        "8ed94e3f9fa869e31583ea92d4cb9f188688b5a06a4084a7cfad260daac38662",
    ),
    (
        "src/ns_persistence/certification/projected_center_tail.py",
        "7f3c4078b09a65badacc18f89bb65ba6614bd284cb2393e42c7cb600e2340b50",
    ),
    (
        "tests/test_b137_projected_center_tree_tail.py",
        "8de00f370b6f8e35f5dbf6e78399e8dc0d10a38a26b8cc451f6307c9eb0d1404",
    ),
)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _fraction_digest(value: Fraction) -> str:
    return hashlib.sha256(f"{value.numerator}/{value.denominator}".encode()).hexdigest()


def test_grade_resolved_source_and_volterra_radius_close_strictly() -> None:
    certificate = build_b138_projected_center_correction_certificate(b134.reconstruct_launch())
    ledger = certificate.ledger

    assert ledger.b137_mathematical_digest == EXPECTED_B137_MATHEMATICAL_DIGEST
    assert tuple(bound.grade for bound in ledger.grade_bounds) == (-2, -1, 0, 1, 2)
    assert ledger.grade_bounds[0].upper == ledger.grade_bounds[4].upper
    assert ledger.grade_bounds[1].upper == ledger.grade_bounds[3].upper
    assert ledger.grade_coefficient_digest == EXPECTED_GRADE_COEFFICIENT_DIGEST
    assert ledger.grade_ledger_digest == EXPECTED_GRADE_LEDGER_DIGEST
    assert ledger.exterior_pair_digest == EXPECTED_EXTERIOR_PAIR_DIGEST
    assert ledger.exterior_source_digest == EXPECTED_EXTERIOR_SOURCE_DIGEST
    assert ledger.exterior_source_upper < ledger.exterior_source_strict_ceiling == 8
    assert tuple(pair.output_grade for pair in ledger.exterior_pairs) == (
        -4,
        -3,
        -3,
        3,
        3,
        4,
    )
    assert ledger.volterra_square_upper < ledger.volterra_square_strict_ceiling
    assert ledger.volterra_square_strict_ceiling == Fraction(23, 2)
    assert ledger.right_inverse_upper < Fraction(37, 500)
    assert ledger.radius == Fraction(2, 3)
    assert ledger.discriminant_lower > Fraction(4, 5)
    assert ledger.self_map_upper < ledger.radius
    assert ledger.contraction_upper < Fraction(1, 10)
    assert certificate.mathematical_digest == EXPECTED_MATHEMATICAL_DIGEST


def test_certificate_is_strict_frozen_and_reconstructs_after_json_roundtrip() -> None:
    certificate = build_b138_projected_center_correction_certificate(b134.reconstruct_launch())
    rebuilt = B138ProjectedCenterCorrectionCertificate.model_validate_json(
        certificate.model_dump_json(),
        strict=True,
    )

    assert rebuilt == certificate
    schema = B138ProjectedCenterCorrectionCertificate.model_json_schema()
    assert schema["additionalProperties"] is False
    assert schema["required"] == ["ledger", "mathematical_digest"]

    with pytest.raises(ValidationError) as extra_error:
        B138ProjectedCenterCorrectionCertificate.model_validate(
            {
                "ledger": certificate.ledger,
                "mathematical_digest": certificate.mathematical_digest,
                "unexpected": True,
            },
            strict=True,
        )
    assert extra_error.value.errors(include_input=False)[0]["type"] == "extra_forbidden"

    with pytest.raises(ValidationError, match="frozen"):
        certificate.ledger.radius = Fraction(1, 2)  # type: ignore[misc]


def test_named_grade_source_and_radius_forgeries_fail() -> None:
    certificate = build_b138_projected_center_correction_certificate(b134.reconstruct_launch())
    ledger = certificate.ledger
    bound = ledger.grade_bounds[0]
    forged_remainder = bound.common_remainder_upper / 2
    forged_upper = bound.resolved_upper + forged_remainder
    forged_bound = bound.model_copy(
        update={
            "common_remainder_upper": forged_remainder,
            "upper": forged_upper,
            "upper_digest": _fraction_digest(forged_upper),
        }
    )
    for forged in (
        ledger.model_copy(update={"grade_bounds": ledger.grade_bounds[1:]}),
        ledger.model_copy(update={"grade_bounds": (forged_bound, *ledger.grade_bounds[1:])}),
        ledger.model_copy(update={"exterior_pairs": ledger.exterior_pairs[:-1]}),
        ledger.model_copy(update={"exterior_source_upper": Fraction(7)}),
        ledger.model_copy(update={"right_inverse_upper": Fraction(1, 20)}),
        ledger.model_copy(update={"radius": Fraction(1, 2)}),
        ledger.model_copy(update={"contraction_upper": Fraction(1, 20)}),
    ):
        with pytest.raises(ValidationError):
            type(ledger).model_validate_json(forged.model_dump_json(), strict=True)


def test_b137_source_locks_are_current_and_no_temporary_dependency_exists() -> None:
    assert (
        tuple(
            (relative_path, _sha256(REPOSITORY_ROOT / relative_path))
            for relative_path, _ in SOURCE_LOCKS
        )
        == SOURCE_LOCKS
    )
    for relative_path in (
        "src/ns_persistence/certification/projected_center_correction.py",
        "tests/test_b138_projected_center_correction.py",
    ):
        source = (REPOSITORY_ROOT / relative_path).read_text(encoding="utf-8")
        assert ("/" + "tmp/") not in source
