from __future__ import annotations

import hashlib
import importlib
import json
import sys
from collections.abc import Callable
from fractions import Fraction
from pathlib import Path
from typing import Annotated, Literal, Protocol, Self, cast

import pytest
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

type Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
type NonemptyText = Annotated[str, Field(min_length=1)]
type PositiveInteger = Annotated[int, Field(gt=0)]
type Rational = Fraction
type Mode = tuple[int, int, int]
type GaussianRational = tuple[Fraction, Fraction]
type ExactVector = tuple[GaussianRational, GaussianRational, GaussianRational]
type ExactField = dict[Mode, ExactVector]
type RateGroups = dict[tuple[Mode, int], ExactVector]

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
TEST_ROOT = REPOSITORY_ROOT / "tests"

TIME_HORIZON = Fraction(1, 2_500_000)
HORIZONTAL_CUTOFF = 77_910
VERTICAL_CUTOFF = 500_000
TRANSFER_DENOMINATOR = 700

EXPECTED_LAUNCH_DIGEST: Digest = "090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4"
EXPECTED_RATE_GROUP_DIGEST: Digest = (
    "fac1916d497e2f06fff4f96e337eed13f7652cfb14f1a439551ff4bda184a0ed"
)
EXPECTED_CAP_DIGEST: Digest = "827133d76f1ee5d7fcc4b0142b9a755eb6b2824b3f4d2a76f0a2cb53465e7f11"

SOURCE_LOCKS: tuple[tuple[str, Digest], ...] = (
    (
        "proofs/b114-anisotropic-vertical-portal.md",
        "d8d4671d6bedb1412ee49966475373f7712feaa2f849c0d8d87ec249e23c76cf",
    ),
    (
        "proofs/b96-first-picard-entry-frontier.md",
        "c0a6c1efa181a70fa6c168599bdfb730e2a7cff418cb257a9a35339c9a4551d4",
    ),
    (
        "tests/test_b96_first_picard_entry_frontier.py",
        "08e9c633b140c68562ee92917704e7bd474fe273b36f8fd630bd8df2b0a8120b",
    ),
    (
        "research/b96-final-certificate-review.md",
        "d9904f795c83dffe73ce045ed6cb951c5289d0c407215cd456ce17a93994a62a",
    ),
    (
        "proofs/b105-validated-strain-grid-lemma.md",
        "1f3373bb46247d8fc0a4564eb9e4fd0fb1911a9fb6173eb8872bab6e8b49491e",
    ),
    (
        "tests/test_b105_validated_strain_grid.py",
        "94d2056a1b915094c56c0233ae0e4fc9bea731cb2d22e458304203da2171be3d",
    ),
    (
        "research/b105-validated-strain-grid.cpp",
        "bf05e0ba15571b71771ca20fc273327a1f6ca56becb414853c371b9de70c7c62",
    ),
    (
        "research/b105-final-certificate-review.md",
        "4d6f6f942570740d0e6bf2a0139277e60936c58308be5d48b9abb39c49f3c206",
    ),
    (
        "research/b111-vertical-boundary-flux-route.md",
        "beeab6b8c1a257d012e7a610ae6bb3edc7a814f5836dcdecf8a26c85abb2b4cf",
    ),
    (
        "research/b111-vertical-boundary-flux-review.md",
        "9b2bac1c682ca05e15841a1098155edcefee756acefaf75d612f9182ee7df1ab",
    ),
    (
        "proofs/b113-exact-tail-wavepacket-growth.md",
        "b4492bebe7ef7b1d2c3ab3dbb0789ec25261ca7c1522ee4087dcf4b31f898dde",
    ),
    (
        "tests/test_b113_exact_tail_wavepacket_growth.py",
        "bca9c15de65d749ebcdc2dadea62fef77569c36a6c49d972688b291b3dd3d446",
    ),
    (
        "research/b113-final-certificate-review.md",
        "488cf3672335744b5cc161e7127a08d2a0fde165fd1bc201a014a901f7dad129",
    ),
)

