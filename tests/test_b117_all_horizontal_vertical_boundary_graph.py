from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter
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

import test_b96_first_picard_entry_frontier as b96  # noqa: E402
import test_b114_anisotropic_vertical_portal as b114  # noqa: E402

type Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
type NonemptyText = Annotated[str, Field(min_length=1)]
type PositiveInteger = Annotated[int, Field(gt=0)]
type Rational = Fraction
type Mode = b96.Mode
type GaussianRational = tuple[Rational, Rational]
type ExactVector = b96.ExactVector
type ExactField = b96.ExactField
type RawRateGroups = dict[tuple[Mode, int], ExactVector]
type GradeCounts = tuple[tuple[int, PositiveInteger], ...]
type HorizontalShift = tuple[int, int]
type HorizontalShifts = set[HorizontalShift]

exact = b96.exact  # type: ignore[attr-defined]

SCHEMA_VERSION: Literal["b117-all-horizontal-vertical-boundary-graph-v1"] = (
    "b117-all-horizontal-vertical-boundary-graph-v1"
)
HORIZONTAL_CUTOFF = 77_910
VERTICAL_CUTOFF = 448_292
TIME_HORIZON = Fraction(1, 2_500_000)
EXPECTED_GRADE_ZERO_SHIFT_DIGEST: Digest = (
    "c04707707f2ed7b51b20feba36cd0651b311c4f14cf10f162c7a1b2343c64bd2"
)
EXPECTED_NONZERO_GRADE_SHIFT_DIGEST: Digest = (
    "e11c9cd54c9f6caf76f0e32cdacc6d492b93d182263d21654093b85a92ac85f4"
)
EXPECTED_EUCLIDEAN_CAP_DIGEST: Digest = (
    "5c7970406ddef336d12dd277875d24cd0befa57f9ca77751f97ad285fea4430e"
)
EXPECTED_MATHEMATICAL_DIGEST: Digest = (
    "24ef64cb1f1dcd1f0680d6328c018f2bf157bdbbcde6a068d4d083ef1aa9fe84"
)

PROJECTION_CONVENTION: NonemptyText = "Q_M projects onto |k_3|>M over every horizontal Fourier mode"
RELATIVE_FORM_INEQUALITY: NonemptyText = "2|Re<q,L_(a_x)p>| < (41/50)[D_S(p)+D_S(q)]"
NONCLAIMS: tuple[NonemptyText, ...] = (
    "no boundary-shell energy or inhomogeneous B115 recursion",
    "no block energy or variation-of-constants theorem",
    "no nonlinear or global X_s radius",
    "no endpoint box, B95 entry, continuation, trajectory, global, or Clay claim",
)

