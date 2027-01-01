from __future__ import annotations

import hashlib
import math
import multiprocessing as mp
import os
import sys
from decimal import Decimal
from fractions import Fraction
from functools import cache
from itertools import pairwise
from pathlib import Path
from typing import Annotated, Literal, Self, cast

import b57_two_scale_p4_diagnostics_generator as diagnostics
import b57_two_scale_p4_generator as tail_generator
import pytest
import test_b59_adaptive_two_cutoff_window as b59
import test_b62_hilbert_flux_two_cutoff_window as b62
import test_b63_affine_stretching_two_cutoff_window as b63
import test_b64_quadratic_stretching_two_cutoff_window as b64
import test_b65_vertex_h_gamma_two_cutoff_window as b65
import test_finite_support_clean_edge_obstruction as exact
import test_h1_compact_h2_bounded_p1_neighborhood as low_projection
import test_moving_normal_residual_sign_obstruction as moving
import test_temporal_bernstein_initial_jet_obstruction as jet
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

type Rational = Fraction
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type PositiveInteger = Annotated[int, Field(gt=0)]
type NonnegativeInteger = Annotated[int, Field(ge=0)]
type Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
type Interval = tuple[Rational, Rational]
type ExactField = exact.ExactField
type ExactVector = exact.ExactVector
type Mode = exact.Mode
type PrimitiveIntervals = diagnostics.PrimitiveIntervals
type ErrorQuintet = diagnostics.ErrorQuintet
type ScopeStatement = Annotated[str, Field(min_length=1)]
type ChartName = Literal["high", "low"]
type CornerValues = tuple[Rational, ...]
type VertexBits = tuple[Literal[0, 1], Literal[0, 1], Literal[0, 1], Literal[0, 1], Literal[0, 1]]
type WorkerRange = tuple[int, int, int]
type WorkerResult = tuple[int, ExactField, ExactField]
type ModeValue = tuple[Mode, ExactVector]
type WitnessSpecification = tuple[tuple[Mode, int, exact.Gaussian], ...]

