from __future__ import annotations

import hashlib
from fractions import Fraction
from functools import cache
from pathlib import Path

import pytest
import test_b96_first_picard_entry_frontier as b96
import test_b153_jet_closed_heat_corrector_boundary as b153_test
from pydantic import ValidationError

from ns_persistence.certification.nonautonomous_affine_response_boundary import (
    EXPECTED_MATHEMATICAL_DIGEST,
    B154NonautonomousAffineResponseBoundaryCertificate,
    NonautonomousAffineResponseBoundaryError,
    build_b154_nonautonomous_affine_response_boundary_certificate,
)

type SourceLock = tuple[str, str]

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
SOURCE_LOCKS: tuple[SourceLock, ...] = (
    (
        "src/ns_persistence/certification/nonautonomous_affine_response_boundary.py",
        "17bfced8c532e4f9446ddad42d569bf3ee7ad8595aa34750d6b5840308218062",
    ),
    (
        "research/b154-python-design.md",
        "32df213eea09e1da6fb14e5f97cdf05d88780381d53d1dee78d942e7b7cac8bf",
    ),
    (
        "research/b154-python-findings.md",
        "e8f4821d99fd7bac876225091db40a0d68fadfe494b439f2b01188319b4e59af",
    ),
    (
        "proofs/b154-nonautonomous-affine-response-boundary.md",
        "159c5317386ff57f7d76c95470ad7bc460519c7351214d809a292544cea1c4b5",
    ),
    (
        "research/b154-nonautonomous-affine-response-preflight.md",
        "18dc7cbce8045c19b2b04f0ec146e49c7135e094bc8fc3515c5b2612dd036490",
    ),
    (
        "tests/test_b153_jet_closed_heat_corrector_boundary.py",
        "5e811ef2d3e7a64af0d1ea721943671bed6befd3b2281b6b8897b951d138f2a4",
    ),
    (
        "proofs/b56-attenuated-two-scale-launch.md",
        "6d26656463f03295affadde59f2c6bf2495dc45b037beeb2a076868eb532f097",
    ),
    (
        "tests/test_b56_attenuated_two_scale_launch.py",
        "18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d",
    ),
    (
        "tests/test_b96_first_picard_entry_frontier.py",
        "08e9c633b140c68562ee92917704e7bd474fe273b36f8fd630bd8df2b0a8120b",
    ),
    *b153_test.SOURCE_LOCKS,
)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _fraction_digest(value: Fraction) -> str:
    return hashlib.sha256(f"{value.numerator}/{value.denominator}".encode()).hexdigest()


def _integer_digest(value: int) -> str:
    return hashlib.sha256(str(value).encode()).hexdigest()


@cache
def _certificate() -> B154NonautonomousAffineResponseBoundaryCertificate:
    return build_b154_nonautonomous_affine_response_boundary_certificate(
        b153_test._certificate(),
        b96._launch(),
    )


def test_b153_source_and_selected_s1_mode_reconstruct() -> None:
    certificate = _certificate()
    source = certificate.ledger.source
    selected = certificate.ledger.selected_mode

    assert source.b153_schema_version == "b153-jet-closed-heat-corrector-boundary-v1"
    assert source.b153_outcome == "exact_jet_closed_heat_corrector_boundary"
    assert source.b153_mathematical_digest == (
        "134e2ebbe437b7aabe204c9c69ab1b6323704cd77fec16d506d7cf03e2d0549e"
    )
    assert source.launch_support_count == 44
    assert source.launch_digest == (
        "090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4"
    )
    assert (source.f1_augmented_support_count, source.s1_row_count) == (680, 6_810)
    assert source.f1_augmented_support_digest == (
        "34f1596bd70c1fb6ce734268acdbab6a2fb6bdaba0611875264c10bccff076ce"
    )
    assert source.s1_field_digest == (
        "073bb6831b113c36a1158fc48a6ff2857e82282dc9010ae438adfde0bc52afef"
    )
    assert source.s1_support_digest == (
        "460d009766c60d6e5e82d6b8dd999384e5200f4b25bebef8178ac8529e80b977"
    )
    assert source.s1_rate_ledger_digest == (
        "c1821e43f5dc741106edab732cd05c7c7758e8ed6afc3c2bb3b19765ccf90d97"
    )
    assert source.predecessor_certificate_strictly_revalidated
    assert source.launch_strictly_revalidated
    assert source.complete_s1_reconstructed_from_launch

    expected_coefficient = (
        (Fraction(0), Fraction(0)),
        (
            Fraction(
                -12_923_474_718_064_708_791_504_788_622_401_157_069_411_153_938_014_632_000,
                15_835_395_825_780_528_276_922_761_279_529,
            ),
            Fraction(0),
        ),
        (Fraction(0), Fraction(0)),
    )
    assert selected.selected_mode == (-13_182, 0, 0)
    assert selected.reflected_selected_mode == (13_182, 0, 0)
    assert selected.selected_heat_rate == 173_765_124
    assert selected.selected_mode_outside_f1_augmented
    assert selected.selected_coefficient == expected_coefficient
    assert selected.reflected_coefficient == expected_coefficient
    assert selected.coefficient_is_real
    assert selected.coefficient_is_transverse
    assert selected.hermitian_partner_reconstructed
    assert selected.coefficient_square_digest == (
        "ec5cf2581c40c1e0d68c205503fb6b82ae76250d2f86da961e5184e0612941bd"
    )
    assert selected.coefficient_square_is_reduced
    assert selected.one_displayed_mode_is_sufficient


