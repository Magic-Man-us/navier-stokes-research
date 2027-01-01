from __future__ import annotations

import hashlib
from fractions import Fraction
from pathlib import Path
from typing import Annotated, Literal, Self

import pytest
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

type PositiveRational = Annotated[Fraction, Field(gt=0)]
type PositiveInteger = Annotated[int, Field(gt=0)]
type Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
type ScopeStatement = Annotated[str, Field(min_length=1)]
type HorizonSchedule = Annotated[tuple[PositiveRational, ...], Field(min_length=1)]

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
PROOF_PATH = REPOSITORY_ROOT / "proofs/b91-scalar-wiener-ladder-no-go.md"
SOURCE_B88B_PATH = REPOSITORY_ROOT / "research/b88b-fourier-semigroup-majorant-audit.md"
SOURCE_B90_PATH = REPOSITORY_ROOT / "research/b90-sparse-heat-weighted-route.md"
SOURCE_B90_REVIEW_PATH = REPOSITORY_ROOT / "research/b90-hostile-review.md"

SOURCE_B88B_DIGEST: Digest = "a624722887a1919b44eb2332b449ccec92dd2d30df69a319a6c778c927159939"
SOURCE_B90_DIGEST: Digest = "bc5c79fc6224e009a9743d6608f7a47eeb43b2033e12a23f520d783ca9902c8c"
SOURCE_B90_REVIEW_DIGEST: Digest = (
    "6c03e1859fc10961e870c433fb51b2c8be0a26ec6a9ed9d0f76426c785caba45"
)

SCHEMA_VERSION: Literal["b91-scalar-wiener-ladder-no-go-v1"] = "b91-scalar-wiener-ladder-no-go-v1"
LADDER_LENGTH = 11
LADDER_START = Fraction(1, 1_000_000_000)
LADDER = tuple(LADDER_START / 2**index for index in range(LADDER_LENGTH))
MINIMUM_HORIZON = LADDER[-1]
MAXIMUM_HORIZON = LADDER[0]

A0_BOX = Fraction(94_075_756_423_248_719_872_126, 35_814_341_567_146_293)
A2_BOX = Fraction(
    7_088_081_614_874_018_205_171_829_987_178,
    35_814_341_567_146_293,
)
HEAT_GAIN_LOWER = Fraction(4, 5)
SQRT_HORIZON_LOWER = Fraction(9, 10_000_000)
SCALAR_GATE_THRESHOLD = Fraction(1, 2)

SQRT_WITNESS_MARGIN = MINIMUM_HORIZON - SQRT_HORIZON_LOWER**2
MONOTONICITY_MARGIN = A0_BOX - 3 * MAXIMUM_HORIZON * A2_BOX
MINIMUM_J_LOWER = HEAT_GAIN_LOWER * SQRT_HORIZON_LOWER * (A0_BOX - MINIMUM_HORIZON * A2_BOX)
DOUBLED_GATE_MARGIN = 2 * MINIMUM_J_LOWER - 1

EXPECTED_SQRT_WITNESS_MARGIN = Fraction(533, 3_200_000_000_000_000)
EXPECTED_MONOTONICITY_MARGIN = Fraction(
    36_405_755_789_313_332_628_305_255_019_233,
    17_907_170_783_573_146_500_000_000,
)
EXPECTED_MINIMUM_J_LOWER = Fraction(
    48_163_243_247_895_907_565_425_926_085_006_411,
    25_467_976_225_526_252_800_000_000_000_000_000,
)
EXPECTED_DOUBLED_GATE_MARGIN = Fraction(
    35_429_255_135_132_781_165_425_926_085_006_411,
    12_733_988_112_763_126_400_000_000_000_000_000,
)

NONCLAIMS = (
    "no time slab is validated",
    "no entry into the B87 basin is proved",
    "no global continuation theorem for the datum is proved",
    "no arbitrary-data regularity theorem is proved",
    "no Clay Millennium problem solution is claimed",
)


