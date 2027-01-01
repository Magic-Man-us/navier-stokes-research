from __future__ import annotations

import hashlib
from fractions import Fraction
from pathlib import Path

import pytest

from ns_persistence.certification import b233_periodic_adjoint_feshbach as b233
from ns_persistence.certification import b253_frozen_streamwise_l2_inverse as b253
from ns_persistence.certification import b254_frozen_streamwise_h2_inverse as b254


def test_persisted_report_reconstructs_exactly() -> None:
    persisted = b254.B254FrozenStreamwiseH2InverseReport.model_validate_json(
        b254.REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )
    rebuilt = b254.build_b254_frozen_streamwise_h2_inverse()

    assert persisted == rebuilt
    assert b254.REPORT_PATH.read_text(encoding="utf-8") == (
        rebuilt.model_dump_json(indent=2) + "\n"
    )
    assert persisted.payload_sha256 == b254.PAYLOAD_SHA256
    assert persisted.payload.weighted_gram.canonical_sha256 == b254.WEIGHTED_GRAM_SHA256
    assert persisted.payload.weighted_gram.distinct_doubled_gaps == 20_470
    assert float(
        persisted.payload.analytic_coupling.weighted_analytic_coupling_norm_upper.as_fraction()
    ) == pytest.approx(0.00015430355861949097, rel=1e-15)
    assert float(
        persisted.payload.coefficients.vector_field_fourier_upper.as_fraction()
    ) == pytest.approx(0.0395414020622155, rel=1e-15)
    assert float(
        persisted.payload.inverse.frozen_streamwise_h2_inverse_norm_upper.as_fraction()
    ) == pytest.approx(9.483868568882066e24, rel=1e-15)
    assert persisted.payload.truth.frozen_streamwise_l2_to_h2_inverse_certified
    assert not persisted.payload.truth.selected_external_source_frozen
    assert not persisted.payload.truth.stationary_root_constructed
    assert not persisted.payload.truth.clay_problem_solved


def test_weighted_row_census_reconstructs_b253_unweighted_gram() -> None:
    unweighted, by_gap = b254.exact_coupling_accumulators()

    assert unweighted == b253.exact_binary_coupling_gram()
    assert len(by_gap) == 20_470
    assert min(by_gap) == 3
    assert all(gap % 2 == 1 for gap in by_gap)


def test_exact_weighted_gram_is_hermitian_and_frozen() -> None:
    gram = b254.exact_weighted_binary_coupling_gram()
    entry = 0
    for left in range(b254.LOW_DIMENSION):
        for right in range(left, b254.LOW_DIMENSION):
            if left == right:
                assert gram[1][entry] == 0
                assert gram[0][entry] > 0
            entry += 1

    assert entry == b254.UPPER_TRIANGLE_ENTRIES
    assert hashlib.sha256(b254._canonical_weighted_gram_blob(gram)).hexdigest() == (
        b254.WEIGHTED_GRAM_SHA256
    )


def test_weighted_geometry_uses_wrap_projection_and_output_gap() -> None:
    profiles = b253._integer_profiles()

    assert b253._scaled_action_value((1, 2), 2) == (-4, 2)
    assert b253._wrapped_vertical_shift(4095, -1) == -4096
    assert b253._wrapped_vertical_shift(-4096, 1) == 4095
    assert not b253._is_high_output((0, 0))
    assert all(not b253._is_high_output(mode) for mode in b233.LOW_MODES)
    assert b253._is_high_output((2, 0))
    assert b254._row_action_values(2, 0, profiles) != ((0, 0),) * b254.LOW_DIMENSION
    assert 2 * 2**2 + 2 * 0**2 - 5 == 3


@pytest.mark.parametrize(
    "value",
    (Fraction(2, 3), Fraction(8, 3), Fraction(19, 5)),
)
def test_dyadic_square_root_upper_is_minimal(value: Fraction) -> None:
    numerator = b254._ceil_sqrt_fraction(value, b254.ROOT_BRACKET_EXPONENT)
    upper = Fraction(numerator, 1 << b254.ROOT_BRACKET_EXPONENT)
    predecessor = Fraction(numerator - 1, 1 << b254.ROOT_BRACKET_EXPONENT)

    assert upper * upper >= value
    assert predecessor * predecessor < value


