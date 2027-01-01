from __future__ import annotations

from fractions import Fraction
from math import factorial
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, Strict, TypeAdapter, model_validator

from ns_persistence.certification.degree_three_storage import (
    EXPECTED_LAUNCH_DIGEST,
    EXPECTED_LAUNCH_SUPPORT_COUNT,
)
from ns_persistence.certification.first_feedback import (
    T4,
    TARGET_MODE,
    _canonical_digest,
    _mode_squared,
)
from ns_persistence.certification.infinite_normal_form_quartic import (
    EXPECTED_MATHEMATICAL_DIGEST as B149_MATHEMATICAL_DIGEST,
)
from ns_persistence.certification.infinite_normal_form_quartic import (
    B149InfiniteNormalFormQuarticCertificate,
    _ordered_pair_sum,
)
from ns_persistence.certification.tail_allowance import (
    DYNAMIC_TRANSVERSE_X_CAP,
    LAUNCH_L2_LOWER,
    LAUNCH_L2_UPPER,
    _field_digest,
)
from ns_persistence.types import (
    ExactGaussianFourierField,
    ExactGaussianFourierVector,
    ExactRational,
    FourierHeatRate,
    FourierMode,
    PositiveInteger,
    Sha256Digest,
)

SCHEMA_VERSION: Literal["b150-fock-ladder-resummation-v1"] = "b150-fock-ladder-resummation-v1"
OUTCOME: Literal["bidirectional_vertical_ladder_fock_resummation"] = (
    "bidirectional_vertical_ladder_fock_resummation"
)
EXPECTED_MATHEMATICAL_DIGEST = "94da4415d6e633eefc0dc5815ab670ac960ea53379b09e83d990f77a01621ecf"

TARGET_RATE: FourierHeatRate = 2_970_344
LOW_MODE: FourierMode = (0, 0, 1)
NEGATIVE_LOW_MODE: FourierMode = (0, 0, -1)
REPRESENTATIVE_INDICES = (-5, -1, 0, 1, 5)
LOW_COORDINATE_INTEGER_CEILING: PositiveInteger = 357
ABSOLUTE_EXPONENT_INTEGER_UPPER: PositiveInteger = 849

type ChainIndex = Annotated[int, Strict(), Field(description="Vertical ladder index")]
type NonnegativeDegree = Annotated[int, Strict(), Field(ge=0)]
type PredecessorCount = Annotated[int, Strict(), Field(ge=0, le=2)]

EXACT_FIELD_ADAPTER: TypeAdapter[ExactGaussianFourierField] = TypeAdapter(
    ExactGaussianFourierField,
    config=ConfigDict(strict=True),
)

ZERO = Fraction(0)
ZERO_GAUSSIAN = ZERO, ZERO
TARGET_VECTOR: ExactGaussianFourierVector = (
    (Fraction(-338), ZERO),
    (Fraction(1_690), ZERO),
    ZERO_GAUSSIAN,
)
TRANSVERSE_VECTOR: ExactGaussianFourierVector = (
    (Fraction(1_690), ZERO),
    (Fraction(338), ZERO),
    ZERO_GAUSSIAN,
)
NEGATIVE_IMAGINARY_LADDER_OUTPUT: ExactGaussianFourierVector = (
    (ZERO, Fraction(-5_019_881_360)),
    (ZERO, Fraction(-1_003_976_272)),
    ZERO_GAUSSIAN,
)


class FockLadderResummationError(ArithmeticError):
    pass


class _FrozenCertificateModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        revalidate_instances="always",
        strict=True,
        validate_default=True,
    )


class B150SourceReplayLedger(_FrozenCertificateModel):
    b149_schema_version: Literal["b149-infinite-normal-form-quartic-v1"]
    b149_mathematical_digest: Sha256Digest
    launch_support_count: PositiveInteger
    launch_digest: Sha256Digest
    launch_l2_strict_lower: PositiveInteger
    launch_l2_strict_upper: PositiveInteger
    predecessor_certificate_strictly_revalidated: Literal[True]

    @model_validator(mode="after")
    def reconstructs_sources(self: Self) -> Self:
        expected = (
            "b149-infinite-normal-form-quartic-v1",
            B149_MATHEMATICAL_DIGEST,
            EXPECTED_LAUNCH_SUPPORT_COUNT,
            EXPECTED_LAUNCH_DIGEST,
            LAUNCH_L2_LOWER,
            LAUNCH_L2_UPPER,
        )
        observed = (
            self.b149_schema_version,
            self.b149_mathematical_digest,
            self.launch_support_count,
            self.launch_digest,
            self.launch_l2_strict_lower,
            self.launch_l2_strict_upper,
        )
        if observed != expected:
            raise ValueError("the attached B149 or launch evidence drifted")
        return self


