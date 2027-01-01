from __future__ import annotations

# The numerical bootstrap must observe the process before NumPy is imported.
# ruff: noqa: I001

from hashlib import sha256
from math import pi
from typing import Literal, Self

from ns_persistence._numerical_bootstrap import (
    NUMERICAL_THREAD_ENVIRONMENT as NUMERICAL_THREAD_ENVIRONMENT,
)

import numpy as np
from pydantic import BaseModel, ConfigDict, model_validator

from ns_persistence.diagnostics import (
    LU_DOERING_DENOMINATOR_FACTOR,
    LU_DOERING_NUMERATOR,
    advective_cfl,
    composite_simpson_prefixes,
)
from ns_persistence.experiments import g2_optimizer_reconnaissance as reconnaissance
from ns_persistence.g2_optimizer import enstrophy as optimizer_enstrophy
from ns_persistence.models import FixedStepIntegrationConfig
from ns_persistence.spectral import SpectralOperators
from ns_persistence.time_integration import FixedStepIntegratingFactorRK4
from ns_persistence.types import (
    BudgetResidual,
    CflNumber,
    DiagnosticIntegral,
    DiagnosticValue,
    Enstrophy,
    EnstrophyProduction,
    EnstrophyShellFraction,
    FourierMode,
    FourierVelocityField,
    G2OptimizerFourierField,
    G2OptimizerRelativeError,
    GatePassedFlag,
    Helicity,
    InvariantError,
    KineticEnergy,
    KineticEnergyDerivative,
    LuDoeringRatio,
    MeasuredEnstrophy,
    Palinstrophy,
    PhysicalTime,
    Sha256Digest,
    StepIndex,
    VelocityShape,
    VortexStretching,
    freeze_optimizer_fourier_field,
)

SOURCE_RECONNAISSANCE_RESULT_SHA256: Sha256Digest = (
    "dbf43aaca713ef4a1a1896979717b80e5c3d6863887449ea60ad20f36f9be90b"
)
SOURCE_FIXED_FIELD_RESULT_SHA256: Sha256Digest = (
    "a39e02a804069bd54cdb73c6d9a0a0b7b1eedd749374c565153cdf2fce06c7db"
)
INITIAL_TRANSFERRED_FIELD_SHA256: Sha256Digest = (
    "4efdefcc7b5a98c9096b510b33bbefc83252a4488c6a1475d3a1ec76b3ccd83d"
)
FIFTH_TRANSFERRED_FIELD_SHA256: Sha256Digest = (
    "760af334598b4daa6530ff4fe23ad1375777b7db7556346d5ba056021c34ae99"
)
INITIAL_INTEGRATED_STATE_SHA256: Sha256Digest = (
    "4efdefcc7b5a98c9096b510b33bbefc83252a4488c6a1475d3a1ec76b3ccd83d"
)
FIFTH_INTEGRATED_STATE_SHA256: Sha256Digest = (
    "f7433b1283fd7c3ca9e4f1070d74a5e23faaf9631bbd2d51b11f2c1ea62156fa"
)
STRUCTURE_TOLERANCE: G2OptimizerRelativeError = 1.0e-12
POINTWISE_IDENTITY_TOLERANCE: G2OptimizerRelativeError = 1.0e-10
CHI_TOLERANCE: G2OptimizerRelativeError = 1.0e-12
BALANCE_TOLERANCE: G2OptimizerRelativeError = 1.0e-3
DECOMPOSITION_TOLERANCE: G2OptimizerRelativeError = 1.0e-14
SPECTRAL_SUMMARY_ROUNDOFF_TOLERANCE: G2OptimizerRelativeError = 1.0e-14
CFL_CEILING: CflNumber = 0.4
LU_DOERING_CEILING: LuDoeringRatio = 1.0
RELATIVE_DENOMINATOR_FLOOR: DiagnosticValue = 1.0e-30
SAMPLE_COUNT: StepIndex = 61
MAXIMUM_COMPLETE_BALL_MODE: StepIndex = 15
SOURCE_TEMPORAL_GAIN: DiagnosticValue = 1.4368213453032297

type G2TrajectoryRole = Literal[
    "initial_optimizer_field",
    "accepted_iteration_5_field",
]


class _StrictFrozenModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True, validate_default=True)


class G2TrajectoryScope(_StrictFrozenModel):
    mode: Literal["nonproduction"]
    evidence_tier: Literal["E1"]
    persistence: Literal["in_memory_only"]
    clay_door: Literal["none"]
    scientific_ceiling: Literal["finite_dimensional_diagnostic_evidence_only"]


class G2TrajectoryTruthBoundary(_StrictFrozenModel):
    diagnostics_are_grid_resolved_collocation_quantities: Literal[True]
    signed_cubic_stretching_is_spectrally_exact: Literal[True]
    absolute_stretching_and_strain_maximum_are_collocation_only: Literal[True]
    fields_are_cascade_generations: Literal[False]
    eta_tau_sigma: Literal["undefined"]
    causal_depletion_proof: Literal[False]
    continuum_conclusion: Literal[False]
    clay_conclusion: Literal[False]
    diagnostic_terms_have_independent_refinement: Literal[False]
    mechanism_promotion: Literal[False]


class G2TrajectoryGateThresholds(_StrictFrozenModel):
    structure_relative: G2OptimizerRelativeError
    pointwise_identity_relative: G2OptimizerRelativeError
    chi_relative: G2OptimizerRelativeError
    integrated_balance_relative: G2OptimizerRelativeError
    decomposition_relative: G2OptimizerRelativeError
    cfl_ceiling: CflNumber
    lu_doering_ceiling: LuDoeringRatio

    @model_validator(mode="after")
    def thresholds_are_frozen(self) -> Self:
        if (
            self.structure_relative != STRUCTURE_TOLERANCE
            or self.pointwise_identity_relative != POINTWISE_IDENTITY_TOLERANCE
            or self.chi_relative != CHI_TOLERANCE
            or self.integrated_balance_relative != BALANCE_TOLERANCE
            or self.decomposition_relative != DECOMPOSITION_TOLERANCE
            or self.cfl_ceiling != CFL_CEILING
            or self.lu_doering_ceiling != LU_DOERING_CEILING
        ):
            raise ValueError("G2 trajectory diagnostic thresholds changed")
        return self


