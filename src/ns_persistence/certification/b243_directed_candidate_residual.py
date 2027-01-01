from __future__ import annotations

import argparse
import hashlib
import logging
from fractions import Fraction
from functools import cache
from math import isqrt
from pathlib import Path
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.certification import b227_point_layer_resonance as b227
from ns_persistence.certification import b239_analytic_vertical_tail as b239
from ns_persistence.certification import b242_retained_grid_operator_enclosure as b242
from ns_persistence.experiments import b234_heat_layer_adjoint_scout as b234
from ns_persistence.experiments import b241_vertical_extension_falsifier as b241
from ns_persistence.types import Sha256Digest

type ComponentLabel = Literal["interior", "horizontal_exterior", "vertical_exterior", "total"]
type DerivedEnergyLabel = Literal[
    "exterior",
    "horizontal_shell_1",
    "horizontal_shell_2",
    "horizontal_shell_3",
    "nyquist_edge_exterior",
]
type EnergyLabel = ComponentLabel | DerivedEnergyLabel
type EnergyAccumulator = dict[EnergyLabel, list[int]]
type CandidateCoefficientRows = dict[int, tuple[b242.FixedComplexInterval, ...]]
type PhysicalFields = tuple[
    tuple[b242.FixedComplexInterval, ...],
    tuple[b242.FixedComplexInterval, ...],
]

PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
FiniteFloat = Annotated[float, Strict(), Field(allow_inf_nan=False)]

MAXIMUM_Y_FREQUENCY: Literal[17] = 17
MAXIMUM_Z_FREQUENCY: Literal[224] = 224
MAXIMUM_OUTPUT_Y_FREQUENCY: Literal[20] = 20
CANDIDATE_COEFFICIENT_COUNT: Literal[15_714] = 15_714
CANDIDATE_NONZERO_COEFFICIENT_COUNT: Literal[15_266] = 15_266
INVERSE_TRANSFORM_COUNT: Literal[76] = 76
FORWARD_TRANSFORM_COUNT: Literal[41] = 41
SQUARE_ROOT_SCALE: int = 10**24
OUTSIDE_GRID_DISPLAY_BOUND = Fraction(1, 10**148)
NYQUIST_EDGE_START: Literal[4032] = 4032

B227_SOURCE_SHA256: Sha256Digest = (
    "752573e8b3be58e5105b30e08fb7461074fa13e063258a3c65db26593048eec0"
)
B234_SOURCE_SHA256: Sha256Digest = (
    "65becf1463a54ab27080e75ab26fedaf5f1dc4a0794ccd5d1adbfbec231c90b0"
)
B235_SOURCE_SHA256: Sha256Digest = (
    "3630f8b00a4b3d1598cac7f2cd320dbfc8552ba730bf3ac6e49105d325e48f3c"
)
B239_SOURCE_SHA256: Sha256Digest = (
    "d25fc8e94829acd15a1e0d2f8c746eb6c09c6ec30e52c0e693b6ab8aa795f1d5"
)
B241_COMMIT: Literal["0154275944c9d624c0e1ebad902baf20d2a91019"] = (
    "0154275944c9d624c0e1ebad902baf20d2a91019"
)
B241_REPORT_SHA256: Sha256Digest = (
    "0dc22971a511a930bc458448619ba4742eef3e94319083cb13d1e6e9a621227f"
)
B241_SOURCE_SHA256: Sha256Digest = (
    "486ea0332c981b2a280ef50818a2ac74001443913985a5b6201daa7c987868bb"
)
B241_PAYLOAD_SHA256: Sha256Digest = (
    "875b4ed815762562079e2f050386b550bf02e2abf68ee0c2df59f43a47b35eb3"
)
B241_FINAL_ROW_SHA256: Sha256Digest = (
    "06ece88b134c041085ecdd9385f558a100326c24c09ecd4af33058e9b958b9bc"
)
B241_SOURCE_CANDIDATE_SHA256: Sha256Digest = (
    "fb1571e416ab53365f7c2d7deff2fd9d36d9996247e27065edc3f0b1527c418b"
)
B242_COMMIT: Literal["d0d01336629050d5804d5373361f8f4242a054da"] = (
    "d0d01336629050d5804d5373361f8f4242a054da"
)
B242_SOURCE_SHA256: Sha256Digest = (
    "888bd8a602608ea0172f6116c59d45741e82031160c521e6e2a7152ebafd7db4"
)
B242_REPORT_SHA256: Sha256Digest = (
    "ea5558cb0ce9e56ae7fde6ebf0460b02fefbc2ad218d9bfd6c74392a3bb04ee7"
)
B242_PAYLOAD_SHA256: Sha256Digest = (
    "2543e9d5a24860e74d0992bd6bc14a836678c59f19fba98d9910cabdecf6bef5"
)
CANDIDATE_DYADIC_LEDGER_SHA256: Sha256Digest = (
    "7ca4a7a340e778e71372f7596f41c459902cccb934931716058eaa18e78d3b64"
)

VERDICT: Literal["ONE_DYADIC_CANDIDATE_FULL_ANALYTIC_RESIDUAL_POSITIVE_CERTIFIED"] = (
    "ONE_DYADIC_CANDIDATE_FULL_ANALYTIC_RESIDUAL_POSITIVE_CERTIFIED"
)
LOGGER = logging.getLogger(__name__)
ROOT = Path(__file__).resolve().parents[3]
B241_REPORT_PATH = ROOT / "research/runs/b241-vertical-extension-falsifier/b241-report.json"
ZERO: b242.FixedComplexInterval = ((0, 0), (0, 0))


class _B243Model(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        validate_default=True,
        revalidate_instances="always",
    )


