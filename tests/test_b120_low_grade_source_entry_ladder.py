from __future__ import annotations

import hashlib
import json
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

import test_b114_anisotropic_vertical_portal as b114  # noqa: E402
import test_b116_first_picard_defect_support as b116  # noqa: E402
import test_b117_all_horizontal_vertical_boundary_graph as b117  # noqa: E402
import test_b118_all_horizontal_block_energy_ladder as b118  # noqa: E402
import test_b119_nonlinear_projection_graph as b119  # noqa: E402

type Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
type NonemptyText = Annotated[str, Field(min_length=1)]
type PositiveInteger = Annotated[int, Field(gt=0)]
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type Rational = Fraction
type ThresholdTriplet = tuple[PositiveRational, PositiveInteger, PositiveInteger]

SCHEMA_VERSION: Literal["b120-low-grade-source-entry-ladder-v1"] = (
    "b120-low-grade-source-entry-ladder-v1"
)
PROOF_PATH = REPOSITORY_ROOT / "proofs" / "b120-low-grade-source-entry-ladder.md"
TIME_HORIZON = Fraction(1, 2_500_000)
SQRT_DENOMINATOR = 10**12
M_BASE = 448_292
M_FINAL = 500_000
STEP = 2
STEP_COUNT = 25_854
EXPECTED_COMPONENT_DIGEST: Digest = (
    "f0f63607328c2812c16630cd59a8f945fad62aa1aa705e88a80f230d038512b0"
)
EXPECTED_CENSUS_DIGEST: Digest = "7f6c854b3040f644d38e83fb22a7d5fd1a2496ace45fcf7b87c584407d18b221"
EXPECTED_MATHEMATICAL_DIGEST: Digest = (
    "5991e00dbe690c9d568b8202caf6eebee87306985348fe3e31d07f5c85560cb6"
)
EXPECTED_PREDECESSOR_DIGESTS: tuple[Digest, ...] = (
    "1fb6431a3fde38253c33423936940198e6b8f84180c805f76d15e7a8cf27cd0d",
    "56f314407f41326a7d79d53be8c8ee596d4af9479656723e70d8af1257b79594",
    "24ef64cb1f1dcd1f0680d6328c018f2bf157bdbbcde6a068d4d083ef1aa9fe84",
    "e68c1b6a6839e9742cf319f5d5ff704840d4cf25ca7d4049f4e9b64bb5a38bd2",
    "c4a12c5340e7a0cf4167aee559671cebab8308f143d11cffacd906b7adf4abbf",
)

SOURCE_LOCKS: tuple[tuple[str, Digest], ...] = (
    (
        "proofs/b120-low-grade-source-entry-ladder.md",
        "46ba8bff1612f1b09a53bef73ee4375188509ba8388d4caf37bb8a15373a3bab",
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
        "proofs/b116-first-picard-defect-support.md",
        "eac96beaf6cb8adc5c1e5d337240041ba5c3d78ceef5bcfdd9423d9494dbd266",
    ),
    (
        "tests/test_b116_first_picard_defect_support.py",
        "983b1d4bb77d29c5493b0e69dd880f835385a98f1a0ca9f381a21a0da13e370d",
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
        "proofs/b118-all-horizontal-block-energy-ladder.md",
        "388fe3da53e0e33bfef9a634f2fab951db1f750a1f99b549f2980d7d8ed73922",
    ),
    (
        "tests/test_b118_all_horizontal_block_energy_ladder.py",
        "bef4c38a5faf7765a42b322a12e266054c5ddd3d4dfc0c4c4ef02dc33a2c6503",
    ),
    (
        "proofs/b119-nonlinear-projection-graph.md",
        "5d29327264c6e93fded152616c3f8429992402234255e2764b56a87b2bc68f81",
    ),
    (
        "tests/test_b119_nonlinear_projection_graph.py",
        "f12e20cc67e25e33f4741e7227930a4bcf4867b05c2d3c2715115862ce4fc8b4",
    ),
)

