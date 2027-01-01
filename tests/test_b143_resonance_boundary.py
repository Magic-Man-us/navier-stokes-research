from __future__ import annotations

import hashlib
from fractions import Fraction
from pathlib import Path

import pytest
import test_b122_2d3c_linearized_shear_recenter as b122
import test_b134_continuous_newton_recenter as b134
from pydantic import ValidationError

from ns_persistence.certification.resonance_boundary import (
    B143ResonanceBoundaryCertificate,
    build_b143_resonance_boundary_certificate,
)

type SourceLock = tuple[str, str]

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
PROOF_PATH = REPOSITORY_ROOT / "proofs" / "b143-resonance-boundary.md"
EXPECTED_PLANAR_ROW_DIGEST = "36515055d7492b64f0b6ec20ac31943152318d3d0d7e8958cc477b3c31b881ec"
EXPECTED_FULL_ROW_DIGEST = "c5c709316e2450daeeea19cf88299b8945233afdbeaef974c78b92ba1aef1c67"
EXPECTED_RESONANT_ROW_DIGEST = "6032aa469b7d904231328f92b8cadf325faa3f164591699293401b44defa9cd0"
EXPECTED_RESONANT_FIELD_DIGEST = "7cbbfe71c64d2d852612d646a324ce9998d5193b164426beb6031f348b1897d2"
EXPECTED_SOURCE_JET_ROW_DIGEST = "39a0c0e054d014779efe2e6e333b9ceb494a4876a04a77d287659d670cbca9d0"
EXPECTED_SOURCE_JET_FIELD_DIGEST = (
    "e6ece0845ad482790abf20775a0219a223bb907b7254db0d9ae765cc0ecf9f68"
)
EXPECTED_MATHEMATICAL_DIGEST = "23e32c05cbffaa3eac41cc4659a8a66e4b7c40e2305e4e6dd9bb194097180d86"
SOURCE_LOCKS: tuple[SourceLock, ...] = (
    (
        "proofs/b143-resonance-boundary.md",
        "c3316389f9625fd751ca7f13bc520b6bdd09edf2ddd7ae11c1eae12c2d3c0ed4",
    ),
    (
        "proofs/b122-2d3c-linearized-shear-recenter.md",
        "37e42f9c1adbcbec7b33811a4a7759f1dfcebece94e691ce9303550981195f82",
    ),
    (
        "tests/test_b122_2d3c_linearized_shear_recenter.py",
        "ba34ddb0cfec3dfafc3574e034586028af6a2e18e6ade0eacde02c3e41a38e55",
    ),
    (
        "tests/test_finite_support_clean_edge_obstruction.py",
        "a95aacb3357e51a0d394601410bee3224891af18b7b71b346b98878e24530346",
    ),
    (
        "proofs/b125-fixed-vertical-band-global-center.md",
        "8c44c9a613dde98afa830843d35e554f5d4211e78ab8c65c01c3cabb11edafcd",
    ),
    (
        "tests/test_b125_fixed_vertical_band_global_center.py",
        "b442b923490d86d28d77dde586dcb8cec252cfebff90fd29bf820f2fb48fb577",
    ),
    (
        "proofs/b106-intermediate-handoff-frontier.md",
        "22630efb5c5fc3ac0f34eb5bb189bbd70fa8b0205f4c099420f3a42cca7ad8ea",
    ),
    (
        "tests/test_b106_intermediate_handoff_frontier.py",
        "994a882d079f81a5706fb2ee5ce4a4a1badcf116af1a5bfc1ac699eb77fbb5c6",
    ),
    (
        "proofs/b95-lattice-shear-wiener-basin.md",
        "29f3699eeb3b5ed89a5e3bdf3836c1b9e6fa7ef4c6f74356139728cbf270f66e",
    ),
    (
        "tests/test_b95_lattice_shear_wiener_basin.py",
        "7f62fca360d6db6dfe4e2f9431525723378584d72330afda350c0c8cfcdebb04",
    ),
)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _certificate() -> B143ResonanceBoundaryCertificate:
    return build_b143_resonance_boundary_certificate(b134.reconstruct_launch())


