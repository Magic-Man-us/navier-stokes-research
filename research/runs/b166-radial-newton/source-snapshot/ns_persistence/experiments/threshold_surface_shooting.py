from __future__ import annotations

import hashlib
import json
import math
from fractions import Fraction
from pathlib import Path
from typing import Annotated, Literal, Self

import numpy as np
import numpy.typing as npt
from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

import ns_persistence.experiments.two_profile_contact_defect_gate as b159
from ns_persistence.diagnostics import compute_critical_efficiency_diagnostics
from ns_persistence.models import SpectralRunConfig
from ns_persistence.spectral import SpectralOperators
from ns_persistence.types import (
    ExactGaussianFourierField,
    ExactGaussianFourierVector,
    ExactRational,
    FourierMode,
    FourierVelocityField,
    PositiveInteger,
    Sha256Digest,
)

SCHEMA_VERSION: Literal["b161-threshold-surface-shooting-v1"] = "b161-threshold-surface-shooting-v1"
OUTCOME: Literal["exact_threshold_surface_boundary_with_observational_shooting"] = (
    "exact_threshold_surface_boundary_with_observational_shooting"
)
EXPECTED_MATHEMATICAL_DIGEST = "4b2aa724823be32a5df58b34724fef6a3e71aacbf1bc0d363a2ed929a1c4f136"
EXPECTED_CERTIFICATE_DIGEST = "d6ad0adb09982e0baf016d2be2c4632e13ac7bcdbe7b857912629eaf644e829e"
EXPECTED_THEOREM_DIGEST = "f681269b51b8304cec6de0b61d95c09f28426e5b6cb973d5aa663d87b7d698e9"
EXPECTED_PROFILE_DIGESTS: tuple[Sha256Digest, Sha256Digest] = (
    "75ca5b61f5863d4adb03865727f0c808a35c9dc15b9fc815bff84de378300322",
    "b4337b6829230fc5aaa12342f09e70465f408a583465ebc29477b3ea3d8ed2c8",
)
EXPECTED_RUN_DIGESTS: tuple[Sha256Digest, ...] = (
    "daf3c7d3325668d15f96415ce6e64bf8c206dde2314921edfa191a8302bab8ea",
    "68f88a2035e219ebdd239166cb2e826049fa2ec36212b78aa3e91d4d947fc593",
    "b479623ff6fbed667fb9418faa9ffa3d59fae1aab3c1dbccae3e2a280a914ddc",
    "ec44ed0bd9c613b3412e9ef77bb0802272a3a80fd71f167ec8ee97c16e641445",
    "e3a0afd939e7fe52c5ec5d92050428540bb7960c7ab2bd41df3650508cced3f2",
    "3c0442eadae0c40734e87d480428114bc6d44df77b2fa99aaa3bd44b9763e850",
    "c1dcaed6539a20dc7c567b601239de44b3c5e39446c3fa0d036717aa425c6f01",
    "070d1a276ede2f0b0cc7f1b7cd84a9cb3023c1908379fc34ff29551d67420171",
)
EXPECTED_B159_MATHEMATICAL_DIGEST = (
    "f63069a6fa107f4def410c1872afe5255251346fe49a5d53d7eb3197ab50a6f6"
)

GRID_SIZES: tuple[Literal[14], Literal[26]] = (14, 26)
STEP_SIZES = (0.0001, 0.00005)
FINAL_TIME = 0.01
OBSERVATIONAL_SIGNIFICANT_DIGITS = 5
VISCOSITY = 1.0
SIDE_LENGTH = 2.0 * math.pi
GAMMA = 27.0 / (8.0 * math.pi**4)
ZERO = Fraction(0)
ONE = Fraction(1)
ZERO_GAUSSIAN = (ZERO, ZERO)
ZERO_VECTOR: ExactGaussianFourierVector = (
    ZERO_GAUSSIAN,
    ZERO_GAUSSIAN,
    ZERO_GAUSSIAN,
)

type NonnegativeCount = Annotated[int, Strict(), Field(ge=0)]
type FiniteFloat = Annotated[float, Strict(), Field(allow_inf_nan=False)]
type PositiveFiniteFloat = Annotated[float, Strict(), Field(gt=0.0, allow_inf_nan=False)]
type NonnegativeFiniteFloat = Annotated[float, Strict(), Field(ge=0.0, allow_inf_nan=False)]
type SourcePath = Annotated[str, Field(min_length=1)]
type VerificationMessage = Annotated[str, Field(min_length=1)]
type ProfileName = Literal["base", "mixture"]
type EventBracket = tuple[NonnegativeFiniteFloat, NonnegativeFiniteFloat]
type RealArray = npt.NDArray[np.float64]