class G2TrajectoryDiagnosticSample(_StrictFrozenModel):
    step_index: StepIndex
    physical_time: PhysicalTime
    kinetic_energy: KineticEnergy
    enstrophy: Enstrophy
    helicity: Helicity
    palinstrophy: Palinstrophy
    spectrally_exact_vortex_stretching: VortexStretching
    kinetic_energy_derivative_fourier: KineticEnergyDerivative
    kinetic_energy_derivative_direct: KineticEnergyDerivative
    enstrophy_derivative_fourier: EnstrophyProduction
    enstrophy_derivative_direct: EnstrophyProduction
    kinetic_derivative_relative_error: G2OptimizerRelativeError
    enstrophy_derivative_relative_error: G2OptimizerRelativeError
    projection_relative_error: InvariantError
    hermitian_relative_error: InvariantError
    divergence_relative_error: InvariantError
    zero_mean_maximum: InvariantError
    outside_dealias_mask_maximum: InvariantError
    maximum_stage_cfl: CflNumber
    lu_doering_ratio: LuDoeringRatio | None
    grid_resolved_strain_frobenius_maximum: DiagnosticValue
    grid_resolved_absolute_stretching: DiagnosticValue
    grid_resolved_chi_magnitude: DiagnosticValue | None
    grid_resolved_chi_cancellation: DiagnosticValue | None
    grid_resolved_chi_stretch: DiagnosticValue | None
    chi_product_relative_error: G2OptimizerRelativeError | None
    stretching_to_viscous_dissipation_ratio: DiagnosticValue | None
    tail_enstrophy_fraction: EnstrophyShellFraction
    exterior_complete_ball_enstrophy_fraction: EnstrophyShellFraction
    peak_mode: FourierMode
    peak_mode_enstrophy_density: MeasuredEnstrophy
    finite_passed: GatePassedFlag
    structure_passed: GatePassedFlag
    pointwise_identities_passed: GatePassedFlag
    chi_passed: GatePassedFlag
    cfl_passed: GatePassedFlag
    lu_doering_passed: GatePassedFlag
    passed: GatePassedFlag

    @model_validator(mode="after")
    def sample_gates_are_reconstructed(self) -> Self:
        config = reconnaissance.frozen_g2_temporal_reevaluation_config()
        expected_kinetic_direct = -2.0 * config.viscosity * self.enstrophy
        expected_enstrophy_direct = (
            self.spectrally_exact_vortex_stretching - config.viscosity * self.palinstrophy
        )
        expected_kinetic_error = _relative_error(
            self.kinetic_energy_derivative_fourier,
            expected_kinetic_direct,
            max(
                abs(self.kinetic_energy_derivative_fourier),
                abs(expected_kinetic_direct),
                1.0e-14 * self.kinetic_energy / config.final_time,
            ),
        )
        expected_enstrophy_error = _relative_error(
            self.enstrophy_derivative_fourier,
            expected_enstrophy_direct,
            max(
                abs(self.enstrophy_derivative_fourier),
                abs(self.spectrally_exact_vortex_stretching),
                config.viscosity * self.palinstrophy,
                1.0e-14 * self.enstrophy / config.final_time,
            ),
        )
        strain_denominator = 2.0 * self.enstrophy * self.grid_resolved_strain_frobenius_maximum
        expected_chi_magnitude = (
            self.grid_resolved_absolute_stretching / strain_denominator
            if strain_denominator > 0.0
            else None
        )
        expected_chi_stretch = (
            self.spectrally_exact_vortex_stretching / strain_denominator
            if strain_denominator > 0.0
            else None
        )
        expected_chi_cancellation = (
            self.spectrally_exact_vortex_stretching / self.grid_resolved_absolute_stretching
            if self.grid_resolved_absolute_stretching > 0.0
            else None
        )
        expected_chi_product_error = (
            _relative_error(
                expected_chi_stretch,
                expected_chi_magnitude * expected_chi_cancellation,
                max(
                    abs(expected_chi_stretch),
                    abs(expected_chi_magnitude * expected_chi_cancellation),
                    RELATIVE_DENOMINATOR_FLOOR,
                ),
            )
            if expected_chi_stretch is not None
            and expected_chi_magnitude is not None
            and expected_chi_cancellation is not None
            else None
        )
        expected_structure_passed = (
            self.finite_passed
            and self.zero_mean_maximum == 0.0
            and self.outside_dealias_mask_maximum == 0.0
            and self.projection_relative_error <= STRUCTURE_TOLERANCE
            and self.hermitian_relative_error <= STRUCTURE_TOLERANCE
            and self.divergence_relative_error <= STRUCTURE_TOLERANCE
        )
        expected_identities_passed = (
            expected_kinetic_error <= POINTWISE_IDENTITY_TOLERANCE
            and expected_enstrophy_error <= POINTWISE_IDENTITY_TOLERANCE
        )
        expected_chi_passed = _chi_values_pass(
            expected_chi_magnitude,
            expected_chi_cancellation,
            expected_chi_stretch,
            expected_chi_product_error,
            self.spectrally_exact_vortex_stretching,
        )
        expected_cfl_passed = self.maximum_stage_cfl <= CFL_CEILING
        lu_doering_denominator = (
            LU_DOERING_NUMERATOR
            / (LU_DOERING_DENOMINATOR_FACTOR * pi**4 * config.viscosity**3)
            * self.enstrophy**3
        )
        expected_lu_ratio = (
            self.enstrophy_derivative_fourier / lu_doering_denominator
            if lu_doering_denominator > 0.0
            else None
        )
        expected_lu_passed = (
            expected_lu_ratio is not None and expected_lu_ratio <= LU_DOERING_CEILING
        )
        viscous_dissipation = config.viscosity * self.palinstrophy
        expected_stretching_ratio = (
            self.spectrally_exact_vortex_stretching / viscous_dissipation
            if viscous_dissipation > 0.0
            else None
        )
        expected_passed = (
            expected_structure_passed
            and expected_identities_passed
            and expected_chi_passed
            and expected_cfl_passed
            and expected_lu_passed
        )
        peak_radius_squared = sum(component**2 for component in self.peak_mode)
        peak_fraction = (
            self.peak_mode_enstrophy_density / self.enstrophy if self.enstrophy > 0.0 else None
        )
        peak_is_in_tail = 25 * peak_radius_squared >= 16 * MAXIMUM_COMPLETE_BALL_MODE**2
        peak_is_exterior = peak_radius_squared > MAXIMUM_COMPLETE_BALL_MODE**2
        spectral_summary_is_consistent = (
            all(abs(component) < MAXIMUM_COMPLETE_BALL_MODE + 1 for component in self.peak_mode)
            and self.peak_mode != (0, 0, 0)
            and peak_fraction is not None
            and self.peak_mode_enstrophy_density > 0.0
            and peak_fraction <= 1.0 + SPECTRAL_SUMMARY_ROUNDOFF_TOLERANCE
            and self.exterior_complete_ball_enstrophy_fraction
            <= self.tail_enstrophy_fraction + SPECTRAL_SUMMARY_ROUNDOFF_TOLERANCE
            and (
                not peak_is_in_tail
                or self.tail_enstrophy_fraction + SPECTRAL_SUMMARY_ROUNDOFF_TOLERANCE
                >= peak_fraction
            )
            and (
                not peak_is_exterior
                or self.exterior_complete_ball_enstrophy_fraction
                + SPECTRAL_SUMMARY_ROUNDOFF_TOLERANCE
                >= peak_fraction
            )
        )
        if (
            not self.finite_passed
            or self.kinetic_energy_derivative_direct != expected_kinetic_direct
            or self.enstrophy_derivative_direct != expected_enstrophy_direct
            or self.kinetic_derivative_relative_error != expected_kinetic_error
            or self.enstrophy_derivative_relative_error != expected_enstrophy_error
            or self.grid_resolved_chi_magnitude != expected_chi_magnitude
            or self.grid_resolved_chi_cancellation != expected_chi_cancellation
            or self.grid_resolved_chi_stretch != expected_chi_stretch
            or self.chi_product_relative_error != expected_chi_product_error
            or self.stretching_to_viscous_dissipation_ratio != expected_stretching_ratio
            or self.lu_doering_ratio != expected_lu_ratio
            or not spectral_summary_is_consistent
            or self.structure_passed is not expected_structure_passed
            or self.pointwise_identities_passed is not expected_identities_passed
            or self.chi_passed is not expected_chi_passed
            or self.cfl_passed is not expected_cfl_passed
            or self.lu_doering_passed is not expected_lu_passed
            or self.passed is not expected_passed
        ):
            raise ValueError("G2 trajectory sample gates do not reconstruct")
        return self


