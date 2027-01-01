from __future__ import annotations

from collections.abc import Callable
from datetime import datetime
from decimal import Decimal
from enum import StrEnum
from fractions import Fraction
from math import tau
from pathlib import Path, PurePosixPath
from typing import Annotated, Literal

import numpy as np
import numpy.typing as npt
from pydantic import AfterValidator, BeforeValidator, Field, Strict, ValidationInfo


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
NonnegativeViscosity = Annotated[
    float,
    Strict(),
    Field(ge=0.0, allow_inf_nan=False, description="Nonnegative G1 kinematic viscosity"),
]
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
DerivativeRelativeError = Annotated[
    float,
    Strict(),
    Field(
        ge=0.0,
        allow_inf_nan=False,
        description="Relative error in a Gate 8A directional derivative comparison",
    ),
]
DerivativeMagnitude = Annotated[
    float,
    Strict(),
    Field(
        ge=0.0,
        allow_inf_nan=False,
        description="Absolute magnitude of a Gate 8A directional derivative",
    ),
]
TerminalEnstrophyDerivative = Annotated[
    float,
    Strict(),
    Field(allow_inf_nan=False, description="Signed terminal-enstrophy directional derivative"),
]
FiniteDifferenceEpsilon = Annotated[
    float,
    Strict(),
    Field(gt=0.0, allow_inf_nan=False, description="Positive centered-difference perturbation"),
]
NumericalMargin = Annotated[
    float,
    Strict(),
    Field(allow_inf_nan=False, description="Signed distance from a frozen numerical gate"),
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
MeasuredEnstrophy = Annotated[
    float,
    Strict(),
    Field(
        ge=0.0,
        allow_inf_nan=False,
        description="Measured volume-integrated enstrophy, including a scientific zero",
    ),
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
FinalTime = Annotated[
    float,
    Strict(),
    Field(gt=0.0, allow_inf_nan=False, description="Fixed integration horizon"),
]
TimeStep = Annotated[
    float,
    Strict(),
    Field(gt=0.0, allow_inf_nan=False, description="Fixed integration timestep"),
]
IntegrationStepCount = Annotated[
    int,
    Strict(),
    Field(gt=0, description="Number of accepted fixed integration steps"),
]
SavedPrefixStride = Annotated[
    int,
    Strict(),
    Field(gt=0, description="Accepted-step stride between durable G1 states"),
]
StepIndex = Annotated[
    int,
    Strict(),
    Field(ge=0, description="Accepted fixed-step index"),
]
PhysicalTime = Annotated[
    float,
    Strict(),
    Field(ge=0.0, allow_inf_nan=False, description="Physical trajectory time"),
]
DiagnosticValue = Annotated[
    float,
    Strict(),
    Field(allow_inf_nan=False, description="Finite scalar trajectory diagnostic"),
]
DiagnosticSeries = tuple[DiagnosticValue, ...]
DiagnosticIntegral = Annotated[
    float,
    Strict(),
    Field(allow_inf_nan=False, description="Composite-Simpson diagnostic integral"),
]
DiagnosticIntegralSeries = tuple[DiagnosticIntegral, ...]
Helicity = Annotated[
    float,
    Strict(),
    Field(allow_inf_nan=False, description="Volume-integrated velocity-vorticity helicity"),
]
Palinstrophy = Annotated[
    float,
    Strict(),
    Field(ge=0.0, allow_inf_nan=False, description="Volume-integrated vorticity-gradient norm"),
]
VortexStretching = Annotated[
    float,
    Strict(),
    Field(allow_inf_nan=False, description="Volume-integrated vortex-stretching production"),
]
KineticEnergyDerivative = Annotated[
    float,
    Strict(),
    Field(allow_inf_nan=False, description="Time derivative of volume-integrated kinetic energy"),
]
CflNumber = Annotated[
    float,
    Strict(),
    Field(ge=0.0, allow_inf_nan=False, description="Maximum frozen-step advective CFL number"),
]
LuDoeringRatio = Annotated[
    float,
    Strict(),
    Field(allow_inf_nan=False, description="Enstrophy production divided by the frozen bound"),
]
EnstrophyShellFraction = Annotated[
    float,
    Strict(),
    Field(ge=0.0, le=1.0, allow_inf_nan=False, description="Enstrophy share in a named shell"),
]
BudgetResidual = Annotated[
    float,
    Strict(),
    Field(ge=0.0, allow_inf_nan=False, description="Normalized integrated budget residual"),
]
QuadratureEnstrophy = Annotated[
    float,
    Strict(),
    Field(ge=0.0, allow_inf_nan=False, description="Time-integrated enstrophy"),
]
QuadratureStretching = Annotated[
    float,
    Strict(),
    Field(allow_inf_nan=False, description="Time-integrated vortex stretching"),
]
QuadraturePalinstrophy = Annotated[
    float,
    Strict(),
    Field(ge=0.0, allow_inf_nan=False, description="Time-integrated palinstrophy"),
]
RefinementDifference = Annotated[
    float,
    Strict(),
    Field(ge=0.0, allow_inf_nan=False, description="Absolute refinement difference"),
]
ObservedOrder = Annotated[
    float,
    Strict(),
    Field(allow_inf_nan=False, description="Observed base-two convergence order"),
]
WallTimeSeconds = Annotated[
    float,
    Strict(),
    Field(ge=0.0, allow_inf_nan=False, description="Measured wall-clock runtime in seconds"),
]
GateThreshold = Annotated[
    float,
    Strict(),
    Field(gt=0.0, allow_inf_nan=False, description="Frozen positive G1 gate threshold"),
]
G2SemanticReportReplayRelativeTolerance = Annotated[
    float,
    Strict(),
    Field(
        gt=0.0,
        allow_inf_nan=False,
        description="Relative tolerance used only to compare reconstructed Gate 8A reports",
    ),
]
G2RawScientificGateStabilityRelativeRadius = Annotated[
    float,
    Strict(),
    Field(
        gt=0.0,
        allow_inf_nan=False,
        description="Relative radius used only for Gate 8A raw scientific intervals",
    ),
]
DivergenceNumeratorNorm = Annotated[
    float,
    Strict(),
    Field(
        ge=0.0,
        allow_inf_nan=False,
        description="Fourier L2 norm of the divergence symbol applied to a Gate 8A field",
    ),
]
DivergenceDenominatorNorm = Annotated[
    float,
    Strict(),
    Field(
        ge=0.0,
        allow_inf_nan=False,
        description="Fourier L2 norm of modal wave magnitude times every field component",
    ),
]
G2LedgerRowId = Annotated[
    str,
    Strict(),
    Field(
        min_length=1,
        pattern=r"^[a-z0-9_.:-]+$",
        description="Canonical Gate 8A ledger row identity",
    ),
]
G2LedgerRowValue = Annotated[
    Literal["true", "false", "passed", "failed"],
    Field(description="Canonical Gate 8A ledger row value"),
]
G2LedgerRowMargin = Annotated[
    float,
    Strict(),
    Field(allow_inf_nan=False, description="Numerical margin rendered in a Gate 8A ledger row"),
]
G2AdjointRawScalar = Annotated[
    float,
    Strict(),
    Field(allow_inf_nan=False, description="Finite raw Gate 8B scientific scalar"),
]
G2AdjointNonnegativeScalar = Annotated[
    float,
    Strict(),
    Field(ge=0.0, allow_inf_nan=False, description="Finite nonnegative Gate 8B scalar"),
]
G2AdjointPositiveScalar = Annotated[
    float,
    Strict(),
    Field(gt=0.0, allow_inf_nan=False, description="Finite positive Gate 8B scalar"),
]
G2AdjointNorm = Annotated[
    float,
    Strict(),
    Field(ge=0.0, allow_inf_nan=False, description="Nonnegative real-inner-product field norm"),
]
G2AdjointRelativeError = Annotated[
    float,
    Strict(),
    Field(ge=0.0, allow_inf_nan=False, description="Normalized Gate 8B comparison error"),
]
G2AdjointNondegeneracy = Annotated[
    float,
    Strict(),
    Field(ge=0.0, allow_inf_nan=False, description="Normalized Gate 8B pairing magnitude"),
]
G2AdjointGramSeparation = Annotated[
    float,
    Strict(),
    Field(
        allow_inf_nan=False,
        description="Finite Gram separation retained for the Gate 8B fixture gate",
    ),
]
G2AdjointLengthScale = Annotated[
    float,
    Strict(),
    Field(ge=0.0, allow_inf_nan=False, description="Frozen H1 Riesz length scale"),
]
G2OptimizerDiagnosticLengthScale = Annotated[
    float,
    Strict(),
    Field(
        ge=0.0,
        allow_inf_nan=False,
        description="Nonnegative H1 length used by optimizer-mechanics diagnostics",
    ),
]
G2OptimizerProductionLengthScale = Annotated[
    float,
    Strict(),
    Field(
        gt=0.0,
        allow_inf_nan=False,
        description="Strictly positive H1 length required by optimizer ascent",
    ),
]
G2OptimizerTargetEnstrophy = Annotated[
    float,
    Strict(),
    Field(
        gt=0.0,
        allow_inf_nan=False,
        description="Positive fixed-enstrophy manifold target",
    ),
]
G2OptimizerRelativeTolerance = Annotated[
    float,
    Strict(),
    Field(
        gt=0.0,
        allow_inf_nan=False,
        description="Positive relative tolerance for optimizer-mechanics validation",
    ),
]
G2OptimizerRelativeError = Annotated[
    float,
    Strict(),
    Field(
        ge=0.0,
        allow_inf_nan=False,
        description="Finite relative error measured by optimizer-mechanics validation",
    ),
]
G2OptimizerRawScalar = Annotated[
    float,
    Strict(),
    Field(
        allow_inf_nan=False,
        description="Finite scalar used by optimizer-mechanics identities",
    ),
]


def require_g2_optimizer_structure_tolerance(
    value: G2OptimizerRawScalar,
) -> G2OptimizerRawScalar:
    if value != 1.0e-12:
        raise ValueError("optimizer structure tolerance must equal 1e-12")
    return value


def _require_g2_optimizer_transfer_enstrophy_tolerance(
    value: G2OptimizerRawScalar,
) -> G2OptimizerRawScalar:
    if value != 1.0e-14:
        raise ValueError("optimizer transfer enstrophy tolerance must equal 1e-14")
    return value


G2OptimizerStructureTolerance = Annotated[
    float,
    Strict(),
    Field(gt=0.0, allow_inf_nan=False),
    AfterValidator(require_g2_optimizer_structure_tolerance),
]
G2OptimizerTransferEnstrophyTolerance = Annotated[
    float,
    Strict(),
    Field(gt=0.0, allow_inf_nan=False),
    AfterValidator(_require_g2_optimizer_transfer_enstrophy_tolerance),
]
G2CheckpointStride = Annotated[
    int,
    Strict(),
    Field(gt=0, description="Positive segment-checkpoint stride"),
]
G2Binary64RatioTerm = Annotated[
    int,
    Strict(),
    Field(gt=0, description="Positive term in an exact binary64 integer ratio"),
]
G2CheckpointCount = Annotated[
    int,
    Strict(),
    Field(ge=2, description="Number of scheduled segment checkpoints"),
]
G2TrajectoryCallCount = Annotated[
    int,
    Strict(),
    Field(ge=0, description="Consumed lowest-boundary trajectory call count"),
]
G2TransformCount = Annotated[
    int,
    Strict(),
    Field(ge=0, description="Observed or expected spectral transform count"),
]
G2AllocationCount = Annotated[
    int,
    Strict(),
    Field(ge=0, description="Registered retained-payload allocation count"),
]
G2HistoricalByteCount = Annotated[
    int,
    Strict(),
    Field(ge=0, description="Registered resident historical payload bytes"),
]
G2MemoryAddress = Annotated[
    int,
    Strict(),
    Field(ge=0, description="Process-local address delimiting a registered backing span"),
]
G2BufferByteOffset = Annotated[
    int,
    Strict(),
    Field(ge=0, description="Zero-based byte offset within a registered backing span"),
]
G2BufferSliceByteLength = Annotated[
    int,
    Strict(),
    Field(gt=0, description="Positive byte length of one registered I/O slice"),
]
G2ResidentSetSizeKiB = Annotated[
    int,
    Strict(),
    Field(ge=0, description="Linux maximum resident-set size measured in KiB"),
]
G2DiskByteCount = Annotated[
    int,
    Strict(),
    Field(ge=0, description="Registered raw checkpoint bytes on disk"),
]
G2ComparisonByteCount = Annotated[
    int,
    Strict(),
    Field(gt=0, description="Positive reusable endpoint-comparison chunk size"),
]
G2ReverseStepCount = Annotated[
    int,
    Strict(),
    Field(ge=0, description="Completed reverse-step count"),
]
G2CompletedStepCount = Annotated[
    int,
    Strict(),
    Field(ge=0, description="Completed forward or regenerated trajectory step count"),
]
G2ScratchInventoryCount = Annotated[
    int,
    Strict(),
    Field(ge=0, description="Exact number of paths in a scratch inventory"),
]
G2ScratchComponentIndex = Annotated[
    int,
    Strict(),
    Field(ge=0, description="Zero-based component index in one retained pathname walk"),
]
G2ScratchDeviceId = Annotated[
    int,
    Strict(),
    Field(ge=0, description="Device identity observed from one retained directory descriptor"),
]
G2ScratchInode = Annotated[
    int,
    Strict(),
    Field(gt=0, description="Inode identity observed from one retained directory descriptor"),
]
G2CheckpointOrdinal = Annotated[
    int,
    Strict(),
    Field(ge=0, description="Zero-based position in a checkpoint schedule"),
]
G2SegmentOrdinal = Annotated[
    int,
    Strict(),
    Field(ge=0, description="Zero-based position in the forward checkpoint-segment order"),
]
G2RegenerationOrdinal = Annotated[
    int,
    Strict(),
    Field(ge=0, description="Zero-based regenerated-step position within one segment"),
]
G2ReverseOrdinal = Annotated[
    int,
    Strict(),
    Field(ge=0, description="Zero-based reverse-step execution position within one segment"),
]
G2ReleaseOrdinal = Annotated[
    int,
    Strict(),
    Field(ge=0, description="Zero-based resource-release position within one operation"),
]
G2OperationTraceEventIndex = Annotated[
    int,
    Strict(),
    Field(ge=0, description="Zero-based index of the last completed operation-trace event"),
]
G2DescriptorCloseOrdinal = Annotated[
    int,
    Strict(),
    Field(ge=0, description="Zero-based descriptor-close position within one operation"),
]
G2AliasReleaseOrdinal = Annotated[
    int,
    Strict(),
    Field(ge=0, description="Zero-based alias-release position within one operation"),
]
G2AliasChunkOrdinal = Annotated[
    int,
    Strict(),
    Field(ge=0, description="Zero-based streamed-alias chunk position within one operation"),
]
G2OptimizerFieldId = Annotated[
    str,
    Strict(),
    Field(
        min_length=1,
        pattern=r"^[a-z][a-z0-9_]*$",
        description="Canonical identity of one optimizer Fourier field",
    ),
]


def _require_optimizer_scratch_directory(value: object, info: ValidationInfo) -> Path | str:
    if isinstance(value, str):
        if (
            not value
            or "\0" in value
            or "\\" in value
            or not value.startswith("/")
            or value == "/"
            or value.startswith("//")
            or value.endswith("/")
            or "//" in value
            or any(component in {"", ".", ".."} for component in value.split("/")[1:])
        ):
            raise ValueError("optimizer scratch directory must be absolute canonical POSIX")
        return value if info.mode == "json" else Path(value)
    if isinstance(value, Path):
        rendered = value.as_posix()
        if (
            "\0" in rendered
            or "\\" in rendered
            or not value.is_absolute()
            or rendered == "/"
            or rendered.startswith("//")
            or any(component in {"", ".", ".."} for component in value.parts[1:])
        ):
            raise ValueError("optimizer scratch directory must be absolute canonical POSIX")
        return value
    raise ValueError("optimizer scratch directory must be a POSIX path")


G2OptimizerScratchDirectory = Annotated[
    Path,
    BeforeValidator(_require_optimizer_scratch_directory),
]
G2AdjointGateId = Annotated[
    str,
    Strict(),
    Field(
        min_length=1,
        pattern=r"^[a-z0-9_.:+-]+$",
        description="Canonical Gate 8B scientific gate identity",
    ),
]
G2AdjointStructureId = Annotated[
    str,
    Strict(),
    Field(
        min_length=1,
        pattern=r"^[a-z0-9_.:+-]+$",
        description="Canonical Gate 8B structural occurrence identity",
    ),
]
G2AdjointDirectionId = Annotated[
    str,
    Strict(),
    Field(
        min_length=1,
        pattern=r"^[a-z][a-z0-9_]*$",
        description="Canonical Gate 8B scientific direction identity",
    ),
]
G2AdjointLedgerRowId = Annotated[
    str,
    Strict(),
    Field(
        min_length=1,
        pattern=r"^[a-z0-9_.:+-]+$",
        description="Canonical Gate 8B ledger row identity",
    ),
]
G2AdjointLedgerValue = Annotated[
    str,
    Strict(),
    Field(min_length=1, description="Canonical serialized Gate 8B ledger value"),
]
G2AdjointRunId = Annotated[
    str,
    Strict(),
    Field(
        min_length=1,
        pattern=r"^[a-z0-9][a-z0-9._-]*$",
        description="Stable Gate 8B run or schedule identity",
    ),
]
G2AdjointFixtureId = Annotated[
    str,
    Strict(),
    Field(
        min_length=1,
        pattern=r"^[a-z][a-z0-9_]*$",
        description="Canonical Gate 8B fixture identity",
    ),
]
G2AdjointSourceId = Annotated[
    str,
    Strict(),
    Field(
        min_length=1,
        pattern=r"^[A-Za-z0-9][A-Za-z0-9:._-]*$",
        description="Canonical Gate 8B source identity",
    ),
]
G2AdjointArchiveMemberName = Annotated[
    str,
    Strict(),
    Field(
        min_length=1,
        pattern=r"^[a-z][a-z0-9_]*$",
        description="Canonical Gate 8B numerical archive member name",
    ),
]
G2AdjointAuthorizationRecordCount = Annotated[
    int,
    Strict(),
    Field(ge=0, description="Reconstructed number of records in a Gate 8B authorization tuple"),
]
G2AdjointGitCommitEpoch = Annotated[
    int,
    Strict(),
    Field(ge=0, description="Decimal committer epoch from the authorized raw Git commit object"),
]
G2AdjointGitObjectId = Annotated[
    str,
    Strict(),
    Field(pattern=r"^[0-9a-f]{40}$", description="Full lowercase Git SHA-1 object identity"),
]
G2AdjointRawTagBytes = Annotated[
    bytes,
    Strict(),
    Field(min_length=1, description="Exact uncompressed bytes of a Gate 8B annotated tag object"),
]
ShellSquaredRadius = Annotated[
    int,
    Strict(),
    Field(gt=0, description="Squared integer radius of a named Fourier shell"),
]
IntervalCount = Annotated[
    int,
    Strict(),
    Field(gt=0, description="Positive count of saved-state intervals"),
]
WorkerCount = Annotated[
    int,
    Strict(),
    Field(gt=0, description="Positive worker count used by a recorded run"),
]
ExecutionCompletedFlag = Annotated[
    bool,
    Strict(),
    Field(description="Whether a numerical execution reached its frozen terminal step"),
]
GatePassedFlag = Annotated[
    bool,
    Strict(),
    Field(description="Whether one frozen G1 gate passed"),
]
NonblankText = Annotated[
    str,
    Strict(),
    Field(min_length=1, description="Nonblank canonical evidence text"),
]
CommandOutput = str
G2GitStatusCode = Literal[" ", "M", "T", "A", "D", "R", "C", "U", "?", "!"]
G2GitStatusPorcelainV1 = Annotated[
    str,
    Strict(),
    Field(description="Exact NUL-delimited Git porcelain-v1 status payload"),
]
G2AdjointGitStatusCode = G2GitStatusCode
G2AdjointGitStatusPorcelainV1 = Annotated[
    str,
    Strict(),
    Field(description="Exact NUL-delimited Gate 8B Git porcelain-v1 status payload"),
]
BinaryContent = bytes
RunId = Annotated[
    str,
    Strict(),
    Field(
        min_length=1,
        pattern=r"^[a-z0-9][a-z0-9._-]*$",
        description="Stable lowercase G1 run identifier",
    ),
]
G2RunId = Annotated[
    str,
    Strict(),
    Field(
        min_length=1,
        pattern=r"^[a-z0-9][a-z0-9._-]*$",
        description="Stable lowercase Gate 8A run identifier",
    ),
]
G2SourceId = Annotated[
    str,
    Strict(),
    Field(
        min_length=1,
        pattern=r"^[A-Za-z0-9][A-Za-z0-9:._-]*$",
        description="Canonical identity of a Gate 8A primary source",
    ),
]
G2FixtureId = Annotated[
    str,
    Strict(),
    Field(
        min_length=1,
        pattern=r"^[a-z][a-z0-9_]*$",
        description="Canonical identity of a deterministic Gate 8A fixture",
    ),
]


def _require_canonical_relative_posix_path(value: str) -> str:
    if value.startswith("/") or "\\" in value:
        raise ValueError("artifact path must be relative canonical POSIX")
    components = value.split("/")
    if any(component in {"", ".", ".."} for component in components):
        raise ValueError("artifact path must not contain empty or traversal components")
    if str(PurePosixPath(value)) != value:
        raise ValueError("artifact path must use canonical POSIX spelling")
    return value


ArtifactPath = Annotated[
    str,
    Strict(),
    Field(min_length=1, description="Canonical repository-relative artifact path"),
    AfterValidator(_require_canonical_relative_posix_path),
]


def _require_absolute_posix_path(value: str) -> str:
    path = PurePosixPath(value)
    if not path.is_absolute() or value.startswith("//") or "\\" in value:
        raise ValueError("path must be absolute canonical POSIX")
    if any(component in {"", ".", ".."} for component in path.parts[1:]):
        raise ValueError("path must not contain empty or traversal components")
    if str(path) != value:
        raise ValueError("path must use canonical POSIX spelling")
    return value


G2AdjointAbsolutePath = Annotated[
    str,
    Strict(),
    Field(min_length=1, description="Canonical absolute POSIX path in Gate 8B authorization"),
    AfterValidator(_require_absolute_posix_path),
]


def _require_git_status_path(value: str) -> str:
    if "\0" in value or value.startswith("/"):
        raise ValueError("Git status path must be repository-relative and NUL-free")
    components = value.split("/")
    if any(component in {"", ".", ".."} for component in components):
        raise ValueError("Git status path must not contain empty or traversal components")
    return value


G2GitStatusPath = Annotated[
    str,
    Strict(),
    Field(min_length=1, description="Exact unquoted repository-relative Git status path"),
    AfterValidator(_require_git_status_path),
]
G2AdjointGitStatusPath = Annotated[
    str,
    Strict(),
    Field(min_length=1, description="Exact unquoted repository-relative Gate 8B status path"),
    AfterValidator(_require_git_status_path),
]
SoftwareVersion = Annotated[
    str,
    Strict(),
    Field(min_length=1, description="Exact runtime or dependency version"),
]
GitRevision = Annotated[
    str,
    Strict(),
    Field(pattern=r"^[0-9a-f]{40}$", description="Full lowercase Git commit identity"),
]


def _require_timezone_aware(value: datetime) -> datetime:
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("provenance timestamp must be timezone-aware")
    return value


AwareTimestamp = Annotated[
    datetime,
    AfterValidator(_require_timezone_aware),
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
FourierModeIndexVector = npt.NDArray[np.int64]
VelocityShape = tuple[int, int, int, int]
FourierFieldStorage = BinaryContent | bytearray | memoryview


FourierFieldByteLength = Annotated[
    int,
    Strict(),
    Field(gt=0, description="Exact serialized Fourier coefficient byte length"),
]


class ImmutableFourierField:
    _coefficient_bytes: BinaryContent
    _shape: VelocityShape
    __slots__ = ("_coefficient_bytes", "_shape")

    def __init__(self, coefficient_bytes: FourierFieldStorage, shape: VelocityShape) -> None:
        immutable_bytes = bytes(coefficient_bytes)
        if (
            not isinstance(shape, tuple)
            or len(shape) != 4
            or any(type(component) is not int for component in shape)
        ):
            raise ValueError("optimizer Fourier field shape must be an exact integer tuple")
        component_count, first, second, third = shape
        if (
            component_count != 3
            or first != second
            or second != third
            or first < 6
            or first % 2 != 0
        ):
            raise ValueError("optimizer Fourier field must have shape (3, N, N, N) for even N >= 6")
        expected_byte_length = component_count * first * second * third * np.dtype("<c16").itemsize
        if len(immutable_bytes) != expected_byte_length:
            raise ValueError("optimizer Fourier field byte length does not match its shape")
        if not np.isfinite(np.frombuffer(immutable_bytes, dtype=np.dtype("<c16"))).all():
            raise ValueError("optimizer Fourier field coefficients must be finite")
        object.__setattr__(self, "_coefficient_bytes", immutable_bytes)
        object.__setattr__(self, "_shape", shape)

    def __setattr__(self, name: NonblankText, value: object) -> None:
        del name, value
        raise TypeError("immutable Fourier snapshot metadata cannot change")

    @property
    def shape(self) -> VelocityShape:
        return self._shape

    @property
    def byte_length(self) -> FourierFieldByteLength:
        return len(self._coefficient_bytes)

    def as_array(self) -> FourierVelocityField:
        return np.frombuffer(self._coefficient_bytes, dtype=np.dtype("<c16")).reshape(self._shape)

    def to_bytes(self) -> BinaryContent:
        return self._coefficient_bytes


def freeze_optimizer_fourier_field(
    value: FourierVelocityField | ImmutableFourierField,
) -> ImmutableFourierField:
    if isinstance(value, ImmutableFourierField):
        return ImmutableFourierField(value.to_bytes(), value.shape)
    if not isinstance(value, np.ndarray):
        raise ValueError("optimizer Fourier field must be a NumPy array")
    if value.dtype.str != "<c16":
        raise ValueError("optimizer Fourier field must use little-endian complex128")
    if (
        value.ndim != 4
        or value.shape[0] != 3
        or value.shape[1] != value.shape[2]
        or value.shape[2] != value.shape[3]
        or value.shape[1] < 6
        or value.shape[1] % 2 != 0
    ):
        raise ValueError("optimizer Fourier field must have shape (3, N, N, N)")
    if not value.flags.c_contiguous:
        raise ValueError("optimizer Fourier field must use C layout")
    if not np.isfinite(value).all():
        raise ValueError("optimizer Fourier field coefficients must be finite")
    coefficient_bytes = value.tobytes(order="C")
    component_count, first, second, third = value.shape
    return ImmutableFourierField(
        coefficient_bytes,
        (component_count, first, second, third),
    )


def _validate_optimizer_fourier_field(value: object) -> ImmutableFourierField:
    if not isinstance(value, (np.ndarray, ImmutableFourierField)):
        raise ValueError("optimizer Fourier field must be a NumPy array")
    return freeze_optimizer_fourier_field(value)


G2OptimizerFourierField = Annotated[
    ImmutableFourierField,
    BeforeValidator(_validate_optimizer_fourier_field),
]
EvidenceArray = npt.NDArray[np.generic]
EvidenceDirectory = Path
ArchiveMemberName = NonblankText
FourierVelocityCoefficient = npt.NDArray[np.complex128]
FourierFieldOperator = Callable[[FourierVelocityField], FourierVelocityField]
FourierTangentOperator = Callable[
    [FourierVelocityField, FourierVelocityField],
    FourierVelocityField,
]
IntegratingFactorPair = tuple[FourierVelocityField, FourierVelocityField]
IntegrationStageFields = tuple[
    FourierVelocityField,
    FourierVelocityField,
    FourierVelocityField,
    FourierVelocityField,
]
IntegrationStepFields = tuple[FourierVelocityField, IntegrationStageFields]
StateTangentPair = tuple[FourierVelocityField, FourierVelocityField]
StateTangentStagePairs = tuple[
    StateTangentPair,
    StateTangentPair,
    StateTangentPair,
    StateTangentPair,
]
StateTangentIntegrationStepFields = tuple[StateTangentPair, StateTangentStagePairs]
StateAdjointPair = tuple[FourierVelocityField, FourierVelocityField]
StateAdjointIntegrationStepFields = tuple[StateAdjointPair, IntegrationStageFields]
WaveNumberField = npt.NDArray[np.float64]
DealiasMask = npt.NDArray[np.bool_]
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


class G1RunKind(StrEnum):
    TAYLOR_GREEN = "taylor_green"
    INVISCID_ORACLE = "inviscid_oracle"


class G2TangentQuantity(StrEnum):
    STATE = "state"
    TANGENT = "tangent"


class G2RunStatus(StrEnum):
    PASSED = "passed"
    FAILED = "failed"
    INFRASTRUCTURE_FAILURE = "infrastructure_failure"


class G2AdjointRunStatus(StrEnum):
    PASSED = "passed"
    FAILED = "failed"
    INFRASTRUCTURE_FAILURE = "infrastructure_failure"


class G2AdjointPairingKind(StrEnum):
    NONLINEAR_TRANSPOSE = "nonlinear_transpose"
    ONE_STEP_TRANSPOSE = "one_step_transpose"
    TRAJECTORY_TRANSPOSE = "trajectory_transpose"
    TERMINAL_ENSTROPHY_TRANSPOSE = "terminal_enstrophy_transpose"


class G2AdjointFiniteDifferenceKind(StrEnum):
    NONLINEAR_TRANSPOSE = "nonlinear_transpose"
    UNCONSTRAINED_OBJECTIVE = "unconstrained_objective"
    MANIFOLD_RAW_DIRECTION = "manifold_raw_direction"
    MANIFOLD_H1_DIRECTION = "manifold_h1_direction"


class G2AdjointProbeRole(StrEnum):
    CONNECTED_RANK_THREE = "connected_rank_three"


class G2AdjointDirectionRole(StrEnum):
    GATE8A_H_RAW = "gate8a_h_raw"
    RETRACTION_D_RAW = "retraction_d_raw"
    RETRACTION_D_M_ELL0 = "retraction_d_m_ell0"
    RETRACTION_D_M_ELL1 = "retraction_d_m_ell1"


class G2AdjointAvailabilityStatus(StrEnum):
    AVAILABLE = "available"
    UNAVAILABLE_EXACT_ZERO = "unavailable_exact_zero"


class G2AdjointAnalyticZeroKind(StrEnum):
    QUADRATURE_DERIVATIVE = "quadrature_derivative"
    CONSTRAINED_GRADIENT = "constrained_gradient"
    RADIAL_RETRACTION_DERIVATIVE = "radial_retraction_derivative"


class G2AdjointFieldIdentityKind(StrEnum):
    UNIT_SHEAR_ADJOINT = "unit_shear_adjoint"
    TANGENT_PROJECTION = "tangent_projection"
    RETRACTION_DERIVATIVE = "retraction_derivative"


class G2AdjointExactTargetKind(StrEnum):
    UNIT_SHEAR_ADJOINT = "unit_shear_adjoint"
    SPARSE_SHEAR_ENSTROPHY = "sparse_shear_enstrophy"
    H1_MULTIPLIER = "h1_multiplier"


class G2AdjointArchiveMemberDisposition(StrEnum):
    PHYSICAL_FIELD = "physical_field"
    RAW_CONTAMINATION = "raw_contamination"


class G2AdjointStructureRole(StrEnum):
    GATE8A_PHYSICAL_FIXTURE = "gate8a_physical_fixture"
    CONNECTED_RANK_THREE_PROBE = "connected_rank_three_probe"
    SPARSE_SHEAR_FIXTURE = "sparse_shear_fixture"
    FORWARD_STATE = "forward_state"
    FORWARD_TANGENT = "forward_tangent"
    ARBITRARY_REVERSE_COVECTOR = "arbitrary_reverse_covector"
    ARBITRARY_RECOMPUTED_TERMINAL = "arbitrary_recomputed_terminal"
    OBJECTIVE_REVERSE_COVECTOR = "objective_reverse_covector"
    OBJECTIVE_RECOMPUTED_TERMINAL = "objective_recomputed_terminal"
    LOCAL_ONE_STEP_TANGENT_TERMINAL = "local_one_step_tangent_terminal"
    LOCAL_ONE_STEP_INITIAL_COVECTOR = "local_one_step_initial_covector"
    SHEAR_FORWARD_STATE = "shear_forward_state"
    SHEAR_FORWARD_TANGENT = "shear_forward_tangent"
    SHEAR_REVERSE_COVECTOR = "shear_reverse_covector"
    SHEAR_RECOMPUTED_TERMINAL = "shear_recomputed_terminal"
    RAW_TANGENT = "raw_tangent"
    RIESZ_GRADIENT = "riesz_gradient"
    RIESZ_NORMAL = "riesz_normal"
    PROJECTED_GRADIENT = "projected_gradient"
    PROJECTED_TANGENT = "projected_tangent"
    NORMALIZED_DIRECTION = "normalized_direction"
    RETRACTION_ENDPOINT = "retraction_endpoint"


class G2AdjointStructureRetentionKind(StrEnum):
    ARCHIVED = "archived"
    REGENERATED_ONLY = "regenerated_only"


class G2AdjointStructureArchiveRole(StrEnum):
    FIXTURES = "fixtures"
    RESULTS = "results"


class G2AdjointTrajectoryEndpointKind(StrEnum):
    INITIAL_GATE8A_STATE = "initial_gate8a_state"
    TERMINAL_STATE = "terminal_state"
    TERMINAL_ARBITRARY_PROBE = "terminal_arbitrary_probe"
    TERMINAL_K_U_M = "terminal_k_u_m"
    INITIAL_COVECTOR = "initial_covector"


class G1RefinementKind(StrEnum):
    TEMPORAL = "temporal"
    SPATIAL = "spatial"


class G1Quantity(StrEnum):
    KINETIC_ENERGY = "kinetic_energy"
    ENSTROPHY = "enstrophy"
    HELICITY = "helicity"


class G1ReplayQuantity(StrEnum):
    KINETIC_ENERGY = "kinetic_energy"
    ENSTROPHY = "enstrophy"
    HELICITY = "helicity"
    PALINSTROPHY = "palinstrophy"
    VORTEX_STRETCHING = "vortex_stretching"
    KINETIC_ENERGY_DERIVATIVE = "kinetic_energy_derivative"
    ENSTROPHY_DERIVATIVE_FOURIER = "enstrophy_derivative_fourier"
    ENSTROPHY_DERIVATIVE_DIRECT = "enstrophy_derivative_direct"
    DIVERGENCE_RELATIVE_ERROR = "divergence_relative_error"
    OUTSIDE_INITIAL_SHELL_ENSTROPHY_FRACTION = "outside_initial_shell_enstrophy_fraction"
    LU_DOERING_RATIO = "lu_doering_ratio"


class G1GateDirection(StrEnum):
    AT_MOST = "at_most"
    AT_LEAST = "at_least"


class RunStatus(StrEnum):
    PASSED = "passed"
    FAILED = "failed"


class DealiasConvention(StrEnum):
    STRICT_COMPONENTWISE_ONE_THIRD = "strict_componentwise_one_third"
