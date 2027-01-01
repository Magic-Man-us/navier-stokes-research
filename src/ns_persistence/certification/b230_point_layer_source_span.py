from __future__ import annotations

import argparse
import hashlib
from fractions import Fraction
from math import factorial
from pathlib import Path
from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, model_validator

from ns_persistence.certification import b227_point_layer_resonance as b227

type ExactScalar = Fraction
type ExactScale = Fraction | int
type RationalInterval = b227.RationalInterval
type PhaseLabel = b227.PhaseLabel
type ExactMatrix = tuple[
    tuple[ExactScalar, ExactScalar],
    tuple[ExactScalar, ExactScalar],
]
type IntervalJet = list[RationalInterval]
type IntervalJetRow = tuple[IntervalJet, IntervalJet]
type IntervalJetMatrix = tuple[IntervalJetRow, IntervalJetRow]

JET_ORDER = 4
ZERO_INTERVAL = b227._point(Fraction(0))
DELTA = Fraction(1, 100)
PLANAR_AMPLITUDE = DELTA**2
LOW_RESPONSE_AMPLITUDE = DELTA**3
BETA = DELTA**4
AMPLITUDE_RATIO = LOW_RESPONSE_AMPLITUDE / PLANAR_AMPLITUDE
BETA_TO_PLANAR_RATIO = BETA / PLANAR_AMPLITUDE
SPECTRAL_VALUE = Fraction(5, 2)
ELLIPTIC_SHIFT = 25 - SPECTRAL_VALUE

VERDICT: Literal["CANONICAL_POINT_LAYER_LOCAL_SOURCE_SPAN_INCOMPATIBLE"] = (
    "CANONICAL_POINT_LAYER_LOCAL_SOURCE_SPAN_INCOMPATIBLE"
)


class _B230Model(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        validate_default=True,
        revalidate_instances="always",
    )


class CanonicalParameterLedger(_B230Model):
    delta: b227.ExactRational
    planar_amplitude: b227.ExactRational
    low_response_amplitude: b227.ExactRational
    beta: b227.ExactRational
    amplitude_ratio: b227.ExactRational
    beta_to_planar_ratio: b227.ExactRational
    spectral_value: b227.ExactRational
    elliptic_shift: b227.ExactRational
    streamwise_source_amplitude: Literal["every_h_not_equal_to_zero"]

    @model_validator(mode="after")
    def exact_relations_hold(self: Self) -> Self:
        delta = self.delta.as_fraction()
        planar_amplitude = self.planar_amplitude.as_fraction()
        low_response_amplitude = self.low_response_amplitude.as_fraction()
        beta = self.beta.as_fraction()
        if planar_amplitude != delta**2:
            raise ValueError("B230 requires B=delta^2")
        if low_response_amplitude != delta**3:
            raise ValueError("B230 requires q_low=delta^3")
        if beta != delta**4:
            raise ValueError("B230 requires beta=delta^4")
        if self.amplitude_ratio.as_fraction() != low_response_amplitude / planar_amplitude:
            raise ValueError("the B230 amplitude ratio is inconsistent")
        if self.beta_to_planar_ratio.as_fraction() != beta / planar_amplitude:
            raise ValueError("the B230 beta-to-planar ratio is inconsistent")
        if self.elliptic_shift.as_fraction() != 25 - self.spectral_value.as_fraction():
            raise ValueError("the B230 elliptic shift is inconsistent")
        return self


class PhaseSourceSpanEvidence(_B230Model):
    phase: PhaseLabel
    root: b227.RationalIntervalEvidence
    normalized_derivative_matrix_determinant_on_root_bracket: b227.RationalIntervalEvidence
    normalized_trace_determinant: b227.RationalIntervalEvidence
    normalized_source_span_determinant_for_h_equals_one: b227.RationalIntervalEvidence
    physical_trace_determinant_scaling: Literal["B^2_times_normalized_trace_determinant"]
    physical_source_span_determinant_scaling: Literal[
        "h*B^3_times_normalized_source_span_determinant_for_h_equals_one"
    ]

    @model_validator(mode="after")
    def determinants_are_strict(self: Self) -> Self:
        _, derivative_matrix_upper = (
            self.normalized_derivative_matrix_determinant_on_root_bracket.as_interval()
        )
        if derivative_matrix_upper >= 0:
            raise ValueError("the eta=3,6 derivative matrix may be singular on the root bracket")
        trace_lower, trace_upper = self.normalized_trace_determinant.as_interval()
        if trace_lower <= 0 <= trace_upper:
            raise ValueError("the B230 trace determinant contains zero")
        _, source_upper = self.normalized_source_span_determinant_for_h_equals_one.as_interval()
        if source_upper >= 0:
            raise ValueError("the B230 source-span determinant is not strictly negative")
        return self


