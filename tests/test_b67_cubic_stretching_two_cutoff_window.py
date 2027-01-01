from __future__ import annotations

import hashlib
import math
import multiprocessing as mp
import os
import sys
from decimal import Decimal
from fractions import Fraction
from functools import cache
from itertools import combinations_with_replacement, pairwise
from pathlib import Path
from typing import Annotated, Literal, Self, cast

import b57_two_scale_p4_diagnostics_generator as diagnostics
import b57_two_scale_p4_generator as tail_generator
import pytest
import test_b59_adaptive_two_cutoff_window as b59
import test_b60_hilbert_stretching_transfer_window as b60
import test_b63_affine_stretching_two_cutoff_window as b63
import test_b64_quadratic_stretching_two_cutoff_window as b64
import test_b65_vertex_h_gamma_two_cutoff_window as b65
import test_b66_affine_flux_two_cutoff_window as b66
import test_balanced_multiseed_second_jet_obstruction as b42
import test_finite_support_clean_edge_obstruction as exact
import test_moving_normal_residual_sign_obstruction as moving
import test_temporal_bernstein_initial_jet_obstruction as jet
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

type Rational = Fraction
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type PositiveInteger = Annotated[int, Field(gt=0)]
type NonnegativeInteger = Annotated[int, Field(ge=0)]
type Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
type ScopeStatement = Annotated[str, Field(min_length=1)]
type ExactField = exact.ExactField
type ExactVector = exact.ExactVector
type Mode = exact.Mode
type FieldItems = tuple[tuple[Mode, ExactVector], ...]
type CurlFields = tuple[ExactField, ExactField, ExactField, ExactField]
type InputFields = tuple[ExactField, ExactField, ExactField, ExactField]
type ContractionData = tuple[FieldItems, FieldItems, FieldItems, FieldItems, CurlFields]
type IndexedRange = tuple[int, int, int]
type WorkerResult = tuple[int, ExactField, ExactVector]
type Interval = tuple[Rational, Rational]
type PrimitiveIntervals = diagnostics.PrimitiveIntervals
type ErrorQuintet = diagnostics.ErrorQuintet
type CornerValues = tuple[Rational, ...]
type VertexBits = tuple[Literal[0, 1], Literal[0, 1], Literal[0, 1], Literal[0, 1], Literal[0, 1]]
type ChartName = Literal["high", "low"]

sys.set_int_max_str_digits(0)
REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
SOURCE_B66_PROOF_PATH = REPOSITORY_ROOT / "proofs/b66-affine-flux-two-cutoff-window.md"
SOURCE_B66_TEST_PATH = REPOSITORY_ROOT / "tests/test_b66_affine_flux_two_cutoff_window.py"
PROOF_PATH = REPOSITORY_ROOT / "proofs/b67-cubic-stretching-two-cutoff-window.md"
SOURCE_B66_PROOF_DIGEST = "2742fa6a270dedaf17cfeefeed29b2aa5ed6259cf497bea4762f8e7b167cf168"
SOURCE_B66_TEST_DIGEST = "bcf55044f8c18d388b59a49d8c2b050960b498b2cf856164c9fe1967f7fe1c72"
CHART_NAMES: tuple[ChartName, ChartName] = ("high", "low")
PICOSECOND = Fraction(1, 1_000_000_000_000)
EXPECTED_SUPPORTS = (44, 658, 7_478, 58_142)
EXPECTED_DIGESTS: tuple[Digest, Digest, Digest, Digest] = (
    "2a0cd26a1536110f4619a73a2c13ff88b9571a0d16ef08eecbcb1f78275ba608",
    "d6b2f9295fe8163b04738881a88fb8bebdf633078cd21dc908b1c73897b009df",
    "1e63f625c5c7ef14c7ff4c4d8a218ccd6e9b8b0895fd551ca10fa505491e1555",
    "585f81d801464b84fd30108fafb530b09c2357680ac509047ba2135c7c346b7a",
)
EXPECTED_C4_SUPPORT = 341_258
EXPECTED_C4_DIGEST: Digest = "20884b8a3761ae3c615426421d82fb6bf4612cf37627d70e65e5f455ca668b64"
EXPECTED_PAIR_COUNTS = (2_558_248, 4_920_524, 7_478_772)
EXPECTED_ZERO_RECORDS = 702
EXPECTED_REPRESENTATIVE_COUNT = 218_940
EXPECTED_DIRECTION_COUNT = 4 * EXPECTED_REPRESENTATIVE_COUNT
EXPECTED_GRADIENT_SUPPORT = 430_358
EXPECTED_GRADIENT_DIGEST = "6b17c51418c27df7842d512d2d374bb368260b9554152717e56ce6bc610c30bb"
EXPECTED_K3_SQUARED_DIGEST = "9446e9dc0920df90514df0915f9d1cef6a4e5cf87a2fd63b73b94fe56f99f1fd"
EXPECTED_K3_NUMERATOR_DIGEST = "f794c23f151f5d9e985cd149b43b1a073097a47cdad407426348b841eaebbfe3"
EXPECTED_K3_DENOMINATOR_DIGEST = "7cb241d87ff73ea8780df73865a3770a8cca640314e5838c17f79e9e74d2d7ff"
EXPECTED_K3_BITS = (2_427_048, 2_426_909)
K3_UPPER = 793_324_980_405_253_813_937
PRIMARY_TASK_COUNT = 128
REPLAY_TASK_COUNT = 191
WORKER_COUNT = min(32, os.cpu_count() or 1)
EXPECTED_WITNESS_SUPPORT = 74
EXPECTED_WITNESS_DIGEST = "ea2cde9dfa4c20ac786e89f4dcd824b144ffd354f0e0c1f9858fd8b392994974"
EXPECTED_INTERPOLATION_VALUE = Fraction(-533_492, 5)
EXPECTED_INTERPOLATION_DIGEST = "d2f801dfd75652825a2fba18a227635689d6e8a0e09f1c9cb312f46bed770d57"
EXPECTED_SAMPLE_MODES: tuple[Mode, ...] = (
    (0, 0, 1),
    (0, 0, 2),
    (10_457, -12_219, 0),
    (21_476, -22_542, 0),
    (33_881, 15_962, 2),
    (140_608, 17_576, 2),
)
EXPECTED_SAMPLE_ACTION_DIGEST = "7d5a96c96bdf14917e7b2aed998e16c71aedc5943faa2dad931937d7806bab70"
EXPECTED_OUTSIDE_MODE: Mode = (1, 2, 4)
EXTENSION_SLABS: tuple[Interval, ...] = tuple(
    (left * PICOSECOND, right * PICOSECOND)
    for left, right in (
        (3_604_849, 3_630_872),
        (3_630_872, 3_636_097),
        (3_636_097, 3_637_143),
        (3_637_143, 3_637_352),
        (3_637_352, 3_637_394),
        (3_637_394, 3_637_402),
        (3_637_402, 3_637_404),
    )
)
EXTENSION_WINDOW = (3_604_849 * PICOSECOND, 3_637_404 * PICOSECOND)
COMMON_WINDOW = (2_000 * PICOSECOND, 3_637_404 * PICOSECOND)
REJECTED_EXTENSION = (3_637_404 * PICOSECOND, 3_637_405 * PICOSECOND)
POINT_BOX_DOMAIN = (3_637_405 * PICOSECOND, 3_637_405 * PICOSECOND)
FORMER_B66_REJECTED_RIGHT = 3_604_850 * PICOSECOND
EXPECTED_BOUNDARY_IMPROVEMENT_DIGEST: Digest = (
    "d402c8357b013353435bd4104fa2717f0c41e0358bdd19cf579838bb9fe11bb5"
)
EXPECTED_MINIMUM_DIGESTS: tuple[tuple[Digest, Digest], ...] = (
    (
        "29cd5994778b595c754bffe440d3f2fb471fc3498a2bde7888490347ba3aaa1f",
        "099a2e1ac0626b7fc8529ebfa5cc73f6d17ce1e0f71d77b3a02c3e586e1655be",
    ),
    (
        "0a0a8c391672f39c2a98ebdfa25f01c25d4a3086cc5f8bba03d7efafe53377ec",
        "b1e342b1932b9aeaf3ec1571afd607962a8bfddb045fa3709328e06fdc753f3d",
    ),
    (
        "b822850131a213e8de9d39c7768b3e6305e41e7edbfd10c82217baa963adb952",
        "6f832a4a0a7d61056434761d0cf9fe39a2cf993d4a0899685ef03da486e152b4",
    ),
    (
        "ac055862b92df592c272013896f8e0e52083942876e4071090ae977ad76b4e94",
        "995b667ea14177f99871f84f539291fd032714daa873465a9a71073f72d70140",
    ),
    (
        "647fbef9d518300bcb17530214ddaa44a8b53ea1c8f4114ab1c97d0a2d8f7694",
        "083e5810e790fc7fbf90b112bf5fba33a5e52b6e45086f107a2ca46e41500759",
    ),
    (
        "bb4edae4122414a16c45fb0f15f28fa84d6340e95a6fde76cc900e2ede520d2e",
        "1ef411f50def6faa35a3b8e348c8097ee37369e90e68ecc1727c5bd52a60a980",
    ),
    (
        "7744701fddd35f72de9c49e2dca360e3bd8d61301484e2a0e850806f35edd23e",
        "b5ce7690ccb2edb8b09ba62efc819bbb3b60281290b8b52ddbc40b07bf223dc7",
    ),
)
EXPECTED_CORNER_DIGESTS: tuple[tuple[Digest, Digest], ...] = (
    (
        "04d62c883f7d5b1623361012e625f71b35b22491a04936335da793242da7b61c",
        "86d728d08dd438772c6f81d24afb38d271dd53cd1752b5b00ff1aa0c3ec3abe2",
    ),
    (
        "0fcc169dbe50a52b56d34b88acfce01ba067224ca3302ac98770dd5342d9ef64",
        "0de16e7ca5eb986b33182f3c1a268b1eb1ca03f9690dfd28c048cad487b34a9d",
    ),
    (
        "2deb2f450d19eb44f015cb6a68bb30060d990b675117a2b19e0d522c1347524f",
        "b1330bf4e4863b3975cac0b5fe7d17db9d92f62aa5e39ad599793b1973b0430f",
    ),
    (
        "46ab99a8b307bdab0a5e57d9692399e209f1541188308440e345d9bf0add07a8",
        "628f2c0286f32cbbb89200fe1d0971da6eaa09d064fbe2345947facec0ee69e9",
    ),
    (
        "747ca67219446e3689c9b3596e315f4bc0c5cf4ffbc30fbfb0248d37b366c413",
        "0ff758f69ec811515b5b840f7e54b037a180eb5e45427fcf739351b1da43bcf2",
    ),
    (
        "3d454a5e00ed9296970755331bac46db9d9fa619cd2a951f6fe136f313dd1b02",
        "b9a38928607edaa48d41e42a10189ccc0b55d616337fa7fc948df7ad48bc6208",
    ),
    (
        "ead207543fa54c07fb850e428ee0c1026991216d04508a2c57748254e3aecef0",
        "a04ce6a247a1e96e7c4fe1695d44e5dd67bf645e59b78453fcc00ef1e7121450",
    ),
)
LAST_ACCEPTED_T_DIGEST = "937e46ed85d64d57d4005e7400554a9b4e9a4a5d6ba8b225ea35c83df9c932e0"
REJECTED_T_DIGEST = "6cd38d81f93596eefc30b70eeb195ba05d3f35688e8c21602008851a9d3eff99"
POINT_T_DIGEST = "c547c09e3f98e44364f4c0aaaf173230b1ec50c62c52c01e22c5982bbcd118ac"
EXPECTED_R3_TERM_DIGESTS = (
    "9b17f009400a75edbce304ce13782d5eb1072de89cace24f9fe6c6bf62050396",
    "448c8930ce2471f28977b4e5f6b456f2757876cfbc20e2071c6b7c06f761ed61",
    "c5033903ad28ce1294ba3cd4bb4754d7242e8194048a6ecc7b82e4778fbf8357",
    "dfd0ce0548e6c77026ab06c96d1bb79ef8e129c97a8bc7e4e181c64b6274f169",
)
EXPECTED_R3_ONE_TAIL_DIGEST = "49979ef5dac7d840c4dab6580a896c717f3a08c04275372ded872496a753622e"
EXPECTED_B68_COMPONENTS = (
    (15_015_352, 44, 1_864_210, 932_105),
    (38_257_436, 658, 1_840_408, 920_204),
    (27_963_981, 3_739, 1_774_590, 887_295),
)
NONCLAIMS = (
    "no actual sign claim outside the certified slab union",
    "no Gamma crossing theorem",
    "no recurrence theorem",
    "no open-ball theorem",
    "no P1 estimate or critical Morrey control",
    "no arbitrary-data continuation",
    "no sub-picosecond optimality claim",
    "no g4 covector or horizon claim",
    "no blowup theorem",
    "no global regularity theorem",
    "no Clay solution",
)

