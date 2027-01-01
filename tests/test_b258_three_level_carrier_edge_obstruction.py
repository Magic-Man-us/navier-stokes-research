from __future__ import annotations

import hashlib
from fractions import Fraction
from pathlib import Path

import pytest

from ns_persistence.certification import b258_three_level_carrier_edge_obstruction as b258


def _direct_projected_norm_squared(
    input_level: int,
    base_shift: int,
) -> Fraction:
    output_level = input_level + base_shift
    base_coefficient = Fraction(1, 2) if abs(base_shift) == 2 else Fraction(-1, 2)
    perpendicular_dot = -(output_level * (input_level - base_shift) + 1) * base_coefficient
    return perpendicular_dot**2 / (1 + output_level**2)


def test_persisted_report_reconstructs_exactly() -> None:
    persisted = b258.B258ThreeLevelCarrierEdgeObstructionReport.model_validate_json(
        b258.REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )
    rebuilt = b258.build_b258_three_level_carrier_edge_obstruction()

    assert persisted == rebuilt
    assert b258.REPORT_PATH.read_text(encoding="utf-8") == (
        rebuilt.model_dump_json(indent=2) + "\n"
    )
    assert persisted.payload_sha256 == b258.PAYLOAD_SHA256


def test_support_shape_and_flux_product_are_scoped_exactly() -> None:
    payload = b258.build_b258_three_level_carrier_edge_obstruction().payload
    support = payload.support_shape

    assert support.all_three_positive_streamfunction_coefficients_nonzero
    assert support.common_positive_horizontal_wavevector == "(xi,eta)=(1,0)"
    assert support.required_positive_flux_frequencies == (1, 2)
    assert support.no_other_nonzero_vertical_flux_frequencies
    assert support.admissible_adjacent_gaps == (1, 1)
    assert support.rejected_gap_patterns == ((1, 2), (2, 1))
    assert b258.flux_product_over_beta(0) == (Fraction(), Fraction(-3, 16))
    assert b258.flux_product_over_beta(-2) == (Fraction(), Fraction(3, 16))
    with pytest.raises(ValueError, match="M=-1"):
        b258.flux_product_over_beta(-1)


def test_edge_factors_match_direct_leray_projection() -> None:
    for carrier in range(-40, 41):
        lower, upper = b258.edge_squared_factors(carrier)

        assert lower == _direct_projected_norm_squared(carrier, -2)
        assert upper == _direct_projected_norm_squared(carrier + 2, 2)
        assert lower > 0
        assert upper > 0

    assert b258.edge_squared_factors(-2) == (Fraction(1, 68), Fraction(9, 20))
    assert b258.edge_squared_factors(0) == (Fraction(9, 20), Fraction(1, 68))


def test_integer_minimum_factorization_and_monotonicity_gates_are_exact() -> None:
    payload = b258.build_b258_three_level_carrier_edge_obstruction().payload
    minimum = payload.integer_minimum

    assert minimum.minimum_ratio.as_fraction() == Fraction(9, 85)
    assert minimum.uniform_constant_fourth_power.as_fraction() == Fraction(
        81,
        4096 * 85,
    )
    assert minimum.equality_carriers == (-2, 0)
    assert tuple(gate.square for gate in minimum.proof_gates) == (1, 4, 9)
    assert b258.cubic_factor(4) == 3_456
    assert b258.cubic_factor(9) == 1_421
    assert b258.cubic_first_derivative(9) == 2_523
    assert b258.cubic_second_derivative(9) == 2_022

    for offset in range(1, 2_001):
        square = offset**2
        assert b258.cleared_integer_difference(square) == ((square - 1) * b258.cubic_factor(square))
        assert b258.integer_carrier_ratio(square) >= Fraction(9, 85)


def test_canonical_scale_comparison_is_strict_and_rational() -> None:
    comparison = b258.build_b258_three_level_carrier_edge_obstruction().payload.canonical_comparison

    assert comparison.beta.as_fraction() == Fraction(1, 10**8)
    assert comparison.square_root_beta.as_fraction() == Fraction(1, 10_000)
    assert comparison.fourth_power_of_candidate.as_fraction() == Fraction(31, 10) ** 4
    assert comparison.fourth_power_excess_over_85.as_fraction() > 0
    assert comparison.strict_edge_rational_floor.as_fraction() == Fraction(3, 248_000)
    assert comparison.target_source_coefficient.as_fraction() == Fraction(
        3,
        400_000_000,
    )
    assert comparison.floor_to_target_ratio.as_fraction() == Fraction(50_000, 31)
    assert comparison.ratio_minus_1600.as_fraction() == Fraction(400, 31)


def test_truth_boundary_preserves_the_unresolved_routes() -> None:
    truth = b258.build_b258_three_level_carrier_edge_obstruction().payload.truth

    assert truth.endpoint_relaxation_integer_carrier_bound_proved
    assert truth.vertical_carrier_escape_for_scoped_ansatz_excluded
    assert not truth.full_factorizer_sharpness_claimed
    assert not truth.operator_ratio_bound_proved
    assert not truth.coercivity_claimed
    assert not truth.growing_multi_mode_tails_excluded
    assert not truth.horizontal_carrier_escape_excluded
    assert not truth.xi_two_shell_resonances_excluded
    assert not truth.stationary_root_constructed
    assert not truth.navier_stokes_regularity_proved
    assert not truth.clay_problem_solved


def test_dependency_support_and_truth_tampering_fail_closed() -> None:
    report = b258.build_b258_three_level_carrier_edge_obstruction()

    dependency_tampered = report.model_dump()
    dependency_tampered["payload"]["dependencies"]["b209_proof_sha256"] = "0" * 64
    with pytest.raises(ValueError, match="dependency ledger drifted"):
        b258.B258ThreeLevelCarrierEdgeObstructionReport.model_validate(
            dependency_tampered,
            strict=True,
        )

    support_tampered = report.model_dump()
    support_tampered["payload"]["support_shape"][
        "all_three_positive_streamfunction_coefficients_nonzero"
    ] = False
    with pytest.raises(ValueError):
        b258.B258ThreeLevelCarrierEdgeObstructionReport.model_validate(
            support_tampered,
            strict=True,
        )

    truth_tampered = report.model_dump()
    truth_tampered["payload"]["truth"]["operator_ratio_bound_proved"] = True
    with pytest.raises(ValueError):
        b258.B258ThreeLevelCarrierEdgeObstructionReport.model_validate(
            truth_tampered,
            strict=True,
        )


def test_certificate_uses_only_exact_arithmetic_and_frozen_dependencies() -> None:
    source = Path(b258.__file__).read_text(encoding="utf-8")

    assert "numpy" not in source
    assert "float(" not in source
    assert "complex(" not in source
    assert "BOOTSTRAP" not in source
    assert hashlib.sha256(b258.PLAN_PATH.read_bytes()).hexdigest() == b258.PLAN_SHA256
    assert hashlib.sha256(b258.PROOF_PATH.read_bytes()).hexdigest() == b258.PROOF_SHA256
