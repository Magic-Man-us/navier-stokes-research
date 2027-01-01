from __future__ import annotations

import hashlib
import sys
from fractions import Fraction
from functools import cache
from itertools import pairwise, product
from pathlib import Path
from typing import Annotated, Literal, Self, cast

import b57_two_scale_p4_diagnostics_generator as diagnostics
import pytest
import test_b59_adaptive_two_cutoff_window as b59
import test_b62_hilbert_flux_two_cutoff_window as b62
import test_b64_quadratic_stretching_two_cutoff_window as b64
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

type Rational = Fraction
type PositiveRational = Annotated[Fraction, Field(gt=0)]
type PositiveInteger = Annotated[int, Field(gt=0)]
type NonnegativeInteger = Annotated[int, Field(ge=0)]
type Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
type Interval = tuple[Rational, Rational]
type PrimitiveIntervals = diagnostics.PrimitiveIntervals
type ScopeStatement = Annotated[str, Field(min_length=1)]
type ChartName = Literal["high", "low"]
type CoordinateName = Literal["E", "X", "P", "T", "F"]
type CoordinateOrder = tuple[
    CoordinateName, CoordinateName, CoordinateName, CoordinateName, CoordinateName
]
type VertexBits = tuple[Literal[0, 1], Literal[0, 1], Literal[0, 1], Literal[0, 1], Literal[0, 1]]
type CornerValues = tuple[Rational, ...]
type SlabSequence = tuple[VertexSlab, ...]

