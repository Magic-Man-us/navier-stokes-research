from __future__ import annotations

from fractions import Fraction
from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, model_validator

from ns_persistence.certification.first_feedback import (
    T4,
    TARGET_MODE,
    _add_modes,
    _bilinear_value,
    _canonical_digest,
    _mode_squared,
    _project_mode,
    _vector_add,
)
from ns_persistence.certification.tail_allowance import (
    DYNAMIC_ENERGY_COEFFICIENT_CAP,
    DYNAMIC_TRANSVERSE_X_CAP,
    DYNAMIC_TRANSVERSE_X_GRID_STEP,
    LAUNCH_L2_LOWER,
    B146TailAllowanceCertificate,
)
from ns_persistence.certification.tail_allowance import (
    EXPECTED_MATHEMATICAL_DIGEST as B146_MATHEMATICAL_DIGEST,
)
from ns_persistence.types import (
    ExactGaussianFourierVector,
    ExactRational,
    FourierHeatRate,
    FourierMode,
    GaussianRationalCoefficient,
    PositiveInteger,
    Sha256Digest,
)

SCHEMA_VERSION: Literal["b147-signed-energy-adjoint-v1"] = "b147-signed-energy-adjoint-v1"
DUAL_ANSATZ: Literal["backward-heat-target-covector-plus-scalar-energy"] = (
    "backward-heat-target-covector-plus-scalar-energy"
)
OUTCOME: Literal["restricted_witness_obstruction"] = "restricted_witness_obstruction"
EXPECTED_MATHEMATICAL_DIGEST = "6126b1d59f7466f4d5a48896820d8d0cf4476ca04093547e5505fc9d3a03d894"

TARGET_RATE: FourierHeatRate = 2_970_344
TRANSVERSE_VECTOR: tuple[ExactRational, ExactRational, ExactRational] = (
    Fraction(25, 26),
    Fraction(5, 26),
    Fraction(0),
)
LOW_MODE: FourierMode = (0, 0, 1)
PARTNER_MODE: FourierMode = (-338, 1_690, -1)
LOW_VECTOR: ExactGaussianFourierVector = (
    (Fraction(-338), Fraction(0)),
    (Fraction(1_690), Fraction(0)),
    (Fraction(0), Fraction(0)),
)
PARTNER_VECTOR: ExactGaussianFourierVector = (
    (Fraction(1_690), Fraction(0)),
    (Fraction(338), Fraction(0)),
    (Fraction(0), Fraction(0)),
)
ZERO_GAUSSIAN: GaussianRationalCoefficient = Fraction(0), Fraction(0)
E_X: ExactGaussianFourierVector = (
    (Fraction(1), Fraction(0)),
    ZERO_GAUSSIAN,
    ZERO_GAUSSIAN,
)
PLUS_COVECTOR: ExactGaussianFourierVector = (
    (Fraction(0), Fraction(-25, 52)),
    (Fraction(0), Fraction(-5, 52)),
    ZERO_GAUSSIAN,
)
MINUS_COVECTOR: ExactGaussianFourierVector = (
    (Fraction(0), Fraction(25, 52)),
    (Fraction(0), Fraction(5, 52)),
    ZERO_GAUSSIAN,
)
TARGET_QUADRATIC_COEFFICIENT: ExactGaussianFourierVector = (
    (Fraction(0), Fraction(-5_019_881_360)),
    (Fraction(0), Fraction(-1_003_976_272)),
    ZERO_GAUSSIAN,
)
RAYLEIGH_Q_COEFFICIENT = Fraction(845, 2)
RAYLEIGH_BETA_COEFFICIENT: FourierHeatRate = 2_970_346
INITIAL_WINDOW = Fraction(1, 5_940_692)
HEAT_FACTOR_LOWER = Fraction(742_587, 1_485_173)
EXPONENTIAL_RAMP_LOWER = Fraction(1, 3)
LOW_MODE_RETENTION_LOWER = Fraction(1_856_465_389_827, 1_856_466_250_000)
BETA_ENDPOINT_STRICT_LOWER = Fraction(
    77_660_404_629_864_384_627,
    3_275_903_770_113_872_717_000_000,
)
LAUNCH_ENERGY_STRICT_LOWER: PositiveInteger = LAUNCH_L2_LOWER**2
SIGNED_COST_STRICT_LOWER = Fraction(
    3_659_276_781_833_916_369_347_178_351_147,
    204_743_985_632_117_044_812_500,
)