NONCLAIMS: tuple[NonemptyText, ...] = (
    "no vertical shell input or shell-product bound",
    "no high-horizontal portal in either direction",
    "no residual, nonlinear correction, or endpoint box",
    "no B95 entry or continuation theorem",
    "no blowup, arbitrary-data, global-regularity, or Clay claim",
)


class B96Module(Protocol):
    _launch: Callable[[], ExactField]
    _active_rate_groups: Callable[[ExactField], RateGroups]
    _field_digest: Callable[[ExactField], Digest]
    _rate_group_digest: Callable[[RateGroups], Digest]


class B105Module(Protocol):
    GRID: int
    CONTINUUM_CAP: Rational
    planar_launch: Callable[[], ExactField]
    exact_hessian_sum: Callable[[ExactField], Rational]


class FrozenModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)


class AnisotropicPortalCertificate(FrozenModel):
    schema_version: Literal["b114-anisotropic-vertical-portal-v1"]
    source_lock_count: Literal[13]
    source_lock_digest: Digest
    launch_count: Literal[44]
    launch_digest: Digest
    rate_group_count: Literal[630]
    rate_group_digest: Digest
    crossing_launch_count: Literal[4]
    crossing_rate_group_count: Literal[160]
    crossing_grade_counts: tuple[tuple[int, PositiveInteger], ...]
    time_horizon: Literal["1/2500000"]
    horizontal_cutoff: Literal[77_910]
    vertical_cutoff: Literal[500_000]
    shear_horizontal_cap: Rational
    shear_vertical_cap: Rational
    shear_gradient_cap: Rational
    d1_horizontal_cap: Rational
    d1_vertical_cap: Rational
    d1_gradient_cap: Rational
    crossing_horizontal_cap: Rational
    crossing_vertical_cap: Rational
    crossing_gradient_cap: Rational
    planar_heat_gradient_cap: Rational
    all_d1_gradient_cap: Rational
    b105_positive_strain_cap: Rational
    signed_strain_cap: Rational
    damping_delta: Rational
    portal_coefficient_cap: Rational
    transfer_cap: Rational
    cap_digest: Digest
    mathematical_digest: Digest
    nonclaims: tuple[NonemptyText, ...]

    @model_validator(mode="after")
    def reconstructs_exact_gate(self) -> Self:
        if self.source_lock_digest != _canonical_digest(SOURCE_LOCKS):
            raise ValueError("the source-lock ledger drifted")
        if self.launch_digest != EXPECTED_LAUNCH_DIGEST:
            raise ValueError("the launch digest drifted")
        if self.rate_group_digest != EXPECTED_RATE_GROUP_DIGEST:
            raise ValueError("the D1 rate-group digest drifted")
        if self.crossing_grade_counts != ((-2, 40), (-1, 40), (1, 40), (2, 40)):
            raise ValueError("the exact crossing-grade partition drifted")
        if self.crossing_horizontal_cap != (self.shear_horizontal_cap + self.d1_horizontal_cap):
            raise ValueError("the crossing horizontal cap does not reconstruct")
        if self.crossing_vertical_cap != (self.shear_vertical_cap + self.d1_vertical_cap):
            raise ValueError("the crossing vertical cap does not reconstruct")
        if self.crossing_gradient_cap != (self.shear_gradient_cap + self.d1_gradient_cap):
            raise ValueError("the crossing gradient cap does not reconstruct")
        expected_strain = (
            2 * self.b105_positive_strain_cap
            + self.planar_heat_gradient_cap
            + self.shear_gradient_cap
            + self.all_d1_gradient_cap
        )
        if self.signed_strain_cap != expected_strain:
            raise ValueError("the complete signed strain cap does not reconstruct")
        expected_delta = (VERTICAL_CUTOFF + 1) ** 2 - self.signed_strain_cap
        if self.damping_delta != expected_delta or self.damping_delta <= 0:
            raise ValueError("the internal damping gate failed")
        expected_portal = (
            HORIZONTAL_CUTOFF * self.crossing_horizontal_cap
            + VERTICAL_CUTOFF * self.crossing_vertical_cap
            + self.crossing_gradient_cap
        )
        if self.portal_coefficient_cap != expected_portal:
            raise ValueError("the anisotropic portal cap does not reconstruct")
        if self.transfer_cap != self.portal_coefficient_cap / self.damping_delta:
            raise ValueError("the transfer cap does not reconstruct")
        if TRANSFER_DENOMINATOR * self.portal_coefficient_cap >= self.damping_delta:
            raise ValueError("the strict one-over-700 transfer gate failed")
        cap_rows = _cap_rows(self)
        if self.cap_digest != _canonical_digest(cap_rows):
            raise ValueError("the cap digest does not reconstruct")
        if self.cap_digest != EXPECTED_CAP_DIGEST:
            raise ValueError("the exact cap values drifted")
        expected_mathematical_digest = _canonical_digest(
            (
                self.schema_version,
                self.source_lock_digest,
                self.launch_digest,
                self.rate_group_digest,
                self.crossing_grade_counts,
                self.cap_digest,
                self.nonclaims,
            )
        )
        if self.mathematical_digest != expected_mathematical_digest:
            raise ValueError("the mathematical digest does not reconstruct")
        if self.nonclaims != NONCLAIMS:
            raise ValueError("the truth boundary drifted")
        return self