class DependencyLedger(_B243Model):
    b227_source_sha256: Sha256Digest
    b234_source_sha256: Sha256Digest
    b235_source_sha256: Sha256Digest
    b239_source_sha256: Sha256Digest
    b241_commit: Literal["0154275944c9d624c0e1ebad902baf20d2a91019"]
    b241_source_sha256: Sha256Digest
    b241_report_sha256: Sha256Digest
    b241_payload_sha256: Sha256Digest
    b241_final_row_sha256: Sha256Digest
    b241_source_candidate_sha256: Sha256Digest
    b242_commit: Literal["d0d01336629050d5804d5373361f8f4242a054da"]
    b242_source_sha256: Sha256Digest
    b242_report_sha256: Sha256Digest
    b242_payload_sha256: Sha256Digest

    @model_validator(mode="after")
    def sealed_dependencies_match_runtime(self: Self) -> Self:
        observed = (
            self.b227_source_sha256,
            self.b234_source_sha256,
            self.b235_source_sha256,
            self.b239_source_sha256,
            self.b241_commit,
            self.b241_source_sha256,
            self.b241_report_sha256,
            self.b241_payload_sha256,
            self.b241_final_row_sha256,
            self.b241_source_candidate_sha256,
            self.b242_commit,
            self.b242_source_sha256,
            self.b242_report_sha256,
            self.b242_payload_sha256,
        )
        expected = (
            B227_SOURCE_SHA256,
            B234_SOURCE_SHA256,
            B235_SOURCE_SHA256,
            B239_SOURCE_SHA256,
            B241_COMMIT,
            B241_SOURCE_SHA256,
            B241_REPORT_SHA256,
            B241_PAYLOAD_SHA256,
            B241_FINAL_ROW_SHA256,
            B241_SOURCE_CANDIDATE_SHA256,
            B242_COMMIT,
            B242_SOURCE_SHA256,
            B242_REPORT_SHA256,
            B242_PAYLOAD_SHA256,
        )
        if observed != expected:
            raise ValueError("the B243 sealed dependency identities drifted")
        runtime = (
            _sha256(ROOT / "src/ns_persistence/certification/b227_point_layer_resonance.py"),
            _sha256(ROOT / "src/ns_persistence/experiments/b234_heat_layer_adjoint_scout.py"),
            _sha256(ROOT / "src/ns_persistence/experiments/b235_separated_near_null_residual.py"),
            _sha256(ROOT / "src/ns_persistence/certification/b239_analytic_vertical_tail.py"),
            _sha256(ROOT / "src/ns_persistence/experiments/b241_vertical_extension_falsifier.py"),
            _sha256(B241_REPORT_PATH),
            _sha256(
                ROOT / "src/ns_persistence/certification/b242_retained_grid_operator_enclosure.py"
            ),
            _sha256(
                ROOT / "research/runs/b242-retained-grid-operator-enclosure/b242-certificate.json"
            ),
        )
        if runtime != (
            self.b227_source_sha256,
            self.b234_source_sha256,
            self.b235_source_sha256,
            self.b239_source_sha256,
            self.b241_source_sha256,
            self.b241_report_sha256,
            self.b242_source_sha256,
            self.b242_report_sha256,
        ):
            raise ValueError("the B243 runtime dependency bytes drifted")
        return self


class ArithmeticLedger(_B243Model):
    endpoint_type: Literal["signed_integer_fixed_point_intervals"]
    fixed_scale_exponent: Literal[30]
    vertical_grid: Literal[8192]
    fft_stages: Literal[13]
    inverse_transform_count: Literal[76]
    forward_transform_count: Literal[41]
    inverse_normalization: Literal["unnormalized_ifft_times_8192"]
    forward_normalization: Literal["divide_each_radix2_butterfly_by_2"]
    root_method: Literal["B242_directed_recurrence_from_exact_B227_pi_enclosure"]
    input_binary64_values_treated_as_exact_dyadics: Literal[True]
    rational_transport_multipliers_outward_enclosed: Literal[True]
    numpy_fft_or_transcendental_accuracy_assumed: Literal[False]


class CandidateLedger(_B243Model):
    source_cutoff: Literal["B241_Ny17_Nz224_final_row"]
    source_candidate_sha256: Sha256Digest
    exact_dyadic_ledger_sha256: Sha256Digest
    coefficient_count: Literal[15_714]
    nonzero_coefficient_count: Literal[15_266]
    exact_norm_squared: b227.ExactRational
    norm_lower: b227.ExactRational
    norm_upper: b227.ExactRational
    comparison_only_reported_binary64_norm: FiniteFloat

    @model_validator(mode="after")
    def exact_candidate_reconstructs(self: Self) -> Self:
        _, norm_squared, digest, nonzero_count = candidate_rows()
        if self.source_candidate_sha256 != B241_SOURCE_CANDIDATE_SHA256:
            raise ValueError("the B243 sealed source-candidate digest drifted")
        if (
            self.exact_dyadic_ledger_sha256 != CANDIDATE_DYADIC_LEDGER_SHA256
            or digest != CANDIDATE_DYADIC_LEDGER_SHA256
        ):
            raise ValueError("the B243 exact-dyadic candidate digest drifted")
        if self.nonzero_coefficient_count != nonzero_count:
            raise ValueError("the B243 nonzero candidate census drifted")
        if self.exact_norm_squared.as_fraction() != norm_squared:
            raise ValueError("the B243 exact candidate norm squared drifted")
        lower, upper = rational_sqrt_bounds(norm_squared)
        if (self.norm_lower.as_fraction(), self.norm_upper.as_fraction()) != (lower, upper):
            raise ValueError("the B243 candidate norm enclosure drifted")
        if self.comparison_only_reported_binary64_norm != 1.0710614334404966:
            raise ValueError("the B243 comparison-only reported norm drifted")
        return self


