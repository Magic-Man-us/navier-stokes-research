from __future__ import annotations

import hashlib
from fractions import Fraction
from pathlib import Path

import numpy as np
import pytest

from ns_persistence.certification import b242_retained_grid_operator_enclosure as b242
from ns_persistence.certification import b252_directed_fixed_response_endpoint as b252


def _point_interval(values: np.ndarray) -> b252.ComplexIntervalArray:
    real = np.asarray(values.real, dtype=b252.LD)
    imaginary = np.asarray(values.imag, dtype=b252.LD)
    return real, real, imaginary, imaginary


def test_persisted_report_and_hull_reconstruct_exactly() -> None:
    built = b252.build_b252_directed_fixed_response_endpoint()
    persisted = b252.B252DirectedFixedResponseReport.model_validate_json(
        b252.REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )

    assert persisted == built
    assert b252.REPORT_PATH.read_text(encoding="utf-8") == (built.model_dump_json(indent=2) + "\n")
    assert persisted.payload_sha256 == (
        "ccd4e5c0b76cc547b8609c48eb2fb84e5e15db2dd537705557af7772b0e8fd3a"
    )
    assert hashlib.sha256(b252.HULL_PATH.read_bytes()).hexdigest() == (
        persisted.payload.certificate.final_hull_sha256
    )
    assert persisted.payload.certificate.congruence_gershgorin_lower_numerator == (
        193_460_646_476_343_800_501_910_129_205_097_504_416
    )
    assert persisted.payload.certificate.preconditioner_gram_gershgorin_upper == (
        1_152_921_511_389_654_708
    )
    assert persisted.payload.certificate.exact_threshold_margin_integer == (
        473_104_818_834_304_794_112_941_110_193_121_150_570_550_689_792
    )
    assert persisted.payload.certificate.certified_lower_bound.as_fraction() > b252.ROBUSTNESS_FLOOR
    assert persisted.payload.certificate.robustness_margin.as_fraction() > 0
    assert persisted.payload.truth.all_mean_zero_l2_sources_compatible_for_frozen_streamwise_p_beta
    assert not persisted.payload.truth.specific_external_source_response_constructed
    assert not persisted.payload.truth.clay_problem_solved


def test_longdouble_platform_and_two_successor_rational_conversion() -> None:
    evidence = b252.longdouble_evidence()
    counterexample = Fraction(
        635_708_221_302_861_897_059_206_855_626,
        694_674_752_270_816_218_759_962_490_578,
    )
    initial = b252.LD(counterexample.numerator) / b252.LD(counterexample.denominator)
    once = np.nextafter(initial, b252.POSITIVE_INFINITY)
    upper = b252._fraction_upper(counterexample)

    assert evidence.dtype == "<f16"
    assert evidence.mantissa_bits == 63
    assert b252._scalar_fraction(initial) < counterexample
    assert b252._scalar_fraction(once) < counterexample
    assert b252._scalar_fraction(upper) >= counterexample
    assert b252._scalar_fraction(np.nextafter(upper, b252.NEGATIVE_INFINITY)) >= counterexample


def test_interval_proof_path_has_no_opaque_transform_or_reduction() -> None:
    source = Path(b252.__file__).read_text(encoding="utf-8")

    assert "np.fft" not in source
    assert "np.linalg" not in source
    assert " @ " not in source


def test_width_diagnostic_rounds_outward() -> None:
    one = b252.LD(1)
    upper = np.nextafter(one, b252.POSITIVE_INFINITY)
    zero = np.asarray([[b252.LD(0)]], dtype=b252.LD)
    interval = (
        np.asarray([[-one]], dtype=b252.LD),
        np.asarray([[upper]], dtype=b252.LD),
        zero,
        zero,
    )

    assert b252._maximum_width(interval) >= Fraction(2) + Fraction(1, 1 << 63)


def test_root_stride_and_boundary_linear_convolution() -> None:
    roots, evidence = b252.directed_roots()
    assert evidence.root_count == b242.VERTICAL_GRID
    assert evidence.source_root_stride == 2
    for index in (0, 1, 1024, 2048, 4095):
        source_real, source_imaginary = b242._exact_profile_samples()[1][2 * index]
        assert b252._scalar_fraction(roots[0][index]) <= Fraction(source_real[0], b242.FIXED_SCALE)
        assert b252._scalar_fraction(roots[1][index]) >= Fraction(source_real[1], b242.FIXED_SCALE)
        assert b252._scalar_fraction(roots[2][index]) <= Fraction(
            source_imaginary[0], b242.FIXED_SCALE
        )
        assert b252._scalar_fraction(roots[3][index]) >= Fraction(
            source_imaginary[1], b242.FIXED_SCALE
        )

    left = np.zeros((1, b252.FFT_SIZE, 1), dtype=np.complex128)
    right = np.zeros_like(left)
    left[0, 1024, 0] = 1
    right[0, 1536, 0] = 1
    transformed_left = b252._fft_interval(_point_interval(left), roots, inverse=False)
    transformed_right = b252._fft_interval(_point_interval(right), roots, inverse=False)
    convolution = b252._fft_interval(
        b252._complex_multiply(transformed_left, transformed_right),
        roots,
        inverse=True,
    )

    assert convolution[0][0, 2560, 0] <= 1 <= convolution[1][0, 2560, 0]
    assert convolution[2][0, 2560, 0] <= 0 <= convolution[3][0, 2560, 0]
    for index in (0, 1, 2559, 2561, 4095):
        assert convolution[0][0, index, 0] <= 0 <= convolution[1][0, index, 0]
        assert convolution[2][0, index, 0] <= 0 <= convolution[3][0, index, 0]


