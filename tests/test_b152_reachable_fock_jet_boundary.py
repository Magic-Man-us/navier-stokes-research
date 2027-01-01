from __future__ import annotations

import hashlib
from fractions import Fraction
from functools import cache
from pathlib import Path

import pytest
import test_b96_first_picard_entry_frontier as b96
import test_b151_off_ladder_fock_obstruction as b151_test
from pydantic import ValidationError

import ns_persistence.certification.fock_residual_obstruction as b151
from ns_persistence.certification.reachable_fock_jet_boundary import (
    A2,
    A3,
    EXPECTED_MATHEMATICAL_DIGEST,
    B152ReachableFockJetBoundaryCertificate,
    ReachableFockJetBoundaryError,
    build_b152_reachable_fock_jet_boundary_certificate,
)

type SourceLock = tuple[str, str]

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
SOURCE_LOCKS: tuple[SourceLock, ...] = (
    (
        "src/ns_persistence/certification/reachable_fock_jet_boundary.py",
        "46106fa4b2fffa7a54331d5e9960a7b38d45859d8edf74fd9476f855a38b6dd3",
    ),
    (
        "research/b152-python-design.md",
        "1cd6f355c53f56d009a3026f250afb5dc17ed8ba325f6fb83c3310c81a38e8e1",
    ),
    (
        "research/b152-python-findings.md",
        "664b08e85808ff6a74f902a723e3378e5ba07b0994e2ad232d4f4b52e880bbfc",
    ),
    (
        "proofs/b152-reachable-fock-jet-boundary.md",
        "0f791d4197ee858738ef8209c41fef6a4eab19cf073a898638da5e14a8815643",
    ),
    (
        "research/b152-reachable-fock-residual-preflight.md",
        "f22bb623d36e255e080eb98ccb190c645c11bc8d8f7a4439c44a77be064ea6fe",
    ),
    (
        "tests/test_b151_off_ladder_fock_obstruction.py",
        "93c57d82b3f203da18540bf504dc1e77258ff9c3bcba304cebfdba2825b098f0",
    ),
    *b151_test.SOURCE_LOCKS,
)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


@cache
def _predecessor() -> b151.B151FockResidualObstructionCertificate:
    predecessor = b151_test._certificate()
    return b151.B151FockResidualObstructionCertificate.model_validate_json(
        predecessor.model_dump_json(),
        strict=True,
    )


@cache
def _certificate() -> B152ReachableFockJetBoundaryCertificate:
    return build_b152_reachable_fock_jet_boundary_certificate(
        _predecessor(),
        b96._launch(),
    )


def test_source_and_exact_66_mode_core_reconstruct() -> None:
    certificate = _certificate()
    source = certificate.ledger.source
    core = certificate.ledger.core

    assert source.b151_schema_version == "b151-fock-residual-obstruction-v1"
    assert source.b151_mathematical_digest == (
        "ce76b7f8e9940489dc45247e238efa0bd7b4745e05efe656167495416d3b5dd4"
    )
    assert source.launch_support_count == 44
    assert source.launch_digest == (
        "090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4"
    )
    assert source.predecessor_certificate_strictly_revalidated
    assert source.launch_strictly_revalidated

    assert core.chain_depth == 5
    assert core.chain_support_count == 22
    assert core.launch_chain_intersection_count == 0
    assert core.core_support_count == 66
    assert core.hermitian_representative_count == 33
    assert core.core_support_digest == (
        "247c9752dbd17d2f6242d2f9b206dee2cb291d3911613aab340dac40ef9497d4"
    )
    assert core.ordered_core_pair_count == 330
    assert core.core_modes_reached_by_ordered_pairs == 66
    assert core.distinct_heat_rate_count == 12
    assert core.maximum_heat_rate == 1_254_970_340
    assert core.initial_tail_energy_is_zero