class ResidualComponentEvidence(_B243Model):
    component: ComponentLabel
    coefficient_count: PositiveInteger
    squared_normalized_lower: b227.ExactRational
    squared_normalized_upper: b227.ExactRational
    normalized_lower: b227.ExactRational
    normalized_upper: b227.ExactRational

    @model_validator(mode="after")
    def square_root_bounds_reconstruct(self: Self) -> Self:
        squared_lower = self.squared_normalized_lower.as_fraction()
        squared_upper = self.squared_normalized_upper.as_fraction()
        if not 0 <= squared_lower <= squared_upper:
            raise ValueError("a B243 component squared interval is invalid")
        lower = rational_sqrt_bounds(squared_lower)[0]
        upper = rational_sqrt_bounds(squared_upper)[1]
        if (self.normalized_lower.as_fraction(), self.normalized_upper.as_fraction()) != (
            lower,
            upper,
        ):
            raise ValueError("a B243 component square-root enclosure drifted")
        return self


class SquaredEnergyEvidence(_B243Model):
    energy: DerivedEnergyLabel
    coefficient_count: PositiveInteger
    squared_normalized_lower: b227.ExactRational
    squared_normalized_upper: b227.ExactRational

    @model_validator(mode="after")
    def energy_interval_is_ordered(self: Self) -> Self:
        lower = self.squared_normalized_lower.as_fraction()
        upper = self.squared_normalized_upper.as_fraction()
        if not 0 <= lower <= upper:
            raise ValueError("a B243 derived squared-energy interval is invalid")
        return self


class DerivedResidualDiagnostics(_B243Model):
    exterior: SquaredEnergyEvidence
    horizontal_shells: tuple[
        SquaredEnergyEvidence,
        SquaredEnergyEvidence,
        SquaredEnergyEvidence,
    ]
    nyquist_edge_exterior: SquaredEnergyEvidence
    nyquist_edge_exterior_fraction_lower: b227.ExactRational
    nyquist_edge_exterior_fraction_upper: b227.ExactRational

    @model_validator(mode="after")
    def derived_partitions_reconstruct(self: Self) -> Self:
        if self.exterior.energy != "exterior" or self.exterior.coefficient_count != 320_157:
            raise ValueError("the B243 exterior energy census drifted")
        if tuple(row.energy for row in self.horizontal_shells) != (
            "horizontal_shell_1",
            "horizontal_shell_2",
            "horizontal_shell_3",
        ):
            raise ValueError("the B243 horizontal-shell order drifted")
        if any(row.coefficient_count != 16_384 for row in self.horizontal_shells):
            raise ValueError("the B243 horizontal-shell census drifted")
        edge = self.nyquist_edge_exterior
        if edge.energy != "nyquist_edge_exterior" or edge.coefficient_count != 5_289:
            raise ValueError("the B243 Nyquist-edge census drifted")
        exterior_lower = self.exterior.squared_normalized_lower.as_fraction()
        exterior_upper = self.exterior.squared_normalized_upper.as_fraction()
        if exterior_lower <= 0:
            raise ValueError("the B243 exterior lower energy must be positive")
        expected_fraction_lower = edge.squared_normalized_lower.as_fraction() / exterior_upper
        expected_fraction_upper = edge.squared_normalized_upper.as_fraction() / exterior_lower
        if self.nyquist_edge_exterior_fraction_lower.as_fraction() != (expected_fraction_lower):
            raise ValueError("the B243 Nyquist-edge lower energy fraction drifted")
        if self.nyquist_edge_exterior_fraction_upper.as_fraction() != (expected_fraction_upper):
            raise ValueError("the B243 Nyquist-edge upper energy fraction drifted")
        return self


class DirectedActionEvidence(_B243Model):
    action_interval_sha256: Sha256Digest
    maximum_output_interval_width: b227.ExactRational
    normalized_residual_interval_width: b227.ExactRational
    mean_mode_modulus_upper: b227.ExactRational
    components: tuple[
        ResidualComponentEvidence,
        ResidualComponentEvidence,
        ResidualComponentEvidence,
        ResidualComponentEvidence,
    ]
    diagnostics: DerivedResidualDiagnostics

    @model_validator(mode="after")
    def component_partition_reconstructs(self: Self) -> Self:
        if tuple(row.component for row in self.components) != (
            "interior",
            "horizontal_exterior",
            "vertical_exterior",
            "total",
        ):
            raise ValueError("the B243 residual component order drifted")
        if tuple(row.coefficient_count for row in self.components) != (
            15_714,
            49_152,
            271_005,
            335_871,
        ):
            raise ValueError("the B243 residual component census drifted")
        interior, horizontal, vertical, total = self.components
        lower_sum = sum(
            (
                interior.squared_normalized_lower.as_fraction(),
                horizontal.squared_normalized_lower.as_fraction(),
                vertical.squared_normalized_lower.as_fraction(),
            ),
            start=Fraction(),
        )
        upper_sum = sum(
            (
                interior.squared_normalized_upper.as_fraction(),
                horizontal.squared_normalized_upper.as_fraction(),
                vertical.squared_normalized_upper.as_fraction(),
            ),
            start=Fraction(),
        )
        if total.squared_normalized_lower.as_fraction() != lower_sum:
            raise ValueError("the B243 lower residual Pythagorean partition drifted")
        if total.squared_normalized_upper.as_fraction() != upper_sum:
            raise ValueError("the B243 upper residual Pythagorean partition drifted")
        exterior = self.diagnostics.exterior
        exterior_lower = sum(
            (
                horizontal.squared_normalized_lower.as_fraction(),
                vertical.squared_normalized_lower.as_fraction(),
            ),
            start=Fraction(),
        )
        exterior_upper = sum(
            (
                horizontal.squared_normalized_upper.as_fraction(),
                vertical.squared_normalized_upper.as_fraction(),
            ),
            start=Fraction(),
        )
        if exterior.squared_normalized_lower.as_fraction() != exterior_lower:
            raise ValueError("the B243 lower exterior partition drifted")
        if exterior.squared_normalized_upper.as_fraction() != exterior_upper:
            raise ValueError("the B243 upper exterior partition drifted")
        shell_lower = sum(
            (
                row.squared_normalized_lower.as_fraction()
                for row in self.diagnostics.horizontal_shells
            ),
            start=Fraction(),
        )
        shell_upper = sum(
            (
                row.squared_normalized_upper.as_fraction()
                for row in self.diagnostics.horizontal_shells
            ),
            start=Fraction(),
        )
        if horizontal.squared_normalized_lower.as_fraction() != shell_lower:
            raise ValueError("the B243 lower horizontal-shell partition drifted")
        if horizontal.squared_normalized_upper.as_fraction() != shell_upper:
            raise ValueError("the B243 upper horizontal-shell partition drifted")
        residual_width = total.normalized_upper.as_fraction() - total.normalized_lower.as_fraction()
        if self.normalized_residual_interval_width.as_fraction() != residual_width:
            raise ValueError("the B243 normalized residual interval width drifted")
        if residual_width >= Fraction(1, 10**10):
            raise ValueError("the B243 normalized residual interval is inconclusive")
        return self


