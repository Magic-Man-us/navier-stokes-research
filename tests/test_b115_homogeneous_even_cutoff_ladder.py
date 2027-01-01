from __future__ import annotations

import hashlib
import importlib
import json
import sys
from fractions import Fraction
from pathlib import Path
from typing import Annotated, Literal, Self, cast

import pytest
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

type Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
type NonemptyText = Annotated[str, Field(min_length=1)]
type PositiveInteger = Annotated[int, Field(gt=0)]
type Rational = Fraction
type Band = tuple[int, int, int, int]

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
TEST_ROOT = REPOSITORY_ROOT / "tests"

BASE_CUTOFF = 448_292
FIRST_FACTOR_CUTOFF = 448_294
LAST_FACTOR_CUTOFF = 500_000
STEP = 2
FACTOR_COUNT = 25_854
PRODUCT_DECIMAL_EXPONENT = 47_622

EXPECTED_B114_MATHEMATICAL_DIGEST: Digest = (
    "1fb6431a3fde38253c33423936940198e6b8f84180c805f76d15e7a8cf27cd0d"
)
EXPECTED_CONSTANT_DIGEST: Digest = (
    "7b9c19e9ef44ee79af11b57b3b4c73a2fec37ee11e871fa08af39a4c442896e2"
)
EXPECTED_MATHEMATICAL_DIGEST: Digest = (
    "6f75e715a7b1517e8b6bc9e4290a827a21aece12cc131226df46f7a579f42360"
)

SOURCE_LOCKS: tuple[tuple[str, Digest], ...] = (
    (
        "proofs/b115-homogeneous-even-cutoff-ladder.md",
        "c8a38768bf29cda9506fb1c822ec2c3211720da16a3d8986a764d049062416a2",
    ),
    (
        "proofs/b114-anisotropic-vertical-portal.md",
        "d8d4671d6bedb1412ee49966475373f7712feaa2f849c0d8d87ec249e23c76cf",
    ),
    (
        "tests/test_b114_anisotropic_vertical_portal.py",
        "2ec7b846f044156bd360847fbdabf97332e0fe6f994b8a2e42ba662a4ababfc6",
    ),
    (
        "research/b114-anisotropic-vertical-portal-review.md",
        "8fa933079ac10cd7f340c39366c9a33012d07eed5f86ef9d19dc10defc6f74c4",
    ),
    (
        "research/b111-vertical-boundary-flux-route.md",
        "beeab6b8c1a257d012e7a610ae6bb3edc7a814f5836dcdecf8a26c85abb2b4cf",
    ),
    (
        "research/b111-vertical-boundary-flux-review.md",
        "9b2bac1c682ca05e15841a1098155edcefee756acefaf75d612f9182ee7df1ab",
    ),
)

EXPECTED_BANDS: tuple[Band, ...] = (
    (1, 448_294, 448_370, 39),
    (2, 448_372, 448_996, 313),
    (10, 448_998, 455_966, 3_485),
    (100, 455_968, 499_978, 22_006),
    (700, 499_980, 500_000, 11),
)

SOURCE_FORMULA: tuple[NonemptyText, ...] = (
    "E_(M_N) <= P E_(M_0)",
    "+ sum_(ell=1)^N eta_(M_ell)[H_(M_ell)+F_(M_ell)]",
    "times product_(j=ell+1)^N theta(M_j)",
)

NONCLAIMS: tuple[NonemptyText, ...] = (
    "no bound for the base shell E_448292",
    "no high-horizontal forward, return, or B109 memory bound",
    "no center-defect, residual, time-error, or quantization forcing bound",
    "no nonlinear correction or nonzero initial-tail bound",
    "no endpoint box, B95 entry, continuation, trajectory, or Clay claim",
)


class FrozenModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)


