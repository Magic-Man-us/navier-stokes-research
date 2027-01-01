from __future__ import annotations

from fractions import Fraction
from math import isqrt
from pathlib import Path

type RationalVector = tuple[Fraction, ...]
type RationalMatrix = tuple[RationalVector, ...]
type SpectralRates = tuple[int, ...]
type SpectralWeights = tuple[Fraction, ...]

PROOF_PATH = (
    Path(__file__).resolve().parents[1]
    / "proofs"
    / "aggregate-raw-history-additive-observability.md"
)


def _dot(left: RationalVector, right: RationalVector) -> Fraction:
    assert len(left) == len(right)
    return sum((x * y for x, y in zip(left, right, strict=True)), start=Fraction())


def _matvec(matrix: RationalMatrix, vector: RationalVector) -> RationalVector:
    assert all(len(row) == len(vector) for row in matrix)
    return tuple(_dot(row, vector) for row in matrix)


def _beta_squared_from_decay(decay_over_window: Fraction) -> Fraction:
    return (1 - decay_over_window) / 4


def _ideal_history_norm_squared(
    rates: SpectralRates,
    weights: SpectralWeights,
    kappa: Fraction,
    base_decay: Fraction,
) -> Fraction:
    assert len(rates) == len(weights)
    return (
        kappa
        * kappa
        * sum(
            (
                left_weight
                * right_weight
                * (1 - base_decay ** (left_rate + right_rate))
                / (2 * (left_rate + right_rate))
                for left_rate, left_weight in zip(rates, weights, strict=True)
                for right_rate, right_weight in zip(rates, weights, strict=True)
            ),
            start=Fraction(),
        )
    )


def _ideal_lower_bound_squared(
    weights: SpectralWeights,
    kappa: Fraction,
    cutoff_squared: int,
    base_decay: Fraction,
) -> Fraction:
    source_norm_squared = sum(weights, start=Fraction())
    window_decay = base_decay ** (2 * cutoff_squared)
    return (
        kappa
        * kappa
        * source_norm_squared
        * source_norm_squared
        * _beta_squared_from_decay(window_decay)
        / cutoff_squared
    )


def _absolute_error_bound(
    kappa: Fraction,
    source_norm: Fraction,
    covector_remainder: Fraction,
    velocity_remainder: Fraction,
    cutoff: Fraction,
) -> Fraction:
    linear_error = (velocity_remainder + kappa * covector_remainder) * source_norm
    quadratic_error = covector_remainder * velocity_remainder
    return (linear_error + quadratic_error) / cutoff


def _perfect_square_root(value: Fraction) -> Fraction:
    numerator_root = isqrt(value.numerator)
    denominator_root = isqrt(value.denominator)
    assert numerator_root * numerator_root == value.numerator
    assert denominator_root * denominator_root == value.denominator
    return Fraction(numerator_root, denominator_root)


def _quadratic_upper_bound(
    kappa: Fraction,
    beta: Fraction,
    linear_error: Fraction,
    constant_error: Fraction,
    scaled_observation: Fraction,
) -> Fraction:
    discriminant = linear_error * linear_error + 4 * kappa * beta * (
        constant_error + scaled_observation
    )
    return (linear_error + _perfect_square_root(discriminant)) / (2 * kappa * beta)


def _rational_circle(time: Fraction) -> tuple[Fraction, Fraction]:
    denominator = 1 + time * time
    return (1 - time * time) / denominator, 2 * time / denominator


def _rational_circle_high_derivative(time: Fraction) -> Fraction:
    denominator = 1 + time * time
    return 2 * (1 - time * time) / (denominator * denominator)


def _forced_linear_source(time: Fraction, heat_rate: Fraction) -> Fraction:
    _, high_component = _rational_circle(time)
    return _rational_circle_high_derivative(time) + heat_rate * high_component


def test_beta_is_the_exact_upper_spectral_edge_constant() -> None:
    decay_values = (Fraction(3, 4), Fraction(1, 2), Fraction(1, 4))
    beta_squared_values = tuple(_beta_squared_from_decay(value) for value in decay_values)

    assert beta_squared_values == (Fraction(1, 16), Fraction(1, 8), Fraction(3, 16))
    assert all(Fraction() < value < Fraction(1, 4) for value in beta_squared_values)


def test_finite_spectral_measure_obeys_the_direct_sum_heat_lower_bound_exactly() -> None:
    cutoff_squared = 4
    base_decay = Fraction(1, 2)
    kappa = Fraction(7, 5)
    rates = (1, 2, cutoff_squared)
    weights = (Fraction(1, 3), Fraction(2, 5), Fraction(7, 11))

    exact_norm_squared = _ideal_history_norm_squared(rates, weights, kappa, base_decay)
    lower_bound_squared = _ideal_lower_bound_squared(
        weights,
        kappa,
        cutoff_squared,
        base_decay,
    )
    assert exact_norm_squared > lower_bound_squared > 0

    edge_rates = (cutoff_squared, cutoff_squared)
    edge_weights = (Fraction(3, 7), Fraction(5, 13))
    assert _ideal_history_norm_squared(
        edge_rates,
        edge_weights,
        kappa,
        base_decay,
    ) == _ideal_lower_bound_squared(edge_weights, kappa, cutoff_squared, base_decay)


