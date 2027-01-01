from __future__ import annotations

import argparse
import hashlib
import logging
from fractions import Fraction
from pathlib import Path
from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, model_validator

from ns_persistence.certification import b227_point_layer_resonance as b227
from ns_persistence.types import Sha256Digest

type ExactScalar = Fraction
type ExactComplex = tuple[ExactScalar, ExactScalar]
type Carrier = b227.SignedInteger
type PositiveSquare = b227.PositiveInteger
type IntegerPolynomial = tuple[b227.SignedInteger, ...]

ROOT = Path(__file__).resolve().parents[3]
PLAN_PATH = ROOT / "research/b258-three-level-carrier-edge-obstruction-plan.md"
PROOF_PATH = ROOT / "proofs/drafts/b258-three-level-carrier-edge-obstruction.md"
B209_PROOF_PATH = ROOT / "proofs/b209-shear-analytic-branch-rigidity.md"
B210_PROOF_PATH = ROOT / "proofs/b210-finite-mode-nonzero-beta-isolation.md"
B257_PROOF_PATH = ROOT / "proofs/drafts/b257-minimal-poloidal-flux-factorization.md"
B257_SOURCE_PATH = (
    ROOT / "src/ns_persistence/certification/b257_minimal_poloidal_flux_factorization.py"
)
B257_REPORT_PATH = ROOT / "research/runs/b257-minimal-poloidal-flux-factorization/b257-report.json"
REPORT_PATH = ROOT / "research/runs/b258-three-level-carrier-edge-obstruction/b258-report.json"

PLAN_SHA256: Sha256Digest = "956ea871757c8447846ebedf719eb4d701ebb3511da9adf04a657ef45d00ba03"
PROOF_SHA256: Sha256Digest = "6a5eb836285892df79fe2fc2d8bb8c25143ffc0e6f9ae681f0c336d8d83e76a0"
B209_PROOF_SHA256: Sha256Digest = "5778891fc1b5ad0ed6cd8e51c5e5cfeb5d54d935d7c8e0fece178ae42fe77f21"
B210_PROOF_SHA256: Sha256Digest = "6c725f9879e265ff66d4b3f0a511acd90fa5bf618921a7f53dddb671fa7a40cc"
B257_PROOF_SHA256: Sha256Digest = "5ee5a91f04b3d06fba0ae7dd63698ca2cdd10d90a66b6b934eb5faca2be9e0fa"
B257_SOURCE_SHA256: Sha256Digest = (
    "c28217ab4737810e7d4c7c6126e2a68def1e7d735ede942073462c23be0121d7"
)
B257_REPORT_SHA256: Sha256Digest = (
    "91ffe2c819e1e541d7b53f81fd9eb85f267dd6904bc79c689d0cbf915762d8d4"
)
PAYLOAD_SHA256: Sha256Digest = "f4d67df97a48343de1bbb4e2e2cf3c1a49d36806b800f7f219bc02c1a9c20953"

CANONICAL_BETA = Fraction(1, 10**8)
TARGET_FLUX_COEFFICIENT_OVER_BETA: ExactComplex = (Fraction(), Fraction(3, 8))
MINIMUM_INTEGER_RATIO = Fraction(9, 85)
UNIFORM_CONSTANT_FOURTH_POWER = Fraction(81, 4096 * 85)
CLEARED_POLYNOMIAL_COEFFICIENTS: IntegerPolynomial = (
    1_360,
    -6_340,
    6_264,
    -1_369,
    85,
)
LINEAR_FACTOR_COEFFICIENTS: IntegerPolynomial = (-1, 1)
CUBIC_FACTOR_COEFFICIENTS: IntegerPolynomial = (-1_360, 4_980, -1_284, 85)
LOGGER = logging.getLogger(__name__)


def flux_product_over_beta(carrier: Carrier) -> ExactComplex:
    carrier_offset = carrier + 1
    if carrier_offset == 0:
        raise ValueError("M=-1 cannot produce the nonzero frequency-two target flux")
    return Fraction(), Fraction(-3, 16 * carrier_offset)