class BidirectionalChainLedger(_FrozenCertificateModel):
    target_mode: FourierMode
    low_mode: FourierMode
    target_vector: ExactGaussianFourierVector
    transverse_vector: ExactGaussianFourierVector
    target_rate: FourierHeatRate
    representative_indices: tuple[ChainIndex, ...]
    positive_low_interaction_output: ExactGaussianFourierVector
    negative_low_interaction_output: ExactGaussianFourierVector
    positive_low_interaction_multiplier: Literal["-i*lambda"]
    negative_low_interaction_multiplier: Literal["-i*lambda"]
    target_and_transverse_norms_equal_lambda: Literal[True]
    target_and_transverse_vectors_orthogonal: Literal[True]
    complete_ordered_pair_normalization_owned: Literal[True]
    all_integer_index_identity_proved: Literal[True]

    @model_validator(mode="after")
    def replays_bidirectional_interactions(self: Self) -> Self:
        if (
            self.target_mode,
            self.low_mode,
            self.target_vector,
            self.transverse_vector,
            self.target_rate,
            self.representative_indices,
        ) != (
            TARGET_MODE,
            LOW_MODE,
            TARGET_VECTOR,
            TRANSVERSE_VECTOR,
            TARGET_RATE,
            REPRESENTATIVE_INDICES,
        ):
            raise ValueError("the vertical ladder geometry drifted")
        if _vector_square(self.target_vector) != TARGET_RATE:
            raise ValueError("the target vector norm drifted")
        if _vector_square(self.transverse_vector) != TARGET_RATE:
            raise ValueError("the transverse vector norm drifted")
        if _real_vector_dot(self.target_vector, self.transverse_vector) != 0:
            raise ValueError("the ladder vectors lost orthogonality")
        for index in self.representative_indices:
            positive = _ordered_pair_sum(
                LOW_MODE,
                TARGET_VECTOR,
                _chain_mode(index + 1),
                TRANSVERSE_VECTOR,
            )
            negative = _ordered_pair_sum(
                NEGATIVE_LOW_MODE,
                TARGET_VECTOR,
                _chain_mode(index - 1),
                TRANSVERSE_VECTOR,
            )
            if (positive, negative) != (
                NEGATIVE_IMAGINARY_LADDER_OUTPUT,
                NEGATIVE_IMAGINARY_LADDER_OUTPUT,
            ):
                raise ValueError("an exact bidirectional ladder interaction drifted")
        if (
            self.positive_low_interaction_output,
            self.negative_low_interaction_output,
        ) != (
            NEGATIVE_IMAGINARY_LADDER_OUTPUT,
            NEGATIVE_IMAGINARY_LADDER_OUTPUT,
        ):
            raise ValueError("a frozen ladder output drifted")
        if not _generic_ladder_algebra_holds():
            raise ValueError("the all-index ladder algebra failed")
        return self


class GeneratingEquationLedger(_FrozenCertificateModel):
    chain_coordinate_definition: Literal["r_d=k0-d*e"]
    normalized_low_coordinate: Literal["x=(a dot u_e)/lambda"]
    normalized_chain_coordinate: Literal["c_d=(b dot u_r_d)/lambda"]
    low_coordinate_equation: Literal["x'=-x+F_e"]
    exact_chain_equation: Literal["c_d'=-(lambda+d^2)c_d-i*lambda*(x*c_(d+1)+conj(x)*c_(d-1))+R_d"]
    generating_equation: Literal[
        "C_t=C_theta_theta-lambda*C-i*lambda*(x*e^-i_theta+conj(x)*e^i_theta)*C+R"
    ]
    normalized_circle_measure: Literal["dtheta/(2*pi)"]
    potential_is_real_before_multiplication_by_negative_i: Literal[True]
    homogeneous_l2_identity: Literal["0.5*d||C||2^2+||C_theta||2^2+lambda*||C||2^2=0"]
    homogeneous_contraction: Literal["||C(t)||2<=e^-lambda(t-s)*||C(s)||2"]
    arbitrary_prescribed_l1_low_history_owned: Literal[True]
    ladder_invariance_assumed: Literal[False]


class BivariateRateWitness(_FrozenCertificateModel):
    p: NonnegativeDegree
    q: NonnegativeDegree
    rate: FourierHeatRate
    predecessor_count: PredecessorCount

    @model_validator(mode="after")
    def reconstructs_rate(self: Self) -> Self:
        expected_rate = TARGET_RATE + (self.p - self.q) ** 2 + self.p + self.q
        expected_count = int(self.p > 0) + int(self.q > 0)
        if (self.rate, self.predecessor_count) != (expected_rate, expected_count):
            raise ValueError("a bivariate Fock rate witness drifted")
        return self


