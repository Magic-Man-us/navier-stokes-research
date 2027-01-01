from __future__ import annotations

import hashlib
import sys
from decimal import Decimal
from fractions import Fraction
from functools import cache
from pathlib import Path

import pytest
from pydantic import ValidationError

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
TEST_ROOT = REPOSITORY_ROOT / "tests"
if str(TEST_ROOT) not in sys.path:
    sys.path.insert(0, str(TEST_ROOT))

import test_b96_first_picard_entry_frontier as b96  # noqa: E402
import test_b116_first_picard_defect_support as b116  # noqa: E402
import test_b145_second_feedback as b145  # noqa: E402

from ns_persistence.certification.second_feedback import (  # noqa: E402
    EXPECTED_MATHEMATICAL_DIGEST as B145_MATHEMATICAL_DIGEST,
)
from ns_persistence.certification.tail_allowance import (  # noqa: E402
    AGGREGATE_OMITTED_RESPONSE_ANNULUS,
    EXPECTED_MATHEMATICAL_DIGEST,
    B146TailAllowanceCertificate,
    EnergyAnnulusLedger,
    HalfKernelNormalizationLedger,
    LinearTailLedger,
    MaterializationAndNonlinearLedger,
    RawD0BoundLedger,
    SignedTransversePortalLedger,
    SourceReplayLedger,
    TailAllowanceError,
    TailAllowanceTruthBoundary,
    build_b146_tail_allowance_certificate,
)
from ns_persistence.types import (  # noqa: E402
    ExactGaussianFourierField,
    ExactSymbolicHeatField,
)

type B146Inputs = tuple[ExactGaussianFourierField, ExactSymbolicHeatField]
type SourceLock = tuple[str, str]

PROOF_PATH = REPOSITORY_ROOT / "proofs" / "b146-tail-allowance.md"
SOURCE_LOCKS: tuple[SourceLock, ...] = (
    (
        "proofs/b146-tail-allowance.md",
        "1e1e3766a0e38b2752fa3cb4f97bf8a819534efccfd59580fb3cf6235f65d315",
    ),
    (
        "src/ns_persistence/certification/tail_allowance.py",
        "63106ebb79ec0ed8911982b7048a6db28eeb9b4702504eb6fd1d5d9b92bda793",
    ),
    (
        "research/b146-python-findings.md",
        "529b0841b9459e18949bd6277b4654040051be03b3e811e722d5460544d6213d",
    ),
    (
        "research/b146-python-design.md",
        "1539d607b291ada6564c906bb37d533e473507c3453217afb68ea094b4305810",
    ),
    (
        "research/b146-tail-allowance-preflight.md",
        "cda03c2e00060cfaaea787beea901b26aeb272e650f7467e9de167cb8d0142f9",
    ),
    (
        "research/b146-tail-allowance-review.md",
        "caf7d37e57beab8e077ef1c4efd96471dc2c438d80f9ac0231c97ed80acc8556",
    ),
    ("pyproject.toml", "82ef6e288e9ffd153ddfc041db1e48506dd16d6534113156b05bfa40e1807715"),
    (
        "src/ns_persistence/types.py",
        "6e834b200ebe584fe85f81b12c5d98ba1e7cee2c6b076e35347a47eceb65f416",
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
        "proofs/b116-first-picard-defect-support.md",
        "eac96beaf6cb8adc5c1e5d337240041ba5c3d78ceef5bcfdd9423d9494dbd266",
    ),
    (
        "tests/test_b116_first_picard_defect_support.py",
        "983b1d4bb77d29c5493b0e69dd880f835385a98f1a0ca9f381a21a0da13e370d",
    ),
    (
        "proofs/b143-resonance-boundary.md",
        "c3316389f9625fd751ca7f13bc520b6bdd09edf2ddd7ae11c1eae12c2d3c0ed4",
    ),
    (
        "src/ns_persistence/certification/resonance_boundary.py",
        "2697fd057914b55183e697f44ee3ca1b0dd9c6035e0f4ec3f97129f847bb58a2",
    ),
    (
        "tests/test_b143_resonance_boundary.py",
        "2d1dcf7306e0991e5c4b7b3545badc996f008fded8c4add2ce5bb30449babee3",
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
        "proofs/b132-b125-c2-aposteriori-no-go.md",
        "2ea85e5f3345deb92baa22bc124b52d910dcc401366cf555bf25c3e487dc9299",
    ),
    (
        "tests/test_b132_b125_c2_aposteriori_no_go.py",
        "0a1eb7fb23b95e46357633f96329adbd1fcf80828245a648503778aed0fdf108",
    ),
    (
        "research/b133-cayley-graph-agmon-route.md",
        "2ceb137722242321a025748efdd62df184cff0205ffac233c3ef7f36f085eac9",
    ),
    (
        "tests/test_b133_cayley_graph_agmon_route.py",
        "8c06142902784c56be31f5014607178e90dc6bd369ac46f215da2e2fdf747ba2",
    ),
    (
        "proofs/b138-projected-center-correction-radius.md",
        "5025a351e6995636e0e5c30183e9220b5ae8dde96777be28a722d27b658ce738",
    ),
    (
        "src/ns_persistence/certification/projected_center_correction.py",
        "0c9dac6365ab2974c9e65464cbc640f3cb0663ebcc2bb05e524e2f4c4aa3f9a3",
    ),
    (
        "tests/test_b138_projected_center_correction.py",
        "8633a14e2faeff615e9e13945b8aa7fb42524d77e07919478f532e791f67c3bf",
    ),
)


