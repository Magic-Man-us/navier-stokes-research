from __future__ import annotations

import hashlib
from fractions import Fraction
from pathlib import Path

import pytest
from pydantic import ValidationError

from ns_persistence.certification import b227_point_layer_resonance as b227
from ns_persistence.certification import b242_retained_grid_operator_enclosure as b242
from ns_persistence.certification import b243_directed_candidate_residual as b243

ROOT = Path(__file__).resolve().parents[1]
CERTIFICATE_PATH = ROOT / "research/runs/b243-directed-candidate-residual/b243-certificate.json"


def test_persisted_certificate_replays_complete_directed_action() -> None:
    built = b243.build_b243_directed_candidate_residual()
    persisted = b243.B243DirectedCandidateResidualReport.model_validate_json(
        CERTIFICATE_PATH.read_text(encoding="utf-8"),
        strict=True,
    )

    assert persisted == built
    assert persisted.verdict == ("ONE_DYADIC_CANDIDATE_FULL_ANALYTIC_RESIDUAL_POSITIVE_CERTIFIED")
    assert persisted.payload_sha256 == (
        "c07c3e947d295ab58589bb9ae9b54409208cb455ca93274082cd154915caa3d8"
    )
    assert hashlib.sha256(CERTIFICATE_PATH.read_bytes()).hexdigest() == (
        "f38aa462c76c6c95a8f1f56489ec50665ada2235cfc08f69c1c1032742d6f4f9"
    )


def test_exact_candidate_identity_census_and_norm_are_frozen() -> None:
    report = b243.build_b243_directed_candidate_residual()
    candidate = report.payload.candidate

    assert candidate.source_candidate_sha256 == (
        "fb1571e416ab53365f7c2d7deff2fd9d36d9996247e27065edc3f0b1527c418b"
    )
    assert candidate.exact_dyadic_ledger_sha256 == (
        "7ca4a7a340e778e71372f7596f41c459902cccb934931716058eaa18e78d3b64"
    )
    assert candidate.coefficient_count == 15_714
    assert candidate.nonzero_coefficient_count == 15_266
    assert candidate.exact_norm_squared.as_fraction() == Fraction(
        241622749669892253723452388219552174124352818355304053111820461089,
        210624583337114373395836055367340864637790190801098222508621955072,
    )
    assert candidate.norm_lower.as_fraction() ** 2 <= (candidate.exact_norm_squared.as_fraction())
    assert candidate.norm_upper.as_fraction() ** 2 >= (candidate.exact_norm_squared.as_fraction())


def test_rational_square_root_bounds_are_directed_and_minimal_at_fixed_scale() -> None:
    value = Fraction(2)

    lower, upper = b243.rational_sqrt_bounds(value)

    step = Fraction(1, b243.SQUARE_ROOT_SCALE)
    assert lower**2 < value < upper**2
    assert (lower + step) ** 2 > value
    assert (upper - step) ** 2 < value
    assert b243.rational_sqrt_bounds(Fraction(9, 16)) == (
        Fraction(3, 4),
        Fraction(3, 4),
    )


def test_directed_fft_constant_delta_sign_and_normalization_sentinels() -> None:
    roots = b242._root_table(b242._from_fraction_interval(b227.pi_interval()))
    coefficient_constant = [b243.ZERO for _ in range(b242.VERTICAL_GRID)]
    coefficient_constant[0] = ((b242.FIXED_SCALE, b242.FIXED_SCALE), (0, 0))

    physical_constant = b243.directed_fft(
        tuple(coefficient_constant),
        roots,
        inverse=True,
        normalized=False,
    )
    assert all(value == coefficient_constant[0] for value in physical_constant)

    physical_delta = [b243.ZERO for _ in range(b242.VERTICAL_GRID)]
    physical_delta[1] = ((b242.FIXED_SCALE, b242.FIXED_SCALE), (0, 0))
    forward = b243.directed_fft(
        tuple(physical_delta),
        roots,
        inverse=False,
        normalized=True,
    )
    assert forward[0][0][0] <= b242.FIXED_SCALE // b242.VERTICAL_GRID <= forward[0][0][1]
    assert forward[1][1][1] < 0
    assert forward[-1][1][0] > 0


