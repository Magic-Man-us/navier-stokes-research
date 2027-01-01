from __future__ import annotations

from fractions import Fraction
from pathlib import Path

import test_dynamic_frame_observability as frame
import test_finite_support_clean_edge_obstruction as exact
import test_threshold_crossing_sign_indefinite as crossing

PROOF_PATH = (
    Path(__file__).resolve().parents[1] / "proofs" / "scalar-endpoint-cancellation-no-go.md"
)


def _determinant_three(gram: tuple[tuple[Fraction, ...], ...]) -> Fraction:
    return (
        gram[0][0] * (gram[1][1] * gram[2][2] - gram[1][2] * gram[2][1])
        - gram[0][1] * (gram[1][0] * gram[2][2] - gram[1][2] * gram[2][0])
        + gram[0][2] * (gram[1][0] * gram[2][1] - gram[1][1] * gram[2][0])
    )


def test_endpoint_log_dissipation_direction_has_both_exact_signs() -> None:
    witness = exact._witness_field()
    enstrophy, stretching, dissipation, nonlinear, lambda_witness = frame._exact_invariants(
        witness
    )
    witness_norm = 2 * enstrophy
    mixed_pair = frame._exact_inner(nonlinear, lambda_witness)
    lambda_norm = frame._exact_inner(lambda_witness, lambda_witness)
    witness_qz = witness_norm * (
        2 * mixed_pair / (stretching * dissipation)
        - 2 * lambda_norm / dissipation**2
    )

    assert (witness_norm, stretching, dissipation, mixed_pair, lambda_norm) == (
        Fraction(168),
        Fraction(2),
        Fraction(652),
        Fraction(6),
        Fraction(2580),
    )
    assert witness_qz == Fraction(-13_104, 26_569) < 0

    threshold = crossing.build_shape(Fraction(1, 3))
    _, invariants = crossing.reconstruct_invariants(threshold)
    threshold_norm = invariants[0]
    threshold_stretching = invariants[1]
    threshold_dissipation = invariants[2]
    threshold_mixed_pair = invariants[3]
    threshold_lambda_norm = invariants[7]
    threshold_qz = threshold_norm * (
        2
        * threshold_mixed_pair
        / (threshold_stretching * threshold_dissipation)
        - 2 * threshold_lambda_norm / threshold_dissipation**2
    )

    assert (
        threshold_norm,
        threshold_stretching,
        threshold_dissipation,
        threshold_mixed_pair,
        threshold_lambda_norm,
    ) == (
        Fraction(1838, 9),
        Fraction(4),
        Fraction(3134, 9),
        Fraction(12),
        Fraction(5726, 9),
    )
    assert threshold_qz == Fraction(3_378_244, 2_455_489) > 0


def test_actual_rank_three_state_has_exact_two_direction_residual_defect() -> None:
    witness = exact._witness_field()
    enstrophy, stretching, dissipation, nonlinear, lambda_witness = frame._exact_invariants(
        witness
    )
    assert (enstrophy, stretching, dissipation) == (
        Fraction(84),
        Fraction(2),
        Fraction(652),
    )

    y_bar = frame._exact_add(
        frame._exact_scale(nonlinear, Fraction(42)),
        frame._exact_scale(witness, -Fraction(1, 2)),
    )
    z_bar = frame._exact_add(
        frame._exact_scale(nonlinear, Fraction(84)),
        frame._exact_scale(lambda_witness, -Fraction(42, 163)),
    )
    residual = frame._exact_residual(witness)

    yy = frame._exact_inner(y_bar, y_bar)
    yz = frame._exact_inner(y_bar, z_bar)
    zz = frame._exact_inner(z_bar, z_bar)
    yg = frame._exact_inner(y_bar, residual)
    zg = frame._exact_inner(z_bar, residual)
    gg = frame._exact_inner(residual, residual)

    assert (yy, yz, zz, yg, zg, gg) == (
        Fraction(4_861_542),
        Fraction(1_584_865_800, 163),
        Fraction(516_667_351_536, 26_569),
        Fraction(9_747_837, 163),
        Fraction(3_178_007_280, 26_569),
        Fraction(13_307_732_019, 9_299_150),
    )

    determinant_two = yy * zz - yz**2
    gram = ((yy, yz, yg), (yz, zz, zg), (yg, zg, gg))
    determinant_three = _determinant_three(gram)

    assert determinant_two == Fraction(425_511_388_512, 26_569) > 0
    assert determinant_three == Fraction(7_203_324_519_796_608, 664_225) > 0
    assert determinant_three / determinant_two == Fraction(
        24_306_650_604, 35_895_775
    )


def test_proof_records_formal_classification_and_truth_boundary() -> None:
    proof = " ".join(PROOF_PATH.read_text().split())

    assert "y>-3" in proof
    assert "No division by `y` occurs" in proof
    assert "J=log(y+3)-H=log(3c/nu)" in proof
    assert "formal cancellation classification" in proof
    assert "does not prove that actual Navier--Stokes values are freely independent" in proof
    assert "no residual-action or trajectory estimate" in proof
    assert "solve the Clay Millennium problem" in proof