class ExactFockHeatAtom(_FrozenCertificateModel):
    rate: FourierHeatRate
    coefficient: ExactRational


class MonotoneDegreeLedger(_FrozenCertificateModel):
    degree: NonnegativeDegree
    linear_rate: FourierHeatRate
    atoms: tuple[ExactFockHeatAtom, ...]
    zero_initial_value_when_positive_degree: Literal[True]
    solves_previous_degree_forcing: Literal[True]

    @model_validator(mode="after")
    def reconstructs_monotone_atoms(self: Self) -> Self:
        expected_atoms = _monotone_atoms(self.degree)
        expected_rate = TARGET_RATE + self.degree * (self.degree + 1)
        if (self.linear_rate, self.atoms) != (expected_rate, expected_atoms):
            raise ValueError("a monotone Fock heat block drifted")
        initial_value = sum((atom.coefficient for atom in self.atoms), Fraction(0))
        expected_initial = Fraction(1) if self.degree == 0 else Fraction(0)
        if initial_value != expected_initial:
            raise ValueError("a monotone block initial value drifted")
        if self.degree > 0 and _heat_ode_atoms(self.atoms, self.linear_rate) != (
            _monotone_atoms(self.degree - 1)
        ):
            raise ValueError("a monotone block lost its exact recurrence")
        return self


class FockResummationLedger(_FrozenCertificateModel):
    coefficient_rate_formula: Literal["lambda+(p-q)^2+p+q"]
    coefficient_recurrence: Literal["f_pq'+[lambda+(p-q)^2+p+q]f_pq=f_(p-1,q)+f_(p,q-1)"]
    rate_witnesses: tuple[BivariateRateWitness, ...]
    monotone_atom_formula: Literal["sum_j (-1)^j*(2j+1)/((d-j)!*(d+j+1)!)*e^-[lambda+j(j+1)]s"]
    monotone_degrees: tuple[MonotoneDegreeLedger, ...]
    terminal_functional: Literal["-1690*Im(c_0)"]
    storage_phase_formula: Literal["i*(-i)^(p+q)"]
    storage_formula: Literal["1690*Re sum i*(-i)^(p+q)*lambda^(p+q)*f_pq*x^p*conj(x)^q*c_(p-q)"]
    every_coefficient_nonnegative_function: Literal[True]
    homogeneous_storage_derivative_zero: Literal[True]
    complete_bidirectional_paths_owned: Literal[True]
    state_only_resummation_requires_unforced_low_mode: Literal[True]

    @model_validator(mode="after")
    def reconstructs_fock_hierarchy(self: Self) -> Self:
        expected_witnesses = tuple(
            BivariateRateWitness(
                p=p,
                q=q,
                rate=TARGET_RATE + (p - q) ** 2 + p + q,
                predecessor_count=int(p > 0) + int(q > 0),
            )
            for p, q in ((0, 0), (1, 0), (0, 1), (1, 1), (2, 0), (2, 1))
        )
        expected_degrees = tuple(_monotone_degree(degree) for degree in range(4))
        if (self.rate_witnesses, self.monotone_degrees) != (
            expected_witnesses,
            expected_degrees,
        ):
            raise ValueError("the executable Fock hierarchy drifted")
        if not _fock_phase_recurrence_holds():
            raise ValueError("the bivariate Fock phase recurrence failed")
        return self