def test_schoolbook_wrap_rational_transport_and_diffusion_sentinel() -> None:
    profile = b243.exact_complex(2 + 3j)
    candidate = b243.exact_complex(5 + 7j)
    wrapped_frequency = b242.signed_representative(4096)
    profile_derivative = b243.derivative_coefficient(profile, wrapped_frequency)
    candidate_derivative = b243.derivative_coefficient(candidate, 224)
    actual = b243.subtract_complex(
        b243.multiply_complex_rational(
            b242._complex_multiply(profile_derivative, candidate),
            Fraction(17, 3),
        ),
        b242._complex_multiply(profile, candidate_derivative),
    )

    def multiply(
        left: tuple[Fraction, Fraction],
        right: tuple[Fraction, Fraction],
    ) -> tuple[Fraction, Fraction]:
        return (
            left[0] * right[0] - left[1] * right[1],
            left[0] * right[1] + left[1] * right[0],
        )

    exact_profile_derivative = (
        Fraction(-wrapped_frequency * 3),
        Fraction(wrapped_frequency * 2),
    )
    exact_candidate_derivative = (Fraction(-224 * 7), Fraction(224 * 5))
    correction = multiply(exact_profile_derivative, (Fraction(5), Fraction(7)))
    transport = multiply((Fraction(2), Fraction(3)), exact_candidate_derivative)
    expected = (
        Fraction(17, 3) * correction[0] - transport[0],
        Fraction(17, 3) * correction[1] - transport[1],
    )
    assert wrapped_frequency == -4096
    assert actual[0][0] <= expected[0] * b242.FIXED_SCALE <= actual[0][1]
    assert actual[1][0] <= expected[1] * b242.FIXED_SCALE <= actual[1][1]

    diffusion_factor = Fraction.from_float(1e-8) * Fraction(5**2 + 7**2 - Fraction(5, 2))
    diffusion = b243.multiply_complex_rational(candidate, diffusion_factor)
    assert diffusion[0][0] <= 5 * diffusion_factor * b242.FIXED_SCALE <= diffusion[0][1]
    assert diffusion[1][0] <= 7 * diffusion_factor * b242.FIXED_SCALE <= diffusion[1][1]


def test_directed_action_digest_width_components_and_partitions_are_frozen() -> None:
    action = b243.build_b243_directed_candidate_residual().payload.action
    interior, horizontal, vertical, total = action.components
    diagnostics = action.diagnostics

    assert action.action_interval_sha256 == (
        "acc81eaa75b01208f3269059258d348bb346ea6a80a16f395bb0d2d76762fe47"
    )
    assert action.maximum_output_interval_width.as_fraction() == Fraction(
        195_673_689,
        250_000_000_000_000_000_000_000_000_000,
    )
    assert action.normalized_residual_interval_width.as_fraction() == Fraction(
        1_719,
        10**24,
    )
    assert action.mean_mode_modulus_upper.as_fraction() == Fraction(87, 10**24)
    assert float(interior.normalized_lower.as_fraction()) == pytest.approx(1.7648385713196173e-8)
    assert float(horizontal.normalized_lower.as_fraction()) == pytest.approx(1.1944052650428253e-4)
    assert float(vertical.normalized_lower.as_fraction()) == pytest.approx(1.486707052113508e-5)
    assert float(total.normalized_lower.as_fraction()) == pytest.approx(1.2036224270495353e-4)
    assert diagnostics.exterior.squared_normalized_lower.as_fraction() == sum(
        (
            horizontal.squared_normalized_lower.as_fraction(),
            vertical.squared_normalized_lower.as_fraction(),
        ),
        start=Fraction(),
    )
    assert horizontal.squared_normalized_upper.as_fraction() == sum(
        (row.squared_normalized_upper.as_fraction() for row in diagnostics.horizontal_shells),
        start=Fraction(),
    )
    assert diagnostics.nyquist_edge_exterior.coefficient_count == 5_289