class HomogeneousLadderCertificate(FrozenModel):
    schema_version: Literal["b115-homogeneous-even-cutoff-ladder-v1"]
    source_lock_count: Literal[6]
    source_lock_digest: Digest
    b114_mathematical_digest: Digest
    constant_digest: Digest
    base_cutoff: Literal[448_292]
    first_factor_cutoff: Literal[448_294]
    last_factor_cutoff: Literal[500_000]
    step: Literal[2]
    factor_count: Literal[25_854]
    damping_at_base: Rational
    monotonicity_coefficients: tuple[Rational, Rational, Rational]
    bands: tuple[Band, ...]
    band_count_total: Literal[25_854]
    band_denominator: PositiveInteger
    decimal_target: PositiveInteger
    product_decimal_exponent: Literal[47_622]
    product_bound_passes: Literal[True]
    source_formula: tuple[NonemptyText, ...]
    nonclaims: tuple[NonemptyText, ...]
    mathematical_digest: Digest

    @model_validator(mode="after")
    def reconstructs_ladder(self) -> Self:
        if self.source_lock_digest != _digest(SOURCE_LOCKS):
            raise ValueError("the source-lock digest drifted")
        if self.b114_mathematical_digest != EXPECTED_B114_MATHEMATICAL_DIGEST:
            raise ValueError("the B114 mathematical digest drifted")
        if self.constant_digest != EXPECTED_CONSTANT_DIGEST:
            raise ValueError("the ordered B114 constant digest drifted")
        if self.damping_at_base <= 0:
            raise ValueError("the ladder starts before positive damping")
        if any(coefficient <= 0 for coefficient in self.monotonicity_coefficients):
            raise ValueError("the exact monotonicity polynomial lost positivity")
        if self.bands != EXPECTED_BANDS:
            raise ValueError("a threshold band drifted")
        if self.band_count_total != sum(row[3] for row in self.bands):
            raise ValueError("the band count does not reconstruct")
        if BASE_CUTOFF + STEP * self.factor_count != LAST_FACTOR_CUTOFF:
            raise ValueError("the recurrence indexing drifted")
        if self.band_denominator <= self.decimal_target:
            raise ValueError("the strict decimal product bound failed")
        if self.decimal_target != 10**self.product_decimal_exponent:
            raise ValueError("the decimal target does not reconstruct")
        if self.source_formula != SOURCE_FORMULA or self.nonclaims != NONCLAIMS:
            raise ValueError("the inhomogeneous boundary drifted")
        payload = (
            self.schema_version,
            self.source_lock_digest,
            self.b114_mathematical_digest,
            self.constant_digest,
            self.base_cutoff,
            self.first_factor_cutoff,
            self.last_factor_cutoff,
            self.step,
            self.factor_count,
            _fraction_text(self.damping_at_base),
            tuple(_fraction_text(value) for value in self.monotonicity_coefficients),
            self.bands,
            self.band_denominator,
            self.decimal_target,
            self.source_formula,
            self.nonclaims,
        )
        if self.mathematical_digest != _digest(payload):
            raise ValueError("the mathematical digest does not reconstruct")
        if self.mathematical_digest != EXPECTED_MATHEMATICAL_DIGEST:
            raise ValueError("the frozen B115 mathematical digest drifted")
        return self


def _sha256(path: Path) -> Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _fraction_text(value: Rational) -> str:
    return f"{value.numerator}/{value.denominator}"


def _digest(payload: object) -> Digest:
    return hashlib.sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _verify_source_locks() -> None:
    observed = tuple(
        (relative, _sha256(REPOSITORY_ROOT / relative)) for relative, _ in SOURCE_LOCKS
    )
    if observed != SOURCE_LOCKS:
        raise ValueError("one or more B115 source locks drifted")