type TransverseRieszVector = tuple[ExactRational, ExactRational, ExactRational]
type RateShellCounts = tuple[
    tuple[FourierHeatRate, PositiveInteger],
    tuple[FourierHeatRate, PositiveInteger],
    tuple[FourierHeatRate, PositiveInteger],
    tuple[FourierHeatRate, PositiveInteger],
]
type ProbePairings = tuple[
    ExactRational,
    ExactRational,
    ExactRational,
    ExactRational,
]


class SignedEnergyAdjointError(ArithmeticError):
    pass


class _FrozenCertificateModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        revalidate_instances="always",
        strict=True,
        validate_default=True,
    )


class B147SourceReplayLedger(_FrozenCertificateModel):
    b146_schema_version: Literal["b146-tail-allowance-v1"]
    b146_mathematical_digest: Sha256Digest
    launch_energy_strict_lower: PositiveInteger
    mode_norm_cap: ExactRational
    rational_component_cap: ExactRational
    predecessor_certificate_strictly_revalidated: Literal[True]

    @model_validator(mode="after")
    def reconstructs_predecessor_fields(self: Self) -> Self:
        expected = (
            "b146-tail-allowance-v1",
            B146_MATHEMATICAL_DIGEST,
            LAUNCH_ENERGY_STRICT_LOWER,
            DYNAMIC_ENERGY_COEFFICIENT_CAP,
            DYNAMIC_TRANSVERSE_X_CAP,
        )
        observed = (
            self.b146_schema_version,
            self.b146_mathematical_digest,
            self.launch_energy_strict_lower,
            self.mode_norm_cap,
            self.rational_component_cap,
        )
        if observed != expected:
            raise ValueError("the attached B146 source evidence drifted")
        return self


class EndpointSupportLedger(_FrozenCertificateModel):
    target_mode: FourierMode
    target_rate: FourierHeatRate
    transverse_x_fraction_of_norm_square: ExactRational
    mode_norm_cap: ExactRational
    exact_component_support_square: ExactRational
    rational_component_cap: ExactRational
    rational_component_cap_predecessor: ExactRational
    rational_cap_exceeds_exact_support: Literal[True]
    endpoint_geometry_is_support_optimal: Literal[True]
    strict_support_is_an_unattained_supremum: Literal[True]

    @model_validator(mode="after")
    def reconstructs_support_optimum(self: Self) -> Self:
        if self.target_mode != TARGET_MODE or self.target_rate != _mode_squared(TARGET_MODE):
            raise ValueError("the B147 endpoint target drifted")
        if self.transverse_x_fraction_of_norm_square != Fraction(25, 26):
            raise ValueError("the transverse support factor drifted")
        if self.mode_norm_cap != DYNAMIC_ENERGY_COEFFICIENT_CAP:
            raise ValueError("the B146 dynamic coefficient cap drifted")
        expected_square = self.transverse_x_fraction_of_norm_square * self.mode_norm_cap**2
        if self.exact_component_support_square != expected_square:
            raise ValueError("the endpoint support square does not reconstruct")
        if self.rational_component_cap != DYNAMIC_TRANSVERSE_X_CAP:
            raise ValueError("the B146 rational transverse cap drifted")
        expected_predecessor = self.rational_component_cap - DYNAMIC_TRANSVERSE_X_GRID_STEP
        if self.rational_component_cap_predecessor != expected_predecessor:
            raise ValueError("the transverse grid predecessor drifted")
        if expected_predecessor**2 > self.exact_component_support_square:
            raise ValueError("the stored transverse cap is not grid-minimal")
        if self.rational_component_cap**2 <= self.exact_component_support_square:
            raise ValueError("the rational cap no longer strictly contains the support value")
        return self