class FullAnalyticResidualEnclosure(_B243Model):
    cyclic_residual_lower: b227.ExactRational
    cyclic_residual_upper: b227.ExactRational
    b242_retained_operator_upper: b227.ExactRational
    b239_exact_outside_grid_bound_sha256: Sha256Digest
    outside_grid_upper: b227.ExactRational
    full_analytic_residual_lower: b227.ExactRational
    full_analytic_residual_upper: b227.ExactRational
    lower_bound_strictly_positive: Literal[True]

    @model_validator(mode="after")
    def analytic_triangle_and_orthogonality_reconstruct(self: Self) -> Self:
        if self.b242_retained_operator_upper.as_fraction() != b242_operator_upper():
            raise ValueError("the B243 imported B242 operator bound drifted")
        tail = b239.normalized_vertical_tail_upper_for_support(
            MAXIMUM_Y_FREQUENCY,
            MAXIMUM_Z_FREQUENCY,
        )
        if self.b239_exact_outside_grid_bound_sha256 != b241._fraction_digest(tail):
            raise ValueError("the B243 exact outside-grid tail digest drifted")
        if self.outside_grid_upper.as_fraction() != OUTSIDE_GRID_DISPLAY_BOUND:
            raise ValueError("the B243 outside-grid display bound drifted")
        if tail >= self.outside_grid_upper.as_fraction():
            raise ValueError("the B243 outside-grid display bound did not close")
        epsilon = self.b242_retained_operator_upper.as_fraction()
        cyclic_lower = self.cyclic_residual_lower.as_fraction()
        cyclic_upper = self.cyclic_residual_upper.as_fraction()
        expected_lower = max(Fraction(), cyclic_lower - epsilon)
        retained_upper = cyclic_upper + epsilon
        expected_upper = rational_sqrt_bounds(retained_upper**2 + OUTSIDE_GRID_DISPLAY_BOUND**2)[1]
        if self.full_analytic_residual_lower.as_fraction() != expected_lower:
            raise ValueError("the B243 full analytic lower bound drifted")
        if self.full_analytic_residual_upper.as_fraction() != expected_upper:
            raise ValueError("the B243 full analytic upper bound drifted")
        if expected_lower <= 0:
            raise ValueError("the B243 one-candidate nonzero residual gate did not close")
        if expected_lower <= Fraction(1, 10**4):
            raise ValueError("the B243 one-candidate lower theorem gate did not close")
        if expected_upper >= Fraction(13, 10**5):
            raise ValueError("the B243 one-candidate upper theorem gate did not close")
        return self


class TruthBoundary(_B243Model):
    exact_dyadic_b241_candidate_norm_certified: Literal[True]
    exact_algebraic_cyclic_candidate_action_enclosed: Literal[True]
    b241_binary64_fft_scalar_used_as_certificate_premise: Literal[False]
    full_infinite_profile_residual_for_one_dyadic_candidate_enclosed: Literal[True]
    this_exact_dyadic_candidate_proved_not_in_adjoint_kernel: Literal[True]
    lower_bound_uniform_over_other_vectors: Literal[False]
    adjoint_kernel_absent: Literal[False]
    normalized_cofinal_sequence_constructed: Literal[False]
    external_source_compatibility_decided: Literal[False]
    stationary_root_constructed: Literal[False]
    trajectory_controlled: Literal[False]
    navier_stokes_regularity_proved: Literal[False]
    clay_problem_solved: Literal[False]
    literature_novelty_claimed: Literal[False]


class B243Payload(_B243Model):
    dependencies: DependencyLedger
    arithmetic: ArithmeticLedger
    candidate: CandidateLedger
    action: DirectedActionEvidence
    analytic: FullAnalyticResidualEnclosure
    truth: TruthBoundary

    @model_validator(mode="after")
    def directed_evidence_replays(self: Self) -> Self:
        if self.action != directed_action_evidence():
            raise ValueError("the B243 directed action evidence does not replay")
        total = self.action.components[-1]
        if self.analytic.cyclic_residual_lower.as_fraction() != (
            total.normalized_lower.as_fraction()
        ):
            raise ValueError("the B243 cyclic residual lower bridge drifted")
        if self.analytic.cyclic_residual_upper.as_fraction() != (
            total.normalized_upper.as_fraction()
        ):
            raise ValueError("the B243 cyclic residual upper bridge drifted")
        return self


class B243DirectedCandidateResidualReport(_B243Model):
    schema_version: Literal["b243-directed-candidate-residual-v1"]
    verdict: Literal["ONE_DYADIC_CANDIDATE_FULL_ANALYTIC_RESIDUAL_POSITIVE_CERTIFIED"]
    payload: B243Payload
    payload_sha256: Sha256Digest

    @model_validator(mode="after")
    def digest_reconstructs(self: Self) -> Self:
        observed = hashlib.sha256(self.payload.model_dump_json().encode()).hexdigest()
        if observed != self.payload_sha256:
            raise ValueError("the B243 report digest does not reconstruct")
        return self


