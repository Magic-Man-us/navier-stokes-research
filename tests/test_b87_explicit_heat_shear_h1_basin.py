from __future__ import annotations

import hashlib
from fractions import Fraction
from math import factorial
from pathlib import Path
from typing import Annotated, Literal, Self

import pytest
import test_b56_attenuated_two_scale_launch as launch
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

type Rational = Fraction
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type PositiveInteger = Annotated[int, Field(gt=0)]
type Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
type ScopeStatement = Annotated[str, Field(min_length=1)]
type Mode = tuple[int, int, int]

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
PROOF_PATH = REPOSITORY_ROOT / "proofs/b87-explicit-heat-shear-h1-basin.md"
SOURCE_SMALL_DATA_PROOF_PATH = REPOSITORY_ROOT / "proofs/super-osgood-blowup-concentration.md"
SOURCE_LAUNCH_TEST_PATH = REPOSITORY_ROOT / "tests/test_b56_attenuated_two_scale_launch.py"

SOURCE_SMALL_DATA_PROOF_DIGEST: Digest = (
    "d7f98d8433a4113697d306f896ff5a7ea31ff982cd5cfd7a159237be6dcd48df"
)
SOURCE_LAUNCH_TEST_DIGEST: Digest = (
    "18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d"
)

SCHEMA_VERSION: Literal["b87-explicit-heat-shear-h1-basin-v1"] = (
    "b87-explicit-heat-shear-h1-basin-v1"
)
FIRST_MODE = (0, 0, 1)
SECOND_MODE = (0, 0, 2)
FIRST_FOURIER_COEFFICIENT = Fraction(1)
SECOND_FOURIER_COEFFICIENT = Fraction(2, 9)
FIRST_COSINE_COEFFICIENT = 2 * FIRST_FOURIER_COEFFICIENT
SECOND_COSINE_COEFFICIENT = 2 * SECOND_FOURIER_COEFFICIENT

THETA = Fraction(2, 5)
GAMMA_PI_NEGATIVE_FOUR_COEFFICIENT = Fraction(27, 8)
C_THETA_PI_NEGATIVE_FOUR_COEFFICIENT = Fraction(3_375, 256)
A_FIRST_COEFFICIENT = Fraction(3)
A_SECOND_COEFFICIENT = Fraction(16, 9)
B_DAMPING = Fraction(6, 5)
B_FIRST_COEFFICIENT = Fraction(6)
B_SECOND_COEFFICIENT = Fraction(32, 9)
B_CONSTANT_UPPER = Fraction(62, 9)
DOUBLED_B_CONSTANT_UPPER = 2 * B_CONSTANT_UPPER

E_SERIES_ORDER = 6
E_SERIES_PARTIAL = Fraction(1_957, 720)
E_SERIES_TAIL_UPPER = Fraction(1, 4_410)
E_SERIES_UPPER = Fraction(31_967, 11_760)
E_RATIONAL_UPPER = Fraction(87, 32)
POWER_WITNESS = 273_119_254_308_123_441_789_706_196_872_736_480_618_947_312_339_482_029_129_113
EXPONENT_PER_POWER = Fraction(31, 45)
EXPONENTIAL_POWER = 20
EXPONENTIAL_UPPER = 2**EXPONENTIAL_POWER
INTEGRAL_PREFACTOR = Fraction(5, 12)
INTEGRAL_UPPER = INTEGRAL_PREFACTOR * EXPONENTIAL_UPPER

PI_LOWER = Fraction(3)
C_THETA_UPPER = Fraction(125, 768)
COMPARISON_PRODUCT_UPPER = Fraction(1_280_000, 9)
H1_FOURTH_POWER_GATE = Fraction(9, 1_280_000)

HORIZONTAL_SHEAR_PROJECTION: Literal["M_xy"] = "M_xy"
TRANSPORT_CROSS_COEFFICIENT = Fraction(1, 2)
STRETCHING_FIRST_DERIVATIVE_COEFFICIENT = Fraction(1, 2)
STRETCHING_SECOND_DERIVATIVE_COEFFICIENT = Fraction(1, 2)

