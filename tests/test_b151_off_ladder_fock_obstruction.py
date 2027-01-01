from __future__ import annotations

import hashlib
from fractions import Fraction
from functools import cache
from pathlib import Path

import pytest
import test_b96_first_picard_entry_frontier as b96
import test_b150_fock_ladder_resummation as b150
from pydantic import ValidationError

from ns_persistence.certification.fock_ladder_resummation import (
    EXPECTED_MATHEMATICAL_DIGEST as B150_MATHEMATICAL_DIGEST,
)
from ns_persistence.certification.fock_residual_obstruction import (
    B151FockResidualObstructionCertificate,
    build_b151_fock_residual_obstruction_certificate,
)

type SourceLock = tuple[str, str]

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
EXPECTED_MATHEMATICAL_DIGEST = "ce76b7f8e9940489dc45247e238efa0bd7b4745e05efe656167495416d3b5dd4"
SOURCE_LOCKS: tuple[SourceLock, ...] = (
    (
        "proofs/b151-off-ladder-fock-obstruction.md",
        "4e0411ba0704a7efdf0f0bd10bca612a4befe18d2c6dad5f52e605e9429ad6a6",
    ),
    (
        "src/ns_persistence/certification/fock_residual_obstruction.py",
        "b56ce9e48869b6cd7213f3f40cc8d7f0d483a13463605899d86bd826a69e3714",
    ),
    (
        "research/b151-python-findings.md",
        "6d9f9149f433fb39b02debc5c408c46d560a537cd2a685c807c0260b62928922",
    ),
    (
        "research/b151-python-design.md",
        "777e280f5e6273708136d31ffc6519c281e1abb5b928eb29a4f2488e26e8b8d6",
    ),
    (
        "research/b151-off-ladder-fock-defect-preflight.md",
        "1c95da7eba32c9f03674f86baa6266f6d986dc7f4dfccc9230c9e9e078957201",
    ),
    (
        "research/b151-off-ladder-fock-review.md",
        "edbd13534113fda11c07fdf08b968f37ed2c388d75eadd925b8b14d396904cb4",
    ),
    (
        "tests/test_b150_fock_ladder_resummation.py",
        "51485074cb83ccf9bdc3f8a04232c958cd989625465daf0178de79a5b1cdd580",
    ),
    *b150.SOURCE_LOCKS,
)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


@cache
def _certificate() -> B151FockResidualObstructionCertificate:
    return build_b151_fock_residual_obstruction_certificate(
        b150._certificate(),
        b96._launch(),
    )


def test_source_replay_attaches_b150_and_the_frozen_launch_ball() -> None:
    source = _certificate().source

    assert source.b150_schema_version == "b150-fock-ladder-resummation-v1"
    assert source.b150_mathematical_digest == B150_MATHEMATICAL_DIGEST
    assert source.launch_support_count == 44
    assert source.launch_digest == (
        "090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4"
    )
    assert source.launch_l2_strict_lower == 868_276
    assert source.launch_l2_strict_upper == 868_277
    assert source.b146_signed_cap == Fraction(
        150_406_478_727_049,
        250_000_000,
    )
    assert source.every_launch_mode_inside_invariant_gamma
    assert source.predecessor_certificate_strictly_revalidated


def test_actual_low_history_dual_gives_an_exact_residual_only_duhamel_identity() -> None:
    dual = _certificate().dual

    assert dual.real_chain_pairing == "Re sum_d conj(g_d)*c_d"
    assert dual.chain_generator == (
        "(A_x(t)c)_d=-(lambda+d^2)c_d-i*lambda*(x(t)c_(d+1)+conj(x(t))*c_(d-1))"
    )
    assert dual.propagator_contraction == "||U_x(t,s)||<=e^-lambda(t-s)"
    assert dual.terminal_covector == "g_*=-1690*i*e_0"
    assert dual.backward_dual == "psi(t)=U_x(T4,t)^*g_*"
    assert dual.backward_dual_norm_bound == "||psi(t)||<=1690*e^-lambda*(T4-t)"
    assert dual.low_action_definition == "I(s)=lambda*integral_(T4-s)^T4 |x(t)|dt"
    assert dual.twice_low_action_strict_upper == Fraction(132_551_601, 156_250)
    assert dual.twice_low_action_integer_upper == 849
    assert dual.weighted_adjoint_l1_bound == (
        "sum_d(1+|d|)|psi_d|<=1690*e^-lambda*s*e^(2I(s))*(1+2I(s))"
    )
    assert dual.residual_pairing_bound == (
        "|[psi,R]|<=E*sum_d(1+|d|)|psi_d|+2*lambda*|x|*||psi||2*||c||2"
    )
    assert dual.launch_low_coordinate == Fraction(-1, 8_788)
    assert dual.launch_chain_identically_zero
    assert dual.exact_duhamel_identity == (
        "-Im(u_k0,x(T4))=integral_0^T4 Re sum_d conj(psi_d(t))*R_d(t) dt"
    )
    assert dual.actual_low_history_absorbs_low_forcing
    assert dual.separate_dx_fock_term_required is False
    assert dual.absolute_residual_pairing_time_integrable
    assert dual.finite_chain_boundary_passage_proved
    assert dual.residual_l1_time_l2_chain_proved is False


