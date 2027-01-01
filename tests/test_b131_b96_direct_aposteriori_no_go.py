from __future__ import annotations

import hashlib
import re
import sys
from fractions import Fraction
from functools import cache
from math import isqrt
from pathlib import Path
from typing import Annotated, Literal, Self

import pytest
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
TEST_ROOT = REPOSITORY_ROOT / "tests"
if str(TEST_ROOT) not in sys.path:
    sys.path.insert(0, str(TEST_ROOT))

import test_b96_first_picard_entry_frontier as b96  # noqa: E402
import test_b116_first_picard_defect_support as b116  # noqa: E402

type Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
type NonemptyText = Annotated[str, Field(min_length=1)]
type NonnegativeInteger = Annotated[int, Field(ge=0)]
type PositiveInteger = Annotated[int, Field(gt=0)]
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type Rational = Fraction
type Mode = tuple[int, int, int]
type ScalarPart = tuple[Fraction, Fraction]
type ModelPayload = dict[str, object]
type SourceLockPair = tuple[str, Digest]

SCHEMA_VERSION: Literal["b131-b96-direct-aposteriori-no-go-v1"] = (
    "b131-b96-direct-aposteriori-no-go-v1"
)
T3 = Fraction(3, 10_000_000)
T35 = Fraction(7, 20_000_000)
T4 = Fraction(1, 2_500_000)
T6 = Fraction(1, 1_000_000)
TIMES: tuple[tuple[str, Rational], ...] = (
    ("T3", T3),
    ("T35", T35),
    ("T4", T4),
    ("T6", T6),
)
WITNESS_MODE: Mode = (-13_182, 4_394, 0)
WITNESS_COMPONENT_INDEX: Literal[1] = 1
WITNESS_PART_INDEX: Literal[0] = 0
FREQUENCY_LOWER = 13_895
EXPECTED_DERIVATIVE = Fraction(
    317567791723065451120608910924649622250425815467529388329678589659564560,
    287056854030857487206370291573234690672439230339,
)
EXPECTED_SECOND_DERIVATIVE_CAP = Fraction(
    2480043713740395821454265290508820980698002941001189139915199484826306471146204541225014510159534098308149,
    2104118843938628696106461848095439602831428453683664011165670192871093750,
)
EXPECTED_DELTA = Fraction(
    9005911248344537729911556292492555397763563089358165333998355658258769387475582673144531250000,
    19190142527804610361730773754506125021331838869831686562839504434249981797672042421859465941152516919089,
)
EXPECTED_CENTER_ROW_DIGEST: Digest = (
    "8b759e627c30a8fe8eff72c9475bd7574d891d53155c886396dbccbf2611f63d"
)
EXPECTED_DEFECT_ROW_DIGEST: Digest = (
    "c9b7e9e2c0f59518f082996f07f041137b215c4c2c84bafbb801ecece5a8114b"
)
EXPECTED_MATHEMATICAL_DIGEST: Digest = (
    "b40409f8fefdea6b09d8c1fe025c76403e10c42f6635b7086e96948ade3f70ec"
)
ORIGINAL_REPORT_DIGEST: Digest = "1f2847cd011d7f8a72fd983872a20aec877bd4f67643e81d573ae9ff6d9c0b07"
ORIGINAL_REPLAY_DIGEST: Digest = "f515a55f60295b0171dd67073736fc49f21fb46785eeac88145bd5dfc3c58811"
ORIGINAL_REVIEW_DIGEST: Digest = "82e937c6875a5c79cf842a92c99ad6d4ff7d31138c21709358fed99994a6a324"

SOURCE_LOCKS: tuple[SourceLockPair, ...] = (
    (
        "proofs/b131-b96-direct-aposteriori-no-go.md",
        "714faa1c0394d1d355839c61ad5c0a8323c85e1b2dc318063b1e36ddac5555d0",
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
        "proofs/b116-first-picard-defect-support.md",
        "eac96beaf6cb8adc5c1e5d337240041ba5c3d78ceef5bcfdd9423d9494dbd266",
    ),
    (
        "tests/test_b116_first_picard_defect_support.py",
        "983b1d4bb77d29c5493b0e69dd880f835385a98f1a0ca9f381a21a0da13e370d",
    ),
    (
        "research/b128-aposteriori-strong-solution-audit.md",
        "caec9ac18a4a2a6fc19f28f223248091e5258b1c01cae62e2923f0408597676a",
    ),
)