sys.set_int_max_str_digits(0)
REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
SOURCE_B64_PROOF_PATH = REPOSITORY_ROOT / "proofs/b64-quadratic-stretching-two-cutoff-window.md"
SOURCE_B64_TEST_PATH = REPOSITORY_ROOT / "tests/test_b64_quadratic_stretching_two_cutoff_window.py"
PROOF_PATH = REPOSITORY_ROOT / "proofs/b65-vertex-h-gamma-two-cutoff-window.md"
SOURCE_B64_PROOF_DIGEST = "430798fe306e78ca59e0294bfcf6afffbfa124fbe744710a46473292e72e3265"
SOURCE_B64_TEST_DIGEST = "d8e5c21d0bc4a04747c6e36a9bf8188ba8242a2661b8e0f3b18218226054180a"
PICOSECOND = Fraction(1, 1_000_000_000_000)
CHART_NAMES: tuple[ChartName, ChartName] = ("high", "low")
COORDINATE_ORDER: CoordinateOrder = ("E", "X", "P", "T", "F")
AFFINE_COORDINATES: tuple[CoordinateName, CoordinateName, CoordinateName, CoordinateName] = (
    "E",
    "P",
    "T",
    "F",
)
VERTEX_BITS: tuple[VertexBits, ...] = cast(tuple[VertexBits, ...], tuple(product((0, 1), repeat=5)))
EXTENSION_SLABS: tuple[Interval, ...] = (
    (2_158_282 * PICOSECOND, 2_158_298 * PICOSECOND),
    (2_158_298 * PICOSECOND, 2_158_303 * PICOSECOND),
    (2_158_303 * PICOSECOND, 2_158_304 * PICOSECOND),
    (2_158_304 * PICOSECOND, 2_158_305 * PICOSECOND),
)
EXTENSION_WINDOW = (2_158_282 * PICOSECOND, 2_158_305 * PICOSECOND)
COMMON_WINDOW = (2_000 * PICOSECOND, 2_158_305 * PICOSECOND)
REJECTED_EXTENSION = (2_158_305 * PICOSECOND, 2_158_306 * PICOSECOND)
POINT_BOX_DOMAIN = (2_158_306 * PICOSECOND, 2_158_306 * PICOSECOND)
EXPECTED_ACCEPTED_MINIMUM_DIGESTS: tuple[tuple[Digest, Digest], ...] = (
    (
        "f3e2af6956c3c80a85ec66a2b9b1c034408965f6a4027a62be467d113214240c",
        "14d0e1cb594c79559c7a62d9c0c1a612e16830f249f2cd95c607dc79f1dd24ed",
    ),
    (
        "9035d3ac8360451a16a1170e7d30c61f7e4168d24bde17487e7bdd7cf752052b",
        "4f6a13b287f577d684210822d1b98f359fe2d2e90963a461901e66d6b849dcdc",
    ),
    (
        "aecbb1a4ffb493fe0d6145867ef05beb3186260fb67f282bde07d31666aa6699",
        "39977ca0e37c34aa68b9dac551973b1738011f50cb0a19248596137de1fff071",
    ),
    (
        "c71a8c3be1eee7b931b0e1c35fd4de28f8e8c3e7f52ac2c0fcc932dc7679a5f3",
        "52f92a7a92098e652850c0059ea18e6784eb7c1bc290fa23390b6063d865462f",
    ),
)
EXPECTED_ACCEPTED_CORNER_DIGESTS: tuple[tuple[Digest, Digest], ...] = (
    (
        "ff84d7e749180f07745cc44b7c5ce78def9ffb95696bce5fc389cf8385da698d",
        "6bcbfe7f623ff21d409e869b3f78c5360b0ab311f7f275aab902eb10a3db403b",
    ),
    (
        "8d9ee43db381a0a101a6ef7788fbd6187384d1ac0cf8c0f7b91c827bad09e802",
        "a22a09bc8dec74ebb239400dda442b9f5ac0c820fc7acd6d4308bb82d3b28afc",
    ),
    (
        "185541317b7943bafb64aa68023706315c9a8fb5dae6ec3d3762301f422bc2ae",
        "0391b999afa6b5a4d21c1f3c7cf76a1dda580f9f4a9c08eb92bfa22f291486f3",
    ),
    (
        "f2588c152c951052536190266cd7d6990d153c74565de9a3e72bc04a32c352d4",
        "31a46afd8906eafa2cafa824b510e040c9eef26a5a96864ebae5d6a28bdf3fc3",
    ),
)
EXPECTED_REJECTED_MINIMUM_DIGESTS: tuple[Digest, Digest] = (
    "de4c01500bb33d88abc6943b14bb2bbbc4295a68fa461e586b6dc544cd29080e",
    "0d514715533d3569e511a78d3cf7c64c43747785c2c14daa74f2778b7fc968c5",
)
EXPECTED_REJECTED_CORNER_DIGESTS: tuple[Digest, Digest] = (
    "5d46bb5ebbb0d3142b87773bc1d1a82632a096cec0dd82d8152d1ce875e2a694",
    "2e863f963487afb3ae876cbdfc1c9bdc0c817fcf4a6a9031354f99504a8ac907",
)
EXPECTED_POINT_MINIMUM_DIGEST = "5931cbca79f2cedc70cbcd6cf065f94027405e4536a84fcee2e9fa8703e06bb0"
EXPECTED_POINT_CORNER_DIGEST = "a57a345cd6574cfc380cc7bfbadfdb930a233909a1d33046fb6c2e108bdc54e0"
EXPECTED_MINIMIZER_INDICES: tuple[int, int] = (9, 1)
EXPECTED_MINIMIZER_VERTICES: tuple[VertexBits, VertexBits] = (
    (0, 1, 0, 0, 1),
    (0, 0, 0, 0, 1),
)
EXPECTED_FLUX_COMPONENT_DIGESTS: tuple[Digest, ...] = (
    "1de55af0c4c54569340b0e01c04341fdb3fa975bf995c9ec3b9f57b4b5b1bd44",
    "5519fa596cf2a3036d3fc2fd02070edfcfb38a7e2613bb5d3ebfa460632b67b4",
    "6f76ae6673e0c38939b54561fdc8406a7b5022c7c4c61a7beb04d8299867da7a",
    "7d0bfedbcb01674d3dc16226522cbeab89bfcee75ea4f636a720a60fbde7120d",
    "477ce25f4f803a7a36772ba9456bed8c70563f870721b2e9dfbd8484f18b2f76",
    "63ccbfe04b407e1d2016918942504c6cbd7c617991151d6260c68f9d6a3377e8",
    "4736023f99951c220af0965e48bb65187456d3dfa85555e744b87dd68e627588",
    "2f8de3dd524746f4a3c5946cc44adea7a08188548a7ccb5f8e5c31ecd3764653",
    "d6d10fc19ca7405eb1fbd1ffee552955c7d5300cc6acb031f655c1587de62f34",
)
NONCLAIMS = (
    "no actual opposite-sign theorem",
    "no Gamma crossing theorem",
    "no recurrence theorem",
    "no open-ball theorem",
    "no P1 estimate",
    "no arbitrary-data continuation",
    "no statement beyond the certified slab union",
    "the rejected extension is box-enclosure insufficiency, not an actual-state sign theorem",
    "no optimal-horizon or sub-picosecond optimality claim",
    "no blowup theorem",
    "no global regularity theorem",
    "no Clay solution",
)


