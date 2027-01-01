from __future__ import annotations

from decimal import Decimal
from enum import StrEnum
from fractions import Fraction
from math import tau
from typing import Annotated, Literal

import numpy as np
import numpy.typing as npt
from pydantic import AfterValidator, Field, Strict


def _require_even(value: int) -> int:
    if value % 2:
        raise ValueError("grid size must be even")
    return value


GridSize = Annotated[
    int,
    Strict(),
    Field(ge=6, description="Even number of collocation points along each cube axis"),
    AfterValidator(_require_even),
]
Viscosity = Annotated[float, Strict(), Field(gt=0.0, description="Kinematic viscosity")]
SideLength = Annotated[
    float,
    Strict(),
    Field(gt=0.0, description="Periodic cube side length"),
]
RandomSeed = Annotated[int, Strict(), Field(ge=0, description="Deterministic random seed")]
ActiveBandwidth = Annotated[
    int,
    Strict(),
    Field(ge=1, description="Largest active integer Fourier mode magnitude"),
]
TriadDilation = Annotated[
    int,
    Strict(),
    Field(ge=1, description="Positive integer spatial dilation of a Fourier triad"),
]
LatticeRank = Annotated[
    int,
    Strict(),
    Field(ge=0, le=3, description="Rank of an integer Fourier-mode lattice in Z^3"),
]
RotatedPlanarFlag = Annotated[
    bool,
    Strict(),
    Field(description="Whether a Fourier support generates a lattice of rank at most two"),
]
TriadClosureFlag = Annotated[
    bool,
    Strict(),
    Field(description="Whether three integer Fourier modes sum to zero"),
]
ModeNetworkConnectedFlag = Annotated[
    bool,
    Strict(),
    Field(description="Whether every triad is linked through conjugate representative modes"),
]
CommonIntegerNormalFlag = Annotated[
    bool,
    Strict(),
    Field(description="Whether every mode in a Fourier support has a common integer normal"),
]
PhaseRadians = Annotated[
    float,
    Strict(),
    Field(
        ge=0.0,
        lt=tau,
        allow_inf_nan=False,
        description="Deterministic Fourier-mode phase in radians",
    ),
]
ModalEnergyShare = Annotated[
    float,
    Strict(),
    Field(
        gt=0.0,
        le=1.0,
        allow_inf_nan=False,
        description="Fraction of unit kinetic energy assigned to one signed mode pair",
    ),
]
GenuinelyThreeDimensionalEnergyFraction = Annotated[
    float,
    Strict(),
    Field(
        ge=0.05,
        lt=1.0,
        allow_inf_nan=False,
        description="Unit-energy fraction outside the first triad's rank-two lattice",
    ),
]
NewModeEnergyShare = Annotated[
    float,
    Strict(),
    Field(
        gt=0.0,
        lt=1.0,
        allow_inf_nan=False,
        description="Share of genuinely three-dimensional energy assigned to the vertical mode",
    ),
]
MINIMUM_GENUINELY_3D_ENERGY_FRACTION: GenuinelyThreeDimensionalEnergyFraction = 0.05
AbsoluteTolerance = Annotated[
    float,
    Strict(),
    Field(gt=0.0, description="Absolute numerical acceptance tolerance"),
]
RelativeTolerance = Annotated[
    float,
    Strict(),
    Field(gt=0.0, description="Relative numerical acceptance tolerance"),
]
InvariantError = Annotated[
    float,
    Strict(),
    Field(ge=0.0, description="Measured non-negative invariant error"),
]
EnergyInnerProduct = Annotated[
    float,
    Strict(),
    Field(description="Volume-integrated Fourier-space velocity inner product"),
]
InvariantPassedFlag = Annotated[
    bool,
    Strict(),
    Field(description="Whether every declared numerical invariant passed"),
]
KineticEnergy = Annotated[
    float,
    Strict(),
    Field(ge=0.0, allow_inf_nan=False, description="Volume-integrated kinetic energy"),
]
Enstrophy = Annotated[
    float,
    Strict(),
    Field(gt=0.0, allow_inf_nan=False, description="Volume-integrated enstrophy"),
]
EnstrophyProduction = Annotated[
    float,
    Strict(),
    Field(allow_inf_nan=False, description="First time derivative of enstrophy"),
]
SecondEnstrophyDerivative = Annotated[
    float,
    Strict(),
    Field(allow_inf_nan=False, description="Second time derivative of enstrophy"),
]
CriticalEfficiency = Annotated[
    float,
    Strict(),
    Field(allow_inf_nan=False, description="Scale-critical enstrophy production efficiency"),
]
CriticalEfficiencyDerivative = Annotated[
    float,
    Strict(),
    Field(allow_inf_nan=False, description="Time derivative of critical efficiency"),
]
PositiveCriticalEfficiency = Annotated[
    float,
    Strict(),
    Field(gt=0.0, allow_inf_nan=False, description="Strictly positive critical efficiency"),
]
CumulativeCriticalEfficiency = Annotated[
    float,
    Strict(),
    Field(
        allow_inf_nan=False,
        description="Time-integrated critical efficiency determined by endpoint enstrophy",
    ),
]
EnstrophyWeightedCriticalEfficiency = Annotated[
    float,
    Strict(),
    Field(
        allow_inf_nan=False,
        description="Enstrophy-weighted time integral of critical efficiency",
    ),
]
PositiveTime = Annotated[
    float,
    Strict(),
    Field(gt=0.0, allow_inf_nan=False, description="Strictly positive physical time"),
]
RayAmplitude = Annotated[
    float,
    Strict(),
    Field(gt=0.0, allow_inf_nan=False, description="Positive amplitude along a Fourier ray"),
]
RayPolynomialCoefficient = Annotated[
    float,
    Strict(),
    Field(allow_inf_nan=False, description="Finite analytic amplitude-ray coefficient"),
]
PositiveRayPolynomialCoefficient = Annotated[
    float,
    Strict(),
    Field(
        gt=0.0,
        allow_inf_nan=False,
        description="Positive analytic amplitude-ray coefficient",
    ),
]
EnergyCap = Annotated[
    float,
    Strict(),
    Field(gt=0.0, allow_inf_nan=False, description="Maximum admissible kinetic energy"),
]
CandidateCount = Annotated[
    int,
    Strict(),
    Field(ge=1, description="Number of deterministic search candidates"),
]
CandidateIndex = Annotated[
    int,
    Strict(),
    Field(ge=0, description="Zero-based deterministic candidate index"),
]
ExitCode = Annotated[
    int,
    Strict(),
    Field(ge=0, le=255, description="Process exit status"),
]
FeasibleFlag = Annotated[
    bool,
    Strict(),
    Field(description="Whether the search found a candidate satisfying every constraint"),
]
GridSchedule = Annotated[
    tuple[GridSize, ...],
    Field(min_length=1, description="Ordered refinement grid sizes"),
]
BandwidthSchedule = Annotated[
    tuple[ActiveBandwidth, ...],
    Field(min_length=1, description="Ordered active Fourier bandwidths"),
]