def edge_squared_factors(carrier: Carrier) -> tuple[ExactScalar, ExactScalar]:
    lower_numerator = (carrier**2 - 3) ** 2
    lower_denominator = 4 * ((carrier - 2) ** 2 + 1)
    upper_numerator = (carrier**2 + 4 * carrier + 1) ** 2
    upper_denominator = 4 * ((carrier + 4) ** 2 + 1)
    return (
        Fraction(lower_numerator, lower_denominator),
        Fraction(upper_numerator, upper_denominator),
    )


def integer_carrier_ratio(square: PositiveSquare) -> ExactScalar:
    numerator = (square**2 - 8 * square + 4) ** 2
    denominator = square * (square**2 - 16 * square + 100)
    return Fraction(numerator, denominator)


def cleared_integer_difference(square: PositiveSquare) -> b227.SignedInteger:
    numerator = square**2 - 8 * square + 4
    denominator_factor = square**2 - 16 * square + 100
    return 85 * numerator**2 - 9 * square * denominator_factor


def cubic_factor(square: PositiveSquare) -> b227.SignedInteger:
    return 85 * square**3 - 1_284 * square**2 + 4_980 * square - 1_360


def cubic_first_derivative(square: PositiveSquare) -> b227.SignedInteger:
    return 255 * square**2 - 2_568 * square + 4_980


def cubic_second_derivative(square: PositiveSquare) -> b227.SignedInteger:
    return 510 * square - 2_568


def _multiply_polynomials(
    left: IntegerPolynomial,
    right: IntegerPolynomial,
) -> IntegerPolynomial:
    coefficients = [0] * (len(left) + len(right) - 1)
    for left_index, left_coefficient in enumerate(left):
        for right_index, right_coefficient in enumerate(right):
            coefficients[left_index + right_index] += left_coefficient * right_coefficient
    return tuple(coefficients)


class _B258Model(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        validate_default=True,
        revalidate_instances="always",
    )


class ExactComplexEvidence(_B258Model):
    real: b227.ExactRational
    imaginary: b227.ExactRational

    @classmethod
    def from_exact(cls: type[Self], value: ExactComplex) -> Self:
        return cls(
            real=b227.ExactRational.from_fraction(value[0]),
            imaginary=b227.ExactRational.from_fraction(value[1]),
        )

    def as_exact(self: Self) -> ExactComplex:
        return self.real.as_fraction(), self.imaginary.as_fraction()


class DependencyLedger(_B258Model):
    plan_sha256: Sha256Digest
    proof_sha256: Sha256Digest
    b209_proof_sha256: Sha256Digest
    b210_proof_sha256: Sha256Digest
    b257_proof_sha256: Sha256Digest
    b257_source_sha256: Sha256Digest
    b257_report_sha256: Sha256Digest

    @model_validator(mode="after")
    def dependencies_reconstruct(self: Self) -> Self:
        expected = (
            (PLAN_PATH, PLAN_SHA256, self.plan_sha256),
            (PROOF_PATH, PROOF_SHA256, self.proof_sha256),
            (B209_PROOF_PATH, B209_PROOF_SHA256, self.b209_proof_sha256),
            (B210_PROOF_PATH, B210_PROOF_SHA256, self.b210_proof_sha256),
            (B257_PROOF_PATH, B257_PROOF_SHA256, self.b257_proof_sha256),
            (B257_SOURCE_PATH, B257_SOURCE_SHA256, self.b257_source_sha256),
            (B257_REPORT_PATH, B257_REPORT_SHA256, self.b257_report_sha256),
        )
        for path, frozen, recorded in expected:
            if recorded != frozen or hashlib.sha256(path.read_bytes()).hexdigest() != frozen:
                raise ValueError("the B258 dependency ledger drifted")
        return self


