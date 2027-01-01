from __future__ import annotations

from ns_persistence import _numerical_bootstrap as _numerical_bootstrap
from ns_persistence.diagnostics import (
    CriticalEfficiencyArithmeticError,
    ZeroEnstrophyError,
    compute_critical_efficiency_diagnostics,
    cumulative_critical_efficiency,
    derive_amplitude_ray_coefficients,
    enstrophy_weighted_critical_efficiency,
    evaluate_amplitude_ray_diagnostics,
    monotone_efficiency_crossing_time,
)
from ns_persistence.mode_networks import (
    minimal_connected_rank_three_family,
    normalized_mode_network_hat,
)
from ns_persistence.models import (
    AmplitudeRayCoefficients,
    AmplitudeRayOptimum,
    ConnectedModeNetwork,
    CriticalEfficiencyDiagnostics,
    FixedBandwidthFrontierRow,
    FixedBandwidthRefinement,
    HelicalModeSpec,
    IncreasingBandwidthFrontierRow,
    IncreasingBandwidthRefinement,
    ModeNetworkFamily,
    ModeNetworkParameters,
    SpectralInvariantResult,
    SpectralRunConfig,
    ViabilityCandidate,
    ViabilityCliArguments,
    ViabilityExperimentConfig,
    ViabilityExperimentResult,
    ViabilitySearchConfig,
)
from ns_persistence.optimizers import (
    generate_candidate_velocity_hat,
    optimize_amplitude_ray,
    optimize_candidate_on_ray,
    run_viability_experiment,
)
from ns_persistence.spectral import SpectralOperators
from ns_persistence.triads import normalized_heterochiral_triad_hat

__all__ = [
    "AmplitudeRayCoefficients",
    "AmplitudeRayOptimum",
    "ConnectedModeNetwork",
    "CriticalEfficiencyArithmeticError",
    "CriticalEfficiencyDiagnostics",
    "FixedBandwidthFrontierRow",
    "FixedBandwidthRefinement",
    "HelicalModeSpec",
    "IncreasingBandwidthFrontierRow",
    "IncreasingBandwidthRefinement",
    "ModeNetworkFamily",
    "ModeNetworkParameters",
    "SpectralInvariantResult",
    "SpectralOperators",
    "SpectralRunConfig",
    "ViabilityCandidate",
    "ViabilityCliArguments",
    "ViabilityExperimentConfig",
    "ViabilityExperimentResult",
    "ViabilitySearchConfig",
    "ZeroEnstrophyError",
    "compute_critical_efficiency_diagnostics",
    "cumulative_critical_efficiency",
    "derive_amplitude_ray_coefficients",
    "enstrophy_weighted_critical_efficiency",
    "evaluate_amplitude_ray_diagnostics",
    "generate_candidate_velocity_hat",
    "minimal_connected_rank_three_family",
    "monotone_efficiency_crossing_time",
    "normalized_heterochiral_triad_hat",
    "normalized_mode_network_hat",
    "optimize_amplitude_ray",
    "optimize_candidate_on_ray",
    "run_viability_experiment",
]