class G2RawTransferredFieldPreflight(_StrictFrozenModel):
    role: G2TrajectoryRole
    raw_transferred_field_sha256: Sha256Digest
    integrated_initial_state_sha256: Sha256Digest
    shape: VelocityShape
    dtype: Literal["<c16"]
    layout: Literal["C"]
    exact_shape_passed: GatePassedFlag
    little_endian_complex128_passed: GatePassedFlag
    c_contiguous_passed: GatePassedFlag
    finite_passed: GatePassedFlag
    exact_zero_mean_passed: GatePassedFlag
    exact_outside_dealias_mask_zero_passed: GatePassedFlag
    hermitian_relative_error: InvariantError
    divergence_relative_error: InvariantError
    enstrophy_relative_error: G2OptimizerRelativeError
    passed: GatePassedFlag

    @model_validator(mode="after")
    def raw_field_preflight_is_reconstructed(self) -> Self:
        expected_raw_hash = (
            INITIAL_TRANSFERRED_FIELD_SHA256
            if self.role == "initial_optimizer_field"
            else FIFTH_TRANSFERRED_FIELD_SHA256
        )
        expected_integrated_hash = (
            INITIAL_INTEGRATED_STATE_SHA256
            if self.role == "initial_optimizer_field"
            else FIFTH_INTEGRATED_STATE_SHA256
        )
        expected_passed = (
            self.exact_shape_passed
            and self.little_endian_complex128_passed
            and self.c_contiguous_passed
            and self.finite_passed
            and self.exact_zero_mean_passed
            and self.exact_outside_dealias_mask_zero_passed
            and self.hermitian_relative_error <= STRUCTURE_TOLERANCE
            and self.divergence_relative_error <= STRUCTURE_TOLERANCE
            and self.enstrophy_relative_error <= reconnaissance.TRANSFER_ENSTROPHY_TOLERANCE
        )
        if (
            self.raw_transferred_field_sha256 != expected_raw_hash
            or self.integrated_initial_state_sha256 != expected_integrated_hash
            or self.shape != (3, 48, 48, 48)
            or self.passed is not expected_passed
        ):
            raise ValueError("G2 raw transferred-field preflight does not reconstruct")
        return self


class G2TrajectoryBalancePrefix(_StrictFrozenModel):
    step_index: StepIndex
    physical_time: PhysicalTime
    initial_kinetic_energy: KineticEnergy
    initial_enstrophy: Enstrophy
    kinetic_energy_change: DiagnosticValue
    integrated_kinetic_dissipation: DiagnosticIntegral
    enstrophy_change: DiagnosticValue
    integrated_enstrophy: DiagnosticIntegral
    integrated_spectrally_exact_vortex_stretching: DiagnosticIntegral
    integrated_palinstrophy: DiagnosticIntegral
    kinetic_energy_relative_residual: BudgetResidual
    enstrophy_relative_residual: BudgetResidual
    kinetic_energy_passed: GatePassedFlag
    enstrophy_passed: GatePassedFlag
    passed: GatePassedFlag

    @model_validator(mode="after")
    def prefix_is_reconstructed(self) -> Self:
        expected_kinetic_dissipation = (
            2.0
            * reconnaissance.frozen_g2_temporal_reevaluation_config().viscosity
            * self.integrated_enstrophy
        )
        expected_kinetic_residual = abs(
            self.kinetic_energy_change + expected_kinetic_dissipation
        ) / max(
            abs(self.kinetic_energy_change),
            abs(expected_kinetic_dissipation),
            1.0e-14 * self.initial_kinetic_energy,
        )
        palinstrophy_dissipation = (
            reconnaissance.frozen_g2_temporal_reevaluation_config().viscosity
            * self.integrated_palinstrophy
        )
        expected_enstrophy_residual = abs(
            self.enstrophy_change
            - self.integrated_spectrally_exact_vortex_stretching
            + palinstrophy_dissipation
        ) / max(
            abs(self.enstrophy_change),
            abs(self.integrated_spectrally_exact_vortex_stretching),
            abs(palinstrophy_dissipation),
            1.0e-14 * self.initial_enstrophy,
        )
        expected_kinetic_passed = expected_kinetic_residual <= BALANCE_TOLERANCE
        expected_enstrophy_passed = expected_enstrophy_residual <= BALANCE_TOLERANCE
        expected_passed = expected_kinetic_passed and expected_enstrophy_passed
        if (
            self.step_index == 0
            or self.step_index % 2
            or self.physical_time
            != self.step_index * reconnaissance.frozen_g2_temporal_reevaluation_config().time_step
            or self.integrated_kinetic_dissipation != expected_kinetic_dissipation
            or self.kinetic_energy_relative_residual != expected_kinetic_residual
            or self.enstrophy_relative_residual != expected_enstrophy_residual
            or self.kinetic_energy_passed is not expected_kinetic_passed
            or self.enstrophy_passed is not expected_enstrophy_passed
            or self.passed is not expected_passed
        ):
            raise ValueError("G2 trajectory balance prefix does not reconstruct")
        return self


class G2TrajectoryBalance(_StrictFrozenModel):
    prefixes: tuple[G2TrajectoryBalancePrefix, ...]
    maximum_kinetic_energy_relative_residual: BudgetResidual
    maximum_enstrophy_relative_residual: BudgetResidual
    passed: GatePassedFlag

    @model_validator(mode="after")
    def balance_prefixes_are_complete(self) -> Self:
        expected_indices = tuple(range(2, SAMPLE_COUNT, 2))
        actual_indices = tuple(prefix.step_index for prefix in self.prefixes)
        maximum_kinetic = max(
            (prefix.kinetic_energy_relative_residual for prefix in self.prefixes),
            default=0.0,
        )
        maximum_enstrophy = max(
            (prefix.enstrophy_relative_residual for prefix in self.prefixes),
            default=0.0,
        )
        expected_passed = bool(self.prefixes) and all(prefix.passed for prefix in self.prefixes)
        if (
            actual_indices != expected_indices
            or self.maximum_kinetic_energy_relative_residual != maximum_kinetic
            or self.maximum_enstrophy_relative_residual != maximum_enstrophy
            or self.passed is not expected_passed
        ):
            raise ValueError("G2 trajectory balance ledger does not reconstruct")
        return self