_WORKER_DATA: ContractionData | None = None


class _SourceLockValues(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    b66_proof_digest: Digest
    b66_test_digest: Digest
    b65_proof_digest: Digest
    b65_test_digest: Digest


class SourceLocks(_SourceLockValues):
    @model_validator(mode="after")
    def reconstructs_sealed_b66(self) -> Self:
        if self.model_dump() != _source_lock_values().model_dump():
            raise ValueError("the sealed B66 source bytes or transitive locks changed")
        return self


class CubicGradientLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    input_supports: tuple[PositiveInteger, PositiveInteger, PositiveInteger, PositiveInteger]
    input_digests: tuple[Digest, Digest, Digest, Digest]
    pair_counts: tuple[PositiveInteger, PositiveInteger, PositiveInteger]
    zero_output_records: PositiveInteger
    representative_count: PositiveInteger
    direction_count: PositiveInteger
    gradient_support: PositiveInteger
    gradient_digest: Digest
    k3_squared: PositiveRational
    k3_squared_digest: Digest
    numerator_digest: Digest
    denominator_digest: Digest
    numerator_bits: PositiveInteger
    denominator_bits: PositiveInteger
    k3_upper: PositiveInteger
    primary_task_count: PositiveInteger
    replay_task_count: PositiveInteger
    replay_exact: bool
    zero_vector_cancelled: bool
    hermitian: bool
    divergence_free: bool
    support_inside_complete_envelope: bool
    witness_support: PositiveInteger
    witness_digest: Digest
    witness_exact: bool
    interpolation_value: Rational
    interpolation_digest: Digest
    interpolation_exact: bool

    @model_validator(mode="after")
    def reconstructs_exact_cubic_covector(self) -> Self:
        if self != _gradient_values():
            raise ValueError("the exact cubic stretching covector changed")
        return self


class ActionValidationLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    sample_modes: tuple[Mode, ...]
    sample_direction_count: PositiveInteger
    sample_action_digest: Digest
    lookup_stock_pairing_equal: bool
    fixed_stock_supports: tuple[PositiveInteger, PositiveInteger]
    outside_mode: Mode
    outside_direction_count: PositiveInteger
    outside_actions_zero: bool

    @model_validator(mode="after")
    def reconstructs_stock_actions(self) -> Self:
        if self != _action_values():
            raise ValueError("the exact stock-action validation changed")
        return self


class CubicTransferLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    horizon: PositiveRational
    a0: PositiveRational
    z1: PositiveRational
    z2: PositiveRational
    z3: PositiveRational
    z4: PositiveRational
    z: PositiveRational
    z_ge2: PositiveRational
    z_ge3: PositiveRational
    z_ge4: PositiveRational
    y: PositiveRational
    remainder: PositiveRational
    g0_linear: PositiveRational
    g1_linear: PositiveRational
    g2_linear: PositiveRational
    g3_linear: PositiveRational
    nonlinear: PositiveRational
    total_stretching_transfer: PositiveRational
    b66_stretching_transfer: PositiveRational

    @model_validator(mode="after")
    def reconstructs_cubic_transfer(self) -> Self:
        if (
            self != _stretching_transfer(self.horizon)
            or self.total_stretching_transfer >= self.b66_stretching_transfer
        ):
            raise ValueError("the exact cubic stretching transfer changed")
        return self


class BoundaryImprovementLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    horizon: PositiveRational
    b66_stretching_transfer: PositiveRational
    cubic_stretching_transfer: PositiveRational
    removed_nonlinear: PositiveRational
    added_g3: PositiveRational
    improvement: PositiveRational
    improvement_digest: Digest
    removed_to_added_ratio: PositiveRational

    @model_validator(mode="after")
    def reconstructs_former_b66_rejected_boundary(self) -> Self:
        if self != _boundary_improvement_values():
            raise ValueError("the former B66 boundary improvement changed")
        return self


class VertexLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    source_name: ChartName
    domain: Interval
    primitive_box: PrimitiveIntervals
    corner_values: CornerValues
    minimum: PositiveRational
    minimum_digest: Digest
    corner_digest: Digest
    minimizing_index: NonnegativeInteger
    minimizing_vertex: VertexBits

    @model_validator(mode="after")
    def reconstructs_positive_vertex_minimum(self) -> Self:
        if self != _vertex_values(self.source_name, self.domain):
            raise ValueError("the accepted B67 vertex minimum changed")
        return self


class CubicSlab(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    source_name: ChartName
    domain: Interval
    stretching_transfer: CubicTransferLedger
    enclosure: diagnostics.DiagnosticSlab
    vertices: VertexLedger

    @model_validator(mode="after")
    def reconstructs_accepted_slab(self) -> Self:
        if self != _cubic_slab(self.source_name, self.domain) or not _accepted_slab(self):
            raise ValueError("the exact accepted B67 slab changed")
        return self


class AdaptiveChart(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    source_name: ChartName
    cutoff: PositiveInteger
    slabs: tuple[CubicSlab, ...]

    @model_validator(mode="after")
    def reconstructs_positive_chart(self) -> Self:
        expected = tuple(_cubic_slab(self.source_name, domain) for domain in EXTENSION_SLABS)
        if self.cutoff != b59._source_chart(self.source_name).cutoff or self.slabs != expected:
            raise ValueError("the exact B67 chart or cutoff changed")
        return self


class EndpointBarrier(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    rejected_domain: Interval
    rejected: tuple[diagnostics.DiagnosticSlab, diagnostics.DiagnosticSlab]
    point_domain: Interval
    point_boxes: tuple[diagnostics.DiagnosticSlab, diagnostics.DiagnosticSlab]
    h_gamma_assessed: Literal[False]
    raw_scout_rejected_h_quarantined: Literal[True]

    @model_validator(mode="after")
    def reconstructs_unassessed_endpoint_barrier(self) -> Self:
        if self != _endpoint_values():
            raise ValueError("the B67 stretching-prerequisite barrier changed")
        if not all(
            _stretching_prerequisite_failure(slab) for slab in (*self.rejected, *self.point_boxes)
        ):
            raise ValueError("a rejected B67 primitive box changed classification")
        return self


class R3DecompositionLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    horizon: PositiveRational
    term_values: tuple[PositiveRational, PositiveRational, PositiveRational, PositiveRational]
    term_digests: tuple[Digest, Digest, Digest, Digest]
    one_tail_total: PositiveRational
    one_tail_digest: Digest
    dominant_term: Literal["6*A0*z4*Y"]
    percentages: tuple[PositiveRational, PositiveRational, PositiveRational, PositiveRational]

    @model_validator(mode="after")
    def reconstructs_r3_ranking(self) -> Self:
        if self != _r3_values():
            raise ValueError("the exact R3 decomposition changed")
        return self


class B68ComponentLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    name: Literal["c0_c4", "c1_c3", "c2_c2"]
    pair_count: PositiveInteger
    zero_output_records: PositiveInteger
    signed_envelope: PositiveInteger
    representative_envelope: PositiveInteger


class B68SupportLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    c4_support: PositiveInteger
    c4_digest: Digest
    components: tuple[B68ComponentLedger, B68ComponentLedger, B68ComponentLedger]
    union_pair_count: PositiveInteger
    union_zero_output_records: PositiveInteger
    union_signed_envelope: PositiveInteger
    union_representative_envelope: PositiveInteger
    latter_envelopes_inside_first: bool
    support_only: Literal[True]
    no_g4_covector: Literal[True]

    @model_validator(mode="after")
    def reconstructs_support_only_ledger(self) -> Self:
        if self != _b68_values():
            raise ValueError("the exact B68 support-only ledger changed")
        return self


class ScoutResourceLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    worker_count: PositiveInteger
    primary_wall_seconds: Decimal
    replay_wall_seconds: Decimal
    primary_peak_tree_rss_kib: PositiveInteger
    replay_peak_tree_rss_kib: PositiveInteger
    build_script_digest: Digest
    safe_result_digest: Digest
    raw_result_digest: Digest
    replay_result_digest: Digest
    action_ledger_digest: Digest
    decomposition_digest: Digest
    support_ledger_digest: Digest
    b68_ledger_digest: Digest
    primary_field_digest: Digest
    replay_field_digest: Digest
    primary_norm_digest: Digest
    replay_norm_digest: Digest
    scratch_b66_result_digest: Digest
    scratch_b66_is_theorem_dependency: Literal[False]
    raw_rejected_h_is_theorem_evidence: Literal[False]

    @model_validator(mode="after")
    def matches_scout_provenance(self) -> Self:
        if self != _resource_values():
            raise ValueError("the B67 scout provenance changed")
        return self


class CubicStretchingTwoCutoffCertificate(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    source_locks: SourceLocks
    gradient: CubicGradientLedger
    actions: ActionValidationLedger
    previous_window: Interval
    extension_slabs: tuple[Interval, ...]
    extension_window: Interval
    common_window: Interval
    charts: tuple[AdaptiveChart, AdaptiveChart]
    boundary_improvement: BoundaryImprovementLedger
    endpoint_barrier: EndpointBarrier
    decomposition: R3DecompositionLedger
    b68_support: B68SupportLedger
    resources: ScoutResourceLedger
    nonclaims: tuple[ScopeStatement, ...]

    @model_validator(mode="after")
    def reconstructs_cubic_two_cutoff_window(self) -> Self:
        source = _source_b66_certificate()
        expected_charts = tuple(_adaptive_chart(name) for name in CHART_NAMES)
        if self.source_locks.model_dump() != _source_lock_values().model_dump():
            raise ValueError("the B67 source locks changed")
        if self.gradient != _gradient_values() or self.actions != _action_values():
            raise ValueError("the B67 covector or action ledger changed")
        if (
            self.previous_window,
            self.extension_slabs,
            self.extension_window,
            self.common_window,
        ) != (source.common_window, EXTENSION_SLABS, EXTENSION_WINDOW, COMMON_WINDOW):
            raise ValueError("the B67 schedule or theorem boundary changed")
        if any(left[1] != right[0] for left, right in pairwise(EXTENSION_SLABS)):
            raise ValueError("the B67 schedule stopped being contiguous")
        if self.previous_window[1] != self.extension_window[0] or self.charts != expected_charts:
            raise ValueError("the B66/B67 join or accepted charts changed")
        if (
            self.endpoint_barrier != _endpoint_values()
            or self.boundary_improvement != _boundary_improvement_values()
            or self.decomposition != _r3_values()
            or self.b68_support != _b68_values()
            or self.resources != _resource_values()
            or self.nonclaims != NONCLAIMS
        ):
            raise ValueError("the B67 boundary, evidence, resources, or nonclaims changed")
        return self


def _sha256(path: Path) -> Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _fraction_digest(value: Rational) -> Digest:
    return hashlib.sha256(f"{value.numerator}/{value.denominator}".encode()).hexdigest()


def _integer_digest(value: int) -> Digest:
    return hashlib.sha256(str(value).encode()).hexdigest()


@cache
def _source_lock_values() -> _SourceLockValues:
    proof_digest = _sha256(SOURCE_B66_PROOF_PATH)
    test_digest = _sha256(SOURCE_B66_TEST_PATH)
    if (proof_digest, test_digest) != (SOURCE_B66_PROOF_DIGEST, SOURCE_B66_TEST_DIGEST):
        raise ValueError("the sealed B66 source bytes changed")
    source = b66._certificate()
    return _SourceLockValues(
        b66_proof_digest=proof_digest,
        b66_test_digest=test_digest,
        b65_proof_digest=source.source_locks.b65_proof_digest,
        b65_test_digest=source.source_locks.b65_test_digest,
    )


@cache
def _source_b66_certificate() -> b66.AffineFluxTwoCutoffCertificate:
    _source_lock_values()
    return b66._certificate()


@cache
def _input_fields() -> InputFields:
    initial = tail_generator._initial()
    first = b42._actual_first(initial)
    second = b42._actual_second(initial, first)
    third = moving._add(
        tail_generator._parallel_linearized(first, first),
        tail_generator._parallel_linearized(initial, second),
        tail_generator._scale(moving._lambda(second), Fraction(-1)),
    )
    fields = tail_generator._coefficients((initial, first, second, third))
    supports = tuple(len(field) for field in fields)
    digests = tuple(tail_generator._field_digest(field) for field in fields)
    if supports != EXPECTED_SUPPORTS or digests != EXPECTED_DIGESTS:
        raise ValueError("the exact c0/c1/c2/c3 prefix changed")
    return cast(InputFields, fields)


def _contraction_data(fields: InputFields) -> ContractionData:
    items = tuple(tuple(sorted(field.items())) for field in fields)
    curls = cast(CurlFields, tuple(exact._field_curl(field) for field in fields))
    return cast(ContractionData, (*items, curls))


def _ranges(length: PositiveInteger, task_count: PositiveInteger) -> tuple[IndexedRange, ...]:
    chunk = (length + task_count - 1) // task_count
    return tuple(
        (index, start, min(start + chunk, length))
        for index, start in enumerate(range(0, length, chunk))
    )


def _initialize_worker(data: ContractionData) -> None:
    global _WORKER_DATA
    _WORKER_DATA = data


def _contract_range(data: ContractionData, indexed_range: IndexedRange) -> WorkerResult:
    c0_items, c1_items, c2_items, c3_items, curls = data
    task, start, stop = indexed_range
    first_count = len(c0_items) * len(c3_items)
    partial: ExactField = {}
    for flat_index in range(start, stop):
        if flat_index < first_count:
            left_index, right_index = divmod(flat_index, len(c3_items))
            left_mode, left_value = c0_items[left_index]
            right_mode, right_value = c3_items[right_index]
            left_curl = curls[0][left_mode]
            right_curl = curls[3][right_mode]
        else:
            left_index, right_index = divmod(flat_index - first_count, len(c2_items))
            left_mode, left_value = c1_items[left_index]
            right_mode, right_value = c2_items[right_index]
            left_curl = curls[1][left_mode]
            right_curl = curls[2][right_mode]
        mode = exact._add_modes(left_mode, right_mode)
        if mode != exact.ZERO_MODE and not exact._is_representative(mode):
            continue
        output_mode, contribution = b64._pair_contribution(
            (left_mode, left_value, left_curl),
            (right_mode, right_value, right_curl),
        )
        exact._field_add_mode(partial, output_mode, contribution)
    zero = partial.pop(exact.ZERO_MODE, exact.ZERO_VECTOR)
    projected = {
        mode: transverse
        for mode, value in partial.items()
        if (transverse := exact._project_mode(mode, value)) != exact.ZERO_VECTOR
    }
    return task, projected, zero


def _worker(indexed_range: IndexedRange) -> WorkerResult:
    if _WORKER_DATA is None:
        raise RuntimeError("the cubic contraction worker was not initialized")
    return _contract_range(_WORKER_DATA, indexed_range)


def _merge(target: ExactField, partial: ExactField) -> None:
    for mode, value in partial.items():
        exact._field_add_mode(target, mode, value)


@cache
def _build_gradient(task_count: PositiveInteger) -> tuple[ExactField, ExactVector]:
    data = _contraction_data(_input_fields())
    c0_items, c1_items, c2_items, c3_items, _ = data
    length = len(c0_items) * len(c3_items) + len(c1_items) * len(c2_items)
    representatives: ExactField = {}
    zero = exact.ZERO_VECTOR
    context = mp.get_context("fork")
    with context.Pool(
        processes=WORKER_COUNT,
        initializer=_initialize_worker,
        initargs=(data,),
    ) as pool:
        for _, partial, partial_zero in pool.imap(
            _worker,
            _ranges(length, task_count),
            chunksize=1,
        ):
            _merge(representatives, partial)
            zero = exact._vector_add(zero, partial_zero)
    return b64._full_hermitian(representatives), zero


def _support_envelope(fields: InputFields) -> set[Mode]:
    c0, c1, c2, c3 = fields
    mixed03 = {exact._add_modes(left, right) for left in c0 for right in c3}
    mixed12 = {exact._add_modes(left, right) for left in c1 for right in c2}
    if not mixed12 <= mixed03:
        raise ValueError("the c1+c2 envelope escaped c0+c3")
    envelope = mixed03 - {exact.ZERO_MODE}
    if sum(exact._is_representative(mode) for mode in envelope) != EXPECTED_REPRESENTATIVE_COUNT:
        raise ValueError("the complete cubic interaction envelope changed")
    return envelope


def _balanced_sum(values: list[Rational]) -> Rational:
    current = values
    while len(current) > 1:
        current = [
            current[index] + current[index + 1] if index + 1 < len(current) else current[index]
            for index in range(0, len(current), 2)
        ]
    return current[0] if current else Fraction()


def _k3_squared(gradient: ExactField) -> Rational:
    dilation = tail_generator.COMMON_DILATION
    terms: list[Rational] = []
    for mode, value in gradient.items():
        if not exact._is_representative(mode):
            continue
        weighted = exact._vector_scale(
            value,
            (Fraction(dilation**2, dilation**2 + exact._mode_squared(mode)), Fraction()),
        )
        terms.append(
            2 * moving._real(exact._vector_dot(exact._vector_conjugate(weighted), weighted))
        )
    return _balanced_sum(terms)


def _strict_ceiling(value: PositiveRational) -> PositiveInteger:
    upper = math.isqrt(value.numerator // value.denominator) + 1
    if not ((upper - 1) ** 2 < value < upper**2):
        raise ValueError("the exact cubic Hilbert ceiling is not strict")
    return upper


def _interpolate(values: tuple[Rational, ...]) -> tuple[Rational, ...]:
    coefficients = [Fraction() for _ in values]
    for node, value in enumerate(values):
        basis = [Fraction(1)]
        denominator = Fraction(1)
        for other in range(len(values)):
            if other == node:
                continue
            product = [Fraction() for _ in range(len(basis) + 1)]
            for degree, coefficient in enumerate(basis):
                product[degree] -= other * coefficient
                product[degree + 1] += coefficient
            basis = product
            denominator *= node - other
        for degree, coefficient in enumerate(basis):
            coefficients[degree] += value * coefficient / denominator
    return tuple(coefficients)


@cache
def _witness_values() -> tuple[PositiveInteger, Digest, bool, Rational, Digest, bool]:
    c0 = exact._witness_field()
    c1 = b42._actual_first(c0)
    c2 = moving._lambda(c0)
    c3 = moving._lambda(c1)
    data = _contraction_data((c0, c1, c2, c3))
    c0_items, c1_items, c2_items, c3_items, _ = data
    length = len(c0_items) * len(c3_items) + len(c1_items) * len(c2_items)
    _, representatives, zero = _contract_range(data, (0, 0, length))
    candidate = b64._full_hermitian(representatives)
    expected = moving._lambda(
        moving._add(
            moving._stretching_gradient_derivative(c0, c3),
            moving._stretching_gradient_derivative(c1, c2),
        )
    )
    witness_exact = candidate == expected and zero == exact.ZERO_VECTOR
    direction = moving._add(c0, moving._scale(c1, Fraction(2)))
    samples = tuple(
        moving._stretching_derivative(
            moving._add(
                c0,
                moving._scale(c1, Fraction(node)),
                moving._scale(c2, Fraction(node**2)),
                moving._scale(c3, Fraction(node**3)),
            ),
            direction,
        )
        for node in range(7)
    )
    coefficient = _interpolate(samples)[3]
    hessian = moving._stretching_second_derivative(c0, c3, direction)
    hessian += moving._stretching_second_derivative(c1, c2, direction)
    pairing = moving._real(exact._field_inner(candidate, direction))
    interpolation_exact = coefficient != 0 and coefficient == hessian == pairing
    return (
        len(candidate),
        tail_generator._field_digest(candidate),
        witness_exact,
        coefficient,
        _fraction_digest(coefficient),
        interpolation_exact,
    )


@cache
def _gradient_values() -> CubicGradientLedger:
    fields = _input_fields()
    gradient, zero = _build_gradient(PRIMARY_TASK_COUNT)
    replay, replay_zero = _build_gradient(REPLAY_TASK_COUNT)
    envelope = _support_envelope(fields)
    square = _k3_squared(gradient)
    witness = _witness_values()
    zero_records = sum(exact._negate_mode(mode) in fields[3] for mode in fields[0]) + sum(
        exact._negate_mode(mode) in fields[2] for mode in fields[1]
    )
    hermitian = all(
        gradient.get(exact._negate_mode(mode)) == exact._vector_conjugate(value)
        for mode, value in gradient.items()
    )
    divergence_free = all(
        exact._vector_dot(exact._mode_vector(mode), value) == exact.ZERO_GAUSSIAN
        for mode, value in gradient.items()
    )
    ledger = CubicGradientLedger.model_construct(
        input_supports=EXPECTED_SUPPORTS,
        input_digests=EXPECTED_DIGESTS,
        pair_counts=EXPECTED_PAIR_COUNTS,
        zero_output_records=zero_records,
        representative_count=EXPECTED_REPRESENTATIVE_COUNT,
        direction_count=EXPECTED_DIRECTION_COUNT,
        gradient_support=len(gradient),
        gradient_digest=tail_generator._field_digest(gradient),
        k3_squared=square,
        k3_squared_digest=_fraction_digest(square),
        numerator_digest=_integer_digest(square.numerator),
        denominator_digest=_integer_digest(square.denominator),
        numerator_bits=square.numerator.bit_length(),
        denominator_bits=square.denominator.bit_length(),
        k3_upper=_strict_ceiling(square),
        primary_task_count=PRIMARY_TASK_COUNT,
        replay_task_count=REPLAY_TASK_COUNT,
        replay_exact=gradient == replay and replay_zero == exact.ZERO_VECTOR,
        zero_vector_cancelled=zero == exact.ZERO_VECTOR,
        hermitian=hermitian,
        divergence_free=divergence_free,
        support_inside_complete_envelope=set(gradient) <= envelope,
        witness_support=witness[0],
        witness_digest=witness[1],
        witness_exact=witness[2],
        interpolation_value=witness[3],
        interpolation_digest=witness[4],
        interpolation_exact=witness[5],
    )
    fingerprint = (
        ledger.zero_output_records,
        ledger.gradient_support,
        ledger.gradient_digest,
        ledger.k3_squared_digest,
        ledger.numerator_digest,
        ledger.denominator_digest,
        ledger.numerator_bits,
        ledger.denominator_bits,
        ledger.k3_upper,
        ledger.witness_support,
        ledger.witness_digest,
        ledger.interpolation_value,
        ledger.interpolation_digest,
    )
    expected = (
        EXPECTED_ZERO_RECORDS,
        EXPECTED_GRADIENT_SUPPORT,
        EXPECTED_GRADIENT_DIGEST,
        EXPECTED_K3_SQUARED_DIGEST,
        EXPECTED_K3_NUMERATOR_DIGEST,
        EXPECTED_K3_DENOMINATOR_DIGEST,
        *EXPECTED_K3_BITS,
        K3_UPPER,
        EXPECTED_WITNESS_SUPPORT,
        EXPECTED_WITNESS_DIGEST,
        EXPECTED_INTERPOLATION_VALUE,
        EXPECTED_INTERPOLATION_DIGEST,
    )
    if fingerprint != expected or not all(
        (
            ledger.replay_exact,
            ledger.zero_vector_cancelled,
            ledger.hermitian,
            ledger.divergence_free,
            ledger.support_inside_complete_envelope,
            ledger.witness_exact,
            ledger.interpolation_exact,
        )
    ):
        raise ValueError("the frozen exact cubic constants changed")
    return ledger


def _lookup_action(direction: ExactField, fields: InputFields) -> Rational:
    c0, c1, c2, c3 = fields
    return b63._affine_hessian_action(direction, c0, c3) + b63._affine_hessian_action(
        direction, c1, c2
    )


@cache
def _fixed_stock_fields() -> tuple[ExactField, ExactField]:
    c0, c1, c2, c3 = _input_fields()
    return (
        tail_generator._parallel_linearized(c0, c3),
        tail_generator._parallel_linearized(c1, c2),
    )


def _stock_action(direction: ExactField, fields: InputFields) -> Rational:
    c0, c1, c2, c3 = fields
    fixed03, fixed12 = _fixed_stock_fields()
    return sum(
        (
            moving._inner(direction, fixed03),
            moving._inner(c3, exact._linearized_nonlinear(c0, direction)),
            moving._inner(c0, exact._linearized_nonlinear(direction, c3)),
            moving._inner(direction, fixed12),
            moving._inner(c2, exact._linearized_nonlinear(c1, direction)),
            moving._inner(c1, exact._linearized_nonlinear(direction, c2)),
        ),
        start=Fraction(),
    )


@cache
def _action_values() -> ActionValidationLedger:
    fields = _input_fields()
    gradient = _build_gradient(PRIMARY_TASK_COUNT)[0]
    directions = moving._directions(EXPECTED_SAMPLE_MODES)
    digest = hashlib.sha256()
    for direction in directions:
        lookup = _lookup_action(direction, fields)
        stock = _stock_action(direction, fields)
        pairing = jet._l2_inner(gradient, direction)
        if lookup != stock or lookup != pairing:
            raise ValueError("the lookup, stock convolution, and direct pairing differ")
        digest.update(f"{lookup.numerator}/{lookup.denominator};".encode())
    outside_directions = moving._directions((EXPECTED_OUTSIDE_MODE,))
    outside = tuple(
        (
            _lookup_action(direction, fields),
            _stock_action(direction, fields),
            jet._l2_inner(gradient, direction),
        )
        for direction in outside_directions
    )
    fixed_supports = cast(
        tuple[PositiveInteger, PositiveInteger],
        tuple(len(field) for field in _fixed_stock_fields()),
    )
    ledger = ActionValidationLedger.model_construct(
        sample_modes=EXPECTED_SAMPLE_MODES,
        sample_direction_count=len(directions),
        sample_action_digest=digest.hexdigest(),
        lookup_stock_pairing_equal=True,
        fixed_stock_supports=fixed_supports,
        outside_mode=EXPECTED_OUTSIDE_MODE,
        outside_direction_count=len(outside_directions),
        outside_actions_zero=all(
            values == (Fraction(), Fraction(), Fraction()) for values in outside
        ),
    )
    if (
        ledger.sample_action_digest != EXPECTED_SAMPLE_ACTION_DIGEST
        or ledger.fixed_stock_supports != (341_258, 323_976)
        or not ledger.outside_actions_zero
    ):
        raise ValueError("the frozen stock-action constants changed")
    return ledger


@cache
def _stretching_transfer(horizon: PositiveRational) -> CubicTransferLedger:
    source = diagnostics._tail_certificate()
    terms = tuple(source.wiener[2][degree] * horizon**degree for degree in range(1, 5))
    z1, z2, z3, z4 = terms
    a0 = source.wiener[2][0]
    z_ge2 = z2 + z3 + z4
    z_ge3 = z3 + z4
    z_ge4 = z4
    z = z1 + z_ge2
    y = b59._dynamic_tail(horizon).normalized_tail
    remainder = (
        6 * a0 * z_ge4 * y + 6 * z1 * z_ge3 * y + 3 * z_ge2**2 * y + 3 * (a0 + z) * y**2 + y**3
    )
    dilation = source.common_dilation
    linear_terms = (
        dilation**3 * b60.K_S_UPPER * y,
        dilation**3 * horizon * b63.K1_UPPER * y,
        dilation**3 * horizon**2 * b64.K2_UPPER * y,
        dilation**3 * horizon**3 * K3_UPPER * y,
    )
    nonlinear = dilation**6 * source.lattice_constant * remainder
    return CubicTransferLedger.model_construct(
        horizon=horizon,
        a0=a0,
        z1=z1,
        z2=z2,
        z3=z3,
        z4=z4,
        z=z,
        z_ge2=z_ge2,
        z_ge3=z_ge3,
        z_ge4=z_ge4,
        y=y,
        remainder=remainder,
        g0_linear=linear_terms[0],
        g1_linear=linear_terms[1],
        g2_linear=linear_terms[2],
        g3_linear=linear_terms[3],
        nonlinear=nonlinear,
        total_stretching_transfer=sum(linear_terms, start=nonlinear),
        b66_stretching_transfer=b66._transfer_errors("high", horizon)[3],
    )


def _transfer_errors(name: ChartName, horizon: PositiveRational) -> ErrorQuintet:
    previous = b66._transfer_errors(name, horizon)
    return (
        previous[0],
        previous[1],
        previous[2],
        _stretching_transfer(horizon).total_stretching_transfer,
        previous[4],
    )


@cache
def _boundary_improvement_values() -> BoundaryImprovementLedger:
    transfer = _stretching_transfer(FORMER_B66_REJECTED_RIGHT)
    source = diagnostics._tail_certificate()
    removed = (
        source.common_dilation**6
        * source.lattice_constant
        * (6 * transfer.a0 * transfer.z3 * transfer.y + 6 * transfer.z1 * transfer.z2 * transfer.y)
    )
    added = transfer.g3_linear
    improvement = transfer.b66_stretching_transfer - transfer.total_stretching_transfer
    if improvement != removed - added:
        raise ValueError("the exact B66/B67 transfer cancellation changed")
    ledger = BoundaryImprovementLedger.model_construct(
        horizon=FORMER_B66_REJECTED_RIGHT,
        b66_stretching_transfer=transfer.b66_stretching_transfer,
        cubic_stretching_transfer=transfer.total_stretching_transfer,
        removed_nonlinear=removed,
        added_g3=added,
        improvement=improvement,
        improvement_digest=_fraction_digest(improvement),
        removed_to_added_ratio=removed / added,
    )
    if (
        ledger.improvement_digest != EXPECTED_BOUNDARY_IMPROVEMENT_DIGEST
        or ledger.removed_to_added_ratio <= 10**11
    ):
        raise ValueError("the strict former-B66-boundary improvement changed")
    return ledger


@cache
def _primitive_intervals(name: ChartName, domain: Interval) -> PrimitiveIntervals:
    source = b59._source_chart(name)
    series = b59._physical_primitive_series(source.normalized_primitives)
    high = b59._high_remainders(domain[1])
    transfer = _transfer_errors(name, domain[1])
    values = tuple(
        b59._add_intervals(
            b59._add_intervals(
                b59._polynomial_interval(row, domain),
                (-high_error, high_error),
            ),
            (-transfer_error, transfer_error),
        )
        for row, high_error, transfer_error in zip(series, high, transfer, strict=True)
    )
    return cast(PrimitiveIntervals, values)


@cache
def _diagnostic_slab(name: ChartName, domain: Interval) -> diagnostics.DiagnosticSlab:
    source = b59._source_chart(name)
    primitives = _primitive_intervals(name, domain)
    signal, gamma = b59._diagnostic_intervals(primitives)
    return diagnostics.DiagnosticSlab(
        name="bridge",
        cutoff=source.cutoff,
        domain=domain,
        high_remainders=b59._high_remainders(domain[1]),
        transfer_errors=_transfer_errors(name, domain[1]),
        primitives=primitives,
        signal=signal,
        gamma=gamma,
        p2=b59._p2_interval(primitives, source.cutoff),
    )


def _expected_vertex_digests(name: ChartName, domain: Interval) -> tuple[Digest, Digest]:
    domain_index = EXTENSION_SLABS.index(domain)
    chart_index = CHART_NAMES.index(name)
    return (
        EXPECTED_MINIMUM_DIGESTS[domain_index][chart_index],
        EXPECTED_CORNER_DIGESTS[domain_index][chart_index],
    )


@cache
def _vertex_values(name: ChartName, domain: Interval) -> VertexLedger:
    if domain not in EXTENSION_SLABS:
        raise ValueError("B67 vertex evaluation is restricted to accepted domains")
    primitives = _primitive_intervals(name, domain)
    if primitives[3][0] <= 0:
        raise ValueError("the B65 vertex lemma requires a positive T lower bound")
    corners = b65._corner_values(primitives)
    minimum = min(corners)
    index = corners.index(minimum)
    ledger = VertexLedger.model_construct(
        source_name=name,
        domain=domain,
        primitive_box=primitives,
        corner_values=corners,
        minimum=minimum,
        minimum_digest=_fraction_digest(minimum),
        corner_digest=b65._corner_digest(corners),
        minimizing_index=index,
        minimizing_vertex=b65.VERTEX_BITS[index],
    )
    if (ledger.minimum_digest, ledger.corner_digest) != _expected_vertex_digests(name, domain):
        raise ValueError("the frozen accepted B67 vertex fingerprint changed")
    return ledger


@cache
def _cubic_slab(name: ChartName, domain: Interval) -> CubicSlab:
    return CubicSlab.model_construct(
        source_name=name,
        domain=domain,
        stretching_transfer=_stretching_transfer(domain[1]),
        enclosure=_diagnostic_slab(name, domain),
        vertices=_vertex_values(name, domain),
    )


def _other_gates_positive(slab: diagnostics.DiagnosticSlab) -> bool:
    return all(
        value > 0
        for value in (
            slab.primitives[1][0],
            slab.primitives[2][0],
            slab.signal[0],
            slab.p2[0],
        )
    )


def _accepted_slab(slab: CubicSlab) -> bool:
    return (
        _other_gates_positive(slab.enclosure)
        and slab.enclosure.primitives[3][0] > 0
        and slab.vertices.minimum > 0
    )


def _stretching_prerequisite_failure(slab: diagnostics.DiagnosticSlab) -> bool:
    stretching = slab.primitives[3]
    return _other_gates_positive(slab) and stretching[0] < 0 < stretching[1]


def _box_contains(outer: PrimitiveIntervals, inner: PrimitiveIntervals) -> bool:
    return all(
        outer_interval[0] <= inner_interval[0] <= inner_interval[1] <= outer_interval[1]
        for outer_interval, inner_interval in zip(outer, inner, strict=True)
    )


@cache
def _adaptive_chart(name: ChartName) -> AdaptiveChart:
    return AdaptiveChart(
        source_name=name,
        cutoff=b59._source_chart(name).cutoff,
        slabs=tuple(_cubic_slab(name, domain) for domain in EXTENSION_SLABS),
    )


@cache
def _endpoint_values() -> EndpointBarrier:
    return EndpointBarrier.model_construct(
        rejected_domain=REJECTED_EXTENSION,
        rejected=cast(
            tuple[diagnostics.DiagnosticSlab, diagnostics.DiagnosticSlab],
            tuple(_diagnostic_slab(name, REJECTED_EXTENSION) for name in CHART_NAMES),
        ),
        point_domain=POINT_BOX_DOMAIN,
        point_boxes=cast(
            tuple[diagnostics.DiagnosticSlab, diagnostics.DiagnosticSlab],
            tuple(_diagnostic_slab(name, POINT_BOX_DOMAIN) for name in CHART_NAMES),
        ),
        h_gamma_assessed=False,
        raw_scout_rejected_h_quarantined=True,
    )


@cache
def _r3_values() -> R3DecompositionLedger:
    horizon = EXTENSION_WINDOW[1]
    transfer = _stretching_transfer(horizon)
    terms = (
        6 * transfer.a0 * transfer.z4 * transfer.y,
        6 * transfer.z1 * transfer.z3 * transfer.y,
        6 * transfer.z1 * transfer.z4 * transfer.y,
        3 * transfer.z_ge2**2 * transfer.y,
    )
    total = sum(terms, start=Fraction())
    return R3DecompositionLedger.model_construct(
        horizon=horizon,
        term_values=terms,
        term_digests=cast(
            tuple[Digest, Digest, Digest, Digest], tuple(map(_fraction_digest, terms))
        ),
        one_tail_total=total,
        one_tail_digest=_fraction_digest(total),
        dominant_term="6*A0*z4*Y",
        percentages=cast(
            tuple[PositiveRational, PositiveRational, PositiveRational, PositiveRational],
            tuple(100 * value / total for value in terms),
        ),
    )


def _sumset(left: set[Mode], right: set[Mode]) -> set[Mode]:
    result = {exact._add_modes(left_mode, right_mode) for left_mode in left for right_mode in right}
    result.discard(exact.ZERO_MODE)
    return result


def _self_sumset(modes: set[Mode]) -> set[Mode]:
    result = {
        exact._add_modes(left, right)
        for left, right in combinations_with_replacement(sorted(modes), 2)
    }
    result.discard(exact.ZERO_MODE)
    return result


@cache
def _b68_values() -> B68SupportLedger:
    fields = tail_generator._coefficients(tail_generator._derivatives())
    supports = tuple(len(field) for field in fields)
    digests = tuple(tail_generator._field_digest(field) for field in fields)
    if supports != (*EXPECTED_SUPPORTS, EXPECTED_C4_SUPPORT) or digests != (
        *EXPECTED_DIGESTS,
        EXPECTED_C4_DIGEST,
    ):
        raise ValueError("the exact quartic center changed")
    c0, c1, c2, c3, c4 = map(set, fields)
    sum04 = _sumset(c0, c4)
    sum13 = _sumset(c1, c3)
    sum22 = _self_sumset(c2)
    raw = (
        ("c0_c4", len(c0) * len(c4), sum(exact._negate_mode(mode) in c4 for mode in c0), sum04),
        ("c1_c3", len(c1) * len(c3), sum(exact._negate_mode(mode) in c3 for mode in c1), sum13),
        (
            "c2_c2",
            len(c2) * (len(c2) + 1) // 2,
            sum(exact._negate_mode(mode) in c2 for mode in c2) // 2,
            sum22,
        ),
    )
    components = cast(
        tuple[B68ComponentLedger, B68ComponentLedger, B68ComponentLedger],
        tuple(
            B68ComponentLedger.model_construct(
                name=cast(Literal["c0_c4", "c1_c3", "c2_c2"], name),
                pair_count=pair_count,
                zero_output_records=zero_count,
                signed_envelope=len(envelope),
                representative_envelope=sum(exact._is_representative(mode) for mode in envelope),
            )
            for name, pair_count, zero_count, envelope in raw
        ),
    )
    union = sum04 | sum13 | sum22
    ledger = B68SupportLedger.model_construct(
        c4_support=len(fields[4]),
        c4_digest=tail_generator._field_digest(fields[4]),
        components=components,
        union_pair_count=sum(component.pair_count for component in components),
        union_zero_output_records=sum(component.zero_output_records for component in components),
        union_signed_envelope=len(union),
        union_representative_envelope=sum(exact._is_representative(mode) for mode in union),
        latter_envelopes_inside_first=sum13 <= sum04 and sum22 <= sum04,
        support_only=True,
        no_g4_covector=True,
    )
    observed = tuple(
        (
            component.pair_count,
            component.zero_output_records,
            component.signed_envelope,
            component.representative_envelope,
        )
        for component in ledger.components
    )
    if observed != EXPECTED_B68_COMPONENTS or (
        ledger.union_pair_count,
        ledger.union_zero_output_records,
        ledger.union_signed_envelope,
        ledger.union_representative_envelope,
        ledger.latter_envelopes_inside_first,
    ) != (81_236_769, 4_441, 1_864_210, 932_105, True):
        raise ValueError("the frozen B68 support-only constants changed")
    return ledger


@cache
def _resource_values() -> ScoutResourceLedger:
    return ScoutResourceLedger.model_construct(
        worker_count=32,
        primary_wall_seconds=Decimal("78.83403566898778"),
        replay_wall_seconds=Decimal("81.08050584187731"),
        primary_peak_tree_rss_kib=17_812_084,
        replay_peak_tree_rss_kib=17_739_260,
        build_script_digest="c8535196b8a3db24fc6a902a01103d2364074cbf19cab8f715861333ff4ed858",
        safe_result_digest="b373f7a4156f47c62662276cbca011f48d3a3c1e3c7934310241758c7cb39e61",
        raw_result_digest="b019dbc116012e6e3ddbe90cb7b7b2b31658baf13736106e4ca9a8a6fade5a1f",
        replay_result_digest="48ebed84a019a95cd9333a238727b7015890a0ab7bfc3a092e8084db0d114093",
        action_ledger_digest="ca43f160cc58c03eda34fd894bb0146b245fa6c7c555157bfd481e05dc344c67",
        decomposition_digest="576dbde0b9a3e9f1f31f7a1322fdf1e8ccedc2f64a25662fc312a8828432331d",
        support_ledger_digest="86606372ec9df3f513e5625f81b26d166f230519fe1253ec16935737acce4072",
        b68_ledger_digest="3d1a126eeb0e8899096a2fddec9b1ee47f15233694c13456c2fa18900e461562",
        primary_field_digest="3b1f6d9e508e054f8c4003ce1911895605f14194fc500bc691362d66ee18ff7b",
        replay_field_digest="3b1f6d9e508e054f8c4003ce1911895605f14194fc500bc691362d66ee18ff7b",
        primary_norm_digest="3801fb7cbffaad480d2b9f2080943ab0c7e5bca96ab1ebb47a81e608aa71b763",
        replay_norm_digest="3801fb7cbffaad480d2b9f2080943ab0c7e5bca96ab1ebb47a81e608aa71b763",
        scratch_b66_result_digest="4464159a037c5483b83d5ab0b34e343b492ba89adeeb25db35c72d7ec4dff47a",
        scratch_b66_is_theorem_dependency=False,
        raw_rejected_h_is_theorem_evidence=False,
    )


@cache
def _certificate() -> CubicStretchingTwoCutoffCertificate:
    source = _source_b66_certificate()
    return CubicStretchingTwoCutoffCertificate(
        source_locks=SourceLocks.model_validate(_source_lock_values().model_dump()),
        gradient=CubicGradientLedger.model_validate(_gradient_values().model_dump()),
        actions=ActionValidationLedger.model_validate(_action_values().model_dump()),
        previous_window=source.common_window,
        extension_slabs=EXTENSION_SLABS,
        extension_window=EXTENSION_WINDOW,
        common_window=COMMON_WINDOW,
        charts=cast(
            tuple[AdaptiveChart, AdaptiveChart],
            tuple(_adaptive_chart(name) for name in CHART_NAMES),
        ),
        boundary_improvement=BoundaryImprovementLedger.model_validate(
            _boundary_improvement_values().model_dump()
        ),
        endpoint_barrier=EndpointBarrier.model_validate(_endpoint_values().model_dump()),
        decomposition=R3DecompositionLedger.model_validate(_r3_values().model_dump()),
        b68_support=B68SupportLedger.model_validate(_b68_values().model_dump()),
        resources=ScoutResourceLedger.model_validate(_resource_values().model_dump()),
        nonclaims=NONCLAIMS,
    )


def test_sealed_b66_and_complete_cubic_covector_are_reconstructed() -> None:
    certificate = _certificate()

    assert certificate.source_locks.model_dump() == _source_lock_values().model_dump()
    assert _source_b66_certificate().common_window == b66.COMMON_WINDOW
    gradient = certificate.gradient
    assert gradient.input_supports == EXPECTED_SUPPORTS
    assert gradient.pair_counts == EXPECTED_PAIR_COUNTS
    assert gradient.gradient_support == EXPECTED_GRADIENT_SUPPORT
    assert gradient.gradient_digest == EXPECTED_GRADIENT_DIGEST
    assert gradient.k3_squared_digest == EXPECTED_K3_SQUARED_DIGEST
    assert gradient.numerator_digest == EXPECTED_K3_NUMERATOR_DIGEST
    assert gradient.denominator_digest == EXPECTED_K3_DENOMINATOR_DIGEST
    assert (gradient.numerator_bits, gradient.denominator_bits) == EXPECTED_K3_BITS
    assert (gradient.k3_upper - 1) ** 2 < gradient.k3_squared < gradient.k3_upper**2
    assert all(
        (
            gradient.replay_exact,
            gradient.zero_vector_cancelled,
            gradient.hermitian,
            gradient.divergence_free,
            gradient.support_inside_complete_envelope,
        )
    )


def test_interpolation_witness_stock_actions_and_replay_are_independent() -> None:
    certificate = _certificate()
    gradient = certificate.gradient
    actions = certificate.actions

    assert gradient.witness_support == EXPECTED_WITNESS_SUPPORT
    assert gradient.witness_digest == EXPECTED_WITNESS_DIGEST
    assert gradient.witness_exact
    assert gradient.interpolation_value == EXPECTED_INTERPOLATION_VALUE
    assert gradient.interpolation_digest == EXPECTED_INTERPOLATION_DIGEST
    assert gradient.interpolation_exact
    assert actions.sample_modes == EXPECTED_SAMPLE_MODES
    assert actions.sample_direction_count == 24
    assert actions.sample_action_digest == EXPECTED_SAMPLE_ACTION_DIGEST
    assert actions.lookup_stock_pairing_equal
    assert actions.outside_direction_count == 4
    assert actions.outside_actions_zero
    assert _build_gradient(PRIMARY_TASK_COUNT) == _build_gradient(REPLAY_TASK_COUNT)


def test_cubic_transfer_preserves_b66_nonstretching_radii_and_exact_r3() -> None:
    certificate = _certificate()

    for chart in certificate.charts:
        for slab in chart.slabs:
            previous = b66._transfer_errors(chart.source_name, slab.domain[1])
            refined = slab.enclosure.transfer_errors
            assert refined[:3] == previous[:3]
            assert refined[4] == previous[4]
            assert refined[3] == slab.stretching_transfer.total_stretching_transfer
            transfer = slab.stretching_transfer
            assert transfer.total_stretching_transfer < transfer.b66_stretching_transfer
            assert transfer.total_stretching_transfer == sum(
                (
                    transfer.g0_linear,
                    transfer.g1_linear,
                    transfer.g2_linear,
                    transfer.g3_linear,
                    transfer.nonlinear,
                ),
                start=Fraction(),
            )
    boundary = certificate.boundary_improvement
    assert boundary.horizon == FORMER_B66_REJECTED_RIGHT
    assert boundary.improvement == boundary.removed_nonlinear - boundary.added_g3
    assert boundary.improvement_digest == EXPECTED_BOUNDARY_IMPROVEMENT_DIGEST
    assert boundary.improvement > 0
    decomposition = certificate.decomposition
    assert decomposition.term_digests == EXPECTED_R3_TERM_DIGESTS
    assert decomposition.one_tail_digest == EXPECTED_R3_ONE_TAIL_DIGEST
    assert decomposition.dominant_term == "6*A0*z4*Y"
    assert decomposition.percentages[0] > 80


def test_seven_slabs_join_b66_and_call_vertices_only_after_positive_t() -> None:
    certificate = _certificate()

    assert certificate.previous_window == _source_b66_certificate().common_window
    assert certificate.previous_window[1] == certificate.extension_window[0]
    assert all(left[1] == right[0] for left, right in pairwise(certificate.extension_slabs))
    assert certificate.common_window == COMMON_WINDOW
    for chart_index, chart in enumerate(certificate.charts):
        assert len(chart.slabs) == 7
        for domain_index, slab in enumerate(chart.slabs):
            assert slab.enclosure.primitives[3][0] > 0
            assert _accepted_slab(slab)
            assert (
                slab.vertices.minimum_digest == EXPECTED_MINIMUM_DIGESTS[domain_index][chart_index]
            )
            assert slab.vertices.corner_digest == EXPECTED_CORNER_DIGESTS[domain_index][chart_index]
        assert (
            _fraction_digest(chart.slabs[-1].enclosure.primitives[3][0]) == LAST_ACCEPTED_T_DIGEST
        )


def test_rejected_and_point_models_have_no_vertex_ledger_or_h_claim() -> None:
    barrier = _certificate().endpoint_barrier

    assert barrier.h_gamma_assessed is False
    assert barrier.raw_scout_rejected_h_quarantined
    assert set(EndpointBarrier.model_fields) == {
        "rejected_domain",
        "rejected",
        "point_domain",
        "point_boxes",
        "h_gamma_assessed",
        "raw_scout_rejected_h_quarantined",
    }
    for index, rejected in enumerate(barrier.rejected):
        point = barrier.point_boxes[index]
        assert _stretching_prerequisite_failure(rejected)
        assert _stretching_prerequisite_failure(point)
        assert _fraction_digest(rejected.primitives[3][0]) == REJECTED_T_DIGEST
        assert _fraction_digest(point.primitives[3][0]) == POINT_T_DIGEST
        assert _box_contains(rejected.primitives, point.primitives)


def test_b68_is_support_only_and_resource_provenance_is_quarantined() -> None:
    certificate = _certificate()
    b68 = certificate.b68_support
    resources = certificate.resources

    assert b68.support_only and b68.no_g4_covector
    assert b68.c4_support == EXPECTED_C4_SUPPORT
    assert b68.c4_digest == EXPECTED_C4_DIGEST
    assert b68.union_pair_count == 81_236_769
    assert b68.union_signed_envelope == 1_864_210
    assert b68.union_representative_envelope == 932_105
    assert b68.latter_envelopes_inside_first
    assert resources.primary_field_digest == resources.replay_field_digest
    assert resources.primary_norm_digest == resources.replay_norm_digest
    assert resources.scratch_b66_is_theorem_dependency is False
    assert resources.raw_rejected_h_is_theorem_evidence is False


def test_synchronized_source_math_schedule_endpoint_and_scope_forgeries_fail_closed() -> None:
    certificate = _certificate()

    source_forgery = certificate.model_dump()
    source_forgery["source_locks"]["b66_test_digest"] = "0" * 64
    with pytest.raises(ValidationError, match="source bytes"):
        CubicStretchingTwoCutoffCertificate.model_validate(source_forgery)

    gradient_forgery = certificate.gradient.model_dump()
    gradient_forgery["k3_upper"] = certificate.gradient.k3_upper + 1
    with pytest.raises(ValidationError, match="covector changed"):
        CubicGradientLedger.model_validate(gradient_forgery)

    action_forgery = certificate.actions.model_dump()
    action_forgery["sample_action_digest"] = "0" * 64
    with pytest.raises(ValidationError, match="stock-action"):
        ActionValidationLedger.model_validate(action_forgery)

    transfer = certificate.charts[0].slabs[0].stretching_transfer
    transfer_forgery = transfer.model_dump()
    transfer_forgery["total_stretching_transfer"] = transfer.total_stretching_transfer + Fraction(1)
    with pytest.raises(ValidationError, match="transfer changed"):
        CubicTransferLedger.model_validate(transfer_forgery)

    boundary_forgery = certificate.boundary_improvement.model_dump()
    boundary_forgery["improvement"] = certificate.boundary_improvement.improvement + Fraction(1)
    with pytest.raises(ValidationError, match="boundary improvement"):
        BoundaryImprovementLedger.model_validate(boundary_forgery)

    slab = certificate.charts[0].slabs[0]
    slab_forgery = slab.model_dump()
    slab_forgery["vertices"]["minimum"] = slab.vertices.minimum + Fraction(1)
    with pytest.raises(ValidationError, match="accepted B67 vertex minimum"):
        CubicSlab.model_validate(slab_forgery)

    endpoint_forgery = certificate.endpoint_barrier.model_dump()
    primitives = list(certificate.endpoint_barrier.rejected[0].primitives)
    primitives[3] = (Fraction(1), primitives[3][1])
    forged_primitives = cast(PrimitiveIntervals, tuple(primitives))
    endpoint_forgery["rejected"][0]["primitives"] = forged_primitives
    endpoint_forgery["rejected"][0]["signal"], endpoint_forgery["rejected"][0]["gamma"] = (
        b59._diagnostic_intervals(forged_primitives)
    )
    endpoint_forgery["rejected"][0]["p2"] = b59._p2_interval(
        forged_primitives,
        certificate.endpoint_barrier.rejected[0].cutoff,
    )
    with pytest.raises(ValidationError, match="stretching-prerequisite barrier"):
        EndpointBarrier.model_validate(endpoint_forgery)

    b68_forgery = certificate.b68_support.model_dump()
    b68_forgery["union_pair_count"] = certificate.b68_support.union_pair_count + 1
    with pytest.raises(ValidationError, match="support-only"):
        B68SupportLedger.model_validate(b68_forgery)

    schedule_forgery = certificate.model_dump()
    schedule_forgery["extension_slabs"] = certificate.extension_slabs[:-1]
    with pytest.raises(ValidationError, match="schedule or theorem boundary"):
        CubicStretchingTwoCutoffCertificate.model_validate(schedule_forgery)

    resource_forgery = certificate.resources.model_dump()
    resource_forgery["scratch_b66_is_theorem_dependency"] = True
    with pytest.raises(ValidationError):
        ScoutResourceLedger.model_validate(resource_forgery)

    scope_forgery = certificate.model_dump()
    scope_forgery["nonclaims"] = certificate.nonclaims[:-1]
    with pytest.raises(ValidationError, match="nonclaims"):
        CubicStretchingTwoCutoffCertificate.model_validate(scope_forgery)


def test_proof_records_cubic_window_and_exact_truth_boundary() -> None:
    assert PROOF_PATH.exists()
    proof = PROOF_PATH.read_text()
    required_phrases = (
        "D^2S(c_0)[c_3,e]+D^2S(c_1)[c_2,e]",
        "no factor of two",
        "There is no division by `|k|^2`",
        "7,478,772",
        "430,358",
        "793,324,980,405,253,813,937",
        "128-task",
        "191-task",
        "[2e-9,3.637404e-6]",
        "`T_->0` before",
        "H_gamma is unassessed",
        "raw rejected-H fields are quarantined",
        "support-only B68",
        "no g4 covector or horizon claim",
        "no global regularity theorem",
        "no Clay solution",
    )
    for phrase in required_phrases:
        assert phrase in proof, phrase