class SupportShapeEvidence(_B258Model):
    scope: Literal["three_positive_xi_one_y_independent_poloidal_modes_with_real_completion"]
    all_three_positive_streamfunction_coefficients_nonzero: Literal[True]
    common_positive_horizontal_wavevector: Literal["(xi,eta)=(1,0)"]
    required_positive_flux_frequencies: tuple[Literal[1], Literal[2]]
    frequency_one_flux_coefficient_nonzero: Literal[True]
    frequency_two_flux_coefficient_nonzero: Literal[True]
    no_other_nonzero_vertical_flux_frequencies: Literal[True]
    consecutive_vertical_levels: Literal["M,M+1,M+2"]
    admissible_adjacent_gaps: tuple[Literal[1], Literal[1]]
    rejected_gap_patterns: tuple[
        tuple[Literal[1], Literal[2]],
        tuple[Literal[2], Literal[1]],
    ]
    rejected_patterns_create_frequency_three: Literal[True]
    endpoint_sum_for_rejected_patterns_is_odd_and_nonzero: Literal[True]


class FluxProductEvidence(_B258Model):
    coefficient_formula: Literal["F_hat(2)=-2*(M+1)*phi_2*conjugate(phi_0)"]
    target_coefficient_over_beta: ExactComplexEvidence
    forbidden_carrier: Literal[-1]
    endpoint_product_formula: Literal["phi_2*conjugate(phi_0)=-3*i*beta/(16*(M+1))"]
    endpoint_magnitude_product_formula: Literal["abs(phi_0)*abs(phi_2)=3*abs(beta)/(16*abs(M+1))"]
    middle_coefficient_affects_edge_bound: Literal[False]

    @model_validator(mode="after")
    def flux_target_reconstructs(self: Self) -> Self:
        if self.target_coefficient_over_beta.as_exact() != TARGET_FLUX_COEFFICIENT_OVER_BETA:
            raise ValueError("the B258 target flux coefficient drifted")
        return self


class CarrierEvidence(_B258Model):
    carrier: Carrier
    offset: b227.SignedInteger
    square: PositiveSquare
    endpoint_product_over_beta: ExactComplexEvidence
    lower_edge_squared_factor: b227.ExactRational
    upper_edge_squared_factor: b227.ExactRational
    integer_ratio: b227.ExactRational
    cleared_difference: b227.SignedInteger

    @model_validator(mode="after")
    def carrier_values_reconstruct(self: Self) -> Self:
        if self.offset != self.carrier + 1 or self.offset == 0:
            raise ValueError("the B258 carrier offset drifted")
        if self.square != self.offset**2:
            raise ValueError("the B258 carrier square drifted")
        if self.endpoint_product_over_beta.as_exact() != flux_product_over_beta(self.carrier):
            raise ValueError("the B258 flux product drifted")
        lower, upper = edge_squared_factors(self.carrier)
        if self.lower_edge_squared_factor.as_fraction() != lower:
            raise ValueError("the B258 lower edge factor drifted")
        if self.upper_edge_squared_factor.as_fraction() != upper:
            raise ValueError("the B258 upper edge factor drifted")
        if self.integer_ratio.as_fraction() != integer_carrier_ratio(self.square):
            raise ValueError("the B258 integer ratio drifted")
        if self.cleared_difference != cleared_integer_difference(self.square):
            raise ValueError("the B258 cleared difference drifted")
        return self