class G2TrajectorySummary(_StrictFrozenModel):
    role: G2TrajectoryRole
    integrated_initial_state_sha256: Sha256Digest
    samples: tuple[G2TrajectoryDiagnosticSample, ...]
    earliest_enstrophy_peak_step: StepIndex
    earliest_enstrophy_peak_time: PhysicalTime
    peak_enstrophy: Enstrophy
    balance: G2TrajectoryBalance
    tail_gate_status: Literal["record_only_unfrozen"]
    evidence_level: Literal["E1"]
    passed: GatePassedFlag

    @model_validator(mode="after")
    def trajectory_is_complete_and_ordered(self) -> Self:
        expected_integrated_hash = (
            INITIAL_INTEGRATED_STATE_SHA256
            if self.role == "initial_optimizer_field"
            else FIFTH_INTEGRATED_STATE_SHA256
        )
        expected_indices = tuple(range(SAMPLE_COUNT))
        expected_times = tuple(
            index * reconnaissance.frozen_g2_temporal_reevaluation_config().time_step
            for index in expected_indices
        )
        sample_indices = tuple(sample.step_index for sample in self.samples)
        sample_times = tuple(sample.physical_time for sample in self.samples)
        peak_enstrophy = max((sample.enstrophy for sample in self.samples), default=0.0)
        peak_sample = next(
            (sample for sample in self.samples if sample.enstrophy == peak_enstrophy),
            None,
        )
        expected_balance = _build_balance(
            reconnaissance.frozen_g2_temporal_reevaluation_config(),
            self.samples,
        )
        expected_passed = (
            bool(self.samples)
            and all(sample.passed for sample in self.samples)
            and self.balance.passed
        )
        if (
            self.integrated_initial_state_sha256 != expected_integrated_hash
            or len(self.samples) != SAMPLE_COUNT
            or sample_indices != expected_indices
            or sample_times != expected_times
            or peak_sample is None
            or self.earliest_enstrophy_peak_step != peak_sample.step_index
            or self.earliest_enstrophy_peak_time != peak_sample.physical_time
            or self.peak_enstrophy != peak_sample.enstrophy
            or self.balance != expected_balance
            or self.passed is not expected_passed
        ):
            raise ValueError("G2 trajectory summary does not reconstruct")
        return self


class G2BetweenFieldDecomposition(_StrictFrozenModel):
    terminal_enstrophy_difference: DiagnosticValue
    initial_enstrophy_difference: DiagnosticValue
    integrated_stretching_difference: DiagnosticValue
    integrated_viscous_difference: DiagnosticValue
    residual: DiagnosticValue
    relative_residual: G2OptimizerRelativeError
    arithmetic_reconstruction_relative_error: G2OptimizerRelativeError
    signed_initial_share: DiagnosticValue | None
    signed_stretching_share: DiagnosticValue | None
    signed_viscous_share: DiagnosticValue | None
    absolute_initial_share: EnstrophyShellFraction | None
    absolute_stretching_share: EnstrophyShellFraction | None
    absolute_viscous_share: EnstrophyShellFraction | None
    paired_balance_passed: GatePassedFlag
    arithmetic_reconstruction_passed: GatePassedFlag
    passed: GatePassedFlag

    @model_validator(mode="after")
    def decomposition_is_reconstructed(self) -> Self:
        expected_residual = self.terminal_enstrophy_difference - (
            self.initial_enstrophy_difference
            + self.integrated_stretching_difference
            + self.integrated_viscous_difference
        )
        denominator = max(
            abs(self.terminal_enstrophy_difference),
            abs(self.initial_enstrophy_difference),
            abs(self.integrated_stretching_difference),
            abs(self.integrated_viscous_difference),
            RELATIVE_DENOMINATOR_FLOOR,
        )
        expected_relative_residual = abs(self.residual) / denominator
        expected_arithmetic_error = abs(self.residual - expected_residual) / denominator
        terminal = self.terminal_enstrophy_difference
        expected_signed = (
            (
                self.initial_enstrophy_difference / terminal,
                self.integrated_stretching_difference / terminal,
                self.integrated_viscous_difference / terminal,
            )
            if terminal != 0.0
            else (None, None, None)
        )
        absolute_total = (
            abs(self.initial_enstrophy_difference)
            + abs(self.integrated_stretching_difference)
            + abs(self.integrated_viscous_difference)
        )
        expected_absolute = (
            (
                abs(self.initial_enstrophy_difference) / absolute_total,
                abs(self.integrated_stretching_difference) / absolute_total,
                abs(self.integrated_viscous_difference) / absolute_total,
            )
            if absolute_total > 0.0
            else (None, None, None)
        )
        expected_balance_passed = expected_relative_residual <= BALANCE_TOLERANCE
        expected_arithmetic_passed = expected_arithmetic_error <= DECOMPOSITION_TOLERANCE
        expected_passed = expected_balance_passed and expected_arithmetic_passed
        if (
            self.relative_residual != expected_relative_residual
            or self.arithmetic_reconstruction_relative_error != expected_arithmetic_error
            or (
                self.signed_initial_share,
                self.signed_stretching_share,
                self.signed_viscous_share,
            )
            != expected_signed
            or (
                self.absolute_initial_share,
                self.absolute_stretching_share,
                self.absolute_viscous_share,
            )
            != expected_absolute
            or self.paired_balance_passed is not expected_balance_passed
            or self.arithmetic_reconstruction_passed is not expected_arithmetic_passed
            or self.passed is not expected_passed
        ):
            raise ValueError("G2 between-field decomposition does not reconstruct")
        return self


class G2TrajectoryGateDecision(_StrictFrozenModel):
    preflight_passed: GatePassedFlag
    pointwise_passed: GatePassedFlag
    integrated_balances_passed: GatePassedFlag
    decomposition_passed: GatePassedFlag
    passed: GatePassedFlag

    @model_validator(mode="after")
    def decision_is_conjunction(self) -> Self:
        expected = (
            self.preflight_passed
            and self.pointwise_passed
            and self.integrated_balances_passed
            and self.decomposition_passed
        )
        if self.passed is not expected:
            raise ValueError("G2 trajectory gate decision does not reconstruct")
        return self


class G2TrajectoryDepletionResult(_StrictFrozenModel):
    run_id: Literal["g2-trajectory-depletion-diagnostics-v1"]
    scope: G2TrajectoryScope
    truth_boundary: G2TrajectoryTruthBoundary
    thresholds: G2TrajectoryGateThresholds
    source_reconnaissance_result_sha256: Sha256Digest
    source_fixed_field_result_sha256: Sha256Digest
    config: FixedStepIntegrationConfig
    maximum_complete_ball_mode: StepIndex
    lu_doering_convention: Literal[
        "domain=[0,1)^3;E=one_half_vorticity_l2_squared;constant=27/(8*pi^4*nu^3)"
    ]
    raw_field_preflights: tuple[
        G2RawTransferredFieldPreflight,
        G2RawTransferredFieldPreflight,
    ]
    trajectories: tuple[G2TrajectorySummary, G2TrajectorySummary]
    decomposition: G2BetweenFieldDecomposition
    gate_decision: G2TrajectoryGateDecision
    status: Literal["passed", "failed"]
    passed: GatePassedFlag

    @model_validator(mode="after")
    def result_is_reconstructed(self) -> Self:
        initial, fifth = self.trajectories
        expected_pointwise = all(
            sample.passed for trajectory in self.trajectories for sample in trajectory.samples
        )
        expected_balances = all(trajectory.balance.passed for trajectory in self.trajectories)
        expected_decision = G2TrajectoryGateDecision(
            preflight_passed=True,
            pointwise_passed=expected_pointwise,
            integrated_balances_passed=expected_balances,
            decomposition_passed=self.decomposition.passed,
            passed=(expected_pointwise and expected_balances and self.decomposition.passed),
        )
        expected_status = "passed" if expected_decision.passed else "failed"
        expected_terminal_difference = fifth.samples[-1].enstrophy - initial.samples[-1].enstrophy
        expected_initial_difference = fifth.samples[0].enstrophy - initial.samples[0].enstrophy
        expected_stretching_difference = (
            fifth.balance.prefixes[-1].integrated_spectrally_exact_vortex_stretching
            - initial.balance.prefixes[-1].integrated_spectrally_exact_vortex_stretching
        )
        expected_viscous_difference = -self.config.viscosity * (
            fifth.balance.prefixes[-1].integrated_palinstrophy
            - initial.balance.prefixes[-1].integrated_palinstrophy
        )
        if (
            self.source_reconnaissance_result_sha256 != SOURCE_RECONNAISSANCE_RESULT_SHA256
            or self.source_fixed_field_result_sha256 != SOURCE_FIXED_FIELD_RESULT_SHA256
            or self.config != reconnaissance.frozen_g2_temporal_reevaluation_config()
            or self.maximum_complete_ball_mode != MAXIMUM_COMPLETE_BALL_MODE
            or tuple(preflight.role for preflight in self.raw_field_preflights)
            != ("initial_optimizer_field", "accepted_iteration_5_field")
            or not all(preflight.passed for preflight in self.raw_field_preflights)
            or tuple(
                preflight.integrated_initial_state_sha256 for preflight in self.raw_field_preflights
            )
            != tuple(trajectory.integrated_initial_state_sha256 for trajectory in self.trajectories)
            or (initial.role, fifth.role)
            != ("initial_optimizer_field", "accepted_iteration_5_field")
            or self.decomposition.terminal_enstrophy_difference != expected_terminal_difference
            or expected_terminal_difference != SOURCE_TEMPORAL_GAIN
            or self.decomposition.initial_enstrophy_difference != expected_initial_difference
            or self.decomposition.integrated_stretching_difference != expected_stretching_difference
            or self.decomposition.integrated_viscous_difference != expected_viscous_difference
            or self.gate_decision != expected_decision
            or self.status != expected_status
            or self.passed is not expected_decision.passed
        ):
            raise ValueError("G2 trajectory depletion result does not reconstruct")
        return self