def test_sparse_action_sign_shift_and_weight() -> None:
    n = 5
    m = 7
    planar_shift = -3
    vertical_shift = -4
    profile = Fraction(1), Fraction(2)
    response = Fraction(2), Fraction(-1)
    multiplier_times_six = 6 * m - Fraction(6 * n * vertical_shift, planar_shift)
    product = (
        profile[0] * response[0] - profile[1] * response[1],
        profile[0] * response[1] + profile[1] * response[0],
    )
    raw = (
        -multiplier_times_six * product[1],
        multiplier_times_six * product[0],
    )
    output = n + planar_shift, m + vertical_shift
    doubled_gap = 2 * output[0] ** 2 + 2 * output[1] ** 2 - 5
    weighted_energy = Fraction(raw[0] ** 2 + raw[1] ** 2, 18 * doubled_gap)

    assert multiplier_times_six == 2
    assert raw == (Fraction(-6), Fraction(8))
    assert output == (2, 3)
    assert weighted_energy == Fraction(50, 189)


def test_hermitian_intersection_rejects_disjoint_adjoint() -> None:
    lower = np.zeros((b252.LOW_DIMENSION, b252.LOW_DIMENSION), dtype=b252.LD)
    upper = np.zeros_like(lower)
    imaginary_lower = np.zeros_like(lower)
    imaginary_upper = np.zeros_like(lower)
    lower[0, 1] = 1
    upper[0, 1] = 2
    lower[1, 0] = 3
    upper[1, 0] = 4

    with pytest.raises(ArithmeticError, match="empty intersection"):
        b252._hermitian_intersection((lower, upper, imaginary_lower, imaginary_upper))


def test_exact_diffusion_contracts_at_exponent_minus_275_and_is_contained() -> None:
    exact = b252.exact_diffusion_completion()
    endpoint = b252.directed_diffusion_gram()

    b252._require_exact_matrix_containment(exact, endpoint)
    assert (
        b252._gaussian_fraction_digest(
            b"B252-exact-response-diffusion-v1\0",
            exact,
        )
        == "412089f8a282028d02b4d0e89cac09e87aa4aa2f418844c8314cb9280ece6fc7"
    )
    assert all(exact[row][row][1] == 0 for row in range(b252.LOW_DIMENSION))


def test_analytic_moments_use_divisor_three_and_include_tail() -> None:
    sample_zero, sample_first = b252._sample_error_moments(768)
    sample_rows = b252._sample_error_rows(768)
    source_zero, source_first = b252._sample_error_moments(513)
    tail_zero, tail_first = b252._tail_error_moments(769)

    assert sample_zero > source_zero
    assert sample_first > source_first
    assert sample_first == sum(
        (row[1] / shift for shift, row in enumerate(sample_rows, start=1)),
        start=Fraction(),
    )
    assert sample_first > sample_rows[0][1] + sample_rows[1][1] / 2 + sample_rows[2][1] / 30
    assert tail_zero > 0
    assert tail_first > tail_zero
    assert sample_first == Fraction(
        20116298914775565074169405319168928208051797902699,
        5192296858534827628530496329220096000000000000000000000000000000,
    )


def test_dyadic_hull_is_minimal_for_both_signs() -> None:
    values = (
        [[Fraction() for _ in range(b252.LOW_DIMENSION)] for _ in range(b252.LOW_DIMENSION)],
        [[Fraction() for _ in range(b252.LOW_DIMENSION)] for _ in range(b252.LOW_DIMENSION)],
        [[Fraction() for _ in range(b252.LOW_DIMENSION)] for _ in range(b252.LOW_DIMENSION)],
        [[Fraction() for _ in range(b252.LOW_DIMENSION)] for _ in range(b252.LOW_DIMENSION)],
    )
    values[0][0][0] = Fraction(-1, 3)
    values[1][0][0] = Fraction(1, 3)
    hull = b252._dyadic_hull(values)
    scale = 1 << -b252.FINAL_DYADIC_EXPONENT

    assert Fraction(hull[0][0][0], scale) <= Fraction(-1, 3)
    assert Fraction(hull[1][0][0], scale) >= Fraction(1, 3)
    assert Fraction(hull[0][0][0] + 1, scale) > Fraction(-1, 3)
    assert Fraction(hull[1][0][0] - 1, scale) < Fraction(1, 3)


