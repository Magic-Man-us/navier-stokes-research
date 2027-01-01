from __future__ import annotations

import hashlib
from fractions import Fraction
from typing import Self

from pydantic import BaseModel, ConfigDict, model_validator

from ns_persistence.certification.sharper_correction_horizon import (
    B140SharperCorrectionHorizonCertificate,
    build_b140_sharper_correction_horizon_certificate,
)
from ns_persistence.types import (
    ExactGaussianFourierField,
    PositiveExactRational,
    PositiveInteger,
    Sha256Digest,
)

EXPECTED_B140_MATHEMATICAL_DIGEST = (
    "f661203de99031fd0eb8faff1055d8731f6e14832b288fc863a21c09c63567ed"
)
EXPECTED_RESTART_DIGEST = "39cc8fd8eccde9109d2f455e7ff0e2f127a465ea078b91e1400cefcfcb532c24"
EXPECTED_MATHEMATICAL_DIGEST = "d4f98925278e8559764a4cc59b7032894dc3c51aa3485f52c635a323ff9979b0"
ENDPOINT_NORM_CEILING = 2_231_502
RESTART_DENOMINATOR = 16
E_RECIPROCAL_UPPER = Fraction(7, 19)
NONLINEAR_GAIN_SQUARE_CEILING = Fraction(49, 64)
NONLINEAR_GAIN_CEILING = Fraction(7, 8)

type RestartDigestFields = tuple[tuple[str, Fraction], ...]


class _FrozenCertificateModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        revalidate_instances="always",
        strict=True,
        validate_default=True,
    )


class EndpointRestartLedger(_FrozenCertificateModel):
    b140: B140SharperCorrectionHorizonCertificate
    b140_mathematical_digest: Sha256Digest
    prior_horizon: PositiveExactRational
    endpoint_norm_upper: PositiveExactRational
    endpoint_norm_strict_ceiling: PositiveInteger
    restart_duration: PositiveExactRational
    extended_horizon: PositiveExactRational
    smoothing_square_upper: PositiveExactRational
    nonlinear_gain_square_upper: PositiveExactRational
    nonlinear_gain_square_strict_ceiling: PositiveExactRational
    nonlinear_gain_strict_ceiling: PositiveExactRational
    ball_radius: PositiveExactRational
    self_map_upper: PositiveExactRational
    contraction_upper: PositiveExactRational
    restart_digest: Sha256Digest

    @model_validator(mode="after")
    def reconstructs_restart(self: Self) -> Self:
        _validate_endpoint(self)
        _validate_gain(self)
        _validate_ball(self)
        if self.restart_digest != _restart_digest(self):
            raise ValueError("the endpoint restart digest drifted")
        if self.restart_digest != EXPECTED_RESTART_DIGEST:
            raise ValueError("the frozen endpoint restart oracle drifted")
        return self


class B141EndpointRestartCertificate(_FrozenCertificateModel):
    ledger: EndpointRestartLedger
    mathematical_digest: Sha256Digest

    @model_validator(mode="after")
    def reconstructs_mathematical_digest(self: Self) -> Self:
        actual = hashlib.sha256(self.ledger.model_dump_json().encode()).hexdigest()
        if self.mathematical_digest != actual:
            raise ValueError("the B141 mathematical digest is inconsistent")
        if self.mathematical_digest != EXPECTED_MATHEMATICAL_DIGEST:
            raise ValueError("the frozen B141 mathematical payload drifted")
        return self


def _validate_endpoint(ledger: EndpointRestartLedger) -> None:
    if ledger.b140_mathematical_digest != ledger.b140.mathematical_digest:
        raise ValueError("the nested B140 digest is inconsistent")
    if ledger.b140_mathematical_digest != EXPECTED_B140_MATHEMATICAL_DIGEST:
        raise ValueError("the frozen B140 mathematical payload drifted")
    if ledger.prior_horizon != ledger.b140.ledger.horizon:
        raise ValueError("the B140 restart horizon drifted")
    expected_norm = ledger.b140.ledger.center_upper + ledger.b140.ledger.radius
    if ledger.endpoint_norm_upper != expected_norm:
        raise ValueError("the B140 endpoint norm upper drifted")
    if (
        ledger.endpoint_norm_strict_ceiling != ENDPOINT_NORM_CEILING
        or ledger.endpoint_norm_upper >= ledger.endpoint_norm_strict_ceiling
    ):
        raise ValueError("the B140 endpoint norm ceiling failed")
    expected_duration = Fraction(
        1,
        RESTART_DENOMINATOR * ledger.endpoint_norm_strict_ceiling**2,
    )
    if ledger.restart_duration != expected_duration:
        raise ValueError("the endpoint restart duration drifted")
    if ledger.extended_horizon != ledger.prior_horizon + ledger.restart_duration:
        raise ValueError("the restarted endpoint drifted")


def _validate_gain(ledger: EndpointRestartLedger) -> None:
    expected_smoothing_square = 2 * ledger.restart_duration * E_RECIPROCAL_UPPER
    if ledger.smoothing_square_upper != expected_smoothing_square:
        raise ValueError("the heat-Duhamel square upper drifted")
    expected_gain_square = (
        4 * ledger.endpoint_norm_strict_ceiling
    ) ** 2 * ledger.smoothing_square_upper
    if ledger.nonlinear_gain_square_upper != expected_gain_square:
        raise ValueError("the endpoint nonlinear gain square drifted")
    if ledger.nonlinear_gain_square_upper != Fraction(14, 19):
        raise ValueError("the frozen endpoint nonlinear gain square drifted")
    if ledger.nonlinear_gain_square_strict_ceiling != NONLINEAR_GAIN_SQUARE_CEILING:
        raise ValueError("the endpoint nonlinear square ceiling drifted")
    if ledger.nonlinear_gain_square_upper >= ledger.nonlinear_gain_square_strict_ceiling:
        raise ValueError("the endpoint nonlinear square gate failed")
    if ledger.nonlinear_gain_strict_ceiling != NONLINEAR_GAIN_CEILING:
        raise ValueError("the endpoint nonlinear gain ceiling drifted")
    if ledger.nonlinear_gain_strict_ceiling**2 != ledger.nonlinear_gain_square_strict_ceiling:
        raise ValueError("the endpoint nonlinear gain ceilings are inconsistent")