def test_exact_heat_kernel_and_one_mode_cross_product_reconstruct() -> None:
    certificate = _certificate()
    kernel = certificate.ledger.heat_kernel
    obstruction = certificate.ledger.obstruction

    assert kernel.heat_rate == 173_765_124
    assert kernel.horizon == Fraction(1, 2_500_000)
    assert kernel.heat_rate_times_horizon == Fraction(43_441_281, 625_000)
    assert kernel.heat_rate_times_horizon_exceeds_one
    assert kernel.rational_lower_bound == Fraction(
        42_816_281,
        18_871_448_949_209_610_000_000,
    )
    assert kernel.rational_lower_bound_digest == (
        "d37558a5a8ce41c6af895e8afa5c5e0f1ed1c1b9208a5d9594ed5b2c023ec18a"
    )
    assert kernel.exponential_is_strictly_positive
    assert kernel.endpoint_strict_lower_bound == "K_a(T4)>(a*T4-1)/a^2"

    assert obstruction.one_mode_square_lower_digest == (
        "44d5b2a867bab08d3c0b4cc86921f6b398e895da8c22cef3fd665de601c2a2a6"
    )
    assert obstruction.corrector_norm_threshold == 1_800_000_000
    assert obstruction.corrector_norm_threshold_square == 1_800_000_000**2
    assert obstruction.cross_product_left > obstruction.cross_product_right
    assert obstruction.cross_product_margin == (
        16_836_513_783_165_735_537_536_547_751_524_276_510_086_620_001_759_968_797_753_371_658_674_137_626_670_805_015_882_548_753_277_102_255_045_759_289_263_782_464_000_000
    )
    assert obstruction.cross_product_margin_digest == (
        "265f68feed153c2ae605b5e5df0d4cf4d1b8736c1d06799977ac35468b010654"
    )
    assert obstruction.exact_integer_cross_product_is_strict
    assert obstruction.selected_endpoint_coefficient_square_exceeds_lower
    assert obstruction.total_corrector_square_dominates_selected_mode
    assert obstruction.hermitian_pair_factor_used is False
    assert obstruction.corrector_endpoint_norm_strict_lower_bound_proved


def test_exact_launch_energy_cap_reconstructs_from_full_hermitian_field() -> None:
    certificate = _certificate()
    energy = certificate.ledger.launch_energy

    assert energy.launch_support_count == 44
    assert energy.norm_convention == "||U0||_2^2=sum_k |U0_k|^2"
    assert energy.complete_hermitian_coefficient_sum_used
    assert energy.half_lattice_factor_used is False
    assert energy.launch_l2_square == Fraction(
        967_008_584_927_576_231_996_621_488_774_239_040_472_640_130,
        1_282_667_061_888_222_790_430_743_663_641_849,
    )
    assert energy.launch_l2_square_digest == (
        "32802ac9ce4d7172f8bf9ef6a11c941e300b1fe18f6f5f6be09d7e747f4c6f96"
    )
    assert energy.lower_norm_integer == 868_276
    assert energy.upper_norm_integer == 868_277
    assert energy.lower_square == 868_276**2
    assert energy.upper_square == 868_277**2
    assert energy.lower_margin == Fraction(
        1_766_817_692_882_426_953_766_090_190_576_952_686_706,
        1_282_667_061_888_222_790_430_743_663_641_849,
    )
    assert energy.lower_margin_digest == (
        "4e35c8a59ba3fb126554c72dc14ebabc552ca1cc1437fbce00f5008432f606b1"
    )
    assert energy.upper_margin == Fraction(
        460_601_641_440_751_997_624_789_010_751_291_119_791,
        1_282_667_061_888_222_790_430_743_663_641_849,
    )
    assert energy.upper_margin_digest == (
        "da8525ec482e76871a8fb6ec4c331da81734f870ee50c2b69ffadd371aecd119"
    )
    assert energy.exact_strict_square_bracket_proved
    assert energy.energy_inequality == "||u(T4)||_2^2<=||U0||_2^2"
    assert energy.endpoint_solution_norm_strict_upper_bound == 868_277
    assert energy.endpoint_solution_norm_strict_upper_bound_proved


