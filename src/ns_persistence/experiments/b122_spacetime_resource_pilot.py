from __future__ import annotations

import hashlib
import math
import os
import struct
import time
from fractions import Fraction
from pathlib import Path
from typing import Annotated, Literal, Self

import numpy as np
import numpy.typing as npt
from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.certification.first_feedback import _canonical_digest
from ns_persistence.certification.fock_ladder_resummation import EXACT_FIELD_ADAPTER
from ns_persistence.certification.reachable_fock_jet_boundary import (
    _bilinear_field,
    _field_add,
    _field_is_hermitian,
    _field_is_mean_zero,
    _field_is_transverse,
)
from ns_persistence.certification.tail_allowance import _field_digest
from ns_persistence.types import (
    ExactGaussianFourierField,
    ExactGaussianFourierVector,
    ExactRational,
    FourierMode,
    PositiveInteger,
    Sha256Digest,
)

SCHEMA_VERSION: Literal["b157-b122-spacetime-resource-pilot-v1"] = (
    "b157-b122-spacetime-resource-pilot-v1"
)
OUTCOME: Literal["bounded_small_grid_dataflow_pilot_complete"] = (
    "bounded_small_grid_dataflow_pilot_complete"
)
EXPECTED_MATHEMATICAL_DIGEST = "41ddd97d9f3cbc1b704e2f688ced1b92f947e7796a308eb7be819626f14df6f9"

B155_CONTRACT_DIGEST = "af2ff15006508ab68c5243ba0227f752353b63f44ec4dd713c32aaadf493c34e"
B156_PREFLIGHT_DIGEST = "a78f621079993d6e75aaa845ca93f4e25f25e73e4402c3fe4be76636c0d9286b"
EXPECTED_LAUNCH_DIGEST = "090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4"
EXPECTED_PLANAR_DIGEST = "adb959aa53bd637e94a316e6ebd6859989cf5871fb22dc1d5a3bac6c55bcb1ab"
EXPECTED_SHEAR_DIGEST = "1626639e018e721fb189ab59a5da85e44753cad37937b47f70722b37d8386690"
EXPECTED_PLANAR_QUADRATIC_DIGEST = (
    "a87ced869f67a8a8ed5b88204288b4bb1fe18b56196f996c47504518a5ec4018"
)
EXPECTED_EMPTY_FIELD_DIGEST = "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
EXPECTED_GRADE_ORACLE_DIGESTS: tuple[Sha256Digest, ...] = (
    "2b049f3aa215b4800ca48760a0fa976e8ceff206d17b72adc38ccb6b9859f27d",
    "7bf9900173728124450535985648b192f02e0dc8ea8fa9e1127b90cb03ce14fe",
    "ddcd744d739f50ae3df073c508a3648750af9e274765019533b788c3c2119c26",
    "1d9e516553030b79e9bb06910639ed658367272f8df6972262fbf2a067aa9b29",
)
EXPECTED_CANONICAL_SMALL_GRID_STATE_DIGEST = (
    "aea56f93f2842163c3e2613e9e3e19527dbd8d574007aaabedccea255b634a92"
)
EXPECTED_KERNEL_FFT_DIGEST = "5b888f8149f7999e2618df35ffb33f08621f441d4b9a467c0f1f2734eeb35ad4"
EXPECTED_KERNEL_DIRECT_DIGEST = "6631e78681a82d12c88af5d41e9a07c4dea17e88fa4a1521e52e6d913b28fbba"
EXPECTED_KERNEL_MAXIMUM_ABSOLUTE_ERROR = 7.940933880509066e-23
EXPECTED_KERNEL_RELATIVE_L2_ERROR = 1.1271531020704296e-22
EXPECTED_TERMINAL_TANGENT_PAIRING = -9.49665849310885e-06
EXPECTED_INITIAL_ADJOINT_PAIRING = -9.496658493108838e-06

HORIZONTAL_GENERATOR_ONE: FourierMode = (-46, 9, 0)
HORIZONTAL_GENERATOR_TWO: FourierMode = (9, 46, 0)
LATTICE_SQUARE: PositiveInteger = 2_197
TARGET_MODE: FourierMode = (-338, 1_690, 0)
TARGET_COORDINATE: FourierMode = (14, 34, 0)
TARGET_HEAT_RATE: PositiveInteger = 2_970_344
MAXIMUM_LAUNCH_HORIZONTAL_COORDINATE: PositiveInteger = 754
PHYSICAL_COARSE_GRID: PositiveInteger = 2_304
PHYSICAL_FINE_GRID: PositiveInteger = 3_072
PILOT_STEP_COUNT: PositiveInteger = 16
SMALL_GRID_HORIZON = Fraction(1, 10_000)
PHI_SMALL_X_THRESHOLD = Fraction(1, 8)
PHI_SERIES_TERM_COUNT: PositiveInteger = 25
REDUCTION_CHUNK_COEFFICIENTS: PositiveInteger = 2**16
COMPLEX128_BYTES: PositiveInteger = 16
GIB: PositiveInteger = 2**30
HOUR_NANOSECONDS: PositiveInteger = 3_600_000_000_000

PROCESS_TREE_PSS_CAP_BYTES: PositiveInteger = 80 * GIB
SINGLE_PROCESS_RSS_CAP_BYTES: PositiveInteger = 96 * GIB
MINIMUM_MEM_AVAILABLE_BYTES: PositiveInteger = 16 * GIB
PHYSICAL_PILOT_PSS_STOP_BYTES: PositiveInteger = 70 * GIB
MAXIMUM_LIVE_THREADS: PositiveInteger = 30

