from __future__ import annotations

import hashlib
from fractions import Fraction
from functools import cache
from pathlib import Path

import pytest
import test_b96_first_picard_entry_frontier as b96
import test_b148_degree_three_storage as b148
from pydantic import ValidationError

from ns_persistence.certification.degree_three_storage import (
    EXPECTED_MATHEMATICAL_DIGEST as B148_MATHEMATICAL_DIGEST,
)
from ns_persistence.certification.infinite_normal_form_quartic import (
    B149InfiniteNormalFormQuarticCertificate,
    build_b149_infinite_normal_form_quartic_certificate,
)

type SourceLock = tuple[str, str]

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
EXPECTED_MATHEMATICAL_DIGEST = "60c9abfc936a37ccb15eef40ec1b6bb927dadcd4254004b1a873bf96703264d2"
SOURCE_LOCKS: tuple[SourceLock, ...] = (
    (
        "proofs/b149-infinite-normal-form-quartic-obstruction.md",
        "ef16830d406a1e94840a765620427a65fb6dfbd0cbc6569ef86cc16ec769c31c",
    ),
    (
        "src/ns_persistence/certification/infinite_normal_form_quartic.py",
        "3ec94b9957e57a3981669892a54e60358aeb4b1addf7007069869ec2ab9d6a72",
    ),
    (
        "research/b149-python-findings.md",
        "49f7ceb281618596d6e790c1e9b4440d55f40b7ba90bce48b29e69960a15b4ab",
    ),
    (
        "research/b149-python-design.md",
        "bd7706ccf88ec2ae9adbebb38133de9a0ff06a70da0aca2dfd85fa0dca4d94c0",
    ),
    (
        "research/b149-infinite-normal-form-quartic-preflight.md",
        "ba0671dce01ec5d7b2c9338498486659dc4cfc799e08b731cf84592c1d44dcad",
    ),
    (
        "research/b149-infinite-normal-form-quartic-review.md",
        "5102451e30008245c8d75c0eb54e82e00f9129d9691543ec8ce621ef50d2a3db",
    ),
    (
        "tests/test_b148_degree_three_storage.py",
        "4de1d15fe0037fa7775e611681204b5fafa18436d4d31dca8a6d78164d59d133",
    ),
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
    (
        "pyproject.toml",
        "82ef6e288e9ffd153ddfc041db1e48506dd16d6534113156b05bfa40e1807715",
    ),
    (
        "src/ns_persistence/types.py",
        "6e834b200ebe584fe85f81b12c5d98ba1e7cee2c6b076e35347a47eceb65f416",
    ),
)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


@cache
def _certificate() -> B149InfiniteNormalFormQuarticCertificate:
    return build_b149_infinite_normal_form_quartic_certificate(
        b148._certificate(),
        b96._launch(),
    )


def test_source_replay_attaches_b148_and_frozen_launch() -> None:
    source = _certificate().source

    assert source.b148_schema_version == "b148-degree-three-storage-v1"
    assert source.b148_mathematical_digest == B148_MATHEMATICAL_DIGEST
    assert source.launch_support_count == 44
    assert source.launch_digest == (
        "090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4"
    )
    assert source.launch_energy_strict_lower == 868_276**2
    assert source.b146_signed_cap == Fraction(150_406_478_727_049, 250_000_000)
    assert source.every_explicit_family_partner_absent_from_launch
    assert source.predecessor_certificate_strictly_revalidated


def test_exact_block_solver_owns_nonresonant_and_resonant_coefficients() -> None:
    blocks = _certificate().heat_blocks

    assert blocks.target_rate == 2_970_344
    assert blocks.pair_rate == 2_970_346
    assert blocks.first_parameter == 1
    assert blocks.first_rate == 2_970_350
    assert blocks.second_parameter == 2
    assert blocks.second_rate == 2_970_358
    assert blocks.resonant_parameter == -1
    assert blocks.resonant_rate == 2_970_346
    assert tuple(
        (atom.rate, atom.time_degree, atom.coefficient) for atom in blocks.first_atoms
    ) == (
        (2_970_344, 0, Fraction(1, 12)),
        (2_970_346, 0, Fraction(-1, 8)),
        (2_970_350, 0, Fraction(1, 24)),
    )
    assert tuple(
        (atom.rate, atom.time_degree, atom.coefficient) for atom in blocks.second_atoms
    ) == (
        (2_970_344, 0, Fraction(1, 28)),
        (2_970_346, 0, Fraction(-1, 24)),
        (2_970_358, 0, Fraction(1, 168)),
    )
    assert tuple(
        (atom.rate, atom.time_degree, atom.coefficient) for atom in blocks.resonant_atoms
    ) == (
        (2_970_344, 0, Fraction(1, 4)),
        (2_970_346, 0, Fraction(-1, 4)),
        (2_970_346, 1, Fraction(-1, 2)),
    )
    assert blocks.every_stored_block_has_zero_initial_value
    assert blocks.every_stored_block_solves_h_prime_plus_a_h_equals_g
    assert blocks.only_admissible_resonant_parameter_is_negative_one
    assert blocks.all_block_coefficients_are_nonnegative_functions
    assert blocks.block_upper_bound == "0<=h_n(s)<=T4/A_n<=T4/n^2"