def _relative_error(
    left: DiagnosticValue,
    right: DiagnosticValue,
    denominator: DiagnosticValue,
) -> G2OptimizerRelativeError:
    return abs(left - right) / max(denominator, RELATIVE_DENOMINATOR_FLOOR)


def _chi_values_pass(
    magnitude: DiagnosticValue | None,
    cancellation: DiagnosticValue | None,
    stretch: DiagnosticValue | None,
    product_error: G2OptimizerRelativeError | None,
    signed_stretching: VortexStretching,
) -> GatePassedFlag:
    if cancellation is None:
        return bool(
            magnitude == 0.0
            and stretch == 0.0
            and signed_stretching == 0.0
            and product_error is None
        )
    if magnitude is None or stretch is None:
        return False
    if product_error is None:
        return False
    return bool(
        -CHI_TOLERANCE <= magnitude <= 1.0 + CHI_TOLERANCE
        and abs(cancellation) <= 1.0 + CHI_TOLERANCE
        and abs(stretch) <= 1.0 + CHI_TOLERANCE
        and product_error <= CHI_TOLERANCE
    )


def _field_is_finite(field: FourierVelocityField) -> GatePassedFlag:
    return bool(np.all(np.isfinite(field.real)) and np.all(np.isfinite(field.imag)))


def _hermitian_relative_error(field: FourierVelocityField) -> InvariantError:
    grid_size = field.shape[-1]
    negative_indices = (-np.arange(grid_size)) % grid_size
    conjugate_partner = np.conj(
        field[:, negative_indices][:, :, negative_indices][:, :, :, negative_indices]
    )
    numerator = float(np.linalg.norm(field - conjugate_partner))
    denominator = max(float(np.linalg.norm(field)), RELATIVE_DENOMINATOR_FLOOR)
    return numerator / denominator


def _raw_transferred_field_preflight(
    role: G2TrajectoryRole,
    field: G2OptimizerFourierField,
) -> tuple[G2RawTransferredFieldPreflight, G2OptimizerFourierField]:
    config = reconnaissance.frozen_g2_temporal_reevaluation_config()
    operators = SpectralOperators(config)
    raw = field.as_array()
    exact_shape_passed = raw.shape == operators.velocity_shape
    dtype_passed = raw.dtype.str == "<c16"
    c_contiguous_passed = bool(raw.flags.c_contiguous)
    finite_passed = _field_is_finite(raw)
    exact_zero_mean_passed = bool(np.count_nonzero(raw[:, 0, 0, 0]) == 0)
    exact_outside_mask_zero_passed = bool(np.count_nonzero(raw[:, ~operators.dealias_mask]) == 0)
    hermitian_error = _hermitian_relative_error(raw)
    operators.inverse_real(raw)
    divergence_numerator, divergence_denominator = operators.registered_divergence_norms(raw)
    divergence_error = float(
        divergence_numerator / max(divergence_denominator, RELATIVE_DENOMINATOR_FLOOR)
    )
    raw_enstrophy = optimizer_enstrophy(operators, raw)
    enstrophy_error = abs(raw_enstrophy - reconnaissance.TARGET_ENSTROPHY) / max(
        raw_enstrophy,
        reconnaissance.TARGET_ENSTROPHY,
        RELATIVE_DENOMINATOR_FLOOR,
    )
    passed = (
        exact_shape_passed
        and dtype_passed
        and c_contiguous_passed
        and finite_passed
        and exact_zero_mean_passed
        and exact_outside_mask_zero_passed
        and hermitian_error <= STRUCTURE_TOLERANCE
        and divergence_error <= STRUCTURE_TOLERANCE
        and enstrophy_error <= reconnaissance.TRANSFER_ENSTROPHY_TOLERANCE
    )
    projected = freeze_optimizer_fourier_field(operators.project(raw))
    preflight = G2RawTransferredFieldPreflight(
        role=role,
        raw_transferred_field_sha256=reconnaissance._field_sha256(field),
        integrated_initial_state_sha256=reconnaissance._field_sha256(projected),
        shape=(int(raw.shape[0]), int(raw.shape[1]), int(raw.shape[2]), int(raw.shape[3])),
        dtype="<c16",
        layout="C",
        exact_shape_passed=exact_shape_passed,
        little_endian_complex128_passed=dtype_passed,
        c_contiguous_passed=c_contiguous_passed,
        finite_passed=finite_passed,
        exact_zero_mean_passed=exact_zero_mean_passed,
        exact_outside_dealias_mask_zero_passed=exact_outside_mask_zero_passed,
        hermitian_relative_error=hermitian_error,
        divergence_relative_error=divergence_error,
        enstrophy_relative_error=enstrophy_error,
        passed=passed,
    )
    if not preflight.passed:
        raise RuntimeError("G2 raw transferred-field preflight failed before integration")
    return preflight, projected


def _peak_mode(
    operators: SpectralOperators,
    modal_enstrophy_density: np.ndarray[tuple[int, int, int], np.dtype[np.float64]],
) -> tuple[FourierMode, MeasuredEnstrophy]:
    maximum_density = float(np.max(modal_enstrophy_density))
    candidate_indices = np.argwhere(modal_enstrophy_density == maximum_density)
    candidates: list[tuple[FourierMode, StepIndex]] = []
    for raw_index in candidate_indices:
        index = (int(raw_index[0]), int(raw_index[1]), int(raw_index[2]))
        mode: FourierMode = (
            int(operators.mode_numbers[0][index]),
            int(operators.mode_numbers[1][index]),
            int(operators.mode_numbers[2][index]),
        )
        radius_squared = mode[0] ** 2 + mode[1] ** 2 + mode[2] ** 2
        candidates.append((mode, radius_squared))
    selected_mode, _radius = min(candidates, key=lambda item: (-item[1], item[0]))
    return selected_mode, maximum_density