@pytest.mark.parametrize("offset", (-1, 0, 1))
def test_exact_threshold_comparison_boundary(offset: int) -> None:
    upper = 10**10
    threshold = upper * (1 << -b252.FINAL_DYADIC_EXPONENT)
    lower = threshold // 10**10 + offset
    margin = 10**10 * lower - threshold

    assert (margin >= 0) is (offset >= 0)


def test_report_rejects_dependency_payload_and_truth_cotampering() -> None:
    report = b252.B252DirectedFixedResponseReport.model_validate_json(
        b252.REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )

    dependency_tampered = report.model_dump()
    dependency_tampered["payload"]["dependencies"]["b242_source_sha256"] = "0" * 64
    with pytest.raises(ValueError, match="dependency ledger drifted"):
        b252.B252DirectedFixedResponseReport.model_validate(
            dependency_tampered,
            strict=True,
        )

    changed_grams = report.payload.grams.model_copy(
        update={"response_maximum_width": b252.ExactRational.from_fraction(Fraction(1, 2))}
    )
    changed_payload = report.payload.model_copy(update={"grams": changed_grams})
    payload_tampered = report.model_dump()
    payload_tampered["payload"] = changed_payload.model_dump()
    payload_tampered["payload_sha256"] = hashlib.sha256(
        changed_payload.model_dump_json().encode()
    ).hexdigest()
    with pytest.raises(ValueError, match="frozen payload identity drifted"):
        b252.B252DirectedFixedResponseReport.model_validate(payload_tampered, strict=True)

    truth_tampered = report.model_dump()
    truth_tampered["payload"]["truth"]["clay_problem_solved"] = True
    with pytest.raises(ValueError):
        b252.B252DirectedFixedResponseReport.model_validate(truth_tampered, strict=True)


def test_verifier_rejects_preconditioner_artifact_tampering(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    preconditioner = np.load(b252.PRECONDITIONER_PATH, allow_pickle=False)
    preconditioner[0, 0, 0] += 1
    tampered_path = tmp_path / "b252-preconditioner.npy"
    np.save(tampered_path, preconditioner, allow_pickle=False)
    monkeypatch.setattr(b252, "PRECONDITIONER_PATH", tampered_path)

    with pytest.raises(ValueError, match="preconditioner evidence drifted"):
        b252.verify_report()


def test_verifier_rejects_final_hull_artifact_tampering(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    tampered = bytearray(b252.HULL_PATH.read_bytes())
    tampered[-1] ^= 1
    tampered_path = tmp_path / "b252-final-hull.bin"
    tampered_path.write_bytes(tampered)
    monkeypatch.setattr(b252, "HULL_PATH", tampered_path)

    with pytest.raises(ValueError, match="final hull evidence drifted"):
        b252.verify_report()


def test_write_report_bootstraps_an_absent_hull(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    report = b252.B252DirectedFixedResponseReport.model_validate_json(
        b252.REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )
    canonical_hull = b252.HULL_PATH.read_bytes()
    fake_hull: b252.IntegerIntervalMatrix = (
        [[0]],
        [[0]],
        [[0]],
        [[0]],
    )
    fake_values = (
        fake_hull,
        report.payload.certificate.final_hull_sha256,
        1,
        1,
        1,
        Fraction(1),
        Fraction(1),
    )

    def fake_build() -> b252.B252DirectedFixedResponseReport:
        return report

    def fake_final_values() -> tuple[
        b252.IntegerIntervalMatrix,
        str,
        int,
        int,
        int,
        Fraction,
        Fraction,
    ]:
        return fake_values

    def fake_blob(values: b252.IntegerIntervalMatrix) -> bytes:
        assert values is fake_hull
        return canonical_hull

    monkeypatch.setattr(b252, "build_b252_directed_fixed_response_endpoint", fake_build)
    monkeypatch.setattr(b252, "final_certificate_values", fake_final_values)
    monkeypatch.setattr(b252, "_canonical_integer_interval_blob", fake_blob)
    output_path = tmp_path / "b252-report.json"
    output_hull_path = output_path.with_suffix(".hull.bin")

    assert not output_hull_path.exists()
    written = b252.write_report(output_path)

    assert written == report
    assert output_hull_path.read_bytes() == canonical_hull
    assert output_path.read_text(encoding="utf-8") == report.model_dump_json(indent=2) + "\n"
    b252._require_external_artifacts(report, output_hull_path)
