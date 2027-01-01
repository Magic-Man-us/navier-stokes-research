from __future__ import annotations

import hashlib
from fractions import Fraction
from pathlib import Path

import pytest

from ns_persistence.certification import b233_periodic_adjoint_feshbach as b233
from ns_persistence.certification import b242_retained_grid_operator_enclosure as b242
from ns_persistence.certification import b253_frozen_streamwise_l2_inverse as b253


def test_persisted_report_reconstructs_exactly() -> None:
    persisted = b253.B253FrozenStreamwiseL2InverseReport.model_validate_json(
        b253.REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )
    rebuilt = b253.build_b253_frozen_streamwise_l2_inverse()

    assert persisted == rebuilt
    assert b253.REPORT_PATH.read_text(encoding="utf-8") == rebuilt.model_dump_json(indent=2) + "\n"
    assert persisted.payload_sha256 == b253.PAYLOAD_SHA256
    assert persisted.payload.gram.canonical_sha256 == b253.GRAM_SHA256
    assert persisted.payload.gram.gershgorin_upper_numerator == (
        3_337_115_671_175_788_968_084_597_416_382_833_293_977_504_987_664_659_900_319_297_756_528_935_744_579_448_494
    )
    assert float(
        persisted.payload.coupling.analytic_coupling_norm_upper.as_fraction()
    ) == pytest.approx(
        0.003453862083760804,
        rel=1e-15,
    )
    assert float(
        persisted.payload.inverse.frozen_streamwise_l2_inverse_norm_upper.as_fraction()
    ) == pytest.approx(4.00530899192453e20, rel=1e-15)
    assert persisted.payload.truth.frozen_streamwise_l2_inverse_norm_certified
    assert not persisted.payload.truth.h2_inverse_norm_certified
    assert not persisted.payload.truth.selected_external_source_frozen
    assert not persisted.payload.truth.stationary_root_constructed
    assert not persisted.payload.truth.clay_problem_solved


def test_binary_coefficients_reconstruct_at_the_frozen_common_exponent() -> None:
    profile = b242._binary_profile()
    denominator_exponents: list[int] = []
    for shift in (1, 2, 3):
        for coefficient in profile.coefficients[shift]:
            for component in (float(coefficient.real), float(coefficient.imag)):
                integer = b253._coefficient_integer(component)
                assert Fraction(integer, 1 << -b253.COEFFICIENT_EXPONENT) == Fraction.from_float(
                    component
                )
                if component:
                    denominator_exponents.append(component.as_integer_ratio()[1].bit_length() - 1)

    assert max(denominator_exponents) == -b253.COEFFICIENT_EXPONENT


def test_exact_gram_is_hermitian_and_has_frozen_digest() -> None:
    real, imaginary = b253.exact_binary_coupling_gram()
    blob = b253._canonical_gram_blob((real, imaginary))
    entry = 0
    for left in range(b253.LOW_DIMENSION):
        for right in range(left, b253.LOW_DIMENSION):
            if left == right:
                assert imaginary[entry] == 0
                assert real[entry] > 0
            entry += 1

    assert entry == b253.UPPER_TRIANGLE_ENTRIES
    assert hashlib.sha256(blob).hexdigest() == b253.GRAM_SHA256
    assert max(abs(value).bit_length() for values in (real, imaginary) for value in values) == 270


def test_action_sign_and_high_projection() -> None:
    assert b253._scaled_action_value((1, 2), 2) == (-4, 2)
    assert not b253._is_high_output((0, 0))
    assert all(not b253._is_high_output(mode) for mode in b233.LOW_MODES)
    assert b253._is_high_output((2, 0))


def test_positive_nyquist_crossing_wraps_to_negative_endpoint() -> None:
    assert b253._wrapped_vertical_shift(4095, -1) == -4096
    assert b253._wrapped_vertical_shift(-4096, 1) == 4095
    assert b253._wrapped_vertical_shift(4095, 0) == 4095


@pytest.mark.parametrize("value", (Fraction(2, 3), Fraction(1, 7), Fraction(19, 5)))
def test_dyadic_square_root_upper_is_minimal(value: Fraction) -> None:
    numerator = b253._ceil_sqrt_fraction(value, b253.ROOT_BRACKET_EXPONENT)
    upper = Fraction(numerator, 1 << b253.ROOT_BRACKET_EXPONENT)
    predecessor = Fraction(numerator - 1, 1 << b253.ROOT_BRACKET_EXPONENT)

    assert upper * upper >= value
    assert predecessor * predecessor < value


def test_exact_proof_path_has_no_opaque_linear_algebra() -> None:
    source = Path(b253.__file__).read_text(encoding="utf-8")

    assert "np.linalg" not in source
    assert "np.fft" not in source
    assert " @ " not in source


def test_report_rejects_dependency_gram_inverse_and_truth_cotampering() -> None:
    report = b253.B253FrozenStreamwiseL2InverseReport.model_validate_json(
        b253.REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )

    dependency_tampered = report.model_dump()
    dependency_tampered["payload"]["dependencies"]["b242_report_sha256"] = "0" * 64
    with pytest.raises(ValueError, match="dependency ledger drifted"):
        b253.B253FrozenStreamwiseL2InverseReport.model_validate(
            dependency_tampered,
            strict=True,
        )

    gram_tampered = report.model_dump()
    gram_tampered["payload"]["gram"]["canonical_sha256"] = "0" * 64
    with pytest.raises(ValueError, match="Gram identity drifted"):
        b253.B253FrozenStreamwiseL2InverseReport.model_validate(gram_tampered, strict=True)

    inverse_tampered = report.model_dump()
    inverse_tampered["payload"]["inverse"]["frozen_streamwise_l2_inverse_norm_upper"] = {
        "numerator": 1,
        "denominator": 1,
    }
    with pytest.raises(ValueError, match="L2 inverse bound does not reconstruct"):
        b253.B253FrozenStreamwiseL2InverseReport.model_validate(inverse_tampered, strict=True)

    truth_tampered = report.model_dump()
    truth_tampered["payload"]["truth"]["clay_problem_solved"] = True
    with pytest.raises(ValueError):
        b253.B253FrozenStreamwiseL2InverseReport.model_validate(truth_tampered, strict=True)