NONCLAIMS: tuple[NonemptyText, ...] = (
    "no physical-L2 size bound for the prescribed first-Picard defect",
    "no low-vertical response or complete endpoint Wiener trace",
    "no state-dependent nonlinear source estimate or global B119 graph radius",
    "no 2D3C-recentered evolution theorem or B109 horizontal memory-return closure",
    "no B106 endpoint box, B95 entry, trajectory, continuation, or Clay claim",
)


class FrozenModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)


class IntegratedStrain(FrozenModel):
    launch_count: Literal[44]
    planar_launch_count: Literal[40]
    shear_launch_count: Literal[4]
    rate_group_count: Literal[630]
    base: PositiveRational
    planar_heat: PositiveRational
    shear: PositiveRational
    d1: PositiveRational
    total: PositiveRational
    strict_upper: Literal[18_000]
    component_digest: Digest

    @model_validator(mode="after")
    def reconstructs_integrated_cap(self) -> Self:
        components = (self.base, self.planar_heat, self.shear, self.d1)
        if self.total != sum(components, Fraction(0)) or not self.total < self.strict_upper:
            raise ValueError("the exact integrated signed-strain cap failed")
        if self.component_digest != _fraction_digest((*components, self.total)):
            raise ValueError("the integrated component digest does not reconstruct")
        if self.component_digest != EXPECTED_COMPONENT_DIGEST:
            raise ValueError("the frozen integrated component digest drifted")
        return self


class CutoffCensus(FrozenModel):
    base_cutoff: Literal[448_292]
    first_cutoff: Literal[448_294]
    final_cutoff: Literal[500_000]
    step: Literal[2]
    checked_cutoffs: Literal[25_854]
    sqrt_denominator: Literal[1_000_000_000_000]
    every_lower_bracket_directed: Literal[True]
    thresholds: tuple[ThresholdTriplet, ThresholdTriplet, ThresholdTriplet]
    disjoint_count_partition: tuple[Literal[125], Literal[2_473], Literal[23_256]]
    maximum_squared_factor_upper: PositiveRational
    census_digest: Digest

    @model_validator(mode="after")
    def reconstructs_complete_census(self) -> Self:
        expected_thresholds = (
            (Fraction(1, 2), 448_294, 25_854),
            (Fraction(1, 10), 448_544, 25_729),
            (Fraction(1, 100), 453_490, 23_256),
        )
        if self.thresholds != expected_thresholds:
            raise ValueError("the complete directed threshold census drifted")
        if sum(self.disjoint_count_partition) != self.checked_cutoffs:
            raise ValueError("the disjoint threshold partition is incomplete")
        if not self.maximum_squared_factor_upper < Fraction(1, 2):
            raise ValueError("the universal one-half factor gate failed")
        if self.census_digest != EXPECTED_CENSUS_DIGEST:
            raise ValueError("the frozen cutoff-census digest drifted")
        return self


class SourceScope(FrozenModel):
    vertical_support_maximum: Literal[4]
    q4_symbolically_zero: Literal[True]
    q448292_symbolically_zero: Literal[True]
    initial_mode_count: Literal[0]
    physical_l2_source_bound_certified: Literal[False]
    state_dependent_nonlinear_source_certified: Literal[False]