PROFILE_NAMES: tuple[ProfileName, ProfileName] = ("base", "mixture")
SOURCE_LOCKS: tuple[tuple[SourcePath, Sha256Digest], ...] = (
    *b159.SOURCE_LOCKS,
    (
        "proofs/canonical-cubic-orbit.md",
        "4acedf2940b3034675ff497b3e932bcded4cb5098d5b15f7bada85a0522caa3d",
    ),
    (
        "proofs/log-enstrophy-autonomous-shape-ray.md",
        "9c6966cdb775df8df1e5f19fa822b60add99c1d73f1a7b31c45520b1a5814fe8",
    ),
    (
        "tests/test_canonical_cubic_orbit.py",
        "70ff697b9641f5039e4708e310b3c6be18370a9ff29ec57c68a047fa3c5d2cfe",
    ),
    (
        "src/ns_persistence/experiments/two_profile_contact_defect_gate.py",
        "9dc4712c76d5dfec47d63d9d1621f1f9c43ce2752d513ff920e7d83fb41fbce4",
    ),
    (
        "tests/test_b159_two_profile_contact_defect_gate.py",
        "7dde05eba1b696105be30806dc575b0b28f0ef36f55fee38f548f9819e1b5717",
    ),
    (
        "research/b159-python-design.md",
        "df4cc4fcfc9cab7cc6ac6f477cab623d0891b2d290a8c878d35368a305bdc17f",
    ),
    (
        "research/b159-python-findings.md",
        "8b920007645abb0ee31bf584f951beed690fcc0962177b76a5849cf18d3f2092",
    ),
)
EXPECTED_LOCAL_IMPORT_SOURCE_PATHS: frozenset[str] = frozenset(
    {
        "src/ns_persistence/__init__.py",
        "src/ns_persistence/certification/__init__.py",
        "src/ns_persistence/certification/genuinely_3d.py",
        "src/ns_persistence/certification/intervals.py",
        "src/ns_persistence/certification/local_persistence.py",
        "src/ns_persistence/diagnostics.py",
        "src/ns_persistence/experiments/__init__.py",
        "src/ns_persistence/experiments/threshold_surface_shooting.py",
        "src/ns_persistence/experiments/two_profile_contact_defect_gate.py",
        "src/ns_persistence/lattice.py",
        "src/ns_persistence/mode_networks.py",
        "src/ns_persistence/models.py",
        "src/ns_persistence/optimizers.py",
        "src/ns_persistence/sparse_diagnostics.py",
        "src/ns_persistence/spectral.py",
        "src/ns_persistence/triads.py",
        "src/ns_persistence/types.py",
    }
)


class ThresholdSurfaceShootingError(ArithmeticError):
    pass


class _FrozenModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        revalidate_instances="always",
        strict=True,
        validate_default=True,
    )


class SourceLedger(_FrozenModel):
    source_locks: tuple[tuple[SourcePath, Sha256Digest], ...]
    source_lock_digest: Sha256Digest
    imported_dependency_paths: tuple[SourcePath, ...]
    b159_mathematical_digest: Sha256Digest
    b159_revalidated_strictly: Literal[True]

    @model_validator(mode="after")
    def reconstructs_source(self: Self) -> Self:
        if self.source_locks != SOURCE_LOCKS:
            raise ValueError("the B161 source locks drifted")
        if self.source_lock_digest != _digest(self.source_locks):
            raise ValueError("the B161 source-lock digest did not reconstruct")
        expected = tuple(sorted(EXPECTED_LOCAL_IMPORT_SOURCE_PATHS - {_own_source_path()}))
        if self.imported_dependency_paths != expected:
            raise ValueError("the B161 imported dependency closure drifted")
        if self.b159_mathematical_digest != EXPECTED_B159_MATHEMATICAL_DIGEST:
            raise ValueError("the sealed B159 predecessor digest drifted")
        return self


class ThresholdTheoremLedger(_FrozenModel):
    smooth_extension_domain: Literal["E>0,E0>0,1+sigma!=0"]
    sigma_definition: Literal["sigma=log(E/E0)"]
    b_definition: Literal["b=nu^3*R/[gamma*E0*E^2*(1+sigma)]"]
    q_definition: Literal["Q=E*E''-2*R^2"]
    m_definition: Literal["M=(1+sigma)*Q-R^2"]
    division_free_derivative: Literal["b_dot=nu^3*M/[gamma*E0*E^3*(1+sigma)^2]"]
    threshold_identity: Literal["R=0,E=E0 implies b=0 and b_dot=nu^3*E''/(gamma*E0^3)"]
    m_zero_interpretation: Literal[
        "M=0 gives a stationary point of b, not automatically an extremum"
    ]
    viscosity_scaling: Literal["u_nu(t)=nu*u_1(nu*t);sigma,b invariant;Q,M scale nu^6"]
    spatial_dilation_scaling: Literal[
        "same-torus dilation for n in positive integers:b_n(t)=n^-6*b(n^2*t);"
        "b is not dilation invariant"
    ]
    division_by_r_used: Literal[False]
    sample_e0: ExactRational
    sample_e: ExactRational
    sample_r: ExactRational
    sample_e_second: ExactRational
    sample_sigma: ExactRational
    sample_nu: ExactRational
    sample_gamma: ExactRational
    sample_q: ExactRational
    sample_m: ExactRational
    sample_b_dot: ExactRational
    threshold_sample_e_second: ExactRational
    threshold_sample_b: ExactRational
    threshold_sample_b_dot: ExactRational
    ledger_digest: Sha256Digest

    @model_validator(mode="after")
    def reconstructs_theorem(self: Self) -> Self:
        q = self.sample_e * self.sample_e_second - 2 * self.sample_r**2
        m = (1 + self.sample_sigma) * q - self.sample_r**2
        b_dot = (
            self.sample_nu**3
            * m
            / (self.sample_gamma * self.sample_e0 * self.sample_e**3 * (1 + self.sample_sigma) ** 2)
        )
        threshold_b_dot = (
            self.sample_nu**3
            * self.threshold_sample_e_second
            / (self.sample_gamma * self.sample_e0**3)
        )
        if (self.sample_q, self.sample_m, self.sample_b_dot) != (q, m, b_dot):
            raise ValueError("the division-free threshold derivative did not reconstruct")
        if self.threshold_sample_b != 0 or self.threshold_sample_b_dot != threshold_b_dot:
            raise ValueError("the exact R=0 threshold specialization drifted")
        if self.ledger_digest != _digest(_theorem_payload(self)):
            raise ValueError("the threshold theorem digest did not reconstruct")
        if (
            EXPECTED_THEOREM_DIGEST != "TO_BE_FROZEN"
            and self.ledger_digest != EXPECTED_THEOREM_DIGEST
        ):
            raise ValueError("the frozen threshold theorem digest drifted")
        return self