class FockEnergyDomainLedger(_FrozenCertificateModel):
    degree_sum_bound: Literal["sum_(p+q=m)f_pq<=e^-lambda*s*(2s)^m/m!"]
    sharpened_degree_sum_bound: Literal["sum_(p+q=m)f_pq<=e^-lambda*s*[2*(1-e^-s)]^m/m!"]
    absolute_fock_majorant: Literal["e^-lambda*s*e^(2lambda*s*rho)"]
    fock_series_entire_in_low_coordinate: Literal[True]
    fock_gradient_entire_in_low_coordinate: Literal[True]
    ladder_dual_sequence_is_l1_and_l2_on_bounded_balls: Literal[True]
    low_coordinate_energy_bound: Literal["2*lambda*|x|^2<=E"]
    joint_low_chain_energy_bound: Literal["2*lambda*(|x|^2+sum_d|c_d|^2)<=E"]
    low_coordinate_integer_ceiling: PositiveInteger
    previous_integer_pair_energy: PositiveInteger
    ceiling_integer_pair_energy: PositiveInteger
    launch_energy_strict_upper: PositiveInteger
    exponent_at_integer_ceiling: ExactRational
    absolute_exponent_integer_upper: PositiveInteger
    absolute_majorant_is_not_competitive: Literal[True]
    exact_skew_contraction_is_the_useful_bound: Literal[True]

    @model_validator(mode="after")
    def reconstructs_energy_domain(self: Self) -> Self:
        previous = self.low_coordinate_integer_ceiling - 1
        expected_previous_energy = 2 * TARGET_RATE * previous**2
        expected_ceiling_energy = 2 * TARGET_RATE * self.low_coordinate_integer_ceiling**2
        expected_launch_upper = LAUNCH_L2_UPPER**2
        expected_exponent = 2 * TARGET_RATE * T4 * self.low_coordinate_integer_ceiling
        if (
            self.low_coordinate_integer_ceiling,
            self.previous_integer_pair_energy,
            self.ceiling_integer_pair_energy,
            self.launch_energy_strict_upper,
            self.exponent_at_integer_ceiling,
            self.absolute_exponent_integer_upper,
        ) != (
            LOW_COORDINATE_INTEGER_CEILING,
            expected_previous_energy,
            expected_ceiling_energy,
            expected_launch_upper,
            expected_exponent,
            ABSOLUTE_EXPONENT_INTEGER_UPPER,
        ):
            raise ValueError("the Fock energy-domain constants drifted")
        if not expected_previous_energy < expected_launch_upper < expected_ceiling_energy:
            raise ValueError("the low-coordinate integer gate no longer brackets the launch")
        if not expected_exponent < ABSOLUTE_EXPONENT_INTEGER_UPPER:
            raise ValueError("the absolute Fock exponent ceiling drifted")
        return self


class FiniteDegreeWitnessBoundaryLedger(_FrozenCertificateModel):
    last_degree_with_upper_above_b146: PositiveInteger
    first_degree_with_upper_below_b146: PositiveInteger
    b146_signed_cap: ExactRational
    last_upper_squared_strictly_above_cap_squared: Literal[True]
    first_upper_squared_strictly_below_cap_squared: Literal[True]
    monotonicity_ratio_rational_upper_at_first: ExactRational
    upper_sequence_strictly_decreases_after_first: Literal[True]
    one_sided_witness_obstructs_every_finite_degree: Literal[False]

    @model_validator(mode="after")
    def reconstructs_finite_degree_boundary(self: Self) -> Self:
        if (
            self.last_degree_with_upper_above_b146,
            self.first_degree_with_upper_below_b146,
            self.b146_signed_cap,
        ) != (1_142, 1_143, DYNAMIC_TRANSVERSE_X_CAP):
            raise ValueError("the finite-degree witness boundary drifted")
        last_upper = _finite_degree_witness_upper_squared(self.last_degree_with_upper_above_b146)
        first_upper = _finite_degree_witness_upper_squared(self.first_degree_with_upper_below_b146)
        if not last_upper > self.b146_signed_cap**2 > first_upper:
            raise ValueError("the finite-degree B146 crossing drifted")
        expected_ratio_upper = _finite_degree_ratio_upper(self.first_degree_with_upper_below_b146)
        if self.monotonicity_ratio_rational_upper_at_first != expected_ratio_upper:
            raise ValueError("the finite-degree monotonicity bound drifted")
        if not expected_ratio_upper < 1:
            raise ValueError("the finite-degree upper sequence no longer decreases")
        return self


class FockResidualBoundaryLedger(_FrozenCertificateModel):
    low_forcing_definition: Literal["F_e=(a dot Q_e(u,u))/lambda"]
    chain_residual_definition: Literal[
        "R_d=(b dot Q_r_d(u,u))/lambda+i*lambda*(x*c_(d+1)+conj(x)*c_(d-1))"
    ]
    full_defect_identity: Literal["dV/dt=D_xV[F_e]+D_cV[R]"]
    fixed_low_forcing_bound: Literal["|F_e|<=E/sqrt(lambda)"]
    chain_residual_growth_bound: Literal[
        "|R_d|<=(1+|d|/sqrt(lambda))*E+lambda*|x|*(|c_(d+1)|+|c_(d-1)|)"
    ]
    other_convolution_pairs_in_residual: Literal[True]
    complementary_polarizations_in_residual: Literal[True]
    off_ladder_convolutions_in_residual: Literal[True]
    factorial_dual_decay_owns_full_defect: Literal[True]
    full_fock_defect_chain_rule_on_energy_space: Literal[True]
    full_residual_pairing_bound_proved: Literal[False]
    b146_budget_residual_bound_proved: Literal[False]
    forced_infinite_l2_identity_proved: Literal[False]


