from __future__ import annotations

import hashlib
from fractions import Fraction
from typing import Self

from pydantic import BaseModel, ConfigDict, model_validator

from ns_persistence.certification.endpoint_restart import (
    B141EndpointRestartCertificate,
    build_b141_endpoint_restart_certificate,
)
from ns_persistence.certification.projected_center_tail import LaunchTreeLabel
from ns_persistence.types import (
    ExactGaussianFourierField,
    FourierMode,
    PositiveExactRational,
    PositiveInteger,
    Sha256Digest,
)

EXPECTED_B141_MATHEMATICAL_DIGEST = (
    "d4f98925278e8559764a4cc59b7032894dc3c51aa3485f52c635a323ff9979b0"
)
EXPECTED_NO_ENTRY_DIGEST = "eff6027e158a0b72dcab71a611c6ed43e4db8515dcd04552c4afef0b039f4b3f"
EXPECTED_MATHEMATICAL_DIGEST = "4866daf664d79976132b3fa0faae0318fab836711a5ed9cdfdd26d295ad90a01"
SELECTED_MODE: FourierMode = 6_591, 2_197, 0
SELECTED_MAGNITUDE_LOWER = 423_800
B140_CENTER_STRICT_UPPER = 2_231_209
B140_FIRST_TREE_STRICT_LOWER = 2_142_563
B140_CORRECTION_UPPER = Fraction(3, 2)
RESTART_FREQUENCY_STRICT_UPPER = 6_948
B95_NECESSARY_R_STRICT_CEILING = 23
ADAPTIVE_DERIVATIVE_COEFFICIENTS = 2, 8, 8, 2
ADAPTIVE_RATIO_STRICT_CEILING = Fraction(4, 3)
EXPONENTIAL_STRICT_CEILING = Fraction(87, 32)
TELESCOPING_MULTIPLIER_STRICT_CEILING = Fraction(87, 768)
VARIABLE_BALL_E_COEFFICIENT_STRICT_CEILING = Fraction(1, 16)
VARIABLE_BALL_TELESCOPING_MULTIPLIER_STRICT_CEILING = Fraction(87, 512)

type PositivePolynomialCoefficients = tuple[
    PositiveInteger,
    PositiveInteger,
    PositiveInteger,
    PositiveInteger,
]


class _FrozenCertificateModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        revalidate_instances="always",
        strict=True,
        validate_default=True,
    )


class RestartBasinBoundaryLedger(_FrozenCertificateModel):
    b141: B141EndpointRestartCertificate
    b141_mathematical_digest: Sha256Digest
    selected_mode: FourierMode
    selected_frequency_square: PositiveInteger
    selected_coefficient_square: PositiveExactRational
    selected_coefficient_magnitude_strict_lower: PositiveInteger
    selected_mode_weight: PositiveExactRational
    b140_horizon: PositiveExactRational
    b140_heat_exponent_upper: PositiveExactRational
    b140_center_strict_upper: PositiveInteger
    b140_first_tree_coefficient: PositiveExactRational
    b140_first_tree_strict_lower: PositiveInteger
    b140_higher_tree_upper: PositiveInteger
    b140_correction_upper: PositiveExactRational
    b140_selected_mode_lower: PositiveExactRational
    restart_duration: PositiveExactRational
    restart_heat_exponent_upper: PositiveExactRational
    restart_path_upper: PositiveExactRational
    restart_frequency_strict_upper: PositiveInteger
    restart_nonlinear_increment_upper: PositiveExactRational
    b141_selected_mode_lower: PositiveExactRational
    b95_necessary_r_strict_ceiling: PositiveInteger
    no_entry_digest: Sha256Digest
    adaptive_ratio_derivative_coefficients: PositivePolynomialCoefficients
    adaptive_ratio_strict_ceiling: PositiveExactRational
    exponential_strict_ceiling: PositiveExactRational
    telescoping_multiplier_strict_ceiling: PositiveExactRational
    adaptive_initial_norm_cap: PositiveInteger
    adaptive_total_time_upper: PositiveExactRational
    adaptive_horizon_supremum_upper: PositiveExactRational
    variable_ball_e_coefficient_strict_ceiling: PositiveExactRational
    variable_ball_telescoping_multiplier_strict_ceiling: PositiveExactRational
    variable_ball_total_time_upper: PositiveExactRational
    variable_ball_horizon_supremum_upper: PositiveExactRational

    @model_validator(mode="after")
    def reconstructs_boundary(self: Self) -> Self:
        _validate_selected_mode_at_b140(self)
        _validate_selected_mode_at_b141(self)
        _validate_adaptive_scalar_obstruction(self)
        _validate_variable_ball_obstruction(self)
        return self