class ThresholdProfileLedger(_FrozenModel):
    name: ProfileName
    predecessor_name: Literal["positive_f_base", "translated_dilated_mixture"]
    support_count: PositiveInteger
    field_digest: Sha256Digest
    threshold_field_digest: Sha256Digest
    e: ExactRational
    s: ExactRational
    d: ExactRational
    q4: ExactRational
    q3: ExactRational
    q2: ExactRational
    dimensionless_threshold_amplitude: ExactRational
    physical_threshold_amplitude_formula: Literal["c*=nu*d/(rho*s)"]
    solver_threshold_amplitude_formula: Literal["rho*c*=nu*d/s"]
    curvature_ratio: ExactRational
    curvature_ratio_formula: Literal["E''(c*)/(nu^2*c*^2)=q4*(d/s)^2+q3*(d/s)+q2"]
    radial_derivative_formula: Literal["dR/dc|c*=nu*d*c*>0"]
    regular_hypersurface_scope: Literal["local near this seed in finite Fourier spaces or H^m,m>=4"]
    radial_regular_value_from_amplitude_derivative_proved: Literal[True]
    full_pde_dynamical_transversality_from_curvature_proved: Literal[True]
    support_restricted_vector_field_invariance_proved: Literal[False]
    curvature_strictly_positive: Literal[True]
    threshold_r_exactly_zero: Literal[True]
    mean_zero: Literal[True]
    hermitian: Literal[True]
    transverse: Literal[True]
    ledger_digest: Sha256Digest

    @model_validator(mode="after")
    def reconstructs_profile(self: Self) -> Self:
        amplitude = self.d / self.s
        curvature = self.q4 * amplitude**2 + self.q3 * amplitude + self.q2
        expected = (
            (
                "base",
                "positive_f_base",
                8,
                Fraction(72),
                Fraction(8),
                Fraction(152),
                Fraction(1600),
                Fraction(-80),
                Fraction(336),
                Fraction(19),
                Fraction(576416),
            ),
            (
                "mixture",
                "translated_dilated_mixture",
                16,
                Fraction(72),
                Fraction(728, 125),
                Fraction(11096, 25),
                Fraction(5349056, 3125),
                Fraction(-4528, 25),
                Fraction(17808, 5),
                Fraction(6935, 91),
                Fraction(10279747048864, 1035125),
            ),
        )[0 if self.name == "base" else 1]
        observed = (
            self.name,
            self.predecessor_name,
            self.support_count,
            self.e,
            self.s,
            self.d,
            self.q4,
            self.q3,
            self.q2,
            self.dimensionless_threshold_amplitude,
            self.curvature_ratio,
        )
        if observed != expected:
            raise ValueError("the sealed B159 threshold profile drifted")
        if self.dimensionless_threshold_amplitude != amplitude:
            raise ValueError("the exact threshold amplitude did not reconstruct")
        if self.curvature_ratio != curvature or curvature <= 0:
            raise ValueError("the exact positive threshold curvature did not reconstruct")
        if self.ledger_digest != _digest(_profile_payload(self)):
            raise ValueError("the threshold profile digest did not reconstruct")
        expected_digest = EXPECTED_PROFILE_DIGESTS[0 if self.name == "base" else 1]
        if expected_digest != "0" * 64 and self.ledger_digest != expected_digest:
            raise ValueError("the frozen threshold profile digest drifted")
        return self


class ShootingRunLedger(_FrozenModel):
    profile: ProfileName
    grid_size: Literal[14, 26]
    step_size: PositiveFiniteFloat
    step_count: PositiveInteger
    final_time: PositiveFiniteFloat
    method: Literal["Cox-Matthews ETDRK2"]
    strict_mask_semantics: Literal["3*abs(k_i)<N for i=1,2,3"]
    initial_exact_threshold_imposed: Literal[True]
    initial_sample_uses_exact_r_zero: Literal[True]
    initial_raw_production_abs_bucket: Literal["abs(R_float(0))<=1e-6"]
    initial_raw_production_relative_bucket: Literal["abs(R_float(0))/max(1,E''_float(0))<=1e-18"]
    initial_second_derivative: PositiveFiniteFloat
    initial_curvature_ratio: PositiveFiniteFloat
    sampled_state_count: PositiveInteger
    sampled_m_zero_brackets: tuple[EventBracket, ...]
    sampled_r_zero_brackets: tuple[EventBracket, ...]
    sampled_b_one_brackets: tuple[EventBracket, ...]
    maximum_sampled_b: FiniteFloat
    maximum_sampled_b_time: NonnegativeFiniteFloat
    minimum_sampled_b: FiniteFloat
    maximum_sampled_m: FiniteFloat
    minimum_sampled_m: FiniteFloat
    final_sampled_b: FiniteFloat
    final_sampled_r: FiniteFloat
    all_samples_finite: Literal[True]
    continuous_sign_inferred: Literal[False]
    observational_only: Literal[True]
    quantization_digits: Literal[5]
    observational_digest: Sha256Digest

    @model_validator(mode="after")
    def reconstructs_run(self: Self) -> Self:
        if self.final_time != self.step_size * self.step_count or self.final_time != FINAL_TIME:
            raise ValueError("the bounded shooting time grid drifted")
        expected_steps = 100 if self.step_size == STEP_SIZES[0] else 200
        if self.step_size not in STEP_SIZES or self.step_count != expected_steps:
            raise ValueError("the bounded shooting time refinement drifted")
        if self.sampled_state_count != self.step_count + 1:
            raise ValueError("the sampled shooting census drifted")
        canonical_scalars = (
            ("step_size", self.step_size),
            ("final_time", self.final_time),
            ("initial_second_derivative", self.initial_second_derivative),
            ("initial_curvature_ratio", self.initial_curvature_ratio),
            ("maximum_sampled_b", self.maximum_sampled_b),
            ("maximum_sampled_b_time", self.maximum_sampled_b_time),
            ("minimum_sampled_b", self.minimum_sampled_b),
            ("maximum_sampled_m", self.maximum_sampled_m),
            ("minimum_sampled_m", self.minimum_sampled_m),
            ("final_sampled_b", self.final_sampled_b),
            ("final_sampled_r", self.final_sampled_r),
        )
        for field_name, value in canonical_scalars:
            if value != _canonical_float(value):
                raise ValueError(f"{field_name} is not a canonical observational float")
        bracket_fields = (
            ("sampled_m_zero_brackets", self.sampled_m_zero_brackets),
            ("sampled_r_zero_brackets", self.sampled_r_zero_brackets),
            ("sampled_b_one_brackets", self.sampled_b_one_brackets),
        )
        for field_name, brackets in bracket_fields:
            if brackets != _canonical_brackets(brackets):
                raise ValueError(f"{field_name} contains a noncanonical observational endpoint")
        if self.observational_digest != _digest(_run_payload(self)):
            raise ValueError("the shooting run digest did not reconstruct")
        index = _run_index(self.profile, self.grid_size, self.step_size)
        expected = EXPECTED_RUN_DIGESTS[index]
        if expected != "0" * 64 and self.observational_digest != expected:
            raise ValueError("the frozen shooting run digest drifted")
        return self