class EdgeEvidence(_B258Model):
    linearization_formula: Literal["DN(f*e1)w_hat(1,0,m+r)=P_(1,0,m+r)[f_r*phi_m*(m-r,0,-1)]"]
    lower_output: Literal["(1,0,M-2)_only_from_(m=M,r=-2)"]
    upper_output: Literal["(1,0,M+4)_only_from_(m=M+2,r=2)"]
    lower_edge_vector_formula: Literal["phi_0*(3-M^2)*(-(M-2),0,1)/(2*(1+(M-2)^2))"]
    upper_edge_vector_formula: Literal["-phi_2*(M^2+4*M+1)*(-(M+4),0,1)/(2*(1+(M+4)^2))"]
    lower_edge_squared_factor_formula: Literal["(M^2-3)^2/(4*((M-2)^2+1))"]
    upper_edge_squared_factor_formula: Literal["(M^2+4*M+1)^2/(4*((M+4)^2+1))"]
    integer_lower_numerator_never_zero: Literal[True]
    integer_upper_numerator_never_zero: Literal[True]
    minimizing_carriers: tuple[CarrierEvidence, CarrierEvidence]

    @model_validator(mode="after")
    def minimizing_carriers_reconstruct(self: Self) -> Self:
        if tuple(carrier.carrier for carrier in self.minimizing_carriers) != (-2, 0):
            raise ValueError("the B258 minimizing carrier pair drifted")
        expected_factors = (
            (Fraction(1, 68), Fraction(9, 20)),
            (Fraction(9, 20), Fraction(1, 68)),
        )
        observed_factors = tuple(
            (
                carrier.lower_edge_squared_factor.as_fraction(),
                carrier.upper_edge_squared_factor.as_fraction(),
            )
            for carrier in self.minimizing_carriers
        )
        if observed_factors != expected_factors:
            raise ValueError("the B258 minimizing edge factors drifted")
        return self


class IntegerGateEvidence(_B258Model):
    square: PositiveSquare
    ratio: b227.ExactRational
    cleared_difference: b227.SignedInteger
    cubic: b227.SignedInteger
    cubic_first_derivative: b227.SignedInteger
    cubic_second_derivative: b227.SignedInteger

    @model_validator(mode="after")
    def gate_reconstructs(self: Self) -> Self:
        if self.ratio.as_fraction() != integer_carrier_ratio(self.square):
            raise ValueError("the B258 proof-gate ratio drifted")
        if self.cleared_difference != cleared_integer_difference(self.square):
            raise ValueError("the B258 proof-gate difference drifted")
        if self.cubic != cubic_factor(self.square):
            raise ValueError("the B258 proof-gate cubic drifted")
        if self.cubic_first_derivative != cubic_first_derivative(self.square):
            raise ValueError("the B258 proof-gate first derivative drifted")
        if self.cubic_second_derivative != cubic_second_derivative(self.square):
            raise ValueError("the B258 proof-gate second derivative drifted")
        return self


class IntegerMinimumEvidence(_B258Model):
    ratio_formula: Literal["R(x)=(x^2-8*x+4)^2/(x*(x^2-16*x+100))_for_x=(M+1)^2"]
    denominator_positive_identity: Literal["x^2-16*x+100=(x-8)^2+36_positive"]
    minimum_ratio: b227.ExactRational
    cleared_polynomial_coefficients: IntegerPolynomial
    linear_factor_coefficients: IntegerPolynomial
    cubic_factor_coefficients: IntegerPolynomial
    exact_factorization: Literal[
        "85*(x^2-8*x+4)^2-9*x*(x^2-16*x+100)=(x-1)*(85*x^3-1284*x^2+4980*x-1360)"
    ]
    proof_gates: tuple[IntegerGateEvidence, IntegerGateEvidence, IntegerGateEvidence]
    second_derivative_formula: Literal["cubic_second_derivative=510*x-2568"]
    second_derivative_positive_for_x_at_least_nine: Literal[True]
    equality_squares: tuple[Literal[1]]
    equality_carriers: tuple[Literal[-2], Literal[0]]
    c_m_fourth_power_formula: Literal["C_M^4=(9/4096)*R((M+1)^2)"]
    uniform_constant_fourth_power: b227.ExactRational
    uniform_bound: Literal["max(E_minus,E_plus)>=3*sqrt(abs(beta))/(8*85^(1/4))"]
    endpoint_product_relaxation_constant_is_sharp: Literal[True]

    @model_validator(mode="after")
    def integer_minimum_reconstructs(self: Self) -> Self:
        if self.minimum_ratio.as_fraction() != MINIMUM_INTEGER_RATIO:
            raise ValueError("the B258 minimum ratio drifted")
        if self.cleared_polynomial_coefficients != CLEARED_POLYNOMIAL_COEFFICIENTS:
            raise ValueError("the B258 cleared polynomial drifted")
        if self.linear_factor_coefficients != LINEAR_FACTOR_COEFFICIENTS:
            raise ValueError("the B258 linear factor drifted")
        if self.cubic_factor_coefficients != CUBIC_FACTOR_COEFFICIENTS:
            raise ValueError("the B258 cubic factor drifted")
        if (
            _multiply_polynomials(
                self.linear_factor_coefficients,
                self.cubic_factor_coefficients,
            )
            != self.cleared_polynomial_coefficients
        ):
            raise ValueError("the B258 polynomial factorization drifted")
        if tuple(gate.square for gate in self.proof_gates) != (1, 4, 9):
            raise ValueError("the B258 proof-gate squares drifted")
        if tuple(gate.cubic for gate in self.proof_gates) != (2_421, 3_456, 1_421):
            raise ValueError("the B258 proof-gate cubic values drifted")
        if tuple(gate.cleared_difference for gate in self.proof_gates) != (0, 10_368, 11_368):
            raise ValueError("the B258 proof-gate differences drifted")
        if self.proof_gates[2].cubic_first_derivative != 2_523:
            raise ValueError("the B258 cubic monotonicity gate drifted")
        if self.proof_gates[2].cubic_second_derivative != 2_022:
            raise ValueError("the B258 cubic convexity gate drifted")
        if self.uniform_constant_fourth_power.as_fraction() != UNIFORM_CONSTANT_FOURTH_POWER:
            raise ValueError("the B258 uniform constant drifted")
        return self