def _validate_ball(ledger: EndpointRestartLedger) -> None:
    norm_ceiling = ledger.endpoint_norm_strict_ceiling
    if ledger.ball_radius != 2 * norm_ceiling:
        raise ValueError("the endpoint restart ball drifted")
    expected_self_map = (1 + ledger.nonlinear_gain_strict_ceiling) * norm_ceiling
    if ledger.self_map_upper != expected_self_map:
        raise ValueError("the endpoint restart self-map upper drifted")
    if ledger.self_map_upper >= ledger.ball_radius:
        raise ValueError("the endpoint restart ball is not invariant")
    if ledger.contraction_upper != ledger.nonlinear_gain_strict_ceiling:
        raise ValueError("the endpoint restart contraction upper drifted")
    if ledger.contraction_upper >= 1:
        raise ValueError("the endpoint restart contraction failed")


def _restart_fields(ledger: EndpointRestartLedger) -> RestartDigestFields:
    return (
        ("prior_horizon", ledger.prior_horizon),
        ("endpoint_norm_upper", ledger.endpoint_norm_upper),
        ("endpoint_norm_strict_ceiling", Fraction(ledger.endpoint_norm_strict_ceiling)),
        ("restart_duration", ledger.restart_duration),
        ("extended_horizon", ledger.extended_horizon),
        ("smoothing_square_upper", ledger.smoothing_square_upper),
        ("nonlinear_gain_square_upper", ledger.nonlinear_gain_square_upper),
        (
            "nonlinear_gain_square_strict_ceiling",
            ledger.nonlinear_gain_square_strict_ceiling,
        ),
        ("nonlinear_gain_strict_ceiling", ledger.nonlinear_gain_strict_ceiling),
        ("ball_radius", ledger.ball_radius),
        ("self_map_upper", ledger.self_map_upper),
        ("contraction_upper", ledger.contraction_upper),
    )


def _restart_digest_values(fields: RestartDigestFields) -> Sha256Digest:
    payload = "".join(
        f"{name}:{value.numerator}/{value.denominator}\n" for name, value in fields
    ).encode()
    return hashlib.sha256(payload).hexdigest()


def _restart_digest(ledger: EndpointRestartLedger) -> Sha256Digest:
    return _restart_digest_values(_restart_fields(ledger))


def build_b141_endpoint_restart_certificate(
    launch: ExactGaussianFourierField,
) -> B141EndpointRestartCertificate:
    b140 = build_b140_sharper_correction_horizon_certificate(launch)
    endpoint_norm = b140.ledger.center_upper + b140.ledger.radius
    duration = Fraction(1, RESTART_DENOMINATOR * ENDPOINT_NORM_CEILING**2)
    smoothing_square = 2 * duration * E_RECIPROCAL_UPPER
    gain_square = (4 * ENDPOINT_NORM_CEILING) ** 2 * smoothing_square
    prior_horizon = b140.ledger.horizon
    extended_horizon = prior_horizon + duration
    ball_radius = Fraction(2 * ENDPOINT_NORM_CEILING)
    self_map = (1 + NONLINEAR_GAIN_CEILING) * ENDPOINT_NORM_CEILING
    restart_fields: RestartDigestFields = (
        ("prior_horizon", prior_horizon),
        ("endpoint_norm_upper", endpoint_norm),
        ("endpoint_norm_strict_ceiling", Fraction(ENDPOINT_NORM_CEILING)),
        ("restart_duration", duration),
        ("extended_horizon", extended_horizon),
        ("smoothing_square_upper", smoothing_square),
        ("nonlinear_gain_square_upper", gain_square),
        ("nonlinear_gain_square_strict_ceiling", NONLINEAR_GAIN_SQUARE_CEILING),
        ("nonlinear_gain_strict_ceiling", NONLINEAR_GAIN_CEILING),
        ("ball_radius", ball_radius),
        ("self_map_upper", self_map),
        ("contraction_upper", NONLINEAR_GAIN_CEILING),
    )
    ledger = EndpointRestartLedger(
        b140=b140,
        b140_mathematical_digest=b140.mathematical_digest,
        prior_horizon=prior_horizon,
        endpoint_norm_upper=endpoint_norm,
        endpoint_norm_strict_ceiling=ENDPOINT_NORM_CEILING,
        restart_duration=duration,
        extended_horizon=extended_horizon,
        smoothing_square_upper=smoothing_square,
        nonlinear_gain_square_upper=gain_square,
        nonlinear_gain_square_strict_ceiling=NONLINEAR_GAIN_SQUARE_CEILING,
        nonlinear_gain_strict_ceiling=NONLINEAR_GAIN_CEILING,
        ball_radius=ball_radius,
        self_map_upper=self_map,
        contraction_upper=NONLINEAR_GAIN_CEILING,
        restart_digest=_restart_digest_values(restart_fields),
    )
    mathematical_digest = hashlib.sha256(ledger.model_dump_json().encode()).hexdigest()
    return B141EndpointRestartCertificate(
        ledger=ledger,
        mathematical_digest=mathematical_digest,
    )
