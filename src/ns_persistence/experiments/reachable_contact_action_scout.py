from __future__ import annotations

import hashlib
import json
import math
from fractions import Fraction
from functools import lru_cache
from pathlib import Path
from typing import Annotated, Literal, Self

import numpy as np
import numpy.typing as npt
from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.diagnostics import compute_critical_efficiency_diagnostics
from ns_persistence.models import SpectralRunConfig
from ns_persistence.spectral import SpectralOperators
from ns_persistence.types import FourierMode, FourierVelocityField, PositiveInteger, Sha256Digest

SCHEMA_VERSION: Literal["b160-reachable-contact-action-scout-v1"] = (
    "b160-reachable-contact-action-scout-v1"
)
OUTCOME: Literal["exact_action_boundary_with_observational_first_arc_scout"] = (
    "exact_action_boundary_with_observational_first_arc_scout"
)
EXPECTED_MATHEMATICAL_DIGEST = "3bf17e8a8013fed749712fd99c035c16c516e4f843d25b5ef3b12959462fdd23"
EXPECTED_CERTIFICATE_DIGEST = "a4a162f96eae218c71d2cb62a8d7908555780eb91dd8d96c86032ca7d116af69"
EXPECTED_ACTION_DIGEST = "e6ce2c82df1a935e88b808b2804e01f56549819c5d49932f085861e1fdbc6410"
EXPECTED_LAUNCH_DIGEST = "2594a4ce6f33126e3ba032188bb3fa09f10174377055b5a0991892ab7ba7b60d"
EXPECTED_RUN_DIGESTS: tuple[Sha256Digest, Sha256Digest] = (
    "bfdd488b51d8afc39fe5e08126f5c6ae207b9ab12df0ada2f2e337a7ff41b9b2",
    "f5fc3db3ae955de909109a08e3f01700ea161b39ce43a1b3351979f6b80152d6",
)

GRID_SIZES: tuple[Literal[14], Literal[26]] = (14, 26)
STEP_SIZE = 0.0002
STEP_COUNT: Literal[200] = 200
VISCOSITY = 1.0
SIDE_LENGTH = 2.0 * math.pi
GAMMA = 27.0 / (8.0 * math.pi**4)
ROOT_SQUARED: Literal[73] = 73
ZERO = Fraction(0)
ONE = Fraction(1)

type ExactRational = Fraction
type Quadratic73 = tuple[ExactRational, ExactRational]
type Gaussian = tuple[ExactRational, ExactRational]
type Powers = tuple[int, int, int, int]
type Polynomial = dict[Powers, Gaussian]
type ExactVector = tuple[Polynomial, Polynomial, Polynomial]
type ExactField = dict[FourierMode, ExactVector]
type SymbolicComponent = tuple[Literal["zero", "a", "ib", "-ib"], Literal[0, 1, -1]]
type SymbolicVector = tuple[SymbolicComponent, SymbolicComponent, SymbolicComponent]
type SymbolicRepresentative = tuple[FourierMode, SymbolicVector]
type NonnegativeCount = Annotated[int, Strict(), Field(ge=0)]
type FiniteFloat = Annotated[float, Strict(), Field(allow_inf_nan=False)]
type PositiveFiniteFloat = Annotated[float, Strict(), Field(gt=0.0, allow_inf_nan=False)]
type NonnegativeFiniteFloat = Annotated[float, Strict(), Field(ge=0.0, allow_inf_nan=False)]
type SourcePath = Annotated[str, Field(min_length=1)]
type VerificationMessage = Annotated[str, Field(min_length=1)]
type EventBracket = tuple[NonnegativeFiniteFloat, NonnegativeFiniteFloat]
type RealArray = npt.NDArray[np.float64]

ZERO_COMPONENT: SymbolicComponent = ("zero", 0)
A_COMPONENT: SymbolicComponent = ("a", 1)
IB_COMPONENT: SymbolicComponent = ("ib", 1)
NEGATIVE_IB_COMPONENT: SymbolicComponent = ("-ib", -1)
CANONICAL_REPRESENTATIVES: tuple[SymbolicRepresentative, ...] = (
    ((0, 0, 1), (ZERO_COMPONENT, A_COMPONENT, ZERO_COMPONENT)),
    ((0, 1, 0), (A_COMPONENT, ZERO_COMPONENT, ZERO_COMPONENT)),
    ((1, 0, 0), (ZERO_COMPONENT, ZERO_COMPONENT, A_COMPONENT)),
    ((0, 1, -1), (NEGATIVE_IB_COMPONENT, ZERO_COMPONENT, ZERO_COMPONENT)),
    ((0, 1, 1), (NEGATIVE_IB_COMPONENT, ZERO_COMPONENT, ZERO_COMPONENT)),
    ((1, -1, 0), (ZERO_COMPONENT, ZERO_COMPONENT, NEGATIVE_IB_COMPONENT)),
    ((1, 1, 0), (ZERO_COMPONENT, ZERO_COMPONENT, NEGATIVE_IB_COMPONENT)),
    ((1, 0, -1), (ZERO_COMPONENT, IB_COMPONENT, ZERO_COMPONENT)),
    ((1, 0, 1), (ZERO_COMPONENT, NEGATIVE_IB_COMPONENT, ZERO_COMPONENT)),
)