class TerminalRieszLedger(_FrozenCertificateModel):
    transverse_vector: TransverseRieszVector
    plus_mode_covector: ExactGaussianFourierVector
    minus_mode_covector: ExactGaussianFourierVector
    transverse_probe_pairings: ProbePairings
    hermitian_half_factor_is_required: Literal[True]
    full_pairing_equals_negative_target_imaginary_x: Literal[True]

    @model_validator(mode="after")
    def reconstructs_terminal_covector(self: Self) -> Self:
        if self.transverse_vector != TRANSVERSE_VECTOR:
            raise ValueError("the target transverse Riesz vector drifted")
        projected_e_x = _project_mode(TARGET_MODE, E_X)
        if projected_e_x != tuple((component, Fraction(0)) for component in self.transverse_vector):
            raise ValueError("the target transverse Riesz projection drifted")
        if self.plus_mode_covector != PLUS_COVECTOR:
            raise ValueError("the positive terminal covector drifted")
        if self.minus_mode_covector != MINUS_COVECTOR:
            raise ValueError("the negative terminal covector drifted")
        for plus, minus in zip(
            self.plus_mode_covector,
            self.minus_mode_covector,
            strict=True,
        ):
            if minus != (plus[0], -plus[1]):
                raise ValueError("the terminal covector is not Hermitian")
        expected_pairings = tuple(
            _terminal_probe_pairing(probe) for probe in _transverse_basis_probes()
        )
        if self.transverse_probe_pairings != expected_pairings:
            raise ValueError("the terminal covector probe ledger drifted")
        if expected_pairings != (Fraction(0), Fraction(-1), Fraction(0), Fraction(0)):
            raise ValueError("the terminal covector lost its Riesz identity")
        return self