def _sha256(path: Path) -> Sha256Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rational_sqrt_bounds(value: Fraction) -> tuple[Fraction, Fraction]:
    if value < 0:
        raise ValueError("a rational square root requires a nonnegative input")
    scaled_floor = value.numerator * SQUARE_ROOT_SCALE**2 // value.denominator
    lower_integer = isqrt(scaled_floor)
    lower = Fraction(lower_integer, SQUARE_ROOT_SCALE)
    if lower**2 == value:
        return lower, lower
    return lower, Fraction(lower_integer + 1, SQUARE_ROOT_SCALE)


def exact_complex(value: complex) -> b242.FixedComplexInterval:
    return (
        b242._point_fraction(Fraction.from_float(float(value.real))),
        b242._point_fraction(Fraction.from_float(float(value.imag))),
    )


def add_complex(
    left: b242.FixedComplexInterval,
    right: b242.FixedComplexInterval,
) -> b242.FixedComplexInterval:
    return b242._add(left[0], right[0]), b242._add(left[1], right[1])


def subtract_complex(
    left: b242.FixedComplexInterval,
    right: b242.FixedComplexInterval,
) -> b242.FixedComplexInterval:
    return b242._subtract(left[0], right[0]), b242._subtract(left[1], right[1])


def multiply_complex_rational(
    value: b242.FixedComplexInterval,
    scalar: Fraction,
) -> b242.FixedComplexInterval:
    scalar_interval = b242._point_fraction(scalar)
    return (
        b242._multiply(value[0], scalar_interval),
        b242._multiply(value[1], scalar_interval),
    )


def derivative_coefficient(
    value: b242.FixedComplexInterval,
    frequency: int,
) -> b242.FixedComplexInterval:
    return (
        b242._multiply_integer(b242._negate(value[1]), frequency),
        b242._multiply_integer(value[0], frequency),
    )


def directed_fft(
    samples: tuple[b242.FixedComplexInterval, ...],
    roots: b242.RootTable,
    inverse: bool,
    normalized: bool,
) -> tuple[b242.FixedComplexInterval, ...]:
    values: list[b242.FixedComplexInterval] = [ZERO for _ in range(b242.VERTICAL_GRID)]
    for index, sample in enumerate(samples):
        values[b242._bit_reverse(index, b242.FFT_STAGES)] = sample
    length = 2
    while length <= b242.VERTICAL_GRID:
        half = length // 2
        root_step = b242.VERTICAL_GRID // length
        for start in range(0, b242.VERTICAL_GRID, length):
            for offset in range(half):
                cosine, sine = roots[offset * root_step]
                twiddle = (cosine, sine if inverse else b242._negate(sine))
                odd = b242._complex_multiply(
                    twiddle,
                    values[start + offset + half],
                )
                even = values[start + offset]
                positive = add_complex(even, odd)
                negative = subtract_complex(even, odd)
                if normalized:
                    positive = (
                        b242._divide_integer(positive[0], 2),
                        b242._divide_integer(positive[1], 2),
                    )
                    negative = (
                        b242._divide_integer(negative[0], 2),
                        b242._divide_integer(negative[1], 2),
                    )
                values[start + offset] = positive
                values[start + offset + half] = negative
        length *= 2
    return tuple(values)


def inverse_fields(
    coefficients: tuple[b242.FixedComplexInterval, ...],
    roots: b242.RootTable,
) -> PhysicalFields:
    frequencies = tuple(
        index if index < b242.VERTICAL_GRID // 2 else index - b242.VERTICAL_GRID
        for index in range(b242.VERTICAL_GRID)
    )
    derivative = tuple(
        derivative_coefficient(value, frequency)
        for value, frequency in zip(coefficients, frequencies, strict=True)
    )
    return (
        directed_fft(coefficients, roots, inverse=True, normalized=False),
        directed_fft(derivative, roots, inverse=True, normalized=False),
    )


@cache
def b241_report() -> b241.B241VerticalExtensionFalsifierReport:
    report = b241.B241VerticalExtensionFalsifierReport.model_validate_json(
        B241_REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )
    if report.payload_sha256 != B241_PAYLOAD_SHA256:
        raise ValueError("B243 requires the sealed B241 payload")
    return report


@cache
def b242_report() -> b242.B242RetainedGridOperatorEnclosureReport:
    path = ROOT / "research/runs/b242-retained-grid-operator-enclosure/b242-certificate.json"
    report = b242.B242RetainedGridOperatorEnclosureReport.model_validate_json(
        path.read_text(encoding="utf-8"),
        strict=True,
    )
    if report.payload_sha256 != B242_PAYLOAD_SHA256:
        raise ValueError("B243 requires the sealed B242 payload")
    return report