def test_complete_first_three_material_jets_and_delay_reconstruct() -> None:
    jets = _certificate().ledger.jets
    delay = _certificate().ledger.delay

    assert (jets.q0_support_count, jets.q0_digest) == (
        622,
        "3991691cd02f9234fd6488e94e2f4a80672e29b925032e2512185956f82a3c5d",
    )
    assert (jets.j1_support_count, jets.j1_digest) == (
        658,
        "4710065107a6c656d0759c19ed87ec5823822ac54463f08190e433101118219a",
    )
    assert (jets.j2_support_count, jets.j2_digest) == (
        7_478,
        "98c0f508a9cdbc79c964e767087a4f2c00338adb568fcb224193f9bf94174788",
    )
    assert (jets.j3_support_count, jets.j3_digest) == (
        58_142,
        "a778a5f92569f2a2059befac3c8d561b394c5c94136ef0395e15913fdcc223eb",
    )
    assert (
        jets.j1_core_support_count,
        jets.j2_core_support_count,
        jets.j3_core_support_count,
    ) == (44, 54, 62)
    assert (
        jets.u0_target_fiber_count,
        jets.j1_target_fiber_count,
        jets.j2_target_fiber_count,
        jets.j3_target_fiber_count,
    ) == (0, 0, 5, 9)
    assert jets.every_replayed_field_is_mean_zero
    assert jets.every_replayed_field_is_hermitian
    assert jets.every_replayed_field_is_transverse
    assert jets.every_replayed_field_is_gamma_supported

    assert delay.launch_low_coordinate == Fraction(-1, 8_788)
    assert delay.launch_double_low_a_coordinate == Fraction(-1, 39_546)
    assert delay.second_jet_selected_chain_value == (
        (A2, Fraction(0)),
        (-5 * A2, Fraction(0)),
        (-4_394 * A2, Fraction(0)),
    )
    assert delay.second_jet_scalar_digest == (
        "d241d39c479a969086f5a79d69bc5d7bbeca05ad7bef81580c8c4f99d27d18ee"
    )
    assert delay.selected_chain_derivatives_through_three == (
        (Fraction(0), Fraction(0)),
        (Fraction(0), Fraction(0)),
        (Fraction(0), Fraction(0)),
        (Fraction(0), A3),
    )
    assert delay.third_jet_scalar_digest == (
        "d01c07de6f2a403fc750b911b0a37c675164a3bb9656b3d6e02425b9fec7b018"
    )
    assert delay.dangerous_chain_coordinate_first_material_order == 3
    assert delay.bare_cubic_taylor_digest == (
        "5461be175f50e553ca686c48e2009d02ddf7872b0fb94362ad48edd29a2bd805"
    )
    assert delay.bare_cubic_taylor_has_remainder_enclosure is False


def test_selected_homogeneous_ancestry_resums_with_an_exact_all_time_sign() -> None:
    ancestry = _certificate().ledger.selected_ancestry

    assert ancestry.alpha_mode == (6_591, 2_197, 0)
    assert ancestry.beta_mode == (-6_929, -507, 0)
    assert ancestry.vertical_leaf_mode == (0, 0, -2)
    assert ancestry.selected_chain_mode == (-338, 1_690, -2)
    assert ancestry.unique_unordered_nonvertical_target_pair_count == 1
    assert ancestry.unique_unordered_nonvertical_target_pair == (
        (-6_929, -507, 0),
        (6_591, 2_197, 0),
    )
    assert ancestry.alpha_heat_rate == ancestry.beta_heat_rate == 48_268_090
    assert ancestry.selected_chain_rate == 2_970_348
    assert ancestry.selected_rate_gap == 93_565_836
    assert ancestry.selected_source_rate == 96_536_184
    assert ancestry.direct_alpha_beta_ordered_pair_sum == (
        ((Fraction(0), Fraction(0))),
        ((Fraction(0), Fraction(0))),
        ((Fraction(0), Fraction(0))),
    )
    assert ancestry.filtered_second_jet_value == (
        (A2, Fraction(0)),
        (-5 * A2, Fraction(0)),
        (-4_394 * A2, Fraction(0)),
    )
    assert ancestry.chain_mode_dot_selected_direction == 0
    assert ancestry.transverse_polarization_dot_selected_direction == 0
    assert ancestry.selected_residual_amplitude == Fraction(1_690, 1_521) * A2
    assert ancestry.small_time_quadratic_imaginary_coefficient == Fraction(845, 1_521) * A2
    assert ancestry.exponential_strict_convexity_lemma == "exp(y)>1+y for y>0"
    assert ancestry.selected_scalar_factor_positive_for_every_positive_time
    assert ancestry.selected_degree_four_imaginary_residual_positive_for_every_positive_time
    assert ancestry.selected_degree_four_dual_pairing_negative_for_every_positive_time
    assert ancestry.complete_degree_four_homogeneous_sum_signed is False


