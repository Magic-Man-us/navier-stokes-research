from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.certification.intervals import (
    add_intervals,
    divide_intervals,
    multiply_intervals,
    point_interval,
    scale_interval,
    sqrt_interval,
    square_interval,
    subtract_intervals,
)
from ns_persistence.sparse_diagnostics import evaluate_sparse_diagnostics
from ns_persistence.types import (
    ExactGaussianFourierField,
    ExactGaussianFourierVector,
    ExactRational,
    ExactSparseFourierField,
    FourierMode,
    PositiveInteger,
    RationalIntervalBounds,
    Sha256Digest,
)

SCHEMA_VERSION: Literal["b159-two-profile-contact-defect-gate-v1"] = (
    "b159-two-profile-contact-defect-gate-v1"
)
OUTCOME: Literal["strict_negative_admissible_all_state_contact_counterexample"] = (
    "strict_negative_admissible_all_state_contact_counterexample"
)
EXPECTED_MATHEMATICAL_DIGEST = "f63069a6fa107f4def410c1872afe5255251346fe49a5d53d7eb3197ab50a6f6"
EXPECTED_BASE_PROFILE_DIGEST = "bcf04c593db45143a63abb64a1ebcb040774935d08fd169252f2e2d393bef1c3"
EXPECTED_MIXTURE_PROFILE_DIGEST = "9e8ed40df3de7d48ed8ff0ec91eff65866e410207b1b67f3e4d026cc3e63b089"
EXPECTED_TRANSCENDENTAL_DIGEST = "9137f00fc93a3f70e81a5703c0b5cca2123b016f58be97167846388cff05688e"
EXPECTED_PRIMARY_ROW_DIGEST = "1f27cb3920615eb9715d62910bb9dfd7b70e9a5167d35f02003283a6e0e31ecb"
EXPECTED_CONTROL_ROW_DIGEST = "7a9b44c169a6dd29c9abfaac1ffb1b6b7b6d6d2aee1bd3bb2af2925c1a5c4be9"

DYADIC_BITS: PositiveInteger = 192
PI_FIFTH_TERMS: PositiveInteger = 120
PI_239TH_TERMS: PositiveInteger = 40
LOG_TERMS: PositiveInteger = 96
ROOT_STEPS: PositiveInteger = 128
PRIMARY_AMPLITUDE: PositiveInteger = 1_600
CONTROL_AMPLITUDE: PositiveInteger = 400
DILATION: PositiveInteger = 2
TRANSLATION: FourierMode = (1, 2, 3)
FIRST_WEIGHT = Fraction(3, 5)
SECOND_WEIGHT = Fraction(4, 5)
ZERO = Fraction(0)
ONE = Fraction(1)
ZERO_GAUSSIAN = (ZERO, ZERO)
ZERO_VECTOR: ExactGaussianFourierVector = (
    ZERO_GAUSSIAN,
    ZERO_GAUSSIAN,
    ZERO_GAUSSIAN,
)

type NonnegativeCount = Annotated[int, Strict(), Field(ge=0)]
type SourcePath = Annotated[str, Field(min_length=1)]
type VerificationMessage = Annotated[str, Field(min_length=1)]
type RawGaussian = tuple[int, int]
type RawVector = tuple[RawGaussian, RawGaussian, RawGaussian]
type RawRepresentative = tuple[FourierMode, RawVector]
type Invariants = tuple[
    ExactRational,
    ExactRational,
    ExactRational,
    ExactRational,
    ExactRational,
    ExactRational,
]
type RowName = Literal["primary_two_profile", "base_control"]

BASE_REPRESENTATIVES: tuple[RawRepresentative, ...] = (
    ((1, 0, 0), ((0, 0), (-1, 1), (-1, 3))),
    ((0, 1, 0), ((-1, -3), (0, 0), (3, 1))),
    ((1, 1, 0), ((0, 0), (0, 0), (-1, -1))),
    ((0, 0, 1), ((-3, 3), (3, 3), (0, 0))),
)