class RestrictedPairWitnessLedger(_FrozenCertificateModel):
    low_mode: FourierMode
    partner_mode: FourierMode
    output_mode: FourierMode
    low_rate: FourierHeatRate
    partner_rate: FourierHeatRate
    output_rate: FourierHeatRate
    low_vector: ExactGaussianFourierVector
    partner_vector: ExactGaussianFourierVector
    low_transverse_dot: ExactRational
    partner_transverse_dot: ExactRational
    vector_norm_square: PositiveInteger
    target_quadratic_coefficient: ExactGaussianFourierVector
    terminal_covector_pairing: PositiveInteger
    hermitian_energy: PositiveInteger
    hermitian_enstrophy: PositiveInteger
    rayleigh_q_coefficient: ExactRational
    rayleigh_beta_coefficient: FourierHeatRate
    restricted_low_mode_count: PositiveInteger
    restricted_rate_shell_counts: RateShellCounts
    selected_witness_belongs_to_restricted_set: Literal[True]
    pair_block_matches_direct_bilinear_evaluation: Literal[True]

    @model_validator(mode="after")
    def reconstructs_pair_block(self: Self) -> Self:
        if (self.low_mode, self.partner_mode, self.output_mode) != (
            LOW_MODE,
            PARTNER_MODE,
            TARGET_MODE,
        ):
            raise ValueError("the restricted B147 mode pair drifted")
        if _add_modes(self.low_mode, self.partner_mode) != self.output_mode:
            raise ValueError("the restricted pair no longer reaches the target")
        expected_rates = (
            _mode_squared(self.low_mode),
            _mode_squared(self.partner_mode),
            _mode_squared(self.output_mode),
        )
        if (self.low_rate, self.partner_rate, self.output_rate) != expected_rates:
            raise ValueError("a restricted-pair heat rate drifted")
        if (self.low_vector, self.partner_vector) != (LOW_VECTOR, PARTNER_VECTOR):
            raise ValueError("a restricted-pair vector drifted")
        low_dot = _real_mode_vector_dot(self.low_mode, self.low_vector)
        partner_dot = _real_mode_vector_dot(self.partner_mode, self.partner_vector)
        if (
            (self.low_transverse_dot, self.partner_transverse_dot)
            != (
                low_dot,
                partner_dot,
            )
            or low_dot != 0
            or partner_dot != 0
        ):
            raise ValueError("a restricted-pair vector is not transverse")
        low_norm = _vector_norm_square(self.low_vector)
        partner_norm = _vector_norm_square(self.partner_vector)
        if low_norm != partner_norm or self.vector_norm_square != low_norm:
            raise ValueError("the equal-norm witness scaling drifted")
        target_value = _vector_add(
            _bilinear_value(
                self.low_mode,
                self.low_vector,
                self.partner_mode,
                self.partner_vector,
            ),
            _bilinear_value(
                self.partner_mode,
                self.partner_vector,
                self.low_mode,
                self.low_vector,
            ),
        )
        if self.target_quadratic_coefficient != target_value:
            raise ValueError("the direct quadratic target coefficient drifted")
        pairing = _negative_imaginary_transverse_pairing(target_value)
        if self.terminal_covector_pairing != pairing:
            raise ValueError("the terminal covector pairing drifted")
        expected_energy = 2 * (low_norm + partner_norm)
        expected_enstrophy = 2 * (self.low_rate * low_norm + self.partner_rate * partner_norm)
        if expected_energy.denominator != 1 or expected_enstrophy.denominator != 1:
            raise ValueError("the Hermitian witness norms must be integral")
        if (self.hermitian_energy, self.hermitian_enstrophy) != (
            expected_energy.numerator,
            expected_enstrophy.numerator,
        ):
            raise ValueError("the Hermitian witness energy ledger drifted")
        if self.rayleigh_q_coefficient != pairing / expected_energy:
            raise ValueError("the witness q coefficient drifted")
        expected_beta_coefficient = 2 * expected_enstrophy / expected_energy
        if expected_beta_coefficient.denominator != 1:
            raise ValueError("the witness beta coefficient must be integral")
        if self.rayleigh_beta_coefficient != expected_beta_coefficient.numerator:
            raise ValueError("the witness beta coefficient drifted")
        restricted_modes = _restricted_low_modes()
        expected_shell_counts = tuple(
            (rate, sum(_mode_squared(mode) == rate for mode in restricted_modes))
            for rate in range(1, 5)
        )
        if self.restricted_low_mode_count != len(restricted_modes):
            raise ValueError("the restricted low-mode count drifted")
        if self.restricted_rate_shell_counts != expected_shell_counts:
            raise ValueError("the restricted rate-shell counts drifted")
        if self.low_mode not in restricted_modes:
            raise ValueError("the selected witness left the restricted set")
        return self