def test_complete_r0_jet_uses_two_independent_paths_and_keeps_the_subblock_distinct() -> None:
    residual = _certificate().ledger.residual

    assert residual.direct_convolution_coefficients == residual.chain_ode_coefficients
    assert residual.coefficient_digests == (
        "b046757b1e5c3945fd149a35aaf22851c8b21d0453f3678458a6b1ca09f776e5",
        "65ac6ba8d71ee90a3433c01509d6017aeadd5ec1f5b5168b315ecc854c8e8999",
        "8fc38d005ae585a47e75321888239d6d0051c504527d7f976dfa446b09dbf692",
    )
    assert residual.linear_real_coefficient > 0
    assert residual.quadratic_real_coefficient < 0
    assert residual.quadratic_imaginary_coefficient > 0
    assert residual.selected_pair_quadratic_coefficient == (
        Fraction(0),
        Fraction(845, 1_521) * A2,
    )
    assert 0 < residual.selected_pair_quadratic_scalar < residual.quadratic_imaginary_coefficient
    assert residual.signed_degree_zero_quadratic_coefficient == (
        -1_690 * residual.quadratic_imaginary_coefficient
    )
    assert residual.direct_and_chain_ode_paths_agree
    assert residual.complete_quadratic_imaginary_coefficient_is_positive
    assert residual.signed_degree_zero_quadratic_coefficient_is_negative
    assert residual.selected_pair_is_only_a_strict_subblock
    assert residual.complete_residual_interval_sign_proved is False


def test_truth_boundary_and_owning_ledger_mutations_fail_closed() -> None:
    certificate = _certificate()
    truth = certificate.ledger.truth

    rebuilt = B152ReachableFockJetBoundaryCertificate.model_validate_json(
        certificate.model_dump_json(),
        strict=True,
    )
    assert rebuilt == certificate
    assert certificate.schema_version == "b152-reachable-fock-jet-boundary-v1"
    assert certificate.outcome == "exact_reachable_core_and_third_material_jet_boundary"
    assert certificate.mathematical_digest == EXPECTED_MATHEMATICAL_DIGEST
    assert truth.exact_66_mode_core_replayed
    assert truth.exact_material_jets_through_order_three_replayed
    assert truth.selected_degree_three_ancestry_replayed
    assert truth.resummed_degree_four_pair_channel_proved
    assert truth.action_gate_proved is False
    assert truth.rational_center_tube_proved is False
    assert truth.zero_start_tail_energy_envelope_proved is False
    assert truth.complete_residual_interval_sign_proved is False
    assert truth.signed_finite_residual_integral_proved is False
    assert truth.endpoint_target_bound_proved is False
    assert truth.b106_entry_proved is False
    assert truth.strong_or_mild_solution_through_t4_proved is False
    assert truth.uniqueness_through_t4_proved is False
    assert truth.b95_entry_proved is False
    assert truth.continuation_proved is False
    assert truth.global_regularity_proved is False
    assert truth.arbitrary_data_regularity_proved is False
    assert truth.clay_solution_proved is False

    mutations = (
        (
            type(certificate.ledger.core),
            certificate.ledger.core.model_copy(update={"core_support_digest": "0" * 64}),
        ),
        (
            type(certificate.ledger.jets),
            certificate.ledger.jets.model_copy(update={"j3_support_count": 58_141}),
        ),
        (
            type(certificate.ledger.delay),
            certificate.ledger.delay.model_copy(update={"third_jet_scalar": A3 + 1}),
        ),
        (
            type(certificate.ledger.selected_ancestry),
            certificate.ledger.selected_ancestry.model_copy(
                update={"unique_unordered_nonvertical_target_pair_count": 2}
            ),
        ),
        (
            type(certificate.ledger.residual),
            certificate.ledger.residual.model_copy(
                update={"quadratic_imaginary_coefficient": Fraction(1)}
            ),
        ),
        (
            type(certificate.ledger.truth),
            certificate.ledger.truth.model_copy(update={"action_gate_proved": True}),
        ),
    )
    for model_type, forged in mutations:
        with pytest.raises(ValidationError):
            model_type.model_validate_json(forged.model_dump_json(), strict=True)

    forged_top = certificate.model_copy(update={"mathematical_digest": "0" * 64})
    with pytest.raises(ValidationError):
        B152ReachableFockJetBoundaryCertificate.model_validate_json(
            forged_top.model_dump_json(),
            strict=True,
        )

    forged_predecessor = _predecessor().model_copy(update={"mathematical_digest": "0" * 64})
    with pytest.raises(ValidationError):
        build_b152_reachable_fock_jet_boundary_certificate(
            forged_predecessor,
            b96._launch(),
        )

    forged_launch = b96._launch()
    forged_launch.pop(next(iter(forged_launch)))
    with pytest.raises(ReachableFockJetBoundaryError):
        build_b152_reachable_fock_jet_boundary_certificate(
            _predecessor(),
            forged_launch,
        )


def test_proof_and_transitive_dependencies_match_frozen_bytes() -> None:
    assert (
        tuple((relative, _sha256(REPOSITORY_ROOT / relative)) for relative, _ in SOURCE_LOCKS)
        == SOURCE_LOCKS
    )