def _diagnostic_sample(
    operators: SpectralOperators,
    state: FourierVelocityField,
    step_index: StepIndex,
    maximum_stage_cfl: CflNumber,
) -> G2TrajectoryDiagnosticSample:
    config = reconnaissance.frozen_g2_temporal_reevaluation_config()
    if operators.config != config:
        raise TypeError("G2 trajectory diagnostics require the frozen temporal configuration")
    finite_passed = _field_is_finite(state)
    if not finite_passed:
        raise FloatingPointError("nonfinite G2 trajectory endpoint")
    projected = operators.project(state)
    vorticity_hat = operators.curl_hat(projected)
    rhs_hat = operators.rhs_hat(projected)
    vorticity_rhs_hat = operators.curl_hat(rhs_hat)
    vorticity = operators.inverse_real(vorticity_hat)
    velocity_gradient = np.stack(
        [
            operators.inverse_real(
                np.asarray(
                    1j * operators.wave_numbers[derivative] * projected,
                    dtype=np.complex128,
                )
            )
            for derivative in range(3)
        ],
        axis=1,
    )
    strain = 0.5 * (velocity_gradient + np.swapaxes(velocity_gradient, 0, 1))
    stretching_density = np.einsum(
        "i...,j...,ij...->...",
        vorticity,
        vorticity,
        strain,
    )
    spectral_vorticity_density = np.sum(np.abs(vorticity_hat) ** 2, axis=0)
    modal_enstrophy_density = np.asarray(
        0.5 * operators.volume * spectral_vorticity_density,
        dtype=np.float64,
    )
    kinetic_energy = 0.5 * operators.energy_inner_product(projected, projected)
    enstrophy = 0.5 * operators.energy_inner_product(vorticity_hat, vorticity_hat)
    helicity = operators.energy_inner_product(projected, vorticity_hat)
    palinstrophy = float(
        operators.volume * np.sum(operators.wave_number_squared * spectral_vorticity_density)
    )
    spectrally_exact_vortex_stretching = float(operators.volume * np.mean(stretching_density))
    grid_resolved_absolute_stretching = float(
        operators.volume * np.mean(np.abs(stretching_density))
    )
    grid_resolved_strain_frobenius_maximum = float(np.max(np.sqrt(np.sum(strain**2, axis=(0, 1)))))
    kinetic_derivative_fourier = operators.energy_inner_product(projected, rhs_hat)
    kinetic_derivative_direct = -2.0 * operators.config.viscosity * enstrophy
    enstrophy_derivative_fourier = operators.energy_inner_product(
        vorticity_hat,
        vorticity_rhs_hat,
    )
    enstrophy_derivative_direct = (
        spectrally_exact_vortex_stretching - operators.config.viscosity * palinstrophy
    )
    kinetic_derivative_denominator = max(
        abs(kinetic_derivative_fourier),
        abs(kinetic_derivative_direct),
        1.0e-14 * kinetic_energy / config.final_time,
    )
    kinetic_derivative_relative_error = _relative_error(
        kinetic_derivative_fourier,
        kinetic_derivative_direct,
        kinetic_derivative_denominator,
    )
    enstrophy_derivative_denominator = max(
        abs(enstrophy_derivative_fourier),
        abs(spectrally_exact_vortex_stretching),
        operators.config.viscosity * palinstrophy,
        1.0e-14 * enstrophy / config.final_time,
    )
    enstrophy_derivative_relative_error = _relative_error(
        enstrophy_derivative_fourier,
        enstrophy_derivative_direct,
        enstrophy_derivative_denominator,
    )
    projection_numerator = float(np.linalg.norm(projected - state))
    projection_denominator = max(float(np.linalg.norm(state)), RELATIVE_DENOMINATOR_FLOOR)
    projection_relative_error = projection_numerator / projection_denominator
    hermitian_relative_error = _hermitian_relative_error(state)
    divergence_numerator, divergence_denominator = operators.registered_divergence_norms(state)
    divergence_relative_error = float(
        divergence_numerator / max(divergence_denominator, RELATIVE_DENOMINATOR_FLOOR)
    )
    zero_mean_maximum = float(np.max(np.abs(state[:, 0, 0, 0])))
    outside_dealias_mask_maximum = float(
        np.max(np.abs(state[:, ~operators.dealias_mask]), initial=0.0)
    )
    lu_doering_denominator = (
        LU_DOERING_NUMERATOR
        / (LU_DOERING_DENOMINATOR_FACTOR * pi**4 * operators.config.viscosity**3)
        * enstrophy**3
    )
    lu_doering_ratio = (
        enstrophy_derivative_fourier / lu_doering_denominator
        if lu_doering_denominator > 0.0
        else None
    )
    strain_denominator = 2.0 * enstrophy * grid_resolved_strain_frobenius_maximum
    chi_magnitude = (
        grid_resolved_absolute_stretching / strain_denominator if strain_denominator > 0.0 else None
    )
    chi_cancellation = (
        spectrally_exact_vortex_stretching / grid_resolved_absolute_stretching
        if grid_resolved_absolute_stretching > 0.0
        else None
    )
    chi_stretch = (
        spectrally_exact_vortex_stretching / strain_denominator
        if strain_denominator > 0.0
        else None
    )
    chi_product_relative_error = (
        _relative_error(
            chi_stretch,
            chi_magnitude * chi_cancellation,
            max(
                abs(chi_stretch),
                abs(chi_magnitude * chi_cancellation),
                RELATIVE_DENOMINATOR_FLOOR,
            ),
        )
        if chi_stretch is not None and chi_magnitude is not None and chi_cancellation is not None
        else None
    )
    viscous_dissipation = operators.config.viscosity * palinstrophy
    stretching_to_viscous_dissipation_ratio = (
        spectrally_exact_vortex_stretching / viscous_dissipation
        if viscous_dissipation > 0.0
        else None
    )
    mode_number_squared = np.sum(operators.mode_numbers**2, axis=0)
    tail_mask = 25.0 * mode_number_squared >= 16.0 * MAXIMUM_COMPLETE_BALL_MODE**2
    exterior_complete_ball_mask = mode_number_squared > MAXIMUM_COMPLETE_BALL_MODE**2
    density_total = float(np.sum(modal_enstrophy_density))
    tail_fraction = float(np.sum(modal_enstrophy_density[tail_mask]) / density_total)
    exterior_complete_ball_fraction = float(
        np.sum(modal_enstrophy_density[exterior_complete_ball_mask]) / density_total
    )
    peak_mode, peak_density = _peak_mode(operators, modal_enstrophy_density)
    structure_passed = (
        zero_mean_maximum == 0.0
        and outside_dealias_mask_maximum == 0.0
        and projection_relative_error <= STRUCTURE_TOLERANCE
        and hermitian_relative_error <= STRUCTURE_TOLERANCE
        and divergence_relative_error <= STRUCTURE_TOLERANCE
    )
    pointwise_identities_passed = (
        kinetic_derivative_relative_error <= POINTWISE_IDENTITY_TOLERANCE
        and enstrophy_derivative_relative_error <= POINTWISE_IDENTITY_TOLERANCE
    )
    chi_passed = _chi_values_pass(
        chi_magnitude,
        chi_cancellation,
        chi_stretch,
        chi_product_relative_error,
        spectrally_exact_vortex_stretching,
    )
    cfl_passed = maximum_stage_cfl <= CFL_CEILING
    lu_doering_passed = lu_doering_ratio is not None and lu_doering_ratio <= LU_DOERING_CEILING
    return G2TrajectoryDiagnosticSample(
        step_index=step_index,
        physical_time=step_index * config.time_step,
        kinetic_energy=kinetic_energy,
        enstrophy=enstrophy,
        helicity=helicity,
        palinstrophy=palinstrophy,
        spectrally_exact_vortex_stretching=spectrally_exact_vortex_stretching,
        kinetic_energy_derivative_fourier=kinetic_derivative_fourier,
        kinetic_energy_derivative_direct=kinetic_derivative_direct,
        enstrophy_derivative_fourier=enstrophy_derivative_fourier,
        enstrophy_derivative_direct=enstrophy_derivative_direct,
        kinetic_derivative_relative_error=kinetic_derivative_relative_error,
        enstrophy_derivative_relative_error=enstrophy_derivative_relative_error,
        projection_relative_error=projection_relative_error,
        hermitian_relative_error=hermitian_relative_error,
        divergence_relative_error=divergence_relative_error,
        zero_mean_maximum=zero_mean_maximum,
        outside_dealias_mask_maximum=outside_dealias_mask_maximum,
        maximum_stage_cfl=maximum_stage_cfl,
        lu_doering_ratio=lu_doering_ratio,
        grid_resolved_strain_frobenius_maximum=(grid_resolved_strain_frobenius_maximum),
        grid_resolved_absolute_stretching=grid_resolved_absolute_stretching,
        grid_resolved_chi_magnitude=chi_magnitude,
        grid_resolved_chi_cancellation=chi_cancellation,
        grid_resolved_chi_stretch=chi_stretch,
        chi_product_relative_error=chi_product_relative_error,
        stretching_to_viscous_dissipation_ratio=(stretching_to_viscous_dissipation_ratio),
        tail_enstrophy_fraction=tail_fraction,
        exterior_complete_ball_enstrophy_fraction=exterior_complete_ball_fraction,
        peak_mode=peak_mode,
        peak_mode_enstrophy_density=peak_density,
        finite_passed=finite_passed,
        structure_passed=structure_passed,
        pointwise_identities_passed=pointwise_identities_passed,
        chi_passed=chi_passed,
        cfl_passed=cfl_passed,
        lu_doering_passed=lu_doering_passed,
        passed=(
            structure_passed
            and pointwise_identities_passed
            and chi_passed
            and cfl_passed
            and lu_doering_passed
        ),
    )