NONCLAIMS: tuple[NonemptyText, ...] = (
    "no existence, nonexistence, regularity, singularity, or blow-up claim for Navier--Stokes",
    "no B95 endpoint enclosure or continuation claim",
    "no no-go for a higher-order or validated numerical center",
    "no rigorous enclosure or promotion of the floating quadrature table",
    "no classification of the distinct B125 projected center c2",
    "no arbitrary-data or Clay claim",
)


class FrozenModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)


class SourceLock(FrozenModel):
    relative_path: NonemptyText
    sha256: Digest


class SourceLedger(FrozenModel):
    locks: tuple[SourceLock, ...]
    lock_count: PositiveInteger
    lock_digest: Digest

    @model_validator(mode="after")
    def reconstructs_locks(self) -> Self:
        pairs = tuple((lock.relative_path, lock.sha256) for lock in self.locks)
        if pairs != SOURCE_LOCKS:
            raise ValueError("the ordered B131 source locks drifted")
        if self.lock_count != len(SOURCE_LOCKS):
            raise ValueError("the B131 source-lock count drifted")
        if self.lock_digest != _source_lock_digest(self.locks):
            raise ValueError("the B131 source-lock digest drifted")
        return self


class FieldLedger(FrozenModel):
    launch_rows: PositiveInteger
    rate_groups: PositiveInteger
    heat_rows: PositiveInteger
    correction_rows: PositiveInteger
    center_rows: PositiveInteger
    center_spatial_modes: PositiveInteger
    center_row_digest: Digest
    defect_rows: PositiveInteger
    defect_spatial_modes: PositiveInteger
    defect_row_digest: Digest

    @model_validator(mode="after")
    def matches_frozen_fields(self) -> Self:
        expected = (
            44,
            630,
            44,
            1_092,
            1_128,
            658,
            EXPECTED_CENTER_ROW_DIGEST,
            246_460,
            48_828,
            EXPECTED_DEFECT_ROW_DIGEST,
        )
        if (
            self.launch_rows,
            self.rate_groups,
            self.heat_rows,
            self.correction_rows,
            self.center_rows,
            self.center_spatial_modes,
            self.center_row_digest,
            self.defect_rows,
            self.defect_spatial_modes,
            self.defect_row_digest,
        ) != expected:
            raise ValueError("the exact B96/B116 field ledger drifted")
        return self


class WitnessLedger(FrozenModel):
    residual_sign: Literal[-1]
    norm_is_sign_invariant: Literal[True]
    mode: Mode
    component_index: Literal[1]
    part_index: Literal[0]
    channel_row_count: PositiveInteger
    value_at_zero: Rational
    derivative_at_zero: PositiveRational
    second_derivative_cap_t3: PositiveRational
    delta: PositiveRational
    mode_squared: PositiveInteger
    frequency_lower: PositiveInteger
    frequency_lower_squared: PositiveInteger
    next_frequency_squared: PositiveInteger
    e1_lower_t3: PositiveRational

    @model_validator(mode="after")
    def proves_the_single_channel_bound(self) -> Self:
        if self.mode != WITNESS_MODE:
            raise ValueError("the fixed residual witness mode drifted")
        if self.channel_row_count != 22:
            raise ValueError("the fixed scalar channel no longer has 22 rows")
        if self.value_at_zero != 0:
            raise ValueError("the exact scalar cancellation f(0)=0 drifted")
        if self.derivative_at_zero != EXPECTED_DERIVATIVE:
            raise ValueError("the exact positive derivative A drifted")
        if self.second_derivative_cap_t3 != EXPECTED_SECOND_DERIVATIVE_CAP:
            raise ValueError("the exact second-derivative cap M drifted")
        if self.delta != self.derivative_at_zero / (2 * self.second_derivative_cap_t3):
            raise ValueError("delta is no longer A/(2M)")
        if self.delta != EXPECTED_DELTA or not 0 < self.delta < Fraction(1, 10**9) < T3:
            raise ValueError("the directed delta chain drifted")
        if self.mode_squared != sum(coordinate**2 for coordinate in self.mode):
            raise ValueError("the witness frequency square drifted")
        if self.frequency_lower_squared != self.frequency_lower**2:
            raise ValueError("the lower frequency square drifted")
        if self.next_frequency_squared != (self.frequency_lower + 1) ** 2:
            raise ValueError("the upper frequency square drifted")
        if not self.frequency_lower_squared < self.mode_squared < self.next_frequency_squared:
            raise ValueError("the strict integer frequency bracket drifted")
        expected_e1 = self.frequency_lower * self.derivative_at_zero * self.delta**2 / 4
        if self.e1_lower_t3 != expected_e1 or not self.e1_lower_t3 > 1:
            raise ValueError("the exact DR1 residual lower bound no longer exceeds one")
        return self