def test_reachable_support_gate_is_exact_but_unproved() -> None:
    gate = _certificate().reachable_gate

    assert gate.launch_energy_strict_upper == 868_277**2
    assert gate.b146_signed_cap == Fraction(
        150_406_478_727_049,
        250_000_000,
    )
    assert gate.support_rate_integral_strict_upper_target == Fraction(
        150_406_478_727_049,
        188_476_237_182_250_000_000,
    )
    assert gate.average_support_rate_strict_upper_target == Fraction(
        150_406_478_727_049,
        75_390_494_872_900,
    )
    assert gate.dissipative_endpoint_gate == "beta(T4)*868277^2<X_*"
    assert gate.frozen_datum_reachable_enclosure_required
    assert gate.support_rate_gate_proved is False
    assert gate.dissipative_endpoint_gate_proved is False


def test_invariant_lattice_quartet_replays_the_exact_off_ladder_output() -> None:
    witness = _certificate().witness

    assert witness.low_mode == (0, 0, 2)
    assert witness.partner_mode == (-338, 1_690, -2)
    assert witness.output_mode == (-338, 1_690, 0)
    assert witness.low_vector == (
        (Fraction(-338), Fraction(0)),
        (Fraction(1_690), Fraction(0)),
        (Fraction(0), Fraction(0)),
    )
    assert witness.partner_vector == (
        (Fraction(1_690), Fraction(0)),
        (Fraction(338), Fraction(0)),
        (Fraction(0), Fraction(0)),
    )
    assert witness.low_lattice_coordinates == (0, 0)
    assert witness.partner_lattice_coordinates == (14, 34)
    assert witness.low_gamma_coordinates == (0, 0, 2)
    assert witness.partner_gamma_coordinates == (14, 34, -2)
    assert witness.low_transverse_dot == 0
    assert witness.partner_transverse_dot == 0
    assert witness.target_quadratic_coefficient == (
        (Fraction(0), Fraction(-5_019_881_360)),
        (Fraction(0), Fraction(-1_003_976_272)),
        (Fraction(0), Fraction(0)),
    )
    assert witness.target_quadratic_multiplier == 2_970_344
    assert tuple(
        (output.mode, output.gamma_coordinates, output.value)
        for output in witness.nonzero_quadratic_outputs
    ) == (
        (
            (-338, 1_690, -4),
            (14, 34, -4),
            (
                (Fraction(0), Fraction(-5_019_881_360)),
                (Fraction(0), Fraction(-1_003_976_272)),
                (Fraction(0), Fraction(0)),
            ),
        ),
        (
            (-338, 1_690, 0),
            (14, 34, 0),
            (
                (Fraction(0), Fraction(-5_019_881_360)),
                (Fraction(0), Fraction(-1_003_976_272)),
                (Fraction(0), Fraction(0)),
            ),
        ),
        (
            (338, -1_690, 0),
            (-14, -34, 0),
            (
                (Fraction(0), Fraction(5_019_881_360)),
                (Fraction(0), Fraction(1_003_976_272)),
                (Fraction(0), Fraction(0)),
            ),
        ),
        (
            (338, -1_690, 4),
            (-14, -34, 4),
            (
                (Fraction(0), Fraction(5_019_881_360)),
                (Fraction(0), Fraction(1_003_976_272)),
                (Fraction(0), Fraction(0)),
            ),
        ),
    )
    assert witness.complete_ordered_pair_normalization_owned
    assert witness.physical_hermitian_normalization_owned
    assert witness.witness_inside_invariant_gamma_lattice


def test_complete_fock_defect_is_isolated_for_every_reverse_time() -> None:
    isolation = _certificate().isolation

    assert isolation.normalized_low_coordinate == 0
    assert isolation.only_nonzero_positive_chain_coordinate_index == 2
    assert isolation.only_nonzero_positive_chain_coordinate_value == 1
    assert isolation.low_forcing_is_zero
    assert isolation.degree_zero_chain_residual == (
        Fraction(0),
        Fraction(-2_970_344),
    )
    assert tuple(
        (residual.index, residual.value) for residual in isolation.active_chain_residuals
    ) == (
        (0, (Fraction(0), Fraction(-2_970_344))),
        (4, (Fraction(0), Fraction(-2_970_344))),
    )
    assert isolation.terminal_defect_coefficient == 5_019_881_360
    assert isolation.exact_defect_formula == "5019881360*e^(-lambda*s)"
    assert isolation.every_positive_degree_dc_term_vanishes
    assert isolation.every_dx_term_vanishes
    assert isolation.complete_fock_defect_isolated_for_every_reverse_time


