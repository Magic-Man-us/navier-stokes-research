from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence

from ns_persistence.models import (
    FixedBandwidthRefinement,
    IncreasingBandwidthRefinement,
    ViabilityCliArguments,
    ViabilityExperimentConfig,
)
from ns_persistence.optimizers import run_viability_experiment
from ns_persistence.types import ExitCode

DEFAULT_GRID_SIZES = (12, 16)
DEFAULT_FIXED_BANDWIDTH = 2
DEFAULT_INCREASING_BANDWIDTHS = (2, 4)
DEFAULT_VISCOSITY = 0.01
DEFAULT_SIDE_LENGTH = 6.283185307179586
DEFAULT_SEED = 871
DEFAULT_ENERGY_CAP = 100.0
DEFAULT_CANDIDATE_COUNT = 4
DEFAULT_ABSOLUTE_TOLERANCE = 1.0e-10
DEFAULT_RELATIVE_TOLERANCE = 1.0e-10


def _argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Run deterministic fixed- and increasing-bandwidth viability searches."
    )
    parser.add_argument("--grid-sizes", nargs="+", type=int, default=DEFAULT_GRID_SIZES)
    parser.add_argument("--fixed-bandwidth", type=int, default=DEFAULT_FIXED_BANDWIDTH)
    parser.add_argument(
        "--increasing-bandwidths",
        nargs="+",
        type=int,
        default=DEFAULT_INCREASING_BANDWIDTHS,
    )
    parser.add_argument("--viscosity", type=float, default=DEFAULT_VISCOSITY)
    parser.add_argument("--side-length", type=float, default=DEFAULT_SIDE_LENGTH)
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    parser.add_argument("--energy-cap", type=float, default=DEFAULT_ENERGY_CAP)
    parser.add_argument("--candidate-count", type=int, default=DEFAULT_CANDIDATE_COUNT)
    parser.add_argument(
        "--absolute-tolerance",
        type=float,
        default=DEFAULT_ABSOLUTE_TOLERANCE,
    )
    parser.add_argument(
        "--relative-tolerance",
        type=float,
        default=DEFAULT_RELATIVE_TOLERANCE,
    )
    return parser


def _experiment_config(arguments: ViabilityCliArguments) -> ViabilityExperimentConfig:
    fixed_bandwidth = FixedBandwidthRefinement(
        grid_sizes=arguments.grid_sizes,
        active_bandwidth=arguments.fixed_bandwidth,
    )
    increasing_bandwidth = IncreasingBandwidthRefinement(
        grid_sizes=arguments.grid_sizes,
        active_bandwidths=arguments.increasing_bandwidths,
    )
    return ViabilityExperimentConfig(
        viscosity=arguments.viscosity,
        side_length=arguments.side_length,
        seed=arguments.seed,
        energy_cap=arguments.energy_cap,
        candidate_count=arguments.candidate_count,
        absolute_tolerance=arguments.absolute_tolerance,
        relative_tolerance=arguments.relative_tolerance,
        fixed_bandwidth=fixed_bandwidth,
        increasing_bandwidth=increasing_bandwidth,
    )


def main(argv: Sequence[str] | None = None) -> ExitCode:
    namespace = _argument_parser().parse_args(argv)
    arguments = ViabilityCliArguments.model_validate(namespace, from_attributes=True)
    result = run_viability_experiment(_experiment_config(arguments))
    sys.stdout.write(result.model_dump_json())
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