class EndpointLedger(FrozenModel):
    name: NonemptyText
    horizon: PositiveRational
    beta1_lower: PositiveInteger
    residual_lower: PositiveRational
    dr1_threshold_upper: PositiveRational
    dr1_fails: Literal[True]

    @model_validator(mode="after")
    def proves_the_endpoint_failure(self) -> Self:
        expected_times = dict(TIMES)
        if expected_times.get(self.name) != self.horizon:
            raise ValueError("an endpoint time drifted")
        if not 4 * self.horizon - 8 * self.horizon**2 > 3 * self.horizon:
            raise ValueError("the exact shear I4 lower bound drifted")
        expected_beta = Fraction(81 * 10**12, 4) * self.horizon
        if expected_beta.denominator != 1 or self.beta1_lower != expected_beta.numerator:
            raise ValueError("an exact beta1 lower bound drifted")
        if not self.horizon >= T3 or not 27 * self.horizon > Fraction(1, 20**4):
            raise ValueError("the all-endpoint DR1 time comparison drifted")
        if self.dr1_threshold_upper != Fraction(1, 50):
            raise ValueError("the DR1 threshold upper proxy drifted")
        if not self.residual_lower > 1 > self.dr1_threshold_upper:
            raise ValueError("the strict DR1 failure chain drifted")
        return self


class DR1Ledger(FrozenModel):
    haar_power_lower: PositiveRational
    k_n_lower: PositiveRational
    g3_n_lower: PositiveRational
    endpoints: tuple[EndpointLedger, EndpointLedger, EndpointLedger, EndpointLedger]

    @model_validator(mode="after")
    def proves_normalization_and_all_endpoints(self) -> Self:
        if self.haar_power_lower != Fraction(72, 5):
            raise ValueError("the elementary normalized-Haar power lower bound drifted")
        if self.k_n_lower != 72 * self.haar_power_lower or not self.k_n_lower > 1_000:
            raise ValueError("the normalized DR1 quadratic constant lower bound drifted")
        if self.g3_n_lower != Fraction(219, 500) * self.haar_power_lower:
            raise ValueError("the normalized MP3 G3 lower proxy drifted")
        if not self.g3_n_lower > 6:
            raise ValueError("the strict G3_N>6 comparison drifted")
        if tuple(endpoint.name for endpoint in self.endpoints) != tuple(name for name, _ in TIMES):
            raise ValueError("the predeclared endpoint order drifted")
        return self


