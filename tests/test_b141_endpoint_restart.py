from __future__ import annotations

import hashlib
from fractions import Fraction
from pathlib import Path

import pytest
import test_b134_continuous_newton_recenter as b134
from pydantic import ValidationError

from ns_persistence.certification.endpoint_restart import (
    B141EndpointRestartCertificate,
    build_b141_endpoint_restart_certificate,
)

type SourceLock = tuple[str, str]

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
EXPECTED_B140_MATHEMATICAL_DIGEST = (
    "f661203de99031fd0eb8faff1055d8731f6e14832b288fc863a21c09c63567ed"
)
EXPECTED_RESTART_DIGEST = "39cc8fd8eccde9109d2f455e7ff0e2f127a465ea078b91e1400cefcfcb532c24"
EXPECTED_MATHEMATICAL_DIGEST = "d4f98925278e8559764a4cc59b7032894dc3c51aa3485f52c635a323ff9979b0"
SOURCE_LOCKS: tuple[SourceLock, ...] = (
    (
        "proofs/b140-sharper-correction-horizon.md",
        "33bb3ffa7024dc3a989446c2a6a69ea8307469115dd76d49c7c341ca7a89a74d",
    ),
    (
        "proofs/b140-sharper-correction-horizon-review.md",
        "fc2c644907d79342b0cefe4438b6039dde09666e287610b1ad466da0841a5d01",
    ),
    (
        "src/ns_persistence/certification/sharper_correction_horizon.py",
        "a317e4300a892ef4ed4aef937835ce99198a277c0d1bd0a0fe1b4e8db8f9f35b",
    ),
    (
        "tests/test_b140_sharper_correction_horizon.py",
        "3365f4f21e982a42a3158eba508beeb47d9f54805f678909ce004c451fcf74d7",
    ),
)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_restart_adds_an_exact_positive_step_after_b140() -> None:
    certificate = build_b141_endpoint_restart_certificate(b134.reconstruct_launch())
    ledger = certificate.ledger

    assert ledger.b140_mathematical_digest == EXPECTED_B140_MATHEMATICAL_DIGEST
    assert ledger.prior_horizon == Fraction(11, 10**13)
    assert ledger.endpoint_norm_upper == ledger.b140.ledger.center_upper + ledger.b140.ledger.radius
    assert ledger.endpoint_norm_upper < ledger.endpoint_norm_strict_ceiling == 2_231_502
    assert ledger.restart_duration == Fraction(1, 79_673_618_816_064)
    assert ledger.extended_horizon == Fraction(
        13_850_153_234_011,
        12_449_002_940_010_000_000_000_000,
    )
    assert ledger.extended_horizon == ledger.prior_horizon + ledger.restart_duration
    assert ledger.extended_horizon > ledger.prior_horizon
    assert ledger.restart_digest == EXPECTED_RESTART_DIGEST
    assert certificate.mathematical_digest == EXPECTED_MATHEMATICAL_DIGEST


def test_restart_gain_and_ball_close_with_exact_margins() -> None:
    ledger = build_b141_endpoint_restart_certificate(b134.reconstruct_launch()).ledger

    assert ledger.smoothing_square_upper == Fraction(14, 19) * ledger.restart_duration
    assert ledger.nonlinear_gain_square_upper == Fraction(14, 19)
    assert ledger.nonlinear_gain_square_upper < ledger.nonlinear_gain_square_strict_ceiling
    assert ledger.nonlinear_gain_square_strict_ceiling == Fraction(49, 64)
    assert ledger.nonlinear_gain_strict_ceiling == Fraction(7, 8)
    assert ledger.ball_radius == 2 * ledger.endpoint_norm_strict_ceiling
    assert ledger.self_map_upper == Fraction(15, 8) * ledger.endpoint_norm_strict_ceiling
    assert ledger.self_map_upper < ledger.ball_radius
    assert ledger.contraction_upper == Fraction(7, 8) < 1


def test_restart_certificate_is_strict_frozen_and_rejects_forgery() -> None:
    certificate = build_b141_endpoint_restart_certificate(b134.reconstruct_launch())
    rebuilt = B141EndpointRestartCertificate.model_validate_json(
        certificate.model_dump_json(),
        strict=True,
    )

    assert rebuilt == certificate
    schema = B141EndpointRestartCertificate.model_json_schema()
    assert schema["additionalProperties"] is False
    assert schema["required"] == ["ledger", "mathematical_digest"]

    with pytest.raises(ValidationError) as extra_error:
        B141EndpointRestartCertificate.model_validate(
            {
                "ledger": certificate.ledger,
                "mathematical_digest": certificate.mathematical_digest,
                "unexpected": True,
            },
            strict=True,
        )
    assert extra_error.value.errors(include_input=False)[0]["type"] == "extra_forbidden"

    with pytest.raises(ValidationError, match="frozen"):
        certificate.ledger.restart_duration = Fraction(1)  # type: ignore[misc]

    ledger = certificate.ledger
    for forged in (
        ledger.model_copy(update={"b140_mathematical_digest": "0" * 64}),
        ledger.model_copy(update={"prior_horizon": Fraction(1, 10**12)}),
        ledger.model_copy(update={"endpoint_norm_strict_ceiling": 2_231_501}),
        ledger.model_copy(update={"restart_duration": Fraction(1, 10**12)}),
        ledger.model_copy(update={"nonlinear_gain_square_upper": Fraction(1, 2)}),
        ledger.model_copy(update={"ball_radius": Fraction(1)}),
        ledger.model_copy(update={"extended_horizon": Fraction(2, 10**12)}),
    ):
        with pytest.raises(ValidationError):
            type(ledger).model_validate_json(forged.model_dump_json(), strict=True)


def test_b140_source_locks_are_current_and_no_temporary_dependency_exists() -> None:
    assert (
        tuple(
            (relative_path, _sha256(REPOSITORY_ROOT / relative_path))
            for relative_path, _ in SOURCE_LOCKS
        )
        == SOURCE_LOCKS
    )
    for relative_path in (
        "src/ns_persistence/certification/endpoint_restart.py",
        "tests/test_b141_endpoint_restart.py",
    ):
        source = (REPOSITORY_ROOT / relative_path).read_text(encoding="utf-8")
        assert ("/" + "tmp/") not in source