class TruthLedger(_FrozenModel):
    exact_division_free_threshold_theorem_proved: Literal[True]
    exact_b159_threshold_profiles_proved: Literal[True]
    local_regular_threshold_hypersurfaces_from_radial_derivative_proved: Literal[True]
    full_pde_dynamical_transversality_at_seeds_from_curvature_proved: Literal[True]
    support_restricted_galerkin_invariance_proved: Literal[False]
    b_spatial_dilation_invariant: Literal[False]
    observational_scout_completed: Literal[True]
    floating_scout_has_theorem_effect: Literal[False]
    continuous_sign_between_samples_proved: Literal[False]
    threshold_surface_exit_proved: Literal[False]
    reachable_contact_proved: Literal[False]
    action_bound_proved: Literal[False]
    trajectory_tube_proved: Literal[False]
    endpoint_bound_proved: Literal[False]
    lifespan_proved: Literal[False]
    uniqueness_proved: Literal[False]
    continuation_proved: Literal[False]
    global_regularity_proved: Literal[False]
    arbitrary_data_regularity_proved: Literal[False]
    clay_solution_proved: Literal[False]


class B161Ledger(_FrozenModel):
    source: SourceLedger
    theorem: ThresholdTheoremLedger
    profiles: tuple[ThresholdProfileLedger, ThresholdProfileLedger]
    runs: tuple[ShootingRunLedger, ...]
    truth: TruthLedger

    @model_validator(mode="after")
    def reconstructs_scope(self: Self) -> Self:
        if tuple(profile.name for profile in self.profiles) != ("base", "mixture"):
            raise ValueError("the B161 exact profile order drifted")
        expected_schedule = tuple(
            (profile, grid_size, step_size)
            for profile in PROFILE_NAMES
            for grid_size in GRID_SIZES
            for step_size in STEP_SIZES
        )
        observed_schedule = tuple((run.profile, run.grid_size, run.step_size) for run in self.runs)
        if observed_schedule != expected_schedule:
            raise ValueError("the bounded shooting schedule drifted")
        if self.truth.floating_scout_has_theorem_effect:
            raise ValueError("the observational shooting scout was promoted to theorem evidence")
        return self


class B161ThresholdSurfaceShootingCertificate(_FrozenModel):
    schema_version: Literal["b161-threshold-surface-shooting-v1"]
    outcome: Literal["exact_threshold_surface_boundary_with_observational_shooting"]
    ledger: B161Ledger
    mathematical_digest: Sha256Digest
    certificate_digest: Sha256Digest

    @model_validator(mode="after")
    def reconstructs_certificate(self: Self) -> Self:
        mathematical = _mathematical_digest(self.ledger)
        complete = _certificate_digest(self.ledger)
        if self.mathematical_digest != mathematical:
            raise ValueError("the exact B161 mathematical digest did not reconstruct")
        if self.certificate_digest != complete:
            raise ValueError("the complete B161 certificate digest did not reconstruct")
        if (
            EXPECTED_MATHEMATICAL_DIGEST != "TO_BE_FROZEN"
            and mathematical != EXPECTED_MATHEMATICAL_DIGEST
        ):
            raise ValueError("the frozen B161 mathematical digest drifted")
        if (
            EXPECTED_CERTIFICATE_DIGEST != "TO_BE_FROZEN"
            and complete != EXPECTED_CERTIFICATE_DIGEST
        ):
            raise ValueError("the frozen B161 certificate digest drifted")
        return self


def _digest(value: object) -> Sha256Digest:
    return hashlib.sha256(
        json.dumps(value, separators=(",", ":"), default=str).encode()
    ).hexdigest()


def _fraction_payload(value: ExactRational) -> list[int]:
    return [value.numerator, value.denominator]


def _theorem_payload(value: ThresholdTheoremLedger) -> list[object]:
    return [
        value.smooth_extension_domain,
        value.sigma_definition,
        value.b_definition,
        value.q_definition,
        value.m_definition,
        value.division_free_derivative,
        value.threshold_identity,
        value.m_zero_interpretation,
        value.viscosity_scaling,
        value.spatial_dilation_scaling,
        value.division_by_r_used,
        *(
            _fraction_payload(item)
            for item in (
                value.sample_e0,
                value.sample_e,
                value.sample_r,
                value.sample_e_second,
                value.sample_sigma,
                value.sample_nu,
                value.sample_gamma,
                value.sample_q,
                value.sample_m,
                value.sample_b_dot,
                value.threshold_sample_e_second,
                value.threshold_sample_b,
                value.threshold_sample_b_dot,
            )
        ),
    ]