sys.set_int_max_str_digits(0)
REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
SOURCE_B65_PROOF_PATH = REPOSITORY_ROOT / "proofs/b65-vertex-h-gamma-two-cutoff-window.md"
SOURCE_B65_TEST_PATH = REPOSITORY_ROOT / "tests/test_b65_vertex_h_gamma_two_cutoff_window.py"
PROOF_PATH = REPOSITORY_ROOT / "proofs/b66-affine-flux-two-cutoff-window.md"
SOURCE_B65_PROOF_DIGEST = "b93d9875fe07ea9383c308c40d4cef3fd33cee644b5b6d4c93a556b641bd5a8d"
SOURCE_B65_TEST_DIGEST = "03b0a573ca26426ec29c4750674af7d9ae83d4b7a8f1cdf313c6575511963011"
CHART_NAMES: tuple[ChartName, ChartName] = ("high", "low")
CUTOFFS = (17_576, 8_788)
EXPECTED_C0_SUPPORT = 44
EXPECTED_C0_DIGEST = "2a0cd26a1536110f4619a73a2c13ff88b9571a0d16ef08eecbcb1f78275ba608"
EXPECTED_C1_SUPPORT = 658
EXPECTED_C1_DIGEST = "d6b2f9295fe8163b04738881a88fb8bebdf633078cd21dc908b1c73897b009df"
EXPECTED_REPRESENTATIVE_COUNT = 5_214
EXPECTED_DIRECTION_COUNT = 4 * EXPECTED_REPRESENTATIVE_COUNT
EXPECTED_GRADIENT_SUPPORTS = (5_046, 3_734)
EXPECTED_GRADIENT_DIGESTS = (
    "3bc97e37976dcde29fac7c3e7f014def1ca0bfa91e63ea9e6c7b40409c5da05e",
    "f5382ef9be71e1d62b6425262ed539987dde10f0d5ec863844f685d1f38bf2ec",
)
EXPECTED_K_F1_SQUARED_DIGESTS = (
    "ac046195176c91e99b11dd36ae1757a73e73c026db36491ea1d7be16a3fae181",
    "280eccf65c5840c3f758c092c24a58184a7c644375ffb9156f94cbf51e038dd7",
)
EXPECTED_K_F1_NUMERATOR_DIGESTS = (
    "fa202e97d9f807486f8e018cc151d9cde3e1bec347a8b021619dbe4c1a220d59",
    "a5da231cb38a66192401e74e6387d534974dd01e628e1eedbb5d8d364523d6fe",
)
EXPECTED_K_F1_DENOMINATOR_DIGESTS = (
    "cca7b612092087abc21b43647cbda609b18f1bae5a1624d6c18990f56d600b10",
    "dd8dd4b05ba664532f274125b54220959bf6d4774c86fffdf8f53630e01b9795",
)
EXPECTED_K_F1_BITS = ((28_825, 28_769), (22_897, 22_839))
K_F1_UPPERS = (251_775_060, 516_260_860)
PRIMARY_TASK_COUNT = 128
REPLAY_TASK_COUNT = 191
WORKER_COUNT = min(32, os.cpu_count() or 1)
EXPECTED_EQUALITY_MODES: tuple[Mode, Mode] = ((0, 8_788, 0), (0, 17_576, 0))
EXPECTED_SAMPLE_MODES: tuple[Mode, ...] = (
    (0, 0, 1),
    (0, 0, 2),
    (9_568, -15_054, 0),
    (20_059, 4_147, 1),
    (32_955, 35_152, 1),
    (84_162, 9_802, 0),
    *EXPECTED_EQUALITY_MODES,
)
EXPECTED_SAMPLE_ACTION_DIGEST = "c7fd81e084296662650ce91dcb41d6fd23a85a694c3aa3a510cd33b6ec84418a"
EXPECTED_OUTSIDE_MODE: Mode = (1, 2, 4)
SMALL_WITNESS_CUTOFF = 2
EXPECTED_SMALL_WITNESS_SUPPORT = 20
EXPECTED_SMALL_WITNESS_DIGEST = "5931799e783d922a67a256b1a9a93c3937386ee57f53b5afe69449edba13623b"
PICOSECOND = Fraction(1, 1_000_000_000_000)
EXTENSION_SLABS: tuple[Interval, ...] = tuple(
    (left * PICOSECOND, right * PICOSECOND)
    for left, right in (
        (2_158_305, 3_259_897),
        (3_259_897, 3_534_627),
        (3_534_627, 3_591_014),
        (3_591_014, 3_602_141),
        (3_602_141, 3_604_319),
        (3_604_319, 3_604_745),
        (3_604_745, 3_604_828),
        (3_604_828, 3_604_845),
        (3_604_845, 3_604_848),
        (3_604_848, 3_604_849),
    )
)
EXTENSION_WINDOW = (2_158_305 * PICOSECOND, 3_604_849 * PICOSECOND)
COMMON_WINDOW = (2_000 * PICOSECOND, 3_604_849 * PICOSECOND)
REJECTED_EXTENSION = (3_604_849 * PICOSECOND, 3_604_850 * PICOSECOND)
POINT_BOX_DOMAIN = (3_604_850 * PICOSECOND, 3_604_850 * PICOSECOND)
TRANSFER_COMPARISON_TIME = 2_158_306 * PICOSECOND
EXPECTED_ACCEPTED_MINIMUM_DIGESTS: tuple[tuple[Digest, Digest], ...] = (
    (
        "3558a929e6b5e483c7b023291d72da73a380c2c7e3850900d17ca3d5fe028297",
        "e64f3f487c6cc730837b6fea31ec00fb37e382ad98f68ea06d2033f7392640bf",
    ),
    (
        "46714631d35530958ff9be1d2013f8d8bc7db2306ba680d96816a804a3f5199e",
        "656213f1180453f8fac9df124fda478fbe85a330534a3eb86b4f09899cc95817",
    ),
    (
        "0c7da80bc8223d2c6b0549339018bde9f4718a29fd60189f454dc3c2888bd7f2",
        "6095ac0f9069280f8b9b39b4a1691d607cfd5732ae039e4fee4faa41d41e5a72",
    ),
    (
        "731625fc2d47315b0cf01f9681c50773270929034357e202424cef3f5bfeb678",
        "5ab8c66f4237c4ffccdfc545bf3484d5bbf468349d20b6a9be9aa589f8723013",
    ),
    (
        "7232e16c988786657426a69d5796e45f870a09f73503c823b512c43220c7c54e",
        "566329e40dddcb409c5be855012318e301f7e6cfb84d3a015ddd4c79ea94f325",
    ),
    (
        "183bc0928c011db26fabbdc9aae002ff00c0a82117b5e560168d5a43db2c8e71",
        "aaeb0dc493dd431c4853f21fe7aef4248de765a25ea83dd9125b90a9a2150a67",
    ),
    (
        "9aaf6647dea4bede4d97cf44d96e4c6c9d5edad4346a56c7a488d70ae4c82cdf",
        "274ce6d0bfa5678fc5e8d95fa6b78509deb5fd1a12943f70cbd5b54eab11410b",
    ),
    (
        "59108db9f8c93a0af23f53ed875acbde7186f348c306c86ac827303c5ad376d4",
        "a8f73ce57ba9674e0f5125628b148600380af3ac498c3caaf24802f4dc2f0b7d",
    ),
    (
        "4075c9dc4b285373be7ee3960bbbeb1d388cc74a1b738b2e6c52d978220d6c03",
        "3530778d3a426ddf36c266d778ab9f17fd44a52073b8e35dbf4de42a5337e067",
    ),
    (
        "4328bfa2767c09bf48aed49bef9229ae595abcf923274a94fd7750913f54e8cd",
        "4cc836df60994b1e4fc9e1e0b0f325af39a50ec146ee7749cadedccd8c83cd12",
    ),
)
EXPECTED_ACCEPTED_CORNER_DIGESTS: tuple[tuple[Digest, Digest], ...] = (
    (
        "d1d1599c5552e853b407aa8074c47daf392d39df56d1414cfdb196b7359806f2",
        "69bab2a9a8fca4c579e42e9bee53a6944772e9624a2af99431eabe2b524916e5",
    ),
    (
        "3201c59d55590d4eab5ccbaf20a2a2559fc400cb251c43c165a983d165623128",
        "ebe36e923370e9db8fffd1c55d8f5e89a41716bf39e157709fdec142fd4f8599",
    ),
    (
        "13328f10a750b04ba812fe526080310483b6ecf8ee8bdd431867d9cfb0c9dbda",
        "44c8374affc1dd29c78c4514756cfd6aba709a7b0039fdd73eb43c2cebce6689",
    ),
    (
        "f453dddbbbbb766f8bc9be58e3cb9c2567320577e781f381e2a98e8e83a5eb1f",
        "c300e4391950fc220c9966a5de03bc78aa63070d4e2ec20c0059b61f13392e12",
    ),
    (
        "278f8e6a2b68dbf96729f0a76570fbc7ef25694e4d441a4461e539735521aadf",
        "504fba9585a9701a0be24b0957885a0de1385a2732572f1b6d4ab8deec18432a",
    ),
    (
        "7851c68ccd0cec97e9f97d6e60c5bb6a1b41c293f6e47592a0e82eba50844da6",
        "45d69973ca70be2a9f25b9c2599904940a2d6947410e17cac5e92e563e25bdd5",
    ),
    (
        "f6377e34cdd4691b0b57fb3567b52ce2126e9191bfee8531c728ed3876387014",
        "9ad168a84d55d77b29984377186311fab52be479fc50f0351b753a47bf216416",
    ),
    (
        "d62cfaf6a0bbe740249ccc1a336419de36a0ba0634656e391b067df9df8196ee",
        "46a4139db8373085e86ca12ebecd47d33ea8f8c67e43061476ca92dea8d7330e",
    ),
    (
        "ca603c9ff955dbab03c10b4a9e6b44bb08283c769c58aecca1fb2f4451dbb5bd",
        "98e26b3fda8774e225dcb6d87e8f22e196feeeec373d6b91c952e318cfd06da7",
    ),
    (
        "53d40f0c5e785455889b51952ebe196a6272ed3ad03cca6cad0e4af9ce530c24",
        "dbe230e50169dc7393abe7160d0cf9f6dc40d9f41d91d306fedbbed8df1956fb",
    ),
)
EXPECTED_TRANSFER_COMPARISON_DIGESTS = (
    (
        "d67e38a3a1f5a5a1bf7543abb53be6c8cb31c5f5bf01098ba27fab94913a3b45",
        "0d0226a503bfe749b9698c905760663312b44ae7d35174d96f53390240d64813",
        "9e3e168be1265aa20a0b88dae81119b2f983d7354bfa0770066c706c9cb908ea",
    ),
    (
        "85fed1006d5f3731b428b0fbec53f23ea3f488eb49f36d5f85128b7825afa7e3",
        "f258758c470ee7a0af9af538244115bafe0083ca6a74cbdfb30e4936f711db7c",
        "9e3e168be1265aa20a0b88dae81119b2f983d7354bfa0770066c706c9cb908ea",
    ),
)
LAST_ACCEPTED_T_LOWER_DIGEST = "9d528014045022522a93150fbf641bab184119c0f17b16dd1fb6993941da57a3"
REJECTED_T_LOWER_DIGEST = "a9a9f78913c95cd485e761db0132af720cb30c18b4586b12fbf347af5ef4ef21"
POINT_T_LOWER_DIGEST = "b86725b6c2770b4476b48a654faea603cef8e35986e81bb75cfb3459d8e26e0e"
NONCLAIMS = (
    "no Gamma crossing theorem",
    "no recurrence theorem",
    "no open-ball theorem",
    "no P1 estimate or critical Morrey control",
    "no arbitrary-data continuation",
    "no statement beyond the certified slab union",
    "the rejected extension is enclosure insufficiency, not an opposite-sign theorem",
    "no sub-picosecond optimality claim",
    "no blowup theorem",
    "no global regularity theorem",
    "no Clay solution",
)

_WORKER_C0: ExactField = {}
_WORKER_C1: ExactField = {}
_WORKER_MODES: tuple[Mode, ...] = ()