class B150TruthLedger(_FrozenCertificateModel):
    exact_bidirectional_ladder_equation_proved: Literal[True]
    homogeneous_ladder_contraction_proved: Literal[True]
    entire_bivariate_fock_resummation_proved: Literal[True]
    full_fock_defect_identity_proved: Literal[True]
    one_sided_witness_obstructs_all_finite_degrees: Literal[False]
    complete_navier_stokes_residual_control_proved: Literal[False]
    reachable_set_bound_proved: Literal[False]
    b106_entry_proved: Literal[False]
    strong_or_mild_solution_through_t4_proved: Literal[False]
    uniqueness_through_t4_proved: Literal[False]
    b95_entry_proved: Literal[False]
    continuation_proved: Literal[False]
    global_regularity_proved: Literal[False]
    arbitrary_data_regularity_proved: Literal[False]
    clay_solution_proved: Literal[False]


class B150FockLadderResummationCertificate(_FrozenCertificateModel):
    schema_version: Literal["b150-fock-ladder-resummation-v1"]
    outcome: Literal["bidirectional_vertical_ladder_fock_resummation"]
    source: B150SourceReplayLedger
    chain: BidirectionalChainLedger
    generating: GeneratingEquationLedger
    fock: FockResummationLedger
    domain: FockEnergyDomainLedger
    finite_degree_boundary: FiniteDegreeWitnessBoundaryLedger
    residual: FockResidualBoundaryLedger
    truth: B150TruthLedger
    mathematical_digest: Sha256Digest

    @model_validator(mode="after")
    def reconstructs_certificate(self: Self) -> Self:
        expected_digest = _mathematical_digest(
            self.source,
            self.chain,
            self.generating,
            self.fock,
            self.domain,
            self.finite_degree_boundary,
            self.residual,
            self.truth,
        )
        if self.mathematical_digest != expected_digest:
            raise ValueError("the B150 mathematical digest does not reconstruct")
        if self.mathematical_digest != EXPECTED_MATHEMATICAL_DIGEST:
            raise ValueError(
                f"the frozen B150 mathematical digest drifted to {self.mathematical_digest}"
            )
        if self.source.launch_l2_strict_upper**2 != self.domain.launch_energy_strict_upper:
            raise ValueError("the Fock energy ball detached from the B56 source")
        return self


def _chain_mode(index: ChainIndex) -> FourierMode:
    return TARGET_MODE[0], TARGET_MODE[1], -index


def _vector_square(value: ExactGaussianFourierVector) -> ExactRational:
    return sum(
        (real * real + imaginary * imaginary for real, imaginary in value),
        start=Fraction(0),
    )


def _real_vector_dot(
    left: ExactGaussianFourierVector,
    right: ExactGaussianFourierVector,
) -> ExactRational:
    return sum(
        (
            left_component[0] * right_component[0]
            for left_component, right_component in zip(left, right, strict=True)
        ),
        start=Fraction(0),
    )


def _generic_ladder_algebra_holds() -> bool:
    if _mode_squared(_chain_mode(0)) != TARGET_RATE:
        return False
    for index in range(-12, 13):
        mode = _chain_mode(index)
        if _mode_squared(mode) != TARGET_RATE + index**2:
            return False
        if (
            _ordered_pair_sum(
                LOW_MODE,
                TARGET_VECTOR,
                _chain_mode(index + 1),
                TRANSVERSE_VECTOR,
            )
            != NEGATIVE_IMAGINARY_LADDER_OUTPUT
        ):
            return False
        if (
            _ordered_pair_sum(
                NEGATIVE_LOW_MODE,
                TARGET_VECTOR,
                _chain_mode(index - 1),
                TRANSVERSE_VECTOR,
            )
            != NEGATIVE_IMAGINARY_LADDER_OUTPUT
        ):
            return False
    return True


def _monotone_atoms(degree: NonnegativeDegree) -> tuple[ExactFockHeatAtom, ...]:
    return tuple(
        ExactFockHeatAtom(
            rate=TARGET_RATE + index * (index + 1),
            coefficient=Fraction(
                (-1) ** index * (2 * index + 1),
                factorial(degree - index) * factorial(degree + index + 1),
            ),
        )
        for index in range(degree + 1)
    )


def _heat_ode_atoms(
    atoms: tuple[ExactFockHeatAtom, ...],
    linear_rate: FourierHeatRate,
) -> tuple[ExactFockHeatAtom, ...]:
    return tuple(
        ExactFockHeatAtom(
            rate=atom.rate,
            coefficient=(linear_rate - atom.rate) * atom.coefficient,
        )
        for atom in atoms
        if (linear_rate - atom.rate) * atom.coefficient != 0
    )