def test_scalar_energy_comparison_cost_exceeds_the_b146_budget_exactly() -> None:
    obstruction = _certificate().obstruction

    assert obstruction.horizon == Fraction(1, 2_500_000)
    assert obstruction.hermitian_energy == 11_881_376
    assert obstruction.hermitian_dissipation == 17_645_934_482_176
    assert obstruction.defect_over_energy == Fraction(845, 2)
    assert obstruction.twice_dissipation_over_energy == 2_970_352
    assert obstruction.initial_window == Fraction(1, 5_940_704)
    assert obstruction.heat_factor_lower == Fraction(371_295, 742_588)
    assert obstruction.exponential_ramp_lower == Fraction(1, 3)
    assert obstruction.retention_lower == Fraction(
        116_029_321_239,
        116_029_375_000,
    )
    assert obstruction.beta_endpoint_strict_lower == Fraction(
        485_380_470_278_295_423,
        20_474_522_636_272_073_600_000,
    )
    assert obstruction.launch_energy_strict_lower == 868_276**2
    assert obstruction.signed_cost_strict_lower == Fraction(
        22_870_618_479_394_026_003_348_666_903,
        1_279_657_664_767_004_600_000,
    )
    assert obstruction.signed_cost_strict_lower > obstruction.b146_signed_cap
    assert obstruction.signed_cost_gap == Fraction(
        27_625_929_082_574_114_114_150_909_991_623,
        1_599_572_080_958_755_750_000_000,
    )
    assert obstruction.invariant_lattice_universal_scalar_energy_comparison_obstructed


def test_truth_boundary_and_strict_mutations_fail_closed() -> None:
    certificate = _certificate()
    truth = certificate.truth

    rebuilt = B151FockResidualObstructionCertificate.model_validate_json(
        certificate.model_dump_json(),
        strict=True,
    )
    assert rebuilt == certificate
    assert certificate.mathematical_digest == EXPECTED_MATHEMATICAL_DIGEST
    assert certificate.outcome == "invariant_lattice_fock_scalar_energy_obstruction"
    assert truth.b150_fock_scalar_energy_universal_comparison_obstructed
    assert truth.invariant_gamma_lattice_comparison_obstructed
    assert truth.reachable_set_comparison_obstructed is False
    assert truth.mode_weighted_comparison_obstructed is False
    assert truth.complete_navier_stokes_residual_control_proved is False
    assert truth.b106_entry_proved is False
    assert truth.b95_entry_proved is False
    assert truth.continuation_proved is False
    assert truth.global_regularity_proved is False
    assert truth.arbitrary_data_regularity_proved is False
    assert truth.clay_solution_proved is False

    forged_witness = certificate.witness.model_copy(
        update={"witness_inside_invariant_gamma_lattice": False},
    )
    with pytest.raises(ValidationError):
        type(certificate.witness).model_validate_json(
            forged_witness.model_dump_json(),
            strict=True,
        )

    forged_mode = certificate.witness.model_copy(
        update={"low_mode": (0, 0, 3)},
    )
    with pytest.raises(ValidationError):
        type(certificate.witness).model_validate_json(
            forged_mode.model_dump_json(),
            strict=True,
        )

    forged_outputs = certificate.witness.model_copy(
        update={"nonzero_quadratic_outputs": certificate.witness.nonzero_quadratic_outputs[:-1]},
    )
    with pytest.raises(ValidationError):
        type(certificate.witness).model_validate_json(
            forged_outputs.model_dump_json(),
            strict=True,
        )

    forged_isolation = certificate.isolation.model_copy(
        update={"only_nonzero_positive_chain_coordinate_index": 1},
    )
    with pytest.raises(ValidationError):
        type(certificate.isolation).model_validate_json(
            forged_isolation.model_dump_json(),
            strict=True,
        )

    forged_residual = certificate.isolation.model_copy(
        update={"active_chain_residuals": certificate.isolation.active_chain_residuals[:1]},
    )
    with pytest.raises(ValidationError):
        type(certificate.isolation).model_validate_json(
            forged_residual.model_dump_json(),
            strict=True,
        )

    forged_dual = certificate.dual.model_copy(
        update={"launch_low_coordinate": Fraction(-1, 8_789)},
    )
    with pytest.raises(ValidationError):
        type(certificate.dual).model_validate_json(
            forged_dual.model_dump_json(),
            strict=True,
        )

    forged_obstruction = certificate.obstruction.model_copy(
        update={"initial_window": Fraction(1, 5_940_702)},
    )
    with pytest.raises(ValidationError):
        type(certificate.obstruction).model_validate_json(
            forged_obstruction.model_dump_json(),
            strict=True,
        )

    forged_truth = certificate.truth.model_copy(
        update={"reachable_set_comparison_obstructed": True},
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