@cache
def _inputs() -> B146Inputs:
    launch = b96._launch()
    groups = b96._active_rate_groups(launch)
    heat, d1, _ = b116._symbolic_center(launch, groups)
    cross = b116._field_add(b116._bilinear(heat, d1), b116._bilinear(d1, heat))
    defect = b116._field_add(cross, b116._bilinear(d1, d1))
    return launch, defect


@cache
def _certificate() -> B146TailAllowanceCertificate:
    launch, defect = _inputs()
    return build_b146_tail_allowance_certificate(launch, defect, b145._certificate())


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_builder_reconstructs_launch_rate_groups_center_defect_and_word_radii() -> None:
    sources = _certificate().ledger.sources

    assert sources.launch_support_count == 44
    assert sources.launch_digest == (
        "090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4"
    )
    assert sources.rate_group_count == 630
    assert sources.rate_group_digest == (
        "fac1916d497e2f06fff4f96e337eed13f7652cfb14f1a439551ff4bda184a0ed"
    )
    assert sources.d1_mode_count == 622
    assert sources.center_row_count == 1_128
    assert sources.defect_row_count == 246_460
    assert sources.center_maximum_word_radius == 2
    assert sources.defect_maximum_word_radius == 4
    assert sources.target_gamma_coordinate == (14, 34)
    assert sources.target_shortest_word_radius == 2
    assert sources.target_ordered_gamma_witnesses == (
        ((-129, 73), (143, -39)),
        ((143, -39), (-129, 73)),
    )
    assert sources.target_unordered_witness_count == 1
    assert sources.target_word_witness_digest == (
        "c2ae9f969de73da87ad6f4e4910444344e13fddc78549c4469d2c7c2927b7f51"
    )
    assert sources.target_unique_unordered_physical_witness == (
        (6_591, 2_197, 0),
        (-6_929, -507, 0),
    )
    assert sources.b144_predecessor_reconstructed
    assert sources.b145_predecessor_reconstructed
    assert sources.b145_mathematical_digest == B145_MATHEMATICAL_DIGEST


def test_half_kernel_normalization_keeps_factor_two_and_correct_power_range() -> None:
    ledger = _certificate().ledger.half_kernel

    assert ledger.center_wiener_fraction_digest == (
        "c531e7845258673b6ad2f6a1454f18c2075afefee728657b9828c01dbe711706"
    )
    assert ledger.center_wiener_integer_ceiling == 10_156_910
    assert ledger.minimum_group_max_rate == 48_268_091
    assert ledger.linearization_factor == 2
    assert ledger.qbar_squared == Fraction(11_347_910_282_291, 118_750)
    assert ledger.qbar_squared < 9_776**2
    assert ledger.zero_power_is_equality
    assert ledger.strict_q_power_comparison_minimum_power == 1
    assert ledger.omitted_linear_tail_start == 3


