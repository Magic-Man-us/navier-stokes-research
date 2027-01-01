from __future__ import annotations

import hashlib
import json
import math
import os
import shutil
import subprocess
from collections import Counter, defaultdict
from pathlib import Path
from typing import cast

import pytest
import test_bandwidth_two_eight_support_obstruction as eight
import test_bandwidth_two_five_support_obstruction as five
import test_bandwidth_two_seven_support_obstruction as seven
import test_bandwidth_two_six_support_obstruction as six

type Mode = tuple[int, int, int]
type Support = tuple[Mode, ...]
type Variable = tuple[Mode, int]

ROOT = Path(__file__).resolve().parents[1]
SOURCE_PATH = ROOT / "proofs" / "bandwidth-two-ten-rank-three-verify.cpp"
PROOF_PATH = ROOT / "proofs" / "bandwidth-two-ten-rank-three-obstruction.md"
FRONTIER_SHA256 = "e0de97521ad3b4cfabd9733d9a34e52b14b7d01c33787d4184724da307860e5f"
TENSOR_SHA256 = "c2e767d5b385d20eff528802ad45b26b36b70371ff4cb37fa4c50d2a51da557a"
SIZE_NINE_SHA256 = "96604a0d6f1e856f38fac3145355e1a32ef7bf72babd3ee3c02b22f025dfaf20"
PARITY_SHA256 = "fddeb4c39a60fb6386b621ef57d8beb67000f3bf4a082731c10df86476b20614"
ORACLE_SHA256 = "68068fef6dff5309244f00a094537ce00b5778bf990775a0891dd8c86e5a9458"
RANK_THREE_ALL_ZERO_MASK = 1_407_392_176_685_570
FRONTIER_MASKS = (
    1023,
    1535,
    1791,
    1919,
    2015,
    2031,
    2039,
    2559,
    2815,
    3007,
    3039,
    3055,
    3063,
    3067,
    3069,
    3070,
    3551,
    3581,
    3582,
    4047,
    4055,
    4078,
    962076737539,
    1511832551427,
    1786710458371,
    1924149411843,
    2061586268163,
    2061587316739,
    2061587841027,
    2061588103171,
    2061588234243,
    2061588365313,
    2061588365314,
    2611344179203,
    2886222086147,
    3161097895939,
    3161098944515,
    3161099468803,
    3161099730947,
    3161099862019,
    3161099993089,
    3161099993090,
    3710853709827,
    3710854758403,
    3710855806977,
    3710855806978,
    4260608475139,
    4260608999427,
    4260609261571,
    4260609392643,
    4260609523713,
    4260609523714,
    4260610048003,
    4260610310147,
    4260610572289,
    4260610572290,
    4260611096577,
    4260611096578,
    43983286476800,
    61576275091456,
    299067737654344,
    9042394534682624,
    9051188446273544,
)
BUCKET_SHA256 = (
    "29af3f7c6fdbe3469328674ca11397f476fb76c933058fbc2e965aba0e5c415a",
    "04f552b702f1eeaa1573fef72c6dcb7d771ac201f092232fd33e844fa845da1d",
    "681d4f6159a1464569def5f216291b78a7a8ecd48ab5580c8e9345b982131af4",
    "4aeb8a72cdb0849ca06d8a23ef04517728f257b491009049a396ad7bcb4432c2",
    "39723d6db076cf16b9e4760a5fde27f9920b954554f61dcf054b155293108f16",
    "444703543f30914630e6b309c4a4e82a28a850d44b4af0e202597871a6b3b0e5",
    "a0c940ffd9f590aa587d2c26aff1f005e23f394b6690bcc7bd9c26ae447cf0f7",
    "9e13c5d98fb4c0045525cceae4e8606eb73e009a6a183d8c2297ebe6d504c37a",
    "526960a5c9c6baff8e1b771c3c50471cd358c69afe993152f57f4ae84866d1d7",
    "9cc4e27721ab9819ea964ad009d60b0d4395b52621599f370e38cead7002546d",
    "0b6712f095545f770de9abc9160f2673e97df554746eba2d89d004314b2e241d",
    "be8b31499166fcd0ed6aa3174061af759dd37f0bb86c48330310cc28040ad553",
    "38debd9214a67fd556d01f2b95da85c031945930fc69dfecbdc4cb359ecc5d54",
    "7ff5524532940f9950d9dbf608ba11fd562025efc0d1d23b76f7d420ab53803a",
    "53fb97ed97591a61e1cd42b324d76a2270154df3701a95892f3a68ca7183387e",
    "00d2770d0a3fa0cb69b79b57f57c3e5dea973dd61a74651d002bbe9e6ded127a",
    "121d0adea1d1b9c4a69468db90323b4c186afd24b596c97b13dd030036ce4932",
    "164f677860992e18fb18d0cec6c9a730587ae6b2197018b90c7633a74d8f7de2",
    "565967c42611c999557bd936da9515191c53d408fad6edfadc1535562fa65bda",
    "8173348891ffedd06fa6e04ae0d3f234cf365838f58d629e6d1757a2bf871f62",
    "e5e584cea76ec645abb532cb02b97fff3f26e95e0f2d2302e9ed0cb15a7d72a0",
    "23f17d4436bea502c3923cdf64baa0e0d99565695ec73c079c097594d51420bf",
    "1bf35974808d16f609c41817cc07c3fa815c2c7a5d79ff467cfb98b421e08b8e",
    "9cd5e2f72f9d7fdc43f7269b4eaacba01420064761e7bc94bbd37aec994358e3",
    "41b7e4e4046a2a67f94e14d92156fe8602e777c20c1ca5d9b20ae52696e89110",
    "4eee2750a6951dca8d0123658c5bb46e513584fd54ff46be33f911a989dd82a5",
    "3d565c19593dd49414cd9bbb9730aea53358caf3f6a0932c3521d44d9e3bb990",
    "e57100482429f4a2611fa4779b371d5dea4a2025077710a04f21db814d2beeef",
    "725dcbb517fc64fd13ab2daeefe78d7e7e8e9deb20341d9364bced54ae76759f",
    "a1ece572fca996bd7f0555a01459da16d83d605a7f5e58e737cbcb9af7cda410",
    "770015281ca6f5900d94c8612c8c128528e18701ca108893be16f45529293ca1",
    "0464a1049d17b4d0999bc11974e0e85ff6412b3b55119b9c65b7a0bc5a9dc03e",
)