def test_infinite_explicit_family_is_a_legal_energy_space_storage() -> None:
    convergence = _certificate().infinite_family

    assert convergence.tensor_norm_integer_cap == 11_888_704
    assert convergence.symmetrized_fixed_output_constant == 2
    assert convergence.complete_hermitian_orbit_constant == 4
    assert convergence.target_norm_integer_ceiling == 1_724
    assert convergence.partner_norm_integer_ceiling == 1_724
    assert convergence.nonzero_integer_inverse_square_sum_upper == Fraction(484, 147)
    assert convergence.h0_over_t4_strict_upper == 1
    assert convergence.h1_over_t4_strict_upper == 2
    assert convergence.hs_over_t4_strict_upper == 2
    assert convergence.quartic_prefactor_over_tensor_t4_strict_upper == 5
    assert convergence.endpoint_majorant == "M3*H0*E^(3/2)"
    assert convergence.quartic_derivative_majorant == "5*M3*T4*E^2"
    assert convergence.truncation_scheme == "J_R={n!=0:A_n<=R}"
    assert convergence.endpoint_series_absolutely_converges_on_l2
    assert convergence.cubic_tail_converges_by_cauchy_schwarz
    assert convergence.quartic_derivative_tails_converge_in_l1
    assert convergence.finite_cylinder_chain_rules_pass_to_the_limit
    assert convergence.explicit_family_cancelled_by_infinite_normal_form
    assert convergence.other_full_lattice_cubic_families_owned is False


def test_quartic_ladder_replays_three_bilinear_levels_and_complete_residual() -> None:
    ladder = _certificate().quartic_ladder

    assert ladder.low_mode == (0, 0, 1)
    assert ladder.third_partner_mode == (-338, 1_690, -3)
    assert ladder.second_output_mode == (-338, 1_690, -2)
    assert ladder.first_output_mode == (-338, 1_690, -1)
    assert ladder.target_mode == (-338, 1_690, 0)
    assert ladder.second_output_coefficient == (
        (Fraction(0), Fraction(5_019_881_360)),
        (Fraction(0), Fraction(1_003_976_272)),
        (Fraction(0), Fraction(0)),
    )
    assert ladder.first_output_coefficient == (
        (Fraction(14_910_774_478_387_840), Fraction(0)),
        (Fraction(2_982_154_895_677_568), Fraction(0)),
        (Fraction(0), Fraction(0)),
    )
    assert ladder.target_output_coefficient == (
        (Fraction(0), Fraction(-44_290_129_507_232_450_216_960)),
        (Fraction(0), Fraction(-8_858_025_901_446_490_043_392)),
        (Fraction(0), Fraction(0)),
    )
    assert ladder.generated_pair_sum_modes == (
        (-676, 3_380, -6),
        (-338, 1_690, -4),
        (-338, 1_690, -2),
        (0, 0, -2),
        (0, 0, 0),
        (0, 0, 2),
        (338, -1_690, 2),
        (338, -1_690, 4),
        (676, -3_380, 6),
    )
    assert tuple(mode for mode, _ in ladder.raw_nonzero_quadratic_outputs) == (
        (-338, 1_690, -4),
        (-338, 1_690, -2),
        (338, -1_690, 2),
        (338, -1_690, 4),
    )
    assert ladder.raw_nonzero_quadratic_outputs[0][1] == ladder.second_output_coefficient
    assert ladder.raw_nonzero_quadratic_outputs[1][1] == ladder.second_output_coefficient
    assert ladder.raw_nonzero_quadratic_outputs[2][1] == tuple(
        ((-component[0]), (-component[1])) for component in ladder.second_output_coefficient
    )
    assert ladder.raw_nonzero_quadratic_outputs[3][1] == tuple(
        ((-component[0]), (-component[1])) for component in ladder.second_output_coefficient
    )
    assert ladder.outer_replacement_has_no_admissible_parameter
    assert ladder.inner_vertical_replacement_parameter == 2
    assert ladder.inner_vertical_generated_coefficient_zero
    assert ladder.partner_replacement_parameters == (-1, 1)
    assert ladder.negative_one_target_not_generated
    assert ladder.selected_second_output_generated
    assert ladder.quartic_terminal_pairing == 44_290_129_507_232_450_216_960
    assert ladder.quartic_terminal_pairing == 1_690 * ladder.target_rate**3
    assert ladder.physical_amplitude == 251
    assert ladder.physical_energy == 748_538_569_376
    assert ladder.physical_enstrophy == 1_111_712_266_850_139_552
    assert ladder.physical_quartic_remainder == 175_793_104_614_813_635_707_074_027_176_960
    assert ladder.quartic_over_h1_energy == 234_848_425_728_228_076_960
    assert ladder.twice_enstrophy_over_energy == 2_970_354
    assert ladder.b147_quadratic_residual_zero
    assert ladder.b148_quadratic_storage_residual_zero
    assert ladder.uncancelled_explicit_cubic_residual_zero
    assert ladder.every_other_explicit_cubic_block_quartic_residual_zero
    assert ladder.only_selected_block_quartic_residual_survives
    assert ladder.physical_hermitian_normalization_replayed