def _profile_payload(value: ThresholdProfileLedger) -> list[object]:
    return [
        value.name,
        value.predecessor_name,
        value.support_count,
        value.field_digest,
        value.threshold_field_digest,
        *(
            _fraction_payload(item)
            for item in (
                value.e,
                value.s,
                value.d,
                value.q4,
                value.q3,
                value.q2,
                value.dimensionless_threshold_amplitude,
                value.curvature_ratio,
            )
        ),
        value.physical_threshold_amplitude_formula,
        value.solver_threshold_amplitude_formula,
        value.curvature_ratio_formula,
        value.radial_derivative_formula,
        value.regular_hypersurface_scope,
        value.radial_regular_value_from_amplitude_derivative_proved,
        value.full_pde_dynamical_transversality_from_curvature_proved,
        value.support_restricted_vector_field_invariance_proved,
        value.curvature_strictly_positive,
        value.threshold_r_exactly_zero,
        value.mean_zero,
        value.hermitian,
        value.transverse,
    ]


def _quantized(value: float) -> str:
    return f"{value:.{OBSERVATIONAL_SIGNIFICANT_DIGITS - 1}e}"


def _canonical_float(value: float) -> float:
    return float(_quantized(value))


def _bracket_payload(brackets: tuple[EventBracket, ...]) -> list[list[str]]:
    return [[_quantized(endpoint) for endpoint in bracket] for bracket in brackets]


def _canonical_brackets(brackets: tuple[EventBracket, ...]) -> tuple[EventBracket, ...]:
    return tuple((_canonical_float(left), _canonical_float(right)) for left, right in brackets)


def _run_payload(value: ShootingRunLedger) -> list[object]:
    return [
        value.profile,
        value.grid_size,
        _quantized(value.step_size),
        value.step_count,
        _quantized(value.final_time),
        value.method,
        value.strict_mask_semantics,
        value.initial_exact_threshold_imposed,
        value.initial_sample_uses_exact_r_zero,
        value.initial_raw_production_abs_bucket,
        value.initial_raw_production_relative_bucket,
        _quantized(value.initial_second_derivative),
        _quantized(value.initial_curvature_ratio),
        value.sampled_state_count,
        _bracket_payload(value.sampled_m_zero_brackets),
        _bracket_payload(value.sampled_r_zero_brackets),
        _bracket_payload(value.sampled_b_one_brackets),
        *(
            _quantized(item)
            for item in (
                value.maximum_sampled_b,
                value.maximum_sampled_b_time,
                value.minimum_sampled_b,
                value.maximum_sampled_m,
                value.minimum_sampled_m,
                value.final_sampled_b,
                value.final_sampled_r,
            )
        ),
        value.all_samples_finite,
        value.continuous_sign_inferred,
        value.observational_only,
        value.quantization_digits,
    ]


def _mathematical_digest(ledger: B161Ledger) -> Sha256Digest:
    return _digest(
        [
            ledger.source.model_dump(mode="json"),
            _theorem_payload(ledger.theorem),
            [_profile_payload(profile) for profile in ledger.profiles],
            ledger.truth.model_dump(mode="json"),
        ]
    )


def _certificate_digest(ledger: B161Ledger) -> Sha256Digest:
    return _digest(
        [
            _mathematical_digest(ledger),
            [run.observational_digest for run in ledger.runs],
        ]
    )


def _verified(value: bool, message: VerificationMessage) -> Literal[True]:
    if not value:
        raise ThresholdSurfaceShootingError(message)
    return True


def _negative_mode(mode: FourierMode) -> FourierMode:
    return -mode[0], -mode[1], -mode[2]


def _gaussian_add(
    left: tuple[Fraction, Fraction], right: tuple[Fraction, Fraction]
) -> tuple[Fraction, Fraction]:
    return left[0] + right[0], left[1] + right[1]


def _gaussian_multiply(
    left: tuple[Fraction, Fraction], right: tuple[Fraction, Fraction]
) -> tuple[Fraction, Fraction]:
    return (
        left[0] * right[0] - left[1] * right[1],
        left[0] * right[1] + left[1] * right[0],
    )


def _gaussian_scale(
    value: tuple[Fraction, Fraction], scalar: ExactRational
) -> tuple[Fraction, Fraction]:
    return scalar * value[0], scalar * value[1]


def _vector_add(
    left: ExactGaussianFourierVector, right: ExactGaussianFourierVector
) -> ExactGaussianFourierVector:
    return (
        _gaussian_add(left[0], right[0]),
        _gaussian_add(left[1], right[1]),
        _gaussian_add(left[2], right[2]),
    )


def _vector_scale(
    value: ExactGaussianFourierVector, scalar: ExactRational
) -> ExactGaussianFourierVector:
    return (
        _gaussian_scale(value[0], scalar),
        _gaussian_scale(value[1], scalar),
        _gaussian_scale(value[2], scalar),
    )


def _vector_gaussian_scale(
    value: ExactGaussianFourierVector, scalar: tuple[Fraction, Fraction]
) -> ExactGaussianFourierVector:
    return (
        _gaussian_multiply(value[0], scalar),
        _gaussian_multiply(value[1], scalar),
        _gaussian_multiply(value[2], scalar),
    )


def _vector_conjugate(value: ExactGaussianFourierVector) -> ExactGaussianFourierVector:
    return (
        (value[0][0], -value[0][1]),
        (value[1][0], -value[1][1]),
        (value[2][0], -value[2][1]),
    )


def _add_field_mode(
    field: ExactGaussianFourierField,
    mode: FourierMode,
    value: ExactGaussianFourierVector,
) -> None:
    combined = _vector_add(field.get(mode, ZERO_VECTOR), value)
    if combined == ZERO_VECTOR:
        field.pop(mode, None)
    else:
        field[mode] = combined


def _field_scale(
    field: ExactGaussianFourierField, scalar: ExactRational
) -> ExactGaussianFourierField:
    return {mode: _vector_scale(value, scalar) for mode, value in field.items()}


def _base_field() -> ExactGaussianFourierField:
    field: ExactGaussianFourierField = {}
    for mode, raw_vector in b159.BASE_REPRESENTATIVES:
        value: ExactGaussianFourierVector = (
            (Fraction(raw_vector[0][0]), Fraction(raw_vector[0][1])),
            (Fraction(raw_vector[1][0]), Fraction(raw_vector[1][1])),
            (Fraction(raw_vector[2][0]), Fraction(raw_vector[2][1])),
        )
        field[mode] = value
        field[_negative_mode(mode)] = _vector_conjugate(value)
    return field


