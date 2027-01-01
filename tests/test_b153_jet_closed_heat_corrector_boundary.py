from __future__ import annotations

import hashlib
from fractions import Fraction
from functools import cache
from pathlib import Path

import pytest
import test_b96_first_picard_entry_frontier as b96
import test_b152_reachable_fock_jet_boundary as b152_test
from pydantic import ValidationError

from ns_persistence.certification.jet_closed_heat_corrector_boundary import (
    EXPECTED_MATHEMATICAL_DIGEST,
    B153JetClosedHeatCorrectorBoundaryCertificate,
    JetClosedHeatCorrectorBoundaryError,
    build_b153_jet_closed_heat_corrector_boundary_certificate,
)

type SourceLock = tuple[str, str]

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
SOURCE_LOCKS: tuple[SourceLock, ...] = (
    (
        "src/ns_persistence/certification/jet_closed_heat_corrector_boundary.py",
        "85cd22fda3b107d8129fb2bd76673c7bd6e81b3fd3c6df1f23fb2c6076663ce1",
    ),
    (
        "research/b153-python-design.md",
        "ca1d3fa835f6b0086e39391b940f5f4b835b6a3ebf5e85dc6bb29cf0188fea18",
    ),
    (
        "research/b153-python-findings.md",
        "491803c1970f0b284931e1b73d8df521ba77c5a8196c08a2d11ce48f8051424c",
    ),
    (
        "research/b153-jet-closed-heat-corrector-preflight.md",
        "7edcaf7992b6c47cf9c0332dd8a760126095fb8b09bccf6e7a17071b24f747a2",
    ),
    (
        "tests/test_b152_reachable_fock_jet_boundary.py",
        "543b1d8fec94c4213773b730bab3a9ab1ba744b9a95e1e7c387be2069f088068",
    ),
    *b152_test.SOURCE_LOCKS,
)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


@cache
def _certificate() -> B153JetClosedHeatCorrectorBoundaryCertificate:
    return build_b153_jet_closed_heat_corrector_boundary_certificate(
        b152_test._certificate(),
        b96._launch(),
    )


def test_exact_f66_omitted_forcing_and_frozen_scale_reconstruct() -> None:
    certificate = _certificate()
    source = certificate.ledger.source
    diagnostic = certificate.ledger.frozen_launch

    assert source.b152_schema_version == "b152-reachable-fock-jet-boundary-v1"
    assert source.b152_mathematical_digest == (
        "18257b3fb7a9415ebb0819536a12581b38783125a36d5f398fcda9b22db5a6fc"
    )
    assert source.launch_support_count == 44
    assert source.launch_digest == (
        "090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4"
    )
    assert source.predecessor_certificate_strictly_revalidated
    assert source.launch_strictly_revalidated

    assert (diagnostic.f66_support_count, diagnostic.launch_quadratic_support_count) == (
        66,
        622,
    )
    assert diagnostic.launch_quadratic_rows_inside_f66 == 8
    assert diagnostic.omitted_forcing_row_count == 614
    assert diagnostic.omitted_forcing_field_digest == (
        "05e9cb8800ba025b2114eae349372d78de54a91122409db9043397ad24495353"
    )
    assert diagnostic.omitted_forcing_support_digest == (
        "ae19ce7ce435ab8c808cc3a0faab66f0cbf09854064e07e67df861388ecb5e38"
    )
    assert diagnostic.omitted_rate_ledger_digest == (
        "1559bc7d0f7f4143579038366dfac9060bfb49d02c5d04826e18a7a16bf0c9b9"
    )
    assert (
        diagnostic.minimum_omitted_heat_rate,
        diagnostic.maximum_omitted_heat_rate,
    ) == (15_223_013, 2_431_226_564)
    assert diagnostic.h_minus_one_forcing_square_digest == (
        "6f9ab899a63ac8cc72636ea950e82acf9e6bb20514ef5391b09cea9f0c0f667e"
    )
    assert diagnostic.l2_forcing_square_digest == (
        "0a406a74e9c1cd458bd711be3f5e305cb23172c6f44a4f3563ad45d3a396857e"
    )
    assert diagnostic.frozen_horizon_source_scale == (
        Fraction(1, 2_500_000) * diagnostic.h_minus_one_forcing_square
    )
    assert diagnostic.frozen_scale_ratio > 3_500
    assert diagnostic.frozen_scale_margin > 0
    assert diagnostic.truth_effect == "none"
    assert diagnostic.time_integral_lower_bound_proved is False
    assert diagnostic.every_f66_young_tube_rejected is False
    assert diagnostic.constructed_directed_envelope_gate_open