class CanonicalComparisonEvidence(_B258Model):
    beta: b227.ExactRational
    square_root_beta: b227.ExactRational
    fourth_root_upper_candidate: b227.ExactRational
    fourth_power_of_candidate: b227.ExactRational
    fourth_power_excess_over_85: b227.ExactRational
    strict_edge_rational_floor: b227.ExactRational
    target_source_coefficient: b227.ExactRational
    floor_to_target_ratio: b227.ExactRational
    ratio_minus_1600: b227.ExactRational
    comparison: Literal["edge_floor/target=50000/31>1600"]

    @model_validator(mode="after")
    def canonical_comparison_reconstructs(self: Self) -> Self:
        beta = self.beta.as_fraction()
        square_root_beta = self.square_root_beta.as_fraction()
        fourth_root_upper = self.fourth_root_upper_candidate.as_fraction()
        fourth_power = self.fourth_power_of_candidate.as_fraction()
        edge_floor = self.strict_edge_rational_floor.as_fraction()
        target = self.target_source_coefficient.as_fraction()
        ratio = self.floor_to_target_ratio.as_fraction()
        if beta != CANONICAL_BETA or square_root_beta != Fraction(1, 10_000):
            raise ValueError("the B258 canonical beta scale drifted")
        if square_root_beta**2 != beta:
            raise ValueError("the B258 canonical square root is not exact")
        if fourth_root_upper != Fraction(31, 10):
            raise ValueError("the B258 fourth-root upper candidate drifted")
        if fourth_power != fourth_root_upper**4 or fourth_power <= 85:
            raise ValueError("the B258 fourth-root comparison drifted")
        if self.fourth_power_excess_over_85.as_fraction() != fourth_power - 85:
            raise ValueError("the B258 fourth-power excess drifted")
        if edge_floor != Fraction(3, 248_000):
            raise ValueError("the B258 edge rational floor drifted")
        if target != Fraction(3, 400_000_000):
            raise ValueError("the B258 target source scale drifted")
        if ratio != edge_floor / target or ratio != Fraction(50_000, 31):
            raise ValueError("the B258 canonical ratio drifted")
        if self.ratio_minus_1600.as_fraction() != ratio - 1_600:
            raise ValueError("the B258 strict 1600 comparison drifted")
        if ratio <= 1_600:
            raise ValueError("the B258 canonical comparison is not strict")
        return self