class SourceEntryFacts(FrozenModel):
    schema_version: Literal["b120-low-grade-source-entry-ladder-v1"]
    source_lock_count: Literal[11]
    source_lock_digest: Digest
    predecessor_mathematical_digests: tuple[Digest, Digest, Digest, Digest, Digest]
    time_horizon: PositiveRational
    integrated_strain: IntegratedStrain
    census: CutoffCensus
    source_scope: SourceScope
    transport_skew_retained: Literal[True]
    signed_global_energy_used: Literal[True]
    base_squared_gain_exponent: Literal[18_006]
    base_norm_gain_exponent: Literal[9_003]
    squared_product_exponent: Literal[-49_022]
    final_squared_gain_exponent: Literal[-31_016]
    final_norm_gain_exponent: Literal[-15_508]
    endpoint_norm_gain_exponent: Literal[-15_507]
    endpoint_energy_factor: Literal[2]
    endpoint_factor_gate_strict: Literal[True]
    universal_state_inequalities_non_strict: Literal[True]
    universal_zero_g_bounds_non_strict: Literal[True]
    strict_gain_statements_require_positive_g: Literal[True]
    low_grade_linear_source_entry_certified: Literal[True]
    nonlinear_global_graph_radius_certified: Literal[False]
    recentered_2d3c_evolution_certified: Literal[False]
    trajectory_certified: Literal[False]
    nonclaims: tuple[NonemptyText, ...]

    @model_validator(mode="after")
    def reconstructs_source_entry_theorem(self) -> Self:
        if self.schema_version != SCHEMA_VERSION:
            raise ValueError("the B120 schema version drifted")
        if self.source_lock_digest != _canonical_digest(SOURCE_LOCKS):
            raise ValueError("the B120 source-lock ledger drifted")
        if self.predecessor_mathematical_digests != EXPECTED_PREDECESSOR_DIGESTS:
            raise ValueError("a predecessor mathematical digest drifted")
        if self.time_horizon != TIME_HORIZON:
            raise ValueError("the exact B120 time horizon drifted")
        if self.base_norm_gain_exponent * 2 != self.base_squared_gain_exponent:
            raise ValueError("the base norm/squared exponents disagree")
        if (
            self.squared_product_exponent + self.base_squared_gain_exponent
            != self.final_squared_gain_exponent
        ):
            raise ValueError("the final squared gain exponent did not reconstruct")
        if self.final_norm_gain_exponent * 2 != self.final_squared_gain_exponent:
            raise ValueError("the final norm/squared exponents disagree")
        if self.endpoint_norm_gain_exponent != self.final_norm_gain_exponent + 1:
            raise ValueError("the endpoint relaxation exponent drifted")
        endpoint_slack = 10 ** (
            2 * (self.endpoint_norm_gain_exponent - self.final_norm_gain_exponent)
        )
        if not self.endpoint_energy_factor < endpoint_slack:
            raise ValueError("the explicit endpoint factor no longer fits")
        if not 2**125 > 10**37:
            raise ValueError("the exact product decimal gate failed")
        if (
            self.nonlinear_global_graph_radius_certified
            or self.recentered_2d3c_evolution_certified
            or self.trajectory_certified
        ):
            raise ValueError("an unproved B120 conclusion was promoted")
        if self.nonclaims != NONCLAIMS:
            raise ValueError("the B120 truth boundary drifted")
        return self


class SourceEntryCertificate(SourceEntryFacts):
    mathematical_digest: Digest

    @model_validator(mode="after")
    def locks_mathematical_digest(self) -> Self:
        if self.mathematical_digest != _mathematical_digest(self):
            raise ValueError("the B120 mathematical digest does not reconstruct")
        if self.mathematical_digest != EXPECTED_MATHEMATICAL_DIGEST:
            raise ValueError("the frozen B120 mathematical digest drifted")
        return self


def _sha256(path: Path) -> Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _canonical_digest(value: object) -> Digest:
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _fraction_digest(values: tuple[Rational, ...]) -> Digest:
    return _canonical_digest(tuple(f"{value.numerator}/{value.denominator}" for value in values))


def _verify_sources() -> None:
    observed = tuple(
        (relative, _sha256(REPOSITORY_ROOT / relative)) for relative, _ in SOURCE_LOCKS
    )
    if observed != SOURCE_LOCKS:
        raise ValueError("one or more permanent B120 source locks drifted")