def test_nested_jet_closed_supports_and_delayed_onset_reconstruct() -> None:
    certificate = _certificate()
    supports = certificate.ledger.supports
    onset = certificate.ledger.delayed_onset

    assert (
        supports.f1_support_count,
        supports.f2_support_count,
        supports.f3_support_count,
    ) == (658, 7_478, 58_142)
    assert (
        supports.f1_support_digest,
        supports.f2_support_digest,
        supports.f3_support_digest,
    ) == (
        "81457186c74cf927d150a41db8fa6ee09f415952eeac07ecd2abf499eef735cb",
        "fcb5f77d7940cfe90c95f54867371daaab98cb348497d53b00a3c26023f3346c",
        "87005d160c7d7cccae3bf5044a30a8614ec0b18281a48bfabf14fd19777a12cd",
    )
    assert (
        supports.f1_chain_overlap_count,
        supports.f2_chain_overlap_count,
        supports.f3_chain_overlap_count,
    ) == (0, 10, 18)
    assert (
        supports.f1_augmented_support_count,
        supports.f2_augmented_support_count,
        supports.f3_augmented_support_count,
    ) == (680, 7_490, 58_146)
    assert (
        supports.pure_f1_first_tail_row_count,
        supports.f1_augmented_first_tail_row_count,
        supports.pure_f2_first_tail_row_count,
        supports.f2_augmented_first_tail_row_count,
    ) == (6_820, 6_810, 50_664, 50_656)
    assert supports.f3_first_tail_row_count_replayed is False
    assert supports.all_replayed_jets_are_mean_zero
    assert supports.all_replayed_jets_are_hermitian
    assert supports.all_replayed_jets_are_transverse
    assert supports.all_replayed_jets_are_gamma_supported

    assert tuple(
        (
            row.retained_jet_depth,
            row.omitted_forcing_time_order,
            row.omitted_amplitude_time_order,
            row.omitted_energy_time_order,
            row.pointwise_young_energy_time_order,
        )
        for row in onset.depth_rows
    ) == (
        (0, 0, 1, 2, 1),
        (1, 1, 2, 4, 3),
        (2, 2, 3, 6, 5),
        (3, 3, 4, 8, 7),
    )
    assert onset.full_and_center_forcing_derivatives_agree_through_depth_at_launch
    assert onset.qzz_has_same_launch_expansion_through_first_omitted_order
    assert onset.qzz_equals_quu_on_positive_time_interval is False
    assert onset.directed_remainder_enclosure_through_t4_proved is False


def test_bv_amplitude_theorem_and_exact_heat_corrector_reconstruct() -> None:
    certificate = _certificate()
    amplitude = certificate.ledger.amplitude
    corrector = certificate.ledger.corrector

    assert amplitude.representative == "strong-energy-inequality representative"
    assert amplitude.eta_has_bounded_variation_representative
    assert amplitude.cp_domain == ("real Hermitian transverse h in P_perp with ||h||_2=1")
    assert amplitude.singular_derivative_part_is_nonpositive
    assert amplitude.bv_chain_rule_applied
    assert amplitude.epsilon_limit_taken_down_to_zero
    assert amplitude.locally_bounded_km_condition.endswith("K_m locally bounded")
    assert amplitude.cp_directed_tube_bound_proved is False
    assert amplitude.fp_directed_tube_bound_proved is False

    assert corrector.dynamic_core_support_count == 680
    assert corrector.omitted_jet_row_count == 6_810
    assert corrector.omitted_jet_field_digest == (
        "073bb6831b113c36a1158fc48a6ff2857e82282dc9010ae438adfde0bc52afef"
    )
    assert corrector.omitted_jet_support_digest == (
        "460d009766c60d6e5e82d6b8dd999384e5200f4b25bebef8178ac8529e80b977"
    )
    assert corrector.omitted_jet_rate_ledger_digest == (
        "c1821e43f5dc741106edab732cd05c7c7758e8ed6afc3c2bb3b19765ccf90d97"
    )
    assert (
        corrector.minimum_omitted_jet_heat_rate,
        corrector.maximum_omitted_jet_heat_rate,
        corrector.distinct_omitted_jet_heat_rate_count,
    ) == (248_261, 5_019_881_364, 1_803)
    assert corrector.omitted_jet_l2_square_digest == (
        "8e59c336712d892b66d7eec381e9b711d2e45fe5c6ed37dd2e42fa405464a457"
    )
    assert corrector.omitted_jet_h_minus_one_square_digest == (
        "3713206ca5e83b3d5817ac76a42506d8ce99d39ff74e679feeff9af792126585"
    )
    assert corrector.exact_modewise_formula_owned_for_every_omitted_row
    assert "Q(Y1,rho)+Q(rho,Y1)+Q(rho,rho)" in corrector.remainder_equation
    assert corrector.qzz_launch_value_vanishes
    assert corrector.qzz_first_derivative_equals_s1
    assert corrector.quantitative_feasibility_proved is False
    assert corrector.interval_remainder_bound_proved is False


