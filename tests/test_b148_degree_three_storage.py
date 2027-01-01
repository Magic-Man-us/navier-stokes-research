from __future__ import annotations

import hashlib
from fractions import Fraction
from functools import cache
from pathlib import Path

import pytest
import test_b96_first_picard_entry_frontier as b96
import test_b147_signed_energy_adjoint as b147
from pydantic import ValidationError

from ns_persistence.certification.degree_three_storage import (
    B148DegreeThreeStorageCertificate,
    DegreeThreeStorageError,
    build_b148_degree_three_storage_certificate,
)
from ns_persistence.certification.signed_energy_adjoint import (
    EXPECTED_MATHEMATICAL_DIGEST as B147_MATHEMATICAL_DIGEST,
)

type SourceLock = tuple[str, str]

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
EXPECTED_MATHEMATICAL_DIGEST = "8011956bdada857d597f809eee39a94c3887ae7413faf23547123944bbe7fc7e"
SOURCE_LOCKS: tuple[SourceLock, ...] = (
    (
        "proofs/b148-degree-three-storage-boundary.md",
        "7fed1b3d18a9f4b41c9dc0356f1a5c215311f91fcaa9642bb2bbf0fc8b96c576",
    ),
    (
        "src/ns_persistence/certification/degree_three_storage.py",
        "14b2176a0c9bd9d4eaeb3d8e29f2da6d76da7cd5c12281249e8b59cf23a8a52c",
    ),
    (
        "research/b148-python-findings.md",
        "ea528e2dc7d1190c03453cc9abdd48c42b496e4c04a7d2c150e3f052cbcda6ad",
    ),
    (
        "research/b148-python-design.md",
        "a48fbda80a765270d500cc2b02a6fa30410d748f8a194dca403a67dfe1c883e2",
    ),
    (
        "research/b148-degree-three-storage-preflight.md",
        "34f7d39f0827c6f4be9c32e9ebe4bb362a92ffbcc8d915577e0239147e636ba7",
    ),
    (
        "research/b148-degree-three-storage-review.md",
        "27a415843b514490d48c17e68d2ac9c7b4bdf8818a77674582561d692df356a8",
    ),
    (
        "proofs/b147-signed-energy-adjoint-obstruction.md",
        "abf7287f14b776520117a6f61b31ad49cb9c5790e1cf8518749d7b88425f8deb",
    ),
    (
        "src/ns_persistence/certification/signed_energy_adjoint.py",
        "ad97ad7252dcd23514e868650e54dbee1f3b87341ce4b3d2c19741365ce66903",
    ),
    (
        "tests/test_b147_signed_energy_adjoint.py",
        "bf6a5a2b0bc8207180601445c8acd18e14e2c2e952ce0f96ceda47b301c4d537",
    ),
    (
        "research/b147-python-findings.md",
        "515ad40cbe932837a78d43d4416b201fd0cbdf7fe9f60854a4bbab74a55de93c",
    ),
    (
        "research/b147-python-design.md",
        "8dd602e1c26c09ce68aed55541fe7d5b33217a627afb7214b8bf1b6fca0c127a",
    ),
    (
        "research/b147-signed-energy-adjoint-preflight.md",
        "06f8eafa1c927d687fc7b892c9cefd69dd48bab245fe005d6e90ee5f11acf4b4",
    ),
    (
        "research/b147-signed-energy-adjoint-review.md",
        "fba05e53ff6f3633415fe7d976401f56833af1adc690f4a0e5bc4e233fec8e57",
    ),
    (
        "proofs/b146-tail-allowance.md",
        "1e1e3766a0e38b2752fa3cb4f97bf8a819534efccfd59580fb3cf6235f65d315",
    ),
    (
        "src/ns_persistence/certification/tail_allowance.py",
        "63106ebb79ec0ed8911982b7048a6db28eeb9b4702504eb6fd1d5d9b92bda793",
    ),
    (
        "tests/test_b146_tail_allowance.py",
        "636d7265a11b0ad45c19d6d48a44018aabe96a11bf11779ee15e6efe534f3250",
    ),
    (
        "proofs/b145-second-feedback.md",
        "b1afbc073e8fe18189598fc83cd158ad089dde7d6a594852a6dcfea49b70b3ff",
    ),
    (
        "src/ns_persistence/certification/second_feedback.py",
        "ba78c5ad9b2298eaf724e536cef85099884989c8f7f692b34ca0767c964be2b3",
    ),
    (
        "tests/test_b145_second_feedback.py",
        "2cbb84b9df47a28384ea460ee64bd91075988b56ce2f34722e23af9ea13707f5",
    ),
    (
        "proofs/b144-first-feedback.md",
        "bf4df71398357ab92074e991ee216ff9b6f459665f92d2786c3bc85e1e9e4fc6",
    ),
    (
        "src/ns_persistence/certification/first_feedback.py",
        "01f9880130e88e74ab6b0a709d69dd90f86ede5a0013b1b711504793dfde80a9",
    ),
    (
        "tests/test_b144_first_feedback.py",
        "47e594551ca015b3b615a258accbf6cd9033f989f9dec26401015c74896e58c0",
    ),
    ("pyproject.toml", "82ef6e288e9ffd153ddfc041db1e48506dd16d6534113156b05bfa40e1807715"),
    (
        "src/ns_persistence/types.py",
        "6e834b200ebe584fe85f81b12c5d98ba1e7cee2c6b076e35347a47eceb65f416",
    ),
)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