PhysicalVelocityField = npt.NDArray[np.float64]
FourierVelocityField = npt.NDArray[np.complex128]
FourierVelocityCoefficient = npt.NDArray[np.complex128]
WaveNumberField = npt.NDArray[np.float64]
DealiasMask = npt.NDArray[np.bool_]
VelocityShape = tuple[int, int, int, int]
FourierMode = tuple[int, int, int]
FourierSupport = tuple[FourierMode, ...]
FourierTriad = tuple[FourierMode, FourierMode, FourierMode]
PrimitiveIntegerNormal = FourierMode
GaussianRationalCoefficient = tuple[Fraction, Fraction]
ExactGaussianFourierVector = tuple[
    GaussianRationalCoefficient,
    GaussianRationalCoefficient,
    GaussianRationalCoefficient,
]
ExactGaussianFourierField = dict[FourierMode, ExactGaussianFourierVector]
Sha256Digest = Annotated[
    str,
    Field(pattern=r"^[0-9a-f]{64}$", description="Lowercase SHA-256 digest"),
]
PositiveInteger = Annotated[
    int,
    Strict(),
    Field(gt=0, description="Strictly positive exact count"),
]
PositiveExactRational = Annotated[
    Fraction,
    Field(gt=0, description="Strictly positive exact rational"),
]
WordShell = Annotated[
    int,
    Strict(),
    Field(ge=1, description="Minimum horizontal launch-word shell"),
]
CenterVerticalGrade = Annotated[
    int,
    Strict(),
    Field(ge=-2, le=2, description="Retained B125 center vertical grade"),
]
ExteriorVerticalGrade = Annotated[
    int,
    Strict(),
    Field(ge=-4, le=4, description="Quadratic B125 exterior-source vertical grade"),
]
ModeNetworkTriads = Annotated[
    tuple[FourierTriad, ...],
    Field(min_length=2, description="Triad hyperedges in a connected Fourier-mode network"),
]
HelicityEigenvalue = Literal[-1, 1]
ExactRational = Annotated[
    Fraction,
    Field(description="Exact rational endpoint in a continuum certificate"),
]