def positive(mode: Mode) -> bool:
    return mode > (0, 0, 0)


def representatives() -> tuple[Mode, ...]:
    result = tuple(
        (x, y, z)
        for x in range(-2, 3)
        for y in range(-2, 3)
        for z in range(-2, 3)
        if (x, y, z) != (0, 0, 0) and positive((x, y, z))
    )
    assert len(result) == 62
    return result


def support_from_mask(mask: int, reps: tuple[Mode, ...]) -> tuple[Mode, ...]:
    support = tuple(reps[index] for index in range(62) if mask & (1 << index))
    assert len(support) == 10
    return support


def restriction_data(
    support: Support,
) -> tuple[tuple[Mode, ...], tuple[Variable, ...], dict[Variable, Mode]]:
    labels: dict[Mode, Mode] = {}
    for _output, left, right in seven._generic_pairs(support):
        normal = seven._primitive(seven._cross(seven._canonical(left), seven._canonical(right)))
        for endpoint in (left, right):
            representative = seven._canonical(endpoint)
            assert representative not in labels or labels[representative] == normal
            labels[representative] = normal
    variables: list[Variable] = []
    vectors: dict[Variable, Mode] = {}
    for mode in sorted(seven._signed_support(support)):
        representative = seven._canonical(mode)
        basis: tuple[Mode, ...] = (
            (seven._cross(labels[representative], representative),)
            if representative in labels
            else seven._transverse_basis(mode)
        )
        for polarization, vector in enumerate(basis):
            variable = (mode, polarization)
            variables.append(variable)
            vectors[variable] = vector
    return tuple(sorted(labels)), tuple(variables), vectors