def _build_payload() -> dict[str, object]:
    _verify_source_locks()
    if str(TEST_ROOT) not in sys.path:
        sys.path.insert(0, str(TEST_ROOT))
    b114 = importlib.import_module("test_b114_anisotropic_vertical_portal")
    certificate = b114.build_certificate()
    if certificate.mathematical_digest != EXPECTED_B114_MATHEMATICAL_DIGEST:
        raise ValueError("the reconstructed B114 certificate drifted")

    horizontal_cap = cast(Rational, certificate.crossing_horizontal_cap)
    vertical_cap = cast(Rational, certificate.crossing_vertical_cap)
    gradient_cap = cast(Rational, certificate.crossing_gradient_cap)
    strain_cap = cast(Rational, certificate.signed_strain_cap)
    constant_cap = HORIZONTAL_CUTOFF * horizontal_cap + gradient_cap
    constants = tuple(
        _fraction_text(value)
        for value in (horizontal_cap, vertical_cap, gradient_cap, strain_cap, constant_cap)
    )
    if _digest(constants) != EXPECTED_CONSTANT_DIGEST:
        raise ValueError("the exact B114 constants drifted")

    def coefficient(cutoff: int) -> Rational:
        return constant_cap + vertical_cap * cutoff

    def damping(cutoff: int) -> Rational:
        return Fraction((cutoff + 1) ** 2) - strain_cap

    damping_at_base = damping(BASE_CUTOFF)
    monotonicity_coefficients = (
        vertical_cap,
        vertical_cap + 2 * constant_cap,
        3 * constant_cap - vertical_cap + vertical_cap * strain_cap,
    )
    for cutoff in (1, BASE_CUTOFF, FIRST_FACTOR_CUTOFF, LAST_FACTOR_CUTOFF - 1):
        direct = coefficient(cutoff) * damping(cutoff + 1) - coefficient(cutoff + 1) * damping(
            cutoff
        )
        polynomial = (
            monotonicity_coefficients[0] * cutoff**2
            + monotonicity_coefficients[1] * cutoff
            + monotonicity_coefficients[2]
        )
        if direct != polynomial or polynomial <= 0:
            raise ValueError("the exact monotonicity identity failed")

    thresholds = tuple(row[0] for row in EXPECTED_BANDS)
    first_below: dict[int, int] = {}
    for denominator in thresholds:
        first_below[denominator] = next(
            cutoff
            for cutoff in range(FIRST_FACTOR_CUTOFF, LAST_FACTOR_CUTOFF + 1, STEP)
            if denominator * coefficient(cutoff) < damping(cutoff)
        )
        crossing = first_below[denominator]
        if denominator * coefficient(crossing - STEP) < damping(crossing - STEP):
            raise ValueError("a threshold predecessor unexpectedly passed")

    bands = tuple(
        (
            denominator,
            first_below[denominator],
            (
                first_below[thresholds[index + 1]] - STEP
                if index + 1 < len(thresholds)
                else LAST_FACTOR_CUTOFF
            ),
            EXPECTED_BANDS[index][3],
        )
        for index, denominator in enumerate(thresholds)
    )
    for _denominator, start, stop, count in bands:
        if count != (stop - start) // STEP + 1:
            raise ValueError("a threshold band count failed")

    band_denominator = 2**313 * 10**3_485 * 100**22_006 * 700**11
    decimal_target = 10**PRODUCT_DECIMAL_EXPONENT
    payload: dict[str, object] = {
        "schema_version": "b115-homogeneous-even-cutoff-ladder-v1",
        "source_lock_count": 6,
        "source_lock_digest": _digest(SOURCE_LOCKS),
        "b114_mathematical_digest": certificate.mathematical_digest,
        "constant_digest": _digest(constants),
        "base_cutoff": BASE_CUTOFF,
        "first_factor_cutoff": FIRST_FACTOR_CUTOFF,
        "last_factor_cutoff": LAST_FACTOR_CUTOFF,
        "step": STEP,
        "factor_count": FACTOR_COUNT,
        "damping_at_base": damping_at_base,
        "monotonicity_coefficients": monotonicity_coefficients,
        "bands": bands,
        "band_count_total": sum(row[3] for row in bands),
        "band_denominator": band_denominator,
        "decimal_target": decimal_target,
        "product_decimal_exponent": PRODUCT_DECIMAL_EXPONENT,
        "product_bound_passes": band_denominator > decimal_target,
        "source_formula": SOURCE_FORMULA,
        "nonclaims": NONCLAIMS,
    }
    digest_payload = (
        payload["schema_version"],
        payload["source_lock_digest"],
        payload["b114_mathematical_digest"],
        payload["constant_digest"],
        payload["base_cutoff"],
        payload["first_factor_cutoff"],
        payload["last_factor_cutoff"],
        payload["step"],
        payload["factor_count"],
        _fraction_text(damping_at_base),
        tuple(_fraction_text(value) for value in monotonicity_coefficients),
        bands,
        band_denominator,
        decimal_target,
        SOURCE_FORMULA,
        NONCLAIMS,
    )
    payload["mathematical_digest"] = _digest(digest_payload)
    return payload


HORIZONTAL_CUTOFF = 77_910


def build_certificate() -> HomogeneousLadderCertificate:
    return HomogeneousLadderCertificate.model_validate(_build_payload())


def test_homogeneous_ladder_product_passes() -> None:
    certificate = build_certificate()
    assert certificate.factor_count == 25_854
    assert certificate.band_denominator > 10**47_622
    assert certificate.product_bound_passes


def test_first_factor_owns_the_base_cutoff_index() -> None:
    certificate = build_certificate()
    assert certificate.first_factor_cutoff == certificate.base_cutoff + certificate.step
    assert certificate.base_cutoff + certificate.step * certificate.factor_count == 500_000


def test_proof_is_the_first_source_lock() -> None:
    assert SOURCE_LOCKS[0] == (
        "proofs/b115-homogeneous-even-cutoff-ladder.md",
        "c8a38768bf29cda9506fb1c822ec2c3211720da16a3d8986a764d049062416a2",
    )


@pytest.mark.parametrize(
    ("field", "replacement"),
    (
        ("source_lock_count", 5),
        ("constant_digest", "0" * 64),
        ("base_cutoff", 448_294),
        ("first_factor_cutoff", 448_296),
        ("last_factor_cutoff", 499_998),
        ("step", 1),
        ("factor_count", 25_853),
        ("damping_at_base", Fraction(-1)),
        ("monotonicity_coefficients", (Fraction(1), Fraction(1), Fraction(-1))),
        ("bands", EXPECTED_BANDS[:-1]),
        ("band_count_total", 25_853),
        ("band_denominator", 10**47_622),
        ("decimal_target", 10**47_621),
        ("product_decimal_exponent", 47_621),
        ("product_bound_passes", False),
        ("source_formula", SOURCE_FORMULA[:-1]),
        ("nonclaims", NONCLAIMS[:-1]),
        ("mathematical_digest", "0" * 64),
    ),
    ids=lambda value: value if isinstance(value, str) else type(value).__name__,
)
def test_certificate_rejects_mutations(field: str, replacement: object) -> None:
    certificate = build_certificate()
    payload = certificate.model_dump()
    payload[field] = replacement
    with pytest.raises(ValidationError):
        HomogeneousLadderCertificate.model_validate(payload)