def _monotone_degree(degree: NonnegativeDegree) -> MonotoneDegreeLedger:
    return MonotoneDegreeLedger(
        degree=degree,
        linear_rate=TARGET_RATE + degree * (degree + 1),
        atoms=_monotone_atoms(degree),
        zero_initial_value_when_positive_degree=True,
        solves_previous_degree_forcing=True,
    )


def _phase_exponent_value(exponent: NonnegativeDegree) -> tuple[int, int]:
    cycle = ((0, 1), (1, 0), (0, -1), (-1, 0))
    return cycle[exponent % 4]


def _multiply_negative_i(value: tuple[int, int]) -> tuple[int, int]:
    real, imaginary = value
    return imaginary, -real


def _fock_phase_recurrence_holds() -> bool:
    for total_degree in range(1, 17):
        previous = _phase_exponent_value(total_degree - 1)
        current = _phase_exponent_value(total_degree)
        if _multiply_negative_i(previous) != current:
            return False
    return True


def _launch_energy(launch: ExactGaussianFourierField) -> ExactRational:
    return sum((_vector_square(value) for value in launch.values()), start=Fraction(0))


def _finite_degree_witness_upper_squared(degree: PositiveInteger) -> ExactRational:
    launch_energy_upper = LAUNCH_L2_UPPER**2
    first_factor = (
        Fraction(
            launch_energy_upper * 845 * TARGET_RATE ** (degree - 1),
            factorial(degree),
        )
        * T4**degree
    )
    amplitude_factor = Fraction(launch_energy_upper, 2 * TARGET_RATE) ** (degree - 1)
    optimization_factor = Fraction(
        degree**degree,
        (degree + 1) ** (degree + 1),
    )
    return first_factor**2 * amplitude_factor * optimization_factor


def _finite_degree_ratio_upper(degree: PositiveInteger) -> ExactRational:
    launch_energy_upper = LAUNCH_L2_UPPER**2
    return (
        3
        * Fraction(launch_energy_upper, 2 * TARGET_RATE)
        * (Fraction(TARGET_RATE, 1) * T4 / (degree + 1)) ** 2
    )