def _build_balance(
    config: FixedStepIntegrationConfig,
    samples: tuple[G2TrajectoryDiagnosticSample, ...],
) -> G2TrajectoryBalance:
    integrated_enstrophy = composite_simpson_prefixes(
        tuple(sample.enstrophy for sample in samples),
        config.time_step,
    )
    integrated_stretching = composite_simpson_prefixes(
        tuple(sample.spectrally_exact_vortex_stretching for sample in samples),
        config.time_step,
    )
    integrated_palinstrophy = composite_simpson_prefixes(
        tuple(sample.palinstrophy for sample in samples),
        config.time_step,
    )
    prefixes: list[G2TrajectoryBalancePrefix] = []
    for integral_index, step_index in enumerate(range(2, len(samples), 2)):
        terminal = samples[step_index]
        enstrophy_integral = integrated_enstrophy[integral_index]
        stretching_integral = integrated_stretching[integral_index]
        palinstrophy_integral = integrated_palinstrophy[integral_index]
        kinetic_change = terminal.kinetic_energy - samples[0].kinetic_energy
        kinetic_dissipation = 2.0 * config.viscosity * enstrophy_integral
        kinetic_residual = abs(kinetic_change + kinetic_dissipation) / max(
            abs(kinetic_change),
            abs(kinetic_dissipation),
            1.0e-14 * samples[0].kinetic_energy,
        )
        enstrophy_change = terminal.enstrophy - samples[0].enstrophy
        palinstrophy_dissipation = config.viscosity * palinstrophy_integral
        enstrophy_residual = abs(
            enstrophy_change - stretching_integral + palinstrophy_dissipation
        ) / max(
            abs(enstrophy_change),
            abs(stretching_integral),
            abs(palinstrophy_dissipation),
            1.0e-14 * samples[0].enstrophy,
        )
        kinetic_passed = kinetic_residual <= BALANCE_TOLERANCE
        enstrophy_passed = enstrophy_residual <= BALANCE_TOLERANCE
        prefixes.append(
            G2TrajectoryBalancePrefix(
                step_index=step_index,
                physical_time=terminal.physical_time,
                initial_kinetic_energy=samples[0].kinetic_energy,
                initial_enstrophy=samples[0].enstrophy,
                kinetic_energy_change=kinetic_change,
                integrated_kinetic_dissipation=kinetic_dissipation,
                enstrophy_change=enstrophy_change,
                integrated_enstrophy=enstrophy_integral,
                integrated_spectrally_exact_vortex_stretching=stretching_integral,
                integrated_palinstrophy=palinstrophy_integral,
                kinetic_energy_relative_residual=kinetic_residual,
                enstrophy_relative_residual=enstrophy_residual,
                kinetic_energy_passed=kinetic_passed,
                enstrophy_passed=enstrophy_passed,
                passed=kinetic_passed and enstrophy_passed,
            )
        )
    frozen_prefixes = tuple(prefixes)
    return G2TrajectoryBalance(
        prefixes=frozen_prefixes,
        maximum_kinetic_energy_relative_residual=max(
            prefix.kinetic_energy_relative_residual for prefix in frozen_prefixes
        ),
        maximum_enstrophy_relative_residual=max(
            prefix.enstrophy_relative_residual for prefix in frozen_prefixes
        ),
        passed=all(prefix.passed for prefix in frozen_prefixes),
    )


def _integrate_trajectory(
    role: G2TrajectoryRole,
    initial_field: G2OptimizerFourierField,
) -> G2TrajectorySummary:
    config = reconnaissance.frozen_g2_temporal_reevaluation_config()
    integrator = FixedStepIntegratingFactorRK4(config)
    operators = integrator.operators
    state = initial_field.as_array()
    samples = [
        _diagnostic_sample(
            operators,
            state,
            0,
            advective_cfl(operators, state, config.time_step),
        )
    ]
    for step_index in range(1, config.step_count + 1):
        with np.errstate(over="raise", invalid="raise", divide="raise"):
            terminal, stages = integrator.step_with_stages(state)
        if not all(_field_is_finite(field) for field in (*stages, terminal)):
            raise FloatingPointError("nonfinite G2 trajectory RK stage")
        maximum_stage_cfl = max(
            advective_cfl(operators, stage, config.time_step) for stage in (*stages, terminal)
        )
        state = terminal
        samples.append(
            _diagnostic_sample(
                operators,
                state,
                step_index,
                maximum_stage_cfl,
            )
        )
    frozen_samples = tuple(samples)
    peak_enstrophy = max(sample.enstrophy for sample in frozen_samples)
    peak_sample = next(sample for sample in frozen_samples if sample.enstrophy == peak_enstrophy)
    balance = _build_balance(config, frozen_samples)
    return G2TrajectorySummary(
        role=role,
        integrated_initial_state_sha256=reconnaissance._field_sha256(initial_field),
        samples=frozen_samples,
        earliest_enstrophy_peak_step=peak_sample.step_index,
        earliest_enstrophy_peak_time=peak_sample.physical_time,
        peak_enstrophy=peak_sample.enstrophy,
        balance=balance,
        tail_gate_status="record_only_unfrozen",
        evidence_level="E1",
        passed=all(sample.passed for sample in frozen_samples) and balance.passed,
    )