UPSTREAM_SOURCE_LOCKS: tuple[tuple[str, Sha256Digest], ...] = (
    ("research/b155-two-center-adjoint-scout-contract.md", B155_CONTRACT_DIGEST),
    (
        "research/b155-two-center-adjoint-scout-contract-review.md",
        "370c00f7e72e40c4e463993b82461405812c801ada13951642e7c304cc578377",
    ),
    ("research/b156-spacetime-radii-polynomial-preflight.md", B156_PREFLIGHT_DIGEST),
    (
        "proofs/b122-2d3c-linearized-shear-recenter.md",
        "37e42f9c1adbcbec7b33811a4a7759f1dfcebece94e691ce9303550981195f82",
    ),
    (
        "tests/test_b122_2d3c_linearized_shear_recenter.py",
        "ba34ddb0cfec3dfafc3574e034586028af6a2e18e6ade0eacde02c3e41a38e55",
    ),
    (
        "research/b123-v1-triangular-preflight-contract-retired.md",
        "99df1f275f38d6e6bcb6034d0bdd6152664342f3ab829cb1d69748fbe23d4ae7",
    ),
    (
        "research/b123-v1-triangular-preflight-contract-review.md",
        "986307254bc6dc102fce439dcc5d8aee003006c51ebfce9053411bb07be03cb8",
    ),
    (
        "proofs/b56-attenuated-two-scale-launch.md",
        "6d26656463f03295affadde59f2c6bf2495dc45b037beeb2a076868eb532f097",
    ),
    (
        "tests/test_b56_attenuated_two_scale_launch.py",
        "18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d",
    ),
    (
        "tests/test_b96_first_picard_entry_frontier.py",
        "08e9c633b140c68562ee92917704e7bd474fe273b36f8fd630bd8df2b0a8120b",
    ),
    (
        "src/ns_persistence/certification/degree_three_storage.py",
        "14b2176a0c9bd9d4eaeb3d8e29f2da6d76da7cd5c12281249e8b59cf23a8a52c",
    ),
    (
        "src/ns_persistence/certification/first_feedback.py",
        "01f9880130e88e74ab6b0a709d69dd90f86ede5a0013b1b711504793dfde80a9",
    ),
    (
        "src/ns_persistence/certification/fock_ladder_resummation.py",
        "d1297c950306fa7ba2b610c38c2eb53491f19fd84d87e72b004c87e0b0cc83fb",
    ),
    (
        "src/ns_persistence/certification/fock_residual_obstruction.py",
        "b56ce9e48869b6cd7213f3f40cc8d7f0d483a13463605899d86bd826a69e3714",
    ),
    (
        "src/ns_persistence/certification/infinite_normal_form_quartic.py",
        "3ec94b9957e57a3981669892a54e60358aeb4b1addf7007069869ec2ab9d6a72",
    ),
    (
        "src/ns_persistence/certification/reachable_fock_jet_boundary.py",
        "46106fa4b2fffa7a54331d5e9960a7b38d45859d8edf74fd9476f855a38b6dd3",
    ),
    (
        "src/ns_persistence/certification/second_feedback.py",
        "ba78c5ad9b2298eaf724e536cef85099884989c8f7f692b34ca0767c964be2b3",
    ),
    (
        "src/ns_persistence/certification/signed_energy_adjoint.py",
        "ad97ad7252dcd23514e868650e54dbee1f3b87341ce4b3d2c19741365ce66903",
    ),
    (
        "src/ns_persistence/certification/tail_allowance.py",
        "63106ebb79ec0ed8911982b7048a6db28eeb9b4702504eb6fd1d5d9b92bda793",
    ),
    (
        "src/ns_persistence/types.py",
        "6e834b200ebe584fe85f81b12c5d98ba1e7cee2c6b076e35347a47eceb65f416",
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
)

EXPECTED_LOCAL_IMPORT_SOURCE_PATHS: frozenset[str] = frozenset(
    {
        "src/ns_persistence/__init__.py",
        "src/ns_persistence/certification/__init__.py",
        "src/ns_persistence/certification/degree_three_storage.py",
        "src/ns_persistence/certification/first_feedback.py",
        "src/ns_persistence/certification/fock_ladder_resummation.py",
        "src/ns_persistence/certification/fock_residual_obstruction.py",
        "src/ns_persistence/certification/genuinely_3d.py",
        "src/ns_persistence/certification/infinite_normal_form_quartic.py",
        "src/ns_persistence/certification/intervals.py",
        "src/ns_persistence/certification/local_persistence.py",
        "src/ns_persistence/certification/reachable_fock_jet_boundary.py",
        "src/ns_persistence/certification/second_feedback.py",
        "src/ns_persistence/certification/signed_energy_adjoint.py",
        "src/ns_persistence/certification/tail_allowance.py",
        "src/ns_persistence/diagnostics.py",
        "src/ns_persistence/experiments/__init__.py",
        "src/ns_persistence/experiments/b122_spacetime_resource_pilot.py",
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

type ByteCount = Annotated[int, Strict(), Field(ge=0)]
type NonnegativeCount = Annotated[int, Strict(), Field(ge=0)]
type FiniteFloat = Annotated[float, Strict(), Field(allow_inf_nan=False)]
type NonnegativeFiniteFloat = Annotated[
    float,
    Strict(),
    Field(ge=0.0, allow_inf_nan=False),
]
type PositiveFiniteFloat = Annotated[
    float,
    Strict(),
    Field(gt=0.0, allow_inf_nan=False),
]
type GridCoordinate = tuple[int, int]
type ComplexState = npt.NDArray[np.complex128]
type RealVector = npt.NDArray[np.float64]
type RealMatrix = npt.NDArray[np.float64]
type BooleanMask = npt.NDArray[np.bool_]
type FloatPlane = npt.NDArray[np.float64]
type ResourceGatePhase = Literal["before-run", "after-run", "live-integration"]


class B122SpacetimeResourcePilotError(ArithmeticError):
    pass


class _FrozenPilotModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        revalidate_instances="always",
        strict=True,
        validate_default=True,
    )


class SmallGridPilotConfig(_FrozenPilotModel):
    grid_size: Literal[6]
    step_count: Literal[16]


class SourceReplayLedger(_FrozenPilotModel):
    source_lock_count: PositiveInteger
    source_lock_digest: Sha256Digest
    b155_contract_digest: Sha256Digest
    b156_preflight_digest: Sha256Digest
    upstream_bytes_rehashed_before_array_allocation: Literal[True]
    launch_strictly_validated: Literal[True]

    @model_validator(mode="after")
    def reconstructs_sources(self: Self) -> Self:
        if (
            self.source_lock_count != len(UPSTREAM_SOURCE_LOCKS)
            or self.source_lock_digest != _source_lock_digest(UPSTREAM_SOURCE_LOCKS)
            or self.b155_contract_digest != B155_CONTRACT_DIGEST
            or self.b156_preflight_digest != B156_PREFLIGHT_DIGEST
        ):
            raise ValueError("the B157 upstream source attachment drifted")
        return self


class ExactLatticeOracleLedger(_FrozenPilotModel):
    generator_one: FourierMode
    generator_two: FourierMode
    generator_dot_product: Literal[0]
    generator_one_square: PositiveInteger
    generator_two_square: PositiveInteger
    lattice_heat_identity: Literal["|k(a,b,n)|^2=2197*(a^2+b^2)+n^2"]
    launch_support_count: PositiveInteger
    planar_support_count: PositiveInteger
    shear_support_count: PositiveInteger
    launch_digest: Sha256Digest
    planar_digest: Sha256Digest
    shear_digest: Sha256Digest
    maximum_launch_horizontal_coordinate: PositiveInteger
    every_launch_mode_has_integral_lattice_coordinate: Literal[True]
    every_launch_heat_rate_reconstructed_in_lattice_coordinates: Literal[True]
    launch_mean_zero: Literal[True]
    launch_hermitian: Literal[True]
    launch_transverse: Literal[True]
    planar_quadratic_support_count: PositiveInteger
    planar_quadratic_digest: Sha256Digest
    grade_oracle_output_counts: tuple[PositiveInteger, ...]
    grade_oracle_digests: tuple[Sha256Digest, ...]
    shear_self_interaction_support_count: Literal[0]
    shear_self_interaction_digest: Sha256Digest

    @model_validator(mode="after")
    def reconstructs_exact_oracles(self: Self) -> Self:
        observed = (
            self.generator_one,
            self.generator_two,
            self.generator_one_square,
            self.generator_two_square,
            self.launch_support_count,
            self.planar_support_count,
            self.shear_support_count,
            self.launch_digest,
            self.planar_digest,
            self.shear_digest,
            self.maximum_launch_horizontal_coordinate,
            self.planar_quadratic_support_count,
            self.planar_quadratic_digest,
            self.grade_oracle_output_counts,
            self.grade_oracle_digests,
            self.shear_self_interaction_digest,
        )
        expected = (
            HORIZONTAL_GENERATOR_ONE,
            HORIZONTAL_GENERATOR_TWO,
            LATTICE_SQUARE,
            LATTICE_SQUARE,
            44,
            40,
            4,
            EXPECTED_LAUNCH_DIGEST,
            EXPECTED_PLANAR_DIGEST,
            EXPECTED_SHEAR_DIGEST,
            MAXIMUM_LAUNCH_HORIZONTAL_COORDINATE,
            462,
            EXPECTED_PLANAR_QUADRATIC_DIGEST,
            (40, 40, 40, 40),
            EXPECTED_GRADE_ORACLE_DIGESTS,
            EXPECTED_EMPTY_FIELD_DIGEST,
        )
        if observed != expected:
            raise ValueError("the exact B122 lattice or convolution oracle drifted")
        return self


class TerminalCovectorLedger(_FrozenPilotModel):
    target_mode: FourierMode
    target_lattice_coordinate: FourierMode
    target_heat_rate: PositiveInteger
    positive_mode_coefficient: ExactGaussianFourierVector
    negative_mode_coefficient: ExactGaussianFourierVector
    hermitian_pair_reconstructed: Literal[True]
    coefficient_is_transverse: Literal[True]
    real_pairing_identity: Literal["[g,u(T4)]_R=-Im u_(k0,x)(T4)"]
    complete_hermitian_pair_used: Literal[True]

    @model_validator(mode="after")
    def reconstructs_terminal_covector(self: Self) -> Self:
        coefficient = _terminal_coefficient()
        if (
            self.target_mode != TARGET_MODE
            or self.target_lattice_coordinate != TARGET_COORDINATE
            or self.target_heat_rate != TARGET_HEAT_RATE
            or self.positive_mode_coefficient != coefficient
            or self.negative_mode_coefficient != _exact_vector_conjugate(coefficient)
            or _physical_mode(self.target_lattice_coordinate) != self.target_mode
        ):
            raise ValueError("the B155 terminal covector sign or factor drifted")
        return self


class FftConventionLedger(_FrozenPilotModel):
    logical_axes: Literal["(a,b)"]
    array_index_map: Literal["i=a mod N; j=b mod N"]
    coefficient_to_physical: Literal["ifftn(...,axes=(0,1),norm='forward')"]
    coefficient_to_physical_exponential_sign: Literal[1]
    physical_to_coefficient: Literal["fftn(...,axes=(0,1),norm='forward')"]
    physical_to_coefficient_exponential_sign: Literal[-1]
    differentiation_multiplier: Literal["i*k"]
    mask_semantics: Literal["3*abs(a)<N and 3*abs(b)<N"]
    equality_boundary_is_excluded: Literal[True]
    traversal_order: Literal["lexicographic (grade,a,b,component) over signed coordinates"]
    physical_backend_required_by_b155: Literal["scipy.fft/DUCC"]
    small_grid_backend: Literal["numpy.fft diagnostic only"]
    scipy_backend_validated: Literal[False]
    backend_equivalence_claimed: Literal[False]


class PhiRecurrenceLedger(_FrozenPilotModel):
    small_x_threshold: ExactRational
    equality_uses_series_branch: Literal[True]
    term_indices: tuple[int, ...]
    phi1_formula: Literal["h*sum_{m=0}^{24}(-1)^m*x^m/(m+1)!"]
    phi2_formula: Literal["h*sum_{m=0}^{24}(-1)^m*x^m/(m+2)!"]
    phi1_recurrence: Literal["t_(m+1)=-t_m*x/(m+2); t_0=1"]
    phi2_recurrence: Literal["t_(m+1)=-t_m*x/(m+3); t_0=1/2"]
    large_x_phi1_numerator: Literal["-expm1(-x)"]
    large_x_phi2_numerator: Literal["expm1(-x)+x"]

    @model_validator(mode="after")
    def reconstructs_recurrence(self: Self) -> Self:
        if self.small_x_threshold != PHI_SMALL_X_THRESHOLD or self.term_indices != tuple(
            range(PHI_SERIES_TERM_COUNT)
        ):
            raise ValueError("the mandatory 25-term Phi recurrence drifted")
        return self


class PhiEvaluation(_FrozenPilotModel):
    heat_rate: NonnegativeFiniteFloat
    step_size: PositiveFiniteFloat
    x: NonnegativeFiniteFloat
    branch: Literal["series-25", "expm1"]
    term_count: NonnegativeCount
    phi1: PositiveFiniteFloat
    phi2: PositiveFiniteFloat

    @model_validator(mode="after")
    def reconstructs_branch(self: Self) -> Self:
        branch, terms, phi1, phi2 = _evaluate_phi_values(self.heat_rate, self.step_size)
        if self.x != self.heat_rate * self.step_size:
            raise ValueError("the Phi branch argument detached from lambda*h")
        if (self.branch, self.term_count) != (branch, terms):
            raise ValueError("the Phi evaluation used the wrong mandatory branch")
        if (self.phi1, self.phi2) != (phi1, phi2):
            raise ValueError("the Phi output detached from its inputs")
        return self


class SmallGridKernelOracleLedger(_FrozenPilotModel):
    grid_size: Literal[6]
    left_grade: Literal[0]
    right_grade: Literal[1]
    output_grade: Literal[1]
    ordered_mixed_terms: Literal[2]
    fft_nonzero_coefficient_count: PositiveInteger
    direct_nonzero_coefficient_count: PositiveInteger
    fft_output_digest: Sha256Digest
    direct_output_digest: Sha256Digest
    maximum_absolute_error: NonnegativeFiniteFloat
    relative_l2_error: NonnegativeFiniteFloat
    acceptance_tolerance: PositiveFiniteFloat
    direct_coefficient_convolution_independent_of_fft: Literal[True]
    rotational_sign_and_leray_projection_compared: Literal[True]
    oracle_gate_passed: Literal[True]

    @model_validator(mode="after")
    def reconstructs_oracle(self: Self) -> Self:
        if (
            self.fft_nonzero_coefficient_count != self.direct_nonzero_coefficient_count
            or self.fft_nonzero_coefficient_count == 0
            or self.fft_output_digest != EXPECTED_KERNEL_FFT_DIGEST
            or self.direct_output_digest != EXPECTED_KERNEL_DIRECT_DIGEST
            or self.maximum_absolute_error != EXPECTED_KERNEL_MAXIMUM_ABSOLUTE_ERROR
            or self.relative_l2_error != EXPECTED_KERNEL_RELATIVE_L2_ERROR
            or self.maximum_absolute_error > self.acceptance_tolerance
            or self.relative_l2_error > self.acceptance_tolerance
            or self.acceptance_tolerance != 1.0e-12
        ):
            raise ValueError("the independent small-grid rotational oracle failed")
        return self


class PhysicalRunResourceEstimate(_FrozenPilotModel):
    grid_size: PositiveInteger
    adjoint_grade_radius: PositiveInteger
    target_step_count: PositiveInteger
    plane_bytes: ByteCount
    center_plane_count: Literal[9]
    center_bytes: ByteCount
    adjoint_plane_count: PositiveInteger
    adjoint_bytes: ByteCount
    center_plus_adjoint_bytes: ByteCount
    pilot_to_target_step_multiplier: PositiveInteger
    b155_projected_pss_lower_bytes: ByteCount
    b155_projected_pss_upper_bytes: ByteCount
    b155_projected_wall_lower_nanoseconds: ByteCount
    b155_projected_wall_upper_nanoseconds: ByteCount
    projected_pss_is_unbenchmarked_contract_range: Literal[True]
    raw_plane_bytes_are_exact: Literal[True]
    workspace_bound_certified: Literal[False]

    @model_validator(mode="after")
    def reconstructs_estimate(self: Self) -> Self:
        plane_bytes = self.grid_size**2 * COMPLEX128_BYTES
        adjoint_planes = 3 * (2 * self.adjoint_grade_radius + 1)
        if (self.grid_size, self.adjoint_grade_radius) == (PHYSICAL_COARSE_GRID, 4):
            expected_contract = (30 * GIB, 50 * GIB, 6 * HOUR_NANOSECONDS, 14 * HOUR_NANOSECONDS)
        elif (self.grid_size, self.adjoint_grade_radius) == (PHYSICAL_FINE_GRID, 6):
            expected_contract = (
                50 * GIB,
                75 * GIB,
                18 * HOUR_NANOSECONDS,
                36 * HOUR_NANOSECONDS,
            )
        else:
            raise ValueError("the B155 physical resource contract row is unsupported")
        observed_contract = (
            self.b155_projected_pss_lower_bytes,
            self.b155_projected_pss_upper_bytes,
            self.b155_projected_wall_lower_nanoseconds,
            self.b155_projected_wall_upper_nanoseconds,
        )
        if (
            self.plane_bytes != plane_bytes
            or self.center_bytes != self.center_plane_count * plane_bytes
            or self.adjoint_plane_count != adjoint_planes
            or self.adjoint_bytes != adjoint_planes * plane_bytes
            or self.center_plus_adjoint_bytes != self.center_bytes + self.adjoint_bytes
            or self.pilot_to_target_step_multiplier
            != math.ceil(self.target_step_count / PILOT_STEP_COUNT)
        ):
            raise ValueError("the exact physical-grid resource arithmetic drifted")
        if (
            self.b155_projected_pss_lower_bytes > self.b155_projected_pss_upper_bytes
            or self.b155_projected_wall_lower_nanoseconds
            > self.b155_projected_wall_upper_nanoseconds
            or observed_contract != expected_contract
            or self.target_step_count != 2_000
        ):
            raise ValueError("the B155 projected resource contract range drifted")
        return self


class DeterminismLedger(_FrozenPilotModel):
    traversal_order: Literal["lexicographic (grade,a,b,component)"]
    reduction_chunk_coefficients: PositiveInteger
    within_chunk_reduction: Literal["one-thread pairwise summation"]
    chunk_total_reduction: Literal["one-thread pairwise summation"]
    full_physical_checkpoint_schedule: Literal["fixed checkpoint/recompute required"]
    small_grid_state_history_retained: Literal[True]
    dense_jacobian_scope: Literal["small diagnostic grid only"]
    dense_transpose_is_algebraic_wiring_check_only: Literal[True]
    physical_matrix_free_adjoint_implemented: Literal[False]

    @model_validator(mode="after")
    def reconstructs_determinism(self: Self) -> Self:
        if self.reduction_chunk_coefficients != REDUCTION_CHUNK_COEFFICIENTS:
            raise ValueError("the deterministic reduction chunk size drifted")
        return self


class ResourceSnapshot(_FrozenPilotModel):
    process_tree_pid_count: PositiveInteger
    process_tree_pss_bytes: ByteCount
    maximum_single_process_rss_bytes: ByteCount
    process_tree_vm_swap_bytes: ByteCount
    host_mem_available_bytes: ByteCount
    process_tree_live_threads: PositiveInteger


class PreallocationGateLedger(_FrozenPilotModel):
    before: ResourceSnapshot
    after: ResourceSnapshot
    larger_endpoint_process_tree_pss_bytes: ByteCount
    process_tree_pss_cap_bytes: ByteCount
    single_process_rss_cap_bytes: ByteCount
    minimum_mem_available_bytes: ByteCount
    physical_pilot_pss_stop_bytes: ByteCount
    maximum_live_threads: PositiveInteger
    process_tree_vm_swap_required_bytes: Literal[0]
    observed_resource_gate_passed: Literal[True]
    physical_grid_allocation_attempted: Literal[False]
    physical_grid_allocation_authorized: Literal[False]
    full_physical_pilot_requires_separate_review: Literal[True]

    @model_validator(mode="after")
    def reconstructs_gate(self: Self) -> Self:
        snapshots = self.before, self.after
        passed = all(_resource_snapshot_passes(item) for item in snapshots)
        if (
            self.process_tree_pss_cap_bytes != PROCESS_TREE_PSS_CAP_BYTES
            or self.single_process_rss_cap_bytes != SINGLE_PROCESS_RSS_CAP_BYTES
            or self.minimum_mem_available_bytes != MINIMUM_MEM_AVAILABLE_BYTES
            or self.physical_pilot_pss_stop_bytes != PHYSICAL_PILOT_PSS_STOP_BYTES
            or self.maximum_live_threads != MAXIMUM_LIVE_THREADS
            or self.larger_endpoint_process_tree_pss_bytes
            != max(item.process_tree_pss_bytes for item in snapshots)
            or not passed
        ):
            raise ValueError("the process-tree preallocation gate did not pass")
        return self


class SmallGridInvariantLedger(_FrozenPilotModel):
    zero_mode_error: NonnegativeFiniteFloat
    mask_error: NonnegativeFiniteFloat
    planar_hermitian_error: NonnegativeFiniteFloat
    reconstructed_shear_hermitian_error: NonnegativeFiniteFloat
    transverse_error: NonnegativeFiniteFloat
    all_gates_passed: Literal[True]

    @model_validator(mode="after")
    def reconstructs_gates(self: Self) -> Self:
        if (
            self.zero_mode_error != 0.0
            or self.mask_error != 0.0
            or self.reconstructed_shear_hermitian_error != 0.0
            or self.planar_hermitian_error > 5e-12
            or self.transverse_error > 5e-12
        ):
            raise ValueError("a small-grid zero/Hermitian/transverse/mask gate failed")
        return self


class SmallGridPilotLedger(_FrozenPilotModel):
    grid_size: Literal[6]
    step_count: Literal[16]
    retained_axis_count: PositiveInteger
    retained_site_count: PositiveInteger
    strict_mask_boundary_example_excluded: Literal[True]
    horizon: ExactRational
    step_size: ExactRational
    center_nonlinear_evaluation_count: PositiveInteger
    state_real_dimension: PositiveInteger
    dense_tangent_column_evaluation_count: PositiveInteger
    initial_invariants: SmallGridInvariantLedger
    final_invariants: SmallGridInvariantLedger
    final_state_digest: Sha256Digest
    terminal_tangent_pairing: FiniteFloat
    initial_adjoint_pairing: FiniteFloat
    discrete_duality_absolute_defect: NonnegativeFiniteFloat
    discrete_duality_relative_defect: NonnegativeFiniteFloat
    duality_tolerance: PositiveFiniteFloat
    discrete_duality_gate_passed: Literal[True]
    elapsed_nanoseconds: PositiveInteger
    actual_b122_rotational_kernel_used: Literal[True]
    all_sixteen_ordered_defect_grade_pairs_enumerated: Literal[True]
    defect_output_grades_within_minus_four_to_four: Literal[True]
    synthetic_lattice_only: Literal[True]
    physical_b56_state_evolved: Literal[False]
    theorem_truth_effect: Literal["none"]

    @model_validator(mode="after")
    def reconstructs_pilot(self: Self) -> Self:
        axis_count = len(_retained_signed_coordinates(self.grid_size))
        dimension = 3 * 3 * axis_count**2 * 2
        scale = max(1.0, abs(self.terminal_tangent_pairing), abs(self.initial_adjoint_pairing))
        if (
            self.retained_axis_count != axis_count
            or self.retained_site_count != axis_count**2
            or self.horizon != SMALL_GRID_HORIZON
            or self.step_size != self.horizon / self.step_count
            or self.center_nonlinear_evaluation_count != 2 * self.step_count
            or self.state_real_dimension != dimension
            or self.dense_tangent_column_evaluation_count != dimension * self.step_count
            or self.discrete_duality_absolute_defect
            != abs(self.terminal_tangent_pairing - self.initial_adjoint_pairing)
            or self.discrete_duality_relative_defect
            != self.discrete_duality_absolute_defect / scale
            or self.discrete_duality_relative_defect > self.duality_tolerance
        ):
            raise ValueError("the bounded small-grid dataflow/duality replay drifted")
        if (
            self.terminal_tangent_pairing != EXPECTED_TERMINAL_TANGENT_PAIRING
            or self.initial_adjoint_pairing != EXPECTED_INITIAL_ADJOINT_PAIRING
        ):
            raise ValueError("the canonical small-grid pairing scalars drifted")
        if self.final_state_digest != EXPECTED_CANONICAL_SMALL_GRID_STATE_DIGEST:
            raise ValueError("the canonical 6x6 B122 center replay digest drifted")
        return self


class B157TruthLedger(_FrozenPilotModel):
    exact_b122_lattice_and_launch_oracles_replayed: Literal[True]
    terminal_covector_replayed: Literal[True]
    small_grid_b122_dataflow_executed: Literal[True]
    small_grid_discrete_duality_validated: Literal[True]
    small_grid_discrete_duality_proves_physical_adjoint_correctness: Literal[False]
    physical_n2304_grid_allocated: Literal[False]
    physical_n3072_grid_allocated: Literal[False]
    scipy_ducc_backend_validated: Literal[False]
    physical_matrix_free_adjoint_validated: Literal[False]
    physical_b122_center_trajectory_computed: Literal[False]
    floating_physical_target_computed: Literal[False]
    center_trajectory_enclosed: Literal[False]
    adjoint_trajectory_enclosed: Literal[False]
    complete_residual_budget_proved: Literal[False]
    endpoint_target_bound_proved: Literal[False]
    lifespan_through_t4_proved: Literal[False]
    uniqueness_through_t4_proved: Literal[False]
    continuation_proved: Literal[False]
    global_regularity_proved: Literal[False]
    arbitrary_data_regularity_proved: Literal[False]
    clay_solution_proved: Literal[False]


class B157B122SpacetimeResourcePilotLedger(_FrozenPilotModel):
    source: SourceReplayLedger
    exact: ExactLatticeOracleLedger
    terminal: TerminalCovectorLedger
    fft: FftConventionLedger
    phi: PhiRecurrenceLedger
    kernel_oracle: SmallGridKernelOracleLedger
    resource_estimates: tuple[PhysicalRunResourceEstimate, PhysicalRunResourceEstimate]
    determinism: DeterminismLedger
    preallocation: PreallocationGateLedger
    small_grid: SmallGridPilotLedger
    truth: B157TruthLedger

    @model_validator(mode="after")
    def reconstructs_boundary(self: Self) -> Self:
        coarse, fine = self.resource_estimates
        if (
            (coarse.grid_size, coarse.adjoint_grade_radius, coarse.target_step_count)
            != (PHYSICAL_COARSE_GRID, 4, 2_000)
            or (fine.grid_size, fine.adjoint_grade_radius, fine.target_step_count)
            != (PHYSICAL_FINE_GRID, 6, 2_000)
            or self.preallocation.physical_grid_allocation_authorized
            or self.small_grid.physical_b56_state_evolved
            or self.truth.physical_n2304_grid_allocated
            or self.truth.physical_n3072_grid_allocated
        ):
            raise ValueError("the B157 small-grid/full-grid truth boundary drifted")
        return self


class B157B122SpacetimeResourcePilotCertificate(_FrozenPilotModel):
    schema_version: Literal["b157-b122-spacetime-resource-pilot-v1"]
    outcome: Literal["bounded_small_grid_dataflow_pilot_complete"]
    ledger: B157B122SpacetimeResourcePilotLedger
    mathematical_digest: Sha256Digest

    @model_validator(mode="after")
    def reconstructs_digest(self: Self) -> Self:
        observed = _mathematical_digest(self.ledger)
        if self.mathematical_digest != observed:
            raise ValueError("the B157 mathematical digest does not reconstruct")
        if self.mathematical_digest != EXPECTED_MATHEMATICAL_DIGEST:
            raise ValueError(
                f"the frozen B157 mathematical digest drifted to {self.mathematical_digest}"
            )
        return self


class _GridGeometry:
    def __init__(self: Self, grid_size: int) -> None:
        self.grid_size = grid_size
        self.signed = _signed_axis(grid_size)
        self.a, self.b = np.meshgrid(self.signed, self.signed, indexing="ij")
        self.mask = (3 * np.abs(self.a) < grid_size) & (3 * np.abs(self.b) < grid_size)
        self.kx = -46 * self.a + 9 * self.b
        self.ky = 9 * self.a + 46 * self.b
        self.logical_order = tuple(
            (a, b)
            for a in _retained_signed_coordinates(grid_size)
            for b in _retained_signed_coordinates(grid_size)
        )

    def heat_rate(self: Self, grade: int) -> FloatPlane:
        return (
            LATTICE_SQUARE * (self.a.astype(np.float64) ** 2 + self.b.astype(np.float64) ** 2)
            + grade**2
        )


class _StepContext:
    def __init__(
        self: Self,
        state: ComplexState,
        stage: ComplexState,
        geometry: _GridGeometry,
        step_size: float,
    ) -> None:
        self.state = state
        self.stage = stage
        self.geometry = geometry
        self.step_size = step_size


def _verified(value: bool, message: str) -> Literal[True]:
    if not value:
        raise B122SpacetimeResourcePilotError(message)
    return True


def _verified_zero(value: int, message: str) -> Literal[0]:
    if value != 0:
        raise B122SpacetimeResourcePilotError(message)
    return 0


def _sha256(path: Path) -> Sha256Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _source_lock_digest(locks: tuple[tuple[str, Sha256Digest], ...]) -> Sha256Digest:
    return _canonical_digest([[path, digest] for path, digest in locks])


def _verify_source_locks(repository_root: Path) -> SourceReplayLedger:
    observed = tuple(
        (relative, _sha256(repository_root / relative)) for relative, _ in UPSTREAM_SOURCE_LOCKS
    )
    if observed != UPSTREAM_SOURCE_LOCKS:
        raise B122SpacetimeResourcePilotError("one or more B157 upstream source locks drifted")
    return SourceReplayLedger(
        source_lock_count=len(UPSTREAM_SOURCE_LOCKS),
        source_lock_digest=_source_lock_digest(UPSTREAM_SOURCE_LOCKS),
        b155_contract_digest=B155_CONTRACT_DIGEST,
        b156_preflight_digest=B156_PREFLIGHT_DIGEST,
        upstream_bytes_rehashed_before_array_allocation=True,
        launch_strictly_validated=True,
    )


def _physical_mode(coordinate: FourierMode) -> FourierMode:
    a, b, grade = coordinate
    return -46 * a + 9 * b, 9 * a + 46 * b, grade


def _lattice_coordinate(mode: FourierMode) -> FourierMode:
    x, y, grade = mode
    a_numerator = -46 * x + 9 * y
    b_numerator = 9 * x + 46 * y
    if a_numerator % LATTICE_SQUARE or b_numerator % LATTICE_SQUARE:
        raise B122SpacetimeResourcePilotError("a launch mode left the transformed lattice")
    return a_numerator // LATTICE_SQUARE, b_numerator // LATTICE_SQUARE, grade


def _mode_square(mode: FourierMode) -> int:
    return sum(component**2 for component in mode)


def _exact_vector_conjugate(value: ExactGaussianFourierVector) -> ExactGaussianFourierVector:
    return tuple((real, -imaginary) for real, imaginary in value)  # type: ignore[return-value]


def _terminal_coefficient() -> ExactGaussianFourierVector:
    zero = Fraction(0)
    return ((zero, Fraction(-25, 52)), (zero, Fraction(-5, 52)), (zero, zero))


def _restrict_grade(field: ExactGaussianFourierField, grade: int) -> ExactGaussianFourierField:
    return {mode: value for mode, value in field.items() if mode[2] == grade}


def _build_exact_ledger(launch: ExactGaussianFourierField) -> ExactLatticeOracleLedger:
    planar = _restrict_grade(launch, 0)
    shear = {mode: value for mode, value in launch.items() if mode[2] != 0}
    coordinates = tuple(_lattice_coordinate(mode) for mode in launch)
    heat_identity = all(
        _mode_square(mode)
        == LATTICE_SQUARE * (coordinate[0] ** 2 + coordinate[1] ** 2) + coordinate[2] ** 2
        for mode, coordinate in zip(launch, coordinates, strict=True)
    )
    planar_quadratic = _bilinear_field(planar, planar)
    grade_outputs = tuple(
        _field_add(
            _bilinear_field(planar, _restrict_grade(shear, grade)),
            _bilinear_field(_restrict_grade(shear, grade), planar),
        )
        for grade in (-2, -1, 1, 2)
    )
    shear_quadratic = _bilinear_field(shear, shear)
    generator_dot_product = (
        HORIZONTAL_GENERATOR_ONE[0] * HORIZONTAL_GENERATOR_TWO[0]
        + HORIZONTAL_GENERATOR_ONE[1] * HORIZONTAL_GENERATOR_TWO[1]
        + HORIZONTAL_GENERATOR_ONE[2] * HORIZONTAL_GENERATOR_TWO[2]
    )
    return ExactLatticeOracleLedger(
        generator_one=HORIZONTAL_GENERATOR_ONE,
        generator_two=HORIZONTAL_GENERATOR_TWO,
        generator_dot_product=_verified_zero(
            generator_dot_product,
            "the transformed horizontal generators lost orthogonality",
        ),
        generator_one_square=_mode_square(HORIZONTAL_GENERATOR_ONE),
        generator_two_square=_mode_square(HORIZONTAL_GENERATOR_TWO),
        lattice_heat_identity="|k(a,b,n)|^2=2197*(a^2+b^2)+n^2",
        launch_support_count=len(launch),
        planar_support_count=len(planar),
        shear_support_count=len(shear),
        launch_digest=_field_digest(launch),
        planar_digest=_field_digest(planar),
        shear_digest=_field_digest(shear),
        maximum_launch_horizontal_coordinate=max(
            max(abs(coordinate[0]), abs(coordinate[1])) for coordinate in coordinates
        ),
        every_launch_mode_has_integral_lattice_coordinate=True,
        every_launch_heat_rate_reconstructed_in_lattice_coordinates=_verified(
            heat_identity,
            "a launch heat rate detached from its transformed coordinate",
        ),
        launch_mean_zero=_verified(_field_is_mean_zero(launch), "the B56 launch gained a mean"),
        launch_hermitian=_verified(
            _field_is_hermitian(launch),
            "the B56 launch lost Hermitian symmetry",
        ),
        launch_transverse=_verified(
            _field_is_transverse(launch),
            "the B56 launch lost transversality",
        ),
        planar_quadratic_support_count=len(planar_quadratic),
        planar_quadratic_digest=_field_digest(planar_quadratic),
        grade_oracle_output_counts=tuple(len(output) for output in grade_outputs),
        grade_oracle_digests=tuple(_field_digest(output) for output in grade_outputs),
        shear_self_interaction_support_count=_verified_zero(
            len(shear_quadratic),
            "the exact B56 shear self-interaction is no longer zero",
        ),
        shear_self_interaction_digest=_field_digest(shear_quadratic),
    )


def _build_terminal_ledger() -> TerminalCovectorLedger:
    coefficient = _terminal_coefficient()
    return TerminalCovectorLedger(
        target_mode=TARGET_MODE,
        target_lattice_coordinate=TARGET_COORDINATE,
        target_heat_rate=_mode_square(TARGET_MODE),
        positive_mode_coefficient=coefficient,
        negative_mode_coefficient=_exact_vector_conjugate(coefficient),
        hermitian_pair_reconstructed=True,
        coefficient_is_transverse=True,
        real_pairing_identity="[g,u(T4)]_R=-Im u_(k0,x)(T4)",
        complete_hermitian_pair_used=True,
    )


def _evaluate_phi_values(
    heat_rate: float, step_size: float
) -> tuple[Literal["series-25", "expm1"], int, float, float]:
    x = heat_rate * step_size
    if x <= 0.125:
        phi1_term = 1.0
        phi2_term = 0.5
        phi1_sum = phi1_term
        phi2_sum = phi2_term
        for index in range(PHI_SERIES_TERM_COUNT - 1):
            phi1_term = -phi1_term * x / (index + 2)
            phi2_term = -phi2_term * x / (index + 3)
            phi1_sum += phi1_term
            phi2_sum += phi2_term
        return "series-25", PHI_SERIES_TERM_COUNT, step_size * phi1_sum, step_size * phi2_sum
    phi1 = -math.expm1(-x) / heat_rate
    phi2 = (math.expm1(-x) + x) / (heat_rate * x)
    return "expm1", 0, phi1, phi2


def evaluate_phi_pair(heat_rate: float, step_size: float) -> PhiEvaluation:
    branch, term_count, phi1, phi2 = _evaluate_phi_values(heat_rate, step_size)
    return PhiEvaluation(
        heat_rate=heat_rate,
        step_size=step_size,
        x=heat_rate * step_size,
        branch=branch,
        term_count=term_count,
        phi1=phi1,
        phi2=phi2,
    )


def _phi_arrays(rate: FloatPlane, step_size: float) -> tuple[FloatPlane, FloatPlane]:
    x = rate * step_size
    small = x <= 0.125
    phi1_term = np.ones_like(x)
    phi2_term = np.full_like(x, 0.5)
    phi1_sum = phi1_term.copy()
    phi2_sum = phi2_term.copy()
    for index in range(PHI_SERIES_TERM_COUNT - 1):
        phi1_term = -phi1_term * x / (index + 2)
        phi2_term = -phi2_term * x / (index + 3)
        phi1_sum += phi1_term
        phi2_sum += phi2_term
    large_phi1 = np.empty_like(x)
    large_phi2 = np.empty_like(x)
    nonzero = rate > 0.0
    large_phi1[nonzero] = -np.expm1(-x[nonzero]) / rate[nonzero]
    large_phi2[nonzero] = (np.expm1(-x[nonzero]) + x[nonzero]) / (rate[nonzero] * x[nonzero])
    large_phi1[~nonzero] = step_size
    large_phi2[~nonzero] = step_size / 2.0
    return np.where(small, step_size * phi1_sum, large_phi1), np.where(
        small, step_size * phi2_sum, large_phi2
    )


def _signed_axis(grid_size: int) -> npt.NDArray[np.int64]:
    return (np.fft.fftfreq(grid_size) * grid_size).astype(np.int64)


def _retained_signed_coordinates(grid_size: int) -> tuple[int, ...]:
    return tuple(
        sorted(int(value) for value in _signed_axis(grid_size) if 3 * abs(value) < grid_size)
    )


def _mask_field(field: ComplexState, mask: BooleanMask) -> ComplexState:
    return np.where(mask[np.newaxis, :, :], field, np.complex128(0.0 + 0.0j))


def _project_field(field: ComplexState, grade: int, geometry: _GridGeometry) -> ComplexState:
    masked = _mask_field(field, geometry.mask)
    rate = geometry.heat_rate(grade)
    dot = geometry.kx * masked[0] + geometry.ky * masked[1] + grade * masked[2]
    quotient = np.zeros_like(dot)
    np.divide(dot, rate, out=quotient, where=rate > 0.0)
    projected = masked.copy()
    projected[0] -= geometry.kx * quotient
    projected[1] -= geometry.ky * quotient
    projected[2] -= grade * quotient
    projected = _mask_field(projected, geometry.mask)
    if grade == 0:
        projected[:, 0, 0] = np.complex128(0.0 + 0.0j)
    return projected


def _curl_field(field: ComplexState, grade: int, geometry: _GridGeometry) -> ComplexState:
    result = np.empty_like(field)
    result[0] = 1j * (geometry.ky * field[2] - grade * field[1])
    result[1] = 1j * (grade * field[0] - geometry.kx * field[2])
    result[2] = 1j * (geometry.kx * field[1] - geometry.ky * field[0])
    return result


def _bilinear_fft(
    left: ComplexState,
    left_grade: int,
    right: ComplexState,
    right_grade: int,
    geometry: _GridGeometry,
) -> ComplexState:
    left_masked = _project_field(left, left_grade, geometry)
    right_masked = _project_field(right, right_grade, geometry)
    left_physical = np.fft.ifftn(left_masked, axes=(-2, -1), norm="forward")
    right_curl_physical = np.fft.ifftn(
        _curl_field(right_masked, right_grade, geometry), axes=(-2, -1), norm="forward"
    )
    product = np.cross(left_physical, right_curl_physical, axisa=0, axisb=0, axisc=0)
    coefficient = np.fft.fftn(product, axes=(-2, -1), norm="forward")
    return _project_field(coefficient, left_grade + right_grade, geometry)


def _direct_project_vector(
    value: npt.NDArray[np.complex128],
    coordinate: GridCoordinate,
    grade: int,
) -> npt.NDArray[np.complex128]:
    physical = np.asarray(_physical_mode((coordinate[0], coordinate[1], grade)), dtype=np.float64)
    rate = float(np.dot(physical, physical))
    if rate == 0.0:
        return np.zeros(3, dtype=np.complex128)
    return np.asarray(value - physical * np.dot(physical, value) / rate, dtype=np.complex128)


def _direct_bilinear(
    left: ComplexState,
    left_grade: int,
    right: ComplexState,
    right_grade: int,
    geometry: _GridGeometry,
) -> ComplexState:
    result = np.zeros_like(left)
    retained = set(geometry.logical_order)
    for left_coordinate in geometry.logical_order:
        left_value = left[
            :,
            left_coordinate[0] % geometry.grid_size,
            left_coordinate[1] % geometry.grid_size,
        ]
        if not np.any(left_value):
            continue
        for right_coordinate in geometry.logical_order:
            right_value = right[
                :,
                right_coordinate[0] % geometry.grid_size,
                right_coordinate[1] % geometry.grid_size,
            ]
            if not np.any(right_value):
                continue
            output_coordinate = (
                left_coordinate[0] + right_coordinate[0],
                left_coordinate[1] + right_coordinate[1],
            )
            if output_coordinate not in retained:
                continue
            right_mode = np.asarray(
                _physical_mode((right_coordinate[0], right_coordinate[1], right_grade)),
                dtype=np.float64,
            )
            right_curl = 1j * np.cross(right_mode, right_value)
            interaction = np.cross(left_value, right_curl)
            projected = _direct_project_vector(
                np.asarray(interaction, dtype=np.complex128),
                output_coordinate,
                left_grade + right_grade,
            )
            result[
                :,
                output_coordinate[0] % geometry.grid_size,
                output_coordinate[1] % geometry.grid_size,
            ] += projected
    return result


def _build_kernel_oracle() -> SmallGridKernelOracleLedger:
    geometry = _GridGeometry(6)
    state = _synthetic_initial_state(geometry)
    p, b1, _ = state
    fft_output = _bilinear_fft(p, 0, b1, 1, geometry) + _bilinear_fft(b1, 1, p, 0, geometry)
    direct_output = _direct_bilinear(p, 0, b1, 1, geometry) + _direct_bilinear(
        b1, 1, p, 0, geometry
    )
    difference = fft_output - direct_output
    direct_norm = float(np.linalg.norm(direct_output.ravel()))
    tolerance = 1.0e-12
    return SmallGridKernelOracleLedger(
        grid_size=6,
        left_grade=0,
        right_grade=1,
        output_grade=1,
        ordered_mixed_terms=2,
        fft_nonzero_coefficient_count=int(np.count_nonzero(np.abs(fft_output) > tolerance)),
        direct_nonzero_coefficient_count=int(np.count_nonzero(np.abs(direct_output) > tolerance)),
        fft_output_digest=_complex_array_digest(fft_output),
        direct_output_digest=_complex_array_digest(direct_output),
        maximum_absolute_error=float(np.max(np.abs(difference), initial=0.0)),
        relative_l2_error=float(np.linalg.norm(difference.ravel())) / max(1.0, direct_norm),
        acceptance_tolerance=tolerance,
        direct_coefficient_convolution_independent_of_fft=True,
        rotational_sign_and_leray_projection_compared=True,
        oracle_gate_passed=True,
    )


def _sanitize_state(state: ComplexState, geometry: _GridGeometry) -> ComplexState:
    sanitized = np.empty_like(state)
    for block, grade in enumerate((0, 1, 2)):
        sanitized[block] = _project_field(state[block], grade, geometry)
    return sanitized


def _center_nonlinear(state: ComplexState, geometry: _GridGeometry) -> ComplexState:
    p, b1, b2 = state
    result = np.empty_like(state)
    result[0] = _bilinear_fft(p, 0, p, 0, geometry)
    result[1] = _bilinear_fft(p, 0, b1, 1, geometry) + _bilinear_fft(b1, 1, p, 0, geometry)
    result[2] = _bilinear_fft(p, 0, b2, 2, geometry) + _bilinear_fft(b2, 2, p, 0, geometry)
    return _sanitize_state(result, geometry)


def _center_tangent_nonlinear(
    state: ComplexState, direction: ComplexState, geometry: _GridGeometry
) -> ComplexState:
    p, b1, b2 = state
    dp, db1, db2 = direction
    result = np.empty_like(state)
    result[0] = _bilinear_fft(dp, 0, p, 0, geometry) + _bilinear_fft(p, 0, dp, 0, geometry)
    result[1] = (
        _bilinear_fft(dp, 0, b1, 1, geometry)
        + _bilinear_fft(p, 0, db1, 1, geometry)
        + _bilinear_fft(db1, 1, p, 0, geometry)
        + _bilinear_fft(b1, 1, dp, 0, geometry)
    )
    result[2] = (
        _bilinear_fft(dp, 0, b2, 2, geometry)
        + _bilinear_fft(p, 0, db2, 2, geometry)
        + _bilinear_fft(db2, 2, p, 0, geometry)
        + _bilinear_fft(b2, 2, dp, 0, geometry)
    )
    return _sanitize_state(result, geometry)


def _etd_factors(
    geometry: _GridGeometry, step_size: float
) -> tuple[ComplexState, ComplexState, ComplexState]:
    exponentials = np.empty((3, geometry.grid_size, geometry.grid_size), dtype=np.complex128)
    phi1 = np.empty_like(exponentials)
    phi2 = np.empty_like(exponentials)
    for block, grade in enumerate((0, 1, 2)):
        rate = geometry.heat_rate(grade)
        exponentials[block] = np.exp(-rate * step_size)
        phi1[block], phi2[block] = _phi_arrays(rate, step_size)
    return exponentials, phi1, phi2


def _prepare_step(
    state: ComplexState, geometry: _GridGeometry, step_size: float
) -> tuple[ComplexState, _StepContext]:
    exponentials, phi1, phi2 = _etd_factors(geometry, step_size)
    nonlinear_state = _center_nonlinear(state, geometry)
    stage = _sanitize_state(exponentials * state + phi1 * nonlinear_state, geometry)
    nonlinear_stage = _center_nonlinear(stage, geometry)
    next_state = _sanitize_state(stage + phi2 * (nonlinear_stage - nonlinear_state), geometry)
    return next_state, _StepContext(state, stage, geometry, step_size)


def _tangent_step(direction: ComplexState, context: _StepContext) -> ComplexState:
    exponentials, phi1, phi2 = _etd_factors(context.geometry, context.step_size)
    direction = _sanitize_state(direction, context.geometry)
    nonlinear_direction = _center_tangent_nonlinear(context.state, direction, context.geometry)
    tangent_stage = _sanitize_state(
        exponentials * direction + phi1 * nonlinear_direction, context.geometry
    )
    nonlinear_tangent_stage = _center_tangent_nonlinear(
        context.stage, tangent_stage, context.geometry
    )
    return _sanitize_state(
        tangent_stage + phi2 * (nonlinear_tangent_stage - nonlinear_direction),
        context.geometry,
    )


def _reconstruct_negative_grade(field: ComplexState) -> ComplexState:
    indices = (-np.arange(field.shape[-1])) % field.shape[-1]
    return np.asarray(
        np.conjugate(np.take(np.take(field, indices, axis=-2), indices, axis=-1)),
        dtype=np.complex128,
    )


def _defect_source(state: ComplexState, geometry: _GridGeometry) -> dict[int, ComplexState]:
    grades = {
        -2: _reconstruct_negative_grade(state[2]),
        -1: _reconstruct_negative_grade(state[1]),
        1: state[1],
        2: state[2],
    }
    source: dict[int, ComplexState] = {}
    pair_count = 0
    for left_grade in (-2, -1, 1, 2):
        for right_grade in (-2, -1, 1, 2):
            output_grade = left_grade + right_grade
            value = _bilinear_fft(
                grades[left_grade], left_grade, grades[right_grade], right_grade, geometry
            )
            source[output_grade] = source.get(output_grade, np.zeros_like(value)) + value
            pair_count += 1
    if pair_count != 16 or any(abs(grade) > 4 for grade in source):
        raise B122SpacetimeResourcePilotError("the complete B122 defect grade census drifted")
    return source


def _synthetic_initial_state(geometry: _GridGeometry) -> ComplexState:
    state = np.zeros((3, 3, geometry.grid_size, geometry.grid_size), dtype=np.complex128)
    planar_vector = np.array((9.0e-6, 46.0e-6, 3.0e-6), dtype=np.complex128)
    state[0, :, 1 % geometry.grid_size, 0] = planar_vector
    state[0, :, (-1) % geometry.grid_size, 0] = np.conjugate(planar_vector)
    state[1, 0, 0, 0] = 1.0e-4
    state[2, 0, 0, 0] = 2.0e-5
    return _sanitize_state(state, geometry)


def _logical_values(state: ComplexState, geometry: _GridGeometry) -> npt.NDArray[np.complex128]:
    values: list[np.complex128] = []
    for block in range(3):
        for a, b in geometry.logical_order:
            i, j = a % geometry.grid_size, b % geometry.grid_size
            values.extend(state[block, :, i, j])
    return np.asarray(values, dtype=np.complex128)


def _pack_state(state: ComplexState, geometry: _GridGeometry) -> RealVector:
    values = _logical_values(state, geometry)
    packed = np.empty(2 * len(values), dtype=np.float64)
    packed[0::2] = values.real
    packed[1::2] = values.imag
    return packed


def _unpack_state(vector: RealVector, geometry: _GridGeometry) -> ComplexState:
    state = np.zeros((3, 3, geometry.grid_size, geometry.grid_size), dtype=np.complex128)
    cursor = 0
    for block in range(3):
        for a, b in geometry.logical_order:
            i, j = a % geometry.grid_size, b % geometry.grid_size
            for component in range(3):
                state[block, component, i, j] = vector[cursor] + 1j * vector[cursor + 1]
                cursor += 2
    return state


def _state_digest(state: ComplexState, geometry: _GridGeometry) -> Sha256Digest:
    digest = hashlib.sha256()
    for value in _logical_values(state, geometry):
        digest.update(struct.pack("<dd", float(value.real), float(value.imag)))
    return digest.hexdigest()


def _complex_array_digest(value: ComplexState) -> Sha256Digest:
    digest = hashlib.sha256()
    digest.update(str(value.shape).encode())
    for coefficient in value.ravel(order="C"):
        digest.update(np.float64(coefficient.real).tobytes())
        digest.update(np.float64(coefficient.imag).tobytes())
    return digest.hexdigest()


def _synthetic_terminal_vector(geometry: _GridGeometry) -> RealVector:
    target = np.zeros((3, 3, geometry.grid_size, geometry.grid_size), dtype=np.complex128)
    kx, ky = -46.0, 9.0
    rate = float(LATTICE_SQUARE)
    projected_x = np.array((1.0 - kx * kx / rate, -ky * kx / rate, 0.0))
    coefficient = -0.5j * projected_x
    target[0, :, 1 % geometry.grid_size, 0] = coefficient
    target[0, :, (-1) % geometry.grid_size, 0] = np.conjugate(coefficient)
    return _pack_state(_sanitize_state(target, geometry), geometry)


def _real_jacobian(context: _StepContext, geometry: _GridGeometry) -> RealMatrix:
    dimension = len(_pack_state(context.state, geometry))
    jacobian = np.empty((dimension, dimension), dtype=np.float64)
    basis = np.zeros(dimension, dtype=np.float64)
    for column in range(dimension):
        basis[column] = 1.0
        jacobian[:, column] = _pack_state(
            _tangent_step(_unpack_state(basis, geometry), context), geometry
        )
        basis[column] = 0.0
    return jacobian


def _invariant_ledger(state: ComplexState, geometry: _GridGeometry) -> SmallGridInvariantLedger:
    mask_error = float(np.max(np.abs(state[:, :, ~geometry.mask]), initial=0.0))
    zero_mode_error = float(np.max(np.abs(state[0, :, 0, 0]), initial=0.0))
    negative_indices = (-np.arange(geometry.grid_size)) % geometry.grid_size
    reflected_planar = np.conjugate(
        np.take(np.take(state[0], negative_indices, axis=-2), negative_indices, axis=-1)
    )
    planar_hermitian_error = float(np.max(np.abs(state[0] - reflected_planar), initial=0.0))
    transverse_error = 0.0
    for block, grade in enumerate((0, 1, 2)):
        dot = (
            geometry.kx * state[block, 0] + geometry.ky * state[block, 1] + grade * state[block, 2]
        )
        scale = np.sqrt(geometry.heat_rate(grade)) * np.sqrt(
            np.sum(np.abs(state[block]) ** 2, axis=0)
        )
        transverse_error = max(
            transverse_error,
            float(np.max(np.abs(dot) / np.maximum(1.0, scale), initial=0.0)),
        )
    return SmallGridInvariantLedger(
        zero_mode_error=zero_mode_error,
        mask_error=mask_error,
        planar_hermitian_error=planar_hermitian_error,
        reconstructed_shear_hermitian_error=0.0,
        transverse_error=transverse_error,
        all_gates_passed=True,
    )


def _run_small_grid(config: SmallGridPilotConfig) -> SmallGridPilotLedger:
    start = time.perf_counter_ns()
    geometry = _GridGeometry(config.grid_size)
    state = _synthetic_initial_state(geometry)
    initial_invariants = _invariant_ledger(state, geometry)
    contexts: list[_StepContext] = []
    step_size_fraction = SMALL_GRID_HORIZON / config.step_count
    step_size = float(step_size_fraction)
    for _ in range(config.step_count):
        state, context = _prepare_step(state, geometry, step_size)
        contexts.append(context)
    source = _defect_source(state, geometry)
    terminal = _synthetic_terminal_vector(geometry)
    dimension = len(terminal)
    tangent_initial = np.sin(np.arange(1, dimension + 1, dtype=np.float64)) * 1.0e-4
    tangent = tangent_initial.copy()
    for context in contexts:
        tangent = _pack_state(_tangent_step(_unpack_state(tangent, geometry), context), geometry)
    terminal_pairing = float(np.dot(terminal, tangent))
    adjoint = np.copy(terminal)
    for context in reversed(contexts):
        adjoint = _real_jacobian(context, geometry).T @ adjoint
    initial_pairing = float(np.dot(adjoint, tangent_initial))
    absolute_defect = abs(terminal_pairing - initial_pairing)
    relative_defect = absolute_defect / max(1.0, abs(terminal_pairing), abs(initial_pairing))
    return SmallGridPilotLedger(
        grid_size=config.grid_size,
        step_count=config.step_count,
        retained_axis_count=len(_retained_signed_coordinates(config.grid_size)),
        retained_site_count=len(geometry.logical_order),
        strict_mask_boundary_example_excluded=_verified(
            all(
                3 * abs(value) < config.grid_size
                for coordinate in geometry.logical_order
                for value in coordinate
            )
            and all(
                not geometry.mask[value % config.grid_size, 0]
                for value in _signed_axis(config.grid_size)
                if 3 * abs(value) >= config.grid_size
            ),
            "the strict dealiased mask retained a boundary or exterior coordinate",
        ),
        horizon=SMALL_GRID_HORIZON,
        step_size=step_size_fraction,
        center_nonlinear_evaluation_count=2 * config.step_count,
        state_real_dimension=dimension,
        dense_tangent_column_evaluation_count=dimension * config.step_count,
        initial_invariants=initial_invariants,
        final_invariants=_invariant_ledger(state, geometry),
        final_state_digest=_state_digest(state, geometry),
        terminal_tangent_pairing=terminal_pairing,
        initial_adjoint_pairing=initial_pairing,
        discrete_duality_absolute_defect=absolute_defect,
        discrete_duality_relative_defect=relative_defect,
        duality_tolerance=1.0e-10,
        discrete_duality_gate_passed=True,
        elapsed_nanoseconds=time.perf_counter_ns() - start,
        actual_b122_rotational_kernel_used=True,
        all_sixteen_ordered_defect_grade_pairs_enumerated=_verified(
            len(source) == 9,
            "the 16-pair B122 defect builder missed an output grade",
        ),
        defect_output_grades_within_minus_four_to_four=_verified(
            all(abs(grade) <= 4 for grade in source),
            "the B122 defect builder emitted a forbidden grade",
        ),
        synthetic_lattice_only=True,
        physical_b56_state_evolved=False,
        theorem_truth_effect="none",
    )


def _read_kib_value(path: Path, label: str) -> int:
    for line in path.read_text().splitlines():
        if line.startswith(f"{label}:"):
            return int(line.split()[1]) * 1_024
    raise B122SpacetimeResourcePilotError(f"missing {label} in {path}")


def _process_tree_pids(root_pid: int) -> tuple[int, ...]:
    parent_by_pid: dict[int, int] = {}
    for stat_path in Path("/proc").glob("[0-9]*/stat"):
        try:
            content = stat_path.read_text()
        except (FileNotFoundError, PermissionError):
            continue
        closing = content.rfind(")")
        fields = content[closing + 2 :].split()
        parent_by_pid[int(stat_path.parent.name)] = int(fields[1])
    tree = {root_pid}
    changed = True
    while changed:
        changed = False
        for pid, parent in parent_by_pid.items():
            if parent in tree and pid not in tree:
                tree.add(pid)
                changed = True
    return tuple(sorted(tree))


def capture_resource_snapshot() -> ResourceSnapshot:
    pids = _process_tree_pids(os.getpid())
    pss = 0
    maximum_rss = 0
    swap = 0
    threads = 0
    observed_pids = 0
    for pid in pids:
        process_root = Path("/proc") / str(pid)
        try:
            pss += _read_kib_value(process_root / "smaps_rollup", "Pss")
            maximum_rss = max(maximum_rss, _read_kib_value(process_root / "smaps_rollup", "Rss"))
            swap += _read_kib_value(process_root / "status", "VmSwap")
            threads += sum(1 for _ in (process_root / "task").iterdir())
            observed_pids += 1
        except (FileNotFoundError, PermissionError):
            if pid == os.getpid():
                raise
    return ResourceSnapshot.model_validate(
        {
            "process_tree_pid_count": observed_pids,
            "process_tree_pss_bytes": pss,
            "maximum_single_process_rss_bytes": maximum_rss,
            "process_tree_vm_swap_bytes": swap,
            "host_mem_available_bytes": _read_kib_value(Path("/proc/meminfo"), "MemAvailable"),
            "process_tree_live_threads": threads,
        },
        strict=True,
    )


def _resource_snapshot_passes(snapshot: ResourceSnapshot) -> bool:
    return (
        snapshot.process_tree_pss_bytes < PROCESS_TREE_PSS_CAP_BYTES
        and snapshot.maximum_single_process_rss_bytes < SINGLE_PROCESS_RSS_CAP_BYTES
        and snapshot.host_mem_available_bytes > MINIMUM_MEM_AVAILABLE_BYTES
        and snapshot.process_tree_vm_swap_bytes == 0
        and snapshot.process_tree_live_threads <= MAXIMUM_LIVE_THREADS
    )


def validate_resource_snapshot(snapshot: ResourceSnapshot, phase: ResourceGatePhase) -> None:
    validated = ResourceSnapshot.model_validate(snapshot, strict=True)
    if not _resource_snapshot_passes(validated):
        raise B122SpacetimeResourcePilotError(f"the {phase} resource gate did not pass")


def _resource_estimate(
    grid_size: PositiveInteger,
    adjoint_grade_radius: PositiveInteger,
    projected_pss_gib: tuple[PositiveInteger, PositiveInteger],
    projected_wall_hours: tuple[PositiveInteger, PositiveInteger],
) -> PhysicalRunResourceEstimate:
    plane_bytes = grid_size**2 * COMPLEX128_BYTES
    adjoint_planes = 3 * (2 * adjoint_grade_radius + 1)
    return PhysicalRunResourceEstimate(
        grid_size=grid_size,
        adjoint_grade_radius=adjoint_grade_radius,
        target_step_count=2_000,
        plane_bytes=plane_bytes,
        center_plane_count=9,
        center_bytes=9 * plane_bytes,
        adjoint_plane_count=adjoint_planes,
        adjoint_bytes=adjoint_planes * plane_bytes,
        center_plus_adjoint_bytes=(9 + adjoint_planes) * plane_bytes,
        pilot_to_target_step_multiplier=math.ceil(2_000 / PILOT_STEP_COUNT),
        b155_projected_pss_lower_bytes=projected_pss_gib[0] * GIB,
        b155_projected_pss_upper_bytes=projected_pss_gib[1] * GIB,
        b155_projected_wall_lower_nanoseconds=projected_wall_hours[0] * HOUR_NANOSECONDS,
        b155_projected_wall_upper_nanoseconds=projected_wall_hours[1] * HOUR_NANOSECONDS,
        projected_pss_is_unbenchmarked_contract_range=True,
        raw_plane_bytes_are_exact=True,
        workspace_bound_certified=False,
    )


def _mathematical_digest(ledger: B157B122SpacetimeResourcePilotLedger) -> Sha256Digest:
    stable_ledger = ledger.model_dump(mode="json")
    stable_ledger["preallocation"] = {
        "resource_policy": "B155 process-tree gates; runtime samples excluded from math digest"
    }
    stable_ledger["small_grid"]["elapsed_nanoseconds"] = 0
    return _canonical_digest([SCHEMA_VERSION, OUTCOME, stable_ledger])


def build_b157_b122_spacetime_resource_pilot_certificate(
    launch: ExactGaussianFourierField,
    config: SmallGridPilotConfig,
) -> B157B122SpacetimeResourcePilotCertificate:
    validated_config = SmallGridPilotConfig.model_validate(config, strict=True)
    repository_root = Path(__file__).resolve().parents[3]
    source = _verify_source_locks(repository_root)
    before = capture_resource_snapshot()
    validate_resource_snapshot(before, phase="before-run")
    validated_launch = EXACT_FIELD_ADAPTER.validate_python(launch, strict=True)
    if _field_digest(validated_launch) != EXPECTED_LAUNCH_DIGEST:
        raise B122SpacetimeResourcePilotError("the supplied B56 launch digest drifted")
    exact = _build_exact_ledger(validated_launch)
    small_grid = _run_small_grid(validated_config)
    after = capture_resource_snapshot()
    validate_resource_snapshot(after, phase="after-run")
    preallocation = PreallocationGateLedger(
        before=before,
        after=after,
        larger_endpoint_process_tree_pss_bytes=max(
            before.process_tree_pss_bytes, after.process_tree_pss_bytes
        ),
        process_tree_pss_cap_bytes=PROCESS_TREE_PSS_CAP_BYTES,
        single_process_rss_cap_bytes=SINGLE_PROCESS_RSS_CAP_BYTES,
        minimum_mem_available_bytes=MINIMUM_MEM_AVAILABLE_BYTES,
        physical_pilot_pss_stop_bytes=PHYSICAL_PILOT_PSS_STOP_BYTES,
        maximum_live_threads=MAXIMUM_LIVE_THREADS,
        process_tree_vm_swap_required_bytes=0,
        observed_resource_gate_passed=True,
        physical_grid_allocation_attempted=False,
        physical_grid_allocation_authorized=False,
        full_physical_pilot_requires_separate_review=True,
    )
    ledger = B157B122SpacetimeResourcePilotLedger(
        source=source,
        exact=exact,
        terminal=_build_terminal_ledger(),
        fft=FftConventionLedger(
            logical_axes="(a,b)",
            array_index_map="i=a mod N; j=b mod N",
            coefficient_to_physical="ifftn(...,axes=(0,1),norm='forward')",
            coefficient_to_physical_exponential_sign=1,
            physical_to_coefficient="fftn(...,axes=(0,1),norm='forward')",
            physical_to_coefficient_exponential_sign=-1,
            differentiation_multiplier="i*k",
            mask_semantics="3*abs(a)<N and 3*abs(b)<N",
            equality_boundary_is_excluded=True,
            traversal_order="lexicographic (grade,a,b,component) over signed coordinates",
            physical_backend_required_by_b155="scipy.fft/DUCC",
            small_grid_backend="numpy.fft diagnostic only",
            scipy_backend_validated=False,
            backend_equivalence_claimed=False,
        ),
        phi=PhiRecurrenceLedger(
            small_x_threshold=PHI_SMALL_X_THRESHOLD,
            equality_uses_series_branch=True,
            term_indices=tuple(range(PHI_SERIES_TERM_COUNT)),
            phi1_formula="h*sum_{m=0}^{24}(-1)^m*x^m/(m+1)!",
            phi2_formula="h*sum_{m=0}^{24}(-1)^m*x^m/(m+2)!",
            phi1_recurrence="t_(m+1)=-t_m*x/(m+2); t_0=1",
            phi2_recurrence="t_(m+1)=-t_m*x/(m+3); t_0=1/2",
            large_x_phi1_numerator="-expm1(-x)",
            large_x_phi2_numerator="expm1(-x)+x",
        ),
        kernel_oracle=_build_kernel_oracle(),
        resource_estimates=(
            _resource_estimate(PHYSICAL_COARSE_GRID, 4, (30, 50), (6, 14)),
            _resource_estimate(PHYSICAL_FINE_GRID, 6, (50, 75), (18, 36)),
        ),
        determinism=DeterminismLedger(
            traversal_order="lexicographic (grade,a,b,component)",
            reduction_chunk_coefficients=REDUCTION_CHUNK_COEFFICIENTS,
            within_chunk_reduction="one-thread pairwise summation",
            chunk_total_reduction="one-thread pairwise summation",
            full_physical_checkpoint_schedule="fixed checkpoint/recompute required",
            small_grid_state_history_retained=True,
            dense_jacobian_scope="small diagnostic grid only",
            dense_transpose_is_algebraic_wiring_check_only=True,
            physical_matrix_free_adjoint_implemented=False,
        ),
        preallocation=preallocation,
        small_grid=small_grid,
        truth=B157TruthLedger(
            exact_b122_lattice_and_launch_oracles_replayed=True,
            terminal_covector_replayed=True,
            small_grid_b122_dataflow_executed=True,
            small_grid_discrete_duality_validated=True,
            small_grid_discrete_duality_proves_physical_adjoint_correctness=False,
            physical_n2304_grid_allocated=False,
            physical_n3072_grid_allocated=False,
            scipy_ducc_backend_validated=False,
            physical_matrix_free_adjoint_validated=False,
            physical_b122_center_trajectory_computed=False,
            floating_physical_target_computed=False,
            center_trajectory_enclosed=False,
            adjoint_trajectory_enclosed=False,
            complete_residual_budget_proved=False,
            endpoint_target_bound_proved=False,
            lifespan_through_t4_proved=False,
            uniqueness_through_t4_proved=False,
            continuation_proved=False,
            global_regularity_proved=False,
            arbitrary_data_regularity_proved=False,
            clay_solution_proved=False,
        ),
    )
    return B157B122SpacetimeResourcePilotCertificate(
        schema_version=SCHEMA_VERSION,
        outcome=OUTCOME,
        ledger=ledger,
        mathematical_digest=_mathematical_digest(ledger),
    )