def _digest(path: Path) -> Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class SourceLocks(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    b88b_digest: Digest
    b90_digest: Digest
    b90_review_digest: Digest

    @model_validator(mode="after")
    def locks_reviewed_sources(self) -> Self:
        observed = (self.b88b_digest, self.b90_digest, self.b90_review_digest)
        expected = (SOURCE_B88B_DIGEST, SOURCE_B90_DIGEST, SOURCE_B90_REVIEW_DIGEST)
        if observed != expected:
            raise ValueError("the reviewed B91 source packet changed")
        return self


class LadderLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    horizons: HorizonSchedule
    minimum_horizon: PositiveRational
    maximum_horizon: PositiveRational
    ladder_length: PositiveInteger

    @model_validator(mode="after")
    def reconstructs_frozen_ladder(self) -> Self:
        if (
            self.horizons,
            self.minimum_horizon,
            self.maximum_horizon,
            self.ladder_length,
        ) != (LADDER, MINIMUM_HORIZON, MAXIMUM_HORIZON, LADDER_LENGTH):
            raise ValueError("the frozen B90 slab ladder changed")
        return self


class ScalarMajorantLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    a0_box: PositiveRational
    a2_box: PositiveRational
    heat_gain_lower: PositiveRational
    sqrt_horizon_lower: PositiveRational
    sqrt_witness_margin: PositiveRational
    monotonicity_margin: PositiveRational
    scalar_gate_threshold: PositiveRational
    minimum_j_lower: PositiveRational
    doubled_gate_margin: PositiveRational

    @model_validator(mode="after")
    def reconstructs_exact_no_go(self) -> Self:
        expected = (
            A0_BOX,
            A2_BOX,
            HEAT_GAIN_LOWER,
            SQRT_HORIZON_LOWER,
            EXPECTED_SQRT_WITNESS_MARGIN,
            EXPECTED_MONOTONICITY_MARGIN,
            SCALAR_GATE_THRESHOLD,
            EXPECTED_MINIMUM_J_LOWER,
            EXPECTED_DOUBLED_GATE_MARGIN,
        )
        observed = (
            self.a0_box,
            self.a2_box,
            self.heat_gain_lower,
            self.sqrt_horizon_lower,
            self.sqrt_witness_margin,
            self.monotonicity_margin,
            self.scalar_gate_threshold,
            self.minimum_j_lower,
            self.doubled_gate_margin,
        )
        if observed != expected:
            raise ValueError("the exact B91 scalar-majorant witness changed")
        if not (
            SQRT_WITNESS_MARGIN == EXPECTED_SQRT_WITNESS_MARGIN > 0
            and MONOTONICITY_MARGIN == EXPECTED_MONOTONICITY_MARGIN > 0
            and MINIMUM_J_LOWER == EXPECTED_MINIMUM_J_LOWER > SCALAR_GATE_THRESHOLD
            and DOUBLED_GATE_MARGIN == EXPECTED_DOUBLED_GATE_MARGIN > 0
        ):
            raise ValueError("the scalar heat-Wiener gate is not excluded")
        return self


class ScopeLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    nondecreasing_scalar_majorant_fails_every_ladder_horizon: Literal[True]
    true_linearized_propagator_lower_bound_claimed: Literal[False]
    all_time_dependent_scalar_weights_excluded: Literal[False]
    decreasing_radius_or_mode_resolution_required_next: Literal[True]
    nonclaims: tuple[ScopeStatement, ...]

    @model_validator(mode="after")
    def freezes_truth_boundary(self) -> Self:
        if self.nonclaims != NONCLAIMS:
            raise ValueError("the B91 truth boundary changed")
        return self


class ScalarWienerLadderNoGoCertificate(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    schema_version: Literal["b91-scalar-wiener-ladder-no-go-v1"]
    sources: SourceLocks
    ladder: LadderLedger
    majorant: ScalarMajorantLedger
    scope: ScopeLedger


def _certificate() -> ScalarWienerLadderNoGoCertificate:
    return ScalarWienerLadderNoGoCertificate(
        schema_version=SCHEMA_VERSION,
        sources=SourceLocks(
            b88b_digest=_digest(SOURCE_B88B_PATH),
            b90_digest=_digest(SOURCE_B90_PATH),
            b90_review_digest=_digest(SOURCE_B90_REVIEW_PATH),
        ),
        ladder=LadderLedger(
            horizons=LADDER,
            minimum_horizon=MINIMUM_HORIZON,
            maximum_horizon=MAXIMUM_HORIZON,
            ladder_length=LADDER_LENGTH,
        ),
        majorant=ScalarMajorantLedger(
            a0_box=A0_BOX,
            a2_box=A2_BOX,
            heat_gain_lower=HEAT_GAIN_LOWER,
            sqrt_horizon_lower=SQRT_HORIZON_LOWER,
            sqrt_witness_margin=SQRT_WITNESS_MARGIN,
            monotonicity_margin=MONOTONICITY_MARGIN,
            scalar_gate_threshold=SCALAR_GATE_THRESHOLD,
            minimum_j_lower=MINIMUM_J_LOWER,
            doubled_gate_margin=DOUBLED_GATE_MARGIN,
        ),
        scope=ScopeLedger(
            nondecreasing_scalar_majorant_fails_every_ladder_horizon=True,
            true_linearized_propagator_lower_bound_claimed=False,
            all_time_dependent_scalar_weights_excluded=False,
            decreasing_radius_or_mode_resolution_required_next=True,
            nonclaims=NONCLAIMS,
        ),
    )


def test_exact_witness_excludes_every_scalar_ladder_gate() -> None:
    certificate = _certificate()
    assert certificate.majorant.minimum_j_lower > SCALAR_GATE_THRESHOLD
    assert all(horizon >= MINIMUM_HORIZON for horizon in certificate.ladder.horizons)
    assert certificate.majorant.monotonicity_margin > 0
    assert certificate.scope.nondecreasing_scalar_majorant_fails_every_ladder_horizon
    assert not certificate.scope.all_time_dependent_scalar_weights_excluded


def test_source_or_witness_forgery_is_rejected() -> None:
    certificate = _certificate()
    with pytest.raises(ValidationError, match="reviewed B91 source packet"):
        SourceLocks(
            b88b_digest="0" * 64,
            b90_digest=certificate.sources.b90_digest,
            b90_review_digest=certificate.sources.b90_review_digest,
        )
    with pytest.raises(ValidationError, match="exact B91 scalar-majorant witness"):
        ScalarMajorantLedger(
            a0_box=certificate.majorant.a0_box,
            a2_box=certificate.majorant.a2_box,
            heat_gain_lower=certificate.majorant.heat_gain_lower,
            sqrt_horizon_lower=certificate.majorant.sqrt_horizon_lower,
            sqrt_witness_margin=certificate.majorant.sqrt_witness_margin,
            monotonicity_margin=certificate.majorant.monotonicity_margin,
            scalar_gate_threshold=certificate.majorant.scalar_gate_threshold,
            minimum_j_lower=certificate.majorant.minimum_j_lower + Fraction(1),
            doubled_gate_margin=certificate.majorant.doubled_gate_margin,
        )


def test_proof_records_exact_scope_and_replay_boundary() -> None:
    proof = PROOF_PATH.read_text()
    for statement in (
        "48163243247895907565425926085006411",
        "nondecreasing scalar absolute heat-Wiener cross",
        "decreasing analytic radius",
        "no time slab",
        "no Clay Millennium problem solution",
    ):
        assert statement in proof