def _build_decomposition(
    initial: G2TrajectorySummary,
    fifth: G2TrajectorySummary,
) -> G2BetweenFieldDecomposition:
    config = reconnaissance.frozen_g2_temporal_reevaluation_config()
    terminal_difference = fifth.samples[-1].enstrophy - initial.samples[-1].enstrophy
    initial_difference = fifth.samples[0].enstrophy - initial.samples[0].enstrophy
    stretching_difference = (
        fifth.balance.prefixes[-1].integrated_spectrally_exact_vortex_stretching
        - initial.balance.prefixes[-1].integrated_spectrally_exact_vortex_stretching
    )
    viscous_difference = -config.viscosity * (
        fifth.balance.prefixes[-1].integrated_palinstrophy
        - initial.balance.prefixes[-1].integrated_palinstrophy
    )
    if terminal_difference != SOURCE_TEMPORAL_GAIN:
        raise RuntimeError("G2 terminal separation changed from fixed-field temporal gain")
    residual = terminal_difference - (
        initial_difference + stretching_difference + viscous_difference
    )
    relative_residual = abs(residual) / max(
        abs(terminal_difference),
        abs(initial_difference),
        abs(stretching_difference),
        abs(viscous_difference),
        RELATIVE_DENOMINATOR_FLOOR,
    )
    signed_shares = (
        (
            initial_difference / terminal_difference,
            stretching_difference / terminal_difference,
            viscous_difference / terminal_difference,
        )
        if terminal_difference != 0.0
        else (None, None, None)
    )
    absolute_total = abs(initial_difference) + abs(stretching_difference) + abs(viscous_difference)
    absolute_shares = (
        (
            abs(initial_difference) / absolute_total,
            abs(stretching_difference) / absolute_total,
            abs(viscous_difference) / absolute_total,
        )
        if absolute_total > 0.0
        else (None, None, None)
    )
    return G2BetweenFieldDecomposition(
        terminal_enstrophy_difference=terminal_difference,
        initial_enstrophy_difference=initial_difference,
        integrated_stretching_difference=stretching_difference,
        integrated_viscous_difference=viscous_difference,
        residual=residual,
        relative_residual=relative_residual,
        arithmetic_reconstruction_relative_error=0.0,
        signed_initial_share=signed_shares[0],
        signed_stretching_share=signed_shares[1],
        signed_viscous_share=signed_shares[2],
        absolute_initial_share=absolute_shares[0],
        absolute_stretching_share=absolute_shares[1],
        absolute_viscous_share=absolute_shares[2],
        paired_balance_passed=relative_residual <= BALANCE_TOLERANCE,
        arithmetic_reconstruction_passed=True,
        passed=relative_residual <= BALANCE_TOLERANCE,
    )


def run_g2_trajectory_depletion_diagnostics() -> G2TrajectoryDepletionResult:
    fixed_execution = reconnaissance._run_g2_fixed_field_reevaluation_execution()
    source_result_sha256 = reconnaissance._require_fixed_field_source_preflight(
        fixed_execution.source_reconnaissance_execution
    )
    reconnaissance._require_fixed_field_transfer_preflight(fixed_execution.transfers)
    fixed_result_sha256 = sha256(
        fixed_execution.result.model_dump_json().encode("utf-8")
    ).hexdigest()
    if fixed_result_sha256 != SOURCE_FIXED_FIELD_RESULT_SHA256:
        raise RuntimeError("G2 fixed-field result identity changed before trajectory integration")
    initial_preflight, initial_state = _raw_transferred_field_preflight(
        "initial_optimizer_field",
        fixed_execution.transfers[0].transferred_field,
    )
    fifth_preflight, fifth_state = _raw_transferred_field_preflight(
        "accepted_iteration_5_field",
        fixed_execution.transfers[1].transferred_field,
    )
    initial = _integrate_trajectory("initial_optimizer_field", initial_state)
    fifth = _integrate_trajectory("accepted_iteration_5_field", fifth_state)
    decomposition = _build_decomposition(initial, fifth)
    pointwise_passed = all(
        sample.passed for trajectory in (initial, fifth) for sample in trajectory.samples
    )
    integrated_balances_passed = initial.balance.passed and fifth.balance.passed
    passed = pointwise_passed and integrated_balances_passed and decomposition.passed
    gate_decision = G2TrajectoryGateDecision(
        preflight_passed=True,
        pointwise_passed=pointwise_passed,
        integrated_balances_passed=integrated_balances_passed,
        decomposition_passed=decomposition.passed,
        passed=passed,
    )
    return G2TrajectoryDepletionResult(
        run_id="g2-trajectory-depletion-diagnostics-v1",
        scope=G2TrajectoryScope(
            mode="nonproduction",
            evidence_tier="E1",
            persistence="in_memory_only",
            clay_door="none",
            scientific_ceiling="finite_dimensional_diagnostic_evidence_only",
        ),
        truth_boundary=G2TrajectoryTruthBoundary(
            diagnostics_are_grid_resolved_collocation_quantities=True,
            signed_cubic_stretching_is_spectrally_exact=True,
            absolute_stretching_and_strain_maximum_are_collocation_only=True,
            fields_are_cascade_generations=False,
            eta_tau_sigma="undefined",
            causal_depletion_proof=False,
            continuum_conclusion=False,
            clay_conclusion=False,
            diagnostic_terms_have_independent_refinement=False,
            mechanism_promotion=False,
        ),
        thresholds=G2TrajectoryGateThresholds(
            structure_relative=STRUCTURE_TOLERANCE,
            pointwise_identity_relative=POINTWISE_IDENTITY_TOLERANCE,
            chi_relative=CHI_TOLERANCE,
            integrated_balance_relative=BALANCE_TOLERANCE,
            decomposition_relative=DECOMPOSITION_TOLERANCE,
            cfl_ceiling=CFL_CEILING,
            lu_doering_ceiling=LU_DOERING_CEILING,
        ),
        source_reconnaissance_result_sha256=source_result_sha256,
        source_fixed_field_result_sha256=fixed_result_sha256,
        config=reconnaissance.frozen_g2_temporal_reevaluation_config(),
        maximum_complete_ball_mode=MAXIMUM_COMPLETE_BALL_MODE,
        lu_doering_convention=(
            "domain=[0,1)^3;E=one_half_vorticity_l2_squared;constant=27/(8*pi^4*nu^3)"
        ),
        raw_field_preflights=(initial_preflight, fifth_preflight),
        trajectories=(initial, fifth),
        decomposition=decomposition,
        gate_decision=gate_decision,
        status="passed" if passed else "failed",
        passed=passed,
    )