@cache
def candidate_rows() -> tuple[CandidateCoefficientRows, Fraction, Sha256Digest, int]:
    matches = tuple(
        row
        for row in b241_report().payload.cutoffs
        if (row.maximum_y_frequency, row.maximum_z_frequency)
        == (MAXIMUM_Y_FREQUENCY, MAXIMUM_Z_FREQUENCY)
    )
    if len(matches) != 1:
        raise ValueError("B243 requires exactly one B241 Ny=17, Nz=224 row")
    final_row = matches[0]
    if b241._row_digest(final_row) != B241_FINAL_ROW_SHA256:
        raise ValueError("the B243 sealed B241 final-row digest drifted")
    candidate = final_row.candidate
    source_digest = hashlib.sha256(candidate.model_dump_json().encode()).hexdigest()
    if source_digest != B241_SOURCE_CANDIDATE_SHA256:
        raise ValueError("the B243 sealed B241 source-candidate digest drifted")
    rows: dict[int, list[b242.FixedComplexInterval]] = {
        frequency: [ZERO for _ in range(b242.VERTICAL_GRID)]
        for frequency in range(-MAXIMUM_Y_FREQUENCY, MAXIMUM_Y_FREQUENCY + 1)
    }
    norm_squared = Fraction()
    digest = hashlib.sha256()
    nonzero_count = 0
    coefficients = (*candidate.low_coefficients, *candidate.high_coefficients)
    for coefficient in coefficients:
        value = complex(coefficient.real, coefficient.imaginary)
        rows[coefficient.y_frequency][coefficient.z_frequency % b242.VERTICAL_GRID] = exact_complex(
            value
        )
        norm_squared += Fraction.from_float(coefficient.real) ** 2
        norm_squared += Fraction.from_float(coefficient.imaginary) ** 2
        nonzero_count += int(value != 0j)
        digest.update(
            (
                f"{coefficient.y_frequency},{coefficient.z_frequency},"
                f"{coefficient.real.hex()},{coefficient.imaginary.hex()}\n"
            ).encode()
        )
    if len(coefficients) != CANDIDATE_COEFFICIENT_COUNT:
        raise ArithmeticError("the B243 candidate coefficient census drifted")
    if nonzero_count != CANDIDATE_NONZERO_COEFFICIENT_COUNT:
        raise ArithmeticError("the B243 nonzero candidate coefficient census drifted")
    return (
        {frequency: tuple(values) for frequency, values in rows.items()},
        norm_squared,
        digest.hexdigest(),
        nonzero_count,
    )


def profile_fields(roots: b242.RootTable) -> dict[int, PhysicalFields]:
    binary = b242._binary_profile()
    result: dict[int, PhysicalFields] = {}
    for shift in (1, 2, 3):
        coefficients = tuple(exact_complex(value) for value in binary.coefficients[shift])
        result[shift] = inverse_fields(coefficients, roots)
    return result


def component_label(output_y: int, output_z: int) -> ComponentLabel:
    if abs(output_y) > MAXIMUM_Y_FREQUENCY:
        return "horizontal_exterior"
    if abs(output_z) > MAXIMUM_Z_FREQUENCY:
        return "vertical_exterior"
    return "interior"


def modulus_square_integer_bounds(value: b242.FixedComplexInterval) -> tuple[int, int]:
    real_lower = 0 if value[0][0] <= 0 <= value[0][1] else min(abs(value[0][0]), abs(value[0][1]))
    imaginary_lower = (
        0 if value[1][0] <= 0 <= value[1][1] else min(abs(value[1][0]), abs(value[1][1]))
    )
    real_upper = max(abs(value[0][0]), abs(value[0][1]))
    imaginary_upper = max(abs(value[1][0]), abs(value[1][1]))
    return (
        real_lower**2 + imaginary_lower**2,
        real_upper**2 + imaginary_upper**2,
    )


def component_evidence(
    component: ComponentLabel,
    accumulator: list[int],
    norm_squared: Fraction,
) -> ResidualComponentEvidence:
    squared_lower = Fraction(accumulator[0], b242.FIXED_SCALE**2) / norm_squared
    squared_upper = Fraction(accumulator[1], b242.FIXED_SCALE**2) / norm_squared
    lower = rational_sqrt_bounds(squared_lower)[0]
    upper = rational_sqrt_bounds(squared_upper)[1]
    counts: dict[ComponentLabel, int] = {
        "interior": 15_714,
        "horizontal_exterior": 49_152,
        "vertical_exterior": 271_005,
        "total": 335_871,
    }
    return ResidualComponentEvidence(
        component=component,
        coefficient_count=counts[component],
        squared_normalized_lower=b227.ExactRational.from_fraction(squared_lower),
        squared_normalized_upper=b227.ExactRational.from_fraction(squared_upper),
        normalized_lower=b227.ExactRational.from_fraction(lower),
        normalized_upper=b227.ExactRational.from_fraction(upper),
    )


def squared_energy_evidence(
    energy: DerivedEnergyLabel,
    coefficient_count: PositiveInteger,
    accumulator: list[int],
    norm_squared: Fraction,
) -> SquaredEnergyEvidence:
    squared_lower = Fraction(accumulator[0], b242.FIXED_SCALE**2) / norm_squared
    squared_upper = Fraction(accumulator[1], b242.FIXED_SCALE**2) / norm_squared
    return SquaredEnergyEvidence(
        energy=energy,
        coefficient_count=coefficient_count,
        squared_normalized_lower=b227.ExactRational.from_fraction(squared_lower),
        squared_normalized_upper=b227.ExactRational.from_fraction(squared_upper),
    )