class MP3Ledger(FrozenModel):
    epsilon3_integral_lower: PositiveRational
    control_at_delta_lower_proxy: PositiveRational
    reciprocal_upper_proxy: PositiveRational
    blowup_delay_upper: PositiveRational
    blowup_time_upper: PositiveRational
    equality_control_blows_up_before_t3: Literal[True]
    finite_supersolution_excluded_through_t3: Literal[True]

    @model_validator(mode="after")
    def proves_the_equality_control_obstruction(self) -> Self:
        e1_lower = FREQUENCY_LOWER * EXPECTED_DERIVATIVE * EXPECTED_DELTA**2 / 4
        expected_epsilon3 = FREQUENCY_LOWER**2 * e1_lower
        if self.epsilon3_integral_lower != expected_epsilon3:
            raise ValueError("the exact H3 residual integral lower bound drifted")
        if not self.epsilon3_integral_lower > FREQUENCY_LOWER**2:
            raise ValueError("the H3 lower bound no longer exceeds L squared")
        if self.control_at_delta_lower_proxy != self.epsilon3_integral_lower / 2:
            raise ValueError("the integrating-factor control lower proxy drifted")
        if not self.control_at_delta_lower_proxy > Fraction(FREQUENCY_LOWER**2, 2):
            raise ValueError("the control lower proxy no longer exceeds L squared over two")
        if self.reciprocal_upper_proxy != Fraction(1, 3 * FREQUENCY_LOWER**2):
            raise ValueError("the MP3 reciprocal upper proxy drifted")
        if not self.reciprocal_upper_proxy < Fraction(1, 2):
            raise ValueError("the logarithm comparison domain drifted")
        if self.blowup_delay_upper != 2 * self.reciprocal_upper_proxy:
            raise ValueError("the MP3 blow-up delay upper bound drifted")
        expected_time = Fraction(1, 10**9) + self.blowup_delay_upper
        if self.blowup_time_upper != expected_time:
            raise ValueError("the MP3 blow-up time upper bound drifted")
        if self.blowup_time_upper != Fraction(103_168_523, 23_168_523_000_000_000):
            raise ValueError("the reduced MP3 blow-up Fraction drifted")
        if not self.blowup_time_upper < T3:
            raise ValueError("the MP3 equality control no longer blows up before T3")
        return self


class ProvenanceLedger(FrozenModel):
    original_report_sha256: Digest
    original_replay_sha256: Digest
    original_review_sha256: Digest
    floating_quadrature_promoted: Literal[False]
    pde_time_stepper_used: Literal[False]

    @model_validator(mode="after")
    def matches_independent_review(self) -> Self:
        if (
            self.original_report_sha256,
            self.original_replay_sha256,
            self.original_review_sha256,
        ) != (ORIGINAL_REPORT_DIGEST, ORIGINAL_REPLAY_DIGEST, ORIGINAL_REVIEW_DIGEST):
            raise ValueError("the independently reviewed scratch provenance drifted")
        return self


class B131Facts(FrozenModel):
    fields: FieldLedger
    witness: WitnessLedger
    dr1: DR1Ledger
    mp3: MP3Ledger
    provenance: ProvenanceLedger
    theorem_classification: Literal[
        "first-Picard center fails DR1 and MP3 with B128 frozen constants"
    ]
    b125_c2_classification: Literal["UNDECIDED"]
    nonclaims: tuple[NonemptyText, ...]

    @model_validator(mode="after")
    def preserves_truth_boundary(self) -> Self:
        if self.nonclaims != NONCLAIMS:
            raise ValueError("the B131 truth boundary drifted")
        residual_lower = self.witness.e1_lower_t3
        if any(endpoint.residual_lower != residual_lower for endpoint in self.dr1.endpoints):
            raise ValueError("the monotone residual lower bound was not carried to every endpoint")
        return self


class B131Certificate(FrozenModel):
    schema_version: Literal["b131-b96-direct-aposteriori-no-go-v1"]
    sources: SourceLedger
    facts: B131Facts
    mathematical_digest: Digest

    @model_validator(mode="after")
    def reconstructs_mathematical_digest(self) -> Self:
        actual = _mathematical_digest(self.facts)
        if self.mathematical_digest != actual:
            raise ValueError("the B131 mathematical digest does not reconstruct")
        if self.mathematical_digest != EXPECTED_MATHEMATICAL_DIGEST:
            raise ValueError("the frozen B131 mathematical digest drifted")
        return self