class B142RestartBasinBoundaryCertificate(_FrozenCertificateModel):
    ledger: RestartBasinBoundaryLedger
    mathematical_digest: Sha256Digest

    @model_validator(mode="after")
    def reconstructs_mathematical_digest(self: Self) -> Self:
        actual = hashlib.sha256(self.ledger.model_dump_json().encode()).hexdigest()
        if self.mathematical_digest != actual:
            raise ValueError("the B142 mathematical digest is inconsistent")
        if self.mathematical_digest != EXPECTED_MATHEMATICAL_DIGEST:
            raise ValueError("the frozen B142 mathematical payload drifted")
        return self


def _validate_selected_mode_at_b140(ledger: RestartBasinBoundaryLedger) -> None:
    if ledger.b141_mathematical_digest != ledger.b141.mathematical_digest:
        raise ValueError("the nested B141 digest is inconsistent")
    if ledger.b141_mathematical_digest != EXPECTED_B141_MATHEMATICAL_DIGEST:
        raise ValueError("the frozen B141 mathematical payload drifted")
    b140 = ledger.b141.ledger.b140.ledger
    if ledger.selected_mode != SELECTED_MODE:
        raise ValueError("the B95 witness mode drifted")
    if ledger.selected_frequency_square != sum(value**2 for value in ledger.selected_mode):
        raise ValueError("the B95 witness frequency drifted")
    if ledger.selected_coefficient_magnitude_strict_lower != SELECTED_MAGNITUDE_LOWER:
        raise ValueError("the selected launch magnitude lower bound drifted")
    if ledger.selected_coefficient_magnitude_strict_lower**2 >= ledger.selected_coefficient_square:
        raise ValueError("the selected launch magnitude lower bound is not strict")
    if ledger.selected_mode_weight != Fraction(33, 32):
        raise ValueError("the selected-mode weight drifted")
    if ledger.b140_horizon != b140.horizon:
        raise ValueError("the selected-mode B140 horizon drifted")
    if ledger.b140_heat_exponent_upper != ledger.selected_frequency_square * ledger.b140_horizon:
        raise ValueError("the selected-mode B140 heat exponent drifted")
    if ledger.b140_center_strict_upper != B140_CENTER_STRICT_UPPER:
        raise ValueError("the B140 center ceiling drifted")
    if b140.center_upper >= ledger.b140_center_strict_upper:
        raise ValueError("the B140 center ceiling is not strict")
    if ledger.b140_first_tree_coefficient != b140.coefficients[0]:
        raise ValueError("the B140 first tree coefficient drifted")
    if ledger.b140_first_tree_strict_lower != B140_FIRST_TREE_STRICT_LOWER:
        raise ValueError("the B140 first tree lower bound drifted")
    if ledger.b140_first_tree_coefficient <= ledger.b140_first_tree_strict_lower:
        raise ValueError("the B140 first tree lower bound is not strict")
    expected_higher_tree = ledger.b140_center_strict_upper - ledger.b140_first_tree_strict_lower
    if ledger.b140_higher_tree_upper != expected_higher_tree:
        raise ValueError("the B140 higher-tree upper bound drifted")
    if ledger.b140_correction_upper != B140_CORRECTION_UPPER:
        raise ValueError("the B140 correction upper bound drifted")
    if ledger.b140_correction_upper != b140.radius:
        raise ValueError("the B140 correction radius drifted")
    heat_lower = ledger.selected_coefficient_magnitude_strict_lower * (
        1 - ledger.b140_heat_exponent_upper
    )
    expected_selected_lower = (
        heat_lower
        - (ledger.b140_higher_tree_upper + ledger.b140_correction_upper)
        / ledger.selected_mode_weight
    )
    if ledger.b140_selected_mode_lower != expected_selected_lower:
        raise ValueError("the B140 selected-mode lower bound drifted")
    if ledger.b140_selected_mode_lower <= 337_000:
        raise ValueError("the B140 selected-mode exclusion failed")


