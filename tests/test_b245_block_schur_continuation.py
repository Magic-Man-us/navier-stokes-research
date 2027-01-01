from __future__ import annotations

import hashlib
from itertools import pairwise
from pathlib import Path

import numpy as np
import pytest
from pydantic import ValidationError

from ns_persistence.certification import b233_periodic_adjoint_feshbach as b233
from ns_persistence.experiments import b245_block_schur_continuation as b245

ROOT = Path(__file__).resolve().parents[1]
REPORT_PATH = ROOT / "research/runs/b245-block-schur-continuation/b245-report.json"


def test_persisted_continuation_replays_exactly() -> None:
    built = b245.build_b245_block_schur_continuation()
    persisted = b245.B245BlockSchurContinuationReport.model_validate_json(
        REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )

    assert persisted == built
    assert persisted.verdict == "TESTED_HORIZONTAL_LADDER_REMAINS_NONCERTIFYING"
    assert persisted.payload.numerical_sha256 == (
        "5cb464402f0cdaf6b3fa0445a64a42e162e01b46249b0c868eae4785a0eb1126"
    )
    assert persisted.payload_sha256 == (
        "df3e702634313743d4fd7835a7228a35d9cec5286f9cdb856f42fcb4dc5e73af"
    )
    assert hashlib.sha256(REPORT_PATH.read_bytes()).hexdigest() == (
        "4a8c4670dd4dd985b06e244792e176bcfd96ee6d0f494627287b188feb98059a"
    )


def test_centered_width_three_partition_has_the_exact_census() -> None:
    groups = b245._horizontal_groups(17)
    modes = b245._block_modes(17, 224)

    assert groups == (
        (-17,),
        (-16, -15, -14),
        (-13, -12, -11),
        (-10, -9, -8),
        (-7, -6, -5),
        (-4, -3, -2),
        (-1, 0, 1),
        (2, 3, 4),
        (5, 6, 7),
        (8, 9, 10),
        (11, 12, 13),
        (14, 15, 16),
        (17,),
    )
    assert tuple(len(block) for block in modes) == (
        449,
        1347,
        1347,
        1347,
        1347,
        1347,
        1338,
        1347,
        1347,
        1347,
        1347,
        1347,
        449,
    )
    assert sum(len(block) for block in modes) == 15_706
    assert {mode for block in modes for mode in block}.isdisjoint({(0, 0), *b233.LOW_MODES})


def test_every_direct_computational_dependency_is_sealed() -> None:
    dependencies = b245.build_b245_block_schur_continuation().payload.dependencies

    assert dependencies.b233_source_sha256 == (
        "558e1b69d5a25b4df6e1ed99d33c9a9ed313ef5d9d4d26ae54c64ea1d65eae1e"
    )
    assert dependencies.b234_source_sha256 == (
        "65becf1463a54ab27080e75ab26fedaf5f1dc4a0794ccd5d1adbfbec231c90b0"
    )
    assert dependencies.b235_source_sha256 == (
        "3630f8b00a4b3d1598cac7f2cd320dbfc8552ba730bf3ac6e49105d325e48f3c"
    )
    assert dependencies.b241_source_sha256 == (
        "486ea0332c981b2a280ef50818a2ac74001443913985a5b6201daa7c987868bb"
    )
    assert dependencies.b244_source_sha256 == (
        "ffb11bbd8d5abed655be7d3323e8238252c57b08e6f82ee120e192933392cc07"
    )


def test_small_dense_validation_matches_every_original_block() -> None:
    validation = b245.binary64_continuation().small_dense_validation

    assert validation.block_matrix_relative_frobenius_defect == 0.0
    assert validation.low_low_relative_frobenius_defect == 0.0
    assert validation.low_high_relative_frobenius_defect == 0.0
    assert validation.high_low_relative_frobenius_defect == 0.0
    assert validation.primal_relative_residual < 5e-13
    assert validation.adjoint_relative_residual < 5e-13