class PriorBoundaryEvidence(_B258Model):
    b209_result: Literal["local_Banach_analytic_nonzero_beta_branches_already_excluded"]
    b210_result: Literal[
        "nearby_finite_support_nonzero_beta_root_sequences_already_require_maximal_shell_escape"
    ]
    b209_result_reproved_here: Literal[False]
    b210_result_reproved_here: Literal[False]


class TruthBoundary(_B258Model):
    exact_three_level_support_shape_proved: Literal[True]
    exact_frequency_two_flux_product_proved: Literal[True]
    unique_extreme_edge_coefficients_proved: Literal[True]
    endpoint_relaxation_integer_carrier_bound_proved: Literal[True]
    full_factorizer_sharpness_claimed: Literal[False]
    operator_ratio_bound_proved: Literal[False]
    coercivity_claimed: Literal[False]
    vertical_carrier_escape_for_scoped_ansatz_excluded: Literal[True]
    coefficient_euclidean_norm_only: Literal[True]
    hermitian_pair_l2_bound_claimed: Literal[False]
    growing_multi_mode_tails_excluded: Literal[False]
    horizontal_carrier_escape_excluded: Literal[False]
    critical_layer_localization_excluded: Literal[False]
    xi_two_shell_resonances_excluded: Literal[False]
    cancellation_by_additional_fields_excluded: Literal[False]
    stationary_root_constructed: Literal[False]
    full_stationary_root_excluded: Literal[False]
    trajectory_controlled: Literal[False]
    navier_stokes_regularity_proved: Literal[False]
    clay_problem_solved: Literal[False]
    literature_novelty_claimed: Literal[False]


class B258Payload(_B258Model):
    dependencies: DependencyLedger
    support_shape: SupportShapeEvidence
    flux: FluxProductEvidence
    edges: EdgeEvidence
    integer_minimum: IntegerMinimumEvidence
    canonical_comparison: CanonicalComparisonEvidence
    prior_boundary: PriorBoundaryEvidence
    truth: TruthBoundary


class B258ThreeLevelCarrierEdgeObstructionReport(_B258Model):
    schema_version: Literal["b258-three-level-carrier-edge-obstruction-v1"]
    verdict: Literal["THREE_LEVEL_XI_ONE_VERTICAL_CARRIER_EDGE_OBSTRUCTION_CERTIFIED"]
    payload: B258Payload
    payload_sha256: Sha256Digest

    @model_validator(mode="after")
    def payload_digest_reconstructs(self: Self) -> Self:
        observed = hashlib.sha256(self.payload.model_dump_json().encode()).hexdigest()
        if observed != self.payload_sha256:
            raise ValueError("the B258 payload digest does not reconstruct")
        if observed != PAYLOAD_SHA256:
            raise ValueError("the B258 frozen payload identity drifted")
        return self


def _dependency_ledger() -> DependencyLedger:
    return DependencyLedger(
        plan_sha256=PLAN_SHA256,
        proof_sha256=PROOF_SHA256,
        b209_proof_sha256=B209_PROOF_SHA256,
        b210_proof_sha256=B210_PROOF_SHA256,
        b257_proof_sha256=B257_PROOF_SHA256,
        b257_source_sha256=B257_SOURCE_SHA256,
        b257_report_sha256=B257_REPORT_SHA256,
    )


def _carrier_evidence(carrier: Carrier) -> CarrierEvidence:
    offset = carrier + 1
    if offset == 0:
        raise ValueError("M=-1 has no B258 carrier evidence")
    square = offset**2
    lower, upper = edge_squared_factors(carrier)
    return CarrierEvidence(
        carrier=carrier,
        offset=offset,
        square=square,
        endpoint_product_over_beta=ExactComplexEvidence.from_exact(flux_product_over_beta(carrier)),
        lower_edge_squared_factor=b227.ExactRational.from_fraction(lower),
        upper_edge_squared_factor=b227.ExactRational.from_fraction(upper),
        integer_ratio=b227.ExactRational.from_fraction(integer_carrier_ratio(square)),
        cleared_difference=cleared_integer_difference(square),
    )