def _validate_selected_mode_at_b141(ledger: RestartBasinBoundaryLedger) -> None:
    b141 = ledger.b141.ledger
    if ledger.restart_duration != b141.restart_duration:
        raise ValueError("the B141 selected-mode duration drifted")
    expected_heat_exponent = ledger.selected_frequency_square * ledger.restart_duration
    if ledger.restart_heat_exponent_upper != expected_heat_exponent:
        raise ValueError("the B141 selected-mode heat exponent drifted")
    if ledger.restart_path_upper != b141.self_map_upper:
        raise ValueError("the B141 complete path upper bound drifted")
    if ledger.restart_frequency_strict_upper != RESTART_FREQUENCY_STRICT_UPPER:
        raise ValueError("the selected-mode frequency ceiling drifted")
    frequency_ceiling = ledger.restart_frequency_strict_upper
    if not (frequency_ceiling - 1) ** 2 < ledger.selected_frequency_square < frequency_ceiling**2:
        raise ValueError("the selected-mode frequency ceiling is not sharp")
    expected_increment = (
        ledger.restart_duration
        * Fraction(frequency_ceiling, 1)
        / ledger.selected_mode_weight
        * ledger.restart_path_upper**2
    )
    if ledger.restart_nonlinear_increment_upper != expected_increment:
        raise ValueError("the B141 selected-mode nonlinear increment drifted")
    expected_selected_lower = (
        ledger.b140_selected_mode_lower * (1 - ledger.restart_heat_exponent_upper)
        - ledger.restart_nonlinear_increment_upper
    )
    if ledger.b141_selected_mode_lower != expected_selected_lower:
        raise ValueError("the B141 selected-mode lower bound drifted")
    if ledger.b141_selected_mode_lower <= 335_000:
        raise ValueError("the B141 selected-mode exclusion failed")
    if ledger.b95_necessary_r_strict_ceiling != B95_NECESSARY_R_STRICT_CEILING:
        raise ValueError("the B95 necessary tail ceiling drifted")
    if (
        min(ledger.b140_selected_mode_lower, ledger.b141_selected_mode_lower)
        <= ledger.b95_necessary_r_strict_ceiling
    ):
        raise ValueError("the B95 no-entry witness failed")
    if ledger.no_entry_digest != _no_entry_digest(ledger):
        raise ValueError("the selected-mode no-entry digest drifted")
    if ledger.no_entry_digest != EXPECTED_NO_ENTRY_DIGEST:
        raise ValueError("the frozen selected-mode no-entry oracle drifted")


def _validate_adaptive_scalar_obstruction(ledger: RestartBasinBoundaryLedger) -> None:
    if ledger.adaptive_ratio_derivative_coefficients != ADAPTIVE_DERIVATIVE_COEFFICIENTS:
        raise ValueError("the adaptive ratio derivative polynomial drifted")
    if not all(value > 0 for value in ledger.adaptive_ratio_derivative_coefficients):
        raise ValueError("the adaptive ratio derivative is not positive")
    if ledger.adaptive_ratio_strict_ceiling != ADAPTIVE_RATIO_STRICT_CEILING:
        raise ValueError("the adaptive rational-function ceiling drifted")
    if ledger.exponential_strict_ceiling != EXPONENTIAL_STRICT_CEILING:
        raise ValueError("the exponential rational ceiling drifted")
    expected_multiplier = (
        ledger.exponential_strict_ceiling * ledger.adaptive_ratio_strict_ceiling / 32
    )
    if ledger.telescoping_multiplier_strict_ceiling != expected_multiplier:
        raise ValueError("the adaptive telescoping multiplier drifted")
    if ledger.telescoping_multiplier_strict_ceiling != TELESCOPING_MULTIPLIER_STRICT_CEILING:
        raise ValueError("the frozen adaptive telescoping multiplier drifted")
    if ledger.adaptive_initial_norm_cap != ledger.b141.ledger.endpoint_norm_strict_ceiling:
        raise ValueError("the adaptive initial norm cap drifted")
    expected_total = ledger.telescoping_multiplier_strict_ceiling / (
        ledger.adaptive_initial_norm_cap**2
    )
    if ledger.adaptive_total_time_upper != expected_total:
        raise ValueError("the adaptive total-time upper bound drifted")
    expected_horizon = ledger.b140_horizon + ledger.adaptive_total_time_upper
    if ledger.adaptive_horizon_supremum_upper != expected_horizon:
        raise ValueError("the adaptive horizon supremum drifted")