class RestrictedWitnessObstructionLedger(_FrozenCertificateModel):
    horizon: ExactRational
    initial_window: ExactRational
    heat_factor_lower: ExactRational
    exponential_ramp_lower: ExactRational
    low_mode_retention_lower: ExactRational
    beta_endpoint_strict_lower: ExactRational
    launch_energy_strict_lower: PositiveInteger
    signed_cost_strict_lower: ExactRational
    b146_signed_cap: ExactRational
    signed_cost_gap: ExactRational
    admissible_initial_multiplier_is_nonnegative: Literal[True]
    restricted_witness_obstruction: Literal[True]

    @model_validator(mode="after")
    def reconstructs_obstruction(self: Self) -> Self:
        if self.horizon != T4 or self.initial_window != INITIAL_WINDOW:
            raise ValueError("the B147 comparison window drifted")
        if not 0 < self.initial_window < self.horizon:
            raise ValueError("the B147 initial window left the horizon")
        expected_heat_lower = 1 - TARGET_RATE * self.initial_window
        if self.heat_factor_lower != expected_heat_lower or expected_heat_lower <= 0:
            raise ValueError("the heat-factor lower bound drifted")
        if self.exponential_ramp_lower != EXPONENTIAL_RAMP_LOWER:
            raise ValueError("the exact ramp lower bound drifted")
        expected_retention = 1 - 2 * (self.horizon - self.initial_window)
        if self.low_mode_retention_lower != expected_retention or expected_retention <= 0:
            raise ValueError("the low-mode retention bound drifted")
        expected_beta = (
            RAYLEIGH_Q_COEFFICIENT
            * self.heat_factor_lower
            * self.exponential_ramp_lower
            / RAYLEIGH_BETA_COEFFICIENT
            * self.low_mode_retention_lower
        )
        if self.beta_endpoint_strict_lower != expected_beta:
            raise ValueError("the endpoint beta lower bound drifted")
        if self.launch_energy_strict_lower != LAUNCH_ENERGY_STRICT_LOWER:
            raise ValueError("the launch-energy lower bracket drifted")
        expected_cost = expected_beta * self.launch_energy_strict_lower
        if self.signed_cost_strict_lower != expected_cost:
            raise ValueError("the signed dual-cost lower bound drifted")
        if self.b146_signed_cap != DYNAMIC_TRANSVERSE_X_CAP:
            raise ValueError("the B146 signed comparison cap drifted")
        expected_gap = expected_cost - self.b146_signed_cap
        if self.signed_cost_gap != expected_gap or expected_gap <= 0:
            raise ValueError("the restricted witness no longer obstructs the ansatz")
        return self


class B147TruthLedger(_FrozenCertificateModel):
    endpoint_support_optimality_proved: Literal[True]
    fixed_covector_scalar_energy_universal_rayleigh_comparison_obstructed: Literal[True]
    time_dependent_multimode_dual_obstructed: Literal[False]
    signed_support_improvement_proved: Literal[False]
    b106_entry_proved: Literal[False]
    strong_or_mild_solution_through_t4_proved: Literal[False]
    uniqueness_through_t4_proved: Literal[False]
    b95_entry_proved: Literal[False]
    continuation_proved: Literal[False]
    global_regularity_proved: Literal[False]
    arbitrary_data_regularity_proved: Literal[False]
    clay_solution_proved: Literal[False]


class B147SignedEnergyAdjointCertificate(_FrozenCertificateModel):
    schema_version: Literal["b147-signed-energy-adjoint-v1"]
    dual_ansatz: Literal["backward-heat-target-covector-plus-scalar-energy"]
    outcome: Literal["restricted_witness_obstruction"]
    source: B147SourceReplayLedger
    endpoint_support: EndpointSupportLedger
    terminal_riesz: TerminalRieszLedger
    restricted_witness: RestrictedPairWitnessLedger
    obstruction: RestrictedWitnessObstructionLedger
    truth: B147TruthLedger
    mathematical_digest: Sha256Digest

    @model_validator(mode="after")
    def reconstructs_certificate(self: Self) -> Self:
        expected_digest = _mathematical_digest(
            self.source,
            self.endpoint_support,
            self.terminal_riesz,
            self.restricted_witness,
            self.obstruction,
            self.truth,
        )
        if self.mathematical_digest != expected_digest:
            raise ValueError("the B147 mathematical digest does not reconstruct")
        if self.mathematical_digest != EXPECTED_MATHEMATICAL_DIGEST:
            raise ValueError(
                f"the frozen B147 mathematical digest drifted to {self.mathematical_digest}"
            )
        if self.source.mode_norm_cap != self.endpoint_support.mode_norm_cap:
            raise ValueError("the endpoint support detached from B146")
        if self.source.rational_component_cap != self.obstruction.b146_signed_cap:
            raise ValueError("the obstruction threshold detached from B146")
        if self.source.launch_energy_strict_lower != self.obstruction.launch_energy_strict_lower:
            raise ValueError("the obstruction energy bracket detached from B146")
        return self