def _sha256(path: Path) -> Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _source_lock_digest(locks: tuple[SourceLock, ...]) -> Digest:
    digest = hashlib.sha256()
    for lock in locks:
        digest.update(lock.relative_path.encode())
        digest.update(b"\x00")
        digest.update(lock.sha256.encode())
        digest.update(b"\n")
    return digest.hexdigest()


def _mathematical_digest(facts: B131Facts) -> Digest:
    return hashlib.sha256(facts.model_dump_json().encode()).hexdigest()


def _scalar_part(component: ScalarPart, part_index: Literal[0]) -> Rational:
    return component[part_index]


def _fixed_channel_rows(field: b116.SymbolicField) -> tuple[tuple[int, int, Rational], ...]:
    rows: list[tuple[int, int, Rational]] = []
    for (mode, rate, degree), vector in field.items():
        if mode != WITNESS_MODE:
            continue
        coefficient = _scalar_part(vector[WITNESS_COMPONENT_INDEX], WITNESS_PART_INDEX)
        rows.append((rate, degree, coefficient))
    return tuple(sorted(rows))


def _value_at_zero(rows: tuple[tuple[int, int, Rational], ...]) -> Rational:
    return sum((coefficient for _, degree, coefficient in rows if degree == 0), Fraction())


def _derivative_at_zero(rows: tuple[tuple[int, int, Rational], ...]) -> Rational:
    result = Fraction()
    for rate, degree, coefficient in rows:
        if degree == 0:
            result -= rate * coefficient
        elif degree == 1:
            result += coefficient
        elif degree != 2:
            raise ValueError(f"unexpected fixed-channel time degree {degree}")
    return result


def _second_derivative_cap(
    rows: tuple[tuple[int, int, Rational], ...], horizon: Rational
) -> Rational:
    cap = Fraction()
    for rate, degree, coefficient in rows:
        magnitude = abs(coefficient)
        if degree == 0:
            cap += magnitude * rate**2
        elif degree == 1:
            cap += magnitude * (2 * rate + rate**2 * horizon)
        elif degree == 2:
            cap += magnitude * (2 + 4 * rate * horizon + rate**2 * horizon**2)
        else:
            raise ValueError(f"unexpected fixed-channel time degree {degree}")
    return cap


def _build_sources() -> SourceLedger:
    locks = tuple(SourceLock(relative_path=path, sha256=digest) for path, digest in SOURCE_LOCKS)
    for lock in locks:
        actual = _sha256(REPOSITORY_ROOT / lock.relative_path)
        if actual != lock.sha256:
            raise ValueError(f"source hash drift for {lock.relative_path}: {actual}")
    return SourceLedger(locks=locks, lock_count=len(locks), lock_digest=_source_lock_digest(locks))