def test_truth_boundary_and_owning_ledger_mutations_fail_closed() -> None:
    certificate = _certificate()
    truth = certificate.ledger.truth

    rebuilt = B153JetClosedHeatCorrectorBoundaryCertificate.model_validate_json(
        certificate.model_dump_json(),
        strict=True,
    )
    assert rebuilt == certificate
    assert certificate.schema_version == "b153-jet-closed-heat-corrector-boundary-v1"
    assert certificate.outcome == "exact_jet_closed_heat_corrector_boundary"
    assert certificate.mathematical_digest == EXPECTED_MATHEMATICAL_DIGEST
    assert truth.exact_f66_omitted_forcing_census_replayed
    assert truth.delayed_onset_identity_proved
    assert truth.bv_amplitude_inequality_proved
    assert truth.exact_6810_row_heat_corrector_replayed
    assert truth.f66_time_resolved_young_tube_rejected is False
    assert truth.constructed_directed_young_envelope_proved is False
    assert truth.directed_center_tube_proved is False
    assert truth.heat_corrector_quantitative_feasibility_proved is False
    assert truth.heat_corrector_remainder_tube_proved is False
    assert truth.complete_interval_residual_budget_proved is False
    assert truth.action_gate_proved is False
    assert truth.endpoint_target_bound_proved is False
    assert truth.lifespan_through_t4_proved is False
    assert truth.uniqueness_through_t4_proved is False
    assert truth.continuation_proved is False
    assert truth.global_regularity_proved is False
    assert truth.arbitrary_data_regularity_proved is False
    assert truth.clay_solution_proved is False

    mutated_gh2 = certificate.ledger.frozen_launch.h_minus_one_forcing_square + 1
    mutated_frozen_scale = Fraction(1, 2_500_000) * mutated_gh2
    mutated_ratio = mutated_frozen_scale / certificate.ledger.frozen_launch.launch_energy_cap
    mutated_margin = mutated_frozen_scale - (
        certificate.ledger.frozen_launch.scale_multiplier
        * certificate.ledger.frozen_launch.launch_energy_cap
    )
    mutations = (
        (
            type(certificate.ledger.frozen_launch),
            certificate.ledger.frozen_launch.model_copy(update={"omitted_forcing_row_count": 613}),
        ),
        (
            type(certificate.ledger.frozen_launch),
            certificate.ledger.frozen_launch.model_copy(
                update={"every_f66_young_tube_rejected": True}
            ),
        ),
        (
            type(certificate.ledger.frozen_launch),
            certificate.ledger.frozen_launch.model_copy(
                update={
                    "h_minus_one_forcing_square": mutated_gh2,
                    "frozen_horizon_source_scale": mutated_frozen_scale,
                    "frozen_scale_ratio": mutated_ratio,
                    "frozen_scale_margin": mutated_margin,
                }
            ),
        ),
        (
            type(certificate.ledger.supports),
            certificate.ledger.supports.model_copy(update={"f1_support_count": 657}),
        ),
        (
            type(certificate.ledger.delayed_onset),
            certificate.ledger.delayed_onset.model_copy(
                update={"qzz_equals_quu_on_positive_time_interval": True}
            ),
        ),
        (
            type(certificate.ledger.amplitude),
            certificate.ledger.amplitude.model_copy(
                update={"cp_domain": "unrestricted complex tail"}
            ),
        ),
        (
            type(certificate.ledger.corrector),
            certificate.ledger.corrector.model_copy(update={"omitted_jet_row_count": 6_809}),
        ),
        (
            type(certificate.ledger.corrector),
            certificate.ledger.corrector.model_copy(
                update={
                    "omitted_jet_l2_square": (
                        certificate.ledger.corrector.omitted_jet_l2_square + 1
                    )
                }
            ),
        ),
        (
            type(certificate.ledger.corrector),
            certificate.ledger.corrector.model_copy(
                update={
                    "omitted_jet_h_minus_one_square": (
                        certificate.ledger.corrector.omitted_jet_h_minus_one_square + 1
                    )
                }
            ),
        ),
        (
            type(certificate.ledger.corrector),
            certificate.ledger.corrector.model_copy(
                update={"quantitative_feasibility_proved": True}
            ),
        ),
        (
            type(certificate.ledger.truth),
            certificate.ledger.truth.model_copy(update={"endpoint_target_bound_proved": True}),
        ),
    )
    for model_type, forged in mutations:
        with pytest.raises(ValidationError):
            model_type.model_validate_json(forged.model_dump_json(), strict=True)

    forged_top = certificate.model_copy(update={"mathematical_digest": "0" * 64})
    with pytest.raises(ValidationError):
        B153JetClosedHeatCorrectorBoundaryCertificate.model_validate_json(
            forged_top.model_dump_json(),
            strict=True,
        )

    forged_predecessor = b152_test._certificate().model_copy(
        update={"mathematical_digest": "0" * 64}
    )
    with pytest.raises(ValidationError):
        build_b153_jet_closed_heat_corrector_boundary_certificate(
            forged_predecessor,
            b96._launch(),
        )

    forged_launch = b96._launch()
    forged_launch.pop(next(iter(forged_launch)))
    with pytest.raises(JetClosedHeatCorrectorBoundaryError):
        build_b153_jet_closed_heat_corrector_boundary_certificate(
            b152_test._certificate(),
            forged_launch,
        )


def test_design_and_transitive_dependencies_match_frozen_bytes() -> None:
    assert (
        tuple((relative, _sha256(REPOSITORY_ROOT / relative)) for relative, _ in SOURCE_LOCKS)
        == SOURCE_LOCKS
    )