def outer_rows(
    support: Support,
    variables: tuple[Variable, ...],
    vectors: dict[Variable, Mode],
) -> tuple[dict[str, object], ...]:
    rows: list[dict[str, object]] = []
    for output in sorted(seven._absent_set(seven._signed_support(support))):
        for polarization, output_vector in enumerate(seven._transverse_basis(output)):
            polynomial = seven._derivative_polynomial(output, output_vector, variables, vectors)
            if polynomial:
                rows.append(
                    {
                        "output": output,
                        "polarization": polarization,
                        "variation_vector": output_vector,
                        "terms": seven._integer_terms(polynomial),
                    }
                )
    return tuple(rows)


def certificate_record(
    orbit_index: int,
    frontier: dict[str, object],
) -> dict[str, object]:
    support = cast(Support, frontier["support"])
    forced, variables, vectors = restriction_data(support)
    rows = outer_rows(support, variables, vectors)
    stretching = seven._stretching_polynomial(variables, vectors)
    eight._assert_hermitian_signs(variables, rows, stretching)
    zero, steps, terminal = eight._propagate_outer_rows(variables, forced, rows)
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


def _frontier_records() -> tuple[dict[str, object], ...]:
    reps = representatives()
    records: list[dict[str, object]] = []
    for orbit_index, mask in enumerate(FRONTIER_MASKS):
        support = support_from_mask(mask, reps)
        frontier: dict[str, object] = {
            "mask": mask,
            "support": support,
            "support_rank": five._rank_of_support(support),
            "orbit_size": six._orbit_size(support),
        }
        records.append(certificate_record(orbit_index, frontier))
    return tuple(records)


def _serialized_records(records: tuple[dict[str, object], ...]) -> str:
    return "".join(
        json.dumps(record, sort_keys=True, separators=(",", ":")) + "\n" for record in records
    )


def _summary(path: Path) -> dict[str, str]:
    return dict(line.split("=", 1) for line in path.read_text().splitlines())


def _run(command: tuple[str, ...], timeout: int) -> None:
    result = subprocess.run(command, check=False, capture_output=True, text=True, timeout=timeout)
    assert result.returncode == 0, result.stderr
    assert result.stderr == ""


@pytest.fixture(scope="session")
def ten_executable(
    tmp_path_factory: pytest.TempPathFactory,
) -> Path:
    compiler = shutil.which("g++")
    assert compiler is not None, "the exhaustive certificate requires GCC with OpenMP"
    output_directory = tmp_path_factory.mktemp("bandwidth-two-ten-build")
    executable = output_directory / "verify-ten"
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
    return executable


def test_parity_loophole_and_small_oracle_are_exact(
    ten_executable: Path,
    tmp_path: Path,
) -> None:
    parity = tmp_path / "parity.txt"
    oracle = tmp_path / "oracle.txt"
    _run((str(ten_executable), "parity", str(parity)), 120)
    _run((str(ten_executable), "oracle", "18", str(oracle)), 120)
    assert hashlib.sha256(parity.read_bytes()).hexdigest() == PARITY_SHA256
    assert hashlib.sha256(oracle.read_bytes()).hexdigest() == ORACLE_SHA256