SOURCE_LOCKS: tuple[tuple[SourcePath, Sha256Digest], ...] = (
    (
        "proofs/b158-bubble-tree-atlas-boundary.md",
        "2f9071e12263787e4a39104666eb91a0ab928a29367432b71f336ecec20fa9d5",
    ),
    (
        "proofs/b158-bubble-tree-atlas-boundary-review.md",
        "9e59555dc7cef9d929af4a3205602dcad7ce99bdba77f12b40ae556eb51ccc62",
    ),
    (
        "proofs/critical-efficiency-osgood-criterion.md",
        "e2879d23de862a46883a4308839ca7143fedec26d1d1c064923609bca05d9535",
    ),
    (
        "proofs/material-curvature-obstruction.md",
        "b66421c9f22a52befc9cb25a03debc0a7d55dc6411f09c6b6e8c2b42b8594bca",
    ),
    (
        "tests/test_weighted_normal_residual_monomial_obstruction.py",
        "139018f3b5124cdfbfc33e109fc66c5e89d79576a7460cce33e5ebba81958d8d",
    ),
    (
        "tests/test_finite_support_clean_edge_obstruction.py",
        "a95aacb3357e51a0d394601410bee3224891af18b7b71b346b98878e24530346",
    ),
    (
        "tests/test_threshold_crossing_sign_indefinite.py",
        "7baf7452beb0ed78577e5f7d84b13c0efeb2f0e7fb31904cfeadd4b40df94a55",
    ),
    (
        "tests/test_material_curvature_obstruction.py",
        "4e9ff8d33d7b99e20f9160f83fa43a91823743a1440c2db5c14dea2717e970aa",
    ),
    (
        "src/ns_persistence/__init__.py",
        "3172ab29115e925501591239b3b9f0b3a3761fd9f94b9d7cfb7aee5078878cb4",
    ),
    (
        "src/ns_persistence/certification/__init__.py",
        "3c6dbc8a8e403b7bc9c77677d137c8ef51b02f4e6107d13cfdb285285a299213",
    ),
    (
        "src/ns_persistence/certification/genuinely_3d.py",
        "dde05de014b9dcd8c1a2306f3c9d278689c5d6786e4b48d39b83762b48fed422",
    ),
    (
        "src/ns_persistence/certification/intervals.py",
        "c51fe17ec80564ea2f27d89b24d138de433b0da2a0573dcc9a566bd09981b480",
    ),
    (
        "src/ns_persistence/certification/local_persistence.py",
        "0df82f9b7b814dd2484e6fdfa67523d5b173d138f3a25b388eb9e1c0b144f76e",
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
        "src/ns_persistence/sparse_diagnostics.py",
        "eff3bc65d228a9ab7bebbc10144c09880280d4a83c73fdf09ac6c3047378e483",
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
        "src/ns_persistence/certification/__init__.py",
        "src/ns_persistence/certification/genuinely_3d.py",
        "src/ns_persistence/certification/intervals.py",
        "src/ns_persistence/certification/local_persistence.py",
        "src/ns_persistence/diagnostics.py",
        "src/ns_persistence/experiments/__init__.py",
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


class TwoProfileContactDefectError(ArithmeticError):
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
            raise ValueError("the B159 source locks drifted")
        if self.source_lock_digest != _digest(self.source_locks):
            raise ValueError("the B159 source-lock digest did not reconstruct")
        expected = tuple(sorted(EXPECTED_LOCAL_IMPORT_SOURCE_PATHS - {_own_source_path()}))
        if self.imported_dependency_paths != expected:
            raise ValueError("the B159 imported dependency closure drifted")
        return self


class ProfileLedger(_FrozenModel):
    name: Literal["positive_f_base", "translated_dilated_mixture"]
    support_count: PositiveInteger
    nonlinear_support_count: PositiveInteger
    field_digest: Sha256Digest
    nonlinear_digest: Sha256Digest
    e: ExactRational
    s: ExactRational
    d: ExactRational
    q4: ExactRational
    q3: ExactRational
    q2: ExactRational
    mean_zero: Literal[True]
    hermitian: Literal[True]
    transverse: Literal[True]
    ledger_digest: Sha256Digest

    @model_validator(mode="after")
    def reconstructs_profile(self: Self) -> Self:
        expected: tuple[
            int,
            int,
            ExactRational,
            ExactRational,
            ExactRational,
            ExactRational,
            ExactRational,
            ExactRational,
        ]
        if self.name == "positive_f_base":
            expected = (
                8,
                24,
                Fraction(72),
                Fraction(8),
                Fraction(152),
                Fraction(1_600),
                Fraction(-80),
                Fraction(336),
            )
            frozen = EXPECTED_BASE_PROFILE_DIGEST
        else:
            expected = (
                16,
                84,
                Fraction(72),
                Fraction(728, 125),
                Fraction(11_096, 25),
                Fraction(5_349_056, 3_125),
                Fraction(-4_528, 25),
                Fraction(17_808, 5),
            )
            frozen = EXPECTED_MIXTURE_PROFILE_DIGEST
        observed = (
            self.support_count,
            self.nonlinear_support_count,
            self.e,
            self.s,
            self.d,
            self.q4,
            self.q3,
            self.q2,
        )
        if observed != expected:
            raise ValueError(f"the {self.name} exact invariants drifted")
        if self.ledger_digest != _digest(_profile_payload(self)):
            raise ValueError(f"the {self.name} digest did not reconstruct")
        if frozen != "TO_BE_FROZEN" and self.ledger_digest != frozen:
            raise ValueError(f"the frozen {self.name} digest drifted")
        return self


class TranscendentalLedger(_FrozenModel):
    dyadic_bits: Literal[192]
    pi_formula: Literal["pi=16*atan(1/5)-4*atan(1/239)"]
    pi_terms: tuple[Literal[120], Literal[40]]
    log_formula: Literal["log(x)=k*log(2)+2*atanh((y-1)/(y+1))"]
    log_terms: Literal[96]
    root_steps: Literal[128]
    pi: RationalIntervalBounds
    rho: RationalIntervalBounds
    gamma: RationalIntervalBounds
    ledger_digest: Sha256Digest

    @model_validator(mode="after")
    def reconstructs_constants(self: Self) -> Self:
        if not Fraction(3) < self.pi[0] <= self.pi[1] < Fraction(22, 7):
            raise ValueError("the directed pi enclosure failed")
        if self.rho[0] <= 0 or self.gamma[0] <= 0:
            raise ValueError("a directed physical constant is not positive")
        if self.ledger_digest != _digest(_transcendental_payload(self)):
            raise ValueError("the transcendental digest did not reconstruct")
        if (
            EXPECTED_TRANSCENDENTAL_DIGEST != "TO_BE_FROZEN"
            and self.ledger_digest != EXPECTED_TRANSCENDENTAL_DIGEST
        ):
            raise ValueError("the frozen transcendental digest drifted")
        return self


class ContactRow(_FrozenModel):
    name: RowName
    amplitude: PositiveInteger
    profile: ProfileLedger
    production_margin: RationalIntervalBounds
    enstrophy: ExactRational
    enstrophy_production: RationalIntervalBounds
    second_derivative_polynomial: RationalIntervalBounds
    material_curvature: RationalIntervalBounds
    curvature_minus_production_square: RationalIntervalBounds
    direct_material_replay: bool
    direct_support_counts: tuple[NonnegativeCount, NonnegativeCount, NonnegativeCount]
    direct_pair_counts: tuple[NonnegativeCount, NonnegativeCount]
    direct_second_derivative: RationalIntervalBounds
    direct_contains_polynomial: bool
    k: RationalIntervalBounds
    root: RationalIntervalBounds
    log_root: RationalIntervalBounds
    lower_root_residual: RationalIntervalBounds
    upper_root_residual: RationalIntervalBounds
    e0: RationalIntervalBounds
    division_free_defect: RationalIntervalBounds
    material_formula: Literal[
        "E''=rho^2*q4*c^4+rho*q3*c^3+q2*c^2=||curl F||^2+<curl u,curl DF(u)[F]>"
    ]
    contact_formula: Literal["r/(1+log(r))=K=gamma*E^3/E'=gamma*e^3*c^4/P"]
    coarse_sign_lemma: Literal["r>1 and Q>(E')^2 imply (E')^2-(1+log(r))*Q<0"]
    ledger_digest: Sha256Digest

    @model_validator(mode="after")
    def reconstructs_contact(self: Self) -> Self:
        expected_profile = {
            "primary_two_profile": "translated_dilated_mixture",
            "base_control": "positive_f_base",
        }[self.name]
        expected_amplitude = {
            "primary_two_profile": PRIMARY_AMPLITUDE,
            "base_control": CONTROL_AMPLITUDE,
        }[self.name]
        if self.profile.name != expected_profile or self.amplitude != expected_amplitude:
            raise ValueError("the contact row detached from its profile or amplitude")
        if self.production_margin[0] <= 0 or self.k[0] <= 1 or self.root[0] <= 1:
            raise ValueError("the positive-production contact branch failed")
        if self.curvature_minus_production_square[0] <= 0:
            raise ValueError("the root-independent strict sign gate failed")
        if self.lower_root_residual[1] >= 0 or self.upper_root_residual[0] <= 0:
            raise ValueError("the directed contact root is not bracketed")
        if self.e0[0] <= 0 or self.division_free_defect[1] >= 0:
            raise ValueError("the exact contact defect is not strictly negative")
        if self.name == "primary_two_profile":
            if not self.direct_material_replay:
                raise ValueError("the primary direct material replay is missing")
            if self.direct_support_counts != (16, 105, 361):
                raise ValueError("the primary material support census drifted")
            if self.direct_pair_counts != (256, 3_360):
                raise ValueError("the primary material pair census drifted")
            if not self.direct_contains_polynomial or not _contains(
                self.direct_second_derivative, self.second_derivative_polynomial
            ):
                raise ValueError("the direct and polynomial E'' replays detached")
        elif any((*self.direct_support_counts, *self.direct_pair_counts)) or any(
            (self.direct_material_replay, self.direct_contains_polynomial)
        ):
            raise ValueError("the base control falsely claims a direct replay")
        if self.ledger_digest != _digest(_row_payload(self)):
            raise ValueError(f"the {self.name} digest did not reconstruct")
        frozen = {
            "primary_two_profile": EXPECTED_PRIMARY_ROW_DIGEST,
            "base_control": EXPECTED_CONTROL_ROW_DIGEST,
        }[self.name]
        if frozen != "TO_BE_FROZEN" and self.ledger_digest != frozen:
            raise ValueError(f"the frozen {self.name} digest drifted")
        return self


class TruthLedger(_FrozenModel):
    exact_base_control_counterexample: Literal[True]
    exact_two_profile_counterexample: Literal[True]
    mixing_necessary_for_all_state_counterexample: Literal[False]
    all_state_favorable_defect_inequality_falsified: Literal[True]
    reachability_proved: Literal[False]
    reachable_first_contact_theorem_falsified: Literal[False]
    trajectory_tube_proved: Literal[False]
    endpoint_bound_proved: Literal[False]
    lifespan_proved: Literal[False]
    uniqueness_proved: Literal[False]
    continuation_proved: Literal[False]
    global_regularity_proved: Literal[False]
    arbitrary_data_regularity_proved: Literal[False]
    clay_solution_proved: Literal[False]


class B159Ledger(_FrozenModel):
    source: SourceLedger
    dilation: Literal[2]
    translation: FourierMode
    weights: tuple[ExactRational, ExactRational]
    dilation_formula: Literal["(U_n W)_(n*k)=n^-1*W_k"]
    translation_formula: Literal["(tau_m U_n W)_(n*k)=i^(-n*k_dot_m)*(U_n W)_(n*k)"]
    phase_conjugacy: Literal["phase(-k)=conjugate(phase(k))"]
    base: ProfileLedger
    mixture: ProfileLedger
    transcendentals: TranscendentalLedger
    primary: ContactRow
    base_control: ContactRow
    general_contact_lemma: Literal[
        "E'>0,K=gamma*E^3/E'>1 gives unique r>1 and E0=E/r; Q>(E')^2 gives G<0"
    ]
    truth: TruthLedger

    @model_validator(mode="after")
    def reconstructs_scope(self: Self) -> Self:
        if self.translation != TRANSLATION or self.weights != (FIRST_WEIGHT, SECOND_WEIGHT):
            raise ValueError("the two-profile construction parameters drifted")
        if self.primary.profile != self.mixture or self.base_control.profile != self.base:
            raise ValueError("a contact row detached from its exact profile")
        if not (
            self.truth.exact_base_control_counterexample
            and self.truth.exact_two_profile_counterexample
            and self.truth.all_state_favorable_defect_inequality_falsified
        ):
            raise ValueError("the exact all-state conclusion was lost")
        return self


class B159TwoProfileContactDefectCertificate(_FrozenModel):
    schema_version: Literal["b159-two-profile-contact-defect-gate-v1"]
    outcome: Literal["strict_negative_admissible_all_state_contact_counterexample"]
    ledger: B159Ledger
    mathematical_digest: Sha256Digest

    @model_validator(mode="after")
    def reconstructs_mathematical_digest(self: Self) -> Self:
        observed = hashlib.sha256(self.ledger.model_dump_json().encode()).hexdigest()
        if self.mathematical_digest != observed:
            raise ValueError("the B159 mathematical digest did not reconstruct")
        if (
            EXPECTED_MATHEMATICAL_DIGEST != "TO_BE_FROZEN"
            and self.mathematical_digest != EXPECTED_MATHEMATICAL_DIGEST
        ):
            raise ValueError(f"the frozen B159 mathematical digest drifted to {observed}")
        return self


def _digest(value: object) -> Sha256Digest:
    return hashlib.sha256(
        json.dumps(value, separators=(",", ":"), sort_keys=False).encode()
    ).hexdigest()


def _fraction_payload(value: ExactRational) -> list[int]:
    return [value.numerator, value.denominator]


def _interval_payload(value: RationalIntervalBounds) -> list[list[int]]:
    return [_fraction_payload(value[0]), _fraction_payload(value[1])]


def _profile_payload(value: ProfileLedger) -> list[object]:
    return [
        value.name,
        value.support_count,
        value.nonlinear_support_count,
        value.field_digest,
        value.nonlinear_digest,
        *(
            _fraction_payload(item)
            for item in (value.e, value.s, value.d, value.q4, value.q3, value.q2)
        ),
        value.mean_zero,
        value.hermitian,
        value.transverse,
    ]


def _transcendental_payload(value: TranscendentalLedger) -> list[object]:
    return [
        value.dyadic_bits,
        value.pi_formula,
        list(value.pi_terms),
        value.log_formula,
        value.log_terms,
        value.root_steps,
        _interval_payload(value.pi),
        _interval_payload(value.rho),
        _interval_payload(value.gamma),
    ]


def _row_payload(value: ContactRow) -> list[object]:
    return [
        value.name,
        value.amplitude,
        value.profile.ledger_digest,
        _interval_payload(value.production_margin),
        _fraction_payload(value.enstrophy),
        _interval_payload(value.enstrophy_production),
        _interval_payload(value.second_derivative_polynomial),
        _interval_payload(value.material_curvature),
        _interval_payload(value.curvature_minus_production_square),
        value.direct_material_replay,
        list(value.direct_support_counts),
        list(value.direct_pair_counts),
        _interval_payload(value.direct_second_derivative),
        value.direct_contains_polynomial,
        _interval_payload(value.k),
        _interval_payload(value.root),
        _interval_payload(value.log_root),
        _interval_payload(value.lower_root_residual),
        _interval_payload(value.upper_root_residual),
        _interval_payload(value.e0),
        _interval_payload(value.division_free_defect),
        value.material_formula,
        value.contact_formula,
        value.coarse_sign_lemma,
    ]


def _negative_mode(mode: FourierMode) -> FourierMode:
    return -mode[0], -mode[1], -mode[2]


def _add_modes(left: FourierMode, right: FourierMode) -> FourierMode:
    return left[0] + right[0], left[1] + right[1], left[2] + right[2]


def _gaussian_add(
    left: tuple[Fraction, Fraction],
    right: tuple[Fraction, Fraction],
) -> tuple[Fraction, Fraction]:
    return left[0] + right[0], left[1] + right[1]


def _gaussian_multiply(
    left: tuple[Fraction, Fraction],
    right: tuple[Fraction, Fraction],
) -> tuple[Fraction, Fraction]:
    return (
        left[0] * right[0] - left[1] * right[1],
        left[0] * right[1] + left[1] * right[0],
    )


def _gaussian_scale(
    value: tuple[Fraction, Fraction], scalar: ExactRational
) -> tuple[Fraction, Fraction]:
    return scalar * value[0], scalar * value[1]


def _gaussian_conjugate(
    value: tuple[Fraction, Fraction],
) -> tuple[Fraction, Fraction]:
    return value[0], -value[1]


def _vector_add(
    left: ExactGaussianFourierVector,
    right: ExactGaussianFourierVector,
) -> ExactGaussianFourierVector:
    first = _gaussian_add(left[0], right[0])
    second = _gaussian_add(left[1], right[1])
    third = _gaussian_add(left[2], right[2])
    return first, second, third


def _vector_scale(
    value: ExactGaussianFourierVector, scalar: ExactRational
) -> ExactGaussianFourierVector:
    return (
        _gaussian_scale(value[0], scalar),
        _gaussian_scale(value[1], scalar),
        _gaussian_scale(value[2], scalar),
    )


def _vector_gaussian_scale(
    value: ExactGaussianFourierVector,
    scalar: tuple[Fraction, Fraction],
) -> ExactGaussianFourierVector:
    return (
        _gaussian_multiply(scalar, value[0]),
        _gaussian_multiply(scalar, value[1]),
        _gaussian_multiply(scalar, value[2]),
    )


def _vector_conjugate(value: ExactGaussianFourierVector) -> ExactGaussianFourierVector:
    return (
        _gaussian_conjugate(value[0]),
        _gaussian_conjugate(value[1]),
        _gaussian_conjugate(value[2]),
    )


def _vector_cross(
    left: ExactGaussianFourierVector,
    right: ExactGaussianFourierVector,
) -> ExactGaussianFourierVector:
    negative = Fraction(-1)
    return (
        _gaussian_add(
            _gaussian_multiply(left[1], right[2]),
            _gaussian_scale(_gaussian_multiply(left[2], right[1]), negative),
        ),
        _gaussian_add(
            _gaussian_multiply(left[2], right[0]),
            _gaussian_scale(_gaussian_multiply(left[0], right[2]), negative),
        ),
        _gaussian_add(
            _gaussian_multiply(left[0], right[1]),
            _gaussian_scale(_gaussian_multiply(left[1], right[0]), negative),
        ),
    )


def _vector_dot(
    left: ExactGaussianFourierVector,
    right: ExactGaussianFourierVector,
) -> tuple[Fraction, Fraction]:
    result = ZERO_GAUSSIAN
    for left_component, right_component in zip(left, right, strict=True):
        result = _gaussian_add(result, _gaussian_multiply(left_component, right_component))
    return result


def _mode_vector(mode: FourierMode) -> ExactGaussianFourierVector:
    return (
        (Fraction(mode[0]), ZERO),
        (Fraction(mode[1]), ZERO),
        (Fraction(mode[2]), ZERO),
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


def _field_add(
    left: ExactGaussianFourierField,
    right: ExactGaussianFourierField,
) -> ExactGaussianFourierField:
    result = dict(left)
    for mode, value in right.items():
        _add_field_mode(result, mode, value)
    return result


def _field_scale(
    field: ExactGaussianFourierField, scalar: ExactRational
) -> ExactGaussianFourierField:
    return {
        mode: scaled
        for mode, value in field.items()
        if (scaled := _vector_scale(value, scalar)) != ZERO_VECTOR
    }


def _field_curl(field: ExactGaussianFourierField) -> ExactGaussianFourierField:
    result: ExactGaussianFourierField = {}
    for mode, value in field.items():
        curled = _vector_gaussian_scale(_vector_cross(_mode_vector(mode), value), (ZERO, ONE))
        if curled != ZERO_VECTOR:
            result[mode] = curled
    return result


def _cross_convolution(
    left: ExactGaussianFourierField,
    right: ExactGaussianFourierField,
) -> ExactGaussianFourierField:
    result: ExactGaussianFourierField = {}
    for left_mode, left_value in left.items():
        for right_mode, right_value in right.items():
            _add_field_mode(
                result,
                _add_modes(left_mode, right_mode),
                _vector_cross(left_value, right_value),
            )
    return result


def _project_mode(
    mode: FourierMode, value: ExactGaussianFourierVector
) -> ExactGaussianFourierVector:
    if mode == (0, 0, 0):
        return ZERO_VECTOR
    wave = _mode_vector(mode)
    wave_square = Fraction(sum(component**2 for component in mode))
    longitudinal = _vector_dot(wave, value)
    return (
        _gaussian_add(value[0], _gaussian_scale(longitudinal, Fraction(-mode[0], wave_square))),
        _gaussian_add(value[1], _gaussian_scale(longitudinal, Fraction(-mode[1], wave_square))),
        _gaussian_add(value[2], _gaussian_scale(longitudinal, Fraction(-mode[2], wave_square))),
    )


def _project_field(field: ExactGaussianFourierField) -> ExactGaussianFourierField:
    return {
        mode: projected
        for mode, value in field.items()
        if (projected := _project_mode(mode, value)) != ZERO_VECTOR
    }


def _nonlinear(field: ExactGaussianFourierField) -> ExactGaussianFourierField:
    return _project_field(_cross_convolution(field, _field_curl(field)))


def _linearized_nonlinear(
    field: ExactGaussianFourierField,
    direction: ExactGaussianFourierField,
) -> ExactGaussianFourierField:
    return _project_field(
        _field_add(
            _cross_convolution(direction, _field_curl(field)),
            _cross_convolution(field, _field_curl(direction)),
        )
    )


def _lambda_field(field: ExactGaussianFourierField) -> ExactGaussianFourierField:
    return {
        mode: _vector_scale(value, Fraction(sum(component**2 for component in mode)))
        for mode, value in field.items()
    }


def _field_inner(
    left: ExactGaussianFourierField,
    right: ExactGaussianFourierField,
) -> tuple[Fraction, Fraction]:
    result = ZERO_GAUSSIAN
    for mode, left_value in left.items():
        right_value = right.get(mode)
        if right_value is not None:
            result = _gaussian_add(result, _vector_dot(_vector_conjugate(left_value), right_value))
    return result


def _enstrophy_inner(
    left: ExactGaussianFourierField,
    right: ExactGaussianFourierField,
) -> ExactRational:
    result = _field_inner(_field_curl(left), _field_curl(right))
    if result[1] != 0:
        raise TwoProfileContactDefectError("a Hermitian inner product was not real")
    return result[0]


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


def _base_field() -> ExactGaussianFourierField:
    field: ExactGaussianFourierField = {}
    for mode, raw_vector in BASE_REPRESENTATIVES:
        value: ExactGaussianFourierVector = (
            (Fraction(raw_vector[0][0]), Fraction(raw_vector[0][1])),
            (Fraction(raw_vector[1][0]), Fraction(raw_vector[1][1])),
            (Fraction(raw_vector[2][0]), Fraction(raw_vector[2][1])),
        )
        field[mode] = value
        field[_negative_mode(mode)] = _vector_conjugate(value)
    return field


def _phase(mode: FourierMode) -> tuple[Fraction, Fraction]:
    exponent = -DILATION * sum(
        component * shift for component, shift in zip(mode, TRANSLATION, strict=True)
    )
    return ((ONE, ZERO), (ZERO, ONE), (-ONE, ZERO), (ZERO, -ONE))[exponent % 4]


def _mixture_field(base: ExactGaussianFourierField) -> ExactGaussianFourierField:
    dilated: ExactGaussianFourierField = {}
    for mode, value in base.items():
        dilated_mode: FourierMode = (
            DILATION * mode[0],
            DILATION * mode[1],
            DILATION * mode[2],
        )
        dilated[dilated_mode] = _vector_gaussian_scale(
            _vector_scale(value, Fraction(1, DILATION)), _phase(mode)
        )
    return _field_add(_field_scale(base, FIRST_WEIGHT), _field_scale(dilated, SECOND_WEIGHT))


def _is_mean_zero(field: ExactGaussianFourierField) -> bool:
    return (0, 0, 0) not in field


def _is_hermitian(field: ExactGaussianFourierField) -> bool:
    return all(
        field.get(_negative_mode(mode)) == _vector_conjugate(value) for mode, value in field.items()
    )


def _is_transverse(field: ExactGaussianFourierField) -> bool:
    return all(
        _vector_dot(_mode_vector(mode), value) == ZERO_GAUSSIAN for mode, value in field.items()
    )


def _verified(value: bool, message: VerificationMessage) -> Literal[True]:
    if not value:
        raise TwoProfileContactDefectError(message)
    return True


def _invariants(
    field: ExactGaussianFourierField,
) -> tuple[ExactGaussianFourierField, Invariants]:
    nonlinear = _nonlinear(field)
    viscous = _lambda_field(field)
    lambda_nonlinear = _lambda_field(nonlinear)
    lambda_squared = _lambda_field(viscous)
    nonlinear_on_nonlinear = _linearized_nonlinear(field, nonlinear)
    nonlinear_on_viscous = _linearized_nonlinear(field, viscous)
    q4 = _enstrophy_inner(nonlinear, nonlinear) + _enstrophy_inner(field, nonlinear_on_nonlinear)
    q3 = -2 * _enstrophy_inner(nonlinear, viscous) - _enstrophy_inner(
        field, _field_add(nonlinear_on_viscous, lambda_nonlinear)
    )
    q2 = _enstrophy_inner(viscous, viscous) + _enstrophy_inner(field, lambda_squared)
    return nonlinear, (
        _enstrophy_inner(field, field) / 2,
        _enstrophy_inner(field, nonlinear),
        _enstrophy_inner(field, viscous),
        q4,
        q3,
        q2,
    )


def _build_profile(
    name: Literal["positive_f_base", "translated_dilated_mixture"],
    field: ExactGaussianFourierField,
) -> ProfileLedger:
    nonlinear, values = _invariants(field)
    field_digest = _field_digest(field)
    nonlinear_digest = _field_digest(nonlinear)
    mean_zero = _verified(_is_mean_zero(field), "the exact profile contains a mean mode")
    hermitian = _verified(_is_hermitian(field), "the exact profile is not Hermitian")
    transverse = _verified(_is_transverse(field), "the exact profile is not transverse")
    draft = ProfileLedger.model_construct(
        name=name,
        support_count=len(field),
        nonlinear_support_count=len(nonlinear),
        field_digest=field_digest,
        nonlinear_digest=nonlinear_digest,
        e=values[0],
        s=values[1],
        d=values[2],
        q4=values[3],
        q3=values[4],
        q2=values[5],
        mean_zero=mean_zero,
        hermitian=hermitian,
        transverse=transverse,
        ledger_digest="0" * 64,
    )
    return ProfileLedger(
        name=name,
        support_count=len(field),
        nonlinear_support_count=len(nonlinear),
        field_digest=field_digest,
        nonlinear_digest=nonlinear_digest,
        e=values[0],
        s=values[1],
        d=values[2],
        q4=values[3],
        q3=values[4],
        q2=values[5],
        mean_zero=mean_zero,
        hermitian=hermitian,
        transverse=transverse,
        ledger_digest=_digest(_profile_payload(draft)),
    )


def _lower_dyadic(value: ExactRational) -> ExactRational:
    scale = 1 << DYADIC_BITS
    return Fraction((value.numerator * scale) // value.denominator, scale)


def _upper_dyadic(value: ExactRational) -> ExactRational:
    scale = 1 << DYADIC_BITS
    return Fraction(-((-value.numerator * scale) // value.denominator), scale)


def _round_interval(value: RationalIntervalBounds) -> RationalIntervalBounds:
    return _lower_dyadic(value[0]), _upper_dyadic(value[1])


def _atan_reciprocal(
    denominator: PositiveInteger, terms: PositiveInteger
) -> RationalIntervalBounds:
    x = Fraction(1, denominator)
    partial = sum(
        (
            Fraction((-1) ** index) * x ** (2 * index + 1) / (2 * index + 1)
            for index in range(terms)
        ),
        start=Fraction(0),
    )
    next_term = Fraction((-1) ** terms) * x ** (2 * terms + 1) / (2 * terms + 1)
    return min(partial, partial + next_term), max(partial, partial + next_term)


def _directed_constants() -> tuple[
    RationalIntervalBounds, RationalIntervalBounds, RationalIntervalBounds
]:
    pi = _round_interval(
        subtract_intervals(
            scale_interval(_atan_reciprocal(5, PI_FIFTH_TERMS), Fraction(16)),
            scale_interval(_atan_reciprocal(239, PI_239TH_TERMS), Fraction(4)),
        )
    )
    two_pi = scale_interval(pi, Fraction(2))
    volume = multiply_intervals(multiply_intervals(two_pi, two_pi), two_pi)
    rho = _round_interval(sqrt_interval(divide_intervals(point_interval(ONE), volume)))
    pi_square = multiply_intervals(pi, pi)
    pi_fourth = multiply_intervals(pi_square, pi_square)
    gamma = _round_interval(
        divide_intervals(point_interval(Fraction(27)), scale_interval(pi_fourth, Fraction(8)))
    )
    return pi, rho, gamma


def _build_transcendentals() -> TranscendentalLedger:
    pi, rho, gamma = _directed_constants()
    draft = TranscendentalLedger.model_construct(
        dyadic_bits=192,
        pi_formula="pi=16*atan(1/5)-4*atan(1/239)",
        pi_terms=(120, 40),
        log_formula="log(x)=k*log(2)+2*atanh((y-1)/(y+1))",
        log_terms=96,
        root_steps=128,
        pi=pi,
        rho=rho,
        gamma=gamma,
        ledger_digest="0" * 64,
    )
    return TranscendentalLedger(
        dyadic_bits=192,
        pi_formula="pi=16*atan(1/5)-4*atan(1/239)",
        pi_terms=(120, 40),
        log_formula="log(x)=k*log(2)+2*atanh((y-1)/(y+1))",
        log_terms=96,
        root_steps=128,
        pi=pi,
        rho=rho,
        gamma=gamma,
        ledger_digest=_digest(_transcendental_payload(draft)),
    )


def _log_unit(value: ExactRational) -> RationalIntervalBounds:
    if not 1 <= value <= 2:
        raise TwoProfileContactDefectError("reduced log argument lies outside [1,2]")
    z = (value - 1) / (value + 1)
    partial = 2 * sum(
        (z ** (2 * index + 1) / (2 * index + 1) for index in range(LOG_TERMS)),
        start=Fraction(0),
    )
    tail = 2 * z ** (2 * LOG_TERMS + 1) / ((2 * LOG_TERMS + 1) * (1 - z**2))
    return partial, partial + tail


def _log_point(value: ExactRational) -> RationalIntervalBounds:
    if value <= 0:
        raise TwoProfileContactDefectError("log argument must be positive")
    exponent = 0
    reduced = value
    while reduced >= 2:
        reduced /= 2
        exponent += 1
    while reduced < 1:
        reduced *= 2
        exponent -= 1
    log_two = _log_unit(Fraction(2))
    log_reduced = _log_unit(reduced)
    if exponent >= 0:
        result = add_intervals(scale_interval(log_two, Fraction(exponent)), log_reduced)
    else:
        result = subtract_intervals(log_reduced, scale_interval(log_two, Fraction(-exponent)))
    return _round_interval(result)


def _log_interval(value: RationalIntervalBounds) -> RationalIntervalBounds:
    return _log_point(value[0])[0], _log_point(value[1])[1]


def _contact_function(value: ExactRational) -> RationalIntervalBounds:
    denominator = add_intervals(point_interval(ONE), _log_point(value))
    return _round_interval(divide_intervals(point_interval(value), denominator))


def _root_interval(k: RationalIntervalBounds) -> RationalIntervalBounds:
    lower = Fraction(1)
    upper = Fraction(2)
    while _contact_function(upper)[0] <= k[1]:
        upper *= 2
    for _ in range(ROOT_STEPS):
        midpoint = (lower + upper) / 2
        value = _contact_function(midpoint)
        if value[1] < k[0]:
            lower = midpoint
        elif value[0] > k[1]:
            upper = midpoint
        else:
            break
    return lower, upper


def _material_values(
    profile: ProfileLedger,
    amplitude: PositiveInteger,
    rho: RationalIntervalBounds,
) -> tuple[
    RationalIntervalBounds,
    ExactRational,
    RationalIntervalBounds,
    RationalIntervalBounds,
    RationalIntervalBounds,
    RationalIntervalBounds,
]:
    c = Fraction(amplitude)
    margin = _round_interval(
        subtract_intervals(scale_interval(rho, profile.s * c), point_interval(profile.d))
    )
    energy = profile.e * c**2
    production = _round_interval(scale_interval(margin, c**2))
    second = _round_interval(
        add_intervals(
            add_intervals(
                scale_interval(square_interval(rho), profile.q4 * c**4),
                scale_interval(rho, profile.q3 * c**3),
            ),
            point_interval(profile.q2 * c**2),
        )
    )
    curvature = _round_interval(
        subtract_intervals(
            scale_interval(second, energy),
            scale_interval(square_interval(production), Fraction(2)),
        )
    )
    coarse_margin = _round_interval(subtract_intervals(curvature, square_interval(production)))
    return margin, energy, production, second, curvature, coarse_margin


def _to_sparse(field: ExactGaussianFourierField) -> ExactSparseFourierField:
    return {
        mode: (
            ((value[0][0], value[0][0]), (value[0][1], value[0][1])),
            ((value[1][0], value[1][0]), (value[1][1], value[1][1])),
            ((value[2][0], value[2][0]), (value[2][1], value[2][1])),
        )
        for mode, value in field.items()
    }


def _contains(outer: RationalIntervalBounds, inner: RationalIntervalBounds) -> bool:
    return outer[0] <= inner[0] <= inner[1] <= outer[1]


def _direct_replay(
    field: ExactGaussianFourierField,
    amplitude: PositiveInteger,
    constants: TranscendentalLedger,
) -> tuple[
    tuple[NonnegativeCount, NonnegativeCount, NonnegativeCount],
    tuple[NonnegativeCount, NonnegativeCount],
    RationalIntervalBounds,
]:
    direct = evaluate_sparse_diagnostics(
        _to_sparse(_field_scale(field, Fraction(amplitude))),
        constants.rho,
        scale_interval(constants.pi, Fraction(2)),
        Fraction(1),
    )
    return (
        (
            len(direct.initial_support),
            len(direct.residual_support),
            len(direct.linearized_support),
        ),
        (direct.residual_ordered_pair_count, direct.linearized_ordered_pair_count),
        direct.second_enstrophy_derivative,
    )


def _build_row(
    name: RowName,
    field: ExactGaussianFourierField,
    profile: ProfileLedger,
    constants: TranscendentalLedger,
) -> ContactRow:
    amplitude = PRIMARY_AMPLITUDE if name == "primary_two_profile" else CONTROL_AMPLITUDE
    margin, energy, production, second, curvature, coarse_margin = _material_values(
        profile, amplitude, constants.rho
    )
    k = _round_interval(
        divide_intervals(
            scale_interval(
                constants.gamma,
                profile.e**3 * Fraction(amplitude) ** 4,
            ),
            margin,
        )
    )
    root = _root_interval(k)
    log_root = _log_interval(root)
    lower_residual = _round_interval(subtract_intervals(_contact_function(root[0]), k))
    upper_residual = _round_interval(subtract_intervals(_contact_function(root[1]), k))
    e0 = _round_interval(divide_intervals(point_interval(energy), root))
    defect = _round_interval(
        subtract_intervals(
            square_interval(production),
            multiply_intervals(add_intervals(point_interval(ONE), log_root), curvature),
        )
    )
    if name == "primary_two_profile":
        support_counts, pair_counts, direct_second = _direct_replay(field, amplitude, constants)
        direct_replay = True
        direct_contains = _contains(direct_second, second)
    else:
        support_counts = (0, 0, 0)
        pair_counts = (0, 0)
        direct_second = point_interval(ZERO)
        direct_replay = False
        direct_contains = False
    draft = ContactRow.model_construct(
        name=name,
        amplitude=amplitude,
        profile=profile,
        production_margin=margin,
        enstrophy=energy,
        enstrophy_production=production,
        second_derivative_polynomial=second,
        material_curvature=curvature,
        curvature_minus_production_square=coarse_margin,
        direct_material_replay=direct_replay,
        direct_support_counts=support_counts,
        direct_pair_counts=pair_counts,
        direct_second_derivative=direct_second,
        direct_contains_polynomial=direct_contains,
        k=k,
        root=root,
        log_root=log_root,
        lower_root_residual=lower_residual,
        upper_root_residual=upper_residual,
        e0=e0,
        division_free_defect=defect,
        material_formula=("E''=rho^2*q4*c^4+rho*q3*c^3+q2*c^2=||curl F||^2+<curl u,curl DF(u)[F]>"),
        contact_formula="r/(1+log(r))=K=gamma*E^3/E'=gamma*e^3*c^4/P",
        coarse_sign_lemma="r>1 and Q>(E')^2 imply (E')^2-(1+log(r))*Q<0",
        ledger_digest="0" * 64,
    )
    candidate = draft.model_copy(update={"ledger_digest": _digest(_row_payload(draft))})
    return ContactRow.model_validate(candidate, strict=True)


def _own_source_path() -> str:
    return "src/ns_persistence/experiments/two_profile_contact_defect_gate.py"


def _repository_root() -> Path:
    return Path(__file__).resolve().parents[3]


def _validate_source_locks(repository_root: Path) -> None:
    for relative_path, expected in SOURCE_LOCKS:
        observed = hashlib.sha256((repository_root / relative_path).read_bytes()).hexdigest()
        if observed != expected:
            raise TwoProfileContactDefectError(
                f"source lock drifted for {relative_path}: expected {expected}, got {observed}"
            )


def _build_ledger() -> B159Ledger:
    _validate_source_locks(_repository_root())
    base_field = _base_field()
    mixture_field = _mixture_field(base_field)
    base = _build_profile("positive_f_base", base_field)
    mixture = _build_profile("translated_dilated_mixture", mixture_field)
    constants = _build_transcendentals()
    return B159Ledger(
        source=SourceLedger(
            source_locks=SOURCE_LOCKS,
            source_lock_digest=_digest(SOURCE_LOCKS),
            imported_dependency_paths=tuple(
                sorted(EXPECTED_LOCAL_IMPORT_SOURCE_PATHS - {_own_source_path()})
            ),
        ),
        dilation=2,
        translation=TRANSLATION,
        weights=(FIRST_WEIGHT, SECOND_WEIGHT),
        dilation_formula="(U_n W)_(n*k)=n^-1*W_k",
        translation_formula=("(tau_m U_n W)_(n*k)=i^(-n*k_dot_m)*(U_n W)_(n*k)"),
        phase_conjugacy="phase(-k)=conjugate(phase(k))",
        base=base,
        mixture=mixture,
        transcendentals=constants,
        primary=_build_row("primary_two_profile", mixture_field, mixture, constants),
        base_control=_build_row("base_control", base_field, base, constants),
        general_contact_lemma=(
            "E'>0,K=gamma*E^3/E'>1 gives unique r>1 and E0=E/r; Q>(E')^2 gives G<0"
        ),
        truth=TruthLedger(
            exact_base_control_counterexample=True,
            exact_two_profile_counterexample=True,
            mixing_necessary_for_all_state_counterexample=False,
            all_state_favorable_defect_inequality_falsified=True,
            reachability_proved=False,
            reachable_first_contact_theorem_falsified=False,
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


def build_b159_two_profile_contact_defect_certificate() -> B159TwoProfileContactDefectCertificate:
    ledger = _build_ledger()
    return B159TwoProfileContactDefectCertificate(
        schema_version=SCHEMA_VERSION,
        outcome=OUTCOME,
        ledger=ledger,
        mathematical_digest=hashlib.sha256(ledger.model_dump_json().encode()).hexdigest(),
    )
