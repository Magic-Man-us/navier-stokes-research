from __future__ import annotations

import hashlib
from fractions import Fraction
from pathlib import Path

import numpy as np
import pytest
from pydantic import ValidationError

from ns_persistence.certification import b242_retained_grid_operator_enclosure as b242
from ns_persistence.certification import b251_fixed_response_completion as b251


def test_persisted_report_reconstructs_exactly() -> None:
    built = b251.build_b251_fixed_response_completion()
    persisted = b251.B251FixedResponseCompletionReport.model_validate_json(
        b251.REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )

    assert persisted == built
    assert b251.REPORT_PATH.read_text(encoding="utf-8") == built.model_dump_json(indent=2) + "\n"
    assert persisted.verdict == "FIXED_RESPONSE_COMPLETION_AND_EXACT_SOURCE_CERTIFIED"
    assert persisted.payload_sha256 == (
        "1c3aecd5b47a03a5f490e04541bde862040ba0304bb6712841b4e7546ce9bbac"
    )


def test_completion_identity_holds_in_exact_rational_arithmetic() -> None:
    normal = np.asarray(
        [[Fraction(2), Fraction()], [Fraction(), Fraction(3)]],
        dtype=object,
    )
    normal_inverse = np.asarray(
        [[Fraction(1, 2), Fraction()], [Fraction(), Fraction(1, 3)]],
        dtype=object,
    )
    source = np.asarray(
        [[Fraction(1), Fraction(2)], [Fraction(3), Fraction(-1)]],
        dtype=object,
    )
    response = np.asarray(
        [[Fraction(2), Fraction(-1)], [Fraction(1), Fraction(4)]],
        dtype=object,
    )

    difference = (
        source.T @ normal_inverse @ source
        - source.T @ response
        - response.T @ source
        + response.T @ normal @ response
    )
    residual = source - normal @ response
    square = residual.T @ normal_inverse @ residual

    assert np.array_equal(difference, square)
    assert difference[0, 0] >= 0
    assert difference[1, 1] >= 0
    assert difference[0, 0] * difference[1, 1] - difference[0, 1] ** 2 >= 0


def test_source_multiplier_sign_and_adjoint_orientations() -> None:
    multiplier = Fraction(1, 3)
    profile = Fraction(1), Fraction(2)
    source = -multiplier * profile[1], multiplier * profile[0]
    trial_adjoint = Fraction(2), Fraction(-3)
    cross = (
        trial_adjoint[0] * source[0] - trial_adjoint[1] * source[1],
        trial_adjoint[0] * source[1] + trial_adjoint[1] * source[0],
    )
    response = Fraction(1), Fraction(1)
    completion = (
        cross[0] * response[0] + cross[1] * response[1],
        cross[0] * response[1] - cross[1] * response[0],
    )

    assert source == (Fraction(-2, 3), Fraction(1, 3))
    assert cross == (Fraction(-1, 3), Fraction(8, 3))
    assert completion == (Fraction(7, 3), Fraction(-9, 3))


@pytest.mark.parametrize("planar_shift", (-3, -2, -1, 1, 2, 3))
def test_denominator_six_clears_every_planar_shift(planar_shift: int) -> None:
    low_y = -1
    low_z = 2
    vertical_shift = 5
    numerator = b251.SOURCE_DENOMINATOR * (low_z * planar_shift - low_y * vertical_shift)

    assert numerator % planar_shift == 0
    assert Fraction(numerator // planar_shift, b251.SOURCE_DENOMINATOR) == (
        Fraction(low_z) - Fraction(low_y * vertical_shift, planar_shift)
    )


def test_exact_linear_completion_uses_c_star_x() -> None:
    real = np.zeros((b251.RESPONSE_ROWS, b251.RESPONSE_COLUMNS), dtype=object)
    imaginary = np.zeros_like(real)
    exponents = np.zeros(b251.RESPONSE_ROWS, dtype=np.int64)
    response = np.zeros((b251.RESPONSE_ROWS, b251.RESPONSE_COLUMNS), dtype=np.complex128)
    dyadic_scale = 1 << -b251.PROFILE_EXPONENT
    real[0, 0] = -2 * dyadic_scale
    imaginary[0, 0] = 16 * dyadic_scale
    response[0, 0] = 1.0 + 1.0j

    completion = b251._linear_completion(real, imaginary, exponents, response)

    assert completion[0][0] == (Fraction(7, 3), Fraction(-9, 3))
    assert all(
        value == (Fraction(), Fraction())
        for row_index, row in enumerate(completion)
        for column_index, value in enumerate(row)
        if (row_index, column_index) != (0, 0)
    )


def test_exact_source_inventory_and_hashes_reconstruct() -> None:
    real, imaginary, exponents = b251.exact_source_cross()
    incidences, nonzero_incidences, unique_rows = b251._source_row_inventory()

    assert real.shape == (153, 8)
    assert imaginary.shape == (153, 8)
    assert (int(np.min(exponents)), int(np.max(exponents))) == (-62, -22)
    assert max(abs(int(value)).bit_length() for value in real.flat) == 201
    assert max(abs(int(value)).bit_length() for value in imaginary.flat) == 203
    assert (incidences, nonzero_incidences, unique_rows) == (49_152, 49_128, 9_216)
    assert b251._profile_fixed_digest() == (
        "b5a21311355095064261d7d7d7beb61870456d25d7c7c45d89efb25d931f08bd"
    )
    assert b251._source_cross_digest(real, imaginary, exponents) == (
        "398c6229079a697809788985421c78d79bc97dde33185499b0c4264fb2723fe1"
    )
    assert b251._linear_completion_digest(real, imaginary, exponents, b251._response()) == (
        "05c9eb00c4c3fced73dd603e0a70783e3edad194e711a48eb9e6343d8c9bb048"
    )