def test_shared_factors_solve_independent_nonsymmetric_adjoint_system() -> None:
    generator = np.random.default_rng(245)
    dimensions = (5, 7, 4, 6)
    diagonal = []
    upper = []
    lower = []
    for dimension in dimensions:
        raw = generator.normal(size=(dimension, dimension))
        raw = raw + 1j * generator.normal(size=raw.shape)
        skew = raw - raw.conjugate().T
        diagonal.append(np.asarray(20.0 * np.eye(dimension) + skew, dtype=np.complex128))
    for left_dimension, right_dimension in pairwise(dimensions):
        upper_raw = generator.normal(size=(left_dimension, right_dimension))
        lower_raw = generator.normal(size=(right_dimension, left_dimension))
        upper.append(
            np.asarray(
                0.01 * (upper_raw + 1j * generator.normal(size=upper_raw.shape)),
                dtype=np.complex128,
            )
        )
        lower.append(
            np.asarray(
                0.01 * (lower_raw + 1j * generator.normal(size=lower_raw.shape)),
                dtype=np.complex128,
            )
        )
    modes = tuple(
        tuple((block_index, row) for row in range(dimension))
        for block_index, dimension in enumerate(dimensions)
    )
    diagonal_blocks = tuple(diagonal)
    upper_blocks = tuple(upper)
    lower_blocks = tuple(lower)
    schur, unit_upper, unit_lower = b245._factor_blocks(
        diagonal_blocks,
        upper_blocks,
        lower_blocks,
    )
    right_real = generator.normal(size=(sum(dimensions), 3))
    right = np.asarray(
        right_real + 1j * generator.normal(size=right_real.shape),
        dtype=np.complex128,
    )
    primal = b245._refined_solve(
        diagonal_blocks,
        upper_blocks,
        lower_blocks,
        schur,
        unit_upper,
        unit_lower,
        right,
        modes,
        adjoint=False,
    )
    dual = b245._refined_solve(
        diagonal_blocks,
        upper_blocks,
        lower_blocks,
        schur,
        unit_upper,
        unit_lower,
        right,
        modes,
        adjoint=True,
    )

    assert (
        np.linalg.norm(
            b245._apply_blocks(diagonal_blocks, upper_blocks, lower_blocks, primal, modes) - right
        )
        / np.linalg.norm(right)
        < 2e-15
    )
    assert (
        np.linalg.norm(
            b245._apply_adjoint_blocks(
                diagonal_blocks,
                upper_blocks,
                lower_blocks,
                dual,
                modes,
            )
            - right
        )
        / np.linalg.norm(right)
        < 2e-15
    )


def test_reference_row_reproduces_b244_without_manufactured_skew_symmetry() -> None:
    row = b245.binary64_continuation().cutoffs[0]

    assert row.block_count == 13
    assert row.high_dimension == 15_706
    assert row.primal_relative_residual < 6e-15
    assert row.dual_relative_residual < 6e-15
    assert row.b244_margin_absolute_difference is not None
    assert row.b244_margin_absolute_difference < 3e-21
    assert row.corrected_margin == pytest.approx(1.890250530004722e-8, rel=2e-13)
    assert row.sampled_model_weighted_product_proxy == pytest.approx(0.7412742052956819)
    assert row.sampled_model_weighted_proxy_to_margin_ratio == pytest.approx(39_215_659.169466294)