def test_launch_rows_split_every_resonance_into_the_b122_linearization() -> None:
    launch = _certificate().launch

    assert launch.planar.support_count == 40
    assert launch.planar.nonzero_row_count == 480
    assert launch.planar.resonant_row_count == 0
    assert launch.planar.minimum_nonzero_absolute_mismatch == 48_268_090
    assert launch.planar.minimum_mismatch_row_count == 12
    assert launch.planar.payload_byte_count == 75_198
    assert launch.planar.payload_digest == EXPECTED_PLANAR_ROW_DIGEST

    assert launch.full.support_count == 44
    assert launch.full.nonzero_row_count == 640
    assert launch.full.resonant_row_count == 160
    assert launch.full.payload_byte_count == 98_722
    assert launch.full.payload_digest == EXPECTED_FULL_ROW_DIGEST

    assert launch.resonant.nonzero_row_count == 160
    assert launch.resonant.payload_byte_count == 23_524
    assert launch.resonant.payload_digest == EXPECTED_RESONANT_ROW_DIGEST
    assert launch.nonresonant.payload_digest == EXPECTED_PLANAR_ROW_DIGEST
    assert launch.nonresonant_payload_equals_planar
    assert launch.resonances_are_exactly_planar_shear
    assert launch.resonant_outputs_are_unique
    assert launch.resonant_aggregate_support_count == 160
    assert launch.resonant_aggregate_digest == EXPECTED_RESONANT_FIELD_DIGEST
    assert tuple(row.grade for row in launch.grade_digests) == (-2, -1, 1, 2)
    assert tuple(row.digest for row in launch.grade_digests) == tuple(
        row.output_digest for row in b122.build_certificate().linearization.oracle_rows
    )


def test_gamma_mismatch_floor_is_nonresonant_for_b122_grades_and_sharp() -> None:
    gamma = _certificate().gamma

    assert gamma.horizontal_basis == ((-46, 9, 0), (9, 46, 0))
    assert gamma.horizontal_basis_norm_square == 2_197
    assert gamma.horizontal_basis_dot_product == 0
    assert gamma.b122_vertical_grades == (-2, -1, 1, 2)
    assert gamma.minimum_nonzero_absolute_mismatch == 2
    assert gamma.b122_grade_pairs_are_nonresonant
    assert gamma.minimum_is_sharp
    assert gamma.witness.left_mode == (-46, 9, 1)
    assert gamma.witness.right_mode == (9, 46, 1)
    assert gamma.witness.output_mode == (-37, 55, 2)
    assert gamma.witness.left_rate == 2_198
    assert gamma.witness.right_rate == 2_198
    assert gamma.witness.output_rate == 4_398
    assert gamma.witness.mismatch == 2
    assert gamma.witness.coefficient == (
        (Fraction(0), Fraction(-162_578, 2_199)),
        (Fraction(0), Fraction(241_670, 2_199)),
        (Fraction(0), Fraction(-9_653_618, 2_199)),
    )
    assert gamma.witness.payload_byte_count == 92
    assert gamma.witness.payload_digest == (
        "b1908fe1a9195eb424055c3c6732f3982a7a8f3d20ad4f1e8b70c63ce67a4768"
    )


def test_first_b122_source_jet_collapses_the_launch_gap_to_two() -> None:
    source = _certificate().source_jet

    assert source.shear_support_count == 4
    assert source.generated_linearization_support_count == 160
    assert source.b_time_derivative_support_count == 164
    assert source.nonzero_row_count == 640
    assert source.payload_byte_count == 112_768
    assert source.payload_digest == EXPECTED_SOURCE_JET_ROW_DIGEST
    assert source.signed_mismatch_counts == (
        (-8, 80),
        (-4, 160),
        (-2, 80),
        (2, 80),
        (4, 160),
        (8, 80),
    )
    assert source.absolute_mismatch_counts == ((2, 160), (4, 320), (8, 160))
    assert source.minimum_horizontal_rate_by_absolute_mismatch == (
        (2, 48_268_090),
        (4, 48_268_090),
        (8, 48_268_090),
    )
    assert source.aggregate_support_count == 360
    assert source.aggregate_digest == EXPECTED_SOURCE_JET_FIELD_DIGEST
    assert source.aggregate_equals_dn_s0_dn_p0_s0
    assert source.launch_gap_survives is False
    assert source.mismatch_two_witness.left_mode == (0, 0, -1)
    assert source.mismatch_two_witness.right_mode == (-6_929, -507, -1)
    assert source.mismatch_two_witness.output_mode == (-6_929, -507, -2)
    assert source.mismatch_two_witness.mismatch == 2
    assert source.mismatch_two_witness.payload_byte_count == 161
    assert source.mismatch_two_witness.payload_digest == (
        "ab1a70e8523e416772fefb36ed80904dfd51aadc5718596255aa78cc940bc383"
    )