def test_both_raw_d0_replays_and_complete_linear_tail_are_frozen() -> None:
    ledger = _certificate().ledger.linear_tail

    assert ledger.degree_counts == ((0, 130_824), (1, 108_392), (2, 7_244))
    assert (ledger.minimum_forcing_rate, ledger.maximum_forcing_rate) == (
        15_223_014,
        3_686_196_908,
    )
    assert (ledger.minimum_kernel_max_rate, ledger.maximum_kernel_max_rate) == (
        15_223_014,
        7_179_321_452,
    )
    assert ledger.gamma_integral_bound.fraction_digest == (
        "955af804fb37163e43d041f2a699e63c28330ea83e5ebf00d2e6a292fbbd52a9"
    )
    assert (
        ledger.gamma_integral_bound.numerator_digits,
        ledger.gamma_integral_bound.denominator_digits,
        ledger.gamma_integral_bound.strict_integer_ceiling,
    ) == (16_283, 16_274, 5_578_565_277)
    assert ledger.positive_kernel_bound.fraction_digest == (
        "cf118efd8c1750075a3b2c589a39160f0bc0a5dc9b304a4e2aeb851532830650"
    )
    assert (
        ledger.positive_kernel_bound.numerator_digits,
        ledger.positive_kernel_bound.denominator_digits,
        ledger.positive_kernel_bound.strict_integer_ceiling,
    ) == (34_017, 34_007, 4_813_321_773)
    assert ledger.selected_bound == "positive_kernel"
    assert ledger.upper_expression == "2*4813321773*exp(9776^2)"
    assert ledger.linear_volterra_series_converges_in_operator_norm
    assert ledger.complete_omitted_linear_tail_is_finite


def test_energy_portal_is_dynamic_universal_and_keeps_static_fallback() -> None:
    ledger = _certificate().ledger.energy_annulus

    assert ledger.launch_l2_square_digest == (
        "32802ac9ce4d7172f8bf9ef6a11c941e300b1fe18f6f5f6be09d7e747f4c6f96"
    )
    assert ledger.d1_per_mode_ledger_digest == (
        "64777e3393eb5cb7df506bd2d8885a15105371ede2cc901d3a73dd01fc80ddde"
    )
    assert ledger.d1_l2_square_digest == (
        "07e4e24da6e6dd0b6bd9552b4f7f7e850745192cd44ea1a33f0284130791a067"
    )
    assert ledger.center_l2_triangle_cap == 4_074_712
    assert ledger.reconstructed_center_has_target_mode is False
    assert ledger.launch_is_mean_zero
    assert ledger.launch_is_hermitian
    assert ledger.both_target_signs_absent_from_launch
    assert ledger.both_target_signs_absent_from_center
    assert ledger.hermitian_energy_coefficient_cap == Fraction(
        76_745_551_053_475_001,
        125_000_000_000,
    )
    assert ledger.dynamic_mode_norm_upper == Fraction(4_308_671_489, 2_500_000)
    assert ledger.dynamic_energy_coefficient_cap == Fraction(76_692_557, 125)
    assert ledger.dynamic_energy_coefficient_cap_digest == (
        "76a6cc5c758826e61917f2fc9b8ec9022dc18fb5581c6d4b3c044ba324a11223"
    )
    assert ledger.dynamic_series_term_count == 20
    assert ledger.dynamic_weighted_energy_gap_digest == (
        "c11c6ec7860f37384f145f0858265dcc36303c83219b443808f394ffb8ad323c"
    )
    assert ledger.dynamic_cap_is_strictly_sharper_than_static_cap
    assert ledger.aggregate_omitted_response_annulus == AGGREGATE_OMITTED_RESPONSE_ANNULUS
    assert ledger.aggregate_omitted_response_annulus_digest == (
        "2e6fb1289e1c66183409cf7c1b9f1b0770bae008eece0b37a25dd0e4b62a5909"
    )
    assert ledger.aggregate_omitted_response_annulus[0] > Decimal("531973.8637")
    assert ledger.annulus_applies_to_every_energy_inequality_solution
    assert ledger.coefficientwise_weak_to_duhamel_lemma_applies


def test_signed_transverse_portal_forces_omitted_response_halfspace() -> None:
    ledger = _certificate().ledger.signed_transverse_portal

    assert ledger.b145_prefix_component_interval_digest == (
        "ee9ce305e788b3736314998d6ebea1aa8a3d4a650e697abeae7a66e43a2bb911"
    )
    assert ledger.transversality_y_over_x == Fraction(1, 5)
    assert ledger.dynamic_vector_cap == Fraction(76_692_557, 125)
    assert ledger.transverse_x_grid_step == Fraction(1, 10**9)
    assert ledger.dynamic_transverse_x_cap == Fraction(
        150_406_478_727_049,
        250_000_000,
    )
    assert ledger.dynamic_transverse_x_cap_digest == (
        "af15b33982c7e9f89dc81f2a526544a2f22ff745177301840ba3702e7be9bf2b"
    )
    assert ledger.cap_is_minimal_strict_grid_point
    assert ledger.omitted_imaginary_x_strict_lower > Fraction(519_767)
    assert ledger.omitted_imaginary_y_strict_lower == ledger.omitted_imaginary_x_strict_lower / 5
    assert ledger.signed_halfspace_digest == (
        "5f90ea32bbc7de80836987990297c05941d1fbe0c444aa90504956fc025bee5e"
    )
    assert ledger.signed_halfspaces_apply_to_every_leray_hopf_solution
    assert ledger.radial_annulus_is_energy_support_optimal
    assert ledger.b106_endpoint_box_follows is False