class SourceSpanTruthBoundary(_B230Model):
    adjacent_system: Literal[
        "A*Yprime+C*Y=0_with_A=[[S,Q],[Q,S]]_and_C=[[4Sprime,(5/2)Qprime],[-2Qprime,-5Sprime]]"
    ]
    flow_matrix: Literal["M=-A^-1*C_where_S^2-Q^2_is_nonzero"]
    fundamental_solutions: Literal[
        "the_two_columns_of_the_unique_Phi_satisfying_Phi_prime=M*Phi_and_Phi(z0)=I"
    ]
    scalar_constraint: Literal["L0*Y=h*F_with_F=-(2/3)*(S*(1-2*Q^2))prime"]
    covariant_rows: Literal["L_(n+1)=L_n_prime+L_n*M"]
    incompatibility_test: Literal["det([[L0,F],[L1,Fprime],[L2,Fsecond]])_at_z0_is_nonzero"]
    point_layer_fixed_parameter_local_incompatibility_proved: Literal[True]
    open_parameter_neighborhood_persistence_proved: Literal[True]
    uniform_delta_or_amplitude_split_result_proved: Literal[False]
    finite_width_profilewise_persistence_proved: Literal[True]
    finite_width_uniform_numeric_threshold_proved: Literal[False]
    global_periodic_or_monodromy_result_proved: Literal[False]
    remaining_shells_closed: Literal[False]
    stationary_root_constructed: Literal[False]
    trajectory_controlled: Literal[False]
    regularity_theorem_proved: Literal[False]
    clay_problem_solved: Literal[False]


class B230Mathematics(_B230Model):
    parameters: CanonicalParameterLedger
    phases: tuple[PhaseSourceSpanEvidence, PhaseSourceSpanEvidence]
    truth: SourceSpanTruthBoundary

    @model_validator(mode="after")
    def phase_order_is_exact(self: Self) -> Self:
        if tuple(row.phase for row in self.phases) != (
            "theta0=+pi/4",
            "theta0=-pi/4",
        ):
            raise ValueError("the B230 phase order is incomplete")
        return self


class B230PointLayerSourceSpanCertificate(_B230Model):
    schema_version: Literal["b230-point-layer-source-span-v1"]
    verdict: Literal["CANONICAL_POINT_LAYER_LOCAL_SOURCE_SPAN_INCOMPATIBLE"]
    mathematics: B230Mathematics
    mathematical_sha256: b227.Sha256Digest

    @model_validator(mode="after")
    def digest_reconstructs(self: Self) -> Self:
        observed = hashlib.sha256(self.mathematics.model_dump_json().encode()).hexdigest()
        if observed != self.mathematical_sha256:
            raise ValueError("the B230 mathematical digest does not reconstruct")
        return self


def adjacent_flow_matrix(
    w: ExactScalar,
    q: ExactScalar,
    w_prime: ExactScalar,
    q_prime: ExactScalar,
) -> ExactMatrix:
    determinant = w**2 - q**2
    if determinant == 0:
        raise ValueError("the eta=3,6 derivative matrix is singular")
    return (
        (
            -(4 * w * w_prime + 2 * q * q_prime) / determinant,
            -(Fraction(5, 2) * w * q_prime + 5 * q * w_prime) / determinant,
        ),
        (
            (4 * q * w_prime + 2 * w * q_prime) / determinant,
            (Fraction(5, 2) * q * q_prime + 5 * w * w_prime) / determinant,
        ),
    )


def _constant_jet(value: ExactScalar) -> IntervalJet:
    return [b227._point(value), *(ZERO_INTERVAL for _ in range(JET_ORDER))]


def _jet_from_derivatives(values: tuple[RationalInterval, ...]) -> IntervalJet:
    coefficients = [
        b227._scale(values[index], Fraction(1, factorial(index))) for index in range(len(values))
    ]
    return [*coefficients, *(ZERO_INTERVAL for _ in range(JET_ORDER + 1 - len(values)))]


def _jet_add(left: IntervalJet, right: IntervalJet) -> IntervalJet:
    return [b227._add(left[index], right[index]) for index in range(JET_ORDER + 1)]


def _jet_subtract(left: IntervalJet, right: IntervalJet) -> IntervalJet:
    return [b227._subtract(left[index], right[index]) for index in range(JET_ORDER + 1)]