@pytest.fixture(scope="session")
def exhaustive_size_ten(
    tmp_path_factory: pytest.TempPathFactory,
    ten_executable: Path,
) -> tuple[Path, dict[str, str], tuple[int, ...]]:
    if os.environ.get("NS_RUN_SIZE_TEN_EXHAUSTIVE") != "1":
        pytest.skip("set NS_RUN_SIZE_TEN_EXHAUSTIVE=1 for the 15-minute, 13-GiB census")
    output_directory = tmp_path_factory.mktemp("bandwidth-two-ten")

    thread_count = min(28, os.cpu_count() or 1)
    thread_text = str(thread_count)
    parity = output_directory / "parity.txt"
    oracle = output_directory / "oracle.txt"
    size_nine = output_directory / "size9-orbits.bin"
    size_nine_summary = output_directory / "size9-summary.txt"
    emit_summary = output_directory / "emit-summary.txt"
    merge_summary = output_directory / "merge-summary.txt"
    classification_summary = output_directory / "classification-summary.txt"
    frontier = output_directory / "frontier.txt"
    _run((str(ten_executable), "parity", str(parity)), 120)
    _run((str(ten_executable), "oracle", "18", str(oracle)), 120)
    _run(
        (
            str(ten_executable),
            "size9",
            thread_text,
            str(size_nine),
            str(size_nine_summary),
        ),
        900,
    )
    _run(
        (
            str(ten_executable),
            "emit",
            thread_text,
            str(size_nine),
            str(output_directory),
            str(emit_summary),
        ),
        600,
    )
    _run(
        (
            str(ten_executable),
            "merge",
            thread_text,
            thread_text,
            str(output_directory),
            str(merge_summary),
        ),
        900,
    )
    _run(
        (
            str(ten_executable),
            "classify",
            thread_text,
            str(output_directory),
            str(frontier),
            str(classification_summary),
        ),
        1_800,
    )

    assert _summary(size_nine_summary) == {
        "size_eight_raw_supports": "45800223",
        "size_eight_parent_orbits": "1923744",
        "extension_occurrences": "103882176",
        "parent_child_orbits": "25573784",
        "minimal_option_products": "818082",
        "minimal_generated_candidates": "11831958",
        "minimal_labeled_supports": "235416",
        "minimal_orbits": "9820",
        "size_nine_raw_orbits": "25583604",
        "binary_bytes": "204668832",
    }
    assert _summary(emit_summary) == {
        "threads": thread_text,
        "size_nine_parent_orbits": "25583604",
        "children_per_parent": "53",
        "extension_occurrences": "1355931012",
        "occurrence_bytes": "10847448096",
        "occurrence_fingerprint": (
            "ada323896095bcfb1889e0118b2cec25baa7485900ca7e9a4dc6afc5a503bd03"
        ),
    }
    merged = _summary(merge_summary)
    assert merged["extension_occurrences"] == "1355931012"
    assert merged["unique_canonical_orbits"] == "272834323"
    assert merged["duplicate_occurrences"] == "1083096689"
    assert merged["canonical_fingerprint"] == (
        "e65e94d02699b040fb20c74fc7c903436c0c520635b0c8f9a2325834d1869154"
    )
    assert sum(int(value) for value in merged["bucket_occurrence_counts"].split(",")) == (
        1_355_931_012
    )
    assert sum(int(value) for value in merged["bucket_unique_counts"].split(",")) == 272_834_323
    assert hashlib.sha256(parity.read_bytes()).hexdigest() == PARITY_SHA256
    assert hashlib.sha256(oracle.read_bytes()).hexdigest() == ORACLE_SHA256
    assert hashlib.sha256(size_nine.read_bytes()).hexdigest() == SIZE_NINE_SHA256
    for bucket, expected in enumerate(BUCKET_SHA256):
        path = output_directory / f"unique-b{bucket:02d}-00.bin"
        assert hashlib.sha256(path.read_bytes()).hexdigest() == expected
    frontier_bytes = frontier.read_bytes()
    assert hashlib.sha256(frontier_bytes).hexdigest() == FRONTIER_SHA256
    masks = tuple(int(line) for line in frontier_bytes.decode().splitlines())
    assert masks == FRONTIER_MASKS
    return output_directory, _summary(classification_summary), masks