def test_conditional_remainder_implications_and_open_design_boundary() -> None:
    certificate = _certificate()
    conditional = certificate.ledger.conditional
    design = certificate.ledger.design

    assert conditional.decomposition_assumption == "h=Y1+rho at T4"
    assert conditional.endpoint_solution_norm_source == (
        "exact B56 launch norm plus Leray-Hopf energy inequality"
    )
    assert conditional.endpoint_solution_norm_strict_upper_bound == 868_277
    assert conditional.endpoint_solution_norm_strict_upper_bound_proved
    assert conditional.orthogonal_projection_contraction == ("||h(T4)||_2<=||u(T4)||_2")
    assert conditional.endpoint_tail_norm_strict_upper_bound == 868_277
    assert conditional.corrector_norm_strict_lower_bound == 1_800_000_000
    assert conditional.remainder_norm_strict_lower_bound == 1_799_131_723
    assert conditional.subtraction_identity == "1800000000-868277=1799131723"
    assert conditional.conditional_remainder_lower_bound_proved
    assert conditional.small_l2_remainder_around_y1_is_false_under_assumptions
    assert conditional.actual_tail_is_large_proved is False
    assert conditional.exact_heat_kernel_rejected is False
    assert conditional.f1_augmented_support_rejected is False

    assert design.projected_defect == "d_F=(I-P)*Q(c_F,c_F)"
    assert design.b122_defect == "d_122=Q(b,b)"
    assert "Q(v_F,v_F)" in design.projected_correction_identity
    assert "Q(v_122,v_122)" in design.b122_correction_identity
    assert design.algebraic_design_identities_recorded
    assert design.infinite_dimensional_adjoint_identity_proved is False