@cache
def _build_facts() -> B131Facts:
    launch = b96._launch()
    groups = b96._active_rate_groups(launch)
    heat, correction, center = b116._symbolic_center(launch, groups)
    defect = b116._field_add(
        b116._field_add(b116._bilinear(heat, correction), b116._bilinear(correction, heat)),
        b116._bilinear(correction, correction),
    )
    fields = FieldLedger(
        launch_rows=len(launch),
        rate_groups=len(groups),
        heat_rows=len(heat),
        correction_rows=len(correction),
        center_rows=len(center),
        center_spatial_modes=len({mode for mode, _, _ in center}),
        center_row_digest=b116._row_digest(center),
        defect_rows=len(defect),
        defect_spatial_modes=len({mode for mode, _, _ in defect}),
        defect_row_digest=b116._row_digest(defect),
    )
    rows = _fixed_channel_rows(defect)
    derivative = _derivative_at_zero(rows)
    second_cap = _second_derivative_cap(rows, T3)
    delta = derivative / (2 * second_cap)
    mode_squared = sum(coordinate**2 for coordinate in WITNESS_MODE)
    frequency_lower = isqrt(mode_squared)
    e1_lower = frequency_lower * derivative * delta**2 / 4
    witness = WitnessLedger(
        residual_sign=-1,
        norm_is_sign_invariant=True,
        mode=WITNESS_MODE,
        component_index=WITNESS_COMPONENT_INDEX,
        part_index=WITNESS_PART_INDEX,
        channel_row_count=len(rows),
        value_at_zero=_value_at_zero(rows),
        derivative_at_zero=derivative,
        second_derivative_cap_t3=second_cap,
        delta=delta,
        mode_squared=mode_squared,
        frequency_lower=frequency_lower,
        frequency_lower_squared=frequency_lower**2,
        next_frequency_squared=(frequency_lower + 1) ** 2,
        e1_lower_t3=e1_lower,
    )
    endpoints = tuple(
        EndpointLedger(
            name=name,
            horizon=horizon,
            beta1_lower=int(Fraction(81 * 10**12, 4) * horizon),
            residual_lower=e1_lower,
            dr1_threshold_upper=Fraction(1, 50),
            dr1_fails=True,
        )
        for name, horizon in TIMES
    )
    if len(endpoints) != 4:
        raise ValueError("the predeclared endpoint census drifted")
    dr1 = DR1Ledger(
        haar_power_lower=Fraction(72, 5),
        k_n_lower=Fraction(72 * 72, 5),
        g3_n_lower=Fraction(219 * 72, 500 * 5),
        endpoints=endpoints,
    )
    epsilon3_lower = frequency_lower**2 * e1_lower
    reciprocal_upper = Fraction(1, 3 * frequency_lower**2)
    mp3 = MP3Ledger(
        epsilon3_integral_lower=epsilon3_lower,
        control_at_delta_lower_proxy=epsilon3_lower / 2,
        reciprocal_upper_proxy=reciprocal_upper,
        blowup_delay_upper=2 * reciprocal_upper,
        blowup_time_upper=Fraction(1, 10**9) + 2 * reciprocal_upper,
        equality_control_blows_up_before_t3=True,
        finite_supersolution_excluded_through_t3=True,
    )
    provenance = ProvenanceLedger(
        original_report_sha256=ORIGINAL_REPORT_DIGEST,
        original_replay_sha256=ORIGINAL_REPLAY_DIGEST,
        original_review_sha256=ORIGINAL_REVIEW_DIGEST,
        floating_quadrature_promoted=False,
        pde_time_stepper_used=False,
    )
    return B131Facts(
        fields=fields,
        witness=witness,
        dr1=dr1,
        mp3=mp3,
        provenance=provenance,
        theorem_classification=("first-Picard center fails DR1 and MP3 with B128 frozen constants"),
        b125_c2_classification="UNDECIDED",
        nonclaims=NONCLAIMS,
    )


@cache
def _build_certificate() -> B131Certificate:
    facts = _build_facts()
    return B131Certificate(
        schema_version=SCHEMA_VERSION,
        sources=_build_sources(),
        facts=facts,
        mathematical_digest=_mathematical_digest(facts),
    )


def _validate_mutated_facts(facts: B131Facts) -> None:
    certificate = _build_certificate()
    payload: ModelPayload = certificate.model_dump()
    payload["facts"] = facts.model_dump()
    with pytest.raises(ValidationError):
        B131Certificate.model_validate(payload)


def _code_fence_equation_labels(proof: str) -> tuple[int, ...]:
    in_code_fence = False
    labels: list[int] = []
    for line in proof.splitlines():
        if line.startswith("```"):
            in_code_fence = not in_code_fence
        elif in_code_fence:
            match = re.search(r"\s{2,}\((\d+)\)\s*$", line)
            if match is not None:
                labels.append(int(match.group(1)))
    return tuple(labels)


def test_exact_certificate_reconstructs() -> None:
    certificate = _build_certificate()
    assert certificate.mathematical_digest == EXPECTED_MATHEMATICAL_DIGEST
    assert certificate.facts.witness.e1_lower_t3 > 1
    assert certificate.facts.mp3.blowup_time_upper < T3