def _real_mode_vector_dot(
    mode: FourierMode,
    value: ExactGaussianFourierVector,
) -> ExactRational:
    if any(component[1] != 0 for component in value):
        raise SignedEnergyAdjointError("the B147 witness vectors must be real")
    return sum(
        (Fraction(component) * value[index][0] for index, component in enumerate(mode)),
        start=Fraction(0),
    )


def _mode_vector_dot(
    mode: FourierMode,
    value: ExactGaussianFourierVector,
) -> GaussianRationalCoefficient:
    return (
        sum(
            (Fraction(component) * value[index][0] for index, component in enumerate(mode)),
            start=Fraction(0),
        ),
        sum(
            (Fraction(component) * value[index][1] for index, component in enumerate(mode)),
            start=Fraction(0),
        ),
    )


def _vector_norm_square(value: ExactGaussianFourierVector) -> ExactRational:
    return sum(
        (real * real + imaginary * imaginary for real, imaginary in value),
        start=Fraction(0),
    )


def _negative_imaginary_transverse_pairing(
    value: ExactGaussianFourierVector,
) -> ExactRational:
    return -sum(
        (TRANSVERSE_VECTOR[index] * component[1] for index, component in enumerate(value)),
        start=Fraction(0),
    )


def _gaussian_multiply(
    left: GaussianRationalCoefficient,
    right: GaussianRationalCoefficient,
) -> GaussianRationalCoefficient:
    return (
        left[0] * right[0] - left[1] * right[1],
        left[0] * right[1] + left[1] * right[0],
    )


def _gaussian_conjugate(
    value: GaussianRationalCoefficient,
) -> GaussianRationalCoefficient:
    return value[0], -value[1]


def _full_hermitian_pairing(
    covector_plus: ExactGaussianFourierVector,
    coefficient_plus: ExactGaussianFourierVector,
) -> GaussianRationalCoefficient:
    result = ZERO_GAUSSIAN
    covector_minus = tuple(_gaussian_conjugate(value) for value in covector_plus)
    coefficient_minus = tuple(_gaussian_conjugate(value) for value in coefficient_plus)
    for covector, coefficient in zip(covector_plus, coefficient_plus, strict=True):
        product_value = _gaussian_multiply(_gaussian_conjugate(covector), coefficient)
        result = result[0] + product_value[0], result[1] + product_value[1]
    for covector, coefficient in zip(covector_minus, coefficient_minus, strict=True):
        product_value = _gaussian_multiply(_gaussian_conjugate(covector), coefficient)
        result = result[0] + product_value[0], result[1] + product_value[1]
    return result


def _transverse_basis_probes() -> tuple[
    ExactGaussianFourierVector,
    ExactGaussianFourierVector,
    ExactGaussianFourierVector,
    ExactGaussianFourierVector,
]:
    return (
        (
            (Fraction(1), Fraction(0)),
            (Fraction(1, 5), Fraction(0)),
            ZERO_GAUSSIAN,
        ),
        (
            (Fraction(0), Fraction(1)),
            (Fraction(0), Fraction(1, 5)),
            ZERO_GAUSSIAN,
        ),
        (ZERO_GAUSSIAN, ZERO_GAUSSIAN, (Fraction(1), Fraction(0))),
        (ZERO_GAUSSIAN, ZERO_GAUSSIAN, (Fraction(0), Fraction(1))),
    )


def _terminal_probe_pairing(coefficient: ExactGaussianFourierVector) -> ExactRational:
    if _mode_vector_dot(TARGET_MODE, coefficient) != ZERO_GAUSSIAN:
        raise SignedEnergyAdjointError("a terminal Riesz probe is not transverse")
    pairing = _full_hermitian_pairing(PLUS_COVECTOR, coefficient)
    if pairing[1] != 0:
        raise SignedEnergyAdjointError("a terminal Riesz probe pairing is not real")
    if pairing[0] != -coefficient[0][1]:
        raise SignedEnergyAdjointError("the terminal Riesz identity failed on a basis probe")
    return pairing[0]