NONCLAIMS = (
    "no entry of the frozen two-scale datum into the H1 basin is proved",
    "no arbitrary-data continuation or regularity theorem is proved",
    "no threshold equality case is proved",
    "no Clay Millennium problem solution is claimed",
)


class SourceLocks(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    small_data_proof_digest: Digest
    launch_test_digest: Digest

    @model_validator(mode="after")
    def locks_exact_sources(self) -> Self:
        if (
            self.small_data_proof_digest,
            self.launch_test_digest,
        ) != (
            SOURCE_SMALL_DATA_PROOF_DIGEST,
            SOURCE_LAUNCH_TEST_DIGEST,
        ):
            raise ValueError("the B87 source locks changed")
        return self


class ShearLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    first_mode: Mode
    second_mode: Mode
    first_fourier_coefficient: PositiveRational
    second_fourier_coefficient: PositiveRational
    first_cosine_coefficient: PositiveRational
    second_cosine_coefficient: PositiveRational
    a_first_coefficient: PositiveRational
    a_second_coefficient: PositiveRational

    @model_validator(mode="after")
    def reconstructs_exact_heat_shear(self) -> Self:
        expected = (
            FIRST_MODE,
            SECOND_MODE,
            FIRST_FOURIER_COEFFICIENT,
            SECOND_FOURIER_COEFFICIENT,
            FIRST_COSINE_COEFFICIENT,
            SECOND_COSINE_COEFFICIENT,
            A_FIRST_COEFFICIENT,
            A_SECOND_COEFFICIENT,
        )
        observed = (
            self.first_mode,
            self.second_mode,
            self.first_fourier_coefficient,
            self.second_fourier_coefficient,
            self.first_cosine_coefficient,
            self.second_cosine_coefficient,
            self.a_first_coefficient,
            self.a_second_coefficient,
        )
        if observed != expected:
            raise ValueError("the exact B87 heat shear changed")
        return self


class RecenteredShearLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    horizontal_projection: Literal["M_xy"]
    transport_cross_coefficient: PositiveRational
    stretching_first_derivative_coefficient: PositiveRational
    stretching_second_derivative_coefficient: PositiveRational
    reynolds_stress_mean_drift_stays_in_perturbation: Literal[True]

    @model_validator(mode="after")
    def reconstructs_general_recentered_shear_bound(self) -> Self:
        if (
            self.horizontal_projection,
            self.transport_cross_coefficient,
            self.stretching_first_derivative_coefficient,
            self.stretching_second_derivative_coefficient,
        ) != (
            HORIZONTAL_SHEAR_PROJECTION,
            TRANSPORT_CROSS_COEFFICIENT,
            STRETCHING_FIRST_DERIVATIVE_COEFFICIENT,
            STRETCHING_SECOND_DERIVATIVE_COEFFICIENT,
        ):
            raise ValueError("the B87 recentered-shear estimate changed")
        return self


class CubicSplitLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    theta: PositiveRational
    gamma_pi_negative_four_coefficient: PositiveRational
    c_theta_pi_negative_four_coefficient: PositiveRational
    b_damping: PositiveRational
    b_first_coefficient: PositiveRational
    b_second_coefficient: PositiveRational

    @model_validator(mode="after")
    def reconstructs_cubic_split(self) -> Self:
        expected_c_theta = self.gamma_pi_negative_four_coefficient / (4 * self.theta**3)
        if (
            self.theta,
            self.gamma_pi_negative_four_coefficient,
            self.c_theta_pi_negative_four_coefficient,
            self.b_damping,
            self.b_first_coefficient,
            self.b_second_coefficient,
        ) != (
            THETA,
            GAMMA_PI_NEGATIVE_FOUR_COEFFICIENT,
            expected_c_theta,
            B_DAMPING,
            2 * A_FIRST_COEFFICIENT,
            2 * A_SECOND_COEFFICIENT,
        ):
            raise ValueError("the B87 artificial-viscosity split changed")
        if expected_c_theta != C_THETA_PI_NEGATIVE_FOUR_COEFFICIENT:
            raise ValueError("the exact B87 cubic coefficient changed")
        return self


class ExponentialWitnessLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    b_constant_upper: PositiveRational
    doubled_b_constant_upper: PositiveRational
    e_series_order: PositiveInteger
    e_series_partial: PositiveRational
    e_series_tail_upper: PositiveRational
    e_series_upper: PositiveRational
    e_rational_upper: PositiveRational
    exponent_per_power: PositiveRational
    exponential_power: PositiveInteger
    power_witness: PositiveInteger
    exponential_upper: PositiveInteger
    integral_prefactor: PositiveRational
    integral_upper: PositiveRational

    @model_validator(mode="after")
    def reconstructs_rational_exponential_bound(self) -> Self:
        series_partial = sum(
            (Fraction(1, factorial(index)) for index in range(self.e_series_order + 1)),
            start=Fraction(),
        )
        series_upper = series_partial + self.e_series_tail_upper
        power_witness = 2**45 * E_RATIONAL_UPPER.denominator**31 - E_RATIONAL_UPPER.numerator**31
        expected = (
            B_CONSTANT_UPPER,
            DOUBLED_B_CONSTANT_UPPER,
            E_SERIES_ORDER,
            series_partial,
            E_SERIES_TAIL_UPPER,
            series_upper,
            E_RATIONAL_UPPER,
            EXPONENT_PER_POWER,
            EXPONENTIAL_POWER,
            power_witness,
            EXPONENTIAL_UPPER,
            INTEGRAL_PREFACTOR,
            INTEGRAL_UPPER,
        )
        observed = (
            self.b_constant_upper,
            self.doubled_b_constant_upper,
            self.e_series_order,
            self.e_series_partial,
            self.e_series_tail_upper,
            self.e_series_upper,
            self.e_rational_upper,
            self.exponent_per_power,
            self.exponential_power,
            self.power_witness,
            self.exponential_upper,
            self.integral_prefactor,
            self.integral_upper,
        )
        if observed != expected:
            raise ValueError("the B87 rational exponential witness changed")
        if not (
            series_upper < self.e_rational_upper
            and power_witness == POWER_WITNESS > 0
            and self.exponent_per_power * self.exponential_power == self.doubled_b_constant_upper
            and self.integral_upper == self.integral_prefactor * self.exponential_upper
        ):
            raise ValueError("the B87 exponential inequalities failed")
        return self


class GateLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    pi_lower: PositiveRational
    c_theta_upper: PositiveRational
    comparison_product_upper: PositiveRational
    h1_fourth_power_gate: PositiveRational

    @model_validator(mode="after")
    def reconstructs_strict_rational_gate(self) -> Self:
        c_theta_upper = C_THETA_PI_NEGATIVE_FOUR_COEFFICIENT / self.pi_lower**4
        comparison_upper = 2 * c_theta_upper * INTEGRAL_UPPER
        if (
            self.pi_lower,
            self.c_theta_upper,
            self.comparison_product_upper,
            self.h1_fourth_power_gate,
        ) != (
            PI_LOWER,
            c_theta_upper,
            comparison_upper,
            1 / comparison_upper,
        ):
            raise ValueError("the B87 strict H1 gate changed")
        if (
            c_theta_upper != C_THETA_UPPER
            or comparison_upper != COMPARISON_PRODUCT_UPPER
            or self.h1_fourth_power_gate != H1_FOURTH_POWER_GATE
        ):
            raise ValueError("the exact B87 H1 gate changed")
        return self


class ScopeLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    datum_entry_proved: Literal[False]
    arbitrary_data_regularity_proved: Literal[False]
    equality_case_proved: Literal[False]
    clay_solution_claimed: Literal[False]
    nonclaims: tuple[ScopeStatement, ...]

    @model_validator(mode="after")
    def preserves_theorem_boundary(self) -> Self:
        if self.nonclaims != NONCLAIMS:
            raise ValueError("the B87 theorem boundary changed")
        return self


class HeatShearH1BasinCertificate(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)

    schema_version: Literal["b87-explicit-heat-shear-h1-basin-v1"]
    sources: SourceLocks
    recentered: RecenteredShearLedger
    shear: ShearLedger
    cubic: CubicSplitLedger
    exponential: ExponentialWitnessLedger
    gate: GateLedger
    scope: ScopeLedger

    @model_validator(mode="after")
    def preserves_exact_certificate(self) -> Self:
        if self.schema_version != SCHEMA_VERSION:
            raise ValueError("the B87 certificate schema changed")
        return self


def _sha256(path: Path) -> Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _certificate_values() -> HeatShearH1BasinCertificate:
    return HeatShearH1BasinCertificate(
        schema_version=SCHEMA_VERSION,
        sources=SourceLocks(
            small_data_proof_digest=_sha256(SOURCE_SMALL_DATA_PROOF_PATH),
            launch_test_digest=_sha256(SOURCE_LAUNCH_TEST_PATH),
        ),
        recentered=RecenteredShearLedger(
            horizontal_projection=HORIZONTAL_SHEAR_PROJECTION,
            transport_cross_coefficient=TRANSPORT_CROSS_COEFFICIENT,
            stretching_first_derivative_coefficient=(STRETCHING_FIRST_DERIVATIVE_COEFFICIENT),
            stretching_second_derivative_coefficient=(STRETCHING_SECOND_DERIVATIVE_COEFFICIENT),
            reynolds_stress_mean_drift_stays_in_perturbation=True,
        ),
        shear=ShearLedger(
            first_mode=FIRST_MODE,
            second_mode=SECOND_MODE,
            first_fourier_coefficient=FIRST_FOURIER_COEFFICIENT,
            second_fourier_coefficient=SECOND_FOURIER_COEFFICIENT,
            first_cosine_coefficient=FIRST_COSINE_COEFFICIENT,
            second_cosine_coefficient=SECOND_COSINE_COEFFICIENT,
            a_first_coefficient=A_FIRST_COEFFICIENT,
            a_second_coefficient=A_SECOND_COEFFICIENT,
        ),
        cubic=CubicSplitLedger(
            theta=THETA,
            gamma_pi_negative_four_coefficient=GAMMA_PI_NEGATIVE_FOUR_COEFFICIENT,
            c_theta_pi_negative_four_coefficient=C_THETA_PI_NEGATIVE_FOUR_COEFFICIENT,
            b_damping=B_DAMPING,
            b_first_coefficient=B_FIRST_COEFFICIENT,
            b_second_coefficient=B_SECOND_COEFFICIENT,
        ),
        exponential=ExponentialWitnessLedger(
            b_constant_upper=B_CONSTANT_UPPER,
            doubled_b_constant_upper=DOUBLED_B_CONSTANT_UPPER,
            e_series_order=E_SERIES_ORDER,
            e_series_partial=E_SERIES_PARTIAL,
            e_series_tail_upper=E_SERIES_TAIL_UPPER,
            e_series_upper=E_SERIES_UPPER,
            e_rational_upper=E_RATIONAL_UPPER,
            exponent_per_power=EXPONENT_PER_POWER,
            exponential_power=EXPONENTIAL_POWER,
            power_witness=POWER_WITNESS,
            exponential_upper=EXPONENTIAL_UPPER,
            integral_prefactor=INTEGRAL_PREFACTOR,
            integral_upper=INTEGRAL_UPPER,
        ),
        gate=GateLedger(
            pi_lower=PI_LOWER,
            c_theta_upper=C_THETA_UPPER,
            comparison_product_upper=COMPARISON_PRODUCT_UPPER,
            h1_fourth_power_gate=H1_FOURTH_POWER_GATE,
        ),
        scope=ScopeLedger(
            datum_entry_proved=False,
            arbitrary_data_regularity_proved=False,
            equality_case_proved=False,
            clay_solution_claimed=False,
            nonclaims=NONCLAIMS,
        ),
    )


def test_source_locks_and_exact_shear_coefficients_replay() -> None:
    certificate = _certificate_values()
    field = launch._composite(launch.AMPLITUDE)
    slow_modes = {mode: value for mode, value in field.items() if mode[:2] == (0, 0)}
    expected_positive_vectors = {
        FIRST_MODE: (
            (FIRST_FOURIER_COEFFICIENT, Fraction()),
            (Fraction(), Fraction()),
            (Fraction(), Fraction()),
        ),
        SECOND_MODE: (
            (SECOND_FOURIER_COEFFICIENT, Fraction()),
            (Fraction(), Fraction()),
            (Fraction(), Fraction()),
        ),
    }

    assert certificate.sources.small_data_proof_digest == SOURCE_SMALL_DATA_PROOF_DIGEST
    assert certificate.sources.launch_test_digest == SOURCE_LAUNCH_TEST_DIGEST
    assert certificate.recentered.transport_cross_coefficient == Fraction(1, 2)
    assert certificate.recentered.stretching_first_derivative_coefficient == Fraction(1, 2)
    assert certificate.recentered.stretching_second_derivative_coefficient == Fraction(1, 2)
    assert set(slow_modes) == {(0, 0, -2), (0, 0, -1), FIRST_MODE, SECOND_MODE}
    for mode, expected in expected_positive_vectors.items():
        assert slow_modes[mode] == expected
        assert slow_modes[(-mode[0], -mode[1], -mode[2])] == expected


def test_certificate_round_trip_reconstructs_every_exact_gate() -> None:
    certificate = HeatShearH1BasinCertificate.model_validate_json(
        _certificate_values().model_dump_json()
    )

    assert certificate.shear.a_first_coefficient == 3
    assert certificate.shear.a_second_coefficient == Fraction(16, 9)
    assert certificate.cubic.c_theta_pi_negative_four_coefficient == Fraction(3_375, 256)
    assert certificate.exponential.e_series_upper == Fraction(31_967, 11_760)
    assert certificate.exponential.power_witness == POWER_WITNESS > 0
    assert certificate.exponential.integral_upper == Fraction(5, 12) * 2**20
    assert certificate.gate.c_theta_upper == Fraction(125, 768)
    assert certificate.gate.comparison_product_upper == Fraction(1_280_000, 9)
    assert certificate.gate.h1_fourth_power_gate == Fraction(9, 1_280_000)


def test_fail_closed_models_reject_gate_shear_source_and_scope_forgery() -> None:
    certificate_json = _certificate_values().model_dump_json()
    for original, forged, error in (
        ('"h1_fourth_power_gate":"9/1280000"', '"h1_fourth_power_gate":"1/100"', "gate"),
        ('"theta":"2/5"', '"theta":"1/2"', "split"),
        (
            '"first_fourier_coefficient":"1"',
            '"first_fourier_coefficient":"2"',
            "heat shear",
        ),
        (
            SOURCE_SMALL_DATA_PROOF_DIGEST,
            "0" * 64,
            "source locks",
        ),
        (
            '"transport_cross_coefficient":"1/2"',
            '"transport_cross_coefficient":"2/3"',
            "recentered-shear",
        ),
        ('"datum_entry_proved":false', '"datum_entry_proved":true', "literal_error"),
    ):
        forged_json = certificate_json.replace(original, forged)
        assert forged_json != certificate_json
        with pytest.raises(ValidationError, match=error):
            HeatShearH1BasinCertificate.model_validate_json(forged_json)


def test_proof_records_the_exact_theorem_gate_and_truth_boundary() -> None:
    proof = " ".join(PROOF_PATH.read_text().split())
    required_statements = (
        "h=M_xy u(delta)",
        "S_h(tau)=exp(tau partial_zz)h",
        "w(0)=(I-M_xy)u(delta)",
        "a_h(tau)=||partial_z S_h||_infinity+(1/2)||partial_zz S_h||_infinity",
        "b_h(tau)=2a_h(tau)-6/5",
        "||grad[(I-M_xy)u(delta)]||_2^4 < 1/(2 C I_h)",
        "future Reynolds-stress mean drift remains inside w",
        "S(t,z)=2e^(-t)cos(z)e_1+(4/9)e^(-4t)cos(2z)e_1",
        "theta=2/5",
        "gamma=27/(8pi^4)",
        "a(t)<=3e^(-t)+(16/9)e^(-4t)",
        "b(t)=6e^(-t)+(32/9)e^(-4t)-6/5",
        "C=3375/(256pi^4)",
        "31967/11760<87/32",
        "273119254308123441789706196872736480618947312339482029129113",
        "2 C I_delta<1280000/9",
        "||grad[u(delta)-S(delta)]||_2^4<9/1280000",
        "no entry of the frozen two-scale datum into the H1 basin is proved",
        "no arbitrary-data continuation or regularity theorem is proved",
        "no Clay Millennium problem solution is claimed",
    )

    for statement in required_statements:
        assert statement in proof