class _SourceLockValues(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    b64_proof_digest: Digest
    b64_test_digest: Digest
    b63_proof_digest: Digest
    b63_test_digest: Digest


class SourceLocks(_SourceLockValues):
    @model_validator(mode="after")
    def matches_sealed_b64(self) -> Self:
        if self.model_dump() != _source_lock_values().model_dump():
            raise ValueError("the sealed B64 source bytes or transitive locks changed")
        return self


class VertexLemma(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    coordinate_order: CoordinateOrder
    affine_coordinates: tuple[CoordinateName, ...]
    concave_coordinate: CoordinateName
    corner_count: PositiveInteger
    positive_stretching_required: bool
    x_second_derivative_factor: int

    @model_validator(mode="after")
    def matches_vertex_lemma(self) -> Self:
        if self != _vertex_lemma_values():
            raise ValueError("the positive-stretching vertex lemma changed")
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
    def reconstructs_all_vertices(self) -> Self:
        if self != _vertex_ledger_values(self.source_name, self.domain):
            raise ValueError("all 32 exact H_gamma vertices must be reconstructed")
        return self


class VertexSlab(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    source_name: ChartName
    domain: Interval
    source_enclosure: diagnostics.DiagnosticSlab
    vertices: VertexLedger

    @model_validator(mode="after")
    def reconstructs_b64_primitive_slab(self) -> Self:
        if self != _vertex_slab(self.source_name, self.domain):
            raise ValueError("the B64 primitive slab and vertex ledger must be reconstructed")
        return self


class AdaptiveChart(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    source_name: ChartName
    cutoff: PositiveInteger
    slabs: SlabSequence

    @model_validator(mode="after")
    def reconstructs_positive_vertex_chart(self) -> Self:
        if self.cutoff != b59._source_chart(self.source_name).cutoff:
            raise ValueError("the cutoff changed")
        if tuple(slab.domain for slab in self.slabs) != EXTENSION_SLABS:
            raise ValueError("the exact vertex slab schedule changed")
        expected = tuple(_vertex_slab(self.source_name, domain) for domain in EXTENSION_SLABS)
        if self.slabs != expected:
            raise ValueError("every vertex chart slab must be reconstructed")
        if not all(_accepted_slab(slab) for slab in self.slabs):
            raise ValueError("an accepted vertex chart slab lost a required sign")
        return self


class FluxRadiusDecomposition(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    horizon: PositiveRational
    linear_flux_transfer: PositiveRational
    nonlinear_flux_transfer: PositiveRational
    center_high_remainder: PositiveRational
    total_flux_radius: PositiveRational
    r0: PositiveRational
    dominant_six_a0_z_y: PositiveRational
    r0_remainder: PositiveRational
    px_absolute_upper: PositiveRational
    h_gamma_flux_radius_upper: PositiveRational
    component_digests: tuple[Digest, ...]

    @model_validator(mode="after")
    def reconstructs_flux_radius(self) -> Self:
        if self != _flux_radius_values():
            raise ValueError("the exact high-cutoff flux-radius decomposition changed")
        return self


class EndpointBoxObstruction(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    domain: Interval
    high: VertexSlab
    low: VertexSlab
    terminal_high: VertexLedger
    flux_radius: FluxRadiusDecomposition

    @model_validator(mode="after")
    def reconstructs_endpoint_obstruction(self) -> Self:
        if self != _endpoint_obstruction_values():
            raise ValueError("the exact endpoint box obstruction changed")
        if not _rejection_has_only_high_box_h_failure(self.high, self.low):
            raise ValueError("the adjacent slab did not retain the exact high-box-H-only failure")
        if not (
            self.terminal_high.domain == POINT_BOX_DOMAIN
            and self.terminal_high.minimum < 0
            and _box_contains(self.high.vertices.primitive_box, self.terminal_high.primitive_box)
        ):
            raise ValueError("the terminal point-box obstruction changed")
        return self


class VertexHGammaTwoCutoffCertificate(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    source_locks: SourceLocks
    vertex_lemma: VertexLemma
    previous_window: Interval
    extension_slabs: tuple[Interval, ...]
    extension_window: Interval
    common_window: Interval
    charts: tuple[AdaptiveChart, AdaptiveChart]
    rejected_domain: Interval
    rejected: EndpointBoxObstruction
    nonclaims: tuple[ScopeStatement, ...]

    @model_validator(mode="after")
    def reconstructs_vertex_h_gamma_window(self) -> Self:
        source = _source_b64_certificate()
        expected_charts = (_adaptive_chart("high"), _adaptive_chart("low"))
        expected_rejected = _endpoint_obstruction_values()
        if self.source_locks.model_dump() != _source_lock_values().model_dump():
            raise ValueError("the B65 source locks changed")
        if self.vertex_lemma != _vertex_lemma_values():
            raise ValueError("the B65 vertex lemma changed")
        if (
            self.previous_window,
            self.extension_slabs,
            self.extension_window,
            self.common_window,
            self.rejected_domain,
        ) != (
            source.common_window,
            EXTENSION_SLABS,
            EXTENSION_WINDOW,
            COMMON_WINDOW,
            REJECTED_EXTENSION,
        ):
            raise ValueError("the B65 comparison, schedule, or boundary changed")
        if any(left[1] != right[0] for left, right in pairwise(EXTENSION_SLABS)):
            raise ValueError("the B65 extension slabs must be contiguous")
        if (EXTENSION_SLABS[0][0], EXTENSION_SLABS[-1][1]) != EXTENSION_WINDOW:
            raise ValueError("the B65 extension slab union changed")
        if self.previous_window[1] != self.extension_window[0]:
            raise ValueError("the B64/B65 join must be gap-free")
        if self.charts != expected_charts:
            raise ValueError("the accepted B65 charts changed")
        if tuple(chart.source_name for chart in self.charts) != CHART_NAMES:
            raise ValueError("the accepted high and low charts changed order")
        if self.rejected != expected_rejected or self.rejected.domain != self.rejected_domain:
            raise ValueError("the B65 rejected boundary changed")
        if self.nonclaims != NONCLAIMS:
            raise ValueError("the B65 theorem boundary changed")
        return self


def _sha256(path: Path) -> Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _fraction_digest(value: Rational) -> Digest:
    return hashlib.sha256(f"{value.numerator}/{value.denominator}".encode()).hexdigest()


def _corner_digest(values: CornerValues) -> Digest:
    payload = ";".join(f"{value.numerator}/{value.denominator}" for value in values)
    return hashlib.sha256(payload.encode()).hexdigest()


@cache
def _source_lock_values() -> _SourceLockValues:
    proof_digest = _sha256(SOURCE_B64_PROOF_PATH)
    test_digest = _sha256(SOURCE_B64_TEST_PATH)
    if (proof_digest, test_digest) != (SOURCE_B64_PROOF_DIGEST, SOURCE_B64_TEST_DIGEST):
        raise ValueError("the sealed B64 source bytes changed")
    source = b64._certificate()
    return _SourceLockValues(
        b64_proof_digest=proof_digest,
        b64_test_digest=test_digest,
        b63_proof_digest=source.source_locks.b63_proof_digest,
        b63_test_digest=source.source_locks.b63_test_digest,
    )


@cache
def _source_b64_certificate() -> b64.QuadraticStretchingTwoCutoffCertificate:
    _source_lock_values()
    return b64._certificate()


@cache
def _vertex_lemma_values() -> VertexLemma:
    return VertexLemma.model_construct(
        coordinate_order=COORDINATE_ORDER,
        affine_coordinates=AFFINE_COORDINATES,
        concave_coordinate="X",
        corner_count=len(VERTEX_BITS),
        positive_stretching_required=True,
        x_second_derivative_factor=-2,
    )


def _h_gamma_value(
    energy: Rational,
    enstrophy: Rational,
    palinstrophy: Rational,
    stretching: Rational,
    flux: Rational,
) -> Rational:
    return (
        2 * energy * palinstrophy * stretching
        - palinstrophy * flux * enstrophy
        - (enstrophy**2 * stretching)
    )


def _corner_values(primitives: PrimitiveIntervals) -> CornerValues:
    return tuple(
        _h_gamma_value(*(primitives[index][bit] for index, bit in enumerate(bits)))
        for bits in VERTEX_BITS
    )


def _expected_vertex_fingerprint(
    name: ChartName,
    domain: Interval,
) -> tuple[Digest, Digest, int, VertexBits]:
    chart_index = CHART_NAMES.index(name)
    if domain == POINT_BOX_DOMAIN:
        if name != "high":
            raise ValueError("only the high terminal point box is frozen")
        return (
            EXPECTED_POINT_MINIMUM_DIGEST,
            EXPECTED_POINT_CORNER_DIGEST,
            EXPECTED_MINIMIZER_INDICES[0],
            EXPECTED_MINIMIZER_VERTICES[0],
        )
    if domain == REJECTED_EXTENSION:
        return (
            EXPECTED_REJECTED_MINIMUM_DIGESTS[chart_index],
            EXPECTED_REJECTED_CORNER_DIGESTS[chart_index],
            EXPECTED_MINIMIZER_INDICES[chart_index],
            EXPECTED_MINIMIZER_VERTICES[chart_index],
        )
    try:
        domain_index = EXTENSION_SLABS.index(domain)
    except ValueError as error:
        raise ValueError("the vertex domain is outside the frozen B65 schedule") from error
    return (
        EXPECTED_ACCEPTED_MINIMUM_DIGESTS[domain_index][chart_index],
        EXPECTED_ACCEPTED_CORNER_DIGESTS[domain_index][chart_index],
        EXPECTED_MINIMIZER_INDICES[chart_index],
        EXPECTED_MINIMIZER_VERTICES[chart_index],
    )


@cache
def _vertex_ledger_values(name: ChartName, domain: Interval) -> VertexLedger:
    enclosure = b64._diagnostic_slab(name, domain)
    primitives = enclosure.primitives
    if primitives[3][0] <= 0:
        raise ValueError("the exact vertex lemma requires a positive stretching lower bound")
    corners = _corner_values(primitives)
    if len(corners) != 32:
        raise ValueError("the complete five-dimensional box must have 32 vertices")
    minimum = min(corners)
    minimizing_index = corners.index(minimum)
    minimum_digest = _fraction_digest(minimum)
    corner_digest = _corner_digest(corners)
    expected = _expected_vertex_fingerprint(name, domain)
    if (
        minimum_digest,
        corner_digest,
        minimizing_index,
        VERTEX_BITS[minimizing_index],
    ) != expected:
        raise ValueError("the frozen exact B65 vertex fingerprint changed")
    return VertexLedger.model_construct(
        source_name=name,
        domain=domain,
        primitive_box=primitives,
        corner_values=corners,
        minimum=minimum,
        minimum_digest=minimum_digest,
        corner_digest=corner_digest,
        minimizing_index=minimizing_index,
        minimizing_vertex=VERTEX_BITS[minimizing_index],
    )


@cache
def _vertex_slab(name: ChartName, domain: Interval) -> VertexSlab:
    return VertexSlab.model_construct(
        source_name=name,
        domain=domain,
        source_enclosure=b64._diagnostic_slab(name, domain),
        vertices=_vertex_ledger_values(name, domain),
    )


def _other_gates_positive(slab: VertexSlab) -> bool:
    enclosure = slab.source_enclosure
    return all(
        value > 0
        for value in (
            enclosure.primitives[1][0],
            enclosure.primitives[2][0],
            enclosure.primitives[3][0],
            enclosure.signal[0],
            enclosure.p2[0],
        )
    )


def _accepted_slab(slab: VertexSlab) -> bool:
    return _other_gates_positive(slab) and slab.vertices.minimum > 0


@cache
def _adaptive_chart(name: ChartName) -> AdaptiveChart:
    return AdaptiveChart(
        source_name=name,
        cutoff=b59._source_chart(name).cutoff,
        slabs=tuple(_vertex_slab(name, domain) for domain in EXTENSION_SLABS),
    )


@cache
def _flux_radius_values() -> FluxRadiusDecomposition:
    horizon = REJECTED_EXTENSION[1]
    source = diagnostics._tail_certificate()
    terms = tuple(source.wiener[2][degree] * horizon**degree for degree in range(1, 5))
    a0 = source.wiener[2][0]
    z = sum(terms, start=Fraction())
    y = b59._dynamic_tail(horizon).normalized_tail
    r0 = 6 * a0 * z * y + 3 * z**2 * y + 3 * (a0 + z) * y**2 + y**3
    dominant = 6 * a0 * z * y
    linear = source.common_dilation**3 * b62.EXPECTED_K_F_UPPER[0] * y
    nonlinear = source.common_dilation**4 * source.lattice_constant * r0
    center_high = b59._high_remainders(horizon)[4]
    total = linear + nonlinear + center_high
    primitives = _vertex_ledger_values("high", REJECTED_EXTENSION).primitive_box
    px_upper = max(abs(x * p) for x in primitives[1] for p in primitives[2])
    h_gamma_flux = px_upper * total
    components = (
        linear,
        nonlinear,
        center_high,
        total,
        r0,
        dominant,
        r0 - dominant,
        px_upper,
        h_gamma_flux,
    )
    digests = tuple(_fraction_digest(value) for value in components)
    if digests != EXPECTED_FLUX_COMPONENT_DIGESTS:
        raise ValueError("the frozen exact high-cutoff flux decomposition changed")
    return FluxRadiusDecomposition.model_construct(
        horizon=horizon,
        linear_flux_transfer=linear,
        nonlinear_flux_transfer=nonlinear,
        center_high_remainder=center_high,
        total_flux_radius=total,
        r0=r0,
        dominant_six_a0_z_y=dominant,
        r0_remainder=r0 - dominant,
        px_absolute_upper=px_upper,
        h_gamma_flux_radius_upper=h_gamma_flux,
        component_digests=digests,
    )


def _rejection_has_only_high_box_h_failure(high: VertexSlab, low: VertexSlab) -> bool:
    return (
        high.source_name == "high"
        and low.source_name == "low"
        and high.domain == low.domain == REJECTED_EXTENSION
        and _other_gates_positive(high)
        and _other_gates_positive(low)
        and high.vertices.minimum < 0 < max(high.vertices.corner_values)
        and low.vertices.minimum > 0
    )


def _box_contains(outer: PrimitiveIntervals, inner: PrimitiveIntervals) -> bool:
    return all(
        outer_interval[0] <= inner_interval[0] <= inner_interval[1] <= outer_interval[1]
        for outer_interval, inner_interval in zip(outer, inner, strict=True)
    )


@cache
def _endpoint_obstruction_values() -> EndpointBoxObstruction:
    return EndpointBoxObstruction.model_construct(
        domain=REJECTED_EXTENSION,
        high=_vertex_slab("high", REJECTED_EXTENSION),
        low=_vertex_slab("low", REJECTED_EXTENSION),
        terminal_high=_vertex_ledger_values("high", POINT_BOX_DOMAIN),
        flux_radius=_flux_radius_values(),
    )


@cache
def _certificate() -> VertexHGammaTwoCutoffCertificate:
    source = _source_b64_certificate()
    return VertexHGammaTwoCutoffCertificate(
        source_locks=SourceLocks.model_validate(_source_lock_values().model_dump()),
        vertex_lemma=VertexLemma.model_validate(_vertex_lemma_values().model_dump()),
        previous_window=source.common_window,
        extension_slabs=EXTENSION_SLABS,
        extension_window=EXTENSION_WINDOW,
        common_window=COMMON_WINDOW,
        charts=(_adaptive_chart("high"), _adaptive_chart("low")),
        rejected_domain=REJECTED_EXTENSION,
        rejected=EndpointBoxObstruction.model_validate(_endpoint_obstruction_values().model_dump()),
        nonclaims=NONCLAIMS,
    )


def test_sealed_b64_and_positive_stretching_vertex_lemma_are_reconstructed() -> None:
    certificate = _certificate()
    lemma = certificate.vertex_lemma

    assert certificate.source_locks.model_dump() == _source_lock_values().model_dump()
    assert _source_b64_certificate().common_window == b64.COMMON_WINDOW
    assert lemma.coordinate_order == COORDINATE_ORDER
    assert lemma.affine_coordinates == AFFINE_COORDINATES
    assert lemma.concave_coordinate == "X"
    assert lemma.corner_count == len(VERTEX_BITS) == 32
    assert lemma.positive_stretching_required
    assert lemma.x_second_derivative_factor == -2
    for chart in (*certificate.charts,):
        for slab in chart.slabs:
            assert lemma.x_second_derivative_factor * slab.vertices.primitive_box[3][0] < 0


def test_every_accepted_slab_reconstructs_all_32_exact_vertices_and_fingerprints() -> None:
    certificate = _certificate()

    for chart_index, chart in enumerate(certificate.charts):
        for domain_index, slab in enumerate(chart.slabs):
            ledger = slab.vertices
            assert ledger.primitive_box == slab.source_enclosure.primitives
            assert ledger.corner_values == _corner_values(ledger.primitive_box)
            assert len(ledger.corner_values) == 32
            assert ledger.minimum == min(ledger.corner_values) > 0
            assert (
                ledger.minimum_digest
                == EXPECTED_ACCEPTED_MINIMUM_DIGESTS[domain_index][chart_index]
            )
            assert (
                ledger.corner_digest == EXPECTED_ACCEPTED_CORNER_DIGESTS[domain_index][chart_index]
            )
            assert ledger.minimizing_index == EXPECTED_MINIMIZER_INDICES[chart_index]
            assert ledger.minimizing_vertex == EXPECTED_MINIMIZER_VERTICES[chart_index]


def test_four_slabs_join_b64_gap_free_and_retain_x_p_t_g_p2_gates() -> None:
    certificate = _certificate()

    assert certificate.previous_window == _source_b64_certificate().common_window
    assert certificate.previous_window[1] == certificate.extension_window[0]
    assert all(left[1] == right[0] for left, right in pairwise(EXTENSION_SLABS))
    assert certificate.extension_window == EXTENSION_WINDOW
    assert certificate.common_window == COMMON_WINDOW
    for chart in certificate.charts:
        for slab in chart.slabs:
            assert slab.source_enclosure == b64._diagnostic_slab(chart.source_name, slab.domain)
            assert _other_gates_positive(slab)
            assert _accepted_slab(slab)


def test_adjacent_slab_records_only_high_box_h_failure_and_flux_decomposition() -> None:
    certificate = _certificate()
    rejected = certificate.rejected
    high = rejected.high
    low = rejected.low
    flux = rejected.flux_radius

    assert rejected.domain == certificate.rejected_domain == REJECTED_EXTENSION
    assert _rejection_has_only_high_box_h_failure(high, low)
    assert high.vertices.minimum_digest == EXPECTED_REJECTED_MINIMUM_DIGESTS[0]
    assert low.vertices.minimum_digest == EXPECTED_REJECTED_MINIMUM_DIGESTS[1]
    assert high.vertices.corner_digest == EXPECTED_REJECTED_CORNER_DIGESTS[0]
    assert low.vertices.corner_digest == EXPECTED_REJECTED_CORNER_DIGESTS[1]
    assert high.vertices.minimum < 0 < max(high.vertices.corner_values)
    assert low.vertices.minimum > 0
    assert rejected.terminal_high.domain == POINT_BOX_DOMAIN
    assert rejected.terminal_high.minimum < 0
    assert rejected.terminal_high.minimum_digest == EXPECTED_POINT_MINIMUM_DIGEST
    assert rejected.terminal_high.corner_digest == EXPECTED_POINT_CORNER_DIGEST
    assert _box_contains(high.vertices.primitive_box, rejected.terminal_high.primitive_box)
    assert flux.horizon == REJECTED_EXTENSION[1]
    assert flux.total_flux_radius == (
        flux.linear_flux_transfer + flux.nonlinear_flux_transfer + flux.center_high_remainder
    )
    assert flux.r0 == flux.dominant_six_a0_z_y + flux.r0_remainder
    assert flux.component_digests == EXPECTED_FLUX_COMPONENT_DIGESTS
    assert flux.nonlinear_flux_transfer > flux.linear_flux_transfer
    assert flux.nonlinear_flux_transfer > flux.center_high_remainder
    assert flux.h_gamma_flux_radius_upper == flux.px_absolute_upper * flux.total_flux_radius
    assert "no actual opposite-sign theorem" in certificate.nonclaims


def test_synchronized_source_primitive_vertex_schedule_rejection_and_scope_forgeries_fail() -> None:
    certificate = _certificate()

    source_forgery = certificate.model_dump()
    source_forgery["source_locks"]["b64_test_digest"] = "0" * 64
    with pytest.raises(ValidationError, match="source bytes"):
        VertexHGammaTwoCutoffCertificate.model_validate(source_forgery)

    primitive_forgery = certificate.charts[0].slabs[0].model_dump()
    enclosure = primitive_forgery["source_enclosure"]
    typed_slab = certificate.charts[0].slabs[0]
    primitives = list(typed_slab.source_enclosure.primitives)
    primitives[0] = (primitives[0][0] + Fraction(1), primitives[0][1] + Fraction(1))
    forged_primitives = cast(PrimitiveIntervals, tuple(primitives))
    enclosure["primitives"] = forged_primitives
    enclosure["signal"], enclosure["gamma"] = b59._diagnostic_intervals(forged_primitives)
    enclosure["p2"] = b59._p2_interval(
        forged_primitives,
        typed_slab.source_enclosure.cutoff,
    )
    forged_vertices = primitive_forgery["vertices"]
    forged_corners = _corner_values(forged_primitives)
    forged_minimum = min(forged_corners)
    forged_vertices["primitive_box"] = forged_primitives
    forged_vertices["corner_values"] = forged_corners
    forged_vertices["minimum"] = forged_minimum
    forged_vertices["minimum_digest"] = _fraction_digest(forged_minimum)
    forged_vertices["corner_digest"] = _corner_digest(forged_corners)
    forged_vertices["minimizing_index"] = forged_corners.index(forged_minimum)
    forged_vertices["minimizing_vertex"] = VERTEX_BITS[forged_corners.index(forged_minimum)]
    with pytest.raises(ValidationError, match="32 exact H_gamma vertices"):
        VertexSlab.model_validate(primitive_forgery)

    vertex_forgery = certificate.charts[0].slabs[0].vertices.model_dump()
    shifted_corners = tuple(value + Fraction(1) for value in typed_slab.vertices.corner_values)
    shifted_minimum = min(shifted_corners)
    vertex_forgery["corner_values"] = shifted_corners
    vertex_forgery["minimum"] = shifted_minimum
    vertex_forgery["minimum_digest"] = _fraction_digest(shifted_minimum)
    vertex_forgery["corner_digest"] = _corner_digest(shifted_corners)
    vertex_forgery["minimizing_index"] = shifted_corners.index(shifted_minimum)
    vertex_forgery["minimizing_vertex"] = VERTEX_BITS[shifted_corners.index(shifted_minimum)]
    with pytest.raises(ValidationError, match="32 exact H_gamma vertices"):
        VertexLedger.model_validate(vertex_forgery)

    schedule_forgery = certificate.model_dump()
    schedule_forgery["extension_slabs"] = (
        *certificate.extension_slabs[:-1],
        (certificate.extension_slabs[-1][0], 2_158_306 * PICOSECOND),
    )
    schedule_forgery["extension_window"] = (
        certificate.extension_window[0],
        2_158_306 * PICOSECOND,
    )
    schedule_forgery["common_window"] = (
        certificate.common_window[0],
        2_158_306 * PICOSECOND,
    )
    with pytest.raises(ValidationError, match="schedule, or boundary"):
        VertexHGammaTwoCutoffCertificate.model_validate(schedule_forgery)

    rejection_forgery = certificate.rejected.model_dump()
    rejection_forgery["high"], rejection_forgery["low"] = (
        rejection_forgery["low"],
        rejection_forgery["high"],
    )
    with pytest.raises(ValidationError, match="endpoint box obstruction"):
        EndpointBoxObstruction.model_validate(rejection_forgery)

    scope_forgery = certificate.model_dump()
    scope_forgery["nonclaims"] = certificate.nonclaims[:-1]
    with pytest.raises(ValidationError, match="theorem boundary"):
        VertexHGammaTwoCutoffCertificate.model_validate(scope_forgery)


def test_proof_records_vertex_window_rejection_and_exact_truth_boundary() -> None:
    proof = PROOF_PATH.read_text()
    required_phrases = (
        "positive-stretching vertex lemma",
        "32 vertices",
        "T_->0",
        "[2e-9,2.158305e-6]",
        "both cutoffs",
        "`X`, `P`, `T`, `G`, `H_gamma`, and P2",
        "[2.158305,2.158306]e-6",
        "high-cutoff box minimum is negative",
        "same-method slab ending at this endpoint",
        "independent-box certificate barrier",
        "flux-radius decomposition",
        "box-enclosure insufficiency",
        "not an actual-state sign theorem",
        "no `Gamma=1` crossing",
        "no recurrence",
        "no open-ball theorem",
        "no P1 estimate",
        "no arbitrary-data continuation",
        "no optimal-horizon",
        "no global regularity",
        "Clay problem",
    )

    for phrase in required_phrases:
        assert phrase in proof, phrase