def _restricted_low_modes() -> tuple[FourierMode, ...]:
    return tuple(
        (x_component, y_component, z_component)
        for x_component in range(-2, 3)
        for y_component in range(-2, 3)
        for z_component in range(-2, 3)
        if 0 < x_component**2 + y_component**2 + z_component**2 <= 4
    )


def _mathematical_digest(
    source: B147SourceReplayLedger,
    endpoint_support: EndpointSupportLedger,
    terminal_riesz: TerminalRieszLedger,
    restricted_witness: RestrictedPairWitnessLedger,
    obstruction: RestrictedWitnessObstructionLedger,
    truth: B147TruthLedger,
) -> Sha256Digest:
    payload = [
        SCHEMA_VERSION,
        DUAL_ANSATZ,
        OUTCOME,
        source.model_dump(mode="json"),
        endpoint_support.model_dump(mode="json"),
        terminal_riesz.model_dump(mode="json"),
        restricted_witness.model_dump(mode="json"),
        obstruction.model_dump(mode="json"),
        truth.model_dump(mode="json"),
    ]
    return _canonical_digest(payload)


def _build_components() -> tuple[
    B147SourceReplayLedger,
    EndpointSupportLedger,
    TerminalRieszLedger,
    RestrictedPairWitnessLedger,
    RestrictedWitnessObstructionLedger,
    B147TruthLedger,
]:
    source = B147SourceReplayLedger(
        b146_schema_version="b146-tail-allowance-v1",
        b146_mathematical_digest=B146_MATHEMATICAL_DIGEST,
        launch_energy_strict_lower=LAUNCH_ENERGY_STRICT_LOWER,
        mode_norm_cap=DYNAMIC_ENERGY_COEFFICIENT_CAP,
        rational_component_cap=DYNAMIC_TRANSVERSE_X_CAP,
        predecessor_certificate_strictly_revalidated=True,
    )
    endpoint_support = EndpointSupportLedger(
        target_mode=TARGET_MODE,
        target_rate=TARGET_RATE,
        transverse_x_fraction_of_norm_square=Fraction(25, 26),
        mode_norm_cap=DYNAMIC_ENERGY_COEFFICIENT_CAP,
        exact_component_support_square=(Fraction(25, 26) * DYNAMIC_ENERGY_COEFFICIENT_CAP**2),
        rational_component_cap=DYNAMIC_TRANSVERSE_X_CAP,
        rational_component_cap_predecessor=(
            DYNAMIC_TRANSVERSE_X_CAP - DYNAMIC_TRANSVERSE_X_GRID_STEP
        ),
        rational_cap_exceeds_exact_support=True,
        endpoint_geometry_is_support_optimal=True,
        strict_support_is_an_unattained_supremum=True,
    )
    terminal_riesz = TerminalRieszLedger(
        transverse_vector=TRANSVERSE_VECTOR,
        plus_mode_covector=PLUS_COVECTOR,
        minus_mode_covector=MINUS_COVECTOR,
        transverse_probe_pairings=(
            Fraction(0),
            Fraction(-1),
            Fraction(0),
            Fraction(0),
        ),
        hermitian_half_factor_is_required=True,
        full_pairing_equals_negative_target_imaginary_x=True,
    )
    restricted_witness = RestrictedPairWitnessLedger(
        low_mode=LOW_MODE,
        partner_mode=PARTNER_MODE,
        output_mode=TARGET_MODE,
        low_rate=_mode_squared(LOW_MODE),
        partner_rate=_mode_squared(PARTNER_MODE),
        output_rate=TARGET_RATE,
        low_vector=LOW_VECTOR,
        partner_vector=PARTNER_VECTOR,
        low_transverse_dot=Fraction(0),
        partner_transverse_dot=Fraction(0),
        vector_norm_square=TARGET_RATE,
        target_quadratic_coefficient=TARGET_QUADRATIC_COEFFICIENT,
        terminal_covector_pairing=5_019_881_360,
        hermitian_energy=4 * TARGET_RATE,
        hermitian_enstrophy=2 * TARGET_RATE * (TARGET_RATE + 2),
        rayleigh_q_coefficient=RAYLEIGH_Q_COEFFICIENT,
        rayleigh_beta_coefficient=RAYLEIGH_BETA_COEFFICIENT,
        restricted_low_mode_count=32,
        restricted_rate_shell_counts=((1, 6), (2, 12), (3, 8), (4, 6)),
        selected_witness_belongs_to_restricted_set=True,
        pair_block_matches_direct_bilinear_evaluation=True,
    )
    obstruction = RestrictedWitnessObstructionLedger(
        horizon=T4,
        initial_window=INITIAL_WINDOW,
        heat_factor_lower=HEAT_FACTOR_LOWER,
        exponential_ramp_lower=EXPONENTIAL_RAMP_LOWER,
        low_mode_retention_lower=LOW_MODE_RETENTION_LOWER,
        beta_endpoint_strict_lower=BETA_ENDPOINT_STRICT_LOWER,
        launch_energy_strict_lower=LAUNCH_ENERGY_STRICT_LOWER,
        signed_cost_strict_lower=SIGNED_COST_STRICT_LOWER,
        b146_signed_cap=DYNAMIC_TRANSVERSE_X_CAP,
        signed_cost_gap=SIGNED_COST_STRICT_LOWER - DYNAMIC_TRANSVERSE_X_CAP,
        admissible_initial_multiplier_is_nonnegative=True,
        restricted_witness_obstruction=True,
    )
    truth = B147TruthLedger(
        endpoint_support_optimality_proved=True,
        fixed_covector_scalar_energy_universal_rayleigh_comparison_obstructed=True,
        time_dependent_multimode_dual_obstructed=False,
        signed_support_improvement_proved=False,
        b106_entry_proved=False,
        strong_or_mild_solution_through_t4_proved=False,
        uniqueness_through_t4_proved=False,
        b95_entry_proved=False,
        continuation_proved=False,
        global_regularity_proved=False,
        arbitrary_data_regularity_proved=False,
        clay_solution_proved=False,
    )
    return source, endpoint_support, terminal_riesz, restricted_witness, obstruction, truth