def _phase(mode: FourierMode) -> tuple[Fraction, Fraction]:
    exponent = -b159.DILATION * sum(
        component * shift for component, shift in zip(mode, b159.TRANSLATION, strict=True)
    )
    return ((ONE, ZERO), (ZERO, ONE), (-ONE, ZERO), (ZERO, -ONE))[exponent % 4]


def _mixture_field(base: ExactGaussianFourierField) -> ExactGaussianFourierField:
    result = _field_scale(base, b159.FIRST_WEIGHT)
    for mode, value in base.items():
        dilated_mode = (
            b159.DILATION * mode[0],
            b159.DILATION * mode[1],
            b159.DILATION * mode[2],
        )
        transformed = _vector_gaussian_scale(
            _vector_scale(value, Fraction(1, b159.DILATION)), _phase(mode)
        )
        _add_field_mode(result, dilated_mode, _vector_scale(transformed, b159.SECOND_WEIGHT))
    return result


def _field_digest(field: ExactGaussianFourierField) -> Sha256Digest:
    digest = hashlib.sha256()
    for mode, value in sorted(field.items()):
        digest.update(f"{mode[0]},{mode[1]},{mode[2]}:".encode())
        for real, imaginary in value:
            digest.update(
                (
                    f"{real.numerator}/{real.denominator},"
                    f"{imaginary.numerator}/{imaginary.denominator};"
                ).encode()
            )
    return digest.hexdigest()


def _is_hermitian(field: ExactGaussianFourierField) -> bool:
    return all(
        field.get(_negative_mode(mode)) == _vector_conjugate(value) for mode, value in field.items()
    )


def _is_transverse(field: ExactGaussianFourierField) -> bool:
    return all(
        (
            sum(mode[index] * value[index][0] for index in range(3)) == 0
            and sum(mode[index] * value[index][1] for index in range(3)) == 0
        )
        for mode, value in field.items()
    )


def _to_float_state(
    profile: ExactGaussianFourierField,
    amplitude: ExactRational,
    grid_size: Literal[14, 26],
) -> tuple[SpectralOperators, FourierVelocityField]:
    operators = SpectralOperators(
        SpectralRunConfig(
            grid_size=grid_size,
            viscosity=VISCOSITY,
            side_length=SIDE_LENGTH,
            seed=161,
            active_bandwidth=4,
            absolute_tolerance=1.0e-10,
            relative_tolerance=1.0e-10,
        )
    )
    state = np.zeros(operators.velocity_shape, dtype=np.complex128)
    scale = float(amplitude)
    for mode, vector in profile.items():
        index = tuple(component % grid_size for component in mode)
        state[:, index[0], index[1], index[2]] = tuple(
            scale * complex(float(component[0]), float(component[1])) for component in vector
        )
    return operators, operators.project(state)


def _phi_arrays(rate: RealArray, step_size: PositiveFiniteFloat) -> tuple[RealArray, RealArray]:
    x = rate * step_size
    small = x <= 0.125
    term_one = np.ones_like(x)
    term_two = np.full_like(x, 0.5)
    sum_one = term_one.copy()
    sum_two = term_two.copy()
    for index in range(24):
        term_one = -term_one * x / (index + 2)
        term_two = -term_two * x / (index + 3)
        sum_one += term_one
        sum_two += term_two
    large_one = np.empty_like(x)
    large_two = np.empty_like(x)
    nonzero = rate > 0.0
    large_one[nonzero] = -np.expm1(-x[nonzero]) / rate[nonzero]
    large_two[nonzero] = (np.expm1(-x[nonzero]) + x[nonzero]) / (rate[nonzero] * x[nonzero])
    large_one[~nonzero] = step_size
    large_two[~nonzero] = step_size / 2.0
    return (
        np.where(small, step_size * sum_one, large_one),
        np.where(small, step_size * sum_two, large_two),
    )


def _etdrk2_step(
    operators: SpectralOperators,
    state: FourierVelocityField,
    step_size: PositiveFiniteFloat,
) -> FourierVelocityField:
    rate = np.asarray(VISCOSITY * operators.wave_number_squared, dtype=np.float64)
    exponential = np.exp(-rate * step_size)
    phi_one, phi_two = _phi_arrays(rate, step_size)
    nonlinear = operators.nonlinear_hat(state)
    stage = operators.project(exponential * state + phi_one * nonlinear)
    nonlinear_stage = operators.nonlinear_hat(stage)
    return operators.project(stage + phi_two * (nonlinear_stage - nonlinear))


def _crossing_brackets(times: list[float], values: list[float]) -> tuple[EventBracket, ...]:
    brackets: list[EventBracket] = []
    for index in range(1, len(values)):
        left = values[index - 1]
        right = values[index]
        if left == 0.0:
            brackets.append((times[index - 1], times[index - 1]))
        elif right == 0.0:
            brackets.append((times[index], times[index]))
        elif left * right < 0.0:
            brackets.append((times[index - 1], times[index]))
    return tuple(brackets)


def _run_index(profile: ProfileName, grid_size: int, step_size: float) -> int:
    profile_offset = 0 if profile == "base" else 4
    grid_offset = 0 if grid_size == 14 else 2
    time_offset = 0 if step_size == STEP_SIZES[0] else 1
    return profile_offset + grid_offset + time_offset


