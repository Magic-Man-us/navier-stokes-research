from __future__ import annotations

import hashlib
from fractions import Fraction
from functools import cache
from pathlib import Path

import pytest
import test_b96_first_picard_entry_frontier as b96
import test_b149_infinite_normal_form_quartic as b149
from pydantic import ValidationError

from ns_persistence.certification.fock_ladder_resummation import (
    B150FockLadderResummationCertificate,
    build_b150_fock_ladder_resummation_certificate,
)
from ns_persistence.certification.infinite_normal_form_quartic import (
    EXPECTED_MATHEMATICAL_DIGEST as B149_MATHEMATICAL_DIGEST,
)

type SourceLock = tuple[str, str]

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
EXPECTED_MATHEMATICAL_DIGEST = "94da4415d6e633eefc0dc5815ab670ac960ea53379b09e83d990f77a01621ecf"
SOURCE_LOCKS: tuple[SourceLock, ...] = (
    (
        "proofs/b150-fock-ladder-resummation.md",
        "7a291e728e34e6dce86793bcf4994b87e0381e8a66705990749ed756cf6a0059",
    ),
    (
        "src/ns_persistence/certification/fock_ladder_resummation.py",
        "d1297c950306fa7ba2b610c38c2eb53491f19fd84d87e72b004c87e0b0cc83fb",
    ),
    (
        "research/b150-python-findings.md",
        "2b605ce0f54523f3b9a3813fd57e5bcd43ae549f621dfcf609fb2b823c8a7a30",
    ),
    (
        "research/b150-python-design.md",
        "020d35aded3acc29601b92323e293af5566305a502271402633ea980754009a1",
    ),
    (
        "research/b150-generating-function-ladder-preflight.md",
        "c7afb1c6b0a67d79f25ff1ab4712bfa8d084b47f642c560f5ca42a07a1c917e4",
    ),
    (
        "research/b150-fock-ladder-review.md",
        "1897bb6e027ac2cd721a27329921749706ec1d510274ed1c6c2e2bceeabe4241",
    ),
    (
        "tests/test_b149_infinite_normal_form_quartic.py",
        "d8cc1758f4d64ef93e258025d57c5bf545233984383ff6a860a21ff97a8e9aaa",
    ),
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
def _certificate() -> B150FockLadderResummationCertificate:
    return build_b150_fock_ladder_resummation_certificate(
        b149._certificate(),
        b96._launch(),
    )


def test_source_replay_attaches_b149_and_exact_launch_annulus() -> None:
    source = _certificate().source

    assert source.b149_schema_version == "b149-infinite-normal-form-quartic-v1"
    assert source.b149_mathematical_digest == B149_MATHEMATICAL_DIGEST
    assert source.launch_support_count == 44
    assert source.launch_digest == (
        "090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4"
    )
    assert source.launch_l2_strict_lower == 868_276
    assert source.launch_l2_strict_upper == 868_277
    assert source.predecessor_certificate_strictly_revalidated


def test_bidirectional_vertical_chain_replays_both_exact_interactions() -> None:
    chain = _certificate().chain

    assert chain.target_mode == (-338, 1_690, 0)
    assert chain.low_mode == (0, 0, 1)
    assert chain.target_vector == (
        (Fraction(-338), Fraction(0)),
        (Fraction(1_690), Fraction(0)),
        (Fraction(0), Fraction(0)),
    )
    assert chain.transverse_vector == (
        (Fraction(1_690), Fraction(0)),
        (Fraction(338), Fraction(0)),
        (Fraction(0), Fraction(0)),
    )
    assert chain.target_rate == 2_970_344
    assert chain.representative_indices == (-5, -1, 0, 1, 5)
    assert chain.positive_low_interaction_multiplier == "-i*lambda"
    assert chain.negative_low_interaction_multiplier == "-i*lambda"
    assert chain.complete_ordered_pair_normalization_owned
    assert chain.all_integer_index_identity_proved


def test_generating_equation_makes_the_complete_ladder_skew_and_contracting() -> None:
    generating = _certificate().generating

    assert generating.chain_coordinate_definition == "r_d=k0-d*e"
    assert generating.normalized_low_coordinate == "x=(a dot u_e)/lambda"
    assert generating.normalized_chain_coordinate == "c_d=(b dot u_r_d)/lambda"
    assert generating.exact_chain_equation == (
        "c_d'=-(lambda+d^2)c_d-i*lambda*(x*c_(d+1)+conj(x)*c_(d-1))+R_d"
    )
    assert generating.generating_equation == (
        "C_t=C_theta_theta-lambda*C-i*lambda*(x*e^-i_theta+conj(x)*e^i_theta)*C+R"
    )
    assert generating.potential_is_real_before_multiplication_by_negative_i
    assert generating.homogeneous_l2_identity == ("0.5*d||C||2^2+||C_theta||2^2+lambda*||C||2^2=0")
    assert generating.homogeneous_contraction == "||C(t)||2<=e^-lambda(t-s)*||C(s)||2"
    assert generating.arbitrary_prescribed_l1_low_history_owned


def test_bivariate_fock_resummation_recovers_b148_and_b149_atoms() -> None:
    fock = _certificate().fock

    assert fock.coefficient_rate_formula == "lambda+(p-q)^2+p+q"
    assert fock.coefficient_recurrence == ("f_pq'+[lambda+(p-q)^2+p+q]f_pq=f_(p-1,q)+f_(p,q-1)")
    assert tuple(
        (witness.p, witness.q, witness.rate, witness.predecessor_count)
        for witness in fock.rate_witnesses
    ) == (
        (0, 0, 2_970_344, 0),
        (1, 0, 2_970_346, 1),
        (0, 1, 2_970_346, 1),
        (1, 1, 2_970_346, 2),
        (2, 0, 2_970_350, 1),
        (2, 1, 2_970_348, 2),
    )
    assert tuple(
        tuple((atom.rate, atom.coefficient) for atom in degree.atoms)
        for degree in fock.monotone_degrees
    ) == (
        ((2_970_344, Fraction(1)),),
        (
            (2_970_344, Fraction(1, 2)),
            (2_970_346, Fraction(-1, 2)),
        ),
        (
            (2_970_344, Fraction(1, 12)),
            (2_970_346, Fraction(-1, 8)),
            (2_970_350, Fraction(1, 24)),
        ),
        (
            (2_970_344, Fraction(1, 144)),
            (2_970_346, Fraction(-1, 80)),
            (2_970_350, Fraction(1, 144)),
            (2_970_356, Fraction(-1, 720)),
        ),
    )
    assert fock.terminal_functional == "-1690*Im(c_0)"
    assert fock.storage_phase_formula == "i*(-i)^(p+q)"
    assert fock.homogeneous_storage_derivative_zero
    assert fock.complete_bidirectional_paths_owned


def test_entire_bound_and_energy_ball_gate_are_exact() -> None:
    domain = _certificate().domain

    assert domain.degree_sum_bound == ("sum_(p+q=m)f_pq<=e^-lambda*s*(2s)^m/m!")
    assert domain.sharpened_degree_sum_bound == ("sum_(p+q=m)f_pq<=e^-lambda*s*[2*(1-e^-s)]^m/m!")
    assert domain.absolute_fock_majorant == "e^-lambda*s*e^(2lambda*s*rho)"
    assert domain.fock_series_entire_in_low_coordinate
    assert domain.fock_gradient_entire_in_low_coordinate
    assert domain.joint_low_chain_energy_bound == ("2*lambda*(|x|^2+sum_d|c_d|^2)<=E")
    assert domain.low_coordinate_integer_ceiling == 357
    assert domain.previous_integer_pair_energy == 752_899_034_368
    assert domain.ceiling_integer_pair_energy == 757_134_744_912
    assert domain.launch_energy_strict_upper == 868_277**2
    assert domain.exponent_at_integer_ceiling == Fraction(132_551_601, 156_250)
    assert domain.absolute_exponent_integer_upper == 849
    assert domain.absolute_majorant_is_not_competitive


def test_one_sided_finite_degree_witness_has_an_exact_method_boundary() -> None:
    boundary = _certificate().finite_degree_boundary

    assert boundary.last_degree_with_upper_above_b146 == 1_142
    assert boundary.first_degree_with_upper_below_b146 == 1_143
    assert boundary.b146_signed_cap == Fraction(150_406_478_727_049, 250_000_000)
    assert boundary.last_upper_squared_strictly_above_cap_squared
    assert boundary.first_upper_squared_strictly_below_cap_squared
    assert boundary.monotonicity_ratio_rational_upper_at_first < 1
    assert boundary.upper_sequence_strictly_decreases_after_first
    assert boundary.one_sided_witness_obstructs_every_finite_degree is False


def test_residual_boundary_is_exact_and_every_regularization_promotion_stays_false() -> None:
    certificate = _certificate()
    residual = certificate.residual
    truth = certificate.truth

    assert residual.low_forcing_definition == "F_e=(a dot Q_e(u,u))/lambda"
    assert residual.chain_residual_definition == (
        "R_d=(b dot Q_r_d(u,u))/lambda+i*lambda*(x*c_(d+1)+conj(x)*c_(d-1))"
    )
    assert residual.full_defect_identity == "dV/dt=D_xV[F_e]+D_cV[R]"
    assert residual.fixed_low_forcing_bound == "|F_e|<=E/sqrt(lambda)"
    assert residual.complementary_polarizations_in_residual
    assert residual.off_ladder_convolutions_in_residual
    assert residual.factorial_dual_decay_owns_full_defect
    assert residual.full_fock_defect_chain_rule_on_energy_space
    assert residual.full_residual_pairing_bound_proved is False
    assert residual.b146_budget_residual_bound_proved is False
    assert certificate.outcome == "bidirectional_vertical_ladder_fock_resummation"
    assert truth.exact_bidirectional_ladder_equation_proved
    assert truth.homogeneous_ladder_contraction_proved
    assert truth.entire_bivariate_fock_resummation_proved
    assert truth.full_fock_defect_identity_proved
    assert truth.one_sided_witness_obstructs_all_finite_degrees is False
    assert truth.complete_navier_stokes_residual_control_proved is False
    assert truth.reachable_set_bound_proved is False
    assert truth.b106_entry_proved is False
    assert truth.b95_entry_proved is False
    assert truth.continuation_proved is False
    assert truth.global_regularity_proved is False
    assert truth.arbitrary_data_regularity_proved is False
    assert truth.clay_solution_proved is False


def test_strict_round_trip_digest_and_mutations_fail_closed() -> None:
    certificate = _certificate()

    rebuilt = B150FockLadderResummationCertificate.model_validate_json(
        certificate.model_dump_json(),
        strict=True,
    )
    assert rebuilt == certificate
    assert certificate.mathematical_digest == EXPECTED_MATHEMATICAL_DIGEST

    forged_chain = certificate.chain.model_copy(
        update={"positive_low_interaction_multiplier": "+i*lambda"},
    )
    with pytest.raises(ValidationError):
        type(certificate.chain).model_validate_json(
            forged_chain.model_dump_json(),
            strict=True,
        )

    forged_fock = certificate.fock.model_copy(
        update={"complete_bidirectional_paths_owned": False},
    )
    with pytest.raises(ValidationError):
        type(certificate.fock).model_validate_json(
            forged_fock.model_dump_json(),
            strict=True,
        )

    forged_truth = certificate.truth.model_copy(
        update={"complete_navier_stokes_residual_control_proved": True},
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