@cache
def _integrated_strain() -> IntegratedStrain:
    b96, _ = b114._import_sources()
    launch = b96._launch()
    groups = b96._active_rate_groups(launch)
    portal = b114.build_certificate()
    planar_count = sum(mode[2] == 0 for mode in launch)
    shear_count = len(launch) - planar_count
    base = 2 * portal.b105_positive_strain_cap * TIME_HORIZON
    planar_heat = sum(
        (
            b114._mode_l1(mode)
            * b114._vector_box(value)
            * min(
                TIME_HORIZON,
                Fraction(b114._mode_squared(mode)) * TIME_HORIZON**2 / 2,
            )
            for mode, value in launch.items()
            if mode[2] == 0
        ),
        Fraction(0),
    )
    shear = sum(
        (
            b114._mode_l1(mode) * b114._vector_box(value) * TIME_HORIZON
            for mode, value in launch.items()
            if mode[2] != 0
        ),
        Fraction(0),
    )
    d1 = sum(
        (
            b114._mode_l1(mode)
            * b114._vector_box(value)
            * min(
                TIME_HORIZON**2 / 2,
                TIME_HORIZON / b114._mode_squared(mode),
                TIME_HORIZON / input_rate,
                Fraction(1, b114._mode_squared(mode) * input_rate),
            )
            for (mode, input_rate), value in groups.items()
        ),
        Fraction(0),
    )
    total = base + planar_heat + shear + d1
    return IntegratedStrain.model_validate(
        {
            "launch_count": len(launch),
            "planar_launch_count": planar_count,
            "shear_launch_count": shear_count,
            "rate_group_count": len(groups),
            "base": base,
            "planar_heat": planar_heat,
            "shear": shear,
            "d1": d1,
            "total": total,
            "strict_upper": 18_000,
            "component_digest": _fraction_digest((base, planar_heat, shear, d1, total)),
        }
    )


def _lower_sqrt(value: PositiveRational) -> tuple[PositiveInteger, PositiveRational]:
    scaled_square = value.numerator * SQRT_DENOMINATOR**2 // value.denominator
    numerator = isqrt(scaled_square)
    lower = Fraction(numerator, SQRT_DENOMINATOR)
    upper = Fraction(numerator + 1, SQRT_DENOMINATOR)
    if not lower**2 <= value < upper**2:
        raise ValueError("a directed square-root bracket failed")
    return numerator, lower


def _census_values() -> tuple[
    tuple[ThresholdTriplet, ThresholdTriplet, ThresholdTriplet],
    PositiveRational,
    Digest,
]:
    upstream = b117.build_certificate()
    horizontal_cutoff = upstream.horizontal_cutoff
    bounded = horizontal_cutoff * Fraction(upstream.horizontal_amplitude_cap) + Fraction(
        upstream.gradient_amplitude_cap
    )
    vertical = Fraction(upstream.vertical_amplitude_cap)
    strain = Fraction(upstream.signed_strain_cap)
    horizontal_floor = Fraction(upstream.high_output_horizontal_floor)
    thresholds = (Fraction(1, 2), Fraction(1, 10), Fraction(1, 100))
    counts = {threshold: 0 for threshold in thresholds}
    first: dict[Rational, int] = {}
    maximum = Fraction(0)
    hasher = hashlib.sha256()

    for cutoff in range(M_BASE + STEP, M_FINAL + STEP, STEP):
        coefficient = bounded + cutoff * vertical
        input_diagonal = Fraction((cutoff - 1) ** 2) - strain
        output_diagonal = Fraction((cutoff + 1) ** 2) - strain
        low_radicand = input_diagonal * output_diagonal
        high_radicand = horizontal_floor**2 + output_diagonal
        low_units, low_root = _lower_sqrt(low_radicand)
        high_units, high_root = _lower_sqrt(high_radicand)
        low_upper = coefficient / low_root
        high_upper = coefficient / (horizontal_cutoff * high_root)
        factor_upper = (low_upper + high_upper) / 2
        maximum = max(maximum, factor_upper)
        decisions: list[str] = []
        for threshold in thresholds:
            passes = factor_upper < threshold
            decisions.append("1" if passes else "0")
            if passes:
                counts[threshold] += 1
                first.setdefault(threshold, cutoff)
        payload = (
            f"{cutoff}|{low_radicand.numerator}/{low_radicand.denominator}|{low_units}|"
            f"{high_radicand.numerator}/{high_radicand.denominator}|{high_units}|"
            f"{factor_upper.numerator}/{factor_upper.denominator}|{''.join(decisions)};"
        )
        hasher.update(payload.encode())

    rows = (
        (thresholds[0], first[thresholds[0]], counts[thresholds[0]]),
        (thresholds[1], first[thresholds[1]], counts[thresholds[1]]),
        (thresholds[2], first[thresholds[2]], counts[thresholds[2]]),
    )
    return rows, maximum, hasher.hexdigest()