def _build_run(
    profile_name: ProfileName,
    profile: ExactGaussianFourierField,
    exact_profile: ThresholdProfileLedger,
    grid_size: Literal[14, 26],
    step_size: PositiveFiniteFloat,
) -> ShootingRunLedger:
    operators, state = _to_float_state(
        profile, exact_profile.dimensionless_threshold_amplitude, grid_size
    )
    step_count = round(FINAL_TIME / step_size)
    times: list[float] = []
    rs: list[float] = []
    ms: list[float] = []
    bs: list[float] = []
    initial_energy = 0.0
    initial_raw_production = 0.0
    initial_second = 0.0
    for step in range(step_count + 1):
        time = step * step_size
        diagnostics = compute_critical_efficiency_diagnostics(operators, state)
        energy = diagnostics.enstrophy
        raw_production = diagnostics.enstrophy_production
        production = 0.0 if step == 0 else raw_production
        second = diagnostics.second_enstrophy_derivative
        if step == 0:
            initial_energy = energy
            initial_raw_production = raw_production
            initial_second = second
        sigma = math.log(energy / initial_energy)
        q_value = energy * second - 2.0 * production**2
        m_value = (1.0 + sigma) * q_value - production**2
        b_value = VISCOSITY**3 * production / (GAMMA * initial_energy * energy**2 * (1.0 + sigma))
        times.append(time)
        rs.append(production)
        ms.append(m_value)
        bs.append(b_value)
        if step < step_count:
            state = _etdrk2_step(operators, state, step_size)
    maximum_index = max(range(len(bs)), key=bs.__getitem__)
    volume = operators.volume
    amplitude = float(exact_profile.dimensionless_threshold_amplitude)
    expected_initial_second = volume * amplitude**2 * float(exact_profile.curvature_ratio)
    relative_error = abs(initial_raw_production) / max(1.0, initial_second)
    initial_curvature_ratio = initial_second / (volume * amplitude**2)
    if abs(initial_second - expected_initial_second) > 2.0e-9 * expected_initial_second:
        raise ThresholdSurfaceShootingError("the floating threshold curvature detached from exact")
    if abs(initial_raw_production) > 1.0e-6 or relative_error > 1.0e-18:
        raise ThresholdSurfaceShootingError("the floating threshold residual escaped its bucket")
    draft = ShootingRunLedger.model_construct(
        profile=profile_name,
        grid_size=grid_size,
        step_size=_canonical_float(step_size),
        step_count=step_count,
        final_time=_canonical_float(FINAL_TIME),
        method="Cox-Matthews ETDRK2",
        strict_mask_semantics="3*abs(k_i)<N for i=1,2,3",
        initial_exact_threshold_imposed=True,
        initial_sample_uses_exact_r_zero=True,
        initial_raw_production_abs_bucket="abs(R_float(0))<=1e-6",
        initial_raw_production_relative_bucket=("abs(R_float(0))/max(1,E''_float(0))<=1e-18"),
        initial_second_derivative=_canonical_float(initial_second),
        initial_curvature_ratio=_canonical_float(initial_curvature_ratio),
        sampled_state_count=len(times),
        sampled_m_zero_brackets=_canonical_brackets(_crossing_brackets(times, ms)),
        sampled_r_zero_brackets=_canonical_brackets(_crossing_brackets(times, rs)),
        sampled_b_one_brackets=_canonical_brackets(
            _crossing_brackets(times, [value - 1.0 for value in bs])
        ),
        maximum_sampled_b=_canonical_float(bs[maximum_index]),
        maximum_sampled_b_time=_canonical_float(times[maximum_index]),
        minimum_sampled_b=_canonical_float(min(bs)),
        maximum_sampled_m=_canonical_float(max(ms)),
        minimum_sampled_m=_canonical_float(min(ms)),
        final_sampled_b=_canonical_float(bs[-1]),
        final_sampled_r=_canonical_float(rs[-1]),
        all_samples_finite=_verified(
            all(math.isfinite(value) for values in (rs, ms, bs) for value in values),
            "the observational shooting row contains a non-finite sample",
        ),
        continuous_sign_inferred=False,
        observational_only=True,
        quantization_digits=5,
        observational_digest="0" * 64,
    )
    candidate = draft.model_copy(update={"observational_digest": _digest(_run_payload(draft))})
    return ShootingRunLedger.model_validate(candidate, strict=True)


def _build_theorem() -> ThresholdTheoremLedger:
    e0 = Fraction(3)
    e = Fraction(3)
    r = Fraction(2)
    e_second = Fraction(5)
    sigma = Fraction(0)
    nu = Fraction(2)
    gamma = Fraction(7)
    q_value = e * e_second - 2 * r**2
    m_value = (1 + sigma) * q_value - r**2
    b_dot = nu**3 * m_value / (gamma * e0 * e**3 * (1 + sigma) ** 2)
    threshold_second = Fraction(5)
    threshold_b_dot = nu**3 * threshold_second / (gamma * e0**3)
    draft = ThresholdTheoremLedger.model_construct(
        smooth_extension_domain="E>0,E0>0,1+sigma!=0",
        sigma_definition="sigma=log(E/E0)",
        b_definition="b=nu^3*R/[gamma*E0*E^2*(1+sigma)]",
        q_definition="Q=E*E''-2*R^2",
        m_definition="M=(1+sigma)*Q-R^2",
        division_free_derivative="b_dot=nu^3*M/[gamma*E0*E^3*(1+sigma)^2]",
        threshold_identity="R=0,E=E0 implies b=0 and b_dot=nu^3*E''/(gamma*E0^3)",
        m_zero_interpretation="M=0 gives a stationary point of b, not automatically an extremum",
        viscosity_scaling="u_nu(t)=nu*u_1(nu*t);sigma,b invariant;Q,M scale nu^6",
        spatial_dilation_scaling=(
            "same-torus dilation for n in positive integers:b_n(t)=n^-6*b(n^2*t);"
            "b is not dilation invariant"
        ),
        division_by_r_used=False,
        sample_e0=e0,
        sample_e=e,
        sample_r=r,
        sample_e_second=e_second,
        sample_sigma=sigma,
        sample_nu=nu,
        sample_gamma=gamma,
        sample_q=q_value,
        sample_m=m_value,
        sample_b_dot=b_dot,
        threshold_sample_e_second=threshold_second,
        threshold_sample_b=ZERO,
        threshold_sample_b_dot=threshold_b_dot,
        ledger_digest="0" * 64,
    )
    candidate = draft.model_copy(update={"ledger_digest": _digest(_theorem_payload(draft))})
    return ThresholdTheoremLedger.model_validate(candidate, strict=True)


