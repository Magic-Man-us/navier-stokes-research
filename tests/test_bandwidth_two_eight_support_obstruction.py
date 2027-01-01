from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
from collections import Counter, defaultdict
from pathlib import Path
from typing import cast

import pytest
import test_bandwidth_two_five_support_obstruction as five
import test_bandwidth_two_seven_support_obstruction as seven
import test_bandwidth_two_six_support_obstruction as six

type FrontierRecord = dict[str, object]
type IntegerPolynomial = dict[Monomial, int]
type Mode = tuple[int, int, int]
type Monomial = tuple[int, ...]
type Support = tuple[Mode, ...]
type Variable = tuple[Mode, int]

ROOT = Path(__file__).resolve().parents[1]
SOURCE_PATH = ROOT / "proofs" / "bandwidth-two-eight-support-verify.cpp"
PROOF_PATH = ROOT / "proofs" / "bandwidth-two-eight-support-obstruction.md"
FRONTIER_DIGEST = "684a37819c3c5b19777f8fd968cbf940db64c8ae3c40b6b830550e00dae31f07"
CERTIFICATE_DIGEST = "b6eda84779a4dfe36cb9fc39e489ace0e0ae9def83437cc3e01c7074397debfc"
CYCLE_DIGEST = "e0fdeb055d1a2eaa37e5893befacac859d44f591613f26189e5af650169e948a"
CYCLE_INDICES = (30, 81, 85)