def test_certificate_schema_roundtrip_and_frozen_boundary() -> None:
    certificate = _build_certificate()
    assert B131Certificate.model_validate_json(certificate.model_dump_json()) == certificate
    assert B131Certificate.model_json_schema()["additionalProperties"] is False
    with pytest.raises(ValidationError):
        B131Certificate.model_validate({**certificate.model_dump(), "unexpected": True})
    with pytest.raises(ValidationError):
        certificate.schema_version = SCHEMA_VERSION  # type: ignore[misc]


def test_proof_lock_truth_boundary_and_unique_equation_labels() -> None:
    proof_path = REPOSITORY_ROOT / SOURCE_LOCKS[0][0]
    proof = proof_path.read_text()
    required_phrases = (
        "does **not** pass either of the two B128 a posteriori routes tested here",
        "This is a no-go for using the **first-Picard center with these frozen sufficient",
        "r_v := v_t-Delta v-Q(v,v)",
        "No repository file was edited.",
    )
    assert all(phrase in proof for phrase in required_phrases[:-1])
    assert required_phrases[-1] not in proof
    labels = _code_fence_equation_labels(proof)
    assert labels == tuple(range(1, 12))
    assert len(labels) == len(set(labels))


def test_mutation_residual_sign_is_rejected() -> None:
    facts = _build_facts()
    witness = facts.witness.model_copy(update={"residual_sign": 1})
    _validate_mutated_facts(facts.model_copy(update={"witness": witness}))


def test_mutation_fixed_channel_cancellation_is_rejected() -> None:
    facts = _build_facts()
    witness = facts.witness.model_copy(update={"value_at_zero": Fraction(1)})
    _validate_mutated_facts(facts.model_copy(update={"witness": witness}))


def test_mutation_second_derivative_cap_is_rejected() -> None:
    facts = _build_facts()
    witness = facts.witness.model_copy(
        update={"second_derivative_cap_t3": facts.witness.second_derivative_cap_t3 - 1}
    )
    _validate_mutated_facts(facts.model_copy(update={"witness": witness}))


def test_mutation_frequency_weight_is_rejected() -> None:
    facts = _build_facts()
    witness = facts.witness.model_copy(update={"frequency_lower": FREQUENCY_LOWER + 1})
    _validate_mutated_facts(facts.model_copy(update={"witness": witness}))


def test_mutation_normalization_direction_is_rejected() -> None:
    facts = _build_facts()
    dr1 = facts.dr1.model_copy(update={"haar_power_lower": Fraction(5, 72)})
    _validate_mutated_facts(facts.model_copy(update={"dr1": dr1}))


def test_mutation_dr1_threshold_direction_is_rejected() -> None:
    facts = _build_facts()
    first = facts.dr1.endpoints[0].model_copy(update={"dr1_threshold_upper": Fraction(50)})
    endpoints = (first, *facts.dr1.endpoints[1:])
    dr1 = facts.dr1.model_copy(update={"endpoints": endpoints})
    _validate_mutated_facts(facts.model_copy(update={"dr1": dr1}))


def test_mutation_mp3_comparison_direction_is_rejected() -> None:
    facts = _build_facts()
    mp3 = facts.mp3.model_copy(update={"blowup_time_upper": T3})
    _validate_mutated_facts(facts.model_copy(update={"mp3": mp3}))


def test_mutation_b125_separation_is_rejected() -> None:
    facts = _build_facts().model_copy(update={"b125_c2_classification": "RIGOROUS FAIL"})
    _validate_mutated_facts(facts)


def test_mutation_source_lock_is_rejected() -> None:
    certificate = _build_certificate()
    first = certificate.sources.locks[0].model_copy(update={"sha256": "0" * 64})
    sources = certificate.sources.model_copy(
        update={"locks": (first, *certificate.sources.locks[1:])}
    )
    payload: ModelPayload = certificate.model_dump()
    payload["sources"] = sources.model_dump()
    with pytest.raises(ValidationError):
        B131Certificate.model_validate(payload)


def test_mutation_mathematical_digest_is_rejected() -> None:
    certificate = _build_certificate()
    payload: ModelPayload = certificate.model_dump()
    payload["mathematical_digest"] = "0" * 64
    with pytest.raises(ValidationError):
        B131Certificate.model_validate(payload)