SOURCE_LOCKS: tuple[tuple[SourcePath, Sha256Digest], ...] = (
    (
        "proofs/canonical-cubic-orbit.md",
        "4acedf2940b3034675ff497b3e932bcded4cb5098d5b15f7bada85a0522caa3d",
    ),
    (
        "tests/test_canonical_cubic_orbit.py",
        "70ff697b9641f5039e4708e310b3c6be18370a9ff29ec57c68a047fa3c5d2cfe",
    ),
    (
        "proofs/log-enstrophy-autonomous-shape-ray.md",
        "9c6966cdb775df8df1e5f19fa822b60add99c1d73f1a7b31c45520b1a5814fe8",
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
    (
        "research/b160-python-design.md",
        "ae07a96e83cc0efb9d90d40ab98aeeb3508bb7fd9bce63a5637f64def79ec9d6",
    ),
    (
        "research/b160-python-findings.md",
        "2f61bdd26c5734352784d824e8656bf3cff50d33caaf6f29a6b13711a6ec5ae1",
    ),
    (
        "src/ns_persistence/__init__.py",
        "3172ab29115e925501591239b3b9f0b3a3761fd9f94b9d7cfb7aee5078878cb4",
    ),
    (
        "src/ns_persistence/diagnostics.py",
        "02212cdc8e1c22cd93f4271aa105dff52dc4dc6cb54c0737e2913fb7bffc9e71",
    ),
    (
        "src/ns_persistence/experiments/__init__.py",
        "5384bfdb2df380b6557cc7a71d16891415bccaa87699406e236f752c6415389f",
    ),
    (
        "src/ns_persistence/lattice.py",
        "facbbaf6fe23d829ce80f0c2ba046640850fc634cb5cbf5e4ecc33f1f52a5b45",
    ),
    (
        "src/ns_persistence/mode_networks.py",
        "167aded3339fcee77788847dde2cdc7af1ea0fe37a4a42ece5b28a6a17122854",
    ),
    (
        "src/ns_persistence/models.py",
        "8e6b754384d82a19afb3028b8e3e5e6801a21019ce9d1bd6f4e7755cca302462",
    ),
    (
        "src/ns_persistence/optimizers.py",
        "12550c00b2fc2b8252915650bc9d02187e12fca10923e50ab2b6c4dda5d3eeff",
    ),
    (
        "src/ns_persistence/spectral.py",
        "37201c33c531ca2962cc0559636c6a8c10f759a40ddbc94ba4dee75534929708",
    ),
    (
        "src/ns_persistence/triads.py",
        "e5adf901ec348bc09d5f3e117f782afc3170aaa1366d6baa22cb5e43de803911",
    ),
    (
        "src/ns_persistence/types.py",
        "6e834b200ebe584fe85f81b12c5d98ba1e7cee2c6b076e35347a47eceb65f416",
    ),
)
EXPECTED_LOCAL_IMPORT_SOURCE_PATHS: frozenset[str] = frozenset(
    {
        "src/ns_persistence/__init__.py",
        "src/ns_persistence/diagnostics.py",
        "src/ns_persistence/experiments/__init__.py",
        "src/ns_persistence/experiments/reachable_contact_action_scout.py",
        "src/ns_persistence/lattice.py",
        "src/ns_persistence/mode_networks.py",
        "src/ns_persistence/models.py",
        "src/ns_persistence/optimizers.py",
        "src/ns_persistence/spectral.py",
        "src/ns_persistence/triads.py",
        "src/ns_persistence/types.py",
    }
)


class ReachableContactActionScoutError(ArithmeticError):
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

    @model_validator(mode="after")
    def reconstructs_sources(self: Self) -> Self:
        if self.source_locks != SOURCE_LOCKS:
            raise ValueError("the B160 source locks drifted")
        if self.source_lock_digest != _digest(self.source_locks):
            raise ValueError("the B160 source-lock digest did not reconstruct")
        expected = tuple(sorted(EXPECTED_LOCAL_IMPORT_SOURCE_PATHS - {_own_source_path()}))
        if self.imported_dependency_paths != expected:
            raise ValueError("the B160 imported dependency closure drifted")
        return self


class ExactActionLedger(_FrozenModel):
    positive_arc_hypotheses: Literal["E>0 and R=E'>0"]
    sigma_definition: Literal["sigma=log(E/E0)"]
    q_definition: Literal["q=(E*E''-2*R^2)/R^2"]
    inverse_saturation_definition: Literal["K=gamma*E^3/(nu^3*R)"]
    zeta_definition: Literal["zeta=log(A/[C0*(1+sigma)])=sigma-log(1+sigma)-log(K)"]
    log_r_sigma_identity: Literal["dlogR/dsigma=q+2"]
    log_k_sigma_identity: Literal["dlogK/dsigma=1-q"]
    zeta_sigma_identity: Literal["dzeta/dsigma=q-1/(1+sigma)"]
    signed_action_definition: Literal["I(sigma)=integral_0^sigma[q(s)-1/(1+s)]ds"]
    trajectory_identity: Literal["zeta(sigma)=I(sigma)-log(K0)"]
    first_upward_contact_criterion: Literal[
        "I(sigma*)=log(K0),I(sigma)<log(K0) for 0<=sigma<sigma*,q(sigma*)>=1/(1+sigma*)"
    ]
    later_positive_arcs_excluded: Literal[False]
    sample_sigma: ExactRational
    sample_q: ExactRational
    sample_log_k_sigma: ExactRational
    sample_zeta_sigma: ExactRational
    ledger_digest: Sha256Digest

    @model_validator(mode="after")
    def reconstructs_action(self: Self) -> Self:
        if self.sample_log_k_sigma != 1 - self.sample_q:
            raise ValueError("the exact dlogK/dsigma identity drifted")
        if self.sample_zeta_sigma != self.sample_q - 1 / (1 + self.sample_sigma):
            raise ValueError("the exact dzeta/dsigma identity drifted")
        if self.ledger_digest != _digest(_action_payload(self)):
            raise ValueError("the exact action digest did not reconstruct")
        if (
            EXPECTED_ACTION_DIGEST != "TO_BE_FROZEN"
            and self.ledger_digest != EXPECTED_ACTION_DIGEST
        ):
            raise ValueError("the frozen exact action digest drifted")
        return self


class CanonicalLaunchLedger(_FrozenModel):
    positive_representatives: tuple[SymbolicRepresentative, ...]
    optimum_a_squared: Quadratic73
    optimum_b_squared: Quadratic73
    chi_squared: Quadratic73
    chi_times_b: Quadratic73
    signed_support_count: Literal[18]
    material_support_counts: tuple[Literal[54], Literal[54], Literal[198], Literal[492]]
    field_digests: tuple[Sha256Digest, Sha256Digest, Sha256Digest, Sha256Digest]
    e_bar: Quadratic73
    r_bar: Quadratic73
    e_second_bar: Quadratic73
    e_third_bar: Quadratic73
    q_zero: Quadratic73
    q_sigma_zero: Quadratic73
    zeta_sigma_zero: Quadratic73
    zeta_sigma_sigma_zero: Quadratic73
    k_zero_pi_squared_coefficient: Quadratic73
    k_zero_strictly_greater_than_one: Literal[True]
    k_zero_strict_proof: Literal["K0=216*pi^2*Ebar^3/Rbar; sqrt(73)>8 and pi^2>9 imply K0>1"]
    exact_material_formula: Literal[
        "F=N(u)-nu*Lambda*u;G=DN(u)[F]-nu*Lambda*F;H=2*B(F,F)+DN(u)[G]-nu*Lambda*G"
    ]
    q_sigma_formula: Literal["q_sigma=E^2*E'''/R^3-(2*q+3)*(q+2)"]
    ray_coordinate: Literal["chi=rho*c/nu=4*d/(3*s)"]
    mean_zero: Literal[True]
    hermitian: Literal[True]
    transverse: Literal[True]
    ledger_digest: Sha256Digest

    @model_validator(mode="after")
    def reconstructs_launch(self: Self) -> Self:
        expected_parameters = (
            (Fraction(29, 72), Fraction(-1, 72)),
            (Fraction(-5, 144), Fraction(1, 144)),
            (Fraction(305, 12), Fraction(37, 12)),
            (Fraction(5, 12), Fraction(1, 12)),
        )
        if (
            self.optimum_a_squared,
            self.optimum_b_squared,
            self.chi_squared,
            self.chi_times_b,
        ) != expected_parameters:
            raise ValueError("the canonical optimum or ray coordinate drifted")
        expected_scalars = (
            (Fraction(59, 2), Fraction(7, 2)),
            (Fraction(226, 9), Fraction(26, 9)),
            (Fraction(40720, 81), Fraction(4784, 81)),
            (Fraction(-28173736, 1215), Fraction(-3299336, 1215)),
            (Fraction(73, 6), Fraction(7, 6)),
            (Fraction(-444751, 360), Fraction(-51883, 360)),
            (Fraction(67, 6), Fraction(7, 6)),
            (Fraction(-444391, 360), Fraction(-51883, 360)),
        )
        if (
            self.e_bar,
            self.r_bar,
            self.e_second_bar,
            self.e_third_bar,
            self.q_zero,
            self.q_sigma_zero,
            self.zeta_sigma_zero,
            self.zeta_sigma_sigma_zero,
        ) != expected_scalars:
            raise ValueError("the reconstructed canonical material jet drifted")
        if self.positive_representatives != CANONICAL_REPRESENTATIVES:
            raise ValueError("the canonical Fourier recipe drifted")
        reconstructed_k = _q_scale(_q_divide(_q_power(self.e_bar, 3), self.r_bar), Fraction(216))
        if self.k_zero_pi_squared_coefficient != reconstructed_k:
            raise ValueError("K0/pi^2 did not reconstruct from the exact material jet")
        if not (
            self.k_zero_pi_squared_coefficient[0] + 8 * self.k_zero_pi_squared_coefficient[1] > 1
        ):
            raise ValueError("the exact K0>1 inequality lost its rational lower bound")
        if self.ledger_digest != _digest(_launch_payload(self)):
            raise ValueError("the canonical launch digest did not reconstruct")
        if (
            EXPECTED_LAUNCH_DIGEST != "TO_BE_FROZEN"
            and self.ledger_digest != EXPECTED_LAUNCH_DIGEST
        ):
            raise ValueError("the frozen canonical launch digest drifted")
        return self


class ScoutRunLedger(_FrozenModel):
    grid_size: Literal[14, 26]
    step_size: PositiveFiniteFloat
    step_count: Literal[200]
    final_time: PositiveFiniteFloat
    method: Literal["Cox-Matthews ETDRK2"]
    strict_mask_semantics: Literal["3*abs(k_i)<N for i=1,2,3"]
    retained_axis: tuple[int, ...]
    launch_bandwidth: Literal[1]
    initial_jerk_bandwidth: Literal[4]
    initial_support_embedded_without_aliasing: Literal[True]
    initial_enstrophy: PositiveFiniteFloat
    initial_production: PositiveFiniteFloat
    initial_q: PositiveFiniteFloat
    initial_q_sigma: FiniteFloat
    positive_arc_sample_count: PositiveInteger
    production_zero_event_brackets: tuple[EventBracket, ...]
    q_equals_one_event_brackets: tuple[EventBracket, ...]
    q_equals_barrier_event_brackets: tuple[EventBracket, ...]
    maximum_zeta: FiniteFloat
    maximum_zeta_time: NonnegativeFiniteFloat
    maximum_zeta_sigma: NonnegativeFiniteFloat
    maximum_action: FiniteFloat
    action_deficit: PositiveFiniteFloat
    action_identity_max_error: NonnegativeFiniteFloat
    final_zeta: FiniteFloat
    final_sigma: NonnegativeFiniteFloat
    minimum_positive_production: PositiveFiniteFloat
    contact_observed: Literal[False]
    all_samples_finite: Literal[True]
    observational_only: Literal[True]
    quantization_digits: Literal[7]
    observational_digest: Sha256Digest

    @model_validator(mode="after")
    def reconstructs_run(self: Self) -> Self:
        if self.step_size != STEP_SIZE or self.final_time != STEP_SIZE * STEP_COUNT:
            raise ValueError("the bounded observational time grid drifted")
        expected_axis = tuple(
            value
            for value in range(-self.grid_size // 2, self.grid_size // 2)
            if 3 * abs(value) < self.grid_size
        )
        if self.retained_axis != expected_axis:
            raise ValueError("the strict dealiased axis drifted")
        if self.positive_arc_sample_count > self.step_count + 1:
            raise ValueError("the positive-arc sample count exceeds the run")
        if self.maximum_zeta >= 0 or self.action_deficit <= 0:
            raise ValueError("the bounded observational scout reached contact")
        if self.production_zero_event_brackets:
            raise ValueError("the bounded scout unexpectedly left its first positive arc")
        if self.observational_digest != _digest(_run_payload(self)):
            raise ValueError("the observational run digest did not reconstruct")
        expected = EXPECTED_RUN_DIGESTS[0 if self.grid_size == 14 else 1]
        if expected != "0" * 64 and self.observational_digest != expected:
            raise ValueError("the frozen observational run digest drifted")
        return self


class TruthLedger(_FrozenModel):
    exact_action_identity_proved: Literal[True]
    exact_canonical_material_jet_proved: Literal[True]
    exact_first_contact_action_criterion_proved: Literal[True]
    observational_scout_completed: Literal[True]
    floating_scout_has_theorem_effect: Literal[False]
    contact_observed_in_bounded_scout: Literal[False]
    later_positive_arcs_excluded: Literal[False]
    reachable_contact_excluded: Literal[False]
    action_remainder_bound_proved: Literal[False]
    trajectory_tube_proved: Literal[False]
    endpoint_bound_proved: Literal[False]
    lifespan_proved: Literal[False]
    uniqueness_proved: Literal[False]
    continuation_proved: Literal[False]
    global_regularity_proved: Literal[False]
    arbitrary_data_regularity_proved: Literal[False]
    clay_solution_proved: Literal[False]


class B160Ledger(_FrozenModel):
    source: SourceLedger
    action: ExactActionLedger
    launch: CanonicalLaunchLedger
    runs: tuple[ScoutRunLedger, ScoutRunLedger]
    truth: TruthLedger

    @model_validator(mode="after")
    def reconstructs_scope(self: Self) -> Self:
        if tuple(run.grid_size for run in self.runs) != GRID_SIZES:
            raise ValueError("the bounded grid schedule drifted")
        if self.truth.floating_scout_has_theorem_effect:
            raise ValueError("the observational scout was promoted to theorem evidence")
        return self


class B160ReachableContactActionScoutCertificate(_FrozenModel):
    schema_version: Literal["b160-reachable-contact-action-scout-v1"]
    outcome: Literal["exact_action_boundary_with_observational_first_arc_scout"]
    ledger: B160Ledger
    mathematical_digest: Sha256Digest
    certificate_digest: Sha256Digest

    @model_validator(mode="after")
    def reconstructs_certificate(self: Self) -> Self:
        mathematical = _exact_digest(self.ledger)
        certificate = _certificate_digest(self.ledger)
        if self.mathematical_digest != mathematical:
            raise ValueError("the exact B160 mathematical digest did not reconstruct")
        if self.certificate_digest != certificate:
            raise ValueError("the complete B160 certificate digest did not reconstruct")
        if (
            EXPECTED_MATHEMATICAL_DIGEST != "TO_BE_FROZEN"
            and mathematical != EXPECTED_MATHEMATICAL_DIGEST
        ):
            raise ValueError("the frozen B160 mathematical digest drifted")
        if (
            EXPECTED_CERTIFICATE_DIGEST != "TO_BE_FROZEN"
            and certificate != EXPECTED_CERTIFICATE_DIGEST
        ):
            raise ValueError("the frozen B160 certificate digest drifted")
        return self


def _digest(value: object) -> Sha256Digest:
    return hashlib.sha256(
        json.dumps(value, separators=(",", ":"), default=str).encode()
    ).hexdigest()


def _verified(value: bool, message: VerificationMessage) -> Literal[True]:
    if not value:
        raise ReachableContactActionScoutError(message)
    return True


def _quadratic_payload(value: Quadratic73) -> list[list[int]]:
    return [[part.numerator, part.denominator] for part in value]


def _action_payload(value: ExactActionLedger) -> list[object]:
    return [
        value.positive_arc_hypotheses,
        value.sigma_definition,
        value.q_definition,
        value.inverse_saturation_definition,
        value.zeta_definition,
        value.log_r_sigma_identity,
        value.log_k_sigma_identity,
        value.zeta_sigma_identity,
        value.signed_action_definition,
        value.trajectory_identity,
        value.first_upward_contact_criterion,
        value.later_positive_arcs_excluded,
        [value.sample_sigma.numerator, value.sample_sigma.denominator],
        [value.sample_q.numerator, value.sample_q.denominator],
        [value.sample_log_k_sigma.numerator, value.sample_log_k_sigma.denominator],
        [value.sample_zeta_sigma.numerator, value.sample_zeta_sigma.denominator],
    ]


def _launch_payload(value: CanonicalLaunchLedger) -> list[object]:
    return [
        value.positive_representatives,
        *(
            _quadratic_payload(item)
            for item in (
                value.optimum_a_squared,
                value.optimum_b_squared,
                value.chi_squared,
                value.chi_times_b,
            )
        ),
        value.signed_support_count,
        value.material_support_counts,
        value.field_digests,
        *(
            _quadratic_payload(item)
            for item in (
                value.e_bar,
                value.r_bar,
                value.e_second_bar,
                value.e_third_bar,
                value.q_zero,
                value.q_sigma_zero,
                value.zeta_sigma_zero,
                value.zeta_sigma_sigma_zero,
                value.k_zero_pi_squared_coefficient,
            )
        ),
        value.k_zero_strictly_greater_than_one,
        value.k_zero_strict_proof,
        value.exact_material_formula,
        value.q_sigma_formula,
        value.ray_coordinate,
        value.mean_zero,
        value.hermitian,
        value.transverse,
    ]


def _quantized(value: float) -> str:
    return f"{value:.7e}"


def _run_payload(value: ScoutRunLedger) -> list[object]:
    return [
        value.grid_size,
        _quantized(value.step_size),
        value.step_count,
        _quantized(value.final_time),
        value.method,
        value.strict_mask_semantics,
        value.retained_axis,
        value.launch_bandwidth,
        value.initial_jerk_bandwidth,
        value.initial_support_embedded_without_aliasing,
        *(
            _quantized(item)
            for item in (
                value.initial_enstrophy,
                value.initial_production,
                value.initial_q,
                value.initial_q_sigma,
            )
        ),
        value.positive_arc_sample_count,
        [
            [_quantized(endpoint) for endpoint in bracket]
            for bracket in value.production_zero_event_brackets
        ],
        [
            [_quantized(endpoint) for endpoint in bracket]
            for bracket in value.q_equals_one_event_brackets
        ],
        [
            [_quantized(endpoint) for endpoint in bracket]
            for bracket in value.q_equals_barrier_event_brackets
        ],
        *(
            _quantized(item)
            for item in (
                value.maximum_zeta,
                value.maximum_zeta_time,
                value.maximum_zeta_sigma,
                value.maximum_action,
                value.action_deficit,
                value.action_identity_max_error,
                value.final_zeta,
                value.final_sigma,
                value.minimum_positive_production,
            )
        ),
        value.contact_observed,
        value.all_samples_finite,
        value.observational_only,
        value.quantization_digits,
    ]


def _exact_digest(ledger: B160Ledger) -> Sha256Digest:
    return _digest(
        [
            ledger.source.model_dump(mode="json"),
            _action_payload(ledger.action),
            _launch_payload(ledger.launch),
            ledger.truth.model_dump(mode="json"),
        ]
    )


def _certificate_digest(ledger: B160Ledger) -> Sha256Digest:
    return _digest(
        [
            _exact_digest(ledger),
            [run.observational_digest for run in ledger.runs],
        ]
    )


def _q_add(left: Quadratic73, right: Quadratic73) -> Quadratic73:
    return left[0] + right[0], left[1] + right[1]


def _q_scale(value: Quadratic73, scalar: ExactRational) -> Quadratic73:
    return scalar * value[0], scalar * value[1]


def _q_multiply(left: Quadratic73, right: Quadratic73) -> Quadratic73:
    return (
        left[0] * right[0] + ROOT_SQUARED * left[1] * right[1],
        left[0] * right[1] + left[1] * right[0],
    )


def _q_inverse(value: Quadratic73) -> Quadratic73:
    denominator = value[0] ** 2 - ROOT_SQUARED * value[1] ** 2
    return value[0] / denominator, -value[1] / denominator


def _q_divide(left: Quadratic73, right: Quadratic73) -> Quadratic73:
    return _q_multiply(left, _q_inverse(right))


def _q_power(value: Quadratic73, exponent: int) -> Quadratic73:
    if exponent < 0:
        return _q_power(_q_inverse(value), -exponent)
    result: Quadratic73 = (ONE, ZERO)
    factor = value
    power = exponent
    while power:
        if power & 1:
            result = _q_multiply(result, factor)
        factor = _q_multiply(factor, factor)
        power //= 2
    return result


def _gaussian_add(left: Gaussian, right: Gaussian) -> Gaussian:
    return left[0] + right[0], left[1] + right[1]


def _gaussian_multiply(left: Gaussian, right: Gaussian) -> Gaussian:
    return (
        left[0] * right[0] - left[1] * right[1],
        left[0] * right[1] + left[1] * right[0],
    )


def _polynomial(terms: Polynomial) -> Polynomial:
    return {
        powers: coefficient for powers, coefficient in terms.items() if coefficient != (ZERO, ZERO)
    }


def _monomial(powers: Powers, real: int = 1, imaginary: int = 0) -> Polynomial:
    return {powers: (Fraction(real), Fraction(imaginary))}


def _p_add(left: Polynomial, right: Polynomial) -> Polynomial:
    result = dict(left)
    for powers, coefficient in right.items():
        result[powers] = _gaussian_add(result.get(powers, (ZERO, ZERO)), coefficient)
    return _polynomial(result)


def _p_scale(value: Polynomial, scalar: ExactRational) -> Polynomial:
    return _polynomial(
        {
            powers: (scalar * coefficient[0], scalar * coefficient[1])
            for powers, coefficient in value.items()
        }
    )


def _p_multiply(left: Polynomial, right: Polynomial) -> Polynomial:
    result: Polynomial = {}
    for left_powers, left_coefficient in left.items():
        for right_powers, right_coefficient in right.items():
            powers: Powers = (
                left_powers[0] + right_powers[0],
                left_powers[1] + right_powers[1],
                left_powers[2] + right_powers[2],
                left_powers[3] + right_powers[3],
            )
            coefficient = _gaussian_multiply(left_coefficient, right_coefficient)
            result[powers] = _gaussian_add(result.get(powers, (ZERO, ZERO)), coefficient)
    return _polynomial(result)


def _p_conjugate(value: Polynomial) -> Polynomial:
    return {powers: (coefficient[0], -coefficient[1]) for powers, coefficient in value.items()}


def _v_zero() -> ExactVector:
    return {}, {}, {}


def _v_add(left: ExactVector, right: ExactVector) -> ExactVector:
    return (
        _p_add(left[0], right[0]),
        _p_add(left[1], right[1]),
        _p_add(left[2], right[2]),
    )


def _v_scale(value: ExactVector, scalar: ExactRational) -> ExactVector:
    return (
        _p_scale(value[0], scalar),
        _p_scale(value[1], scalar),
        _p_scale(value[2], scalar),
    )


def _v_multiply(value: ExactVector, scalar: Polynomial) -> ExactVector:
    return (
        _p_multiply(value[0], scalar),
        _p_multiply(value[1], scalar),
        _p_multiply(value[2], scalar),
    )


def _v_conjugate(value: ExactVector) -> ExactVector:
    return (
        _p_conjugate(value[0]),
        _p_conjugate(value[1]),
        _p_conjugate(value[2]),
    )


def _v_cross(left: ExactVector, right: ExactVector) -> ExactVector:
    return (
        _p_add(_p_multiply(left[1], right[2]), _p_scale(_p_multiply(left[2], right[1]), -ONE)),
        _p_add(_p_multiply(left[2], right[0]), _p_scale(_p_multiply(left[0], right[2]), -ONE)),
        _p_add(_p_multiply(left[0], right[1]), _p_scale(_p_multiply(left[1], right[0]), -ONE)),
    )


def _v_dot(left: ExactVector, right: ExactVector) -> Polynomial:
    return _p_add(
        _p_add(_p_multiply(left[0], right[0]), _p_multiply(left[1], right[1])),
        _p_multiply(left[2], right[2]),
    )


def _f_add_mode(field: ExactField, mode: FourierMode, value: ExactVector) -> None:
    combined = _v_add(field.get(mode, _v_zero()), value)
    if any(combined):
        field[mode] = combined
    else:
        field.pop(mode, None)


def _f_add(left: ExactField, right: ExactField) -> ExactField:
    result = dict(left)
    for mode, value in right.items():
        _f_add_mode(result, mode, value)
    return result


def _f_scale(left: ExactField, scalar: ExactRational) -> ExactField:
    return {mode: _v_scale(value, scalar) for mode, value in left.items()}


def _f_multiply(left: ExactField, scalar: Polynomial) -> ExactField:
    return {mode: _v_multiply(value, scalar) for mode, value in left.items()}


def _mode_vector(mode: FourierMode) -> ExactVector:
    return (
        _monomial((0, 0, 0, 0), mode[0]),
        _monomial((0, 0, 0, 0), mode[1]),
        _monomial((0, 0, 0, 0), mode[2]),
    )


def _curl(field: ExactField) -> ExactField:
    imaginary = _monomial((0, 0, 0, 0), real=0, imaginary=1)
    return {
        mode: _v_multiply(_v_cross(_mode_vector(mode), value), imaginary)
        for mode, value in field.items()
    }


def _convolution(left: ExactField, right: ExactField) -> ExactField:
    result: ExactField = {}
    for left_mode, left_value in left.items():
        for right_mode, right_value in right.items():
            mode: FourierMode = (
                left_mode[0] + right_mode[0],
                left_mode[1] + right_mode[1],
                left_mode[2] + right_mode[2],
            )
            _f_add_mode(result, mode, _v_cross(left_value, right_value))
    return result


def _project(field: ExactField) -> ExactField:
    result: ExactField = {}
    for mode, value in field.items():
        if mode == (0, 0, 0):
            continue
        mode_vector = _mode_vector(mode)
        mode_square = Fraction(sum(component * component for component in mode))
        dot = _v_dot(mode_vector, value)
        projected: ExactVector = (
            _p_add(value[0], _p_scale(_p_multiply(dot, mode_vector[0]), -ONE / mode_square)),
            _p_add(value[1], _p_scale(_p_multiply(dot, mode_vector[1]), -ONE / mode_square)),
            _p_add(value[2], _p_scale(_p_multiply(dot, mode_vector[2]), -ONE / mode_square)),
        )
        if any(projected):
            result[mode] = projected
    return result


def _bilinear(left: ExactField, right: ExactField) -> ExactField:
    rho = _monomial((0, 0, 0, 1))
    return _f_multiply(_project(_convolution(left, _curl(right))), rho)


def _lambda(field: ExactField) -> ExactField:
    return {
        mode: _v_scale(value, Fraction(sum(component * component for component in mode)))
        for mode, value in field.items()
    }


def _paired_inner(left: ExactField, right: ExactField) -> Polynomial:
    total: Polynomial = {}
    for mode, value in left.items():
        opposite = (-mode[0], -mode[1], -mode[2])
        if opposite in right:
            total = _p_add(total, _v_dot(value, right[opposite]))
    return total


def _enstrophy_inner(left: ExactField, right: ExactField) -> Polynomial:
    return _paired_inner(_curl(left), _curl(right))


def _canonical_exact_field() -> ExactField:
    a = _monomial((1, 0, 1, 0))
    ib = _monomial((0, 1, 1, 0), real=0, imaginary=1)
    negative_ib = _p_scale(ib, -ONE)
    zero: Polynomial = {}
    values: tuple[tuple[FourierMode, ExactVector], ...] = (
        ((0, 0, 1), (zero, a, zero)),
        ((0, 1, 0), (a, zero, zero)),
        ((1, 0, 0), (zero, zero, a)),
        ((0, 1, -1), (negative_ib, zero, zero)),
        ((0, 1, 1), (negative_ib, zero, zero)),
        ((1, -1, 0), (zero, zero, negative_ib)),
        ((1, 1, 0), (zero, zero, negative_ib)),
        ((1, 0, -1), (zero, ib, zero)),
        ((1, 0, 1), (zero, negative_ib, zero)),
    )
    field: ExactField = {}
    for mode, value in values:
        field[mode] = value
        field[(-mode[0], -mode[1], -mode[2])] = _v_conjugate(value)
    return field


def _field_digest(field: ExactField) -> Sha256Digest:
    payload: list[object] = []
    for mode, value in sorted(field.items()):
        payload.append(
            [
                mode,
                [
                    [
                        [
                            powers,
                            coefficient[0].numerator,
                            coefficient[0].denominator,
                            coefficient[1].numerator,
                            coefficient[1].denominator,
                        ]
                        for powers, coefficient in sorted(component.items())
                    ]
                    for component in value
                ],
            ]
        )
    return _digest(payload)


def _evaluate_x1(value: Polynomial) -> tuple[int, Quadratic73]:
    a_squared: Quadratic73 = (Fraction(29, 72), Fraction(-1, 72))
    b_squared: Quadratic73 = (Fraction(-5, 144), Fraction(1, 144))
    d_over_nine: Quadratic73 = (Fraction(1, 12), Fraction(1, 36))
    total: Quadratic73 = (ZERO, ZERO)
    rho_power: int | None = None
    for powers, coefficient in value.items():
        if coefficient[1] != 0:
            raise ReachableContactActionScoutError("a completed scalar material jet was not real")
        a_power = powers[0] - 2 * powers[2]
        b_power = powers[1] - powers[2]
        term_rho_power = powers[3] - powers[2]
        if a_power % 2 or b_power % 2:
            raise ReachableContactActionScoutError("a completed scalar retained a nested radical")
        if rho_power is None:
            rho_power = term_rho_power
        if term_rho_power != rho_power:
            raise ReachableContactActionScoutError("a completed scalar retained mixed rho powers")
        term = _q_scale(
            _q_multiply(
                _q_multiply(
                    _q_power(a_squared, a_power // 2),
                    _q_power(b_squared, b_power // 2),
                ),
                _q_power(d_over_nine, powers[2]),
            ),
            coefficient[0],
        )
        total = _q_add(total, term)
    if rho_power is None:
        raise ReachableContactActionScoutError("a completed scalar vanished")
    return rho_power, total


def _exact_material_replay() -> tuple[
    tuple[ExactField, ExactField, ExactField, ExactField, ExactField],
    tuple[Quadratic73, ...],
]:
    u = _canonical_exact_field()
    nonlinear = _bilinear(u, u)
    f = _f_add(nonlinear, _f_scale(_lambda(u), -ONE))
    g = _f_add(
        _f_add(_bilinear(f, u), _bilinear(u, f)),
        _f_scale(_lambda(f), -ONE),
    )
    h = _f_add(
        _f_add(_f_scale(_bilinear(f, f), Fraction(2)), _bilinear(g, u)),
        _f_add(_bilinear(u, g), _f_scale(_lambda(g), -ONE)),
    )
    energy = _p_scale(_enstrophy_inner(u, u), Fraction(1, 2))
    production = _enstrophy_inner(u, f)
    second = _p_add(_enstrophy_inner(f, f), _enstrophy_inner(u, g))
    third = _p_add(
        _p_scale(_enstrophy_inner(f, g), Fraction(3)),
        _enstrophy_inner(u, h),
    )
    completed = tuple(_evaluate_x1(value) for value in (energy, production, second, third))
    if tuple(power for power, _ in completed) != (-2, -2, -2, -2):
        raise ReachableContactActionScoutError("the completed material jet lost rho^-2 scaling")
    return (u, nonlinear, f, g, h), tuple(value for _, value in completed)


def _canonical_float_field(
    grid_size: Literal[14, 26],
) -> tuple[SpectralOperators, FourierVelocityField]:
    config = SpectralRunConfig(
        grid_size=grid_size,
        viscosity=VISCOSITY,
        side_length=SIDE_LENGTH,
        seed=160,
        active_bandwidth=4,
        absolute_tolerance=1.0e-11,
        relative_tolerance=1.0e-11,
    )
    operators = SpectralOperators(config)
    state = np.zeros(operators.velocity_shape, dtype=np.complex128)
    root = math.sqrt(73.0)
    a = math.sqrt((29.0 - root) / 72.0)
    b = math.sqrt((root - 5.0) / 144.0)
    chi = math.sqrt((305.0 + 37.0 * root) / 12.0)
    values: tuple[tuple[FourierMode, tuple[complex, complex, complex]], ...] = (
        ((0, 0, 1), (0j, chi * a + 0j, 0j)),
        ((0, 1, 0), (chi * a + 0j, 0j, 0j)),
        ((1, 0, 0), (0j, 0j, chi * a + 0j)),
        ((0, 1, -1), (-1j * chi * b, 0j, 0j)),
        ((0, 1, 1), (-1j * chi * b, 0j, 0j)),
        ((1, -1, 0), (0j, 0j, -1j * chi * b)),
        ((1, 1, 0), (0j, 0j, -1j * chi * b)),
        ((1, 0, -1), (0j, 1j * chi * b, 0j)),
        ((1, 0, 1), (0j, -1j * chi * b, 0j)),
    )
    for mode, vector in values:
        index = tuple(component % grid_size for component in mode)
        opposite = tuple((-component) % grid_size for component in mode)
        state[:, index[0], index[1], index[2]] = vector
        state[:, opposite[0], opposite[1], opposite[2]] = np.conjugate(vector)
    return operators, operators.project(state)


def _phi_arrays(rate: RealArray, step_size: float) -> tuple[RealArray, RealArray]:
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


def _etdrk2_step(operators: SpectralOperators, state: FourierVelocityField) -> FourierVelocityField:
    rate = np.asarray(VISCOSITY * operators.wave_number_squared, dtype=np.float64)
    exponential = np.exp(-rate * STEP_SIZE)
    phi_one, phi_two = _phi_arrays(rate, STEP_SIZE)
    nonlinear = operators.nonlinear_hat(state)
    stage = operators.project(exponential * state + phi_one * nonlinear)
    nonlinear_stage = operators.nonlinear_hat(stage)
    return operators.project(stage + phi_two * (nonlinear_stage - nonlinear))


def _crossing_brackets(times: list[float], values: list[float]) -> tuple[EventBracket, ...]:
    result: list[EventBracket] = []
    for index in range(1, len(values)):
        left = values[index - 1]
        right = values[index]
        if left == 0.0 or right == 0.0 or left * right < 0.0:
            result.append((times[index - 1], times[index]))
    return tuple(result)


def _record_production_sample(
    times: list[float], productions: list[float], time: float, production: float
) -> bool:
    times.append(time)
    productions.append(production)
    return production > 0.0


def _build_run(grid_size: Literal[14, 26], q_sigma_exact: float) -> ScoutRunLedger:
    operators, state = _canonical_float_field(grid_size)
    times: list[float] = []
    productions: list[float] = []
    production_event_times: list[float] = []
    production_event_values: list[float] = []
    qs: list[float] = []
    barriers: list[float] = []
    sigmas: list[float] = []
    zetas: list[float] = []
    actions: list[float] = []
    initial_energy = 0.0
    initial_log_k = 0.0
    action = 0.0
    previous_integrand = 0.0
    previous_sigma = 0.0
    for step in range(STEP_COUNT + 1):
        time = step * STEP_SIZE
        diagnostics = compute_critical_efficiency_diagnostics(operators, state)
        energy = diagnostics.enstrophy
        production = diagnostics.enstrophy_production
        if step == 0:
            initial_energy = energy
        if not _record_production_sample(
            production_event_times, production_event_values, time, production
        ):
            break
        second = diagnostics.second_enstrophy_derivative
        q = (energy * second - 2.0 * production**2) / production**2
        sigma = math.log(energy / initial_energy)
        log_k = math.log(GAMMA * energy**3 / production)
        if step == 0:
            initial_log_k = log_k
        zeta = sigma - math.log1p(sigma) - log_k
        integrand = q - 1.0 / (1.0 + sigma)
        if step:
            action += 0.5 * (previous_integrand + integrand) * (sigma - previous_sigma)
        times.append(time)
        productions.append(production)
        qs.append(q)
        barriers.append(integrand)
        sigmas.append(sigma)
        zetas.append(zeta)
        actions.append(action)
        previous_integrand = integrand
        previous_sigma = sigma
        if step < STEP_COUNT:
            state = _etdrk2_step(operators, state)
    maximum_index = max(range(len(zetas)), key=zetas.__getitem__)
    identity_errors = [
        abs(value - (zetas[index] + initial_log_k)) for index, value in enumerate(actions)
    ]
    draft = ScoutRunLedger.model_construct(
        grid_size=grid_size,
        step_size=STEP_SIZE,
        step_count=STEP_COUNT,
        final_time=STEP_SIZE * STEP_COUNT,
        method="Cox-Matthews ETDRK2",
        strict_mask_semantics="3*abs(k_i)<N for i=1,2,3",
        retained_axis=tuple(
            value for value in range(-grid_size // 2, grid_size // 2) if 3 * abs(value) < grid_size
        ),
        launch_bandwidth=1,
        initial_jerk_bandwidth=4,
        initial_support_embedded_without_aliasing=True,
        initial_enstrophy=initial_energy,
        initial_production=productions[0],
        initial_q=qs[0],
        initial_q_sigma=q_sigma_exact,
        positive_arc_sample_count=len(times),
        production_zero_event_brackets=_crossing_brackets(
            production_event_times, production_event_values
        ),
        q_equals_one_event_brackets=_crossing_brackets(times, [value - 1.0 for value in qs]),
        q_equals_barrier_event_brackets=_crossing_brackets(times, barriers),
        maximum_zeta=zetas[maximum_index],
        maximum_zeta_time=times[maximum_index],
        maximum_zeta_sigma=sigmas[maximum_index],
        maximum_action=max(actions),
        action_deficit=initial_log_k - max(actions),
        action_identity_max_error=max(identity_errors),
        final_zeta=zetas[-1],
        final_sigma=sigmas[-1],
        minimum_positive_production=min(productions),
        contact_observed=False,
        all_samples_finite=_verified(
            all(
                math.isfinite(value)
                for values in (productions, qs, sigmas, zetas, actions)
                for value in values
            ),
            "the observational row contains a non-finite sample",
        ),
        observational_only=True,
        quantization_digits=7,
        observational_digest="0" * 64,
    )
    candidate = draft.model_copy(update={"observational_digest": _digest(_run_payload(draft))})
    return ScoutRunLedger.model_validate(candidate, strict=True)


def _own_source_path() -> str:
    return "src/ns_persistence/experiments/reachable_contact_action_scout.py"


def _repository_root() -> Path:
    return Path(__file__).resolve().parents[3]


def _validate_source_locks(repository_root: Path) -> None:
    for relative_path, expected in SOURCE_LOCKS:
        observed = hashlib.sha256((repository_root / relative_path).read_bytes()).hexdigest()
        if observed != expected:
            raise ReachableContactActionScoutError(f"source lock drifted for {relative_path}")


def _build_action() -> ExactActionLedger:
    draft = ExactActionLedger.model_construct(
        positive_arc_hypotheses="E>0 and R=E'>0",
        sigma_definition="sigma=log(E/E0)",
        q_definition="q=(E*E''-2*R^2)/R^2",
        inverse_saturation_definition="K=gamma*E^3/(nu^3*R)",
        zeta_definition="zeta=log(A/[C0*(1+sigma)])=sigma-log(1+sigma)-log(K)",
        log_r_sigma_identity="dlogR/dsigma=q+2",
        log_k_sigma_identity="dlogK/dsigma=1-q",
        zeta_sigma_identity="dzeta/dsigma=q-1/(1+sigma)",
        signed_action_definition="I(sigma)=integral_0^sigma[q(s)-1/(1+s)]ds",
        trajectory_identity="zeta(sigma)=I(sigma)-log(K0)",
        first_upward_contact_criterion=(
            "I(sigma*)=log(K0),I(sigma)<log(K0) for 0<=sigma<sigma*,q(sigma*)>=1/(1+sigma*)"
        ),
        later_positive_arcs_excluded=False,
        sample_sigma=Fraction(2, 3),
        sample_q=Fraction(7, 5),
        sample_log_k_sigma=Fraction(-2, 5),
        sample_zeta_sigma=Fraction(4, 5),
        ledger_digest="0" * 64,
    )
    candidate = draft.model_copy(update={"ledger_digest": _digest(_action_payload(draft))})
    return ExactActionLedger.model_validate(candidate, strict=True)


def _build_launch() -> CanonicalLaunchLedger:
    fields, scalars = _exact_material_replay()
    observed_counts = tuple(len(field) for field in fields)
    if observed_counts != (18, 54, 54, 198, 492):
        raise ReachableContactActionScoutError("the exact material support census drifted")
    signed_support_count: Literal[18] = 18
    material_support_counts: tuple[Literal[54], Literal[54], Literal[198], Literal[492]] = (
        54,
        54,
        198,
        492,
    )
    field_digests = (
        _field_digest(fields[1]),
        _field_digest(fields[2]),
        _field_digest(fields[3]),
        _field_digest(fields[4]),
    )
    energy, production, second, third = scalars
    production_squared = _q_multiply(production, production)
    q = _q_divide(
        _q_add(
            _q_multiply(energy, second),
            _q_scale(production_squared, Fraction(-2)),
        ),
        production_squared,
    )
    q_sigma = _q_add(
        _q_divide(
            _q_multiply(_q_multiply(energy, energy), third),
            _q_power(production, 3),
        ),
        _q_scale(
            _q_multiply(
                _q_add(_q_scale(q, Fraction(2)), (Fraction(3), ZERO)),
                _q_add(q, (Fraction(2), ZERO)),
            ),
            Fraction(-1),
        ),
    )
    k_zero_coefficient = _q_scale(_q_divide(_q_power(energy, 3), production), Fraction(216))
    k_zero_greater_than_one = _verified(
        k_zero_coefficient[0] + 8 * k_zero_coefficient[1] > 1,
        "the exact K0 lower bound did not reconstruct",
    )
    draft = CanonicalLaunchLedger.model_construct(
        positive_representatives=CANONICAL_REPRESENTATIVES,
        optimum_a_squared=(Fraction(29, 72), Fraction(-1, 72)),
        optimum_b_squared=(Fraction(-5, 144), Fraction(1, 144)),
        chi_squared=(Fraction(305, 12), Fraction(37, 12)),
        chi_times_b=(Fraction(5, 12), Fraction(1, 12)),
        signed_support_count=signed_support_count,
        material_support_counts=material_support_counts,
        field_digests=field_digests,
        e_bar=energy,
        r_bar=production,
        e_second_bar=second,
        e_third_bar=third,
        q_zero=q,
        q_sigma_zero=q_sigma,
        zeta_sigma_zero=_q_add(q, (Fraction(-1), ZERO)),
        zeta_sigma_sigma_zero=_q_add(q_sigma, (Fraction(1), ZERO)),
        k_zero_pi_squared_coefficient=k_zero_coefficient,
        k_zero_strictly_greater_than_one=k_zero_greater_than_one,
        k_zero_strict_proof=("K0=216*pi^2*Ebar^3/Rbar; sqrt(73)>8 and pi^2>9 imply K0>1"),
        exact_material_formula="F=N(u)-nu*Lambda*u;G=DN(u)[F]-nu*Lambda*F;H=2*B(F,F)+DN(u)[G]-nu*Lambda*G",
        q_sigma_formula="q_sigma=E^2*E'''/R^3-(2*q+3)*(q+2)",
        ray_coordinate="chi=rho*c/nu=4*d/(3*s)",
        mean_zero=True,
        hermitian=True,
        transverse=True,
        ledger_digest="0" * 64,
    )
    candidate = draft.model_copy(update={"ledger_digest": _digest(_launch_payload(draft))})
    return CanonicalLaunchLedger.model_validate(candidate, strict=True)


@lru_cache(maxsize=1)
def build_b160_reachable_contact_action_scout_certificate() -> (
    B160ReachableContactActionScoutCertificate
):
    _validate_source_locks(_repository_root())
    action = _build_action()
    launch = _build_launch()
    q_sigma_float = launch.q_sigma_zero[0] + launch.q_sigma_zero[1] * math.sqrt(73.0)
    ledger = B160Ledger(
        source=SourceLedger(
            source_locks=SOURCE_LOCKS,
            source_lock_digest=_digest(SOURCE_LOCKS),
            imported_dependency_paths=tuple(
                sorted(EXPECTED_LOCAL_IMPORT_SOURCE_PATHS - {_own_source_path()})
            ),
        ),
        action=action,
        launch=launch,
        runs=(
            _build_run(GRID_SIZES[0], q_sigma_float),
            _build_run(GRID_SIZES[1], q_sigma_float),
        ),
        truth=TruthLedger(
            exact_action_identity_proved=True,
            exact_canonical_material_jet_proved=True,
            exact_first_contact_action_criterion_proved=True,
            observational_scout_completed=True,
            floating_scout_has_theorem_effect=False,
            contact_observed_in_bounded_scout=False,
            later_positive_arcs_excluded=False,
            reachable_contact_excluded=False,
            action_remainder_bound_proved=False,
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
    mathematical = _exact_digest(ledger)
    certificate = _certificate_digest(ledger)
    return B160ReachableContactActionScoutCertificate(
        schema_version=SCHEMA_VERSION,
        outcome=OUTCOME,
        ledger=ledger,
        mathematical_digest=mathematical,
        certificate_digest=certificate,
    )
