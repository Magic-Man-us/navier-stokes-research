from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path

import pytest
import test_finite_support_clean_edge_obstruction as exact
from pydantic import ValidationError

from ns_persistence.experiments.dynamic_frame_observability import (
    DynamicFrameConfig,
    run_dynamic_frame_case,
)
from ns_persistence.lattice import integer_lattice_rank

type ExactField = exact.ExactField
type ExactScalar = exact.Gaussian

PROOF_PATH = (
    Path(__file__).resolve().parents[1]
    / "proofs"
    / "dynamic-frame-finite-observability-obstruction.md"
)
ZERO = Fraction(0)
REAL_ONE: ExactScalar = (Fraction(1), ZERO)
EXPECTED_DETERMINANT_DIGEST = "ebef2812cd39e542a4d3ccd126256d5660424134846f2fb5b836e73669a9221b"


def _real(value: ExactScalar) -> Fraction:
    assert value[1] == 0
    return value[0]


def _exact_scale(field: ExactField, value: Fraction) -> ExactField:
    scalar = (value, ZERO)
    return {mode: exact._vector_scale(coefficient, scalar) for mode, coefficient in field.items()}


def _exact_add(*fields: ExactField) -> ExactField:
    result: ExactField = {}
    for field in fields:
        result = exact._field_add(result, field)
    return {
        mode: coefficient
        for mode, coefficient in result.items()
        if coefficient != exact.ZERO_VECTOR
    }


def _exact_laplacian(field: ExactField) -> ExactField:
    return {
        mode: exact._vector_scale(
            coefficient,
            (Fraction(exact._mode_squared(mode)), ZERO),
        )
        for mode, coefficient in field.items()
    }


def _exact_inner(left: ExactField, right: ExactField) -> Fraction:
    return _real(exact._enstrophy_inner(left, right))


def _exact_translation(field: ExactField, axis: int) -> ExactField:
    return {
        mode: exact._vector_scale(
            coefficient,
            (ZERO, Fraction(mode[axis])),
        )
        for mode, coefficient in field.items()
    }


def _exact_horizontal(shape: ExactField, field: ExactField) -> ExactField:
    orthogonal: list[ExactField] = []
    gauges = (shape, *(_exact_translation(shape, axis) for axis in range(3)))
    for gauge in gauges:
        candidate = gauge
        for previous in orthogonal:
            candidate = _exact_add(
                candidate,
                _exact_scale(
                    previous,
                    -_exact_inner(previous, candidate) / _exact_inner(previous, previous),
                ),
            )
        if _exact_inner(candidate, candidate) != 0:
            orthogonal.append(candidate)

    result = field
    for gauge in orthogonal:
        result = _exact_add(
            result,
            _exact_scale(
                gauge,
                -_exact_inner(gauge, result) / _exact_inner(gauge, gauge),
            ),
        )
    return result


def _exact_invariants(
    field: ExactField,
) -> tuple[Fraction, Fraction, Fraction, ExactField, ExactField]:
    nonlinear = exact._nonlinear(field)
    lambda_field = _exact_laplacian(field)
    enstrophy = _exact_inner(field, field) / 2
    stretching = _real(exact._stretching(field))
    dissipation = _exact_inner(field, lambda_field)
    return enstrophy, stretching, dissipation, nonlinear, lambda_field


def _exact_log_theta_derivative(
    field: ExactField,
    direction: ExactField,
) -> Fraction:
    enstrophy, stretching, dissipation, _, lambda_field = _exact_invariants(field)
    return (
        4 * _real(exact._stretching_derivative(field, direction)) / stretching
        - 3 * _exact_inner(field, direction) / enstrophy
        - 6 * _exact_inner(direction, lambda_field) / dissipation
    )


def _is_representative(mode: exact.Mode) -> bool:
    return mode != exact.ZERO_MODE and exact._is_representative(mode)


def _complete_residual_directions(field: ExactField) -> tuple[ExactField, ...]:
    support = set(field)
    complete_modes = tuple(
        sorted(
            mode
            for mode in support
            | {exact._add_modes(left, right) for left in support for right in support}
            if _is_representative(mode)
        )
    )
    return tuple(
        exact._direction_field(mode, basis, phase)
        for mode in complete_modes
        for basis in exact._integer_transverse_basis(mode)
        for phase in (exact.ONE_GAUSSIAN, exact.IMAGINARY_UNIT)
    )


def _exact_residual(field: ExactField) -> ExactField:
    result: ExactField = {}
    for direction in _complete_residual_directions(field):
        derivative = _exact_log_theta_derivative(field, direction)
        result = _exact_add(
            result,
            _exact_scale(
                direction,
                derivative / _exact_inner(direction, direction),
            ),
        )
    return result