def test_b242_and_b239_bounds_close_the_full_analytic_candidate_interval() -> None:
    analytic = b243.build_b243_directed_candidate_residual().payload.analytic

    assert float(analytic.b242_retained_operator_upper.as_fraction()) == pytest.approx(
        4.2975972335394926e-12
    )
    assert analytic.b239_exact_outside_grid_bound_sha256 == (
        "1c22b9a8db612d28d0f8cc6ffffcecdc2a00aad1604afbb10c7612df3b678148"
    )
    assert analytic.outside_grid_upper.as_fraction() == Fraction(1, 10**148)
    assert float(analytic.full_analytic_residual_lower.as_fraction()) == pytest.approx(
        1.203622384073563e-4
    )
    assert float(analytic.full_analytic_residual_upper.as_fraction()) == pytest.approx(
        1.2036224700255077e-4
    )
    assert analytic.full_analytic_residual_lower.as_fraction() > Fraction(1, 10**4)
    assert analytic.full_analytic_residual_upper.as_fraction() < Fraction(13, 10**5)


def test_report_rejects_dependency_action_and_truth_cotampering() -> None:
    report = b243.build_b243_directed_candidate_residual()

    dependency = report.payload.dependencies.model_copy(update={"b239_source_sha256": "0" * 64})
    dependency_payload = report.payload.model_copy(update={"dependencies": dependency})
    dependency_tampered = report.model_dump()
    dependency_tampered["payload"] = dependency_payload.model_dump()
    dependency_tampered["payload_sha256"] = hashlib.sha256(
        dependency_payload.model_dump_json().encode()
    ).hexdigest()
    with pytest.raises(ValidationError, match="sealed dependency identities drifted"):
        b243.B243DirectedCandidateResidualReport.model_validate(
            dependency_tampered,
            strict=True,
        )

    action = report.payload.action.model_copy(update={"action_interval_sha256": "0" * 64})
    action_payload = report.payload.model_copy(update={"action": action})
    action_tampered = report.model_dump()
    action_tampered["payload"] = action_payload.model_dump()
    action_tampered["payload_sha256"] = hashlib.sha256(
        action_payload.model_dump_json().encode()
    ).hexdigest()
    with pytest.raises(ValidationError, match="directed action evidence does not replay"):
        b243.B243DirectedCandidateResidualReport.model_validate(action_tampered, strict=True)

    truth = report.payload.truth.model_copy(update={"clay_problem_solved": True})
    truth_payload = report.payload.model_copy(update={"truth": truth})
    truth_tampered = report.model_dump()
    truth_tampered["payload"] = truth_payload.model_dump()
    truth_tampered["payload_sha256"] = hashlib.sha256(
        truth_payload.model_dump_json().encode()
    ).hexdigest()
    with pytest.raises(ValidationError):
        b243.B243DirectedCandidateResidualReport.model_validate(truth_tampered, strict=True)


def test_truth_boundary_stops_at_one_exact_candidate() -> None:
    truth = b243.build_b243_directed_candidate_residual().payload.truth

    assert truth.exact_dyadic_b241_candidate_norm_certified
    assert truth.exact_algebraic_cyclic_candidate_action_enclosed
    assert not truth.b241_binary64_fft_scalar_used_as_certificate_premise
    assert truth.full_infinite_profile_residual_for_one_dyadic_candidate_enclosed
    assert truth.this_exact_dyadic_candidate_proved_not_in_adjoint_kernel
    assert not truth.lower_bound_uniform_over_other_vectors
    assert not truth.adjoint_kernel_absent
    assert not truth.normalized_cofinal_sequence_constructed
    assert not truth.external_source_compatibility_decided
    assert not truth.stationary_root_constructed
    assert not truth.trajectory_controlled
    assert not truth.navier_stokes_regularity_proved
    assert not truth.clay_problem_solved
    assert not truth.literature_novelty_claimed