def test_frontier_tensor_taxonomy_is_exact() -> None:
    records = _frontier_records()
    assert len(FRONTIER_MASKS) == len(set(FRONTIER_MASKS)) == 63
    assert tuple(sorted(FRONTIER_MASKS)) == FRONTIER_MASKS
    serialized = _serialized_records(records)
    assert hashlib.sha256(serialized.encode()).hexdigest() == TENSOR_SHA256
    assert Counter(cast(str, record["outcome"]) for record in records) == {
        "exact_support_contradiction": 4,
        "propagation_kills_stretching": 24,
        "stretching_identically_zero": 2,
        "residual_cycle": 33,
    }
    assert Counter(cast(int, record["support_rank"]) for record in records) == {2: 58, 3: 5}
    assert Counter(cast(int, record["orbit_size"]) for record in records) == {
        3: 4,
        4: 1,
        6: 16,
        12: 42,
    }
    assert (
        sum(
            len(cast(tuple[object, ...], record["complete_restricted_outer_rows"]))
            for record in records
        )
        == 3_168
    )
    assert (
        sum(
            len(cast(tuple[object, ...], record["restricted_stretching_polynomial"]))
            for record in records
        )
        == 1_268
    )


def _independent_add(left: Mode, right: Mode) -> Mode:
    return left[0] + right[0], left[1] + right[1], left[2] + right[2]


def _independent_negate(mode: Mode) -> Mode:
    return -mode[0], -mode[1], -mode[2]


def _independent_dot(left: Mode, right: Mode) -> int:
    return sum(first * second for first, second in zip(left, right, strict=True))


def _independent_cross(left: Mode, right: Mode) -> Mode:
    return (
        left[1] * right[2] - left[2] * right[1],
        left[2] * right[0] - left[0] * right[2],
        left[0] * right[1] - left[1] * right[0],
    )


def _independent_norm_squared(mode: Mode) -> int:
    return _independent_dot(mode, mode)


def _independent_canonical(mode: Mode) -> Mode:
    return mode if positive(mode) else _independent_negate(mode)