def test_materialization_nonlinear_and_truth_boundaries_stay_fail_closed() -> None:
    resources = _certificate().ledger.materialization_and_nonlinear
    truth = _certificate().ledger.truth_boundary

    assert (resources.minimum_horizontal_cutoff, resources.minimum_vertical_cutoff) == (
        6_129_027,
        20_313_820,
    )
    assert resources.horizontal_diamond_site_count == 751_298_949_013
    assert resources.rectangular_scalar_site_count == 30_523_503_984_177_468_333
    assert resources.binary64_byte_count == 244_188_031_873_419_746_664
    assert resources.raw_nonlinear_coefficient_cap == Fraction(24_433_140_254_121, 1_723)
    assert resources.radius_conditions_are_sufficient_not_necessary
    assert resources.nonlinear_response_bound_promoted is False

    assert truth.complete_linear_volterra_series_converges
    assert truth.omitted_linear_tail_is_finite
    assert truth.aggregate_energy_annulus_proved_for_every_leray_hopf_solution
    assert truth.signed_aggregate_halfspace_proved_for_every_leray_hopf_solution
    assert truth.signed_aggregate_response_direction_determined is False
    assert truth.b106_endpoint_box_proved is False
    assert truth.strong_solution_through_t4_proved is False
    assert truth.mild_solution_uniqueness_through_t4_proved is False
    assert truth.b106_path_membership_through_t4_proved is False
    assert truth.b95_entry_proved is False
    assert truth.continuation_proved is False
    assert truth.global_smoothness_proved is False
    assert truth.arbitrary_data_regularity_proved is False
    assert truth.clay_solution_proved is False


def test_builder_rejects_changed_launch_and_deleted_defect_row() -> None:
    launch, defect = _inputs()
    changed_launch = dict(launch)
    changed_mode = min(changed_launch)
    changed_value = changed_launch[changed_mode]
    changed_launch[changed_mode] = (
        (changed_value[0][0] + 1, changed_value[0][1]),
        changed_value[1],
        changed_value[2],
    )
    deleted_defect = dict(defect)
    del deleted_defect[min(deleted_defect)]

    with pytest.raises(TailAllowanceError, match="launch input drifted"):
        build_b146_tail_allowance_certificate(changed_launch, defect, b145._certificate())
    with pytest.raises(TailAllowanceError, match="defect input drifted"):
        build_b146_tail_allowance_certificate(launch, deleted_defect, b145._certificate())


def test_builder_rejects_rehashed_b145_endpoint_forgery() -> None:
    launch, defect = _inputs()
    predecessor = b145._certificate()
    forged_prefix = predecessor.ledger.depth_two_prefix.model_copy(
        update={"target_mode": (1, 0, 0)},
    )
    forged_ledger = predecessor.ledger.model_copy(
        update={"depth_two_prefix": forged_prefix},
    )
    forged_digest = hashlib.sha256(forged_ledger.model_dump_json().encode()).hexdigest()
    forged_predecessor = predecessor.model_copy(
        update={"ledger": forged_ledger, "mathematical_digest": forged_digest},
    )

    with pytest.raises(ValidationError):
        build_b146_tail_allowance_certificate(launch, defect, forged_predecessor)


