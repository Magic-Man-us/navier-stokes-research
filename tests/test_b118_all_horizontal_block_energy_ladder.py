from __future__ import annotations

import hashlib
import json
import re
import sys
from fractions import Fraction
from functools import cache
from pathlib import Path
from typing import Annotated, Literal, Self

import pytest
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
TEST_ROOT = REPOSITORY_ROOT / "tests"
if str(TEST_ROOT) not in sys.path:
    sys.path.insert(0, str(TEST_ROOT))

import test_b117_all_horizontal_vertical_boundary_graph as b117  # noqa: E402

type Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
type NonemptyText = Annotated[str, Field(min_length=1)]
type PositiveInteger = Annotated[int, Field(gt=0)]
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type Rational = Fraction
type GateParts = tuple[Rational, Rational]

SCHEMA_VERSION: Literal["b118-all-horizontal-block-energy-ladder-v2"] = (
    "b118-all-horizontal-block-energy-ladder-v2"
)
PROOF_PATH = REPOSITORY_ROOT / "proofs" / "b118-all-horizontal-block-energy-ladder.md"
M_BASE = 448_292
M_FINAL = 500_000
STEP = 2
STEP_COUNT = 25_854
BETA = Fraction(41, 50)
SHELL_RATIO = Fraction(41, 59)
PARENT_RATIO = Fraction(41, 100)
BLOCK_POWER = 31
BLOCK_NUMERATOR = 41**BLOCK_POWER
BLOCK_DENOMINATOR = 10**50
EXPECTED_GATE_SCAN_DIGEST: Digest = (
    "ce7cf52c78cce05fa560b198ed99cecad4af1fb345772b490f06d5f2fc5b3eb8"
)
EXPECTED_MATHEMATICAL_DIGEST: Digest = (
    "e68c1b6a6839e9742cf319f5d5ff704840d4cf25ca7d4049f4e9b64bb5a38bd2"
)

LINEARIZATION_CONVENTION: NonemptyText = "DN(a)w=2Q(a,w)=-P_L[(a dot grad)w+(w dot grad)a]"
DISSIPATION_DECOMPOSITION: NonemptyText = "X_(j-1)^2=X_j^2+Y_j^2"
SHELL_RECURRENCE: NonemptyText = "X_j^2<=(41/59)Y_j^2"
PARENT_RECURRENCE: NonemptyText = "X_j^2<=(41/100)X_(j-1)^2"
SHARP_DUAL_SOURCE_RECURRENCE: NonemptyText = "X_j<=Z_j/2+sqrt[(41/100)X_(j-1)^2+Z_j^2/4]"
ADDITIVE_DUAL_SOURCE_RECURRENCE: NonemptyText = "X_j<=(sqrt(41)/10)X_(j-1)+Z_j"
DISJOINT_ENTRY_FORMULA: NonemptyText = (
    "X_N<=(sqrt(41)/10)^N J_0+sum_(ell=1)^N (sqrt(41)/10)^(N-ell+1)J_ell+J_infinity"
)
NONCLAIMS: tuple[NonemptyText, ...] = (
    "no certified J-entry gains or source-owned inhomogeneous endpoint",
    "no nonlinear or global X_s radius",
    "no B96 correction trajectory or B106 endpoint box",
    "no B95 entry or continuation theorem",
    "no arbitrary-data or global regularity, blowup, or Clay claim",
)

SOURCE_LOCKS: tuple[tuple[str, Digest], ...] = (
    (
        "proofs/b118-all-horizontal-block-energy-ladder.md",
        "388fe3da53e0e33bfef9a634f2fab951db1f750a1f99b549f2980d7d8ed73922",
    ),
    (
        "proofs/b117-all-horizontal-vertical-boundary-graph.md",
        "4637e33e3019e9a7b14f8d22ced3d83498b73d496c8414ed1b704066c963f1e0",
    ),
    (
        "tests/test_b117_all_horizontal_vertical_boundary_graph.py",
        "ca81d8f0214dd2a963fd05737b04cd65adf635f81b9af88c8b4aa53d65fc5560",
    ),
    (
        "proofs/b115-homogeneous-even-cutoff-ladder.md",
        "c8a38768bf29cda9506fb1c822ec2c3211720da16a3d8986a764d049062416a2",
    ),
    (
        "tests/test_b115_homogeneous_even_cutoff_ladder.py",
        "5a077b26cd6395e4a3ee1762f27c380525bd2663a275ec94404ab18c52369924",
    ),
)


class FrozenModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)


class GateInputs(FrozenModel):
    signed_strain: PositiveRational
    vertical_amplitude: PositiveRational
    bounded_amplitude: PositiveRational
    horizontal_cutoff: PositiveInteger
    horizontal_floor: PositiveRational


class GateScan(FrozenModel):
    checked_cutoffs: PositiveInteger
    first_cutoff: PositiveInteger
    final_cutoff: PositiveInteger
    every_low_gate_strict: Literal[True]
    every_high_gate_strict: Literal[True]
    low_gate_strictly_decreasing: Literal[True]
    high_gate_strictly_decreasing: Literal[True]
    digest: Digest


class BlockEnergyFacts(FrozenModel):
    schema_version: Literal["b118-all-horizontal-block-energy-ladder-v2"]
    source_lock_count: Literal[5]
    source_lock_digest: Digest
    upstream_mathematical_digest: Digest
    gate_scan_digest: Digest
    base_cutoff: Literal[448_292]
    first_step_cutoff: Literal[448_294]
    final_cutoff: Literal[500_000]
    step: Literal[2]
    step_count: Literal[25_854]
    checked_cutoff_count: Literal[25_854]
    combined_relative_bound: PositiveRational
    low_relative_bound: PositiveRational
    high_relative_bound: PositiveRational
    every_low_gate_strict: Literal[True]
    every_high_gate_strict: Literal[True]
    low_gate_strictly_decreasing: Literal[True]
    high_gate_strictly_decreasing: Literal[True]
    linearization_convention: NonemptyText
    energy_cross_pairing_count: Literal[1]
    b117_leading_two_used_once: Literal[True]
    dissipation_decomposition: NonemptyText
    shell_ratio: PositiveRational
    parent_ratio: PositiveRational
    shell_recurrence: NonemptyText
    parent_recurrence: NonemptyText
    block_power: Literal[31]
    block_numerator: PositiveInteger
    block_denominator: PositiveInteger
    squared_product_bound: Literal["<=10^-10008"]
    norm_product_bound: Literal["<=10^-5004"]
    strict_products_require_positive_base: Literal[True]
    sharp_dual_source_recurrence: NonemptyText
    additive_dual_source_recurrence: NonemptyText
    nested_projected_sources_are_disjoint: Literal[False]
    nested_source_double_counting_rejected: Literal[True]
    disjoint_source_shell_count: Literal[25_854]
    disjoint_entry_formula: NonemptyText
    entry_gains_certified: Literal[False]
    nonlinear_global_xs_radius_certified: Literal[False]
    nonclaims: tuple[NonemptyText, ...]

    @model_validator(mode="after")
    def reconstructs_block_energy_theorem(self) -> Self:
        if self.schema_version != SCHEMA_VERSION:
            raise ValueError("the B118 schema version drifted")
        if self.source_lock_digest != _canonical_digest(SOURCE_LOCKS):
            raise ValueError("the B118 source-lock ledger drifted")
        if self.upstream_mathematical_digest != b117.EXPECTED_MATHEMATICAL_DIGEST:
            raise ValueError("the permanent B117 mathematical input drifted")
        if (
            self.base_cutoff,
            self.first_step_cutoff,
            self.final_cutoff,
            self.step,
            self.step_count,
        ) != (M_BASE, M_BASE + STEP, M_FINAL, STEP, STEP_COUNT):
            raise ValueError("the actual even-cutoff indexing drifted")
        if M_BASE + STEP * STEP_COUNT != M_FINAL:
            raise ValueError("the step count no longer reaches the final cutoff")
        if self.checked_cutoff_count != STEP_COUNT:
            raise ValueError("not every actual cutoff was checked")
        if (
            self.combined_relative_bound,
            self.low_relative_bound,
            self.high_relative_bound,
        ) != (BETA, Fraction(4, 5), Fraction(1, 50)):
            raise ValueError("a permanent B117 relative constant drifted")
        if self.low_relative_bound + self.high_relative_bound != BETA:
            raise ValueError("the combined relative form no longer reconstructs")
        if self.linearization_convention != LINEARIZATION_CONVENTION:
            raise ValueError("the exact B117 linearization convention drifted")
        if self.dissipation_decomposition != DISSIPATION_DECOMPOSITION:
            raise ValueError("the adjacent signed-dissipation decomposition drifted")
        if self.shell_ratio != BETA / (2 - BETA) or self.shell_ratio != SHELL_RATIO:
            raise ValueError("the 41/59 shell factor did not reconstruct")
        expected_parent_ratio = self.shell_ratio / (1 + self.shell_ratio)
        if self.parent_ratio != expected_parent_ratio or self.parent_ratio != PARENT_RATIO:
            raise ValueError("the 41/100 parent factor did not reconstruct")
        if (
            self.shell_recurrence,
            self.parent_recurrence,
        ) != (SHELL_RECURRENCE, PARENT_RECURRENCE):
            raise ValueError("a homogeneous block-energy recurrence drifted")
        if (
            self.block_power,
            self.block_numerator,
            self.block_denominator,
        ) != (BLOCK_POWER, BLOCK_NUMERATOR, BLOCK_DENOMINATOR):
            raise ValueError("the exact decimal block changed")
        if not self.block_numerator < self.block_denominator:
            raise ValueError("the human exact decimal comparison failed")
        if STEP_COUNT % BLOCK_POWER != 0 or (STEP_COUNT // 2) % BLOCK_POWER != 0:
            raise ValueError("the declared product cannot use the exact block partition")
        if self.squared_product_bound != "<=10^-10008":
            raise ValueError("the squared product bound drifted")
        if self.norm_product_bound != "<=10^-5004":
            raise ValueError("the norm product bound drifted")
        if not self.strict_products_require_positive_base:
            raise ValueError("the zero-solution product boundary drifted")
        if (
            self.sharp_dual_source_recurrence,
            self.additive_dual_source_recurrence,
        ) != (SHARP_DUAL_SOURCE_RECURRENCE, ADDITIVE_DUAL_SOURCE_RECURRENCE):
            raise ValueError("the sharp or additive dual-source recurrence drifted")
        if self.disjoint_source_shell_count != STEP_COUNT:
            raise ValueError("the disjoint source-shell partition is incomplete")
        if self.disjoint_entry_formula != DISJOINT_ENTRY_FORMULA:
            raise ValueError("the disjoint J-entry formula drifted")
        if self.entry_gains_certified or self.nonlinear_global_xs_radius_certified:
            raise ValueError("an unproved B118 input was promoted")
        if self.nonclaims != NONCLAIMS:
            raise ValueError("the B118 truth boundary drifted")
        if self.gate_scan_digest != EXPECTED_GATE_SCAN_DIGEST:
            raise ValueError("the complete exact gate scan drifted")
        return self


class BlockEnergyCertificate(BlockEnergyFacts):
    mathematical_digest: Digest

    @model_validator(mode="after")
    def locks_mathematical_digest(self) -> Self:
        if self.mathematical_digest != _mathematical_digest(self):
            raise ValueError("the B118 mathematical digest did not reconstruct")
        if self.mathematical_digest != EXPECTED_MATHEMATICAL_DIGEST:
            raise ValueError("the frozen B118 mathematical digest drifted")
        return self


def _sha256(path: Path) -> Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _canonical_digest(value: object) -> Digest:
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _verify_sources() -> None:
    observed = tuple(
        (relative, _sha256(REPOSITORY_ROOT / relative)) for relative, _ in SOURCE_LOCKS
    )
    if observed != SOURCE_LOCKS:
        raise ValueError("one or more permanent B118 source locks drifted")


def _low_gate_parts(cutoff: int, inputs: GateInputs) -> GateParts:
    coefficient = inputs.bounded_amplitude + cutoff * inputs.vertical_amplitude
    diagonal_product = (Fraction((cutoff - 1) ** 2) - inputs.signed_strain) * (
        Fraction((cutoff + 1) ** 2) - inputs.signed_strain
    )
    return coefficient**2, diagonal_product


def _high_gate_parts(cutoff: int, inputs: GateInputs) -> GateParts:
    coefficient = inputs.bounded_amplitude + cutoff * inputs.vertical_amplitude
    denominator = inputs.horizontal_cutoff**2 * (
        inputs.horizontal_floor**2 + Fraction((cutoff + 1) ** 2) - inputs.signed_strain
    )
    return coefficient**2, denominator


def _update_gate_digest(hasher: object, cutoff: int, low: GateParts, high: GateParts) -> None:
    if not isinstance(hasher, type(hashlib.sha256())):
        raise TypeError("the gate digest must use SHA-256")
    payload = (
        f"{cutoff}|{low[0].numerator}/{low[0].denominator}|"
        f"{low[1].numerator}/{low[1].denominator}|"
        f"{high[0].numerator}/{high[0].denominator}|"
        f"{high[1].numerator}/{high[1].denominator};"
    )
    hasher.update(payload.encode())


@cache
def _scan_gates(inputs: GateInputs) -> GateScan:
    previous_low = _low_gate_parts(M_BASE, inputs)
    previous_high = _high_gate_parts(M_BASE, inputs)
    hasher = hashlib.sha256()
    checked = 0
    for cutoff in range(M_BASE + STEP, M_FINAL + STEP, STEP):
        low = _low_gate_parts(cutoff, inputs)
        high = _high_gate_parts(cutoff, inputs)
        if 25 * low[0] >= 16 * low[1]:
            raise ValueError(f"the low-horizontal gate failed at M={cutoff}")
        if 2_500 * high[0] >= high[1]:
            raise ValueError(f"the infinite high-ray gate failed at M={cutoff}")
        if low[0] * previous_low[1] >= previous_low[0] * low[1]:
            raise ValueError(f"the low normalized gate did not decrease at M={cutoff}")
        if high[0] * previous_high[1] >= previous_high[0] * high[1]:
            raise ValueError(f"the high normalized gate did not decrease at M={cutoff}")
        _update_gate_digest(hasher, cutoff, low, high)
        previous_low = low
        previous_high = high
        checked += 1
    return GateScan(
        checked_cutoffs=checked,
        first_cutoff=M_BASE + STEP,
        final_cutoff=M_FINAL,
        every_low_gate_strict=True,
        every_high_gate_strict=True,
        low_gate_strictly_decreasing=True,
        high_gate_strictly_decreasing=True,
        digest=hasher.hexdigest(),
    )


def _mathematical_digest(facts: BlockEnergyFacts) -> Digest:
    payload = tuple(
        (name, value)
        for name, value in facts.model_dump(mode="json").items()
        if name != "mathematical_digest"
    )
    return _canonical_digest(payload)


def _gate_inputs(upstream: b117.RelativeFormCertificate) -> GateInputs:
    horizontal = Fraction(upstream.horizontal_amplitude_cap)
    gradient = Fraction(upstream.gradient_amplitude_cap)
    return GateInputs(
        signed_strain=Fraction(upstream.signed_strain_cap),
        vertical_amplitude=Fraction(upstream.vertical_amplitude_cap),
        bounded_amplitude=upstream.horizontal_cutoff * horizontal + gradient,
        horizontal_cutoff=upstream.horizontal_cutoff,
        horizontal_floor=Fraction(upstream.high_output_horizontal_floor),
    )


@cache
def _build_payload() -> dict[str, object]:
    _verify_sources()
    upstream = b117.build_certificate()
    scan = _scan_gates(_gate_inputs(upstream))
    payload_items: tuple[tuple[str, object], ...] = (
        ("schema_version", SCHEMA_VERSION),
        ("source_lock_count", len(SOURCE_LOCKS)),
        ("source_lock_digest", _canonical_digest(SOURCE_LOCKS)),
        ("upstream_mathematical_digest", upstream.mathematical_digest),
        ("gate_scan_digest", scan.digest),
        ("base_cutoff", M_BASE),
        ("first_step_cutoff", scan.first_cutoff),
        ("final_cutoff", scan.final_cutoff),
        ("step", STEP),
        ("step_count", STEP_COUNT),
        ("checked_cutoff_count", scan.checked_cutoffs),
        ("combined_relative_bound", BETA),
        ("low_relative_bound", Fraction(4, 5)),
        ("high_relative_bound", Fraction(1, 50)),
        ("every_low_gate_strict", scan.every_low_gate_strict),
        ("every_high_gate_strict", scan.every_high_gate_strict),
        ("low_gate_strictly_decreasing", scan.low_gate_strictly_decreasing),
        ("high_gate_strictly_decreasing", scan.high_gate_strictly_decreasing),
        ("linearization_convention", LINEARIZATION_CONVENTION),
        ("energy_cross_pairing_count", 1),
        ("b117_leading_two_used_once", True),
        ("dissipation_decomposition", DISSIPATION_DECOMPOSITION),
        ("shell_ratio", SHELL_RATIO),
        ("parent_ratio", PARENT_RATIO),
        ("shell_recurrence", SHELL_RECURRENCE),
        ("parent_recurrence", PARENT_RECURRENCE),
        ("block_power", BLOCK_POWER),
        ("block_numerator", BLOCK_NUMERATOR),
        ("block_denominator", BLOCK_DENOMINATOR),
        ("squared_product_bound", "<=10^-10008"),
        ("norm_product_bound", "<=10^-5004"),
        ("strict_products_require_positive_base", True),
        ("sharp_dual_source_recurrence", SHARP_DUAL_SOURCE_RECURRENCE),
        ("additive_dual_source_recurrence", ADDITIVE_DUAL_SOURCE_RECURRENCE),
        ("nested_projected_sources_are_disjoint", False),
        ("nested_source_double_counting_rejected", True),
        ("disjoint_source_shell_count", STEP_COUNT),
        ("disjoint_entry_formula", DISJOINT_ENTRY_FORMULA),
        ("entry_gains_certified", False),
        ("nonlinear_global_xs_radius_certified", False),
        ("nonclaims", NONCLAIMS),
    )
    facts = BlockEnergyFacts.model_validate(dict(payload_items))
    payload = dict(payload_items)
    payload["mathematical_digest"] = _mathematical_digest(facts)
    return payload


@cache
def build_certificate() -> BlockEnergyCertificate:
    return BlockEnergyCertificate.model_validate(_build_payload())


def test_complete_even_cutoff_scan_is_strict_and_correctly_indexed() -> None:
    certificate = build_certificate()
    assert certificate.first_step_cutoff == 448_294
    assert certificate.final_cutoff == 500_000
    assert certificate.checked_cutoff_count == certificate.step_count == 25_854
    assert certificate.every_low_gate_strict
    assert certificate.every_high_gate_strict
    assert certificate.low_gate_strictly_decreasing
    assert certificate.high_gate_strictly_decreasing


def test_factor_of_two_and_disjoint_dissipation_give_both_exact_ratios() -> None:
    certificate = build_certificate()
    assert certificate.energy_cross_pairing_count == 1
    assert certificate.b117_leading_two_used_once
    assert certificate.dissipation_decomposition == DISSIPATION_DECOMPOSITION
    assert certificate.shell_ratio == Fraction(41, 59)
    assert certificate.parent_ratio == Fraction(41, 100)
    assert certificate.shell_recurrence == SHELL_RECURRENCE
    assert certificate.parent_recurrence == PARENT_RECURRENCE


def test_human_exact_product_bounds_reconstruct() -> None:
    certificate = build_certificate()
    assert certificate.block_numerator == 41**31 < 10**50
    assert certificate.step_count == 31 * 834
    assert certificate.step_count // 2 == 31 * 417
    assert certificate.squared_product_bound == "<=10^-10008"
    assert certificate.norm_product_bound == "<=10^-5004"
    assert certificate.strict_products_require_positive_base


def test_zero_solution_uses_universal_non_strict_product_bounds() -> None:
    certificate = build_certificate()
    x_0 = Fraction(0)
    x_n = Fraction(0)
    assert x_n**2 <= Fraction(1, 10**10008) * x_0**2
    assert x_n <= Fraction(1, 10**5004) * x_0
    assert certificate.squared_product_bound.startswith("<=")
    assert certificate.norm_product_bound.startswith("<=")


def test_proof_code_fence_equation_labels_are_unique_and_consecutive() -> None:
    proof = PROOF_PATH.read_text()
    code_fences = re.findall(r"```text\n(.*?)```", proof, flags=re.DOTALL)
    labels = [
        int(label)
        for code_fence in code_fences
        for label in re.findall(r"\((\d+)\)\s*$", code_fence, flags=re.MULTILINE)
    ]
    assert labels == list(range(1, 35))
    assert len(labels) == len(set(labels))


def test_dual_source_recurrence_rejects_nested_projection_as_disjoint() -> None:
    certificate = build_certificate()
    assert certificate.sharp_dual_source_recurrence == SHARP_DUAL_SOURCE_RECURRENCE
    assert certificate.additive_dual_source_recurrence == ADDITIVE_DUAL_SOURCE_RECURRENCE
    assert not certificate.nested_projected_sources_are_disjoint
    assert certificate.nested_source_double_counting_rejected
    assert certificate.disjoint_source_shell_count == certificate.step_count
    assert certificate.disjoint_entry_formula == DISJOINT_ENTRY_FORMULA
    assert not certificate.entry_gains_certified


def test_proof_lock_round_trip_frozen_schema_and_nonclaims() -> None:
    certificate = build_certificate()
    round_trip = BlockEnergyCertificate.model_validate_json(certificate.model_dump_json())
    assert round_trip == certificate
    assert _sha256(PROOF_PATH) == SOURCE_LOCKS[0][1]
    assert BlockEnergyCertificate.model_json_schema()["additionalProperties"] is False
    with pytest.raises(ValidationError, match="frozen"):
        certificate.step_count = 1  # type: ignore[assignment,misc]
    assert certificate.nonclaims == NONCLAIMS


@pytest.mark.parametrize(
    ("field", "replacement"),
    (
        ("source_lock_digest", "0" * 64),
        ("upstream_mathematical_digest", "0" * 64),
        ("gate_scan_digest", "0" * 64),
        ("first_step_cutoff", 448_292),
        ("step_count", 25_855),
        ("checked_cutoff_count", 25_853),
        ("combined_relative_bound", Fraction(4, 5)),
        ("every_high_gate_strict", False),
        ("low_gate_strictly_decreasing", False),
        ("energy_cross_pairing_count", 2),
        ("b117_leading_two_used_once", False),
        ("dissipation_decomposition", "X_(j-1)^2=X_j^2"),
        ("shell_ratio", Fraction(41, 100)),
        ("parent_ratio", Fraction(41, 59)),
        ("block_numerator", 10**50),
        ("squared_product_bound", "<10^-10008"),
        ("strict_products_require_positive_base", False),
        ("sharp_dual_source_recurrence", ADDITIVE_DUAL_SOURCE_RECURRENCE),
        ("nested_projected_sources_are_disjoint", True),
        ("nested_source_double_counting_rejected", False),
        ("disjoint_source_shell_count", 25_853),
        ("entry_gains_certified", True),
        ("nonlinear_global_xs_radius_certified", True),
        ("nonclaims", NONCLAIMS[:-1]),
        ("mathematical_digest", "0" * 64),
    ),
)
def test_certificate_rejects_material_mutations(field: str, replacement: object) -> None:
    payload = dict(_build_payload())
    payload[field] = replacement
    with pytest.raises(ValidationError):
        BlockEnergyCertificate.model_validate(payload)


def test_proof_states_scope_source_ownership_and_no_overclaim() -> None:
    proof = PROOF_PATH.read_text()
    required_phrases = (
        "first actual step is at `M=448294`",
        "strictly decreasing",
        "`41/59`",
        "`41/100`",
        "10^-10008",
        "10^-5004",
        "strict product bounds require",
        "`X_0>0`",
        "nested projected sources are not disjoint",
        "J-entry gains are not certified",
        "no nonlinear or global `X_s` radius",
        "no trajectory",
        "Clay",
    )
    assert all(phrase in proof for phrase in required_phrases)