class _SourceLockValues(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    b65_proof_digest: Digest
    b65_test_digest: Digest
    b64_proof_digest: Digest
    b64_test_digest: Digest


class SourceLocks(_SourceLockValues):
    @model_validator(mode="after")
    def reconstructs_sealed_b65(self) -> Self:
        if self.model_dump() != _source_lock_values().model_dump():
            raise ValueError("the sealed B65 source bytes or transitive locks changed")
        return self


class ProjectionLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    rule: Literal["mode_squared <= cutoff_squared"]
    equality_modes: tuple[Mode, Mode]
    representative_equality_counts: tuple[PositiveInteger, PositiveInteger]
    synthetic_equality_included: tuple[bool, bool]
    synthetic_outside_excluded: tuple[bool, bool]
    zero_coordinate_actions: tuple[tuple[Rational, Rational], ...]

    @model_validator(mode="after")
    def reconstructs_projection_boundary(self) -> Self:
        if self != _projection_values():
            raise ValueError("the cutoff equality-shell or zero-mode convention changed")
        return self


class AffineFluxGradientLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    source_name: ChartName
    cutoff: PositiveInteger
    c0_support: PositiveInteger
    c0_digest: Digest
    c1_support: PositiveInteger
    c1_digest: Digest
    representative_count: PositiveInteger
    direction_count: PositiveInteger
    gradient_support: PositiveInteger
    gradient_digest: Digest
    equality_shell_count: NonnegativeInteger
    k_f1_squared: PositiveRational
    k_f1_squared_digest: Digest
    numerator_digest: Digest
    denominator_digest: Digest
    numerator_bits: PositiveInteger
    denominator_bits: PositiveInteger
    k_f1_upper: PositiveInteger
    primary_task_count: PositiveInteger
    replay_task_count: PositiveInteger
    replay_exact: bool
    zero_mode_absent: bool
    hermitian: bool
    divergence_free: bool
    support_complete: bool

    @model_validator(mode="after")
    def reconstructs_exact_affine_flux_covector(self) -> Self:
        if self != _gradient_values(self.source_name):
            raise ValueError("the exact affine cutoff-flux covector changed")
        return self


class ActionValidationLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    sample_modes: tuple[Mode, ...]
    sample_direction_count: PositiveInteger
    sample_action_digest: Digest
    optimized_stock_pairing_equal: bool
    outside_mode: Mode
    outside_direction_count: PositiveInteger
    outside_actions_zero: bool
    small_witness_support: PositiveInteger
    small_witness_digest: Digest
    small_witness_full_equality: bool
    small_witness_zero_cancelled: bool

    @model_validator(mode="after")
    def reconstructs_stock_actions(self) -> Self:
        if self != _action_validation_values():
            raise ValueError("the stock cutoff-flux Hessian validation changed")
        return self


class AffineFluxTransferLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    source_name: ChartName
    cutoff: PositiveInteger
    horizon: PositiveRational
    a0: PositiveRational
    z: PositiveRational
    z_ge2: PositiveRational
    y: PositiveRational
    expansion_remainder: PositiveRational
    g0_linear_transfer: PositiveRational
    g1_affine_transfer: PositiveRational
    nonlinear_transfer: PositiveRational
    total_flux_transfer: PositiveRational
    old_flux_transfer: PositiveRational
    removed_c1_cross_radius: PositiveRational

    @model_validator(mode="after")
    def reconstructs_affine_flux_transfer(self) -> Self:
        if self != _flux_transfer(self.source_name, self.horizon):
            raise ValueError("the exact affine cutoff-flux transfer changed")
        return self


class VertexLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    source_name: ChartName
    domain: Interval
    primitive_box: PrimitiveIntervals
    corner_values: CornerValues
    minimum: Rational
    minimum_digest: Digest
    corner_digest: Digest
    minimizing_index: NonnegativeInteger
    minimizing_vertex: VertexBits

    @model_validator(mode="after")
    def reconstructs_vertex_minimum(self) -> Self:
        if self != _vertex_values(self.source_name, self.domain):
            raise ValueError("all 32 exact B66 H_gamma vertices must be reconstructed")
        return self


class AffineFluxSlab(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    source_name: ChartName
    domain: Interval
    flux_transfer: AffineFluxTransferLedger
    enclosure: diagnostics.DiagnosticSlab
    vertices: VertexLedger

    @model_validator(mode="after")
    def reconstructs_exact_local_slab(self) -> Self:
        if self != _affine_slab(self.source_name, self.domain):
            raise ValueError("the exact B66 affine-flux slab changed")
        return self


class AdaptiveChart(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    source_name: ChartName
    cutoff: PositiveInteger
    slabs: tuple[AffineFluxSlab, ...]

    @model_validator(mode="after")
    def reconstructs_positive_chart(self) -> Self:
        expected = tuple(_affine_slab(self.source_name, domain) for domain in EXTENSION_SLABS)
        if self.cutoff != b59._source_chart(self.source_name).cutoff or self.slabs != expected:
            raise ValueError("the exact B66 chart or cutoff changed")
        if not all(_accepted_slab(slab) for slab in self.slabs):
            raise ValueError("an accepted B66 slab lost a required sign")
        return self


class EndpointBarrier(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    rejected_domain: Interval
    rejected: tuple[diagnostics.DiagnosticSlab, diagnostics.DiagnosticSlab]
    point_domain: Interval
    point_boxes: tuple[diagnostics.DiagnosticSlab, diagnostics.DiagnosticSlab]

    @model_validator(mode="after")
    def reconstructs_stretching_prerequisite_barrier(self) -> Self:
        if self != _endpoint_barrier_values():
            raise ValueError("the adjacent stretching-prerequisite barrier changed")
        if not all(
            _stretching_prerequisite_failure(slab) for slab in (*self.rejected, *self.point_boxes)
        ):
            raise ValueError("the adjacent or point box lost its exact stretching classification")
        if not all(
            _box_contains(rejected.primitives, point.primitives)
            for rejected, point in zip(self.rejected, self.point_boxes, strict=True)
        ):
            raise ValueError("the rejected boxes stopped containing the endpoint point boxes")
        return self


class ScoutResourceLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    worker_count: PositiveInteger
    primary_wall_seconds: Decimal
    primary_child_cpu_seconds: Decimal
    primary_peak_tree_pss_kib: PositiveInteger
    primary_peak_tree_rss_kib: PositiveInteger
    build_script_digest: Digest
    primary_result_digest: Digest
    replay_result_digest: Digest
    window_result_digest: Digest
    transfer_result_digest: Digest
    field_artifact_digests: tuple[Digest, Digest]
    norm_artifact_digests: tuple[Digest, Digest]

    @model_validator(mode="after")
    def matches_exact_scout_provenance(self) -> Self:
        if self != _resource_values():
            raise ValueError("the B66 exact scout resource or artifact ledger changed")
        return self


class AffineFluxTwoCutoffCertificate(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    source_locks: SourceLocks
    projection: ProjectionLedger
    gradients: tuple[AffineFluxGradientLedger, AffineFluxGradientLedger]
    action_validation: ActionValidationLedger
    comparison_time: PositiveRational
    comparison_transfers: tuple[AffineFluxTransferLedger, AffineFluxTransferLedger]
    previous_window: Interval
    extension_slabs: tuple[Interval, ...]
    extension_window: Interval
    common_window: Interval
    charts: tuple[AdaptiveChart, AdaptiveChart]
    endpoint_barrier: EndpointBarrier
    resources: ScoutResourceLedger
    nonclaims: tuple[ScopeStatement, ...]

    @model_validator(mode="after")
    def reconstructs_affine_flux_window(self) -> Self:
        source = _source_b65_certificate()
        expected_gradients = tuple(_gradient_values(name) for name in CHART_NAMES)
        expected_transfers = tuple(
            _flux_transfer(name, TRANSFER_COMPARISON_TIME) for name in CHART_NAMES
        )
        expected_charts = tuple(_adaptive_chart(name) for name in CHART_NAMES)
        if self.source_locks.model_dump() != _source_lock_values().model_dump():
            raise ValueError("the B66 source locks changed")
        if self.projection != _projection_values() or self.gradients != expected_gradients:
            raise ValueError("the B66 projection or gradients changed")
        if self.action_validation != _action_validation_values():
            raise ValueError("the B66 action validation changed")
        if (
            self.comparison_time != TRANSFER_COMPARISON_TIME
            or self.comparison_transfers != expected_transfers
        ):
            raise ValueError("the B66 transfer comparison changed")
        if (
            self.previous_window,
            self.extension_slabs,
            self.extension_window,
            self.common_window,
        ) != (source.common_window, EXTENSION_SLABS, EXTENSION_WINDOW, COMMON_WINDOW):
            raise ValueError("the B66 schedule or theorem boundary changed")
        if any(left[1] != right[0] for left, right in pairwise(EXTENSION_SLABS)):
            raise ValueError("the B66 extension schedule is not contiguous")
        if self.previous_window[1] != self.extension_window[0] or self.charts != expected_charts:
            raise ValueError("the B65/B66 join or exact charts changed")
        if self.endpoint_barrier != _endpoint_barrier_values():
            raise ValueError("the B66 endpoint barrier changed")
        if self.resources != _resource_values() or self.nonclaims != NONCLAIMS:
            raise ValueError("the B66 resources or truth boundary changed")
        return self


def _sha256(path: Path) -> Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _fraction_digest(value: Rational) -> Digest:
    return hashlib.sha256(f"{value.numerator}/{value.denominator}".encode()).hexdigest()


def _integer_digest(value: int) -> Digest:
    return hashlib.sha256(str(value).encode()).hexdigest()


@cache
def _source_lock_values() -> _SourceLockValues:
    proof_digest = _sha256(SOURCE_B65_PROOF_PATH)
    test_digest = _sha256(SOURCE_B65_TEST_PATH)
    if (proof_digest, test_digest) != (SOURCE_B65_PROOF_DIGEST, SOURCE_B65_TEST_DIGEST):
        raise ValueError("the sealed B65 source bytes changed")
    source = b65._certificate()
    return _SourceLockValues(
        b65_proof_digest=proof_digest,
        b65_test_digest=test_digest,
        b64_proof_digest=source.source_locks.b64_proof_digest,
        b64_test_digest=source.source_locks.b64_test_digest,
    )


@cache
def _source_b65_certificate() -> b65.VertexHGammaTwoCutoffCertificate:
    _source_lock_values()
    return b65._certificate()


@cache
def _normalized_fields() -> tuple[ExactField, ExactField]:
    c0, c1 = b63._normalized_fields()
    fingerprint = (
        len(c0),
        tail_generator._field_digest(c0),
        len(c1),
        tail_generator._field_digest(c1),
    )
    if fingerprint != (
        EXPECTED_C0_SUPPORT,
        EXPECTED_C0_DIGEST,
        EXPECTED_C1_SUPPORT,
        EXPECTED_C1_DIGEST,
    ):
        raise ValueError("the sealed normalized c0/c1 fields changed")
    return c0, c1


@cache
def _representative_modes() -> tuple[Mode, ...]:
    modes = moving._directional_complete_modes(*_normalized_fields())
    if len(modes) != EXPECTED_REPRESENTATIVE_COUNT:
        raise ValueError("the complete affine flux interaction envelope changed")
    equality_modes = tuple(
        mode for mode in modes if any(exact._mode_squared(mode) == cutoff**2 for cutoff in CUTOFFS)
    )
    if equality_modes != EXPECTED_EQUALITY_MODES:
        raise ValueError("the actual cutoff equality-shell interaction modes changed")
    return modes


def _subtract_mode(left: Mode, right: Mode) -> Mode:
    return left[0] - right[0], left[1] - right[1], left[2] - right[2]


def _targeted_triad_pair(
    target: ExactField,
    left: ExactField,
    right: ExactField,
) -> tuple[Rational, Rational]:
    totals = [exact.ZERO_GAUSSIAN, exact.ZERO_GAUSSIAN]
    iterate_left = len(left) <= len(right)
    for target_mode, target_value in target.items():
        mode_squared = exact._mode_squared(target_mode)
        active = (mode_squared <= CUTOFFS[0] ** 2, mode_squared <= CUTOFFS[1] ** 2)
        if not any(active):
            continue
        conjugate = exact._vector_conjugate(target_value)
        if iterate_left:
            for left_mode, left_value in left.items():
                right_mode = _subtract_mode(target_mode, left_mode)
                right_value = right.get(right_mode)
                if right_value is None:
                    continue
                curl = exact._vector_scale(
                    exact._vector_cross(exact._mode_vector(right_mode), right_value),
                    exact.IMAGINARY_UNIT,
                )
                term = exact._vector_dot(conjugate, exact._vector_cross(left_value, curl))
                for index, include in enumerate(active):
                    if include:
                        totals[index] = exact._gaussian_add(totals[index], term)
        else:
            for right_mode, right_value in right.items():
                left_mode = _subtract_mode(target_mode, right_mode)
                matched_left_value = left.get(left_mode)
                if matched_left_value is None:
                    continue
                curl = exact._vector_scale(
                    exact._vector_cross(exact._mode_vector(right_mode), right_value),
                    exact.IMAGINARY_UNIT,
                )
                term = exact._vector_dot(
                    conjugate,
                    exact._vector_cross(matched_left_value, curl),
                )
                for index, include in enumerate(active):
                    if include:
                        totals[index] = exact._gaussian_add(totals[index], term)
    return cast(tuple[Rational, Rational], tuple(moving._real(value) for value in totals))


def _hessian_action_pair(direction: ExactField) -> tuple[Rational, Rational]:
    c0, c1 = _normalized_fields()
    terms = (
        _targeted_triad_pair(c1, direction, c0),
        _targeted_triad_pair(c1, c0, direction),
        _targeted_triad_pair(direction, c1, c0),
        _targeted_triad_pair(direction, c0, c1),
        _targeted_triad_pair(c0, direction, c1),
        _targeted_triad_pair(c0, c1, direction),
    )
    return (
        sum((term[0] for term in terms), start=Fraction()),
        sum((term[1] for term in terms), start=Fraction()),
    )


def _stock_action(
    c0: ExactField,
    c1: ExactField,
    direction: ExactField,
    cutoff: PositiveInteger,
) -> Rational:
    mixed_center = exact._linearized_nonlinear(c0, c1)
    center_direction = exact._linearized_nonlinear(c0, direction)
    affine_direction = exact._linearized_nonlinear(c1, direction)
    return sum(
        (
            jet._l2_inner(
                low_projection._sharp_low(direction, cutoff),
                low_projection._sharp_low(mixed_center, cutoff),
            ),
            jet._l2_inner(
                low_projection._sharp_low(c1, cutoff),
                low_projection._sharp_low(center_direction, cutoff),
            ),
            jet._l2_inner(
                low_projection._sharp_low(c0, cutoff),
                low_projection._sharp_low(affine_direction, cutoff),
            ),
        ),
        start=Fraction(),
    )


def _stock_hessian_action(direction: ExactField, cutoff: PositiveInteger) -> Rational:
    c0, c1 = _normalized_fields()
    return _stock_action(c0, c1, direction, cutoff)


def _mode_gradients(mode: Mode) -> tuple[ExactField, ExactField]:
    results: list[ExactField] = [{}, {}]
    for basis in exact._integer_transverse_basis(mode):
        for phase in (moving.REAL_PHASE, moving.IMAGINARY_PHASE):
            direction = exact._direction_field(mode, basis, phase)
            actions = _hessian_action_pair(direction)
            denominator = jet._l2_inner(direction, direction)
            for index, action in enumerate(actions):
                if action:
                    results[index] = moving._add(
                        results[index],
                        tail_generator._scale(direction, action / denominator),
                    )
    allowed = {mode, exact._negate_mode(mode)}
    if any(not set(result) <= allowed for result in results):
        raise ValueError("a mode covector escaped its real Hermitian direction")
    return results[0], results[1]


def _worker_ranges(length: PositiveInteger, task_count: PositiveInteger) -> tuple[WorkerRange, ...]:
    chunk = (length + task_count - 1) // task_count
    return tuple(
        (index, start, min(start + chunk, length))
        for index, start in enumerate(range(0, length, chunk))
    )


def _initialize_worker(c0: ExactField, c1: ExactField, modes: tuple[Mode, ...]) -> None:
    global _WORKER_C0, _WORKER_C1, _WORKER_MODES
    _WORKER_C0, _WORKER_C1, _WORKER_MODES = c0, c1, modes
    _normalized_fields.cache_clear()
    _normalized_fields()


def _worker(indexed_range: WorkerRange) -> WorkerResult:
    task, start, stop = indexed_range
    partials: tuple[ExactField, ExactField] = ({}, {})
    for mode in _WORKER_MODES[start:stop]:
        contributions = _mode_gradients(mode)
        for index, contribution in enumerate(contributions):
            if set(partials[index]) & set(contribution):
                raise ValueError("deterministic worker mode ranges overlapped")
            partials[index].update(contribution)
    return task, partials[0], partials[1]


@cache
def _build_gradients(task_count: PositiveInteger) -> tuple[ExactField, ExactField]:
    global _WORKER_C0, _WORKER_C1, _WORKER_MODES
    _source_b65_certificate()
    c0, c1 = _normalized_fields()
    modes = _representative_modes()
    _WORKER_C0, _WORKER_C1, _WORKER_MODES = c0, c1, modes
    results: tuple[ExactField, ExactField] = ({}, {})
    context = mp.get_context("fork")
    with context.Pool(
        processes=WORKER_COUNT,
        initializer=_initialize_worker,
        initargs=(c0, c1, modes),
    ) as pool:
        for _, high, low in pool.imap(
            _worker,
            _worker_ranges(len(modes), task_count),
            chunksize=1,
        ):
            for index, partial in enumerate((high, low)):
                if set(results[index]) & set(partial):
                    raise ValueError("deterministic task merges overlapped")
                results[index].update(partial)
    return results


def _weighted_gradient(gradient: ExactField) -> ExactField:
    dilation = tail_generator.COMMON_DILATION
    return {
        mode: exact._vector_scale(
            value,
            (Fraction(dilation**2, dilation**2 + exact._mode_squared(mode)), Fraction()),
        )
        for mode, value in gradient.items()
    }


def _strict_ceiling(square: PositiveRational) -> PositiveInteger:
    upper = math.isqrt(square.numerator // square.denominator) + 1
    if not ((upper - 1) ** 2 < square < upper**2):
        raise ValueError("the affine cutoff-flux Hilbert ceiling is not strict")
    return upper


def _field_checks(gradient: ExactField) -> tuple[bool, bool, bool, bool]:
    modes = _representative_modes()
    envelope = set(modes) | {exact._negate_mode(mode) for mode in modes}
    zero_absent = exact.ZERO_MODE not in gradient
    hermitian = all(
        gradient.get(exact._negate_mode(mode)) == exact._vector_conjugate(value)
        for mode, value in gradient.items()
    )
    divergence_free = all(
        exact._vector_dot(exact._mode_vector(mode), value) == exact.ZERO_GAUSSIAN
        for mode, value in gradient.items()
    )
    return zero_absent, hermitian, divergence_free, set(gradient) <= envelope


@cache
def _gradient_values(name: ChartName) -> AffineFluxGradientLedger:
    index = CHART_NAMES.index(name)
    gradient = _build_gradients(PRIMARY_TASK_COUNT)[index]
    replay = _build_gradients(REPLAY_TASK_COUNT)[index]
    square = jet._l2_inner(_weighted_gradient(gradient), _weighted_gradient(gradient))
    checks = _field_checks(gradient)
    ledger = AffineFluxGradientLedger.model_construct(
        source_name=name,
        cutoff=CUTOFFS[index],
        c0_support=EXPECTED_C0_SUPPORT,
        c0_digest=EXPECTED_C0_DIGEST,
        c1_support=EXPECTED_C1_SUPPORT,
        c1_digest=EXPECTED_C1_DIGEST,
        representative_count=len(_representative_modes()),
        direction_count=4 * len(_representative_modes()),
        gradient_support=len(gradient),
        gradient_digest=tail_generator._field_digest(gradient),
        equality_shell_count=sum(
            exact._mode_squared(mode) == CUTOFFS[index] ** 2 for mode in gradient
        ),
        k_f1_squared=square,
        k_f1_squared_digest=_fraction_digest(square),
        numerator_digest=_integer_digest(square.numerator),
        denominator_digest=_integer_digest(square.denominator),
        numerator_bits=square.numerator.bit_length(),
        denominator_bits=square.denominator.bit_length(),
        k_f1_upper=_strict_ceiling(square),
        primary_task_count=PRIMARY_TASK_COUNT,
        replay_task_count=REPLAY_TASK_COUNT,
        replay_exact=gradient == replay,
        zero_mode_absent=checks[0],
        hermitian=checks[1],
        divergence_free=checks[2],
        support_complete=checks[3],
    )
    expected = (
        EXPECTED_GRADIENT_SUPPORTS[index],
        EXPECTED_GRADIENT_DIGESTS[index],
        EXPECTED_K_F1_SQUARED_DIGESTS[index],
        EXPECTED_K_F1_NUMERATOR_DIGESTS[index],
        EXPECTED_K_F1_DENOMINATOR_DIGESTS[index],
        *EXPECTED_K_F1_BITS[index],
        K_F1_UPPERS[index],
    )
    observed = (
        ledger.gradient_support,
        ledger.gradient_digest,
        ledger.k_f1_squared_digest,
        ledger.numerator_digest,
        ledger.denominator_digest,
        ledger.numerator_bits,
        ledger.denominator_bits,
        ledger.k_f1_upper,
    )
    if observed != expected or not all((*checks, ledger.replay_exact)):
        raise ValueError("the frozen exact affine cutoff-flux constants changed")
    return ledger


@cache
def _projection_values() -> ProjectionLedger:
    modes = _representative_modes()
    equality_counts = tuple(
        sum(exact._mode_squared(mode) == cutoff**2 for mode in modes) for cutoff in CUTOFFS
    )
    equality_included: list[bool] = []
    outside_excluded: list[bool] = []
    for cutoff in CUTOFFS:
        equality = exact._direction_field(
            (cutoff, 0, 0),
            exact._exact_vector((0, 1, 0)),
            exact.ONE_GAUSSIAN,
        )
        outside = exact._direction_field(
            (cutoff + 1, 0, 0),
            exact._exact_vector((0, 1, 0)),
            exact.ONE_GAUSSIAN,
        )
        equality_included.append(low_projection._sharp_low(equality, cutoff) == equality)
        outside_excluded.append(low_projection._sharp_low(outside, cutoff) == {})
    zero_actions: list[tuple[Rational, Rational]] = []
    for axis in range(3):
        value = cast(
            ExactVector,
            tuple((Fraction(index == axis), Fraction()) for index in range(3)),
        )
        zero_actions.append(_hessian_action_pair({exact.ZERO_MODE: value}))
    ledger = ProjectionLedger.model_construct(
        rule="mode_squared <= cutoff_squared",
        equality_modes=EXPECTED_EQUALITY_MODES,
        representative_equality_counts=cast(
            tuple[PositiveInteger, PositiveInteger], equality_counts
        ),
        synthetic_equality_included=cast(tuple[bool, bool], tuple(equality_included)),
        synthetic_outside_excluded=cast(tuple[bool, bool], tuple(outside_excluded)),
        zero_coordinate_actions=tuple(zero_actions),
    )
    if not (
        equality_counts == (1, 1)
        and all(equality_included)
        and all(outside_excluded)
        and all(action == (Fraction(), Fraction()) for action in zero_actions)
    ):
        raise ValueError("the equality-shell or zero-mode projection gate failed")
    return ledger


def _cutoff_mask(mode: Mode, cutoff: PositiveInteger) -> int:
    return int(exact._mode_squared(mode) <= cutoff**2)


def _curl_value(mode: Mode, value: ExactVector) -> ExactVector:
    return exact._vector_scale(
        exact._vector_cross(exact._mode_vector(mode), value),
        exact.IMAGINARY_UNIT,
    )


def _scale_exact_vector(value: ExactVector, factor: int) -> ExactVector:
    return exact._vector_scale(value, (Fraction(factor), Fraction()))


def _closed_mask_pair(
    left: ModeValue,
    right: ModeValue,
    cutoff: PositiveInteger,
) -> ModeValue:
    left_mode, left_value = left
    right_mode, right_value = right
    output_mode = exact._add_modes(left_mode, right_mode)
    left_mask = _cutoff_mask(left_mode, cutoff)
    right_mask = _cutoff_mask(right_mode, cutoff)
    output_mask = _cutoff_mask(output_mode, cutoff)
    first = _scale_exact_vector(
        exact._vector_cross(right_value, _curl_value(left_mode, left_value)),
        output_mask - right_mask,
    )
    second = _scale_exact_vector(
        exact._vector_cross(left_value, _curl_value(right_mode, right_value)),
        output_mask - left_mask,
    )
    third = _scale_exact_vector(
        _curl_value(output_mode, exact._vector_cross(left_value, right_value)),
        left_mask - right_mask,
    )
    return output_mode, exact._vector_add(exact._vector_add(first, second), third)


def _direct_witness_covector(
    c0: ExactField,
    c1: ExactField,
    cutoff: PositiveInteger,
) -> tuple[ExactField, ExactVector]:
    unprojected: ExactField = {}
    for left in c0.items():
        for right in c1.items():
            mode, value = _closed_mask_pair(left, right, cutoff)
            exact._field_add_mode(unprojected, mode, value)
    zero = unprojected.pop(exact.ZERO_MODE, exact.ZERO_VECTOR)
    projected = {
        mode: transverse
        for mode, value in unprojected.items()
        if (transverse := exact._project_mode(mode, value)) != exact.ZERO_VECTOR
    }
    return projected, zero


def _witness_field(specification: WitnessSpecification) -> ExactField:
    return moving._add(
        *(
            exact._direction_field(
                mode,
                exact._integer_transverse_basis(mode)[basis_index],
                phase,
            )
            for mode, basis_index, phase in specification
        )
    )


def _stock_witness_covector(
    c0: ExactField,
    c1: ExactField,
    cutoff: PositiveInteger,
) -> ExactField:
    representatives = tuple(
        sorted(
            mode
            for mode in {
                exact._add_modes(left_mode, right_mode) for left_mode in c0 for right_mode in c1
            }
            if mode != exact.ZERO_MODE and exact._is_representative(mode)
        )
    )
    result: ExactField = {}
    for direction in moving._directions(representatives):
        action = _stock_action(c0, c1, direction, cutoff)
        result = moving._add(
            result,
            tail_generator._scale(
                direction,
                action / jet._l2_inner(direction, direction),
            ),
        )
    return result


@cache
def _small_witness_values() -> tuple[PositiveInteger, Digest, bool, bool]:
    c0 = _witness_field(
        (
            ((2, 0, 0), 0, exact.ONE_GAUSSIAN),
            ((0, 1, 1), 1, exact.IMAGINARY_UNIT),
            ((0, 0, 3), 0, exact.ONE_GAUSSIAN),
        )
    )
    c1 = _witness_field(
        (
            ((0, 2, 0), 1, exact.IMAGINARY_UNIT),
            ((1, 0, 1), 0, exact.ONE_GAUSSIAN),
            ((3, 0, 0), 1, exact.IMAGINARY_UNIT),
        )
    )
    equality = _witness_field((((2, 0, 0), 0, exact.ONE_GAUSSIAN),))
    outside = _witness_field((((2, 0, 1), 0, exact.ONE_GAUSSIAN),))
    equality_exact = (
        low_projection._sharp_low(moving._add(equality, outside), SMALL_WITNESS_CUTOFF) == equality
    )
    direct, zero = _direct_witness_covector(c0, c1, SMALL_WITNESS_CUTOFF)
    stock = _stock_witness_covector(c0, c1, SMALL_WITNESS_CUTOFF)
    digest = tail_generator._field_digest(direct)
    zero_cancelled = zero == exact.ZERO_VECTOR
    if (
        direct != stock
        or len(direct) != EXPECTED_SMALL_WITNESS_SUPPORT
        or digest != EXPECTED_SMALL_WITNESS_DIGEST
        or not equality_exact
        or not zero_cancelled
    ):
        raise ValueError("the independent closed-mask witness changed")
    return len(direct), digest, equality_exact, zero_cancelled


@cache
def _action_validation_values() -> ActionValidationLedger:
    gradients = _build_gradients(PRIMARY_TASK_COUNT)
    directions = moving._directions(EXPECTED_SAMPLE_MODES)
    digest = hashlib.sha256()
    for direction in directions:
        optimized = _hessian_action_pair(direction)
        stock = tuple(_stock_hessian_action(direction, cutoff) for cutoff in CUTOFFS)
        pairings = tuple(jet._l2_inner(gradient, direction) for gradient in gradients)
        if optimized != stock or optimized != pairings:
            raise ValueError("the optimized, stock, and covector actions differ")
        for value in optimized:
            digest.update(f"{value.numerator}/{value.denominator};".encode())
    outside_directions = moving._directions((EXPECTED_OUTSIDE_MODE,))
    outside_actions = tuple(_hessian_action_pair(direction) for direction in outside_directions)
    outside_pairings = tuple(
        tuple(jet._l2_inner(gradient, direction) for gradient in gradients)
        for direction in outside_directions
    )
    witness_support, witness_digest, witness_equality, witness_zero = _small_witness_values()
    ledger = ActionValidationLedger.model_construct(
        sample_modes=EXPECTED_SAMPLE_MODES,
        sample_direction_count=len(directions),
        sample_action_digest=digest.hexdigest(),
        optimized_stock_pairing_equal=True,
        outside_mode=EXPECTED_OUTSIDE_MODE,
        outside_direction_count=len(outside_directions),
        outside_actions_zero=True,
        small_witness_support=witness_support,
        small_witness_digest=witness_digest,
        small_witness_full_equality=witness_equality,
        small_witness_zero_cancelled=witness_zero,
    )
    if (
        ledger.sample_action_digest != EXPECTED_SAMPLE_ACTION_DIGEST
        or any(action != (Fraction(), Fraction()) for action in outside_actions)
        or any(pairing != (Fraction(), Fraction()) for pairing in outside_pairings)
    ):
        raise ValueError("the frozen stock-action or outside-support constants changed")
    return ledger


@cache
def _flux_transfer(name: ChartName, horizon: PositiveRational) -> AffineFluxTransferLedger:
    source_tail = diagnostics._tail_certificate()
    dynamic = b59._dynamic_tail(horizon)
    index = CHART_NAMES.index(name)
    dilation = source_tail.common_dilation
    terms = tuple(source_tail.wiener[2][degree] * horizon**degree for degree in range(1, 5))
    a0 = source_tail.wiener[2][0]
    z = sum(terms, start=Fraction())
    z_ge2 = sum(terms[1:], start=Fraction())
    y = dynamic.normalized_tail
    old_remainder = 6 * a0 * z * y + 3 * z**2 * y + 3 * (a0 + z) * y**2 + y**3
    remainder = 6 * a0 * z_ge2 * y + 3 * z**2 * y + 3 * (a0 + z) * y**2 + y**3
    g0 = dilation**3 * b62.EXPECTED_K_F_UPPER[index] * y
    g1 = dilation**3 * horizon * K_F1_UPPERS[index] * y
    old_nonlinear = dilation**4 * source_tail.lattice_constant * old_remainder
    nonlinear = dilation**4 * source_tail.lattice_constant * remainder
    removed = dilation**4 * source_tail.lattice_constant * 6 * a0 * terms[0] * y
    ledger = AffineFluxTransferLedger.model_construct(
        source_name=name,
        cutoff=CUTOFFS[index],
        horizon=horizon,
        a0=a0,
        z=z,
        z_ge2=z_ge2,
        y=y,
        expansion_remainder=remainder,
        g0_linear_transfer=g0,
        g1_affine_transfer=g1,
        nonlinear_transfer=nonlinear,
        total_flux_transfer=g0 + g1 + nonlinear,
        old_flux_transfer=g0 + old_nonlinear,
        removed_c1_cross_radius=removed,
    )
    if (
        ledger.old_flux_transfer - (ledger.total_flux_transfer - ledger.g1_affine_transfer)
        != removed
    ):
        raise ValueError("the exact c1 cross-radius extraction changed")
    if horizon == TRANSFER_COMPARISON_TIME:
        expected = EXPECTED_TRANSFER_COMPARISON_DIGESTS[index]
        observed = (
            _fraction_digest(ledger.old_flux_transfer),
            _fraction_digest(ledger.total_flux_transfer),
            _fraction_digest(ledger.removed_c1_cross_radius),
        )
        if (
            observed != expected
            or not 1_388 * ledger.total_flux_transfer < ledger.old_flux_transfer
        ):
            raise ValueError("the frozen B65-boundary affine flux improvement changed")
    return ledger


def _transfer_errors(name: ChartName, horizon: PositiveRational) -> ErrorQuintet:
    previous = b64._transfer_errors(name, horizon)
    return (
        previous[0],
        previous[1],
        previous[2],
        previous[3],
        _flux_transfer(name, horizon).total_flux_transfer,
    )


@cache
def _primitive_intervals(name: ChartName, domain: Interval) -> PrimitiveIntervals:
    source = b59._source_chart(name)
    physical_series = b59._physical_primitive_series(source.normalized_primitives)
    high = b59._high_remainders(domain[1])
    transfer = _transfer_errors(name, domain[1])
    values = tuple(
        b59._add_intervals(
            b59._add_intervals(
                b59._polynomial_interval(series, domain),
                (-high_error, high_error),
            ),
            (-transfer_error, transfer_error),
        )
        for series, high_error, transfer_error in zip(
            physical_series,
            high,
            transfer,
            strict=True,
        )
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
    chart_index = CHART_NAMES.index(name)
    try:
        domain_index = EXTENSION_SLABS.index(domain)
    except ValueError as error:
        raise ValueError("the B66 vertex domain is outside the frozen schedule") from error
    return (
        EXPECTED_ACCEPTED_MINIMUM_DIGESTS[domain_index][chart_index],
        EXPECTED_ACCEPTED_CORNER_DIGESTS[domain_index][chart_index],
    )


@cache
def _vertex_values(name: ChartName, domain: Interval) -> VertexLedger:
    primitives = _primitive_intervals(name, domain)
    if primitives[3][0] <= 0 and domain in EXTENSION_SLABS:
        raise ValueError("an accepted B66 slab lost the positive-stretching vertex hypothesis")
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
        raise ValueError("the frozen B66 exact vertex fingerprint changed")
    return ledger


@cache
def _affine_slab(name: ChartName, domain: Interval) -> AffineFluxSlab:
    return AffineFluxSlab.model_construct(
        source_name=name,
        domain=domain,
        flux_transfer=_flux_transfer(name, domain[1]),
        enclosure=_diagnostic_slab(name, domain),
        vertices=_vertex_values(name, domain),
    )


def _other_gates_positive(enclosure: diagnostics.DiagnosticSlab) -> bool:
    return all(
        value > 0
        for value in (
            enclosure.primitives[1][0],
            enclosure.primitives[2][0],
            enclosure.signal[0],
            enclosure.p2[0],
        )
    )


def _accepted_slab(slab: AffineFluxSlab) -> bool:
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
        slabs=tuple(_affine_slab(name, domain) for domain in EXTENSION_SLABS),
    )


@cache
def _endpoint_barrier_values() -> EndpointBarrier:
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
    )


@cache
def _resource_values() -> ScoutResourceLedger:
    return ScoutResourceLedger.model_construct(
        worker_count=32,
        primary_wall_seconds=Decimal("1.6816047667525709"),
        primary_child_cpu_seconds=Decimal("45.771750999999995"),
        primary_peak_tree_pss_kib=232_430,
        primary_peak_tree_rss_kib=2_075_268,
        build_script_digest="b738e0795d19124183e7b04477479adab9de39e8d5f0f696d9b4a461718ebfd6",
        primary_result_digest="4464159a037c5483b83d5ab0b34e343b492ba89adeeb25db35c72d7ec4dff47a",
        replay_result_digest="a5c3217be012e685a882db94c183c050f846c4847c98241883b75221001a3db0",
        window_result_digest="5025d18407fd509fd5b3c1d8cf5aaab2d57184aa0643514ea4908167fb6d5ad3",
        transfer_result_digest="69d99220d24dfcb27f843e8e5380923762a954bf4e5cc5e63b826670dd8438a7",
        field_artifact_digests=(
            "cb9359719c1506260c3be42d685f998aed854eaaab2a15100db3d9d433ad5dd0",
            "11a70c902b61700000c378317a749905545f860b187afe4652b338c0fcd4a0f3",
        ),
        norm_artifact_digests=(
            "8b0daccd4b6fd66126d2ec4a634c4087fd00484784ff839257ffdcd20e39ad51",
            "f9f81669fb2e3a2555b4e97270861ae5f0fa0e95fc7e3f5568dafe746614a0d5",
        ),
    )


@cache
def _certificate() -> AffineFluxTwoCutoffCertificate:
    source = _source_b65_certificate()
    return AffineFluxTwoCutoffCertificate(
        source_locks=SourceLocks.model_validate(_source_lock_values().model_dump()),
        projection=ProjectionLedger.model_validate(_projection_values().model_dump()),
        gradients=cast(
            tuple[AffineFluxGradientLedger, AffineFluxGradientLedger],
            tuple(
                AffineFluxGradientLedger.model_validate(_gradient_values(name).model_dump())
                for name in CHART_NAMES
            ),
        ),
        action_validation=ActionValidationLedger.model_validate(
            _action_validation_values().model_dump()
        ),
        comparison_time=TRANSFER_COMPARISON_TIME,
        comparison_transfers=cast(
            tuple[AffineFluxTransferLedger, AffineFluxTransferLedger],
            tuple(
                AffineFluxTransferLedger.model_validate(
                    _flux_transfer(name, TRANSFER_COMPARISON_TIME).model_dump()
                )
                for name in CHART_NAMES
            ),
        ),
        previous_window=source.common_window,
        extension_slabs=EXTENSION_SLABS,
        extension_window=EXTENSION_WINDOW,
        common_window=COMMON_WINDOW,
        charts=cast(
            tuple[AdaptiveChart, AdaptiveChart],
            tuple(_adaptive_chart(name) for name in CHART_NAMES),
        ),
        endpoint_barrier=EndpointBarrier.model_validate(_endpoint_barrier_values().model_dump()),
        resources=ScoutResourceLedger.model_validate(_resource_values().model_dump()),
        nonclaims=NONCLAIMS,
    )


def test_sealed_b65_projection_and_exact_affine_flux_covectors_are_reconstructed() -> None:
    certificate = _certificate()

    assert certificate.source_locks.model_dump() == _source_lock_values().model_dump()
    assert _source_b65_certificate().common_window == b65.COMMON_WINDOW
    assert certificate.projection == _projection_values()
    assert certificate.projection.rule == "mode_squared <= cutoff_squared"
    assert certificate.projection.representative_equality_counts == (1, 1)
    assert all(certificate.projection.synthetic_equality_included)
    assert all(certificate.projection.synthetic_outside_excluded)
    assert all(
        action == (Fraction(), Fraction())
        for action in certificate.projection.zero_coordinate_actions
    )
    for index, gradient in enumerate(certificate.gradients):
        assert gradient.gradient_support == EXPECTED_GRADIENT_SUPPORTS[index]
        assert gradient.gradient_digest == EXPECTED_GRADIENT_DIGESTS[index]
        assert gradient.k_f1_squared_digest == EXPECTED_K_F1_SQUARED_DIGESTS[index]
        assert gradient.numerator_digest == EXPECTED_K_F1_NUMERATOR_DIGESTS[index]
        assert gradient.denominator_digest == EXPECTED_K_F1_DENOMINATOR_DIGESTS[index]
        assert (gradient.numerator_bits, gradient.denominator_bits) == EXPECTED_K_F1_BITS[index]
        assert (gradient.k_f1_upper - 1) ** 2 < gradient.k_f1_squared
        assert gradient.k_f1_squared < gradient.k_f1_upper**2
        assert all(
            (
                gradient.zero_mode_absent,
                gradient.hermitian,
                gradient.divergence_free,
                gradient.support_complete,
                gradient.replay_exact,
            )
        )


def test_six_placement_action_matches_stock_pairing_and_128_vs_191_replay() -> None:
    certificate = _certificate()
    validation = certificate.action_validation

    assert validation.sample_modes == EXPECTED_SAMPLE_MODES
    assert validation.sample_direction_count == 4 * len(EXPECTED_SAMPLE_MODES)
    assert validation.sample_action_digest == EXPECTED_SAMPLE_ACTION_DIGEST
    assert validation.optimized_stock_pairing_equal
    assert validation.outside_mode == EXPECTED_OUTSIDE_MODE
    assert validation.outside_direction_count == 4
    assert validation.outside_actions_zero
    assert validation.small_witness_support == EXPECTED_SMALL_WITNESS_SUPPORT
    assert validation.small_witness_digest == EXPECTED_SMALL_WITNESS_DIGEST
    assert validation.small_witness_full_equality
    assert validation.small_witness_zero_cancelled
    assert _build_gradients(PRIMARY_TASK_COUNT) == _build_gradients(REPLAY_TASK_COUNT)


def test_affine_flux_transfer_extracts_c1_and_retains_b64_other_transfers() -> None:
    certificate = _certificate()

    assert certificate.comparison_time == TRANSFER_COMPARISON_TIME
    for name, transfer in zip(CHART_NAMES, certificate.comparison_transfers, strict=True):
        previous = b64._transfer_errors(name, TRANSFER_COMPARISON_TIME)
        refined = _transfer_errors(name, TRANSFER_COMPARISON_TIME)
        assert refined[:4] == previous[:4]
        assert refined[4] == transfer.total_flux_transfer
        assert (
            transfer.old_flux_transfer
            - (transfer.total_flux_transfer - transfer.g1_affine_transfer)
            == transfer.removed_c1_cross_radius
        )
        assert transfer.z_ge2 < transfer.z
        assert 1_388 * transfer.total_flux_transfer < transfer.old_flux_transfer


def test_ten_slabs_join_b65_gap_free_with_all_accepted_signs() -> None:
    certificate = _certificate()

    assert certificate.previous_window == _source_b65_certificate().common_window
    assert certificate.previous_window[1] == certificate.extension_window[0]
    assert all(left[1] == right[0] for left, right in pairwise(EXTENSION_SLABS))
    assert certificate.extension_window == EXTENSION_WINDOW
    assert certificate.common_window == COMMON_WINDOW
    for chart_index, chart in enumerate(certificate.charts):
        assert len(chart.slabs) == 10
        for domain_index, slab in enumerate(chart.slabs):
            assert _accepted_slab(slab)
            assert slab.enclosure.primitives[1][0] > 0
            assert slab.enclosure.primitives[2][0] > 0
            assert slab.enclosure.primitives[3][0] > 0
            assert slab.enclosure.signal[0] > 0
            assert slab.vertices.minimum > 0
            assert slab.enclosure.p2[0] > 0
            assert (
                slab.vertices.minimum_digest
                == (EXPECTED_ACCEPTED_MINIMUM_DIGESTS[domain_index][chart_index])
            )
            assert (
                slab.vertices.corner_digest
                == (EXPECTED_ACCEPTED_CORNER_DIGESTS[domain_index][chart_index])
            )
    for chart in certificate.charts:
        assert (
            _fraction_digest(chart.slabs[-1].enclosure.primitives[3][0])
            == LAST_ACCEPTED_T_LOWER_DIGEST
        )


def test_adjacent_and_point_boxes_stop_at_failed_positive_t_prerequisite() -> None:
    barrier = _certificate().endpoint_barrier

    assert barrier.rejected_domain == REJECTED_EXTENSION
    assert barrier.point_domain == POINT_BOX_DOMAIN
    for index, rejected in enumerate(barrier.rejected):
        point = barrier.point_boxes[index]
        assert _stretching_prerequisite_failure(rejected)
        assert _stretching_prerequisite_failure(point)
        assert _fraction_digest(rejected.primitives[3][0]) == REJECTED_T_LOWER_DIGEST
        assert _fraction_digest(point.primitives[3][0]) == POINT_T_LOWER_DIGEST
        assert _box_contains(rejected.primitives, point.primitives)
        assert rejected.primitives[3][0] < 0 < rejected.primitives[3][1]
        assert point.primitives[3][0] < 0 < point.primitives[3][1]


def test_resource_ledger_and_synchronized_forgeries_fail_closed() -> None:
    certificate = _certificate()

    assert certificate.resources == _resource_values()
    assert certificate.resources.worker_count == 32
    assert certificate.resources.primary_peak_tree_pss_kib == 232_430
    assert certificate.resources.primary_peak_tree_rss_kib == 2_075_268

    source_forgery = certificate.model_dump()
    source_forgery["source_locks"]["b65_test_digest"] = "0" * 64
    with pytest.raises(ValidationError, match="source bytes"):
        AffineFluxTwoCutoffCertificate.model_validate(source_forgery)

    projection_forgery = certificate.projection.model_dump()
    projection_forgery["rule"] = "mode_squared < cutoff_squared"
    with pytest.raises(ValidationError):
        ProjectionLedger.model_validate(projection_forgery)

    gradient_forgery = certificate.gradients[0].model_dump()
    gradient_forgery["k_f1_upper"] += 1
    with pytest.raises(ValidationError, match="covector changed"):
        AffineFluxGradientLedger.model_validate(gradient_forgery)

    transfer_forgery = certificate.comparison_transfers[0].model_dump()
    transfer_forgery["total_flux_transfer"] = certificate.comparison_transfers[
        0
    ].total_flux_transfer + Fraction(1)
    with pytest.raises(ValidationError, match="transfer changed"):
        AffineFluxTransferLedger.model_validate(transfer_forgery)

    slab_forgery = certificate.charts[0].slabs[0].model_dump()
    slab_forgery["vertices"]["minimum"] = certificate.charts[0].slabs[
        0
    ].vertices.minimum + Fraction(1)
    with pytest.raises(ValidationError):
        AffineFluxSlab.model_validate(slab_forgery)

    schedule_forgery = certificate.model_dump()
    schedule_forgery["extension_slabs"] = certificate.extension_slabs[:-1]
    with pytest.raises(ValidationError, match="schedule or theorem boundary"):
        AffineFluxTwoCutoffCertificate.model_validate(schedule_forgery)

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

    scope_forgery = certificate.model_dump()
    scope_forgery["nonclaims"] = certificate.nonclaims[:-1]
    with pytest.raises(ValidationError, match="truth boundary"):
        AffineFluxTwoCutoffCertificate.model_validate(scope_forgery)


def test_proof_records_affine_flux_window_and_exact_truth_boundary() -> None:
    assert PROOF_PATH.exists()
    proof = PROOF_PATH.read_text()
    required_phrases = (
        "six trilinear placements",
        "D^2 F_q(c_0)[c_1,e]",
        "|k|^2 <= q^2",
        "target slot",
        "closed-mask pair formula",
        "5931799e783d922a67a256b1a9a93c3937386ee57f53b5afe69449edba13623b",
        "5,046",
        "3,734",
        "251,775,060",
        "516,260,860",
        "128-task",
        "191-task",
        "[2e-9,3.604849e-6]",
        "T is the first failed prerequisite",
        "H_gamma is not evaluated or certified",
        "no Gamma crossing theorem",
        "no recurrence theorem",
        "no open-ball theorem",
        "no P1 estimate or critical Morrey control",
        "no arbitrary-data continuation",
        "no global regularity theorem",
        "no Clay solution",
    )
    for phrase in required_phrases:
        assert phrase in proof, phrase