def _require_ordered_rational_interval(
    value: tuple[Fraction, Fraction],
) -> tuple[Fraction, Fraction]:
    if value[0] > value[1]:
        raise ValueError("rational interval bounds must be ordered")
    return value


RationalIntervalBounds = Annotated[
    tuple[ExactRational, ExactRational],
    Field(description="Ordered exact lower and upper bounds for a real interval"),
    AfterValidator(_require_ordered_rational_interval),
]
ExactComplexInterval = tuple[RationalIntervalBounds, RationalIntervalBounds]
ExactVectorInterval = tuple[
    ExactComplexInterval,
    ExactComplexInterval,
    ExactComplexInterval,
]
ExactSparseFourierField = dict[FourierMode, ExactVectorInterval]
HomogeneousSobolevOrder = Annotated[
    int,
    Strict(),
    Field(ge=0, description="Order of a homogeneous Sobolev norm"),
]
OrderedModePairCount = Annotated[
    int,
    Strict(),
    Field(ge=0, description="Number of ordered Fourier-mode pairs evaluated exactly"),
]
InteractionRowCount = Annotated[
    int,
    Strict(),
    Field(ge=0, description="Number of exact Fourier interaction rows"),
]
FourierHeatRate = Annotated[
    int,
    Strict(),
    Field(ge=0, description="Exact nonnegative Fourier heat rate"),
]
HeatPhaseMismatch = Annotated[
    int,
    Strict(),
    Field(description="Signed exact mismatch between output and input heat rates"),
]
VerticalFourierGrade = Annotated[
    int,
    Strict(),
    Field(description="Signed vertical Fourier mode coordinate"),
]
SymbolicTimeDegree = Annotated[
    int,
    Strict(),
    Field(ge=0, description="Polynomial degree in an exponential-time Fourier row"),
]
ExactSymbolicHeatKey = tuple[FourierMode, FourierHeatRate, SymbolicTimeDegree]
ExactSymbolicHeatField = dict[ExactSymbolicHeatKey, ExactGaussianFourierVector]


def _require_ordered_decimal_interval(
    value: tuple[Decimal, Decimal],
) -> tuple[Decimal, Decimal]:
    if value[0] > value[1]:
        raise ValueError("decimal interval bounds must be ordered")
    return value


DirectedDecimalInterval = Annotated[
    tuple[Decimal, Decimal],
    Field(description="Outward-rounded lower and upper Decimal bounds"),
    AfterValidator(_require_ordered_decimal_interval),
]
DirectedFourierComponentIntervals = tuple[
    DirectedDecimalInterval,
    DirectedDecimalInterval,
    DirectedDecimalInterval,
    DirectedDecimalInterval,
    DirectedDecimalInterval,
    DirectedDecimalInterval,
]


class EvidenceTier(StrEnum):
    INFRASTRUCTURE = "infrastructure"
    NULL_RESULT = "null_result"
    LEAD = "lead"
    COMPUTATIONAL_BREAKTHROUGH = "computational_breakthrough"


class RefinementMode(StrEnum):
    FIXED_BANDWIDTH = "fixed_bandwidth"
    INCREASING_BANDWIDTH = "increasing_bandwidth"


class HelicitySign(StrEnum):
    POSITIVE = "+"
    NEGATIVE = "-"