@cache
def _certificate() -> B148DegreeThreeStorageCertificate:
    return build_b148_degree_three_storage_certificate(
        b147._certificate(),
        b96._launch(),
    )


def test_source_replay_attaches_b147_and_the_frozen_launch() -> None:
    source = _certificate().source

    assert source.b147_schema_version == "b147-signed-energy-adjoint-v1"
    assert source.b147_mathematical_digest == B147_MATHEMATICAL_DIGEST
    assert source.launch_support_count == 44
    assert source.launch_digest == (
        "090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4"
    )
    assert source.launch_energy_strict_lower == 868_276**2
    assert source.b146_signed_cap == Fraction(
        150_406_478_727_049,
        250_000_000,
    )
    assert source.first_partner_absent_from_launch
    assert source.second_partner_absent_from_launch
    assert source.predecessor_certificate_strictly_revalidated

    forged_source = source.model_copy(update={"launch_digest": "0" * 64})
    with pytest.raises(ValidationError):
        type(source).model_validate_json(forged_source.model_dump_json(), strict=True)

    drifted_launch = dict(b96._launch())
    drifted_launch.pop(sorted(drifted_launch)[0])
    with pytest.raises(DegreeThreeStorageError):
        build_b148_degree_three_storage_certificate(b147._certificate(), drifted_launch)


def test_finite_quadratic_normal_form_cancels_the_target_pair_exactly() -> None:
    quadratic = _certificate().quadratic_normal_form

    assert quadratic.target_mode == (-338, 1_690, 0)
    assert quadratic.target_rate == 2_970_344
    assert quadratic.low_mode == (0, 0, 1)
    assert quadratic.partner_mode == (-338, 1_690, -1)
    assert quadratic.pair_heat_rate == 2_970_346
    assert tuple((atom.rate, atom.coefficient) for atom in quadratic.q_atoms) == (
        (2_970_344, Fraction(1)),
    )
    assert tuple((atom.rate, atom.coefficient) for atom in quadratic.g_atoms) == (
        (2_970_344, Fraction(1, 2)),
        (2_970_346, Fraction(-1, 2)),
    )
    assert quadratic.g_initial_value == 0
    assert quadratic.g_prime_plus_pair_rate_g_equals_q
    assert quadratic.quadratic_pair_cancelled_on_full_transverse_fiber
    assert quadratic.storage_vanishes_on_frozen_launch

    forged_atom = quadratic.q_atoms[0].model_copy(update={"coefficient": Fraction(2)})
    forged_quadratic = quadratic.model_copy(update={"q_atoms": (forged_atom,)})
    with pytest.raises(ValidationError):
        type(quadratic).model_validate_json(forged_quadratic.model_dump_json(), strict=True)