def test_horizontal_continuation_removes_boundary_error_but_does_not_close_the_gate() -> None:
    rows = b245.binary64_continuation().cutoffs

    assert tuple(row.corrected_margin for row in rows) == pytest.approx(
        (
            1.8902505300049664e-8,
            4.9759564650334874e-8,
            7.524160412861132e-8,
            7.56563177597209e-8,
        )
    )
    assert rows[-1].corrected_margin > 4 * rows[0].corrected_margin
    assert rows[-1].primal_common_response_relative_change == pytest.approx(0.04836382350109095)
    assert rows[-1].dual_common_response_relative_change == pytest.approx(0.04855839771754627)
    assert rows[-1].corrected_schur_relative_change == pytest.approx(0.020414619310075224)
    assert rows[-1].near_null_low_vector_overlap == pytest.approx(0.999998856033252)
    assert rows[-1].sampled_model_weighted_product_proxy < (
        rows[0].sampled_model_weighted_product_proxy / 200
    )
    assert rows[-1].sampled_model_weighted_proxy_to_margin_ratio > 48_000
    assert rows[-1].primal_weighted_horizontal_exterior_operator_norm < (
        rows[-1].primal_weighted_vertical_exterior_operator_norm / 7
    )
    assert rows[-1].dual_weighted_horizontal_exterior_operator_norm < (
        rows[-1].dual_weighted_vertical_exterior_operator_norm / 7
    )


def test_report_rejects_numerical_and_truth_cotampering() -> None:
    report = b245.build_b245_block_schur_continuation()
    rows = report.payload.numerical.cutoffs
    changed_row = rows[-1].model_copy(update={"primal_common_response_relative_change": 0.04})
    changed_numerical = report.payload.numerical.model_copy(
        update={"cutoffs": (*rows[:-1], changed_row)}
    )
    changed_numerical_sha256 = hashlib.sha256(
        changed_numerical.model_dump_json().encode()
    ).hexdigest()
    changed_payload = b245.B245Payload.model_construct(
        dependencies=report.payload.dependencies,
        theorem=report.payload.theorem,
        configuration=report.payload.configuration,
        numerical=changed_numerical,
        numerical_sha256=changed_numerical_sha256,
        truth=report.payload.truth,
    )
    numerical_tampered = report.model_dump()
    numerical_tampered["payload"] = changed_payload.model_dump()
    numerical_tampered["payload_sha256"] = hashlib.sha256(
        changed_payload.model_dump_json().encode()
    ).hexdigest()
    with pytest.raises(ValidationError, match="numerical evidence identity drifted"):
        b245.B245BlockSchurContinuationReport.model_validate(
            numerical_tampered,
            strict=True,
        )

    truth = report.payload.truth.model_copy(update={"current_adjoint_kernel_decided": True})
    truth_payload = report.payload.model_copy(update={"truth": truth})
    truth_tampered = report.model_dump()
    truth_tampered["payload"] = truth_payload.model_dump()
    truth_tampered["payload_sha256"] = hashlib.sha256(
        truth_payload.model_dump_json().encode()
    ).hexdigest()
    with pytest.raises(ValidationError):
        b245.B245BlockSchurContinuationReport.model_validate(truth_tampered, strict=True)


def test_truth_boundary_stops_at_finite_sampled_model_reconnaissance() -> None:
    truth = b245.build_b245_block_schur_continuation().payload.truth

    assert truth.exact_block_tridiagonal_theorem_proved
    assert truth.exact_block_ldu_theorem_proved
    assert truth.shared_factor_adjoint_solve_proved
    assert truth.dense_reference_reproduced
    assert truth.retained_and_padded_sampled_residuals_measured
    assert truth.tested_fixed_nz_horizontal_ladder_completed
    assert truth.final_horizontal_exterior_subdominant
    assert not truth.finite_horizontal_near_kernel_route_falsified
    assert not truth.binary64_values_directed
    assert not truth.analytic_profile_residuals_directed
    assert not truth.sampled_model_proxy_used_as_analytic_bound
    assert not truth.infinite_cutoff_limit_proved
    assert not truth.current_adjoint_kernel_decided
    assert not truth.external_source_compatibility_decided
    assert not truth.stationary_root_constructed
    assert not truth.trajectory_controlled
    assert not truth.navier_stokes_regularity_proved
    assert not truth.clay_problem_solved
    assert not truth.literature_novelty_claimed