def _sha256(path: Path) -> Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _fraction_text(value: Rational) -> str:
    return f"{value.numerator}/{value.denominator}"


def _canonical_digest(rows: object) -> Digest:
    return hashlib.sha256(
        json.dumps(rows, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _component_box(value: GaussianRational) -> Rational:
    return abs(value[0]) + abs(value[1])


def _vector_box(value: ExactVector) -> Rational:
    return sum((_component_box(component) for component in value), Fraction(0))


def _mode_l1(mode: Mode) -> int:
    return sum(abs(component) for component in mode)


def _mode_squared(mode: Mode) -> int:
    return sum(component * component for component in mode)


def _duhamel_cap(output_rate: int, input_rate: int) -> Rational:
    return min(TIME_HORIZON, Fraction(1, output_rate), Fraction(1, input_rate))


def _cap_rows(certificate: AnisotropicPortalCertificate) -> tuple[str, ...]:
    return tuple(
        _fraction_text(value)
        for value in (
            certificate.shear_horizontal_cap,
            certificate.shear_vertical_cap,
            certificate.shear_gradient_cap,
            certificate.d1_horizontal_cap,
            certificate.d1_vertical_cap,
            certificate.d1_gradient_cap,
            certificate.crossing_horizontal_cap,
            certificate.crossing_vertical_cap,
            certificate.crossing_gradient_cap,
            certificate.planar_heat_gradient_cap,
            certificate.all_d1_gradient_cap,
            certificate.b105_positive_strain_cap,
            certificate.signed_strain_cap,
            certificate.damping_delta,
            certificate.portal_coefficient_cap,
            certificate.transfer_cap,
        )
    )


def _verify_source_locks() -> None:
    observed = tuple(
        (relative, _sha256(REPOSITORY_ROOT / relative)) for relative, _ in SOURCE_LOCKS
    )
    if observed != SOURCE_LOCKS:
        raise ValueError("one or more B114 source locks drifted")


def _import_sources() -> tuple[B96Module, B105Module]:
    if str(TEST_ROOT) not in sys.path:
        sys.path.insert(0, str(TEST_ROOT))
    b96 = cast(B96Module, importlib.import_module("test_b96_first_picard_entry_frontier"))
    b105 = cast(B105Module, importlib.import_module("test_b105_validated_strain_grid"))
    return b96, b105


def build_certificate() -> AnisotropicPortalCertificate:
    _verify_source_locks()
    b96, b105 = _import_sources()
    launch = b96._launch()
    groups = b96._active_rate_groups(launch)
    if len(launch) != 44 or b96._field_digest(launch) != EXPECTED_LAUNCH_DIGEST:
        raise ValueError("the exact launch reconstruction drifted")
    if len(groups) != 630 or b96._rate_group_digest(groups) != EXPECTED_RATE_GROUP_DIGEST:
        raise ValueError("the exact D1 reconstruction drifted")

    crossing_launch = {mode: value for mode, value in launch.items() if mode[2] != 0}
    crossing_groups = {
        (mode, rate): value for (mode, rate), value in groups.items() if mode[2] != 0
    }
    grade_counts = tuple(
        (grade, sum(1 for mode, _ in crossing_groups if mode[2] == grade))
        for grade in (-2, -1, 1, 2)
    )
    if len(crossing_launch) != 4 or len(crossing_groups) != 160:
        raise ValueError("the nonzero-grade crossing support drifted")

    shear_horizontal = sum(
        (_component_box(value[0]) + _component_box(value[1]) for value in crossing_launch.values()),
        Fraction(0),
    )
    shear_vertical = sum(
        (_component_box(value[2]) for value in crossing_launch.values()), Fraction(0)
    )
    shear_gradient = sum(
        (_mode_l1(mode) * _vector_box(value) for mode, value in crossing_launch.items()),
        Fraction(0),
    )

    d1_horizontal = Fraction(0)
    d1_vertical = Fraction(0)
    d1_gradient = Fraction(0)
    all_d1_gradient = Fraction(0)
    for (mode, input_rate), value in sorted(groups.items()):
        factor = _duhamel_cap(_mode_squared(mode), input_rate)
        gradient_term = _mode_l1(mode) * factor * _vector_box(value)
        all_d1_gradient += gradient_term
        if mode[2] == 0:
            continue
        d1_horizontal += factor * (_component_box(value[0]) + _component_box(value[1]))
        d1_vertical += factor * _component_box(value[2])
        d1_gradient += gradient_term

    planar = {mode: value for mode, value in launch.items() if mode[2] == 0}
    if planar != b105.planar_launch():
        raise ValueError("B96 and B105 planar launches disagree")
    planar_heat_gradient = sum(
        (
            _mode_l1(mode)
            * min(Fraction(1), TIME_HORIZON * _mode_squared(mode))
            * _vector_box(value)
            for mode, value in planar.items()
        ),
        Fraction(0),
    )
    b105_cap = Fraction(5_897_600_840) + 5 * b105.exact_hessian_sum(planar) / b105.GRID**2
    if b105_cap != b105.CONTINUUM_CAP:
        raise ValueError("the exact B105 continuum cap drifted")

    crossing_horizontal = shear_horizontal + d1_horizontal
    crossing_vertical = shear_vertical + d1_vertical
    crossing_gradient = shear_gradient + d1_gradient
    signed_strain = 2 * b105_cap + planar_heat_gradient + shear_gradient + all_d1_gradient
    damping_delta = Fraction((VERTICAL_CUTOFF + 1) ** 2) - signed_strain
    portal_coefficient = (
        HORIZONTAL_CUTOFF * crossing_horizontal
        + VERTICAL_CUTOFF * crossing_vertical
        + crossing_gradient
    )
    transfer_cap = portal_coefficient / damping_delta

    provisional = {
        "schema_version": "b114-anisotropic-vertical-portal-v1",
        "source_lock_count": 13,
        "source_lock_digest": _canonical_digest(SOURCE_LOCKS),
        "launch_count": 44,
        "launch_digest": b96._field_digest(launch),
        "rate_group_count": 630,
        "rate_group_digest": b96._rate_group_digest(groups),
        "crossing_launch_count": 4,
        "crossing_rate_group_count": 160,
        "crossing_grade_counts": grade_counts,
        "time_horizon": "1/2500000",
        "horizontal_cutoff": 77_910,
        "vertical_cutoff": 500_000,
        "shear_horizontal_cap": shear_horizontal,
        "shear_vertical_cap": shear_vertical,
        "shear_gradient_cap": shear_gradient,
        "d1_horizontal_cap": d1_horizontal,
        "d1_vertical_cap": d1_vertical,
        "d1_gradient_cap": d1_gradient,
        "crossing_horizontal_cap": crossing_horizontal,
        "crossing_vertical_cap": crossing_vertical,
        "crossing_gradient_cap": crossing_gradient,
        "planar_heat_gradient_cap": planar_heat_gradient,
        "all_d1_gradient_cap": all_d1_gradient,
        "b105_positive_strain_cap": b105_cap,
        "signed_strain_cap": signed_strain,
        "damping_delta": damping_delta,
        "portal_coefficient_cap": portal_coefficient,
        "transfer_cap": transfer_cap,
        "nonclaims": NONCLAIMS,
    }
    cap_rows = tuple(
        _fraction_text(cast(Rational, provisional[name]))
        for name in (
            "shear_horizontal_cap",
            "shear_vertical_cap",
            "shear_gradient_cap",
            "d1_horizontal_cap",
            "d1_vertical_cap",
            "d1_gradient_cap",
            "crossing_horizontal_cap",
            "crossing_vertical_cap",
            "crossing_gradient_cap",
            "planar_heat_gradient_cap",
            "all_d1_gradient_cap",
            "b105_positive_strain_cap",
            "signed_strain_cap",
            "damping_delta",
            "portal_coefficient_cap",
            "transfer_cap",
        )
    )
    cap_digest = _canonical_digest(cap_rows)
    mathematical_digest = _canonical_digest(
        (
            provisional["schema_version"],
            provisional["source_lock_digest"],
            provisional["launch_digest"],
            provisional["rate_group_digest"],
            grade_counts,
            cap_digest,
            NONCLAIMS,
        )
    )
    provisional["cap_digest"] = cap_digest
    provisional["mathematical_digest"] = mathematical_digest
    return AnisotropicPortalCertificate.model_validate(provisional)


def test_exact_anisotropic_vertical_portal_passes() -> None:
    certificate = build_certificate()
    assert certificate.damping_delta > 0
    assert TRANSFER_DENOMINATOR * certificate.portal_coefficient_cap < certificate.damping_delta
    assert certificate.transfer_cap < Fraction(1, TRANSFER_DENOMINATOR)


def test_grade_zero_center_is_absent_from_the_portal_caps() -> None:
    certificate = build_certificate()
    assert certificate.crossing_launch_count == 4
    assert certificate.crossing_rate_group_count == 160
    assert certificate.shear_vertical_cap == 0


def test_permanent_proof_is_source_locked() -> None:
    assert SOURCE_LOCKS[0] == (
        "proofs/b114-anisotropic-vertical-portal.md",
        "d8d4671d6bedb1412ee49966475373f7712feaa2f849c0d8d87ec249e23c76cf",
    )


@pytest.mark.parametrize(
    ("field", "replacement"),
    (
        ("crossing_rate_group_count", 159),
        ("crossing_grade_counts", ((-2, 40), (-1, 40), (1, 40), (2, 39))),
        ("crossing_vertical_cap", Fraction(0)),
        ("signed_strain_cap", Fraction(1)),
        ("damping_delta", Fraction(1)),
        ("portal_coefficient_cap", Fraction(1)),
        ("transfer_cap", Fraction(1, 1000)),
        ("cap_digest", "0" * 64),
        ("nonclaims", NONCLAIMS[:-1]),
    ),
)
def test_certificate_rejects_mutations(field: str, replacement: object) -> None:
    certificate = build_certificate()
    payload = certificate.model_dump()
    payload[field] = replacement
    with pytest.raises(ValidationError):
        AnisotropicPortalCertificate.model_validate(payload)