def _validate_variable_ball_obstruction(ledger: RestartBasinBoundaryLedger) -> None:
    if (
        ledger.variable_ball_e_coefficient_strict_ceiling
        != VARIABLE_BALL_E_COEFFICIENT_STRICT_CEILING
    ):
        raise ValueError("the variable-ball e coefficient drifted")
    expected_multiplier = (
        ledger.exponential_strict_ceiling * ledger.variable_ball_e_coefficient_strict_ceiling
    )
    if ledger.variable_ball_telescoping_multiplier_strict_ceiling != expected_multiplier:
        raise ValueError("the variable-ball telescoping multiplier drifted")
    if (
        ledger.variable_ball_telescoping_multiplier_strict_ceiling
        != VARIABLE_BALL_TELESCOPING_MULTIPLIER_STRICT_CEILING
    ):
        raise ValueError("the frozen variable-ball telescoping multiplier drifted")
    expected_total = ledger.variable_ball_telescoping_multiplier_strict_ceiling / (
        ledger.adaptive_initial_norm_cap**2
    )
    if ledger.variable_ball_total_time_upper != expected_total:
        raise ValueError("the variable-ball total-time upper bound drifted")
    expected_horizon = ledger.b140_horizon + ledger.variable_ball_total_time_upper
    if ledger.variable_ball_horizon_supremum_upper != expected_horizon:
        raise ValueError("the variable-ball horizon supremum drifted")
    if ledger.variable_ball_total_time_upper <= ledger.adaptive_total_time_upper:
        raise ValueError("the variable-ball cap does not contain the fixed-ball cap")


def _selected_label(b141: B141EndpointRestartCertificate) -> LaunchTreeLabel:
    labels = b141.ledger.b140.ledger.b139.ledger.b138.ledger.b137.ledger.labels
    matching = tuple(label for label in labels if label.mode == SELECTED_MODE)
    if len(matching) != 1:
        raise ValueError("the selected launch mode is not unique")
    return matching[0]


def _fraction_text(value: Fraction) -> str:
    return f"{value.numerator}/{value.denominator}"


def _no_entry_digest(ledger: RestartBasinBoundaryLedger) -> Sha256Digest:
    mode = ",".join(str(value) for value in ledger.selected_mode)
    payload = (
        f"mode={mode}\n"
        f"mode_square={_fraction_text(Fraction(ledger.selected_frequency_square))}\n"
        f"launch_square={_fraction_text(ledger.selected_coefficient_square)}\n"
        "launch_magnitude_lower="
        f"{_fraction_text(Fraction(ledger.selected_coefficient_magnitude_strict_lower))}\n"
        f"b140_horizon={_fraction_text(ledger.b140_horizon)}\n"
        f"b140_heat_exponent={_fraction_text(ledger.b140_heat_exponent_upper)}\n"
        f"b140_center_strict_upper={_fraction_text(Fraction(ledger.b140_center_strict_upper))}\n"
        f"b140_first_tree_lower={_fraction_text(Fraction(ledger.b140_first_tree_strict_lower))}\n"
        f"b140_higher_tree_upper={_fraction_text(Fraction(ledger.b140_higher_tree_upper))}\n"
        f"b140_correction_upper={_fraction_text(ledger.b140_correction_upper)}\n"
        f"eta={_fraction_text(ledger.selected_mode_weight)}\n"
        f"b140_selected_lower={_fraction_text(ledger.b140_selected_mode_lower)}\n"
        f"b141_restart_duration={_fraction_text(ledger.restart_duration)}\n"
        f"b141_mode_heat_exponent={_fraction_text(ledger.restart_heat_exponent_upper)}\n"
        f"b141_path_upper={_fraction_text(ledger.restart_path_upper)}\n"
        f"frequency_upper={_fraction_text(Fraction(ledger.restart_frequency_strict_upper))}\n"
        "b141_selected_nonlinear_upper="
        f"{_fraction_text(ledger.restart_nonlinear_increment_upper)}\n"
        f"b141_selected_lower={_fraction_text(ledger.b141_selected_mode_lower)}\n"
    ).encode()
    return hashlib.sha256(payload).hexdigest()