def _jet_negate(value: IntervalJet) -> IntervalJet:
    return [b227._negate(item) for item in value]


def _jet_scale(value: IntervalJet, scalar: ExactScale) -> IntervalJet:
    return [b227._scale(item, scalar) for item in value]


def _jet_multiply(left: IntervalJet, right: IntervalJet) -> IntervalJet:
    result: IntervalJet = []
    for index in range(JET_ORDER + 1):
        coefficient = ZERO_INTERVAL
        for left_index in range(index + 1):
            coefficient = b227._add(
                coefficient,
                b227._multiply(left[left_index], right[index - left_index]),
            )
        result.append(coefficient)
    return result


def _jet_reciprocal(value: IntervalJet) -> IntervalJet:
    result = [ZERO_INTERVAL for _ in range(JET_ORDER + 1)]
    result[0] = b227._reciprocal(value[0])
    for index in range(1, JET_ORDER + 1):
        convolution = ZERO_INTERVAL
        for value_index in range(1, index + 1):
            convolution = b227._add(
                convolution,
                b227._multiply(value[value_index], result[index - value_index]),
            )
        result[index] = b227._negate(b227._divide(convolution, value[0]))
    return result


def _jet_divide(numerator: IntervalJet, denominator: IntervalJet) -> IntervalJet:
    return _jet_multiply(numerator, _jet_reciprocal(denominator))


def _jet_derivative(value: IntervalJet) -> IntervalJet:
    return [
        *(b227._scale(value[index + 1], index + 1) for index in range(JET_ORDER)),
        ZERO_INTERVAL,
    ]


def _matrix_multiply(left: IntervalJetMatrix, right: IntervalJetMatrix) -> IntervalJetMatrix:
    return (
        (
            _jet_add(
                _jet_multiply(left[0][0], right[0][0]),
                _jet_multiply(left[0][1], right[1][0]),
            ),
            _jet_add(
                _jet_multiply(left[0][0], right[0][1]),
                _jet_multiply(left[0][1], right[1][1]),
            ),
        ),
        (
            _jet_add(
                _jet_multiply(left[1][0], right[0][0]),
                _jet_multiply(left[1][1], right[1][0]),
            ),
            _jet_add(
                _jet_multiply(left[1][0], right[0][1]),
                _jet_multiply(left[1][1], right[1][1]),
            ),
        ),
    )


def _matrix_add(left: IntervalJetMatrix, right: IntervalJetMatrix) -> IntervalJetMatrix:
    return (
        (_jet_add(left[0][0], right[0][0]), _jet_add(left[0][1], right[0][1])),
        (_jet_add(left[1][0], right[1][0]), _jet_add(left[1][1], right[1][1])),
    )


def _row_times_matrix(row: IntervalJetRow, matrix: IntervalJetMatrix) -> IntervalJetRow:
    return (
        _jet_add(
            _jet_multiply(row[0], matrix[0][0]),
            _jet_multiply(row[1], matrix[1][0]),
        ),
        _jet_add(
            _jet_multiply(row[0], matrix[0][1]),
            _jet_multiply(row[1], matrix[1][1]),
        ),
    )


def _covariant_row(row: IntervalJetRow, matrix: IntervalJetMatrix) -> IntervalJetRow:
    product = _row_times_matrix(row, matrix)
    return (
        _jet_add(_jet_derivative(row[0]), product[0]),
        _jet_add(_jet_derivative(row[1]), product[1]),
    )


def _flow_matrix(w: IntervalJet, q: IntervalJet) -> IntervalJetMatrix:
    w_prime = _jet_derivative(w)
    q_prime = _jet_derivative(q)
    determinant = _jet_subtract(_jet_multiply(w, w), _jet_multiply(q, q))
    return (
        (
            _jet_negate(
                _jet_divide(
                    _jet_add(
                        _jet_scale(_jet_multiply(w, w_prime), 4),
                        _jet_scale(_jet_multiply(q, q_prime), 2),
                    ),
                    determinant,
                )
            ),
            _jet_negate(
                _jet_divide(
                    _jet_add(
                        _jet_scale(_jet_multiply(w, q_prime), Fraction(5, 2)),
                        _jet_scale(_jet_multiply(q, w_prime), 5),
                    ),
                    determinant,
                )
            ),
        ),
        (
            _jet_divide(
                _jet_add(
                    _jet_scale(_jet_multiply(q, w_prime), 4),
                    _jet_scale(_jet_multiply(w, q_prime), 2),
                ),
                determinant,
            ),
            _jet_divide(
                _jet_add(
                    _jet_scale(_jet_multiply(q, q_prime), Fraction(5, 2)),
                    _jet_scale(_jet_multiply(w, w_prime), 5),
                ),
                determinant,
            ),
        ),
    )