def test_selected_cubic_witness_replays_both_bilinear_layers() -> None:
    witness = _certificate().cubic_witness

    assert witness.first_mode == (0, 0, 1)
    assert witness.second_mode == (-338, 1_690, -2)
    assert witness.inner_output_mode == (-338, 1_690, -1)
    assert witness.first_vector == (
        (Fraction(-338), Fraction(0)),
        (Fraction(1_690), Fraction(0)),
        (Fraction(0), Fraction(0)),
    )
    assert witness.second_vector == (
        (Fraction(0), Fraction(1_690)),
        (Fraction(0), Fraction(338)),
        (Fraction(0), Fraction(0)),
    )
    assert witness.inner_quadratic_coefficient == (
        (Fraction(5_019_881_360), Fraction(0)),
        (Fraction(1_003_976_272), Fraction(0)),
        (Fraction(0), Fraction(0)),
    )
    assert witness.outer_target_coefficient == (
        (Fraction(0), Fraction(-14_910_774_478_387_840)),
        (Fraction(0), Fraction(-2_982_154_895_677_568)),
        (Fraction(0), Fraction(0)),
    )
    assert witness.cubic_terminal_pairing == 14_910_774_478_387_840
    assert witness.cubic_terminal_pairing == 1_690 * witness.target_rate**2
    assert witness.physical_hermitian_normalization_replayed


def test_selected_pair_storage_plus_scalar_energy_is_exactly_obstructed() -> None:
    obstruction = _certificate().selected_pair_obstruction

    assert obstruction.amplitude == 251
    assert obstruction.physical_energy == 748_538_569_376
    assert obstruction.physical_enstrophy == 1_111_710_395_503_716_112
    assert obstruction.physical_cubic_remainder == 235_787_819_431_140_989_267_840
    assert obstruction.physical_energy < obstruction.launch_energy_strict_lower
    assert obstruction.next_integer_amplitude_energy == 754_514_901_504
    assert obstruction.next_integer_amplitude_energy > obstruction.launch_energy_strict_lower
    assert obstruction.cubic_over_energy == 314_997_555_340
    assert obstruction.twice_enstrophy_over_energy == 2_970_349
    assert obstruction.initial_window == Fraction(1, 5_940_698)
    assert obstruction.g_polynomial_lower_coefficient == Fraction(1_485_177, 2_970_349)
    assert obstruction.integrating_factor_integral_lower == Fraction(
        4_455_523,
        628_975_429_622_146_045_176,
    )
    assert obstruction.beta_endpoint_strict_lower == Fraction(
        128_988_243_601_809_970_616_644_036_467_024_669,
        115_613_194_740_999_100_820_425_029_313_374_500_000,
    )
    assert obstruction.signed_cost_strict_lower == Fraction(
        6_077_790_699_021_557_295_964_507_161_354_023_778_783_323_109,
        7_225_824_671_312_443_801_276_564_332_085_906_250,
    )
    assert obstruction.signed_cost_strict_lower > obstruction.b146_signed_cap
    assert obstruction.low_mode_only_storage_residual_zero
    assert obstruction.selected_pair_storage_scalar_energy_comparison_obstructed

    forged_obstruction = obstruction.model_copy(
        update={"physical_cubic_remainder": obstruction.physical_cubic_remainder + 1},
    )
    with pytest.raises(ValidationError):
        type(obstruction).model_validate_json(
            forged_obstruction.model_dump_json(),
            strict=True,
        )


