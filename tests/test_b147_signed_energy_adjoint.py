from __future__ import annotations

import hashlib
from fractions import Fraction
from functools import cache
from pathlib import Path

import pytest
import test_b146_tail_allowance as b146
from pydantic import ValidationError

from ns_persistence.certification.signed_energy_adjoint import (
    B147SignedEnergyAdjointCertificate,
    build_b147_signed_energy_adjoint_certificate,
)
from ns_persistence.certification.tail_allowance import (
    EXPECTED_MATHEMATICAL_DIGEST as B146_MATHEMATICAL_DIGEST,
)

type SourceLock = tuple[str, str]

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
EXPECTED_MATHEMATICAL_DIGEST = "6126b1d59f7466f4d5a48896820d8d0cf4476ca04093547e5505fc9d3a03d894"
SOURCE_LOCKS: tuple[SourceLock, ...] = (
    (
        "proofs/b147-signed-energy-adjoint-obstruction.md",
        "abf7287f14b776520117a6f61b31ad49cb9c5790e1cf8518749d7b88425f8deb",
    ),
    (
        "src/ns_persistence/certification/signed_energy_adjoint.py",
        "ad97ad7252dcd23514e868650e54dbee1f3b87341ce4b3d2c19741365ce66903",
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
def _certificate() -> B147SignedEnergyAdjointCertificate:
    return build_b147_signed_energy_adjoint_certificate(b146._certificate())


def test_endpoint_support_and_terminal_riesz_covector_are_exact() -> None:
    certificate = _certificate()
    source = certificate.source
    support = certificate.endpoint_support
    riesz = certificate.terminal_riesz

    assert source.b146_schema_version == "b146-tail-allowance-v1"
    assert source.b146_mathematical_digest == B146_MATHEMATICAL_DIGEST
    assert source.launch_energy_strict_lower == 868_276**2
    assert source.mode_norm_cap == Fraction(76_692_557, 125)
    assert source.rational_component_cap == Fraction(
        150_406_478_727_049,
        250_000_000,
    )
    assert source.predecessor_certificate_strictly_revalidated

    assert support.target_mode == (-338, 1_690, 0)
    assert support.target_rate == 2_970_344
    assert support.transverse_x_fraction_of_norm_square == Fraction(25, 26)
    assert support.mode_norm_cap == Fraction(76_692_557, 125)
    assert support.exact_component_support_square == (Fraction(25, 26) * support.mode_norm_cap**2)
    assert support.rational_component_cap == Fraction(
        150_406_478_727_049,
        250_000_000,
    )
    assert support.rational_component_cap_predecessor == (
        support.rational_component_cap - Fraction(1, 10**9)
    )
    assert support.rational_cap_exceeds_exact_support
    assert support.endpoint_geometry_is_support_optimal
    assert support.strict_support_is_an_unattained_supremum

    assert riesz.transverse_vector == (
        Fraction(25, 26),
        Fraction(5, 26),
        Fraction(0),
    )
    assert riesz.plus_mode_covector == (
        (Fraction(0), Fraction(-25, 52)),
        (Fraction(0), Fraction(-5, 52)),
        (Fraction(0), Fraction(0)),
    )
    assert riesz.minus_mode_covector == tuple(
        (real, -imaginary) for real, imaginary in riesz.plus_mode_covector
    )
    assert riesz.transverse_probe_pairings == tuple(Fraction(value) for value in (0, -1, 0, 0))
    assert riesz.hermitian_half_factor_is_required
    assert riesz.full_pairing_equals_negative_target_imaginary_x


def test_vertical_unit_pair_reconstructs_the_quadratic_rayleigh_witness() -> None:
    witness = _certificate().restricted_witness

    assert witness.low_mode == (0, 0, 1)
    assert witness.partner_mode == (-338, 1_690, -1)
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
    assert witness.low_transverse_dot == 0
    assert witness.partner_transverse_dot == 0
    assert witness.vector_norm_square == witness.output_rate
    assert witness.target_quadratic_coefficient == (
        (Fraction(0), Fraction(-5_019_881_360)),
        (Fraction(0), Fraction(-1_003_976_272)),
        (Fraction(0), Fraction(0)),
    )
    assert witness.terminal_covector_pairing == 5_019_881_360
    assert witness.hermitian_energy == 4 * witness.output_rate
    assert witness.hermitian_enstrophy == (2 * witness.output_rate * (witness.output_rate + 2))
    assert witness.rayleigh_q_coefficient == Fraction(845, 2)
    assert witness.rayleigh_beta_coefficient == 2_970_346
    assert witness.restricted_low_mode_count == 32
    assert witness.restricted_rate_shell_counts == ((1, 6), (2, 12), (3, 8), (4, 6))
    assert witness.selected_witness_belongs_to_restricted_set
    assert witness.pair_block_matches_direct_bilinear_evaluation


def test_restricted_witness_obstructs_the_heat_target_scalar_energy_dual() -> None:
    obstruction = _certificate().obstruction

    assert obstruction.horizon == Fraction(1, 2_500_000)
    assert obstruction.initial_window == Fraction(1, 5_940_692)
    assert obstruction.initial_window < obstruction.horizon
    assert obstruction.heat_factor_lower == Fraction(742_587, 1_485_173)
    assert obstruction.exponential_ramp_lower == Fraction(1, 3)
    assert obstruction.low_mode_retention_lower == Fraction(
        1_856_465_389_827,
        1_856_466_250_000,
    )
    assert obstruction.beta_endpoint_strict_lower == Fraction(
        77_660_404_629_864_384_627,
        3_275_903_770_113_872_717_000_000,
    )
    assert obstruction.launch_energy_strict_lower == 868_276**2
    assert obstruction.signed_cost_strict_lower == Fraction(
        3_659_276_781_833_916_369_347_178_351_147,
        204_743_985_632_117_044_812_500,
    )
    assert obstruction.b146_signed_cap == Fraction(
        150_406_478_727_049,
        250_000_000,
    )
    assert obstruction.signed_cost_strict_lower > obstruction.b146_signed_cap
    assert obstruction.admissible_initial_multiplier_is_nonnegative
    assert obstruction.restricted_witness_obstruction


def test_truth_boundary_rejects_every_unproved_promotion() -> None:
    certificate = _certificate()
    truth = certificate.truth

    assert certificate.outcome == "restricted_witness_obstruction"
    assert truth.endpoint_support_optimality_proved
    assert truth.fixed_covector_scalar_energy_universal_rayleigh_comparison_obstructed
    assert truth.time_dependent_multimode_dual_obstructed is False
    assert truth.signed_support_improvement_proved is False
    assert truth.b106_entry_proved is False
    assert truth.strong_or_mild_solution_through_t4_proved is False
    assert truth.uniqueness_through_t4_proved is False
    assert truth.b95_entry_proved is False
    assert truth.continuation_proved is False
    assert truth.global_regularity_proved is False
    assert truth.arbitrary_data_regularity_proved is False
    assert truth.clay_solution_proved is False


def test_certificate_is_strict_frozen_round_trips_and_rejects_forgery() -> None:
    certificate = _certificate()
    rebuilt = B147SignedEnergyAdjointCertificate.model_validate_json(
        certificate.model_dump_json(),
        strict=True,
    )

    assert rebuilt == certificate
    assert certificate.model_config["extra"] == "forbid"
    assert certificate.model_config["frozen"] is True
    assert certificate.model_config["strict"] is True
    assert certificate.mathematical_digest == EXPECTED_MATHEMATICAL_DIGEST

    forged_witness = certificate.restricted_witness.model_copy(
        update={"partner_mode": (-338, 1_690, 1)},
    )
    with pytest.raises(ValidationError):
        type(certificate.restricted_witness).model_validate_json(
            forged_witness.model_dump_json(),
            strict=True,
        )

    forged_obstruction = certificate.obstruction.model_copy(
        update={"restricted_witness_obstruction": False},
    )
    with pytest.raises(ValidationError):
        type(certificate.obstruction).model_validate_json(
            forged_obstruction.model_dump_json(),
            strict=True,
        )

    forged_riesz = certificate.terminal_riesz.model_copy(
        update={
            "plus_mode_covector": tuple(
                (2 * real, 2 * imaginary)
                for real, imaginary in certificate.terminal_riesz.plus_mode_covector
            )
        },
    )
    with pytest.raises(ValidationError):
        type(certificate.terminal_riesz).model_validate_json(
            forged_riesz.model_dump_json(),
            strict=True,
        )

    forged_source = certificate.source.model_copy(
        update={"launch_energy_strict_lower": 868_277**2},
    )
    with pytest.raises(ValidationError):
        type(certificate.source).model_validate_json(
            forged_source.model_dump_json(),
            strict=True,
        )

    forged_support = certificate.endpoint_support.model_copy(
        update={
            "rational_component_cap_predecessor": (
                certificate.endpoint_support.rational_component_cap
            )
        },
    )
    with pytest.raises(ValidationError):
        type(certificate.endpoint_support).model_validate_json(
            forged_support.model_dump_json(),
            strict=True,
        )

    forged_shells = certificate.restricted_witness.model_copy(
        update={"restricted_rate_shell_counts": ((1, 6), (2, 12), (3, 8), (4, 5))},
    )
    with pytest.raises(ValidationError):
        type(certificate.restricted_witness).model_validate_json(
            forged_shells.model_dump_json(),
            strict=True,
        )

    forged_truth = certificate.truth.model_copy(
        update={"signed_support_improvement_proved": True},
    )
    with pytest.raises(ValidationError):
        type(certificate.truth).model_validate_json(
            forged_truth.model_dump_json(),
            strict=True,
        )

    with pytest.raises(ValidationError):
        B147SignedEnergyAdjointCertificate.model_validate_json(
            certificate.model_copy(
                update={"outcome": "signed_support_improvement"},
            ).model_dump_json(),
            strict=True,
        )

    with pytest.raises(ValidationError):
        B147SignedEnergyAdjointCertificate.model_validate_json(
            certificate.model_copy(
                update={"mathematical_digest": "f" * 64},
            ).model_dump_json(),
            strict=True,
        )

    forged_b146 = b146._certificate().model_copy(
        update={"mathematical_digest": "0" * 64},
    )
    with pytest.raises(ValidationError):
        build_b147_signed_energy_adjoint_certificate(forged_b146)


def test_proof_and_transitive_dependencies_match_frozen_bytes() -> None:
    assert (
        tuple((relative, _sha256(REPOSITORY_ROOT / relative)) for relative, _ in SOURCE_LOCKS)
        == SOURCE_LOCKS
    )