def _normalized_profile_jets(
    phase: PhaseLabel,
) -> tuple[RationalInterval, IntervalJet, IntervalJet, ExactScalar]:
    pi = b227.pi_interval()
    root = b227._isolate_root(phase, pi)
    q_derivatives = b227._q_derivatives(root, pi)
    theta_derivatives = b227._theta_derivatives(root, pi)
    y_derivatives = (
        ZERO_INTERVAL,
        theta_derivatives[0],
        theta_derivatives[1],
        b227._subtract(theta_derivatives[2], b227._power(theta_derivatives[0], 3)),
        b227._subtract(
            theta_derivatives[3],
            b227._scale(
                b227._multiply(b227._power(theta_derivatives[0], 2), theta_derivatives[1]),
                6,
            ),
        ),
    )
    sigma = Fraction(1) if phase == "theta0=+pi/4" else Fraction(-1)
    w = _jet_scale(_jet_from_derivatives(y_derivatives), sigma)
    q = _jet_scale(_jet_from_derivatives(q_derivatives), AMPLITUDE_RATIO)
    return root, w, q, sigma


def _determinant_two(
    rows: tuple[tuple[RationalInterval, RationalInterval], ...],
) -> RationalInterval:
    return b227._subtract(
        b227._multiply(rows[0][0], rows[1][1]),
        b227._multiply(rows[0][1], rows[1][0]),
    )


def _determinant_three(
    rows: tuple[
        tuple[RationalInterval, RationalInterval, RationalInterval],
        tuple[RationalInterval, RationalInterval, RationalInterval],
        tuple[RationalInterval, RationalInterval, RationalInterval],
    ],
) -> RationalInterval:
    first_minor = b227._subtract(
        b227._multiply(rows[1][1], rows[2][2]),
        b227._multiply(rows[1][2], rows[2][1]),
    )
    second_minor = b227._subtract(
        b227._multiply(rows[1][0], rows[2][2]),
        b227._multiply(rows[1][2], rows[2][0]),
    )
    third_minor = b227._subtract(
        b227._multiply(rows[1][0], rows[2][1]),
        b227._multiply(rows[1][1], rows[2][0]),
    )
    return b227._add(
        b227._subtract(
            b227._multiply(rows[0][0], first_minor),
            b227._multiply(rows[0][1], second_minor),
        ),
        b227._multiply(rows[0][2], third_minor),
    )


def _phase_evidence(phase: PhaseLabel) -> PhaseSourceSpanEvidence:
    root, w, q, sigma = _normalized_profile_jets(phase)
    phase_residual = b227._phase_residual(root, phase, b227.pi_interval())
    residual_radius = max(abs(phase_residual[0]), abs(phase_residual[1]))
    derivative_matrix_determinant_on_bracket = b227._subtract(
        (Fraction(0), residual_radius**2),
        b227._power(q[0], 2),
    )
    matrix = _flow_matrix(w, q)
    matrix_prime: IntervalJetMatrix = (
        (_jet_derivative(matrix[0][0]), _jet_derivative(matrix[0][1])),
        (_jet_derivative(matrix[1][0]), _jet_derivative(matrix[1][1])),
    )
    second_derivative_matrix = _matrix_add(matrix_prime, _matrix_multiply(matrix, matrix))
    w_prime = _jet_derivative(w)
    row_zero: IntervalJetRow = (
        _jet_subtract(
            _jet_subtract(
                _jet_multiply(w, matrix[0][0]),
                _jet_scale(w_prime, 4),
            ),
            _jet_scale(second_derivative_matrix[1][0], BETA_TO_PLANAR_RATIO),
        ),
        _jet_add(
            _jet_multiply(w, matrix[0][1]),
            _jet_scale(
                _jet_subtract(
                    _constant_jet(ELLIPTIC_SHIFT),
                    second_derivative_matrix[1][1],
                ),
                BETA_TO_PLANAR_RATIO,
            ),
        ),
    )
    row_one = _covariant_row(row_zero, matrix)
    row_two = _covariant_row(row_one, matrix)
    normalized_q = _jet_scale(q, 1 / AMPLITUDE_RATIO)
    response_factor = _jet_subtract(
        _constant_jet(Fraction(1)),
        _jet_scale(
            _jet_multiply(normalized_q, normalized_q),
            2 * AMPLITUDE_RATIO**2,
        ),
    )
    y = _jet_scale(w, sigma)
    source = _jet_scale(
        _jet_derivative(_jet_multiply(y, response_factor)),
        -Fraction(2, 3) * sigma,
    )
    source_prime = _jet_derivative(source)
    source_second = _jet_derivative(source_prime)
    trace_rows = (
        (row_zero[0][0], row_zero[1][0]),
        (row_one[0][0], row_one[1][0]),
    )
    source_span_rows = (
        (row_zero[0][0], row_zero[1][0], source[0]),
        (row_one[0][0], row_one[1][0], source_prime[0]),
        (row_two[0][0], row_two[1][0], source_second[0]),
    )
    return PhaseSourceSpanEvidence(
        phase=phase,
        root=b227.RationalIntervalEvidence.from_interval(root),
        normalized_derivative_matrix_determinant_on_root_bracket=(
            b227.RationalIntervalEvidence.from_interval(derivative_matrix_determinant_on_bracket)
        ),
        normalized_trace_determinant=b227.RationalIntervalEvidence.from_interval(
            _determinant_two(trace_rows)
        ),
        normalized_source_span_determinant_for_h_equals_one=(
            b227.RationalIntervalEvidence.from_interval(_determinant_three(source_span_rows))
        ),
        physical_trace_determinant_scaling="B^2_times_normalized_trace_determinant",
        physical_source_span_determinant_scaling=(
            "h*B^3_times_normalized_source_span_determinant_for_h_equals_one"
        ),
    )