def test_absolute_remainder_bound_has_linear_and_quadratic_parts() -> None:
    kappa = Fraction(3, 2)
    source_norm = Fraction(5, 3)
    covector_remainder = Fraction(2, 7)
    velocity_remainder = Fraction(4, 9)
    cutoff = Fraction(5)

    bound = _absolute_error_bound(
        kappa,
        source_norm,
        covector_remainder,
        velocity_remainder,
        cutoff,
    )
    assert (
        bound
        == (
            source_norm * velocity_remainder
            + kappa * source_norm * covector_remainder
            + covector_remainder * velocity_remainder
        )
        / cutoff
    )
    assert _absolute_error_bound(kappa, source_norm, Fraction(), Fraction(), cutoff) == 0


def test_quadratic_observability_bound_is_inverted_exactly() -> None:
    kappa = Fraction(1)
    beta = Fraction(1, 3)
    linear_error = Fraction(2)
    constant_error = Fraction(1)
    scaled_observation = Fraction(8)

    source_bound = _quadratic_upper_bound(
        kappa,
        beta,
        linear_error,
        constant_error,
        scaled_observation,
    )
    assert source_bound == 9
    assert (
        kappa * beta * source_bound * source_bound - linear_error * source_bound - constant_error
    ) == scaled_observation

    zero_remainder_bound = _quadratic_upper_bound(
        Fraction(1),
        Fraction(1, 4),
        Fraction(),
        Fraction(),
        Fraction(4),
    )
    assert zero_remainder_bound == 4
    assert (
        _quadratic_upper_bound(
            Fraction(1),
            Fraction(1, 4),
            Fraction(),
            Fraction(),
            Fraction(),
        )
        == 0
    )


def test_equal_remainders_reduce_to_one_explicit_error_scale() -> None:
    kappa = Fraction(5, 3)
    remainder = Fraction(3, 8)
    source_norm = Fraction(7, 4)
    cutoff = Fraction(9, 2)

    general = _absolute_error_bound(
        kappa,
        source_norm,
        remainder,
        remainder,
        cutoff,
    )
    simplified = ((1 + kappa) * remainder * source_norm + remainder * remainder) / cutoff
    assert general == simplified


def test_complete_orthogonal_partition_is_the_exact_low_pass_pairing() -> None:
    transported_covector = (Fraction(2), Fraction(-3), Fraction(5))
    projected_velocity = (Fraction(7), Fraction(11), Fraction(-13))
    band_pairings = tuple(
        left * right for left, right in zip(transported_covector, projected_velocity, strict=True)
    )

    assert sum(band_pairings, start=Fraction()) == _dot(
        transported_covector,
        projected_velocity,
    )

    physical_covector = (Fraction(3), Fraction(-2), Fraction(17))
    physical_velocity = (Fraction(5), Fraction(7), Fraction(-19))
    aggregate_low_pass = _dot(transported_covector[:2], projected_velocity[:2])
    physical_high_tail = _dot(physical_covector[2:], physical_velocity[2:])
    transport_projector_mismatch = (
        _dot(physical_covector[:2], physical_velocity[:2]) - aggregate_low_pass
    )
    assert _dot(physical_covector, physical_velocity) == (
        aggregate_low_pass + physical_high_tail + transport_projector_mismatch
    )