def _build_profile(
    name: ProfileName,
    source: b159.ProfileLedger,
    field: ExactGaussianFourierField,
) -> ThresholdProfileLedger:
    amplitude = source.d / source.s
    curvature = source.q4 * amplitude**2 + source.q3 * amplitude + source.q2
    threshold_field = _field_scale(field, amplitude)
    draft = ThresholdProfileLedger.model_construct(
        name=name,
        predecessor_name=source.name,
        support_count=len(field),
        field_digest=_field_digest(field),
        threshold_field_digest=_field_digest(threshold_field),
        e=source.e,
        s=source.s,
        d=source.d,
        q4=source.q4,
        q3=source.q3,
        q2=source.q2,
        dimensionless_threshold_amplitude=amplitude,
        physical_threshold_amplitude_formula="c*=nu*d/(rho*s)",
        solver_threshold_amplitude_formula="rho*c*=nu*d/s",
        curvature_ratio=curvature,
        curvature_ratio_formula="E''(c*)/(nu^2*c*^2)=q4*(d/s)^2+q3*(d/s)+q2",
        radial_derivative_formula="dR/dc|c*=nu*d*c*>0",
        regular_hypersurface_scope="local near this seed in finite Fourier spaces or H^m,m>=4",
        radial_regular_value_from_amplitude_derivative_proved=True,
        full_pde_dynamical_transversality_from_curvature_proved=True,
        support_restricted_vector_field_invariance_proved=False,
        curvature_strictly_positive=_verified(
            curvature > 0, "the exact threshold curvature is not positive"
        ),
        threshold_r_exactly_zero=_verified(
            source.s * amplitude == source.d,
            "the exact threshold production did not vanish",
        ),
        mean_zero=_verified((0, 0, 0) not in field, "the exact threshold profile gained a mean"),
        hermitian=_verified(
            _is_hermitian(field), "the exact threshold profile lost Hermitian symmetry"
        ),
        transverse=_verified(
            _is_transverse(field), "the exact threshold profile lost transversality"
        ),
        ledger_digest="0" * 64,
    )
    candidate = draft.model_copy(update={"ledger_digest": _digest(_profile_payload(draft))})
    return ThresholdProfileLedger.model_validate(candidate, strict=True)


def _validated_b159() -> b159.B159TwoProfileContactDefectCertificate:
    built = b159.build_b159_two_profile_contact_defect_certificate()
    return b159.B159TwoProfileContactDefectCertificate.model_validate_json(
        built.model_dump_json(), strict=True
    )


def _own_source_path() -> str:
    return "src/ns_persistence/experiments/threshold_surface_shooting.py"


def _repository_root() -> Path:
    return Path(__file__).resolve().parents[3]


def _validate_source_locks(repository_root: Path) -> None:
    for relative_path, expected in SOURCE_LOCKS:
        observed = hashlib.sha256((repository_root / relative_path).read_bytes()).hexdigest()
        if observed != expected:
            raise ThresholdSurfaceShootingError(f"source lock drifted for {relative_path}")


def build_b161_threshold_surface_shooting_certificate() -> B161ThresholdSurfaceShootingCertificate:
    _validate_source_locks(_repository_root())
    predecessor = _validated_b159()
    base_field = _base_field()
    mixture_field = _mixture_field(base_field)
    base = _build_profile("base", predecessor.ledger.base, base_field)
    mixture = _build_profile("mixture", predecessor.ledger.mixture, mixture_field)
    profile_fields = {"base": base_field, "mixture": mixture_field}
    exact_profiles = {"base": base, "mixture": mixture}
    runs = tuple(
        _build_run(
            profile,
            profile_fields[profile],
            exact_profiles[profile],
            grid_size,
            step_size,
        )
        for profile in PROFILE_NAMES
        for grid_size in GRID_SIZES
        for step_size in STEP_SIZES
    )
    ledger = B161Ledger(
        source=SourceLedger(
            source_locks=SOURCE_LOCKS,
            source_lock_digest=_digest(SOURCE_LOCKS),
            imported_dependency_paths=tuple(
                sorted(EXPECTED_LOCAL_IMPORT_SOURCE_PATHS - {_own_source_path()})
            ),
            b159_mathematical_digest=predecessor.mathematical_digest,
            b159_revalidated_strictly=True,
        ),
        theorem=_build_theorem(),
        profiles=(base, mixture),
        runs=runs,
        truth=TruthLedger(
            exact_division_free_threshold_theorem_proved=True,
            exact_b159_threshold_profiles_proved=True,
            local_regular_threshold_hypersurfaces_from_radial_derivative_proved=True,
            full_pde_dynamical_transversality_at_seeds_from_curvature_proved=True,
            support_restricted_galerkin_invariance_proved=False,
            b_spatial_dilation_invariant=False,
            observational_scout_completed=True,
            floating_scout_has_theorem_effect=False,
            continuous_sign_between_samples_proved=False,
            threshold_surface_exit_proved=False,
            reachable_contact_proved=False,
            action_bound_proved=False,
            trajectory_tube_proved=False,
            endpoint_bound_proved=False,
            lifespan_proved=False,
            uniqueness_proved=False,
            continuation_proved=False,
            global_regularity_proved=False,
            arbitrary_data_regularity_proved=False,
            clay_solution_proved=False,
        ),
    )
    return B161ThresholdSurfaceShootingCertificate(
        schema_version=SCHEMA_VERSION,
        outcome=OUTCOME,
        ledger=ledger,
        mathematical_digest=_mathematical_digest(ledger),
        certificate_digest=_certificate_digest(ledger),
    )