def _integer_gate(square: PositiveSquare) -> IntegerGateEvidence:
    return IntegerGateEvidence(
        square=square,
        ratio=b227.ExactRational.from_fraction(integer_carrier_ratio(square)),
        cleared_difference=cleared_integer_difference(square),
        cubic=cubic_factor(square),
        cubic_first_derivative=cubic_first_derivative(square),
        cubic_second_derivative=cubic_second_derivative(square),
    )


def build_b258_three_level_carrier_edge_obstruction() -> B258ThreeLevelCarrierEdgeObstructionReport:
    payload = B258Payload(
        dependencies=_dependency_ledger(),
        support_shape=SupportShapeEvidence(
            scope=("three_positive_xi_one_y_independent_poloidal_modes_with_real_completion"),
            all_three_positive_streamfunction_coefficients_nonzero=True,
            common_positive_horizontal_wavevector="(xi,eta)=(1,0)",
            required_positive_flux_frequencies=(1, 2),
            frequency_one_flux_coefficient_nonzero=True,
            frequency_two_flux_coefficient_nonzero=True,
            no_other_nonzero_vertical_flux_frequencies=True,
            consecutive_vertical_levels="M,M+1,M+2",
            admissible_adjacent_gaps=(1, 1),
            rejected_gap_patterns=((1, 2), (2, 1)),
            rejected_patterns_create_frequency_three=True,
            endpoint_sum_for_rejected_patterns_is_odd_and_nonzero=True,
        ),
        flux=FluxProductEvidence(
            coefficient_formula="F_hat(2)=-2*(M+1)*phi_2*conjugate(phi_0)",
            target_coefficient_over_beta=ExactComplexEvidence.from_exact(
                TARGET_FLUX_COEFFICIENT_OVER_BETA
            ),
            forbidden_carrier=-1,
            endpoint_product_formula=("phi_2*conjugate(phi_0)=-3*i*beta/(16*(M+1))"),
            endpoint_magnitude_product_formula=("abs(phi_0)*abs(phi_2)=3*abs(beta)/(16*abs(M+1))"),
            middle_coefficient_affects_edge_bound=False,
        ),
        edges=EdgeEvidence(
            linearization_formula=("DN(f*e1)w_hat(1,0,m+r)=P_(1,0,m+r)[f_r*phi_m*(m-r,0,-1)]"),
            lower_output="(1,0,M-2)_only_from_(m=M,r=-2)",
            upper_output="(1,0,M+4)_only_from_(m=M+2,r=2)",
            lower_edge_vector_formula=("phi_0*(3-M^2)*(-(M-2),0,1)/(2*(1+(M-2)^2))"),
            upper_edge_vector_formula=("-phi_2*(M^2+4*M+1)*(-(M+4),0,1)/(2*(1+(M+4)^2))"),
            lower_edge_squared_factor_formula="(M^2-3)^2/(4*((M-2)^2+1))",
            upper_edge_squared_factor_formula=("(M^2+4*M+1)^2/(4*((M+4)^2+1))"),
            integer_lower_numerator_never_zero=True,
            integer_upper_numerator_never_zero=True,
            minimizing_carriers=(_carrier_evidence(-2), _carrier_evidence(0)),
        ),
        integer_minimum=IntegerMinimumEvidence(
            ratio_formula=("R(x)=(x^2-8*x+4)^2/(x*(x^2-16*x+100))_for_x=(M+1)^2"),
            denominator_positive_identity="x^2-16*x+100=(x-8)^2+36_positive",
            minimum_ratio=b227.ExactRational.from_fraction(MINIMUM_INTEGER_RATIO),
            cleared_polynomial_coefficients=CLEARED_POLYNOMIAL_COEFFICIENTS,
            linear_factor_coefficients=LINEAR_FACTOR_COEFFICIENTS,
            cubic_factor_coefficients=CUBIC_FACTOR_COEFFICIENTS,
            exact_factorization=(
                "85*(x^2-8*x+4)^2-9*x*(x^2-16*x+100)=(x-1)*(85*x^3-1284*x^2+4980*x-1360)"
            ),
            proof_gates=(_integer_gate(1), _integer_gate(4), _integer_gate(9)),
            second_derivative_formula="cubic_second_derivative=510*x-2568",
            second_derivative_positive_for_x_at_least_nine=True,
            equality_squares=(1,),
            equality_carriers=(-2, 0),
            c_m_fourth_power_formula="C_M^4=(9/4096)*R((M+1)^2)",
            uniform_constant_fourth_power=b227.ExactRational.from_fraction(
                UNIFORM_CONSTANT_FOURTH_POWER
            ),
            uniform_bound=("max(E_minus,E_plus)>=3*sqrt(abs(beta))/(8*85^(1/4))"),
            endpoint_product_relaxation_constant_is_sharp=True,
        ),
        canonical_comparison=CanonicalComparisonEvidence(
            beta=b227.ExactRational.from_fraction(CANONICAL_BETA),
            square_root_beta=b227.ExactRational.from_fraction(Fraction(1, 10_000)),
            fourth_root_upper_candidate=b227.ExactRational.from_fraction(Fraction(31, 10)),
            fourth_power_of_candidate=b227.ExactRational.from_fraction(Fraction(31, 10) ** 4),
            fourth_power_excess_over_85=b227.ExactRational.from_fraction(
                Fraction(31, 10) ** 4 - 85
            ),
            strict_edge_rational_floor=b227.ExactRational.from_fraction(Fraction(3, 248_000)),
            target_source_coefficient=b227.ExactRational.from_fraction(Fraction(3, 400_000_000)),
            floor_to_target_ratio=b227.ExactRational.from_fraction(Fraction(50_000, 31)),
            ratio_minus_1600=b227.ExactRational.from_fraction(Fraction(400, 31)),
            comparison="edge_floor/target=50000/31>1600",
        ),
        prior_boundary=PriorBoundaryEvidence(
            b209_result="local_Banach_analytic_nonzero_beta_branches_already_excluded",
            b210_result=(
                "nearby_finite_support_nonzero_beta_root_sequences_already_require_maximal_shell_escape"
            ),
            b209_result_reproved_here=False,
            b210_result_reproved_here=False,
        ),
        truth=TruthBoundary(
            exact_three_level_support_shape_proved=True,
            exact_frequency_two_flux_product_proved=True,
            unique_extreme_edge_coefficients_proved=True,
            endpoint_relaxation_integer_carrier_bound_proved=True,
            full_factorizer_sharpness_claimed=False,
            operator_ratio_bound_proved=False,
            coercivity_claimed=False,
            vertical_carrier_escape_for_scoped_ansatz_excluded=True,
            coefficient_euclidean_norm_only=True,
            hermitian_pair_l2_bound_claimed=False,
            growing_multi_mode_tails_excluded=False,
            horizontal_carrier_escape_excluded=False,
            critical_layer_localization_excluded=False,
            xi_two_shell_resonances_excluded=False,
            cancellation_by_additional_fields_excluded=False,
            stationary_root_constructed=False,
            full_stationary_root_excluded=False,
            trajectory_controlled=False,
            navier_stokes_regularity_proved=False,
            clay_problem_solved=False,
            literature_novelty_claimed=False,
        ),
    )
    return B258ThreeLevelCarrierEdgeObstructionReport(
        schema_version="b258-three-level-carrier-edge-obstruction-v1",
        verdict="THREE_LEVEL_XI_ONE_VERTICAL_CARRIER_EDGE_OBSTRUCTION_CERTIFIED",
        payload=payload,
        payload_sha256=hashlib.sha256(payload.model_dump_json().encode()).hexdigest(),
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--write-report", action="store_true")
    arguments = parser.parse_args()
    report = build_b258_three_level_carrier_edge_obstruction()
    rendered = report.model_dump_json(indent=2) + "\n"
    if arguments.write_report:
        REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
        REPORT_PATH.write_text(rendered, encoding="utf-8")
        LOGGER.info("wrote %s", REPORT_PATH)
    else:
        LOGGER.info("%s", rendered)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()
