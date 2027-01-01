from __future__ import annotations

import hashlib
from fractions import Fraction
from pathlib import Path

import b46_fixed_center_p6_generator as generator
import pytest
import test_b46_fixed_center_h2_commutator as commutator
import test_balanced_multiseed_second_jet_obstruction as b42
import test_dilated_phase_balanced_depth_three_launch as b46
import test_finite_support_clean_edge_obstruction as exact
import test_moving_normal_residual_sign_obstruction as moving
from pydantic import ValidationError

type ExactField = generator.ExactField

PROOF_PATH = (
    Path(__file__).resolve().parents[1] / "proofs" / "b46-fixed-center-sixth-order-passage.md"
)
EXPECTED_CERTIFICATE_DIGEST = "9d36c00fd54bbf4e605e4ea20e5de3f9a519ce10eb6d022a9471f567fcfaab8d"


def _certificate() -> generator.FixedCenterPassageCertificate:
    return generator.FixedCenterPassageCertificate.model_validate_json(
        generator.CERTIFICATE_PATH.read_text()
    )


def _low_order_coefficients() -> tuple[ExactField, ExactField, ExactField, ExactField]:
    initial = generator._initial()
    first = b42._actual_first(initial)
    second = b42._actual_second(initial, first)
    third = moving._add(
        exact._linearized_nonlinear(first, first),
        exact._linearized_nonlinear(initial, second),
        generator._scale(moving._lambda(second), Fraction(-1)),
    )
    coefficients = generator._coefficients((initial, first, second, third))
    return coefficients[0], coefficients[1], coefficients[2], coefficients[3]


def test_canonical_certificate_reconstructs_every_scalar_ledger() -> None:
    certificate_bytes = generator.CERTIFICATE_PATH.read_bytes()
    certificate = _certificate()
    assert hashlib.sha256(certificate_bytes).hexdigest() == EXPECTED_CERTIFICATE_DIGEST
    assert certificate.support_counts == generator.EXPECTED_SUPPORT_COUNTS
    assert certificate.normalized_tail < generator.BOOTSTRAP_THRESHOLD
    assert certificate.slabs[0].gamma[0] > 0
    assert certificate.slabs[1].gamma[1] < 0
    assert certificate.slabs[2].primitives[1][0] > 0
    assert certificate.slabs[2].primitives[3][0] > 0
    assert certificate.slabs[2].signal[0] > 0
    assert certificate.slabs[2].p2[0] > 0
    fixed_center = commutator._fixed_center()
    planar_distance_squared = commutator._relative_planar_distance_squared(fixed_center) * sum(
        (
            commutator._weighted_mode_energy(mode, value, b46.DILATION)
            for mode, value in fixed_center.items()
        ),
        start=Fraction(),
    )
    assert planar_distance_squared == Fraction(46_596_189_552_200, 23_298_085_122_481)
    assert certificate.initial_radius < 1 < planar_distance_squared


def test_literal_low_order_recurrence_matches_full_replay_digests() -> None:
    certificate = _certificate()
    coefficients = _low_order_coefficients()
    assert tuple(len(field) for field in coefficients) == certificate.support_counts[:4]
    assert (
        tuple(generator._field_digest(field) for field in coefficients)
        == (certificate.field_digests[:4])
    )


def test_parallel_collision_merge_is_worker_count_independent() -> None:
    center = generator._initial()
    direction = b42._actual_first(center)
    expected: ExactField | None = None
    original_worker_count = generator.WORKER_COUNT
    try:
        for worker_count in (1, 2, 4):
            generator.WORKER_COUNT = worker_count
            actual = generator._parallel_linearized(center, direction)
            if expected is None:
                expected = actual
            else:
                assert actual == expected
    finally:
        generator.WORKER_COUNT = original_worker_count
    assert generator._parallel_linearized({}, center) == {}


def test_synchronized_scalar_and_interval_forgery_is_rejected() -> None:
    certificate = _certificate()
    residual_forgery = certificate.model_dump()
    forged_residual = tuple(
        value + (Fraction(1) if index == 0 else Fraction())
        for index, value in enumerate(certificate.residual_moments)
    )
    residual_forgery["residual_moments"] = forged_residual
    residual_forgery["forcing"] = certificate.forcing + generator.HORIZON**7 / 7
    with pytest.raises(ValidationError, match="residual moments"):
        generator.FixedCenterPassageCertificate.model_validate(residual_forgery)

    interval_forgery = certificate.model_dump()
    forged_slabs = list(certificate.slabs)
    bridge = forged_slabs[2].model_copy(
        update={
            "primitives": (
                *forged_slabs[2].primitives[:4],
                (
                    forged_slabs[2].primitives[4][0] - 1,
                    forged_slabs[2].primitives[4][1] + 1,
                ),
            )
        }
    )
    forged_slabs[2] = bridge.model_copy(
        update={
            "signal": generator._diagnostic_intervals(bridge.primitives)[0],
            "gamma": generator._diagnostic_intervals(bridge.primitives)[1],
            "p2": generator._p2_interval(bridge.primitives),
        }
    )
    interval_forgery["slabs"] = tuple(forged_slabs)
    with pytest.raises(ValidationError, match="slab primitive"):
        generator.FixedCenterPassageCertificate.model_validate(interval_forgery)


def test_proof_records_the_exact_result_and_every_nonclaim() -> None:
    proof = PROOF_PATH.read_text()
    required_phrases = (
        "fixed amplitude `A=1`",
        "209004",
        "termwise upward rounding",
        "projected residual",
        "positive bridge",
        "open ball",
        "no P1 estimate",
        "no arbitrary-data continuation",
        "no global regularity",
        "Clay problem",
    )
    assert all(phrase in proof for phrase in required_phrases)