def test_parabolic_divided_difference_and_normal_form_scope_are_fail_closed() -> None:
    certificate = _certificate()
    kernel = certificate.parabolic_kernel
    normal_form = certificate.normal_form

    assert kernel.horizon == Fraction(1, 2_500_000)
    assert kernel.launch_gap_time == Fraction(4_826_809, 250_000)
    assert kernel.generated_gap_time == Fraction(1, 1_250_000)
    assert kernel.source_jet_witness_minimum_heat_rate == 48_268_092
    assert kernel.source_jet_witness_output_frequency_strict_upper == 6_948
    assert kernel.exponential_constant_strict_lower == Fraction(27, 10)
    assert kernel.pure_heat_derivative_kernel_strict_upper == Fraction(1_930, 36_201_069)
    assert kernel.pure_heat_derivative_kernel_strict_upper < Fraction(1_333, 25_000_000)
    assert kernel.confluent_formula_certified
    assert kernel.inverse_maximum_rate_bound_certified
    assert kernel.inverse_e_minimum_rate_bound_certified
    assert normal_form.left_coefficient == 1
    assert normal_form.quadratic_coefficient == 1
    assert normal_form.first_cubic_coefficient == 1
    assert normal_form.second_cubic_coefficient == 1
    assert normal_form.cubic_terms_retained
    assert normal_form.interval_remainder_bound_proved is False
    assert certificate.t4_existence_proved is False
    assert certificate.b95_entry_proved is False
    assert certificate.global_regularity_proved is False
    assert certificate.clay_solution_proved is False


def test_certificate_is_strict_frozen_source_locked_and_rejects_forgery() -> None:
    certificate = _certificate()
    rebuilt = B143ResonanceBoundaryCertificate.model_validate_json(
        certificate.model_dump_json(),
        strict=True,
    )

    assert rebuilt == certificate
    assert certificate.model_config["extra"] == "forbid"
    assert certificate.model_config["frozen"] is True
    assert certificate.model_config["strict"] is True
    assert certificate.mathematical_digest == EXPECTED_MATHEMATICAL_DIGEST
    assert (
        tuple((relative, _sha256(REPOSITORY_ROOT / relative)) for relative, _ in SOURCE_LOCKS)
        == SOURCE_LOCKS
    )

    with pytest.raises(ValidationError, match="frozen"):
        certificate.launch.planar.nonzero_row_count = 1  # type: ignore[misc]

    for forged in (
        certificate.model_copy(
            update={
                "ledger": certificate.ledger.model_copy(
                    update={
                        "gamma": certificate.gamma.model_copy(
                            update={"minimum_nonzero_absolute_mismatch": 4}
                        )
                    }
                )
            }
        ),
        certificate.model_copy(
            update={
                "ledger": certificate.ledger.model_copy(
                    update={
                        "source_jet": certificate.source_jet.model_copy(
                            update={"launch_gap_survives": True}
                        )
                    }
                )
            }
        ),
        certificate.model_copy(
            update={
                "ledger": certificate.ledger.model_copy(
                    update={
                        "parabolic_kernel": certificate.parabolic_kernel.model_copy(
                            update={"source_jet_witness_minimum_heat_rate": 48_268_091}
                        )
                    }
                )
            }
        ),
        certificate.model_copy(
            update={
                "ledger": certificate.ledger.model_copy(
                    update={
                        "parabolic_kernel": certificate.parabolic_kernel.model_copy(
                            update={"source_jet_witness_output_frequency_strict_upper": 6_949}
                        )
                    }
                )
            }
        ),
        certificate.model_copy(update={"t4_existence_proved": True}),
        certificate.model_copy(update={"b95_entry_proved": True}),
        certificate.model_copy(update={"clay_solution_proved": True}),
    ):
        with pytest.raises(ValidationError):
            B143ResonanceBoundaryCertificate.model_validate_json(
                forged.model_dump_json(),
                strict=True,
            )


def test_proof_owns_normalization_handoff_scope_and_nonclaims() -> None:
    proof = PROOF_PATH.read_text(encoding="utf-8")
    required_phrases = (
        "every launch resonance",
        "serialized shear-first and",
        "generated-second",
        "without an extra factor",
        "A quantitative normal form based only on",
        "1/|delta|",
        "full nonautonomous",
        "no full-propagator gain is claimed",
        "c_off(T4)=v(T4)-a_B106(T4)",
        "aggregate the signed Fourier coefficients",
        "A(c_off(T4)+h(T4))<1/2",
        "no existence through `T4`",
        "no B95 entry",
        "no arbitrary-data",
        "no Clay Millennium problem solution",
    )
    assert all(phrase in proof for phrase in required_phrases)