@cache
def _cutoff_census() -> CutoffCensus:
    thresholds, maximum, digest = _census_values()
    return CutoffCensus.model_validate(
        {
            "base_cutoff": M_BASE,
            "first_cutoff": M_BASE + STEP,
            "final_cutoff": M_FINAL,
            "step": STEP,
            "checked_cutoffs": STEP_COUNT,
            "sqrt_denominator": SQRT_DENOMINATOR,
            "every_lower_bracket_directed": True,
            "thresholds": thresholds,
            "disjoint_count_partition": (125, 2_473, 23_256),
            "maximum_squared_factor_upper": maximum,
            "census_digest": digest,
        }
    )


def _mathematical_digest(facts: SourceEntryFacts) -> Digest:
    payload = tuple(
        (name, value)
        for name, value in facts.model_dump(mode="json").items()
        if name != "mathematical_digest"
    )
    return _canonical_digest(payload)


@cache
def _build_payload() -> dict[str, object]:
    _verify_sources()
    predecessors = (
        b114.build_certificate(),
        b116.build_certificate(),
        b117.build_certificate(),
        b118.build_certificate(),
        b119.build_certificate(),
    )
    support = predecessors[1]
    payload_items: tuple[tuple[str, object], ...] = (
        ("schema_version", SCHEMA_VERSION),
        ("source_lock_count", len(SOURCE_LOCKS)),
        ("source_lock_digest", _canonical_digest(SOURCE_LOCKS)),
        (
            "predecessor_mathematical_digests",
            tuple(certificate.mathematical_digest for certificate in predecessors),
        ),
        ("time_horizon", TIME_HORIZON),
        ("integrated_strain", _integrated_strain()),
        ("census", _cutoff_census()),
        (
            "source_scope",
            SourceScope(
                vertical_support_maximum=4,
                q4_symbolically_zero=support.q4_symbolically_zero,
                q448292_symbolically_zero=support.q448292_symbolically_zero,
                initial_mode_count=support.defect_initial_mode_count,
                physical_l2_source_bound_certified=False,
                state_dependent_nonlinear_source_certified=False,
            ),
        ),
        ("transport_skew_retained", True),
        ("signed_global_energy_used", True),
        ("base_squared_gain_exponent", 18_006),
        ("base_norm_gain_exponent", 9_003),
        ("squared_product_exponent", -49_022),
        ("final_squared_gain_exponent", -31_016),
        ("final_norm_gain_exponent", -15_508),
        ("endpoint_norm_gain_exponent", -15_507),
        ("endpoint_energy_factor", 2),
        ("endpoint_factor_gate_strict", True),
        ("universal_state_inequalities_non_strict", True),
        ("universal_zero_g_bounds_non_strict", True),
        ("strict_gain_statements_require_positive_g", True),
        ("low_grade_linear_source_entry_certified", True),
        ("nonlinear_global_graph_radius_certified", False),
        ("recentered_2d3c_evolution_certified", False),
        ("trajectory_certified", False),
        ("nonclaims", NONCLAIMS),
    )
    facts = SourceEntryFacts.model_validate(dict(payload_items))
    payload = dict(payload_items)
    payload["mathematical_digest"] = _mathematical_digest(facts)
    return payload