def _exact_frame(shape: ExactField, count: int) -> tuple[ExactField, ...]:
    enstrophy, stretching, dissipation, nonlinear, lambda_shape = _exact_invariants(shape)
    amplitude = 4 * dissipation / (3 * stretching)
    radial_rate = dissipation / (6 * enstrophy)
    first = _exact_horizontal(
        shape,
        _exact_add(
            _exact_scale(nonlinear, amplitude),
            _exact_scale(lambda_shape, Fraction(-1)),
            _exact_scale(shape, -radial_rate),
        ),
    )
    result = [first]
    for _ in range(1, count):
        direction = result[-1]
        nonlinear_direction = exact._linearized_nonlinear(shape, direction)
        enstrophy_derivative = _exact_inner(shape, direction)
        stretching_derivative = _real(exact._stretching_derivative(shape, direction))
        dissipation_derivative = 2 * _exact_inner(direction, lambda_shape)
        amplitude_derivative = (
            Fraction(4, 3)
            * (dissipation_derivative * stretching - dissipation * stretching_derivative)
            / stretching**2
        )
        radial_rate_derivative = (
            dissipation_derivative * enstrophy - dissipation * enstrophy_derivative
        ) / (6 * enstrophy**2)
        derivative = _exact_add(
            _exact_scale(nonlinear, amplitude_derivative),
            _exact_scale(nonlinear_direction, amplitude),
            _exact_scale(_exact_laplacian(direction), Fraction(-1)),
            _exact_scale(shape, -radial_rate_derivative),
            _exact_scale(direction, -radial_rate),
        )
        result.append(_exact_horizontal(shape, derivative))
    return tuple(result)


def _fraction_determinant(matrix: list[list[Fraction]]) -> Fraction:
    rows = [row[:] for row in matrix]
    determinant = Fraction(1)
    for column in range(len(rows)):
        pivot = next(row for row in range(column, len(rows)) if rows[row][column] != 0)
        if pivot != column:
            rows[pivot], rows[column] = rows[column], rows[pivot]
            determinant *= -1
        pivot_value = rows[column][column]
        determinant *= pivot_value
        rows[column] = [entry / pivot_value for entry in rows[column]]
        for row in range(column + 1, len(rows)):
            factor = rows[row][column]
            rows[row] = [
                left - factor * right for left, right in zip(rows[row], rows[column], strict=True)
            ]
    return determinant


def _gram_determinant(fields: tuple[ExactField, ...]) -> Fraction:
    return _fraction_determinant(
        [[_exact_inner(left, right) for right in fields] for left in fields]
    )


def _dilate(field: ExactField, dilation: int) -> ExactField:
    return {
        (
            dilation * mode[0],
            dilation * mode[1],
            dilation * mode[2],
        ): exact._vector_scale(coefficient, (Fraction(1, dilation), ZERO))
        for mode, coefficient in field.items()
    }


def _determinant_digest(determinants: tuple[Fraction, ...]) -> str:
    payload = tuple(
        (determinant.numerator, determinant.denominator) for determinant in determinants
    )
    return hashlib.sha256(json.dumps(payload, separators=(",", ":")).encode()).hexdigest()


def test_config_rejects_any_incomplete_residual_or_frame_support() -> None:
    with pytest.raises(
        ValidationError,
        match="3 \\* certified bandwidth < grid size",
    ):
        DynamicFrameConfig(
            seed=5,
            active_bandwidth=1,
            direction_count=6,
            grid_size=20,
        )

    with pytest.raises(
        ValidationError,
        match="3 \\* certified bandwidth < grid size",
    ):
        DynamicFrameConfig(
            seed=7,
            active_bandwidth=2,
            direction_count=2,
            grid_size=18,
        )


def test_seed_five_six_direction_defect_is_resolution_stable() -> None:
    evidence = tuple(
        run_dynamic_frame_case(
            DynamicFrameConfig(
                seed=5,
                active_bandwidth=1,
                direction_count=6,
                grid_size=grid_size,
            )
        )
        for grid_size in (26, 38)
    )
    first, second = evidence

    for result in evidence:
        assert result.evidence_tier == "E1"
        assert result.scope_label == "finite_fourier_finite_frame_no_global_claim"
        assert result.support_rank == 3
        assert len(result.active_support) == 13
        assert len(result.residual_support) == 62
        assert result.certified_bandwidth == 7
        assert result.frame_bandwidths == (2, 3, 4, 5, 6, 7)
        assert result.enstrophy == pytest.approx(0.5, abs=2.0e-15)
        assert max(abs(defect) for defect in result.ward_defects) < 2.0e-11
        assert result.maximum_support_leakage < 2.0e-12
        assert tuple(prefix.numerical_rank for prefix in result.prefixes) == (1, 2, 3, 4, 5, 6)
        assert tuple(prefix.orthogonal_fraction for prefix in result.prefixes) == pytest.approx(
            (
                0.7176869695247413,
                0.7176263428288434,
                0.7136678434818011,
                0.7135471394174789,
                0.7125372945643998,
                0.7125003653910308,
            ),
            abs=2.0e-11,
        )
        assert result.prefixes[-1].orthogonal_fraction > 0.71

    assert first.full_dual_enstrophy_residual == pytest.approx(
        second.full_dual_enstrophy_residual,
        rel=2.0e-13,
    )
    assert first.prefixes[-1].singular_values == pytest.approx(
        second.prefixes[-1].singular_values,
        rel=2.0e-12,
        abs=2.0e-13,
    )
    assert first.prefixes[-1].residual_actions == pytest.approx(
        second.prefixes[-1].residual_actions,
        rel=2.0e-12,
        abs=2.0e-12,
    )