def _build_components() -> tuple[
    B150SourceReplayLedger,
    BidirectionalChainLedger,
    GeneratingEquationLedger,
    FockResummationLedger,
    FockEnergyDomainLedger,
    FiniteDegreeWitnessBoundaryLedger,
    FockResidualBoundaryLedger,
    B150TruthLedger,
]:
    source = B150SourceReplayLedger(
        b149_schema_version="b149-infinite-normal-form-quartic-v1",
        b149_mathematical_digest=B149_MATHEMATICAL_DIGEST,
        launch_support_count=EXPECTED_LAUNCH_SUPPORT_COUNT,
        launch_digest=EXPECTED_LAUNCH_DIGEST,
        launch_l2_strict_lower=LAUNCH_L2_LOWER,
        launch_l2_strict_upper=LAUNCH_L2_UPPER,
        predecessor_certificate_strictly_revalidated=True,
    )
    chain = BidirectionalChainLedger(
        target_mode=TARGET_MODE,
        low_mode=LOW_MODE,
        target_vector=TARGET_VECTOR,
        transverse_vector=TRANSVERSE_VECTOR,
        target_rate=TARGET_RATE,
        representative_indices=REPRESENTATIVE_INDICES,
        positive_low_interaction_output=NEGATIVE_IMAGINARY_LADDER_OUTPUT,
        negative_low_interaction_output=NEGATIVE_IMAGINARY_LADDER_OUTPUT,
        positive_low_interaction_multiplier="-i*lambda",
        negative_low_interaction_multiplier="-i*lambda",
        target_and_transverse_norms_equal_lambda=True,
        target_and_transverse_vectors_orthogonal=True,
        complete_ordered_pair_normalization_owned=True,
        all_integer_index_identity_proved=True,
    )
    generating = GeneratingEquationLedger(
        chain_coordinate_definition="r_d=k0-d*e",
        normalized_low_coordinate="x=(a dot u_e)/lambda",
        normalized_chain_coordinate="c_d=(b dot u_r_d)/lambda",
        low_coordinate_equation="x'=-x+F_e",
        exact_chain_equation=("c_d'=-(lambda+d^2)c_d-i*lambda*(x*c_(d+1)+conj(x)*c_(d-1))+R_d"),
        generating_equation=(
            "C_t=C_theta_theta-lambda*C-i*lambda*(x*e^-i_theta+conj(x)*e^i_theta)*C+R"
        ),
        normalized_circle_measure="dtheta/(2*pi)",
        potential_is_real_before_multiplication_by_negative_i=True,
        homogeneous_l2_identity=("0.5*d||C||2^2+||C_theta||2^2+lambda*||C||2^2=0"),
        homogeneous_contraction="||C(t)||2<=e^-lambda(t-s)*||C(s)||2",
        arbitrary_prescribed_l1_low_history_owned=True,
        ladder_invariance_assumed=False,
    )
    rate_witnesses = tuple(
        BivariateRateWitness(
            p=p,
            q=q,
            rate=TARGET_RATE + (p - q) ** 2 + p + q,
            predecessor_count=int(p > 0) + int(q > 0),
        )
        for p, q in ((0, 0), (1, 0), (0, 1), (1, 1), (2, 0), (2, 1))
    )
    fock = FockResummationLedger(
        coefficient_rate_formula="lambda+(p-q)^2+p+q",
        coefficient_recurrence=("f_pq'+[lambda+(p-q)^2+p+q]f_pq=f_(p-1,q)+f_(p,q-1)"),
        rate_witnesses=rate_witnesses,
        monotone_atom_formula=("sum_j (-1)^j*(2j+1)/((d-j)!*(d+j+1)!)*e^-[lambda+j(j+1)]s"),
        monotone_degrees=tuple(_monotone_degree(degree) for degree in range(4)),
        terminal_functional="-1690*Im(c_0)",
        storage_phase_formula="i*(-i)^(p+q)",
        storage_formula=("1690*Re sum i*(-i)^(p+q)*lambda^(p+q)*f_pq*x^p*conj(x)^q*c_(p-q)"),
        every_coefficient_nonnegative_function=True,
        homogeneous_storage_derivative_zero=True,
        complete_bidirectional_paths_owned=True,
        state_only_resummation_requires_unforced_low_mode=True,
    )
    exponent = 2 * TARGET_RATE * T4 * LOW_COORDINATE_INTEGER_CEILING
    domain = FockEnergyDomainLedger(
        degree_sum_bound="sum_(p+q=m)f_pq<=e^-lambda*s*(2s)^m/m!",
        sharpened_degree_sum_bound=("sum_(p+q=m)f_pq<=e^-lambda*s*[2*(1-e^-s)]^m/m!"),
        absolute_fock_majorant="e^-lambda*s*e^(2lambda*s*rho)",
        fock_series_entire_in_low_coordinate=True,
        fock_gradient_entire_in_low_coordinate=True,
        ladder_dual_sequence_is_l1_and_l2_on_bounded_balls=True,
        low_coordinate_energy_bound="2*lambda*|x|^2<=E",
        joint_low_chain_energy_bound="2*lambda*(|x|^2+sum_d|c_d|^2)<=E",
        low_coordinate_integer_ceiling=LOW_COORDINATE_INTEGER_CEILING,
        previous_integer_pair_energy=(2 * TARGET_RATE * (LOW_COORDINATE_INTEGER_CEILING - 1) ** 2),
        ceiling_integer_pair_energy=(2 * TARGET_RATE * LOW_COORDINATE_INTEGER_CEILING**2),
        launch_energy_strict_upper=LAUNCH_L2_UPPER**2,
        exponent_at_integer_ceiling=exponent,
        absolute_exponent_integer_upper=ABSOLUTE_EXPONENT_INTEGER_UPPER,
        absolute_majorant_is_not_competitive=True,
        exact_skew_contraction_is_the_useful_bound=True,
    )
    finite_degree_boundary = FiniteDegreeWitnessBoundaryLedger(
        last_degree_with_upper_above_b146=1_142,
        first_degree_with_upper_below_b146=1_143,
        b146_signed_cap=DYNAMIC_TRANSVERSE_X_CAP,
        last_upper_squared_strictly_above_cap_squared=True,
        first_upper_squared_strictly_below_cap_squared=True,
        monotonicity_ratio_rational_upper_at_first=_finite_degree_ratio_upper(1_143),
        upper_sequence_strictly_decreases_after_first=True,
        one_sided_witness_obstructs_every_finite_degree=False,
    )
    residual = FockResidualBoundaryLedger(
        low_forcing_definition="F_e=(a dot Q_e(u,u))/lambda",
        chain_residual_definition=(
            "R_d=(b dot Q_r_d(u,u))/lambda+i*lambda*(x*c_(d+1)+conj(x)*c_(d-1))"
        ),
        full_defect_identity="dV/dt=D_xV[F_e]+D_cV[R]",
        fixed_low_forcing_bound="|F_e|<=E/sqrt(lambda)",
        chain_residual_growth_bound=(
            "|R_d|<=(1+|d|/sqrt(lambda))*E+lambda*|x|*(|c_(d+1)|+|c_(d-1)|)"
        ),
        other_convolution_pairs_in_residual=True,
        complementary_polarizations_in_residual=True,
        off_ladder_convolutions_in_residual=True,
        factorial_dual_decay_owns_full_defect=True,
        full_fock_defect_chain_rule_on_energy_space=True,
        full_residual_pairing_bound_proved=False,
        b146_budget_residual_bound_proved=False,
        forced_infinite_l2_identity_proved=False,
    )
    truth = B150TruthLedger(
        exact_bidirectional_ladder_equation_proved=True,
        homogeneous_ladder_contraction_proved=True,
        entire_bivariate_fock_resummation_proved=True,
        full_fock_defect_identity_proved=True,
        one_sided_witness_obstructs_all_finite_degrees=False,
        complete_navier_stokes_residual_control_proved=False,
        reachable_set_bound_proved=False,
        b106_entry_proved=False,
        strong_or_mild_solution_through_t4_proved=False,
        uniqueness_through_t4_proved=False,
        b95_entry_proved=False,
        continuation_proved=False,
        global_regularity_proved=False,
        arbitrary_data_regularity_proved=False,
        clay_solution_proved=False,
    )
    return source, chain, generating, fock, domain, finite_degree_boundary, residual, truth