def test_low_pass_observation_requires_transport_then_base_projection() -> None:
    low_projection = (
        (Fraction(1), Fraction(), Fraction(), Fraction()),
        (Fraction(), Fraction(1), Fraction(), Fraction()),
        (Fraction(), Fraction(), Fraction(), Fraction()),
        (Fraction(), Fraction(), Fraction(), Fraction()),
    )
    high_projection = (
        (Fraction(), Fraction(), Fraction(), Fraction()),
        (Fraction(), Fraction(), Fraction(), Fraction()),
        (Fraction(), Fraction(), Fraction(1), Fraction()),
        (Fraction(), Fraction(), Fraction(), Fraction(1)),
    )
    sphere_transport = (
        (Fraction(3, 5), Fraction(), Fraction(), Fraction(-4, 5)),
        (Fraction(), Fraction(1), Fraction(), Fraction()),
        (Fraction(), Fraction(), Fraction(1), Fraction()),
        (Fraction(4, 5), Fraction(), Fraction(), Fraction(3, 5)),
    )
    base_horizontal_projection = (
        (Fraction(16, 25), Fraction(), Fraction(-12, 25), Fraction()),
        (Fraction(), Fraction(1), Fraction(), Fraction()),
        (Fraction(-12, 25), Fraction(), Fraction(9, 25), Fraction()),
        (Fraction(), Fraction(), Fraction(), Fraction()),
    )
    base_velocity = (Fraction(), Fraction(), Fraction(), Fraction(1))
    source_velocity = (Fraction(4, 5), Fraction(), Fraction(), Fraction(3, 5))
    translation = (Fraction(3, 5), Fraction(), Fraction(4, 5), Fraction())
    covector = (Fraction(3), Fraction(-3), Fraction(5), Fraction(-4))
    material_velocity = (Fraction(6), Fraction(11), Fraction(-13), Fraction(-8))

    assert _matvec(sphere_transport, source_velocity) == base_velocity
    assert _dot(source_velocity, covector) == _dot(source_velocity, material_velocity) == 0
    assert _dot(base_velocity, translation) == 0
    assert _dot(translation, translation) == 1
    assert _matvec(base_horizontal_projection, base_velocity) == (
        Fraction(),
        Fraction(),
        Fraction(),
        Fraction(),
    )
    assert _matvec(base_horizontal_projection, translation) == (
        Fraction(),
        Fraction(),
        Fraction(),
        Fraction(),
    )

    transported_covector = _matvec(sphere_transport, covector)
    transported_velocity = _matvec(sphere_transport, material_velocity)
    observed_covector = _matvec(low_projection, transported_covector)
    observed_velocity = _matvec(
        low_projection,
        _matvec(base_horizontal_projection, transported_velocity),
    )
    aggregate_low_pass = _dot(observed_covector, observed_velocity)

    assert transported_covector == (
        Fraction(5),
        Fraction(-3),
        Fraction(5),
        Fraction(),
    )
    assert transported_velocity == (
        Fraction(10),
        Fraction(11),
        Fraction(-13),
        Fraction(),
    )
    assert aggregate_low_pass == Fraction(151, 5)

    projection_before_transport = _dot(
        observed_covector,
        _matvec(
            low_projection,
            _matvec(
                sphere_transport,
                _matvec(base_horizontal_projection, material_velocity),
            ),
        ),
    )
    low_pass_before_base_projection = _dot(
        observed_covector,
        _matvec(
            low_projection,
            _matvec(
                base_horizontal_projection,
                _matvec(low_projection, transported_velocity),
            ),
        ),
    )
    assert projection_before_transport == Fraction(-69, 25) != aggregate_low_pass
    assert low_pass_before_base_projection == Fraction(-1) != aggregate_low_pass

    physical_scalar = _dot(covector, material_velocity)
    physical_low = _dot(
        _matvec(low_projection, covector),
        _matvec(low_projection, material_velocity),
    )
    physical_high = _dot(
        _matvec(high_projection, covector),
        _matvec(high_projection, material_velocity),
    )
    transport_projector_mismatch = physical_low - aggregate_low_pass
    assert (physical_scalar, physical_low, physical_high) == (
        Fraction(-48),
        Fraction(-15),
        Fraction(-33),
    )
    assert transport_projector_mismatch == Fraction(-226, 5)
    assert physical_scalar == aggregate_low_pass + physical_high + transport_projector_mismatch


def test_rational_circle_has_zero_base_high_signal_and_nonzero_linear_forcing() -> None:
    base_time = Fraction()
    sample_time = Fraction(1, 2)
    heat_rate = Fraction(3)
    base_low, base_high = _rational_circle(base_time)
    sample_low, sample_high = _rational_circle(sample_time)

    assert (base_low, base_high) == (Fraction(1), Fraction())
    assert (sample_low, sample_high) == (Fraction(3, 5), Fraction(4, 5))
    assert sample_low * sample_low + sample_high * sample_high == 1
    assert _rational_circle_high_derivative(base_time) == 2
    assert _rational_circle_high_derivative(sample_time) == Fraction(24, 25)
    assert _forced_linear_source(base_time, heat_rate) == 2
    assert _forced_linear_source(sample_time, heat_rate) == Fraction(84, 25)
    assert (
        _forced_linear_source(sample_time, heat_rate) - heat_rate * sample_high
    ) == _rational_circle_high_derivative(sample_time)

    relative_error = abs(sample_high)
    relative_right_side = Fraction(10**6) * abs(base_high)
    assert relative_error > relative_right_side == 0
    assert sample_high * sample_high == Fraction(16, 25) > 0


def test_proof_records_exact_theorem_low_pass_corollary_and_truth_boundary() -> None:
    proof = " ".join(PROOF_PATH.read_text().split())
    for required in (
        "beta(c)=(1/2)sqrt(1-exp(-4c))",
        "M_J(s)=sum_(j in J)m_j(s)=(bar h(s),q(s))_(E_J)",
        "B=R Z",
        "[A+sqrt(A^2+4 kappa beta(c)(B+K_* mathcal M_J))]",
        "R=Z=epsilon",
        "orthogonal Fourier partition",
        "exactly the transported, base-horizontal low-pass scalar pairing",
        "transport/projector mismatch",
        "26 signed modes",
        "rational circle",
        "relative coercivity",
        "does not solve the Clay Millennium problem",
    ):
        assert required in proof