def test_truth_boundary_and_coordinated_mutations_fail_closed() -> None:
    certificate = _certificate()
    truth = certificate.ledger.truth

    rebuilt = B154NonautonomousAffineResponseBoundaryCertificate.model_validate_json(
        certificate.model_dump_json(),
        strict=True,
    )
    assert rebuilt == certificate
    assert certificate.schema_version == "b154-nonautonomous-affine-response-boundary-v1"
    assert certificate.outcome == "conditional_one_mode_heat_corrector_obstruction"
    assert certificate.mathematical_digest == EXPECTED_MATHEMATICAL_DIGEST
    assert truth.exact_b153_source_replayed
    assert truth.exact_launch_energy_cap_proved
    assert truth.leray_hopf_endpoint_norm_cap_proved
    assert truth.exact_selected_s1_coefficient_replayed
    assert truth.exact_heat_kernel_rational_lower_bound_proved
    assert truth.exact_one_mode_corrector_lower_bound_proved
    assert truth.conditional_small_l2_remainder_around_y1_rejected

    false_claims = (
        truth.projected_center_trajectory_enclosed,
        truth.b122_center_trajectory_enclosed,
        truth.projected_affine_response_enclosed,
        truth.b122_affine_response_enclosed,
        truth.adjoint_evolution_enclosed,
        truth.adjoint_cylinder_passage_proved,
        truth.actual_history_remainder_tube_proved,
        truth.signed_center_budget_proved,
        truth.signed_affine_budget_proved,
        truth.signed_nonlinear_budget_proved,
        truth.complete_residual_budget_proved,
        truth.endpoint_target_bound_proved,
        truth.b151_action_gate_proved,
        truth.b146_improvement_proved,
        truth.b106_entry_proved,
        truth.b95_entry_proved,
        truth.lifespan_through_t4_proved,
        truth.strong_or_mild_solution_through_t4_proved,
        truth.uniqueness_through_t4_proved,
        truth.continuation_proved,
        truth.global_regularity_proved,
        truth.arbitrary_data_regularity_proved,
        truth.clay_solution_proved,
    )
    assert not any(false_claims)

    selected = certificate.ledger.selected_mode
    altered_component = selected.selected_coefficient[1][0] + 1
    altered_coefficient = (
        selected.selected_coefficient[0],
        (altered_component, Fraction(0)),
        selected.selected_coefficient[2],
    )
    altered_square = altered_component**2
    altered_kernel_lower = certificate.ledger.heat_kernel.rational_lower_bound + 1
    altered_one_mode_lower = certificate.ledger.obstruction.one_mode_square_lower + 1
    altered_margin = certificate.ledger.obstruction.cross_product_margin + 1
    energy = certificate.ledger.launch_energy
    altered_launch_square = energy.launch_l2_square + 1
    altered_upper_norm = energy.upper_norm_integer + 1
    altered_energy = energy.model_copy(
        update={
            "launch_l2_square": altered_launch_square,
            "launch_l2_square_digest": _fraction_digest(altered_launch_square),
            "upper_norm_integer": altered_upper_norm,
            "upper_square": altered_upper_norm**2,
        }
    )
    altered_energy = altered_energy.model_copy(
        update={
            "lower_margin": altered_launch_square - energy.lower_square,
            "lower_margin_digest": _fraction_digest(altered_launch_square - energy.lower_square),
            "upper_margin": altered_upper_norm**2 - altered_launch_square,
            "upper_margin_digest": _fraction_digest(altered_upper_norm**2 - altered_launch_square),
            "endpoint_solution_norm_strict_upper_bound": altered_upper_norm,
        }
    )
    mutations = (
        (
            type(certificate.ledger.source),
            certificate.ledger.source.model_copy(update={"s1_row_count": 6_809}),
        ),
        (
            type(selected),
            selected.model_copy(
                update={
                    "selected_coefficient": altered_coefficient,
                    "reflected_coefficient": altered_coefficient,
                    "coefficient_square": altered_square,
                    "coefficient_square_digest": _fraction_digest(altered_square),
                }
            ),
        ),
        (type(energy), altered_energy),
        (
            type(certificate.ledger.heat_kernel),
            certificate.ledger.heat_kernel.model_copy(
                update={
                    "rational_lower_bound": altered_kernel_lower,
                    "rational_lower_bound_digest": _fraction_digest(altered_kernel_lower),
                }
            ),
        ),
        (
            type(certificate.ledger.obstruction),
            certificate.ledger.obstruction.model_copy(
                update={
                    "one_mode_square_lower": altered_one_mode_lower,
                    "one_mode_square_lower_digest": _fraction_digest(altered_one_mode_lower),
                }
            ),
        ),
        (
            type(certificate.ledger.obstruction),
            certificate.ledger.obstruction.model_copy(
                update={
                    "cross_product_margin": altered_margin,
                    "cross_product_margin_digest": _integer_digest(altered_margin),
                }
            ),
        ),
        (
            type(certificate.ledger.conditional),
            certificate.ledger.conditional.model_copy(update={"actual_tail_is_large_proved": True}),
        ),
        (
            type(certificate.ledger.design),
            certificate.ledger.design.model_copy(
                update={"infinite_dimensional_adjoint_identity_proved": True}
            ),
        ),
        (
            type(truth),
            truth.model_copy(update={"projected_center_trajectory_enclosed": True}),
        ),
    )
    for model_type, forged in mutations:
        with pytest.raises(ValidationError):
            model_type.model_validate_json(forged.model_dump_json(), strict=True)

    forged_top = certificate.model_copy(update={"mathematical_digest": "0" * 64})
    with pytest.raises(ValidationError):
        B154NonautonomousAffineResponseBoundaryCertificate.model_validate_json(
            forged_top.model_dump_json(),
            strict=True,
        )

    forged_predecessor = b153_test._certificate().model_copy(
        update={"mathematical_digest": "0" * 64}
    )
    with pytest.raises(ValidationError):
        build_b154_nonautonomous_affine_response_boundary_certificate(
            forged_predecessor,
            b96._launch(),
        )

    forged_launch = b96._launch()
    forged_launch.pop(next(iter(forged_launch)))
    with pytest.raises(NonautonomousAffineResponseBoundaryError):
        build_b154_nonautonomous_affine_response_boundary_certificate(
            b153_test._certificate(),
            forged_launch,
        )


def test_proof_design_and_transitive_dependencies_match_frozen_bytes() -> None:
    assert (
        tuple((relative, _sha256(REPOSITORY_ROOT / relative)) for relative, _ in SOURCE_LOCKS)
        == SOURCE_LOCKS
    )