def _build_ledger(
    launch: ExactGaussianFourierField,
) -> RestartBasinBoundaryLedger:
    b141 = build_b141_endpoint_restart_certificate(launch)
    b140 = b141.ledger.b140.ledger
    label = _selected_label(b141)
    heat_exponent = label.frequency_square * b140.horizon
    higher_tree = B140_CENTER_STRICT_UPPER - B140_FIRST_TREE_STRICT_LOWER
    heat_lower = SELECTED_MAGNITUDE_LOWER * (1 - heat_exponent)
    b140_selected_lower = heat_lower - (higher_tree + B140_CORRECTION_UPPER) / label.weight
    restart_duration = b141.ledger.restart_duration
    restart_heat_exponent = label.frequency_square * restart_duration
    restart_path_upper = b141.ledger.self_map_upper
    restart_increment = (
        restart_duration
        * Fraction(RESTART_FREQUENCY_STRICT_UPPER, 1)
        / label.weight
        * restart_path_upper**2
    )
    b141_selected_lower = b140_selected_lower * (1 - restart_heat_exponent) - restart_increment
    adaptive_initial_cap = b141.ledger.endpoint_norm_strict_ceiling
    adaptive_total_time = TELESCOPING_MULTIPLIER_STRICT_CEILING / (adaptive_initial_cap**2)
    variable_ball_total_time = (
        VARIABLE_BALL_TELESCOPING_MULTIPLIER_STRICT_CEILING / adaptive_initial_cap**2
    )
    preliminary = RestartBasinBoundaryLedger(
        b141=b141,
        b141_mathematical_digest=b141.mathematical_digest,
        selected_mode=SELECTED_MODE,
        selected_frequency_square=label.frequency_square,
        selected_coefficient_square=label.coefficient_square,
        selected_coefficient_magnitude_strict_lower=SELECTED_MAGNITUDE_LOWER,
        selected_mode_weight=label.weight,
        b140_horizon=b140.horizon,
        b140_heat_exponent_upper=heat_exponent,
        b140_center_strict_upper=B140_CENTER_STRICT_UPPER,
        b140_first_tree_coefficient=b140.coefficients[0],
        b140_first_tree_strict_lower=B140_FIRST_TREE_STRICT_LOWER,
        b140_higher_tree_upper=higher_tree,
        b140_correction_upper=B140_CORRECTION_UPPER,
        b140_selected_mode_lower=b140_selected_lower,
        restart_duration=restart_duration,
        restart_heat_exponent_upper=restart_heat_exponent,
        restart_path_upper=restart_path_upper,
        restart_frequency_strict_upper=RESTART_FREQUENCY_STRICT_UPPER,
        restart_nonlinear_increment_upper=restart_increment,
        b141_selected_mode_lower=b141_selected_lower,
        b95_necessary_r_strict_ceiling=B95_NECESSARY_R_STRICT_CEILING,
        no_entry_digest=EXPECTED_NO_ENTRY_DIGEST,
        adaptive_ratio_derivative_coefficients=ADAPTIVE_DERIVATIVE_COEFFICIENTS,
        adaptive_ratio_strict_ceiling=ADAPTIVE_RATIO_STRICT_CEILING,
        exponential_strict_ceiling=EXPONENTIAL_STRICT_CEILING,
        telescoping_multiplier_strict_ceiling=TELESCOPING_MULTIPLIER_STRICT_CEILING,
        adaptive_initial_norm_cap=adaptive_initial_cap,
        adaptive_total_time_upper=adaptive_total_time,
        adaptive_horizon_supremum_upper=b140.horizon + adaptive_total_time,
        variable_ball_e_coefficient_strict_ceiling=(VARIABLE_BALL_E_COEFFICIENT_STRICT_CEILING),
        variable_ball_telescoping_multiplier_strict_ceiling=(
            VARIABLE_BALL_TELESCOPING_MULTIPLIER_STRICT_CEILING
        ),
        variable_ball_total_time_upper=variable_ball_total_time,
        variable_ball_horizon_supremum_upper=b140.horizon + variable_ball_total_time,
    )
    return preliminary


def build_b142_restart_basin_boundary_certificate(
    launch: ExactGaussianFourierField,
) -> B142RestartBasinBoundaryCertificate:
    ledger = _build_ledger(launch)
    mathematical_digest = hashlib.sha256(ledger.model_dump_json().encode()).hexdigest()
    return B142RestartBasinBoundaryCertificate(
        ledger=ledger,
        mathematical_digest=mathematical_digest,
    )