def test_bandwidth_two_defect_is_resolution_stable() -> None:
    evidence = tuple(
        run_dynamic_frame_case(
            DynamicFrameConfig(
                seed=7,
                active_bandwidth=2,
                direction_count=2,
                grid_size=grid_size,
            )
        )
        for grid_size in (26, 38)
    )
    first, second = evidence

    for result in evidence:
        assert result.support_rank == 3
        assert len(result.active_support) == 62
        assert len(result.residual_support) == 364
        assert result.certified_bandwidth == 6
        assert result.frame_bandwidths == (4, 6)
        assert result.prefixes[-1].numerical_rank == 2
        assert result.prefixes[-1].orthogonal_fraction == pytest.approx(
            0.7175662323648624,
            abs=2.0e-11,
        )
        assert result.maximum_support_leakage < 2.0e-12

    assert first.full_dual_enstrophy_residual == pytest.approx(
        second.full_dual_enstrophy_residual,
        rel=2.0e-12,
    )
    assert first.prefixes[-1].orthogonal_residual_norm == pytest.approx(
        second.prefixes[-1].orthogonal_residual_norm,
        rel=2.0e-12,
    )


def test_exact_rank_three_witness_escapes_six_krylov_directions_and_all_dilations() -> None:
    shape = exact._witness_field()
    positive_support = tuple(mode for mode in shape if _is_representative(mode))
    assert integer_lattice_rank(positive_support) == 3
    assert _exact_invariants(shape)[:3] == (
        Fraction(84),
        Fraction(2),
        Fraction(652),
    )

    residual_directions = _complete_residual_directions(shape)
    residual = _exact_residual(shape)
    directions = _exact_frame(shape, 6)
    assert len(residual_directions) == 68
    assert len(residual_directions) // 4 == 17
    assert len(residual) == 26
    assert tuple(len(direction) for direction in directions) == (24, 60, 138, 274, 474, 754)
    assert all(
        _exact_inner(residual, direction) == _exact_log_theta_derivative(shape, direction)
        for direction in residual_directions
    )
    assert (
        _exact_inner(residual, shape),
        *(_exact_inner(residual, _exact_translation(shape, axis)) for axis in range(3)),
    ) == (ZERO, ZERO, ZERO, ZERO)

    determinants = tuple(
        _gram_determinant((*directions[:count], residual)) for count in range(1, 7)
    )
    assert all(determinant > 0 for determinant in determinants)
    assert determinants[0] == Fraction(190_088_258_695_624, 525)
    assert _determinant_digest(determinants) == EXPECTED_DETERMINANT_DIGEST

    dilation = 3
    dilated_shape = _dilate(shape, dilation)
    dilated_residual = _exact_residual(dilated_shape)
    dilated_directions = _exact_frame(dilated_shape, 6)
    assert _exact_invariants(dilated_shape)[:3] == (
        Fraction(84),
        Fraction(2),
        Fraction(652 * dilation**2),
    )
    assert dilated_residual == _dilate(residual, dilation)
    for index, (direction, dilated_direction) in enumerate(
        zip(directions, dilated_directions, strict=True)
    ):
        scale = dilation ** (2 * (index + 1))
        assert dilated_direction == _exact_scale(_dilate(direction, dilation), scale)
        assert _exact_inner(dilated_residual, dilated_direction) == (
            scale * _exact_inner(residual, direction)
        )


def test_proof_records_exact_scope_scaling_and_numerical_evidence() -> None:
    proof = PROOF_PATH.read_text()
    for required in (
        "H_0=P X",
        "H_{j+1}=P DX_v[H_j]",
        "(e,S,D)=(84,2,652)",
        "seventeen positive representatives",
        "68 real transverse coordinate directions",
        "normalized torus measure",
        "coefficient-sum Parseval",
        "det Gamma_m` is multiplied by `V^(m-1)",
        "0.712500365391",
        "0.717566232365",
        EXPECTED_DETERMINANT_DIGEST,
        "does not prove an infinite-frame",
        "observability estimate",
        "does not solve the Clay",
        "Millennium problem",
    ):
        assert required in proof