@cache
def directed_action_evidence() -> DirectedActionEvidence:
    coefficient_rows, norm_squared, _, _ = candidate_rows()
    pi = b242._from_fraction_interval(b227.pi_interval())
    roots = b242._root_table(pi)
    profiles = profile_fields(roots)
    output: dict[int, list[b242.FixedComplexInterval]] = {
        frequency: [ZERO for _ in range(b242.VERTICAL_GRID)]
        for frequency in range(-MAXIMUM_OUTPUT_Y_FREQUENCY, MAXIMUM_OUTPUT_Y_FREQUENCY + 1)
    }
    for input_y, coefficients in coefficient_rows.items():
        values, derivative_values = inverse_fields(coefficients, roots)
        for planar_shift in (-3, -2, -1, 1, 2, 3):
            profile_values, profile_derivatives = profiles[abs(planar_shift)]
            output_row = output[input_y + planar_shift]
            ratio = Fraction(input_y, planar_shift)
            for index in range(b242.VERTICAL_GRID):
                transport = b242._complex_multiply(
                    profile_values[index],
                    derivative_values[index],
                )
                correction = multiply_complex_rational(
                    b242._complex_multiply(profile_derivatives[index], values[index]),
                    ratio,
                )
                output_row[index] = add_complex(
                    output_row[index],
                    subtract_complex(correction, transport),
                )
        LOGGER.debug("completed B243 physical input row n=%d", input_y)

    accumulators: EnergyAccumulator = {
        "interior": [0, 0],
        "horizontal_exterior": [0, 0],
        "vertical_exterior": [0, 0],
        "total": [0, 0],
        "exterior": [0, 0],
        "horizontal_shell_1": [0, 0],
        "horizontal_shell_2": [0, 0],
        "horizontal_shell_3": [0, 0],
        "nyquist_edge_exterior": [0, 0],
    }
    action_digest = hashlib.sha256()
    binary_beta = Fraction.from_float(b234.BETA)
    maximum_width = 0
    mean_mode_upper = Fraction()
    for output_y, physical in output.items():
        transformed = directed_fft(tuple(physical), roots, inverse=False, normalized=True)
        input_coefficients = coefficient_rows.get(output_y)
        for index, transformed_value in enumerate(transformed):
            output_z = index if index < b242.VERTICAL_GRID // 2 else index - b242.VERTICAL_GRID
            value = transformed_value
            if input_coefficients is not None:
                factor = binary_beta * (output_y**2 + output_z**2 - b242.EXACT_SPECTRAL_VALUE)
                value = add_complex(
                    value,
                    multiply_complex_rational(input_coefficients[index], factor),
                )
            action_digest.update(
                (
                    f"{output_y},{output_z},{value[0][0]},{value[0][1]},"
                    f"{value[1][0]},{value[1][1]}\n"
                ).encode()
            )
            maximum_width = max(
                maximum_width,
                value[0][1] - value[0][0],
                value[1][1] - value[1][0],
            )
            if output_y == 0 and output_z == 0:
                mean_square_upper = modulus_square_integer_bounds(value)[1]
                mean_mode_upper = rational_sqrt_bounds(
                    Fraction(mean_square_upper, b242.FIXED_SCALE**2)
                )[1]
                continue
            lower_square, upper_square = modulus_square_integer_bounds(value)
            label = component_label(output_y, output_z)
            accumulators[label][0] += lower_square
            accumulators[label][1] += upper_square
            accumulators["total"][0] += lower_square
            accumulators["total"][1] += upper_square
            if label != "interior":
                accumulators["exterior"][0] += lower_square
                accumulators["exterior"][1] += upper_square
                if abs(output_z) >= NYQUIST_EDGE_START:
                    accumulators["nyquist_edge_exterior"][0] += lower_square
                    accumulators["nyquist_edge_exterior"][1] += upper_square
            if label == "horizontal_exterior":
                shell_distance = abs(output_y) - MAXIMUM_Y_FREQUENCY
                shell_label: DerivedEnergyLabel
                if shell_distance == 1:
                    shell_label = "horizontal_shell_1"
                elif shell_distance == 2:
                    shell_label = "horizontal_shell_2"
                elif shell_distance == 3:
                    shell_label = "horizontal_shell_3"
                else:
                    raise ArithmeticError("the B243 horizontal shell escaped its padding")
                accumulators[shell_label][0] += lower_square
                accumulators[shell_label][1] += upper_square
        LOGGER.debug("completed B243 forward output row n=%d", output_y)

    components = (
        component_evidence("interior", accumulators["interior"], norm_squared),
        component_evidence(
            "horizontal_exterior",
            accumulators["horizontal_exterior"],
            norm_squared,
        ),
        component_evidence(
            "vertical_exterior",
            accumulators["vertical_exterior"],
            norm_squared,
        ),
        component_evidence("total", accumulators["total"], norm_squared),
    )
    exterior = squared_energy_evidence(
        "exterior",
        320_157,
        accumulators["exterior"],
        norm_squared,
    )
    horizontal_shells = (
        squared_energy_evidence(
            "horizontal_shell_1",
            16_384,
            accumulators["horizontal_shell_1"],
            norm_squared,
        ),
        squared_energy_evidence(
            "horizontal_shell_2",
            16_384,
            accumulators["horizontal_shell_2"],
            norm_squared,
        ),
        squared_energy_evidence(
            "horizontal_shell_3",
            16_384,
            accumulators["horizontal_shell_3"],
            norm_squared,
        ),
    )
    nyquist_edge = squared_energy_evidence(
        "nyquist_edge_exterior",
        5_289,
        accumulators["nyquist_edge_exterior"],
        norm_squared,
    )
    exterior_lower = exterior.squared_normalized_lower.as_fraction()
    exterior_upper = exterior.squared_normalized_upper.as_fraction()
    edge_fraction_lower = nyquist_edge.squared_normalized_lower.as_fraction() / exterior_upper
    edge_fraction_upper = nyquist_edge.squared_normalized_upper.as_fraction() / exterior_lower
    total = components[-1]
    return DirectedActionEvidence(
        action_interval_sha256=action_digest.hexdigest(),
        maximum_output_interval_width=b227.ExactRational.from_fraction(
            Fraction(maximum_width, b242.FIXED_SCALE)
        ),
        normalized_residual_interval_width=b227.ExactRational.from_fraction(
            total.normalized_upper.as_fraction() - total.normalized_lower.as_fraction()
        ),
        mean_mode_modulus_upper=b227.ExactRational.from_fraction(mean_mode_upper),
        components=components,
        diagnostics=DerivedResidualDiagnostics(
            exterior=exterior,
            horizontal_shells=horizontal_shells,
            nyquist_edge_exterior=nyquist_edge,
            nyquist_edge_exterior_fraction_lower=b227.ExactRational.from_fraction(
                edge_fraction_lower
            ),
            nyquist_edge_exterior_fraction_upper=b227.ExactRational.from_fraction(
                edge_fraction_upper
            ),
        ),
    )