def test_vector_field_bound_is_exact_square_root_free_and_below_gate() -> None:
    report = b254.B254FrozenStreamwiseH2InverseReport.model_validate_json(
        b254.REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )
    coefficients = report.payload.coefficients
    vector_bound = coefficients.vector_field_fourier_upper.as_fraction()
    digest = hashlib.sha256(
        f"{vector_bound.numerator}/{vector_bound.denominator}".encode()
    ).hexdigest()

    assert coefficients.binary_head_l1_upper.as_fraction() == (
        b254.exact_binary_profile_l1_head()
    )
    assert digest == "69e9e0771d6e5cb55488a86558ef896add80a94e006abf68ee644fa7dcba319d"
    assert coefficients.analytic_bridge_upper.as_fraction() < b254.PROFILE_BRIDGE_CAP
    assert vector_bound < b254.VECTOR_FIELD_INTERMEDIATE_CAP < b254.VECTOR_FIELD_CAP
    assert coefficients.no_floating_modulus_premise


def test_forward_h2_constants_and_caps_reconstruct() -> None:
    report = b254.B254FrozenStreamwiseH2InverseReport.model_validate_json(
        b254.REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )
    inverse = report.payload.inverse
    rho = inverse.square_root_two_thirds_upper.as_fraction()
    sigma = inverse.square_root_eight_thirds_upper.as_fraction()

    assert inverse.forward_block_equations == (
        "y=(Bstar)^-1(sQ-Kx)_and_Fstar*x=sP+Kstar*(Bstar)^-1*sQ"
    )
    assert rho * rho >= Fraction(2, 3)
    assert sigma * sigma >= Fraction(8, 3)
    assert b254.GRADIENT_GAP_PRODUCT == Fraction(4, 3)
    assert b254.LOW_H2_MULTIPLIER == 3
    assert b254.HIGH_H2_SHIFT == Fraction(7, 2)
    assert inverse.frozen_streamwise_h2_inverse_norm_upper.as_fraction() < (
        b254.H2_INVERSE_CAP
    )


def test_report_rejects_dependency_gram_coefficient_inverse_and_truth_tampering() -> None:
    report = b254.B254FrozenStreamwiseH2InverseReport.model_validate_json(
        b254.REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )

    dependency_tampered = report.model_dump()
    dependency_tampered["payload"]["dependencies"]["proof_sha256"] = "0" * 64
    with pytest.raises(ValueError, match="dependency ledger drifted"):
        b254.B254FrozenStreamwiseH2InverseReport.model_validate(
            dependency_tampered,
            strict=True,
        )

    gram_tampered = report.model_dump()
    gram_tampered["payload"]["weighted_gram"]["canonical_sha256"] = "0" * 64
    with pytest.raises(ValueError, match="weighted Gram identity drifted"):
        b254.B254FrozenStreamwiseH2InverseReport.model_validate(gram_tampered, strict=True)

    coefficient_tampered = report.model_dump()
    coefficient_tampered["payload"]["coefficients"]["sample_zero_moment_upper"] = {
        "numerator": 0,
        "denominator": 1,
    }
    with pytest.raises(ValueError, match="coefficient bridge does not reconstruct"):
        b254.B254FrozenStreamwiseH2InverseReport.model_validate(
            coefficient_tampered,
            strict=True,
        )

    inverse_tampered = report.model_dump()
    inverse_tampered["payload"]["inverse"]["high_source_h2_upper"] = {
        "numerator": 1,
        "denominator": 1,
    }
    with pytest.raises(ValueError, match="high-source H2 constant drifted"):
        b254.B254FrozenStreamwiseH2InverseReport.model_validate(
            inverse_tampered,
            strict=True,
        )

    truth_tampered = report.model_dump()
    truth_tampered["payload"]["truth"]["clay_problem_solved"] = True
    with pytest.raises(ValueError):
        b254.B254FrozenStreamwiseH2InverseReport.model_validate(truth_tampered, strict=True)


@pytest.mark.parametrize(
    ("field", "message"),
    (
        ("high_to_low_response_upper", "high-to-low response bound drifted"),
        ("low_source_h2_upper", "low-source H2 constant drifted"),
        ("p_input_h2_upper", "P-input H2 constant drifted"),
        ("q_input_h2_upper", "Q-input H2 constant drifted"),
        ("frozen_streamwise_h2_inverse_norm_upper", "H2 inverse bound does not reconstruct"),
    ),
)
def test_inverse_formula_mutations_fail_closed(field: str, message: str) -> None:
    report = b254.B254FrozenStreamwiseH2InverseReport.model_validate_json(
        b254.REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )
    tampered = report.model_dump()
    tampered["payload"]["inverse"][field] = {"numerator": 1, "denominator": 1}

    with pytest.raises(ValueError, match=message):
        b254.B254FrozenStreamwiseH2InverseReport.model_validate(tampered, strict=True)


def test_exact_proof_path_has_no_opaque_linear_algebra_or_float_modulus() -> None:
    source = Path(b254.__file__).read_text(encoding="utf-8")

    assert "np.linalg" not in source
    assert "np.fft" not in source
    assert "np.abs" not in source
    assert " @ " not in source
    assert ".real) + abs(" not in source