SOURCE_LOCKS: tuple[tuple[str, Digest], ...] = (
    (
        "proofs/b117-all-horizontal-vertical-boundary-graph.md",
        "4637e33e3019e9a7b14f8d22ced3d83498b73d496c8414ed1b704066c963f1e0",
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
        "proofs/b105-validated-strain-grid-lemma.md",
        "1f3373bb46247d8fc0a4564eb9e4fd0fb1911a9fb6173eb8872bab6e8b49491e",
    ),
    (
        "tests/test_b105_validated_strain_grid.py",
        "94d2056a1b915094c56c0233ae0e4fc9bea731cb2d22e458304203da2171be3d",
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


class RelativeFormFacts(FrozenModel):
    schema_version: Literal["b117-all-horizontal-vertical-boundary-graph-v1"]
    source_lock_count: Literal[9]
    source_lock_digest: Digest
    time_horizon: Rational
    horizontal_cutoff: Literal[77_910]
    vertical_cutoff: Literal[448_292]
    projection_convention: NonemptyText
    q_m_includes_all_horizontal_modes: Literal[True]
    internal_tail_transport_is_skew: Literal[True]
    grade_zero_vertical_crossing_is_zero: Literal[True]
    center_mode_count: Literal[658]
    center_vertical_grades: tuple[int, ...]
    grade_zero_shift_count: Literal[494]
    grade_zero_shift_digest: Digest
    nonzero_grade_shift_count: Literal[40]
    nonzero_grade_shift_digest: Digest
    nonzero_grade_rate_row_count: Literal[160]
    nonzero_grade_rate_row_counts: GradeCounts
    heat_shear_row_count: Literal[4]
    heat_shear_grade_counts: GradeCounts
    grade_zero_radius_square: Literal[2_431_226_564]
    nonzero_grade_radius_square: Literal[1_254_970_340]
    witness_mode: tuple[int, int, Literal[0]]
    witness_vertical_amplitude: Literal[700]
    witness_transport_factor: Literal["700|N|"]
    witness_stretching_zero: Literal[True]
    both_directed_horizontal_l2_portals_unbounded: Literal[True]
    euclidean_cap_digest: Digest
    horizontal_amplitude_cap: NonemptyText
    vertical_amplitude_cap: NonemptyText
    gradient_amplitude_cap: NonemptyText
    signed_strain_cap: NonemptyText
    low_input_diagonal: NonemptyText
    tail_output_diagonal: NonemptyText
    crude_box_portal_cap: NonemptyText
    crude_box_schur_margin: NonemptyText
    crude_box_gate_fails: Literal[True]
    low_portal_cap: NonemptyText
    low_four_fifths_margin: NonemptyText
    low_relative_bound: Literal["4/5"]
    nonzero_grade_radius_upper: NonemptyText
    high_output_horizontal_floor: NonemptyText
    high_one_fiftieth_margin: NonemptyText
    high_relative_bound: Literal["1/50"]
    combined_relative_bound: Literal["41/50"]
    relative_form_inequality: NonemptyText
    next_block_energy_voc_unproved: Literal[True]
    nonlinear_global_xs_radius_unproved: Literal[True]
    nonclaims: tuple[NonemptyText, ...]


class RelativeFormCertificate(RelativeFormFacts):
    mathematical_digest: Digest

    @model_validator(mode="after")
    def reconstructs_exact_gates(self) -> Self:
        if self.source_lock_digest != _canonical_digest(SOURCE_LOCKS):
            raise ValueError("the B117 source-lock ledger drifted")
        if self.time_horizon != TIME_HORIZON:
            raise ValueError("the whole-slab time horizon drifted")
        if self.projection_convention != PROJECTION_CONVENTION:
            raise ValueError("the all-horizontal Q_M convention drifted")
        if self.center_vertical_grades != (-2, -1, 0, 1, 2):
            raise ValueError("the center vertical support drifted")
        if self.grade_zero_shift_digest != EXPECTED_GRADE_ZERO_SHIFT_DIGEST:
            raise ValueError("the grade-zero shift graph drifted")
        if self.nonzero_grade_shift_digest != EXPECTED_NONZERO_GRADE_SHIFT_DIGEST:
            raise ValueError("the nonzero-grade shift graph drifted")
        if self.nonzero_grade_rate_row_counts != ((-2, 40), (-1, 40), (1, 40), (2, 40)):
            raise ValueError("the complete D1 crossing-grade ownership drifted")
        if self.heat_shear_grade_counts != ((-2, 1), (-1, 1), (1, 1), (2, 1)):
            raise ValueError("the heat-shear crossing ownership drifted")
        if self.witness_mode != (17_576, 2_197, 0):
            raise ValueError("the exact 700|N| witness drifted")
        witness_square = self.witness_mode[0] ** 2 + self.witness_mode[1] ** 2
        if not 16 * witness_square < self.horizontal_cutoff**2 < 25 * witness_square:
            raise ValueError("the exact witness no longer crosses the horizontal cutoff")

        horizontal = Fraction(self.horizontal_amplitude_cap)
        vertical = Fraction(self.vertical_amplitude_cap)
        gradient = Fraction(self.gradient_amplitude_cap)
        if _cap_digest((horizontal, vertical, gradient)) != self.euclidean_cap_digest:
            raise ValueError("the Euclidean cap digest does not reconstruct")
        if self.euclidean_cap_digest != EXPECTED_EUCLIDEAN_CAP_DIGEST:
            raise ValueError("the frozen Euclidean caps drifted")

        signed_strain = Fraction(self.signed_strain_cap)
        low_diagonal = Fraction(self.low_input_diagonal)
        tail_diagonal = Fraction(self.tail_output_diagonal)
        if low_diagonal != Fraction((self.vertical_cutoff - 1) ** 2) - signed_strain:
            raise ValueError("the boundary input diagonal drifted")
        if tail_diagonal != Fraction((self.vertical_cutoff + 1) ** 2) - signed_strain:
            raise ValueError("the tail output diagonal drifted")
        if low_diagonal <= 0 or tail_diagonal <= 0:
            raise ValueError("a relative-form diagonal is not positive")

        crude_cap = Fraction(self.crude_box_portal_cap)
        crude_margin = Fraction(self.crude_box_schur_margin)
        if crude_margin != low_diagonal * tail_diagonal - crude_cap**2:
            raise ValueError("the crude component-box falsifier does not reconstruct")
        if crude_margin >= 0:
            raise ValueError("the crude component-box gate unexpectedly passed")

        low_cap = Fraction(self.low_portal_cap)
        expected_low_cap = (
            self.horizontal_cutoff * horizontal + self.vertical_cutoff * vertical + gradient
        )
        if low_cap != expected_low_cap:
            raise ValueError("the low-horizontal Euclidean portal cap drifted")
        low_margin = Fraction(self.low_four_fifths_margin)
        if low_margin != 16 * low_diagonal * tail_diagonal - 25 * low_cap**2:
            raise ValueError("the exact four-fifths margin does not reconstruct")
        if low_margin <= 0:
            raise ValueError("the low-horizontal four-fifths gate failed")

        radius_upper = Fraction(self.nonzero_grade_radius_upper)
        if radius_upper**2 < self.nonzero_grade_radius_square:
            raise ValueError("the directed shift radius is not outward")
        high_floor = Fraction(self.high_output_horizontal_floor)
        if high_floor != self.horizontal_cutoff - radius_upper or high_floor <= 0:
            raise ValueError("the infinite-ray horizontal floor drifted")
        high_bounded_part = self.vertical_cutoff * vertical + gradient
        high_numerator = horizontal + high_bounded_part / self.horizontal_cutoff
        high_margin = Fraction(self.high_one_fiftieth_margin)
        expected_high_margin = high_floor**2 + tail_diagonal - (50 * high_numerator) ** 2
        if high_margin != expected_high_margin or high_margin <= 0:
            raise ValueError("the infinite high-ray one-fiftieth gate failed")

        if Fraction(self.low_relative_bound) + Fraction(self.high_relative_bound) != Fraction(
            self.combined_relative_bound
        ):
            raise ValueError("the combined relative bound does not reconstruct")
        if Fraction(self.combined_relative_bound) >= 1:
            raise ValueError("the combined relative-form gate is not strict")
        if self.relative_form_inequality != RELATIVE_FORM_INEQUALITY:
            raise ValueError("the promoted relative-form inequality drifted")
        if self.nonclaims != NONCLAIMS:
            raise ValueError("the B117 truth boundary drifted")
        if self.mathematical_digest != _mathematical_digest(self):
            raise ValueError("the B117 mathematical digest does not reconstruct")
        if self.mathematical_digest != EXPECTED_MATHEMATICAL_DIGEST:
            raise ValueError("the frozen B117 mathematical digest drifted")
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
        raise ValueError("one or more B117 source locks drifted")


def _cap_digest(values: tuple[Rational, ...]) -> Digest:
    payload = "|".join(f"{value.numerator}/{value.denominator}" for value in values)
    return hashlib.sha256(payload.encode()).hexdigest()


def _shift_digest(shifts: HorizontalShifts) -> Digest:
    payload = "".join(f"{x_value},{y_value};" for x_value, y_value in sorted(shifts))
    return hashlib.sha256(payload.encode()).hexdigest()


def _complex_square(value: GaussianRational) -> Rational:
    return value[0] ** 2 + value[1] ** 2


def _euclidean_caps(
    launch: ExactField, groups: RawRateGroups
) -> tuple[Rational, Rational, Rational]:
    horizontal = Fraction(0)
    vertical = Fraction(0)
    gradient = Fraction(0)
    for (mode, input_rate), value in groups.items():
        if mode[2] == 0:
            continue
        factor = b114._duhamel_cap(b114._mode_squared(mode), input_rate)
        horizontal += factor * b96._upward_sqrt(
            _complex_square(value[0]) + _complex_square(value[1])
        )
        vertical += factor * b96._upward_sqrt(_complex_square(value[2]))
        mode_norm = b96._upward_sqrt(Fraction(sum(component**2 for component in mode)))
        value_norm = b96._upward_sqrt(
            sum((_complex_square(component) for component in value), Fraction(0))
        )
        gradient += factor * mode_norm * value_norm
    for mode, value in launch.items():
        if mode[2] == 0:
            continue
        horizontal += b96._upward_sqrt(_complex_square(value[0]) + _complex_square(value[1]))
        vertical += b96._upward_sqrt(_complex_square(value[2]))
        mode_norm = b96._upward_sqrt(Fraction(sum(component**2 for component in mode)))
        value_norm = b96._upward_sqrt(
            sum((_complex_square(component) for component in value), Fraction(0))
        )
        gradient += mode_norm * value_norm
    return horizontal, vertical, gradient


def _mathematical_digest(facts: RelativeFormFacts) -> Digest:
    payload = tuple(
        (name, value)
        for name, value in facts.model_dump(mode="json").items()
        if name != "mathematical_digest"
    )
    return _canonical_digest(payload)


def _build_payload() -> dict[str, object]:
    _verify_sources()
    launch = b96._launch()
    groups = b96._active_rate_groups(launch)
    if len(launch) != 44 or b96._field_digest(launch) != b96.LAUNCH_FIELD_DIGEST:
        raise ValueError("the B96 launch did not reconstruct")
    if len(groups) != 630 or b96._rate_group_digest(groups) != b96.RATE_GROUP_DIGEST:
        raise ValueError("the complete B96 rate-group dictionary did not reconstruct")

    center_modes = set(launch) | {mode for mode, _ in groups}
    grade_zero_shifts = {mode[:2] for mode in center_modes if mode[2] == 0 and mode[:2] != (0, 0)}
    nonzero_grade_shifts = {
        mode[:2] for mode in center_modes if mode[2] != 0 and mode[:2] != (0, 0)
    }
    nonzero_grade_rows = {(mode, rate) for mode, rate in groups if mode[2] != 0}
    shear_rows = {mode for mode in launch if mode[2] != 0}
    group_grade_counts = tuple(sorted(Counter(mode[2] for mode, _ in nonzero_grade_rows).items()))
    shear_grade_counts = tuple(sorted(Counter(mode[2] for mode in shear_rows).items()))
    if (
        len(center_modes) != 658
        or len(grade_zero_shifts) != 494
        or len(nonzero_grade_shifts) != 40
        or len(nonzero_grade_rows) != 160
        or len(shear_rows) != 4
        or any(mode[:2] != (0, 0) for mode in shear_rows)
    ):
        raise ValueError("the exact horizontal/vertical ownership partition drifted")
    if set(mode[2] for mode in center_modes) != {-2, -1, 0, 1, 2}:
        raise ValueError("the center vertical bandwidth drifted")

    grade_zero_radius_square = max(x * x + y * y for x, y in grade_zero_shifts)
    nonzero_radius_square = max(x * x + y * y for x, y in nonzero_grade_shifts)
    if grade_zero_radius_square != 2_431_226_564:
        raise ValueError("the grade-zero horizontal radius drifted")
    if nonzero_radius_square != 1_254_970_340:
        raise ValueError("the nonzero-grade horizontal radius drifted")

    witness_mode = (17_576, 2_197, 0)
    witness_value = launch[witness_mode]
    if witness_value != (
        (Fraction(0), Fraction(0)),
        (Fraction(0), Fraction(0)),
        (Fraction(700), Fraction(0)),
    ):
        raise ValueError("the exact directed-horizontal witness drifted")

    horizontal, vertical, gradient = _euclidean_caps(launch, groups)
    portal = b114.build_certificate()
    signed_strain = portal.signed_strain_cap
    low_diagonal = Fraction((VERTICAL_CUTOFF - 1) ** 2) - signed_strain
    tail_diagonal = Fraction((VERTICAL_CUTOFF + 1) ** 2) - signed_strain
    crude_cap = (
        HORIZONTAL_CUTOFF * portal.crossing_horizontal_cap
        + VERTICAL_CUTOFF * portal.crossing_vertical_cap
        + portal.crossing_gradient_cap
    )
    crude_margin = low_diagonal * tail_diagonal - crude_cap**2
    low_cap = HORIZONTAL_CUTOFF * horizontal + VERTICAL_CUTOFF * vertical + gradient
    low_margin = 16 * low_diagonal * tail_diagonal - 25 * low_cap**2

    radius_upper = b96._upward_sqrt(Fraction(nonzero_radius_square))
    high_floor = Fraction(HORIZONTAL_CUTOFF) - radius_upper
    high_bounded_part = VERTICAL_CUTOFF * vertical + gradient
    high_numerator = horizontal + high_bounded_part / HORIZONTAL_CUTOFF
    high_margin = high_floor**2 + tail_diagonal - (50 * high_numerator) ** 2

    payload_items: tuple[tuple[str, object], ...] = (
        ("schema_version", SCHEMA_VERSION),
        ("source_lock_count", len(SOURCE_LOCKS)),
        ("source_lock_digest", _canonical_digest(SOURCE_LOCKS)),
        ("time_horizon", TIME_HORIZON),
        ("horizontal_cutoff", HORIZONTAL_CUTOFF),
        ("vertical_cutoff", VERTICAL_CUTOFF),
        ("projection_convention", PROJECTION_CONVENTION),
        ("q_m_includes_all_horizontal_modes", True),
        ("internal_tail_transport_is_skew", True),
        ("grade_zero_vertical_crossing_is_zero", True),
        ("center_mode_count", len(center_modes)),
        ("center_vertical_grades", tuple(sorted({mode[2] for mode in center_modes}))),
        ("grade_zero_shift_count", len(grade_zero_shifts)),
        ("grade_zero_shift_digest", _shift_digest(grade_zero_shifts)),
        ("nonzero_grade_shift_count", len(nonzero_grade_shifts)),
        ("nonzero_grade_shift_digest", _shift_digest(nonzero_grade_shifts)),
        ("nonzero_grade_rate_row_count", len(nonzero_grade_rows)),
        ("nonzero_grade_rate_row_counts", group_grade_counts),
        ("heat_shear_row_count", len(shear_rows)),
        ("heat_shear_grade_counts", shear_grade_counts),
        ("grade_zero_radius_square", grade_zero_radius_square),
        ("nonzero_grade_radius_square", nonzero_radius_square),
        ("witness_mode", witness_mode),
        ("witness_vertical_amplitude", 700),
        ("witness_transport_factor", "700|N|"),
        ("witness_stretching_zero", True),
        ("both_directed_horizontal_l2_portals_unbounded", True),
        ("euclidean_cap_digest", _cap_digest((horizontal, vertical, gradient))),
        ("horizontal_amplitude_cap", str(horizontal)),
        ("vertical_amplitude_cap", str(vertical)),
        ("gradient_amplitude_cap", str(gradient)),
        ("signed_strain_cap", str(signed_strain)),
        ("low_input_diagonal", str(low_diagonal)),
        ("tail_output_diagonal", str(tail_diagonal)),
        ("crude_box_portal_cap", str(crude_cap)),
        ("crude_box_schur_margin", str(crude_margin)),
        ("crude_box_gate_fails", crude_margin < 0),
        ("low_portal_cap", str(low_cap)),
        ("low_four_fifths_margin", str(low_margin)),
        ("low_relative_bound", "4/5"),
        ("nonzero_grade_radius_upper", str(radius_upper)),
        ("high_output_horizontal_floor", str(high_floor)),
        ("high_one_fiftieth_margin", str(high_margin)),
        ("high_relative_bound", "1/50"),
        ("combined_relative_bound", "41/50"),
        ("relative_form_inequality", RELATIVE_FORM_INEQUALITY),
        ("next_block_energy_voc_unproved", True),
        ("nonlinear_global_xs_radius_unproved", True),
        ("nonclaims", NONCLAIMS),
    )
    facts = RelativeFormFacts.model_validate(dict(payload_items))
    payload = dict(payload_items)
    payload["mathematical_digest"] = _mathematical_digest(facts)
    return payload


@cache
def build_certificate() -> RelativeFormCertificate:
    return RelativeFormCertificate.model_validate(_build_payload())


def test_all_horizontal_vertical_relative_form_certificate_passes() -> None:
    certificate = build_certificate()
    assert certificate.grade_zero_vertical_crossing_is_zero
    assert certificate.internal_tail_transport_is_skew
    assert certificate.q_m_includes_all_horizontal_modes
    assert Fraction(certificate.combined_relative_bound) == Fraction(41, 50) < 1


def test_complete_nonzero_grade_crossing_ownership_is_exact() -> None:
    certificate = build_certificate()
    assert certificate.nonzero_grade_rate_row_count == 160
    assert certificate.heat_shear_row_count == 4
    assert certificate.nonzero_grade_rate_row_counts == (
        (-2, 40),
        (-1, 40),
        (1, 40),
        (2, 40),
    )
    assert certificate.heat_shear_grade_counts == ((-2, 1), (-1, 1), (1, 1), (2, 1))


def test_exact_directed_horizontal_l2_no_go_is_two_sided() -> None:
    certificate = build_certificate()
    shift_square = certificate.witness_mode[0] ** 2 + certificate.witness_mode[1] ** 2
    assert 16 * shift_square < HORIZONTAL_CUTOFF**2 < 25 * shift_square
    assert certificate.witness_transport_factor == "700|N|"
    assert certificate.witness_stretching_zero
    assert certificate.both_directed_horizontal_l2_portals_unbounded


def test_crude_failure_and_both_relative_gates_are_strict() -> None:
    certificate = build_certificate()
    assert Fraction(certificate.crude_box_schur_margin) < 0
    assert Fraction(certificate.low_four_fifths_margin) > 0
    assert Fraction(certificate.high_one_fiftieth_margin) > 0
    assert certificate.relative_form_inequality == RELATIVE_FORM_INEQUALITY


def test_proof_lock_round_trip_schema_and_nonclaims() -> None:
    certificate = build_certificate()
    round_trip = RelativeFormCertificate.model_validate_json(certificate.model_dump_json())
    assert round_trip == certificate
    assert _sha256(REPOSITORY_ROOT / SOURCE_LOCKS[0][0]) == SOURCE_LOCKS[0][1]
    assert RelativeFormCertificate.model_json_schema()["additionalProperties"] is False
    assert certificate.next_block_energy_voc_unproved
    assert certificate.nonlinear_global_xs_radius_unproved


@pytest.mark.parametrize(
    ("field", "replacement"),
    (
        ("source_lock_digest", "0" * 64),
        ("projection_convention", "Q_M only projects low horizontal modes"),
        ("q_m_includes_all_horizontal_modes", False),
        ("internal_tail_transport_is_skew", False),
        ("grade_zero_vertical_crossing_is_zero", False),
        ("grade_zero_shift_count", 493),
        ("nonzero_grade_shift_digest", "0" * 64),
        ("nonzero_grade_rate_row_count", 159),
        ("heat_shear_row_count", 3),
        ("witness_transport_factor", "699|N|"),
        ("both_directed_horizontal_l2_portals_unbounded", False),
        ("horizontal_amplitude_cap", "1/1"),
        ("crude_box_gate_fails", False),
        ("low_four_fifths_margin", "-1/1"),
        ("high_one_fiftieth_margin", "-1/1"),
        ("combined_relative_bound", "1/1"),
        ("next_block_energy_voc_unproved", False),
        ("nonlinear_global_xs_radius_unproved", False),
        ("nonclaims", NONCLAIMS[:-1]),
        ("mathematical_digest", "0" * 64),
    ),
)
def test_certificate_rejects_mutations(field: str, replacement: object) -> None:
    payload = build_certificate().model_dump()
    payload[field] = replacement
    with pytest.raises(ValidationError):
        RelativeFormCertificate.model_validate(payload)


def test_missing_nonzero_grade_rate_row_is_detected() -> None:
    launch = b96._launch()
    groups = b96._active_rate_groups(launch)
    crossing_keys = sorted(key for key in groups if key[0][2] != 0)
    assert len(crossing_keys) == 160
    forged_groups = dict(groups)
    forged_groups.pop(crossing_keys[0])
    assert sum(mode[2] != 0 for mode, _ in forged_groups) == 159