@pytest.fixture(scope="session")
def eight_verification(
    tmp_path_factory: pytest.TempPathFactory,
) -> tuple[dict[str, int], tuple[FrontierRecord, ...]]:
    compiler = shutil.which("g++")
    assert compiler is not None, "the exhaustive certificate requires GCC with OpenMP"
    output_directory = tmp_path_factory.mktemp("bandwidth-two-eight")
    executable = output_directory / "verify-eight"
    frontier = output_directory / "frontier.jsonl"
    compile_result = subprocess.run(
        (
            compiler,
            "-std=c++20",
            "-O3",
            "-fopenmp",
            "-Wall",
            "-Wextra",
            "-Wpedantic",
            str(SOURCE_PATH),
            "-o",
            str(executable),
        ),
        check=False,
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert compile_result.returncode == 0, compile_result.stderr
    assert compile_result.stderr == ""

    thread_count = min(28, os.cpu_count() or 1)
    run_result = subprocess.run(
        (str(executable), "verify", str(thread_count), str(frontier)),
        check=False,
        capture_output=True,
        text=True,
        timeout=300,
    )
    assert run_result.returncode == 0, run_result.stderr
    assert run_result.stderr == ""
    assert len(run_result.stdout.splitlines()) == 1
    summary = cast(dict[str, int], json.loads(run_result.stdout))
    frontier_bytes = frontier.read_bytes()
    assert hashlib.sha256(frontier_bytes).hexdigest() == FRONTIER_DIGEST
    records = tuple(
        cast(FrontierRecord, json.loads(line))
        for line in frontier_bytes.decode().splitlines()
    )
    return summary, records


def _support(record: FrontierRecord) -> Support:
    return tuple(
        cast(Mode, tuple(mode))
        for mode in cast(list[list[int]], record["support"])
    )


def _row_polynomial(row: dict[str, object]) -> IntegerPolynomial:
    return {
        cast(Monomial, term["monomial"]): cast(int, term["coefficient"])
        for term in cast(tuple[dict[str, object], ...], row["terms"])
    }


def _conjugate_map(variables: tuple[Variable, ...]) -> dict[int, int]:
    return {
        index: seven._conjugate_index(variables, index)
        for index in range(len(variables))
    }


def _assert_hermitian_signs(
    variables: tuple[Variable, ...],
    rows: tuple[dict[str, object], ...],
    stretching: seven.RationalPolynomial,
) -> None:
    conjugate = _conjugate_map(variables)
    rows_by_character = {
        (cast(Mode, row["output"]), cast(int, row["polarization"])): _row_polynomial(row)
        for row in rows
    }
    for (output, polarization), polynomial in rows_by_character.items():
        conjugated = {
            tuple(sorted((conjugate[left], conjugate[right]))): -coefficient
            for (left, right), coefficient in polynomial.items()
        }
        assert conjugated == rows_by_character[
            (seven._negate(output), polarization)
        ]
    if stretching:
        conjugated_stretching = {
            tuple(sorted(conjugate[index] for index in monomial)): -coefficient
            for monomial, coefficient in stretching.items()
        }
        assert conjugated_stretching == stretching


def _mark_zero(
    index: int,
    conjugate: dict[int, int],
    zero: set[int],
    nonzero: set[int],
) -> tuple[int, ...]:
    new_indices = {index, conjugate[index]} - zero
    assert not new_indices & nonzero
    zero.update(new_indices)
    return tuple(sorted(new_indices))


def _propagate_outer_rows(
    variables: tuple[Variable, ...],
    forced: tuple[Mode, ...],
    rows: tuple[dict[str, object], ...],
) -> tuple[set[int], tuple[dict[str, object], ...], str | None]:
    conjugate = _conjugate_map(variables)
    positive_coordinates: defaultdict[Mode, set[int]] = defaultdict(set)
    for index, (mode, _polarization) in enumerate(variables):
        if seven._positive(mode):
            positive_coordinates[seven._canonical(mode)].add(index)

    forced_set = set(forced)
    nonzero = {
        index
        for index, (mode, _polarization) in enumerate(variables)
        if seven._canonical(mode) in forced_set
    }
    zero: set[int] = set()
    steps: list[dict[str, object]] = []
    terminal: str | None = None
    changed = True
    while changed and terminal is None:
        changed = False
        for representative, indices in sorted(positive_coordinates.items()):
            surviving = indices - zero
            if not surviving:
                terminal = f"zero_supported_mode:{representative}"
                break
            if len(indices) == 2 and len(surviving) == 1:
                survivor = next(iter(surviving))
                new_nonzero = {survivor, conjugate[survivor]} - nonzero
                if new_nonzero:
                    nonzero.update(new_nonzero)
                    steps.append(
                        {
                            "reason": "exact_support_makes_last_coordinate_nonzero",
                            "representative": representative,
                            "nonzero_indices": tuple(sorted(new_nonzero)),
                        }
                    )
                    changed = True
        if terminal is not None:
            break

        for row in rows:
            remaining = {
                monomial: coefficient
                for monomial, coefficient in _row_polynomial(row).items()
                if not set(monomial) & zero
            }
            if len(remaining) != 1:
                continue
            monomial, coefficient = next(iter(remaining.items()))
            left, right = monomial
            if left in nonzero and right in nonzero:
                terminal = (
                    f"nonzero_outer_row:{row['output']}:{row['polarization']}"
                )
                break
            if left == right:
                target, known = left, None
            elif left in nonzero:
                target, known = right, left
            elif right in nonzero:
                target, known = left, right
            else:
                continue
            if target in zero:
                continue
            new_zero = _mark_zero(target, conjugate, zero, nonzero)
            if new_zero:
                steps.append(
                    {
                        "reason": "singleton_outer_row",
                        "output": row["output"],
                        "polarization": row["polarization"],
                        "monomial": monomial,
                        "coefficient": coefficient,
                        "known_nonzero_index": known,
                        "zero_indices": new_zero,
                    }
                )
                changed = True
    return zero, tuple(steps), terminal


def _certificate_record(
    orbit_index: int,
    frontier: FrontierRecord,
) -> dict[str, object]:
    support = _support(frontier)
    normal, forced, variables, vectors = seven._restriction_data(support)
    rows = seven._outer_rows(support, normal, variables, vectors)
    stretching = seven._stretching_polynomial(variables, vectors)
    _assert_hermitian_signs(variables, rows, stretching)
    zero, steps, terminal = _propagate_outer_rows(variables, forced, rows)
    remaining_stretching = {
        monomial: coefficient
        for monomial, coefficient in stretching.items()
        if not set(monomial) & zero
    }
    if terminal is not None:
        outcome = "exact_support_contradiction"
    elif not stretching:
        outcome = "stretching_identically_zero"
    elif not remaining_stretching:
        outcome = "propagation_kills_stretching"
    else:
        outcome = "residual_cycle"
    return {
        "orbit_index": orbit_index,
        "mask": frontier["mask"],
        "support": support,
        "support_rank": frontier["support_rank"],
        "orbit_size": frontier["orbit_size"],
        "constraint_normal": normal,
        "forced_planar_modes": forced,
        "variable_table": tuple(
            {
                "index": index,
                "mode": variable[0],
                "polarization": variable[1],
                "vector": vectors[variable],
            }
            for index, variable in enumerate(variables)
        ),
        "complete_restricted_outer_rows": rows,
        "restricted_stretching_polynomial": seven._fraction_terms(stretching),
        "propagation_steps": steps,
        "terminal": terminal,
        "zero_indices": tuple(sorted(zero)),
        "remaining_stretching": seven._fraction_terms(remaining_stretching),
        "outcome": outcome,
    }


def _certificate_records(
    frontier_records: tuple[FrontierRecord, ...],
) -> tuple[dict[str, object], ...]:
    records = tuple(
        _certificate_record(orbit_index, frontier)
        for orbit_index, frontier in enumerate(frontier_records)
    )
    serialized = "".join(
        json.dumps(record, sort_keys=True, separators=(",", ":")) + "\n"
        for record in records
    )
    assert hashlib.sha256(serialized.encode()).hexdigest() == CERTIFICATE_DIGEST
    return records


def test_complete_eight_support_census_and_frontier_are_exact(
    eight_verification: tuple[dict[str, int], tuple[FrontierRecord, ...]],
) -> None:
    summary, records = eight_verification
    assert summary == {
        "representatives": 62,
        "ambient_triads": 534,
        "total_supports": 3_381_098_545,
        "no_triad": 1_473_651_626,
        "triad_containing": 1_907_446_919,
        "all_even_triad": 1_260,
        "single_nonzero_parity": 0,
        "first_filter_killed": 1_861_645_436,
        "raw_survivors": 45_800_223,
        "orbits": 1_923_744,
        "orbit_size_3": 13,
        "orbit_size_6": 846,
        "orbit_size_12": 29_511,
        "orbit_size_24": 1_893_374,
        "rank_1": 0,
        "rank_2": 395,
        "rank_3": 1_923_349,
        "planarity_conflict": 1_923_347,
        "all_active_triads_zero": 305,
        "unresolved": 92,
        "populated_edge_conflict": 1_919_312,
        "frontier_records": 92,
    }
    assert len(records) == 92
    assert Counter(cast(int, record["support_rank"]) for record in records) == {
        2: 90,
        3: 2,
    }
    assert Counter(cast(int, record["orbit_size"]) for record in records) == {
        3: 3,
        6: 19,
        12: 70,
    }
    for record in records:
        support = _support(record)
        signed = five._signed_support(support)
        absent = five._actual_absent_set(signed)
        generic_pairs = five._generic_unique_pairs(
            signed, five._pair_representations(signed)
        )
        assert five._rank_of_support(support) == record["support_rank"]
        assert six._orbit_size(support) == record["orbit_size"]
        assert len(five._noncollinear_triads(signed)) == record["active_triad_count"]
        assert len(generic_pairs) == record["generic_unique_signed_block_count"]
        stored_absent = cast(list[list[int]], record["positive_absent_modes"])
        assert set(tuple(mode) for mode in stored_absent) == {
            mode for mode in absent if five._is_representative(mode)
        }
        assert six._planarity_certificate(support)["reason"] == "unresolved"


def test_all_ninety_two_frontier_orbits_have_exact_raw_tensor_certificates(
    eight_verification: tuple[dict[str, int], tuple[FrontierRecord, ...]],
) -> None:
    records = _certificate_records(eight_verification[1])
    assert Counter(cast(str, record["outcome"]) for record in records) == {
        "stretching_identically_zero": 17,
        "propagation_kills_stretching": 70,
        "exact_support_contradiction": 2,
        "residual_cycle": 3,
    }
    assert tuple(
        cast(int, record["orbit_index"])
        for record in records
        if record["outcome"] == "residual_cycle"
    ) == CYCLE_INDICES
    assert sum(
        len(
            cast(
                tuple[dict[str, object], ...],
                record["complete_restricted_outer_rows"],
            )
        )
        for record in records
    ) == 1_746
    assert sum(
        len(
            cast(
                tuple[dict[str, object], ...],
                record["restricted_stretching_polynomial"],
            )
        )
        for record in records
    ) == 354
    _cycle_records(records)


def test_eight_support_proof_records_scope_dependencies_and_cycle_closures() -> None:
    text = PROOF_PATH.read_text()
    assert "3,381,098,545" in text
    assert "1,923,744" in text
    assert "92" in text
    assert "768 |t|^2 = -99 |v|^2" in text
    assert "256 |t|^2 = -35 |v|^2" in text
    assert "(1216/40) |alpha|^2 = -17" in text
    assert "actual absent set" in text.lower()
    assert "bandwidth-one" in text.lower()
    assert "seven-support" in text.lower()
    assert "not a proof" in text.lower()



def _rows_by_character(
    record: dict[str, object],
) -> dict[tuple[Mode, int], IntegerPolynomial]:
    rows = cast(
        tuple[dict[str, object], ...],
        record["complete_restricted_outer_rows"],
    )
    return {
        (cast(Mode, row["output"]), cast(int, row["polarization"])): _row_polynomial(row)
        for row in rows
    }


def _cycle_records(
    certificate_records: tuple[dict[str, object], ...],
) -> tuple[dict[str, object], ...]:
    first_rows = _rows_by_character(certificate_records[30])
    assert first_rows[((0, -2, -3), 1)] == {
        (12, 21): -24,
        (17, 18): 11,
    }
    assert first_rows[((0, -1, -3), 1)] == {
        (7, 21): -32,
        (12, 18): -9,
    }
    assert first_rows[((0, -1, 0), 0)] == {
        (10, 17): 1,
        (12, 15): -1,
    }
    assert first_rows[((0, -2, 3), 1)] == {
        (10, 19): 24,
        (13, 15): -11,
    }

    second_rows = _rows_by_character(certificate_records[81])
    assert second_rows[((-2, 2, -3), 1)] == {
        (12, 21): 128,
        (17, 18): -56,
    }
    assert second_rows[((-1, 1, -3), 1)] == {
        (7, 21): 128,
        (12, 18): 40,
    }
    assert second_rows[((-1, 1, 0), 0)] == {
        (10, 17): -8,
        (12, 15): 8,
    }
    assert second_rows[((-2, 2, 3), 1)] == {
        (10, 19): -128,
        (13, 15): 56,
    }

    third_rows = _rows_by_character(certificate_records[85])
    assert third_rows[((0, 0, -1), 0)] == {
        (7, 17): 4,
        (9, 15): -4,
    }
    assert third_rows[((-3, 3, -2), 1)] == {
        (15, 21): -160,
        (17, 20): 76,
    }
    assert third_rows[((-3, 3, -1), 1)] == {
        (13, 21): -256,
        (15, 20): -68,
    }

    records = (
        {
            "orbit_index": 30,
            "mask": certificate_records[30]["mask"],
            "support": certificate_records[30]["support"],
            "normal_indices": {"e": 12, "f": 17, "g": 15},
            "forced_nonzero_indices": {"u": 13, "v": 18, "w": 19, "t": 21},
            "zero_branch": "e=0 forces f=g=0",
            "nonzero_branch": "768*abs(t)^2=-99*abs(v)^2",
            "conclusion": "e=f=g=0 and every stretching monomial vanishes",
        },
        {
            "orbit_index": 81,
            "mask": certificate_records[81]["mask"],
            "support": certificate_records[81]["support"],
            "normal_indices": {"e": 12, "f": 17, "g": 15},
            "forced_nonzero_indices": {"u": 13, "v": 18, "w": 19, "t": 21},
            "zero_branch": "e=0 forces f=g=0",
            "nonzero_branch": "256*abs(t)^2=-35*abs(v)^2",
            "conclusion": "e=f=g=0 and every stretching monomial vanishes",
        },
        {
            "orbit_index": 85,
            "mask": certificate_records[85]["mask"],
            "support": certificate_records[85]["support"],
            "normal_indices": {"e": 13, "f": 15, "g": 17},
            "forced_nonzero_indices": {"W": 20, "T": 21},
            "zero_branch": "f=0 forces e=g=0",
            "nonzero_branch": "(1216/40)*abs(alpha)^2=-17",
            "conclusion": "e=f=g=0 and every stretching monomial vanishes",
        },
    )
    serialized = "".join(
        json.dumps(record, sort_keys=True, separators=(",", ":")) + "\n"
        for record in records
    )
    assert hashlib.sha256(serialized.encode()).hexdigest() == CYCLE_DIGEST
    return records