def _exact(value: ExactScalar) -> b227.ExactRational:
    return b227.ExactRational.from_fraction(value)


def _mathematical_digest(mathematics: B230Mathematics) -> b227.Sha256Digest:
    return hashlib.sha256(mathematics.model_dump_json().encode()).hexdigest()


def build_b230_point_layer_source_span_certificate() -> B230PointLayerSourceSpanCertificate:
    mathematics = B230Mathematics(
        parameters=CanonicalParameterLedger(
            delta=_exact(DELTA),
            planar_amplitude=_exact(PLANAR_AMPLITUDE),
            low_response_amplitude=_exact(LOW_RESPONSE_AMPLITUDE),
            beta=_exact(BETA),
            amplitude_ratio=_exact(AMPLITUDE_RATIO),
            beta_to_planar_ratio=_exact(BETA_TO_PLANAR_RATIO),
            spectral_value=_exact(SPECTRAL_VALUE),
            elliptic_shift=_exact(ELLIPTIC_SHIFT),
            streamwise_source_amplitude="every_h_not_equal_to_zero",
        ),
        phases=(
            _phase_evidence("theta0=+pi/4"),
            _phase_evidence("theta0=-pi/4"),
        ),
        truth=SourceSpanTruthBoundary(
            adjacent_system=(
                "A*Yprime+C*Y=0_with_A=[[S,Q],[Q,S]]_and_C=[[4Sprime,(5/2)Qprime],[-2Qprime,-5Sprime]]"
            ),
            flow_matrix="M=-A^-1*C_where_S^2-Q^2_is_nonzero",
            fundamental_solutions=(
                "the_two_columns_of_the_unique_Phi_satisfying_Phi_prime=M*Phi_and_Phi(z0)=I"
            ),
            scalar_constraint="L0*Y=h*F_with_F=-(2/3)*(S*(1-2*Q^2))prime",
            covariant_rows="L_(n+1)=L_n_prime+L_n*M",
            incompatibility_test=("det([[L0,F],[L1,Fprime],[L2,Fsecond]])_at_z0_is_nonzero"),
            point_layer_fixed_parameter_local_incompatibility_proved=True,
            open_parameter_neighborhood_persistence_proved=True,
            uniform_delta_or_amplitude_split_result_proved=False,
            finite_width_profilewise_persistence_proved=True,
            finite_width_uniform_numeric_threshold_proved=False,
            global_periodic_or_monodromy_result_proved=False,
            remaining_shells_closed=False,
            stationary_root_constructed=False,
            trajectory_controlled=False,
            regularity_theorem_proved=False,
            clay_problem_solved=False,
        ),
    )
    return B230PointLayerSourceSpanCertificate(
        schema_version="b230-point-layer-source-span-v1",
        verdict=VERDICT,
        mathematics=mathematics,
        mathematical_sha256=_mathematical_digest(mathematics),
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the exact B230 point-layer certificate.")
    parser.add_argument("output", type=Path)
    arguments = parser.parse_args()
    certificate = build_b230_point_layer_source_span_certificate()
    arguments.output.write_text(certificate.model_dump_json(indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