@cache
def build_certificate() -> SourceEntryCertificate:
    return SourceEntryCertificate.model_validate(_build_payload())


def test_exact_integrated_signed_strain_cap_reconstructs() -> None:
    integrated = build_certificate().integrated_strain
    assert integrated.launch_count == 44
    assert integrated.planar_launch_count == 40
    assert integrated.shear_launch_count == 4
    assert integrated.rate_group_count == 630
    assert integrated.total < 18_000
    assert integrated.component_digest == EXPECTED_COMPONENT_DIGEST


def test_complete_directed_cutoff_census_and_product_reconstruct() -> None:
    certificate = build_certificate()
    assert certificate.census.checked_cutoffs == 25_854
    assert certificate.census.every_lower_bracket_directed
    assert certificate.census.thresholds == (
        (Fraction(1, 2), 448_294, 25_854),
        (Fraction(1, 10), 448_544, 25_729),
        (Fraction(1, 100), 453_490, 23_256),
    )
    assert certificate.census.disjoint_count_partition == (125, 2_473, 23_256)
    assert certificate.squared_product_exponent == -49_022
    assert 2**125 > 10**37


def test_gain_exponents_and_endpoint_factor_are_exact() -> None:
    certificate = build_certificate()
    assert certificate.base_norm_gain_exponent == 9_003
    assert certificate.final_squared_gain_exponent == -31_016
    assert certificate.final_norm_gain_exponent == -15_508
    assert certificate.endpoint_norm_gain_exponent == -15_507
    assert certificate.endpoint_energy_factor == 2 < 100
    assert certificate.endpoint_factor_gate_strict
    assert certificate.universal_state_inequalities_non_strict


def test_source_scope_and_zero_g_boundary_are_fail_closed() -> None:
    certificate = build_certificate()
    assert certificate.source_scope.q4_symbolically_zero
    assert certificate.source_scope.q448292_symbolically_zero
    assert certificate.source_scope.initial_mode_count == 0
    assert not certificate.source_scope.physical_l2_source_bound_certified
    assert certificate.universal_zero_g_bounds_non_strict
    assert certificate.strict_gain_statements_require_positive_g
    g = Fraction(0)
    assert Fraction(0) <= Fraction(1, 10**15_508) * g


def test_proof_code_fence_equation_labels_are_unique_and_consecutive() -> None:
    proof = PROOF_PATH.read_text()
    code_fences = re.findall(r"```text\n(.*?)```", proof, flags=re.DOTALL)
    labels = [
        int(label)
        for code_fence in code_fences
        for label in re.findall(r"\((\d+)\)\s*$", code_fence, flags=re.MULTILINE)
    ]
    assert labels == list(range(1, 29))
    assert len(labels) == len(set(labels))


def test_proof_lock_round_trip_frozen_schema_and_nonclaims() -> None:
    certificate = build_certificate()
    round_trip = SourceEntryCertificate.model_validate_json(certificate.model_dump_json())
    assert round_trip == certificate
    assert _sha256(PROOF_PATH) == SOURCE_LOCKS[0][1]
    assert SourceEntryCertificate.model_json_schema()["additionalProperties"] is False
    with pytest.raises(ValidationError, match="frozen"):
        certificate.endpoint_energy_factor = 3  # type: ignore[assignment,misc]
    assert certificate.nonclaims == NONCLAIMS