def test_owning_ledgers_reject_every_material_forgery() -> None:
    ledger = _certificate().ledger

    source_mutations = (
        {"rate_group_count": 629},
        {"launch_digest": "0" * 64},
        {"b145_mathematical_digest": "0" * 64},
        {"defect_maximum_word_radius": 3},
        {"target_word_witness_digest": "0" * 64},
    )
    for source_update in source_mutations:
        forged_source = ledger.sources.model_copy(update=source_update)
        with pytest.raises(ValidationError):
            SourceReplayLedger.model_validate(forged_source.model_dump())

    half_kernel_mutations = (
        {"linearization_factor": 1},
        {"qbar_integer_ceiling": 9_775},
        {"strict_q_power_comparison_minimum_power": 0},
    )
    for half_kernel_update in half_kernel_mutations:
        forged_half_kernel = ledger.half_kernel.model_copy(update=half_kernel_update)
        with pytest.raises(ValidationError):
            HalfKernelNormalizationLedger.model_validate(forged_half_kernel.model_dump())

    raw_bound = ledger.linear_tail.positive_kernel_bound
    for raw_update in (
        {"fraction_digest": "0" * 64},
        {"strict_integer_ceiling": 4_813_321_772},
    ):
        forged_raw_bound = raw_bound.model_copy(update=raw_update)
        with pytest.raises(ValidationError):
            RawD0BoundLedger.model_validate(forged_raw_bound.model_dump())

    forged_linear = ledger.linear_tail.model_copy(update={"omitted_tail_start": 2})
    with pytest.raises(ValidationError):
        LinearTailLedger.model_validate(forged_linear.model_dump())

    energy_mutations = (
        {"reconstructed_center_has_target_mode": True},
        {
            "aggregate_omitted_response_annulus": (
                Decimal(),
                ledger.energy_annulus.aggregate_omitted_response_annulus[1],
            )
        },
        {
            "aggregate_omitted_response_annulus": (
                ledger.energy_annulus.aggregate_omitted_response_annulus[0],
                Decimal("2000000"),
            )
        },
        {"dynamic_energy_coefficient_cap": Fraction(613_541)},
    )
    for energy_update in energy_mutations:
        forged_energy = ledger.energy_annulus.model_copy(update=energy_update)
        with pytest.raises(ValidationError):
            EnergyAnnulusLedger.model_validate(forged_energy.model_dump())

    signed_mutations = (
        {"transversality_y_over_x": Fraction(1, 4)},
        {"dynamic_transverse_x_cap": Fraction(601_626)},
        {"omitted_imaginary_x_strict_lower": Fraction(519_768)},
        {"signed_halfspace_digest": "0" * 64},
        {"b106_endpoint_box_follows": True},
    )
    for signed_update in signed_mutations:
        forged_signed = ledger.signed_transverse_portal.model_copy(update=signed_update)
        with pytest.raises(ValidationError):
            SignedTransversePortalLedger.model_validate(forged_signed.model_dump())

    resource_mutations = (
        {"minimum_horizontal_cutoff": 6_129_026},
        {"minimum_vertical_cutoff": 20_313_819},
        {"rectangular_scalar_site_count": 30_523_503_984_177_468_332},
        {"nonlinear_response_bound_promoted": True},
    )
    for resource_update in resource_mutations:
        forged_resources = ledger.materialization_and_nonlinear.model_copy(update=resource_update)
        with pytest.raises(ValidationError):
            MaterializationAndNonlinearLedger.model_validate(forged_resources.model_dump())

    forged_truth = ledger.truth_boundary.model_copy(update={"clay_solution_proved": True})
    with pytest.raises(ValidationError):
        TailAllowanceTruthBoundary.model_validate(forged_truth.model_dump())


def test_certificate_is_strict_frozen_round_trips_and_rejects_rehashed_forgery() -> None:
    certificate = _certificate()
    rebuilt = B146TailAllowanceCertificate.model_validate_json(
        certificate.model_dump_json(),
        strict=True,
    )

    assert rebuilt == certificate
    assert certificate.model_config["extra"] == "forbid"
    assert certificate.model_config["frozen"] is True
    assert certificate.model_config["strict"] is True
    assert certificate.mathematical_digest == EXPECTED_MATHEMATICAL_DIGEST

    with pytest.raises(ValidationError, match="frozen"):
        certificate.mathematical_digest = "0" * 64  # type: ignore[misc]

    forged_sources = certificate.ledger.sources.model_copy(update={"rate_group_count": 629})
    forged_ledger = certificate.ledger.model_copy(update={"sources": forged_sources})
    forged_digest = hashlib.sha256(forged_ledger.model_dump_json().encode()).hexdigest()
    payload = {
        "schema_version": certificate.schema_version,
        "ledger": forged_ledger.model_dump(),
        "mathematical_digest": forged_digest,
    }
    with pytest.raises(ValidationError):
        B146TailAllowanceCertificate.model_validate(payload)

    with pytest.raises(ValidationError):
        B146TailAllowanceCertificate.model_validate(
            certificate.model_copy(update={"mathematical_digest": "0" * 64}).model_dump()
        )


def test_proof_and_all_transitive_dependencies_match_frozen_bytes() -> None:
    assert PROOF_PATH.is_file()
    observed = tuple((path, _sha256(REPOSITORY_ROOT / path)) for path, _ in SOURCE_LOCKS)

    assert observed == SOURCE_LOCKS