def b242_operator_upper() -> Fraction:
    return b242_report().payload.errors.total_retained_operator_upper.as_fraction()


def build_b243_directed_candidate_residual() -> B243DirectedCandidateResidualReport:
    _, norm_squared, candidate_digest, _ = candidate_rows()
    norm_lower, norm_upper = rational_sqrt_bounds(norm_squared)
    action = directed_action_evidence()
    total = action.components[-1]
    cyclic_lower = total.normalized_lower.as_fraction()
    cyclic_upper = total.normalized_upper.as_fraction()
    epsilon = b242_operator_upper()
    tail = b239.normalized_vertical_tail_upper_for_support(
        MAXIMUM_Y_FREQUENCY,
        MAXIMUM_Z_FREQUENCY,
    )
    full_lower = max(Fraction(), cyclic_lower - epsilon)
    full_upper = rational_sqrt_bounds(
        (cyclic_upper + epsilon) ** 2 + OUTSIDE_GRID_DISPLAY_BOUND**2
    )[1]
    payload = B243Payload(
        dependencies=DependencyLedger(
            b227_source_sha256=B227_SOURCE_SHA256,
            b234_source_sha256=B234_SOURCE_SHA256,
            b235_source_sha256=B235_SOURCE_SHA256,
            b239_source_sha256=B239_SOURCE_SHA256,
            b241_commit=B241_COMMIT,
            b241_source_sha256=B241_SOURCE_SHA256,
            b241_report_sha256=B241_REPORT_SHA256,
            b241_payload_sha256=B241_PAYLOAD_SHA256,
            b241_final_row_sha256=B241_FINAL_ROW_SHA256,
            b241_source_candidate_sha256=B241_SOURCE_CANDIDATE_SHA256,
            b242_commit=B242_COMMIT,
            b242_source_sha256=B242_SOURCE_SHA256,
            b242_report_sha256=B242_REPORT_SHA256,
            b242_payload_sha256=B242_PAYLOAD_SHA256,
        ),
        arithmetic=ArithmeticLedger(
            endpoint_type="signed_integer_fixed_point_intervals",
            fixed_scale_exponent=b242.FIXED_SCALE_EXPONENT,
            vertical_grid=b242.VERTICAL_GRID,
            fft_stages=b242.FFT_STAGES,
            inverse_transform_count=INVERSE_TRANSFORM_COUNT,
            forward_transform_count=FORWARD_TRANSFORM_COUNT,
            inverse_normalization="unnormalized_ifft_times_8192",
            forward_normalization="divide_each_radix2_butterfly_by_2",
            root_method="B242_directed_recurrence_from_exact_B227_pi_enclosure",
            input_binary64_values_treated_as_exact_dyadics=True,
            rational_transport_multipliers_outward_enclosed=True,
            numpy_fft_or_transcendental_accuracy_assumed=False,
        ),
        candidate=CandidateLedger(
            source_cutoff="B241_Ny17_Nz224_final_row",
            source_candidate_sha256=B241_SOURCE_CANDIDATE_SHA256,
            exact_dyadic_ledger_sha256=candidate_digest,
            coefficient_count=CANDIDATE_COEFFICIENT_COUNT,
            nonzero_coefficient_count=CANDIDATE_NONZERO_COEFFICIENT_COUNT,
            exact_norm_squared=b227.ExactRational.from_fraction(norm_squared),
            norm_lower=b227.ExactRational.from_fraction(norm_lower),
            norm_upper=b227.ExactRational.from_fraction(norm_upper),
            comparison_only_reported_binary64_norm=1.0710614334404966,
        ),
        action=action,
        analytic=FullAnalyticResidualEnclosure(
            cyclic_residual_lower=b227.ExactRational.from_fraction(cyclic_lower),
            cyclic_residual_upper=b227.ExactRational.from_fraction(cyclic_upper),
            b242_retained_operator_upper=b227.ExactRational.from_fraction(epsilon),
            b239_exact_outside_grid_bound_sha256=b241._fraction_digest(tail),
            outside_grid_upper=b227.ExactRational.from_fraction(OUTSIDE_GRID_DISPLAY_BOUND),
            full_analytic_residual_lower=b227.ExactRational.from_fraction(full_lower),
            full_analytic_residual_upper=b227.ExactRational.from_fraction(full_upper),
            lower_bound_strictly_positive=True,
        ),
        truth=TruthBoundary(
            exact_dyadic_b241_candidate_norm_certified=True,
            exact_algebraic_cyclic_candidate_action_enclosed=True,
            b241_binary64_fft_scalar_used_as_certificate_premise=False,
            full_infinite_profile_residual_for_one_dyadic_candidate_enclosed=True,
            this_exact_dyadic_candidate_proved_not_in_adjoint_kernel=True,
            lower_bound_uniform_over_other_vectors=False,
            adjoint_kernel_absent=False,
            normalized_cofinal_sequence_constructed=False,
            external_source_compatibility_decided=False,
            stationary_root_constructed=False,
            trajectory_controlled=False,
            navier_stokes_regularity_proved=False,
            clay_problem_solved=False,
            literature_novelty_claimed=False,
        ),
    )
    digest = hashlib.sha256(payload.model_dump_json().encode()).hexdigest()
    return B243DirectedCandidateResidualReport(
        schema_version="b243-directed-candidate-residual-v1",
        verdict=VERDICT,
        payload=payload,
        payload_sha256=digest,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the B243 directed candidate residual.")
    parser.add_argument("output", type=Path)
    arguments = parser.parse_args()
    report = build_b243_directed_candidate_residual()
    arguments.output.parent.mkdir(parents=True, exist_ok=True)
    arguments.output.write_text(report.model_dump_json(indent=2) + "\n", encoding="utf-8")
    LOGGER.info("wrote B243 certificate=%s digest=%s", arguments.output, report.payload_sha256)


if __name__ == "__main__":
    main()