def _mathematical_digest(
    source: B150SourceReplayLedger,
    chain: BidirectionalChainLedger,
    generating: GeneratingEquationLedger,
    fock: FockResummationLedger,
    domain: FockEnergyDomainLedger,
    finite_degree_boundary: FiniteDegreeWitnessBoundaryLedger,
    residual: FockResidualBoundaryLedger,
    truth: B150TruthLedger,
) -> Sha256Digest:
    payload = [
        SCHEMA_VERSION,
        OUTCOME,
        source.model_dump(mode="json"),
        chain.model_dump(mode="json"),
        generating.model_dump(mode="json"),
        fock.model_dump(mode="json"),
        domain.model_dump(mode="json"),
        finite_degree_boundary.model_dump(mode="json"),
        residual.model_dump(mode="json"),
        truth.model_dump(mode="json"),
    ]
    return _canonical_digest(payload)


def _reconstructed_mathematical_digest() -> Sha256Digest:
    return _mathematical_digest(*_build_components())


def _validated_source(
    b149_certificate: B149InfiniteNormalFormQuarticCertificate,
    launch: ExactGaussianFourierField,
) -> B150SourceReplayLedger:
    validated = B149InfiniteNormalFormQuarticCertificate.model_validate_json(
        b149_certificate.model_dump_json(),
        strict=True,
    )
    validated_launch = EXACT_FIELD_ADAPTER.validate_python(launch, strict=True)
    launch_energy = _launch_energy(validated_launch)
    if (
        len(validated_launch) != EXPECTED_LAUNCH_SUPPORT_COUNT
        or _field_digest(validated_launch) != EXPECTED_LAUNCH_DIGEST
        or not LAUNCH_L2_LOWER**2 < launch_energy < LAUNCH_L2_UPPER**2
    ):
        raise FockLadderResummationError("the supplied B56 launch field drifted")
    return B150SourceReplayLedger(
        b149_schema_version=validated.schema_version,
        b149_mathematical_digest=validated.mathematical_digest,
        launch_support_count=len(validated_launch),
        launch_digest=_field_digest(validated_launch),
        launch_l2_strict_lower=LAUNCH_L2_LOWER,
        launch_l2_strict_upper=LAUNCH_L2_UPPER,
        predecessor_certificate_strictly_revalidated=True,
    )


def build_b150_fock_ladder_resummation_certificate(
    b149_certificate: B149InfiniteNormalFormQuarticCertificate,
    launch: ExactGaussianFourierField,
) -> B150FockLadderResummationCertificate:
    source, chain, generating, fock, domain, finite_degree_boundary, residual, truth = (
        _build_components()
    )
    if _validated_source(b149_certificate, launch) != source:
        raise FockLadderResummationError("the supplied B149/B56 source pair drifted")
    return B150FockLadderResummationCertificate(
        schema_version=SCHEMA_VERSION,
        outcome=OUTCOME,
        source=source,
        chain=chain,
        generating=generating,
        fock=fock,
        domain=domain,
        finite_degree_boundary=finite_degree_boundary,
        residual=residual,
        truth=truth,
        mathematical_digest=_mathematical_digest(
            source,
            chain,
            generating,
            fock,
            domain,
            finite_degree_boundary,
            residual,
            truth,
        ),
    )