def test_infinite_cubic_family_prevents_a_single_h_from_closing_r3() -> None:
    boundary = _certificate().infinite_cubic_boundary

    assert boundary.family_mode_formula == "m=n*e, partner=k0-(n+1)*e, n!=0"
    assert boundary.family_heat_rate_coefficients == (
        Fraction(2),
        Fraction(2),
        Fraction(2_970_346),
    )
    assert boundary.first_parameter == 1
    assert boundary.first_heat_rate == 2_970_350
    assert boundary.second_parameter == 2
    assert boundary.second_heat_rate == 2_970_358
    assert boundary.selected_heat_block_parameters == (1, -2)
    assert boundary.heat_rate_symmetry_formula == "A_n=A_(-n-1)"
    assert tuple(witness.parameter for witness in boundary.direct_witnesses) == (-2, 1, 2)
    assert boundary.family_inner_coefficient_is_lambda_b
    assert boundary.family_outer_pairing_is_1690_lambda_squared
    assert tuple((atom.rate, atom.coefficient) for atom in boundary.h_atoms) == (
        (2_970_344, Fraction(1, 12)),
        (2_970_346, Fraction(-1, 8)),
        (2_970_350, Fraction(1, 24)),
    )
    assert boundary.h_prime_plus_selected_rate_h_equals_g
    assert boundary.selected_cubic_storage_vanishes_on_frozen_launch
    assert boundary.parameter_zero_excluded_by_mean_zero_space
    assert boundary.common_h_second_block_ode_conflict_multiplier == -8
    assert boundary.common_h_conflict_is_hypothetical_extension
    assert boundary.actual_omitted_second_block_coefficient == "g"
    assert boundary.single_h_closes_complete_cubic_remainder is False
    assert boundary.complete_infinite_cubic_tail_owned is False

    forged_boundary = boundary.model_copy(
        update={
            "family_heat_rate_coefficients": (
                Fraction(2),
                Fraction(2),
                Fraction(2_970_347),
            ),
        },
    )
    with pytest.raises(ValidationError):
        type(boundary).model_validate_json(forged_boundary.model_dump_json(), strict=True)


def test_truth_boundary_and_frozen_model_reject_every_unproved_promotion() -> None:
    certificate = _certificate()
    truth = certificate.truth

    assert certificate.outcome == "selected_pair_quadratic_storage_scalar_energy_obstruction"
    assert truth.finite_quadratic_pair_storage_identity_proved
    assert truth.selected_pair_storage_scalar_energy_comparison_obstructed
    assert truth.selected_cubic_heat_block_coefficient_identity_proved
    assert truth.nonzero_infinite_cubic_family_proved
    assert truth.complete_cubic_tail_bound_proved is False
    assert truth.degree_three_storage_improvement_proved is False
    assert truth.reachable_set_bound_proved is False
    assert truth.b106_entry_proved is False
    assert truth.strong_or_mild_solution_through_t4_proved is False
    assert truth.uniqueness_through_t4_proved is False
    assert truth.b95_entry_proved is False
    assert truth.continuation_proved is False
    assert truth.global_regularity_proved is False
    assert truth.arbitrary_data_regularity_proved is False
    assert truth.clay_solution_proved is False

    rebuilt = B148DegreeThreeStorageCertificate.model_validate_json(
        certificate.model_dump_json(),
        strict=True,
    )
    assert rebuilt == certificate
    assert certificate.mathematical_digest == EXPECTED_MATHEMATICAL_DIGEST

    forged_witness = certificate.cubic_witness.model_copy(
        update={"cubic_terminal_pairing": certificate.cubic_witness.cubic_terminal_pairing + 1},
    )
    with pytest.raises(ValidationError):
        type(certificate.cubic_witness).model_validate_json(
            forged_witness.model_dump_json(),
            strict=True,
        )

    forged_boundary = certificate.infinite_cubic_boundary.model_copy(
        update={"complete_infinite_cubic_tail_owned": True},
    )
    with pytest.raises(ValidationError):
        type(certificate.infinite_cubic_boundary).model_validate_json(
            forged_boundary.model_dump_json(),
            strict=True,
        )

    forged_truth = certificate.truth.model_copy(
        update={"degree_three_storage_improvement_proved": True},
    )
    with pytest.raises(ValidationError):
        type(certificate.truth).model_validate_json(
            forged_truth.model_dump_json(),
            strict=True,
        )

    forged_outcome = certificate.model_copy(update={"outcome": "degree_three_improvement"})
    with pytest.raises(ValidationError):
        B148DegreeThreeStorageCertificate.model_validate_json(
            forged_outcome.model_dump_json(),
            strict=True,
        )


def test_proof_and_transitive_dependencies_match_frozen_bytes() -> None:
    assert (
        tuple((relative, _sha256(REPOSITORY_ROOT / relative)) for relative, _ in SOURCE_LOCKS)
        == SOURCE_LOCKS
    )
