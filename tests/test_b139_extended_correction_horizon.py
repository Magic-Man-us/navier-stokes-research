from __future__ import annotations

import hashlib
from fractions import Fraction
from pathlib import Path

import pytest
import test_b134_continuous_newton_recenter as b134
from pydantic import ValidationError

from ns_persistence.certification.extended_correction_horizon import (
    B139ExtendedCorrectionHorizonCertificate,
    build_b139_extended_correction_horizon_certificate,
)

type SourceLock = tuple[str, str]

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
EXPECTED_B138_MATHEMATICAL_DIGEST = (
    "6a254207a17ee900fa198f25c7ac156634f9c9463be9f56881c175949d43754f"
)
EXPECTED_MATHEMATICAL_DIGEST = "d10afb67849d4bf99a225dc83f7baccdd441fefafd1d18eb6fd135813d46d4f3"
EXPECTED_DIGESTS = (
    "6995e87bd77230a77d5ff53c830926af41f70f37ac9ac066d2d3ab250ccc37da",
    "097502374ab13070f80f1a328954cc0e3ea2432d0b0b76f1fa935240e270527c",
    "0c581cb7fbea1411f02dab56c79438e3d28619f44092ab7cb24f5c65a47935be",
    "c2aeb54c385eb4678ba363d9a5fbaa6c13c010ccc18ec4c0070fbc016ebbaf1c",
    "8e616adb13a49a0e4f21de25475722fdbb82d71354205c0594d3e7806f0bf1de",
    "8295f42bfe80c22b71cc728b8538bad69b9a4b16120f5a74476eb7eea47afcc4",
    "c9b7ad3ef4761e722d4a4348f93f532ad3b7f0d196569fdf625dbab8c791eb3a",
)
SOURCE_LOCKS: tuple[SourceLock, ...] = (
    (
        "proofs/b138-projected-center-correction-radius.md",
        "5025a351e6995636e0e5c30183e9220b5ae8dde96777be28a722d27b658ce738",
    ),
    (
        "proofs/b138-projected-center-correction-radius-review.md",
        "a9eb42804a3aeb77252ffe285b0e63e1719ae3f1ae4ce6297d849dc84d6df7d2",
    ),
    (
        "src/ns_persistence/certification/projected_center_correction.py",
        "0c9dac6365ab2974c9e65464cbc640f3cb0663ebcc2bb05e524e2f4c4aa3f9a3",
    ),
    (
        "tests/test_b138_projected_center_correction.py",
        "8633a14e2faeff615e9e13945b8aa7fb42524d77e07919478f532e791f67c3bf",
    ),
)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_rescaled_radius_strictly_extends_the_b92_b93_horizon() -> None:
    certificate = build_b139_extended_correction_horizon_certificate(b134.reconstruct_launch())
    ledger = certificate.ledger

    assert ledger.b138_mathematical_digest == EXPECTED_B138_MATHEMATICAL_DIGEST
    assert ledger.scale == Fraction(27, 25)
    assert ledger.horizon == Fraction(27, 25 * 10**12)
    assert ledger.previous_horizon == Fraction(2_003, 1_920_000_000_000_000)
    assert ledger.horizon_margin == Fraction(353, 9_600_000_000_000_000)
    assert ledger.horizon_margin > 0
    assert ledger.tree_ratio_upper < 1
    assert (
        ledger.unresolved_tail_digest,
        ledger.coefficient_digest,
        ledger.center_digest,
        ledger.grade_coefficient_digest,
        ledger.grade_ledger_digest,
        ledger.exterior_pair_digest,
        ledger.exterior_source_digest,
    ) == EXPECTED_DIGESTS
    assert ledger.center_upper < ledger.center_strict_ceiling == 2_230_000
    assert ledger.exterior_source_upper < ledger.exterior_source_strict_ceiling == Fraction(15, 2)
    assert ledger.volterra_square_upper < ledger.volterra_square_strict_ceiling
    assert ledger.volterra_square_strict_ceiling == Fraction(25, 2)
    assert ledger.right_inverse_upper < Fraction(61, 500)
    assert ledger.radius == Fraction(5, 4)
    assert ledger.discriminant_lower > Fraction(2, 5)
    assert ledger.self_map_upper < ledger.radius
    assert ledger.contraction_upper < 1
    assert certificate.mathematical_digest == EXPECTED_MATHEMATICAL_DIGEST


def test_extended_certificate_is_strict_frozen_and_json_roundtrippable() -> None:
    certificate = build_b139_extended_correction_horizon_certificate(b134.reconstruct_launch())
    rebuilt = B139ExtendedCorrectionHorizonCertificate.model_validate_json(
        certificate.model_dump_json(),
        strict=True,
    )

    assert rebuilt == certificate
    schema = B139ExtendedCorrectionHorizonCertificate.model_json_schema()
    assert schema["additionalProperties"] is False
    assert schema["required"] == ["ledger", "mathematical_digest"]

    with pytest.raises(ValidationError) as extra_error:
        B139ExtendedCorrectionHorizonCertificate.model_validate(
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


def test_named_time_source_and_radius_forgeries_fail() -> None:
    certificate = build_b139_extended_correction_horizon_certificate(b134.reconstruct_launch())
    ledger = certificate.ledger
    for forged in (
        ledger.model_copy(update={"scale": Fraction(1)}),
        ledger.model_copy(update={"unresolved_tail_upper": Fraction(1, 1_000)}),
        ledger.model_copy(update={"grade_bounds": ledger.grade_bounds[1:]}),
        ledger.model_copy(update={"exterior_pairs": ledger.exterior_pairs[:-1]}),
        ledger.model_copy(update={"exterior_source_strict_ceiling": Fraction(8)}),
        ledger.model_copy(update={"right_inverse_upper": Fraction(1, 10)}),
        ledger.model_copy(update={"radius": Fraction(1)}),
    ):
        with pytest.raises(ValidationError):
            type(ledger).model_validate_json(forged.model_dump_json(), strict=True)


def test_b138_source_locks_are_current_and_no_temporary_dependency_exists() -> None:
    assert (
        tuple(
            (relative_path, _sha256(REPOSITORY_ROOT / relative_path))
            for relative_path, _ in SOURCE_LOCKS
        )
        == SOURCE_LOCKS
    )
    for relative_path in (
        "src/ns_persistence/certification/extended_correction_horizon.py",
        "tests/test_b139_extended_correction_horizon.py",
    ):
        source = (REPOSITORY_ROOT / relative_path).read_text(encoding="utf-8")
        assert ("/" + "tmp/") not in source