def _reconstructed_mathematical_digest() -> Sha256Digest:
    return _mathematical_digest(*_build_components())


def _validated_b146_source(
    certificate: B146TailAllowanceCertificate,
) -> B147SourceReplayLedger:
    validated = B146TailAllowanceCertificate.model_validate_json(
        certificate.model_dump_json(),
        strict=True,
    )
    energy = validated.ledger.energy_annulus
    portal = validated.ledger.signed_transverse_portal
    return B147SourceReplayLedger(
        b146_schema_version=validated.schema_version,
        b146_mathematical_digest=validated.mathematical_digest,
        launch_energy_strict_lower=energy.launch_l2_strict_lower**2,
        mode_norm_cap=energy.dynamic_energy_coefficient_cap,
        rational_component_cap=portal.dynamic_transverse_x_cap,
        predecessor_certificate_strictly_revalidated=True,
    )


def build_b147_signed_energy_adjoint_certificate(
    b146_certificate: B146TailAllowanceCertificate,
) -> B147SignedEnergyAdjointCertificate:
    source, endpoint_support, terminal_riesz, restricted_witness, obstruction, truth = (
        _build_components()
    )
    if _validated_b146_source(b146_certificate) != source:
        raise SignedEnergyAdjointError("the supplied B146 certificate drifted")
    return B147SignedEnergyAdjointCertificate(
        schema_version=SCHEMA_VERSION,
        dual_ansatz=DUAL_ANSATZ,
        outcome=OUTCOME,
        source=source,
        endpoint_support=endpoint_support,
        terminal_riesz=terminal_riesz,
        restricted_witness=restricted_witness,
        obstruction=obstruction,
        truth=truth,
        mathematical_digest=_mathematical_digest(
            source,
            endpoint_support,
            terminal_riesz,
            restricted_witness,
            obstruction,
            truth,
        ),
    )