def test_quartic_scalar_energy_comparison_is_exactly_obstructed() -> None:
    obstruction = _certificate().quartic_obstruction

    assert obstruction.initial_window == Fraction(1, 5_940_708)
    assert obstruction.h1_polynomial_lower_coefficient == Fraction(742_591, 1_485_177)
    assert obstruction.integrating_factor_integral_lower == Fraction(
        11_881_415,
        59_785_251_774_178_146_085_186_449_408,
    )
    assert obstruction.terminal_retention_lower == Fraction(
        1_856_470_389_823,
        1_856_471_250_000,
    )
    assert obstruction.beta_endpoint_strict_lower == Fraction(
        4_808_432_676_871_718_405_741_198_560_838_684_533_252_339,
        206_049_003_477_702_066_786_793_669_161_175_570_348_800_000,
    )
    assert obstruction.signed_cost_strict_lower == Fraction(
        226_568_302_539_101_923_073_576_954_697_282_039_386_329_228_529_079_979,
        12_878_062_717_356_379_174_174_604_322_573_473_146_800_000,
    )
    assert obstruction.signed_cost_strict_lower > obstruction.b146_signed_cap
    assert obstruction.signed_cost_gap == Fraction(
        8_850_021_670_423_333_922_392_379_263_344_547_425_420_616_663_472_138_587,
        503_049_324_896_733_561_491_195_481_350_526_294_796_875_000,
    )
    assert obstruction.infinite_explicit_family_scalar_energy_comparison_obstructed


def test_truth_boundary_and_mutations_reject_every_unproved_promotion() -> None:
    certificate = _certificate()
    truth = certificate.truth

    assert certificate.outcome == "infinite_explicit_cubic_storage_scalar_energy_obstruction"
    assert truth.infinite_explicit_cubic_normal_form_legal_on_energy_space
    assert truth.explicit_cubic_family_cancelled
    assert truth.quartic_remainder_time_integrable
    assert truth.infinite_explicit_family_scalar_energy_comparison_obstructed
    assert truth.complete_cubic_remainder_cancelled is False
    assert truth.degree_four_storage_improvement_proved is False
    assert truth.generating_function_improvement_proved is False
    assert truth.reachable_set_bound_proved is False
    assert truth.b106_entry_proved is False
    assert truth.strong_or_mild_solution_through_t4_proved is False
    assert truth.uniqueness_through_t4_proved is False
    assert truth.b95_entry_proved is False
    assert truth.continuation_proved is False
    assert truth.global_regularity_proved is False
    assert truth.arbitrary_data_regularity_proved is False
    assert truth.clay_solution_proved is False

    rebuilt = B149InfiniteNormalFormQuarticCertificate.model_validate_json(
        certificate.model_dump_json(),
        strict=True,
    )
    assert rebuilt == certificate
    assert certificate.mathematical_digest == EXPECTED_MATHEMATICAL_DIGEST

    forged_ladder = certificate.quartic_ladder.model_copy(
        update={
            "quartic_terminal_pairing": certificate.quartic_ladder.quartic_terminal_pairing + 1,
        },
    )
    with pytest.raises(ValidationError):
        type(certificate.quartic_ladder).model_validate_json(
            forged_ladder.model_dump_json(),
            strict=True,
        )

    forged_convergence = certificate.infinite_family.model_copy(
        update={"other_full_lattice_cubic_families_owned": True},
    )
    with pytest.raises(ValidationError):
        type(certificate.infinite_family).model_validate_json(
            forged_convergence.model_dump_json(),
            strict=True,
        )

    forged_truth = certificate.truth.model_copy(
        update={"complete_cubic_remainder_cancelled": True},
    )
    with pytest.raises(ValidationError):
        type(certificate.truth).model_validate_json(
            forged_truth.model_dump_json(),
            strict=True,
        )


def test_proof_and_transitive_dependencies_match_frozen_bytes() -> None:
    assert (
        tuple((relative, _sha256(REPOSITORY_ROOT / relative)) for relative, _ in SOURCE_LOCKS)
        == SOURCE_LOCKS
    )