@pytest.mark.parametrize(
    ("field", "replacement"),
    (
        ("source_lock_digest", "0" * 64),
        ("predecessor_mathematical_digests", EXPECTED_PREDECESSOR_DIGESTS[:-1]),
        ("time_horizon", Fraction(1, 2_499_999)),
        ("transport_skew_retained", False),
        ("signed_global_energy_used", False),
        ("base_squared_gain_exponent", 18_005),
        ("base_norm_gain_exponent", 9_002),
        ("squared_product_exponent", -49_021),
        ("final_squared_gain_exponent", -31_015),
        ("final_norm_gain_exponent", -15_507),
        ("endpoint_norm_gain_exponent", -15_508),
        ("endpoint_energy_factor", 3),
        ("endpoint_factor_gate_strict", False),
        ("universal_state_inequalities_non_strict", False),
        ("universal_zero_g_bounds_non_strict", False),
        ("strict_gain_statements_require_positive_g", False),
        ("low_grade_linear_source_entry_certified", False),
        ("nonlinear_global_graph_radius_certified", True),
        ("recentered_2d3c_evolution_certified", True),
        ("trajectory_certified", True),
        ("nonclaims", NONCLAIMS[:-1]),
        ("mathematical_digest", "0" * 64),
    ),
)
def test_certificate_rejects_material_top_level_mutations(field: str, replacement: object) -> None:
    payload = dict(_build_payload())
    payload[field] = replacement
    with pytest.raises(ValidationError):
        SourceEntryCertificate.model_validate(payload)


@pytest.mark.parametrize(
    ("field", "replacement"),
    (
        ("total", Fraction(17_000)),
        ("strict_upper", 17_000),
        ("component_digest", "0" * 64),
    ),
)
def test_certificate_rejects_integrated_component_mutations(
    field: str, replacement: object
) -> None:
    payload = dict(_build_payload())
    integrated_model = payload["integrated_strain"]
    assert isinstance(integrated_model, IntegratedStrain)
    integrated = integrated_model.model_dump()
    integrated[field] = replacement
    payload["integrated_strain"] = integrated
    with pytest.raises(ValidationError):
        SourceEntryCertificate.model_validate(payload)


@pytest.mark.parametrize(
    ("field", "replacement"),
    (
        ("checked_cutoffs", 25_853),
        ("sqrt_denominator", 10**11),
        ("every_lower_bracket_directed", False),
        ("thresholds", ((Fraction(1, 2), 448_296, 25_853),) * 3),
        ("disjoint_count_partition", (126, 2_472, 23_256)),
        ("census_digest", "0" * 64),
    ),
)
def test_certificate_rejects_cutoff_census_mutations(field: str, replacement: object) -> None:
    payload = dict(_build_payload())
    census_model = payload["census"]
    assert isinstance(census_model, CutoffCensus)
    census = census_model.model_dump()
    census[field] = replacement
    payload["census"] = census
    with pytest.raises(ValidationError):
        SourceEntryCertificate.model_validate(payload)


@pytest.mark.parametrize(
    ("field", "replacement"),
    (
        ("vertical_support_maximum", 5),
        ("q4_symbolically_zero", False),
        ("q448292_symbolically_zero", False),
        ("initial_mode_count", 1),
        ("physical_l2_source_bound_certified", True),
        ("state_dependent_nonlinear_source_certified", True),
    ),
)
def test_certificate_rejects_source_scope_mutations(field: str, replacement: object) -> None:
    payload = dict(_build_payload())
    source_model = payload["source_scope"]
    assert isinstance(source_model, SourceScope)
    source = source_model.model_dump()
    source[field] = replacement
    payload["source_scope"] = source
    with pytest.raises(ValidationError):
        SourceEntryCertificate.model_validate(payload)


def test_proof_states_support_endpoint_boundary_and_nonclaims() -> None:
    proof = PROOF_PATH.read_text()
    required_phrases = (
        "support in",
        "`G=0`",
        "No strict assertion `0<0`",
        "all 25,854 cutoffs",
        "directed square-root",
        "10^-49022",
        "10^-15508",
        "10^-15507",
        "endpoint factor two",
        "does not bound that size",
        "no state-dependent nonlinear source estimate",
        "2D3C-recentered evolution theorem",
        "trajectory-identification theorem",
        "Clay",
    )
    assert all(phrase in proof for phrase in required_phrases)