def _truncated_b242_moments() -> tuple[tuple[Fraction, ...], tuple[Fraction, ...]]:
    samples, roots = b242._exact_profile_samples()
    binary = b242._binary_profile()
    zero_moments: list[Fraction] = []
    first_moments: list[Fraction] = []
    for shift, profile_samples in enumerate(samples, 1):
        transformed = b242._directed_normalized_fft(profile_samples, roots)
        zero_moment = Fraction()
        first_moment = Fraction()
        for frequency in range(-768, 769):
            coefficient = binary.coefficients[shift][frequency % b242.VERTICAL_GRID]
            binary_interval = (
                b242._point_fraction(Fraction.from_float(float(coefficient.real))),
                b242._point_fraction(Fraction.from_float(float(coefficient.imag))),
            )
            interval = transformed[frequency % b242.VERTICAL_GRID]
            difference = (
                b242._subtract(interval[0], binary_interval[0]),
                b242._subtract(interval[1], binary_interval[1]),
            )
            error = Fraction(
                max(abs(difference[0][0]), abs(difference[0][1]))
                + max(abs(difference[1][0]), abs(difference[1][1])),
                b242.FIXED_SCALE,
            )
            zero_moment += error
            first_moment += abs(frequency) * error
        zero_moments.append(zero_moment)
        first_moments.append(first_moment)
    return tuple(zero_moments), tuple(first_moments)


def test_b249_first_moment_correction_reconstructs_from_b242_intervals() -> None:
    zero_moments, first_moments = _truncated_b242_moments()
    correct = sum(
        (moment / shift for shift, moment in enumerate(first_moments, 1)),
        start=Fraction(),
    )
    erroneous = first_moments[0] + first_moments[1] / 2 + first_moments[2] / 30

    assert sum(zero_moments, start=Fraction()) == Fraction(
        2_191_790_778_473,
        62_500_000_000_000_000_000_000_000_000,
    )
    assert first_moments == (
        Fraction(2_906_759_737_854_785, 10**30),
        Fraction(147_020_328_462, 10**30),
        Fraction(2_902_274_994_273_088, 10**30),
    )
    assert correct == Fraction(
        1_452_846_842_291_267,
        375_000_000_000_000_000_000_000_000_000,
    )
    assert erroneous == Fraction(
        5_631_704_527_177_723,
        1_875_000_000_000_000_000_000_000_000_000,
    )
    assert correct > erroneous


def test_response_witness_rejects_one_mantissa_bit_change(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    response = b251._response().copy()
    words = response.view(np.uint64)
    words.flat[0] ^= np.uint64(1)
    tampered_path = tmp_path / "tampered-response.npy"
    np.save(tampered_path, response, allow_pickle=False)
    witness = b251.build_b251_fixed_response_completion().payload.response.model_dump()

    b251._response.cache_clear()
    monkeypatch.setattr(b251, "RESPONSE_PATH", tampered_path)
    try:
        with pytest.raises(ValidationError, match="response file hash drifted"):
            b251.ResponseWitness.model_validate(witness, strict=True)
    finally:
        b251._response.cache_clear()


def test_report_rejects_dependency_payload_and_truth_cotampering() -> None:
    report = b251.build_b251_fixed_response_completion()

    dependency_tampered = report.model_dump()
    dependency_tampered["payload"]["dependencies"]["b242_source_sha256"] = "0" * 64
    with pytest.raises(ValidationError, match="dependency ledger drifted"):
        b251.B251FixedResponseCompletionReport.model_validate(dependency_tampered, strict=True)

    pilot_tampered = report.model_dump()
    changed_pilot = report.payload.pilot.model_copy(
        update={"final_center_minimum": report.payload.pilot.final_center_minimum + 1.0e-12}
    )
    changed_payload = report.payload.model_copy(update={"pilot": changed_pilot})
    pilot_tampered["payload"] = changed_payload.model_dump()
    pilot_tampered["payload_sha256"] = hashlib.sha256(
        changed_payload.model_dump_json().encode()
    ).hexdigest()
    with pytest.raises(ValidationError, match="frozen payload identity drifted"):
        b251.B251FixedResponseCompletionReport.model_validate(pilot_tampered, strict=True)

    truth_tampered = report.model_dump()
    truth_tampered["payload"]["truth"]["clay_problem_solved"] = True
    with pytest.raises(ValidationError):
        b251.B251FixedResponseCompletionReport.model_validate(truth_tampered, strict=True)


def test_strict_schema_rejects_missing_and_extra_fields() -> None:
    report = b251.build_b251_fixed_response_completion()
    missing = report.model_dump()
    missing.pop("verdict")
    with pytest.raises(ValidationError):
        b251.B251FixedResponseCompletionReport.model_validate(missing, strict=True)

    extra = report.model_dump()
    extra["claim"] = "directed final positivity"
    with pytest.raises(ValidationError):
        b251.B251FixedResponseCompletionReport.model_validate(extra, strict=True)