def _independent_primitive(mode: Mode) -> Mode:
    common = math.gcd(*(abs(value) for value in mode))
    return _independent_canonical((mode[0] // common, mode[1] // common, mode[2] // common))


def _independent_transverse_basis(mode: Mode) -> tuple[Mode, Mode]:
    representative = _independent_canonical(mode)
    reference = (0, 1, 0) if representative[1:] == (0, 0) else (1, 0, 0)
    first = _independent_cross(reference, representative)
    return first, _independent_cross(representative, first)


def _independent_generic_pairs(support: Support) -> tuple[tuple[Mode, Mode, Mode], ...]:
    signed = tuple(sorted((*support, *(_independent_negate(mode) for mode in support))))
    representations: defaultdict[Mode, set[tuple[Mode, Mode]]] = defaultdict(set)
    for left_index, left in enumerate(signed):
        for right in signed[left_index:]:
            representations[_independent_add(left, right)].add((left, right))
    signed_set = set(signed)
    result: list[tuple[Mode, Mode, Mode]] = []
    for output, pairs in representations.items():
        if output == (0, 0, 0) or output in signed_set or len(pairs) != 1:
            continue
        left, right = next(iter(pairs))
        if (
            _independent_cross(left, right) != (0, 0, 0)
            and len(
                {
                    _independent_norm_squared(left),
                    _independent_norm_squared(right),
                    _independent_norm_squared(output),
                }
            )
            == 3
        ):
            result.append((output, left, right))
    return tuple(sorted(result))


def _independent_restriction_data(
    support: Support,
) -> tuple[dict[Mode, Mode], tuple[Variable, ...], dict[Variable, Mode]]:
    labels: dict[Mode, Mode] = {}
    for _output, left, right in _independent_generic_pairs(support):
        normal = _independent_primitive(
            _independent_cross(_independent_canonical(left), _independent_canonical(right))
        )
        for endpoint in (left, right):
            representative = _independent_canonical(endpoint)
            assert representative not in labels or labels[representative] == normal
            labels[representative] = normal
    variables: list[Variable] = []
    vectors: dict[Variable, Mode] = {}
    signed = sorted((*support, *(_independent_negate(mode) for mode in support)))
    for mode in signed:
        representative = _independent_canonical(mode)
        basis = (
            (_independent_cross(labels[representative], representative),)
            if representative in labels
            else _independent_transverse_basis(mode)
        )
        for polarization, vector in enumerate(basis):
            variable = (mode, polarization)
            variables.append(variable)
            vectors[variable] = vector
    return labels, tuple(variables), vectors


def _independent_trilinear(
    first_mode: Mode,
    first_vector: Mode,
    second_mode: Mode,
    second_vector: Mode,
    third_mode: Mode,
    third_vector: Mode,
) -> int:
    if _independent_add(_independent_add(first_mode, second_mode), third_mode) != (0, 0, 0):
        return 0
    return _independent_norm_squared(first_mode) * _independent_dot(
        first_vector,
        _independent_cross(second_vector, _independent_cross(third_mode, third_vector)),
    )


def _independent_derivative_row(
    output: Mode,
    output_vector: Mode,
    variables: tuple[Variable, ...],
    vectors: dict[Variable, Mode],
) -> dict[tuple[int, int], int]:
    polynomial: defaultdict[tuple[int, int], int] = defaultdict(int)
    for left_index in range(len(variables)):
        for right_index in range(left_index, len(variables)):
            orderings = (
                ((left_index, right_index),)
                if left_index == right_index
                else ((left_index, right_index), (right_index, left_index))
            )
            coefficient = 0
            for ordered_left, ordered_right in orderings:
                left = variables[ordered_left]
                right = variables[ordered_right]
                coefficient += _independent_trilinear(
                    output, output_vector, left[0], vectors[left], right[0], vectors[right]
                )
                coefficient += _independent_trilinear(
                    left[0], vectors[left], output, output_vector, right[0], vectors[right]
                )
                coefficient += _independent_trilinear(
                    left[0], vectors[left], right[0], vectors[right], output, output_vector
                )
            polynomial[(left_index, right_index)] += coefficient
    return {monomial: coefficient for monomial, coefficient in polynomial.items() if coefficient}


def test_all_five_rank_three_frontier_orbits_are_closed() -> None:
    records = _frontier_records()
    rank_three = tuple(record for record in records if record["support_rank"] == 3)
    assert tuple(record["orbit_index"] for record in rank_three) == (58, 59, 60, 61, 62)
    assert all(record["outcome"] == "exact_support_contradiction" for record in rank_three[:4])
    assert tuple(record["terminal"] for record in rank_three[:4]) == (
        "nonzero_outer_row:(-2, 0, -4):1",
        "nonzero_outer_row:(-3, 0, -3):0",
        "nonzero_outer_row:(-4, 1, 1):1",
        "zero_supported_mode:(2, 1, -1)",
    )

    final = rank_three[-1]
    assert final["outcome"] == "residual_cycle"
    assert final["mask"] == 9_051_188_446_273_544
    support = cast(Support, final["support"])
    labels, variables, vectors = _independent_restriction_data(support)
    assert tuple(sorted(labels)) == ((0, 1, -1), (2, -1, 1), (2, 1, -1))
    assert variables[26:28] == (((1, 1, -2), 0), ((1, 1, -2), 1))
    assert variables[32] == ((2, -1, 1), 0)
    assert variables[33] == ((2, 1, -1), 0)
    first = _independent_derivative_row(
        (-3, -2, 3), _independent_transverse_basis((-3, -2, 3))[0], variables, vectors
    )
    second = _independent_derivative_row(
        (-3, 0, 1), _independent_transverse_basis((-3, 0, 1))[0], variables, vectors
    )
    assert first == {(26, 33): -544, (27, 33): -288}
    assert second == {(26, 32): -56, (27, 32): -72}
    determinant = first[(26, 33)] * second[(27, 32)] - first[(27, 33)] * second[(26, 32)]
    assert determinant == 23_040


def test_rank_three_all_zero_orbit_is_included() -> None:
    support = support_from_mask(RANK_THREE_ALL_ZERO_MASK, representatives())
    assert support == (
        (0, 0, 2),
        (0, 2, 0),
        (1, -2, 0),
        (1, 0, -2),
        (1, 0, -1),
        (1, 0, 1),
        (1, 0, 2),
        (1, 2, 0),
        (2, 0, -1),
        (2, 0, 1),
    )
    assert five._rank_of_support(support) == 3
    certificate = six._planarity_certificate(support)
    assert certificate["reason"] == "all_active_triads_zero"


def test_exhaustive_size_ten_census_matches_the_sealed_certificate(
    exhaustive_size_ten: tuple[Path, dict[str, str], tuple[int, ...]],
) -> None:
    output_directory, summary, masks = exhaustive_size_ten
    assert masks == FRONTIER_MASKS
    assert summary["raw_orbits"] == "272834323"
    assert summary["weighted_raw_supports"] == "6541777383"
    assert summary["canonical_fingerprint"] == (
        "e65e94d02699b040fb20c74fc7c903436c0c520635b0c8f9a2325834d1869154"
    )
    assert summary["labeled_fingerprint"] == (
        "1bdba371b8833872543c9185d8914e9207e29a98dca0aa1f1ff919dd9c74cb3e"
    )
    assert summary["classic_conflict"] == summary["directed_conflict"] == "272834256"
    assert summary["classic_all_zero"] == summary["directed_all_zero"] == "4"
    assert summary["classic_unresolved"] == summary["directed_unresolved"] == "63"
    assert summary["populated_edge_conflict"] == "272493111"
    assert summary["rank_one"] == "0"
    assert summary["rank_two"] == "61"
    assert summary["rank_three"] == "272834262"
    assert summary["rank_three_all_zero_example"] == str(RANK_THREE_ALL_ZERO_MASK)
    assert summary["frontier_orbits"] == "63"
    assert summary["frontier_fingerprint"] == (
        "680593ff79c6f97341fd4269c5cf538b108a22ede9cfabee70aa6b747757b03c"
    )
    assert summary["frontier_rank_two"] == "58"
    assert summary["frontier_rank_three"] == "5"
    expected_cross_tab = {
        "rank_1_classic_conflict": "0",
        "rank_1_classic_all_zero": "0",
        "rank_1_classic_unresolved": "0",
        "rank_1_directed_conflict": "0",
        "rank_1_directed_all_zero": "0",
        "rank_1_directed_unresolved": "0",
        "rank_2_classic_conflict": "0",
        "rank_2_classic_all_zero": "3",
        "rank_2_classic_unresolved": "58",
        "rank_2_directed_conflict": "0",
        "rank_2_directed_all_zero": "3",
        "rank_2_directed_unresolved": "58",
        "rank_3_classic_conflict": "272834256",
        "rank_3_classic_all_zero": "1",
        "rank_3_classic_unresolved": "5",
        "rank_3_directed_conflict": "272834256",
        "rank_3_directed_all_zero": "1",
        "rank_3_directed_unresolved": "5",
    }
    assert {key: summary[key] for key in expected_cross_tab} == expected_cross_tab
    assert {
        int(size.removeprefix("orbit_size_")): int(count)
        for size, count in summary.items()
        if size.startswith("orbit_size_") and int(count) != 0
    } == {3: 65, 4: 49, 6: 5_140, 8: 7, 12: 512_616, 24: 272_316_446}
    assert sum(path.stat().st_size for path in output_directory.glob("occ-*.bin")) == 10_847_448_096
    unique_bytes = sum(path.stat().st_size for path in output_directory.glob("unique-*.bin"))
    assert unique_bytes == 2_182_674_584


def test_proof_records_the_exact_scope_and_reproduction_contract() -> None:
    text = PROOF_PATH.read_text()
    required = (
        "at most ten positive Hermitian representatives",
        "rank three",
        "35,035",
        "18,854",
        "25,583,604",
        "1,355,931,012",
        "272,834,323",
        "6,541,777,383",
        FRONTIER_SHA256,
        "23,040",
        "13 GiB",
        "not a proof of global\nregularity",
    )
    assert all(phrase in text for phrase in required)
