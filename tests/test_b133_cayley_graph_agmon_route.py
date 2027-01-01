from __future__ import annotations

import hashlib
import math
from decimal import Decimal
from fractions import Fraction
from functools import cache
from itertools import pairwise
from pathlib import Path
from typing import Annotated, Literal, Self

import pytest
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

type Rational = Fraction
type Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
type NonemptyText = Annotated[str, Field(min_length=1, max_length=512)]
type Count = Annotated[int, Field(ge=0)]
type PositiveCount = Annotated[int, Field(gt=0)]
type Depth = Annotated[int, Field(ge=0, le=10)]
type PositiveDepth = Annotated[int, Field(ge=1, le=10)]
type CoordinateValue = int
type HorizontalCoordinate = tuple[CoordinateValue, CoordinateValue]
type Mode = tuple[CoordinateValue, CoordinateValue, CoordinateValue]
type SourceLock = tuple[NonemptyText, Digest]
type WordSet = frozenset[HorizontalCoordinate]
type PositiveRational = Annotated[Rational, Field(gt=0)]
type NonnegativeDecimal = Annotated[Decimal, Field(ge=0)]
type Decision = bool
type MutationValue = int | bool

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
ROUTE_PATH = REPOSITORY_ROOT / "research" / "b133-cayley-graph-agmon-route.md"
REVIEW_PATH = REPOSITORY_ROOT / "research" / "b133-cayley-graph-agmon-route-review.md"
SCHEMA_VERSION: Literal["b133-cayley-graph-agmon-route-v1"] = "b133-cayley-graph-agmon-route-v1"

FROZEN_SCRATCH_SHA256: Digest = "3fa53cbcccf301a4532e94c098c6384172ab0226b30a4d5c8b087fed666eed07"
FROZEN_REVISE_REVIEW_SHA256: Digest = (
    "e69330bee3821604e3513ef7fa5e27ac1f06db71e323c74c049fcab03ed8465d"
)
FROZEN_GO_REREVIEW_SHA256: Digest = (
    "9b41810beb654183eb62934dd01458029b4c4cf2c2c53e6181b3275efc0493a1"
)

SOURCE_LOCKS: tuple[SourceLock, ...] = (
    (
        "research/b133-cayley-graph-agmon-route.md",
        "2ceb137722242321a025748efdd62df184cff0205ffac233c3ef7f36f085eac9",
    ),
    (
        "research/b130-linearized-rigorous-integrator-audit.md",
        "21a71a088b30fdee12bf6377a2a879fbb2dda2bae59e9ef42ac560eb29be0943",
    ),
    (
        "research/b130-linearized-rigorous-integrator-audit-review.md",
        "900639094984e826737bec0bb6ad637ac580bc62d7b8315d81e8d7cf0caeec8c",
    ),
    (
        "tests/test_b130_linearized_rigorous_integrator_audit.py",
        "7b0d44d3f9b77ea44f1177844ec2dd1fbea26f0b2db5bea63c4923f78290fff2",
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
        "proofs/b125-fixed-vertical-band-global-center.md",
        "8c44c9a613dde98afa830843d35e554f5d4211e78ab8c65c01c3cabb11edafcd",
    ),
    (
        "research/b125-fixed-vertical-band-global-center-review.md",
        "c63962b5e28262f621845b8ac8cb15513f7025cee3b4ebd46ded6a68d04eb853",
    ),
    (
        "proofs/b113-exact-tail-wavepacket-growth.md",
        "b4492bebe7ef7b1d2c3ab3dbb0789ec25261ca7c1522ee4087dcf4b31f898dde",
    ),
    (
        "tests/test_b113_exact_tail_wavepacket_growth.py",
        "bca9c15de65d749ebcdc2dadea62fef77569c36a6c49d972688b291b3dd3d446",
    ),
)

EXPECTED_SOURCE_LOCK_DIGEST: Digest = (
    "9cd3aa19148d92300f51b5625ed404066918b5b38f5742503ce1deb3962f761e"
)
EXPECTED_LAUNCH_MODE_DIGEST: Digest = (
    "41eadfedda15f0210af5e5aaf850498b6aa695b1ee3008fa8e66c8856b4bf653"
)
EXPECTED_MATHEMATICAL_DIGEST: Digest = (
    "bc966e6f1190e61f0b33568514ceeeeebbebfc49f4c1c1d99e9b79e286de25cd"
)

LAUNCH_MODES: tuple[Mode, ...] = (
    (-35152, -4394, 0),
    (-35152, 4394, 0),
    (-30758, -17576, 0),
    (-17576, -30758, 0),
    (-17576, -2197, 0),
    (-17576, 2197, 0),
    (-15379, -8788, 0),
    (-13858, -1014, 0),
    (-13182, -4394, 0),
    (-13182, 4394, 0),
    (-12402, -6266, 0),
    (-9038, -10554, 0),
    (-8788, -15379, 0),
    (-6929, -507, 0),
    (-6591, -2197, 0),
    (-6591, 2197, 0),
    (-6201, -3133, 0),
    (-4519, -5277, 0),
    (-4394, -35152, 0),
    (-2197, -17576, 0),
    (0, 0, -2),
    (0, 0, -1),
    (0, 0, 1),
    (0, 0, 2),
    (2197, 17576, 0),
    (4394, 35152, 0),
    (4519, 5277, 0),
    (6201, 3133, 0),
    (6591, -2197, 0),
    (6591, 2197, 0),
    (6929, 507, 0),
    (8788, 15379, 0),
    (9038, 10554, 0),
    (12402, 6266, 0),
    (13182, -4394, 0),
    (13182, 4394, 0),
    (13858, 1014, 0),
    (15379, 8788, 0),
    (17576, -2197, 0),
    (17576, 2197, 0),
    (17576, 30758, 0),
    (30758, 17576, 0),
    (35152, -4394, 0),
    (35152, 4394, 0),
)

EXPECTED_WORD_COUNTS: tuple[PositiveCount, ...] = (
    1,
    40,
    759,
    8057,
    54969,
    261727,
    933059,
)
EXPECTED_PRIMITIVE_DEPTHS: tuple[tuple[HorizontalCoordinate, PositiveDepth], ...] = (
    ((-1, -1), 6),
    ((-1, 0), 10),
    ((-1, 1), 8),
    ((0, -1), 8),
    ((0, 1), 8),
    ((1, -1), 8),
    ((1, 0), 10),
    ((1, 1), 6),
)

NONCLAIMS: tuple[NonemptyText, ...] = (
    "no assertion that c_2(t) has infinite horizontal support at positive time",
    "no finite horizontal support theorem for the exact B125 center",
    "no finite-range theorem for the full DN(c_2(t))",
    "no constructed physical derivative-lost absolute block-Schur majorant",
    "no weighted analytic portal for the exact center tail",
    "no nonautonomous evolution-family or propagator bound",
    "no physical tensor-block lower bound ||C_n||>=c n",
    "no unconditional diagonal-weight Carleman no-go",
    "no B56 trajectory or B95 entry",
    "no global continuation or arbitrary-data regularity theorem",
    "no blowup, singularity, or Clay Millennium claim",
)


class FrozenCertificateModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        revalidate_instances="always",
        strict=True,
        validate_default=True,
    )


class ProvenanceFacts(FrozenCertificateModel):
    source_lock_count: Literal[10]
    source_lock_digest: Digest
    scratch_sha256: Digest
    revise_review_sha256: Digest
    go_rereview_sha256: Digest
    permanent_test_requires_tmp_inputs: Literal[False]
    exact_byte_rereview_verdict: Literal["GO"]


class ProvenanceLedger(ProvenanceFacts):
    @model_validator(mode="after")
    def freezes_reviewed_inputs_and_repository_sources(self: Self) -> Self:
        expected = _expected_provenance_facts()
        if self.model_dump() != expected.model_dump():
            raise ValueError("the B133 provenance ledger drifted")
        if self.source_lock_digest != EXPECTED_SOURCE_LOCK_DIGEST:
            raise ValueError("the frozen B133 source-lock digest drifted")
        return self


class WordMetricOracle(FrozenCertificateModel):
    launch_mode_count: Count
    vertical_launch_mode_count: Count
    horizontal_generator_count: Count
    launch_mode_digest: Digest
    generators_are_distinct: Decision
    generators_are_symmetric: Decision
    exact_word_counts: tuple[PositiveCount, ...]
    primitive_depths: tuple[tuple[HorizontalCoordinate, PositiveDepth], ...]
    generator_shift_maximum: Depth


class WordMetricLedger(FrozenCertificateModel):
    launch_mode_count: Literal[44]
    vertical_launch_mode_count: Literal[4]
    horizontal_generator_count: Literal[40]
    launch_mode_digest: Digest
    generators_are_distinct: Literal[True]
    generators_are_symmetric: Literal[True]
    generates_z2_from_primitive_words: Literal[True]
    exact_word_counts: tuple[PositiveCount, ...]
    primitive_depths: tuple[tuple[HorizontalCoordinate, PositiveDepth], ...]
    axis_a_word_bound: Literal[10]
    axis_b_word_bound: Literal[8]
    l1_word_bound: Literal[10]
    horizontal_eigenvalue_multiplier: Literal[2197]
    coercivity_constant: Rational
    coercivity_direction: Literal["Lambda_h >= (2197/200) ell^2"]
    generator_shift_maximum: Literal[1]
    finite_core_shift_bound: Literal["|ell(h+g)-ell(h)| <= ell(g) <= D"]
    finite_range_requires_finite_core_or_proved_split: Literal[True]
    nonlinear_error_error_term_inherits_finite_range: Literal[False]

    @model_validator(mode="after")
    def reconstructs_launch_word_metric_and_coercivity(self: Self) -> Self:
        oracle = _word_metric_oracle()
        primitive_depths = dict(oracle.primitive_depths)
        observed = (
            self.launch_mode_count,
            self.vertical_launch_mode_count,
            self.horizontal_generator_count,
            self.launch_mode_digest,
            self.generators_are_distinct,
            self.generators_are_symmetric,
            self.exact_word_counts,
            self.primitive_depths,
            self.generator_shift_maximum,
        )
        expected = (
            oracle.launch_mode_count,
            oracle.vertical_launch_mode_count,
            oracle.horizontal_generator_count,
            oracle.launch_mode_digest,
            oracle.generators_are_distinct,
            oracle.generators_are_symmetric,
            oracle.exact_word_counts,
            oracle.primitive_depths,
            oracle.generator_shift_maximum,
        )
        if observed != expected:
            raise ValueError("the independent B133 word-metric reconstruction drifted")
        if self.launch_mode_digest != EXPECTED_LAUNCH_MODE_DIGEST:
            raise ValueError("the frozen launch-mode digest drifted")
        if self.axis_a_word_bound != primitive_depths[(1, 0)]:
            raise ValueError("the a-axis representation bound drifted")
        if self.axis_b_word_bound != primitive_depths[(0, 1)]:
            raise ValueError("the b-axis representation bound drifted")
        reconstructed_constant = Fraction(
            self.horizontal_eigenvalue_multiplier,
            2 * self.l1_word_bound**2,
        )
        if self.coercivity_constant != reconstructed_constant:
            raise ValueError("the exact word-metric coercivity constant drifted")
        return self


class GraphFactorInput(FrozenCertificateModel):
    theta: NonnegativeDecimal
    core_range: Count


class GraphConjugationLedger(FrozenCertificateModel):
    theta_domain: Literal["theta >= 0"]
    weighted_norm: Literal["sum exp(2 theta ell(h))(1+|kappa|^2)^s|u_(h,m)|_2^2"]
    weight_map: Literal["W_theta:X_theta,s -> X_0,s isometric"]
    weight_bounded_on_unweighted_infinite_l2: Literal[False]
    core_domain: Literal["X_0,1"]
    core_codomain: Literal["X_0,0"]
    derivative_loss: Literal[1]
    majorant_kind: Literal["absolute block-Schur"]
    majorant_includes: tuple[Literal["Leray fiber", "output derivative", "Sobolev ratio"], ...]
    conditional_factor: Literal["exp(theta D)-1"]
    backward_factor_comparison: Literal["1-exp(-theta D) <= exp(theta D)-1 for theta D>=0"]
    physical_majorant_constructed: Literal[False]
    exact_center_tail_portal_constructed: Literal[False]
    nonautonomous_localization_proved: Literal[False]

    @model_validator(mode="after")
    def freezes_conditional_domain_and_schur_hypothesis(self: Self) -> Self:
        expected_includes = ("Leray fiber", "output derivative", "Sobolev ratio")
        if self.majorant_includes != expected_includes:
            raise ValueError("the physical absolute-Schur inputs are incomplete")
        return self


class CarlemanInput(FrozenCertificateModel):
    block_lower_bound_form: Literal["||C_n||>=c n"]
    abstract_lower_bound_assumed: Literal[True]
    block_lower_constant: PositiveRational
    hierarchy_bound: PositiveRational
    initial_weight: PositiveRational
    levels: Annotated[int, Field(ge=2, le=32)]


class CarlemanLedger(FrozenCertificateModel):
    sequence_convention_l1: Literal["sum_(n>=1) a_n ||X_n||"]
    sequence_convention_linf: Literal["sup_(n>=1) a_n ||X_n||"]
    actual_block_ratio_l1: Literal["(a_n/a_(n+1))||C_n||"]
    actual_block_ratio_linf: Literal["(a_n/a_(n+1))||C_n||"]
    lower_bound_hypothesis: Literal["||C_n||>=c n with c>0 independent of n"]
    recurrence: Literal["a_(n+1)>=(c/M)n a_n"]
    sample_input: CarlemanInput
    least_sample_weights: tuple[PositiveRational, ...]
    factorial_formula: Literal["a_n=a_1(c/M)^(n-1)(n-1)!"]
    every_positive_geometric_rescaling_remains_factorial: Literal[True]
    coherent_state_diverges_for_every_nonzero_norm: Literal[True]
    physical_block_lower_bound_proved: Literal[False]
    physical_diagonal_weight_no_go_proved: Literal[False]
    linf_claim_requires_declared_ratio: Literal[True]

    @model_validator(mode="after")
    def reconstructs_only_the_conditional_recurrence(self: Self) -> Self:
        if self.least_sample_weights != _least_carleman_weights(self.sample_input):
            raise ValueError("the conditional Carleman recurrence drifted")
        return self


class CounterexampleLedger(FrozenCertificateModel):
    zero_bilinear_map_has_zero_blocks: Literal[True]
    formal_multiplicity_implies_lower_bound: Literal[False]
    alternating_map_is_nonzero: Literal[True]
    alternating_map_vanishes_on_diagonal: Literal[True]
    cancellation_can_defeat_symmetric_tensor_lower_bound: Literal[True]

    @model_validator(mode="after")
    def reconstructs_unconditional_claim_counterexamples(self: Self) -> Self:
        e1 = (Fraction(1), Fraction(0))
        e2 = (Fraction(0), Fraction(1))
        if _alternating_bilinear(e1, e2) == (Fraction(0), Fraction(0)):
            raise ValueError("the declared alternating map became zero")
        witnesses = (e1, e2, (Fraction(2), Fraction(-3)))
        if any(
            _alternating_bilinear(vector, vector) != (Fraction(0), Fraction(0))
            for vector in witnesses
        ):
            raise ValueError("the alternating diagonal cancellation failed")
        return self


class ScopeLedger(FrozenCertificateModel):
    metric_and_finite_core_range_facts_proved: Literal[True]
    graph_estimate_conditional_on_declared_majorant: Literal[True]
    carleman_obstruction_conditional_on_physical_lower_bound: Literal[True]
    c2_positive_time_infinite_support_asserted: Literal[False]
    exact_center_finite_range_proved: Literal[False]
    propagator_or_evolution_family_proved: Literal[False]
    b56_trajectory_proved: Literal[False]
    b95_entry_proved: Literal[False]
    global_continuation_proved: Literal[False]
    arbitrary_data_regularity_proved: Literal[False]
    clay_problem_solved: Literal[False]
    nonclaims: tuple[NonemptyText, ...]

    @model_validator(mode="after")
    def freezes_exact_truth_boundary(self: Self) -> Self:
        if self.nonclaims != NONCLAIMS:
            raise ValueError("the B133 nonclaim boundary drifted")
        return self


class MathematicalFacts(FrozenCertificateModel):
    words: WordMetricLedger
    graph: GraphConjugationLedger
    carleman: CarlemanLedger
    counterexamples: CounterexampleLedger
    scope: ScopeLedger


class B133Certificate(FrozenCertificateModel):
    schema_version: Literal["b133-cayley-graph-agmon-route-v1"]
    provenance: ProvenanceLedger
    mathematics: MathematicalFacts
    mathematical_digest: Digest

    @model_validator(mode="after")
    def reconstructs_every_material_claim(self: Self) -> Self:
        expected = _expected_certificate_payload()
        observed = self.model_dump(exclude={"mathematical_digest"})
        if observed != expected.model_dump():
            raise ValueError("the B133 certificate payload does not reconstruct")
        actual_digest = _mathematical_digest(self.mathematics)
        if self.mathematical_digest != actual_digest:
            raise ValueError("the B133 mathematical digest does not reconstruct")
        if actual_digest != EXPECTED_MATHEMATICAL_DIGEST:
            raise ValueError("the frozen B133 mathematical digest drifted")
        return self


class CertificatePayload(FrozenCertificateModel):
    schema_version: Literal["b133-cayley-graph-agmon-route-v1"]
    provenance: ProvenanceLedger
    mathematics: MathematicalFacts


def _sha256(path: Path) -> Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _source_lock_digest(source_locks: tuple[SourceLock, ...]) -> Digest:
    digest = hashlib.sha256()
    for relative_path, expected_digest in source_locks:
        digest.update(relative_path.encode())
        digest.update(b"\0")
        digest.update(expected_digest.encode())
        digest.update(b"\n")
    return digest.hexdigest()


def _verify_source_locks(source_locks: tuple[SourceLock, ...] = SOURCE_LOCKS) -> None:
    for relative_path, expected_digest in source_locks:
        actual_digest = _sha256(REPOSITORY_ROOT / relative_path)
        if actual_digest != expected_digest:
            raise ValueError("B133 source lock drifted: " + relative_path)


def _launch_mode_digest(modes: tuple[Mode, ...]) -> Digest:
    digest = hashlib.sha256()
    for x, y, z in modes:
        digest.update(f"{x},{y},{z}\n".encode())
    return digest.hexdigest()


def _gamma_coordinate(mode: Mode) -> tuple[CoordinateValue, CoordinateValue, CoordinateValue]:
    x, y, z = mode
    numerator_a = -46 * x + 9 * y
    numerator_b = 9 * x + 46 * y
    if numerator_a % 2197 or numerator_b % 2197:
        raise ValueError("a literal B56 launch mode escaped the Gamma lattice")
    return numerator_a // 2197, numerator_b // 2197, z


@cache
def _horizontal_generators() -> WordSet:
    return frozenset(
        (a, b) for a, b, z in (_gamma_coordinate(mode) for mode in LAUNCH_MODES) if z == 0
    )


@cache
def _exact_word_sets() -> tuple[WordSet, ...]:
    generators = _horizontal_generators()
    word_sets: list[WordSet] = [frozenset({(0, 0)}), generators]
    for _depth in range(2, 7):
        previous = word_sets[-1]
        word_sets.append(frozenset((a + x, b + y) for a, b in previous for x, y in generators))
    return tuple(word_sets)


def _first_word_depth(
    target: HorizontalCoordinate,
    word_sets: tuple[WordSet, ...],
    maximum_depth: PositiveDepth,
) -> PositiveDepth:
    for depth in range(1, maximum_depth + 1):
        left = word_sets[depth // 2]
        right = word_sets[depth - depth // 2]
        if any((target[0] - a, target[1] - b) in right for a, b in left):
            return depth
    raise ValueError("a declared primitive was not reached")


def _minimum_distances(word_sets: tuple[WordSet, ...]) -> dict[HorizontalCoordinate, Depth]:
    distances: dict[HorizontalCoordinate, Depth] = {}
    for depth, points in enumerate(word_sets):
        for point in points:
            distances.setdefault(point, depth)
    return distances


@cache
def _word_metric_oracle() -> WordMetricOracle:
    coordinates = tuple(_gamma_coordinate(mode) for mode in LAUNCH_MODES)
    generators = _horizontal_generators()
    word_sets = _exact_word_sets()
    primitive_depths = tuple(
        (target, _first_word_depth(target, word_sets, 10))
        for target, _expected in EXPECTED_PRIMITIVE_DEPTHS
    )
    distances = _minimum_distances(word_sets)
    maximum_shift = max(
        abs(distances[(h[0] + g[0], h[1] + g[1])] - depth)
        for h, depth in distances.items()
        if depth <= 5
        for g in generators
    )
    return WordMetricOracle(
        launch_mode_count=len(LAUNCH_MODES),
        vertical_launch_mode_count=sum(a == 0 and b == 0 for a, b, _z in coordinates),
        horizontal_generator_count=len(generators),
        launch_mode_digest=_launch_mode_digest(LAUNCH_MODES),
        generators_are_distinct=len(generators) == 40,
        generators_are_symmetric=all((-a, -b) in generators for a, b in generators),
        exact_word_counts=tuple(len(points) for points in word_sets),
        primitive_depths=primitive_depths,
        generator_shift_maximum=maximum_shift,
    )


def _graph_factor(values: GraphFactorInput) -> Decimal:
    return (values.theta * Decimal(values.core_range)).exp() - Decimal(1)


def _backward_graph_factor(values: GraphFactorInput) -> Decimal:
    return Decimal(1) - (-values.theta * Decimal(values.core_range)).exp()


def _least_carleman_weights(values: CarlemanInput) -> tuple[PositiveRational, ...]:
    weights = [values.initial_weight]
    ratio = values.block_lower_constant / values.hierarchy_bound
    for degree in range(1, values.levels):
        weights.append(weights[-1] * ratio * degree)
    return tuple(weights)


def _alternating_bilinear(
    left: tuple[Rational, Rational],
    right: tuple[Rational, Rational],
) -> tuple[Rational, Rational]:
    return left[0] * right[1] - left[1] * right[0], Fraction(0)


@cache
def _expected_provenance_facts() -> ProvenanceFacts:
    return ProvenanceFacts(
        source_lock_count=10,
        source_lock_digest=_source_lock_digest(SOURCE_LOCKS),
        scratch_sha256=FROZEN_SCRATCH_SHA256,
        revise_review_sha256=FROZEN_REVISE_REVIEW_SHA256,
        go_rereview_sha256=FROZEN_GO_REREVIEW_SHA256,
        permanent_test_requires_tmp_inputs=False,
        exact_byte_rereview_verdict="GO",
    )


@cache
def _expected_provenance() -> ProvenanceLedger:
    return ProvenanceLedger.model_validate(_expected_provenance_facts().model_dump())


@cache
def _expected_mathematics() -> MathematicalFacts:
    oracle = _word_metric_oracle()
    sample = CarlemanInput(
        block_lower_bound_form="||C_n||>=c n",
        abstract_lower_bound_assumed=True,
        block_lower_constant=Fraction(2, 3),
        hierarchy_bound=Fraction(5, 2),
        initial_weight=Fraction(1),
        levels=8,
    )
    return MathematicalFacts(
        words=WordMetricLedger(
            launch_mode_count=44,
            vertical_launch_mode_count=4,
            horizontal_generator_count=40,
            launch_mode_digest=oracle.launch_mode_digest,
            generators_are_distinct=True,
            generators_are_symmetric=True,
            generates_z2_from_primitive_words=True,
            exact_word_counts=EXPECTED_WORD_COUNTS,
            primitive_depths=EXPECTED_PRIMITIVE_DEPTHS,
            axis_a_word_bound=10,
            axis_b_word_bound=8,
            l1_word_bound=10,
            horizontal_eigenvalue_multiplier=2197,
            coercivity_constant=Fraction(2197, 200),
            coercivity_direction="Lambda_h >= (2197/200) ell^2",
            generator_shift_maximum=1,
            finite_core_shift_bound="|ell(h+g)-ell(h)| <= ell(g) <= D",
            finite_range_requires_finite_core_or_proved_split=True,
            nonlinear_error_error_term_inherits_finite_range=False,
        ),
        graph=GraphConjugationLedger(
            theta_domain="theta >= 0",
            weighted_norm="sum exp(2 theta ell(h))(1+|kappa|^2)^s|u_(h,m)|_2^2",
            weight_map="W_theta:X_theta,s -> X_0,s isometric",
            weight_bounded_on_unweighted_infinite_l2=False,
            core_domain="X_0,1",
            core_codomain="X_0,0",
            derivative_loss=1,
            majorant_kind="absolute block-Schur",
            majorant_includes=("Leray fiber", "output derivative", "Sobolev ratio"),
            conditional_factor="exp(theta D)-1",
            backward_factor_comparison=("1-exp(-theta D) <= exp(theta D)-1 for theta D>=0"),
            physical_majorant_constructed=False,
            exact_center_tail_portal_constructed=False,
            nonautonomous_localization_proved=False,
        ),
        carleman=CarlemanLedger(
            sequence_convention_l1="sum_(n>=1) a_n ||X_n||",
            sequence_convention_linf="sup_(n>=1) a_n ||X_n||",
            actual_block_ratio_l1="(a_n/a_(n+1))||C_n||",
            actual_block_ratio_linf="(a_n/a_(n+1))||C_n||",
            lower_bound_hypothesis="||C_n||>=c n with c>0 independent of n",
            recurrence="a_(n+1)>=(c/M)n a_n",
            sample_input=sample,
            least_sample_weights=_least_carleman_weights(sample),
            factorial_formula="a_n=a_1(c/M)^(n-1)(n-1)!",
            every_positive_geometric_rescaling_remains_factorial=True,
            coherent_state_diverges_for_every_nonzero_norm=True,
            physical_block_lower_bound_proved=False,
            physical_diagonal_weight_no_go_proved=False,
            linf_claim_requires_declared_ratio=True,
        ),
        counterexamples=CounterexampleLedger(
            zero_bilinear_map_has_zero_blocks=True,
            formal_multiplicity_implies_lower_bound=False,
            alternating_map_is_nonzero=True,
            alternating_map_vanishes_on_diagonal=True,
            cancellation_can_defeat_symmetric_tensor_lower_bound=True,
        ),
        scope=ScopeLedger(
            metric_and_finite_core_range_facts_proved=True,
            graph_estimate_conditional_on_declared_majorant=True,
            carleman_obstruction_conditional_on_physical_lower_bound=True,
            c2_positive_time_infinite_support_asserted=False,
            exact_center_finite_range_proved=False,
            propagator_or_evolution_family_proved=False,
            b56_trajectory_proved=False,
            b95_entry_proved=False,
            global_continuation_proved=False,
            arbitrary_data_regularity_proved=False,
            clay_problem_solved=False,
            nonclaims=NONCLAIMS,
        ),
    )


def _mathematical_digest(facts: MathematicalFacts) -> Digest:
    return hashlib.sha256(facts.model_dump_json().encode()).hexdigest()


@cache
def _expected_certificate_payload() -> CertificatePayload:
    return CertificatePayload(
        schema_version=SCHEMA_VERSION,
        provenance=_expected_provenance(),
        mathematics=_expected_mathematics(),
    )


@cache
def build_certificate() -> B133Certificate:
    payload = _expected_certificate_payload()
    return B133Certificate(
        schema_version=payload.schema_version,
        provenance=payload.provenance,
        mathematics=payload.mathematics,
        mathematical_digest=_mathematical_digest(payload.mathematics),
    )


def test_frozen_inputs_and_repository_sources_are_locked() -> None:
    _verify_source_locks()
    certificate = build_certificate()
    assert certificate.provenance.source_lock_digest == EXPECTED_SOURCE_LOCK_DIGEST
    assert certificate.provenance.scratch_sha256 == FROZEN_SCRATCH_SHA256
    assert certificate.provenance.revise_review_sha256 == FROZEN_REVISE_REVIEW_SHA256
    assert certificate.provenance.go_rereview_sha256 == FROZEN_GO_REREVIEW_SHA256
    assert not certificate.provenance.permanent_test_requires_tmp_inputs


def test_literal_launch_reconstructs_generators_depths_and_coercivity() -> None:
    ledger = build_certificate().mathematics.words
    assert ledger.launch_mode_count == 44
    assert ledger.horizontal_generator_count == 40
    assert ledger.generators_are_symmetric
    assert ledger.exact_word_counts == EXPECTED_WORD_COUNTS
    assert ledger.primitive_depths == EXPECTED_PRIMITIVE_DEPTHS
    assert ledger.coercivity_constant == Fraction(2197, 200)
    assert ledger.generator_shift_maximum == 1
    assert ledger.finite_range_requires_finite_core_or_proved_split
    assert not ledger.nonlinear_error_error_term_inherits_finite_range
    for a in range(-12, 13):
        for b in range(-12, 13):
            word_upper_bound = 10 * (abs(a) + abs(b))
            physical_eigenvalue = 2197 * (a * a + b * b)
            assert physical_eigenvalue >= ledger.coercivity_constant * word_upper_bound**2


@pytest.mark.parametrize(
    ("theta", "core_range"),
    ((Decimal(0), 0), (Decimal("0.125"), 1), (Decimal("0.75"), 8)),
)
def test_conditional_graph_factor_has_the_declared_sign_and_domains(
    theta: Decimal,
    core_range: Count,
) -> None:
    values = GraphFactorInput(theta=theta, core_range=core_range)
    assert _backward_graph_factor(values) <= _graph_factor(values)
    ledger = build_certificate().mathematics.graph
    assert ledger.theta_domain == "theta >= 0"
    assert ledger.core_domain == "X_0,1"
    assert ledger.core_codomain == "X_0,0"
    assert ledger.derivative_loss == 1
    assert ledger.majorant_kind == "absolute block-Schur"
    assert not ledger.physical_majorant_constructed


def test_negative_graph_weight_is_rejected_fail_closed() -> None:
    with pytest.raises(ValidationError) as error:
        GraphFactorInput.model_validate({"theta": Decimal("-0.01"), "core_range": 2})
    assert error.value.errors()[0]["type"] == "greater_than_equal"
    assert error.value.errors()[0]["loc"] == ("theta",)


def test_conditional_carleman_recurrence_is_exact_and_factorial() -> None:
    ledger = build_certificate().mathematics.carleman
    values = ledger.sample_input
    weights = ledger.least_sample_weights
    ratio = values.block_lower_constant / values.hierarchy_bound
    for degree, (current, following) in enumerate(pairwise(weights), start=1):
        assert following == ratio * degree * current
        assert following == values.initial_weight * ratio**degree * math.factorial(degree)
    coherent_norm = Fraction(1, 7)
    degree = values.levels
    term_ratio = ratio * degree * coherent_norm
    while term_ratio <= 1:
        degree += 1
        term_ratio = ratio * degree * coherent_norm
    assert term_ratio > 1
    assert not ledger.physical_block_lower_bound_proved
    assert not ledger.physical_diagonal_weight_no_go_proved


def test_geometric_weight_rescaling_cannot_remove_conditional_factorial_growth() -> None:
    values = build_certificate().mathematics.carleman.sample_input
    for geometric_scale in (Fraction(1, 10), Fraction(1), Fraction(17, 3)):
        rescaled_ratio = geometric_scale * values.block_lower_constant / values.hierarchy_bound
        assert rescaled_ratio > 0
        degree = values.levels
        while rescaled_ratio * degree <= 1:
            degree += 1
        assert rescaled_ratio * degree > 1


def test_zero_and_alternating_maps_refute_unconditional_carleman_claim() -> None:
    ledger = build_certificate().mathematics.counterexamples
    zero_block_norms = tuple(Fraction(0) for _degree in range(1, 9))
    assert all(block_norm == 0 for block_norm in zero_block_norms)
    assert _alternating_bilinear((Fraction(1), Fraction(0)), (Fraction(0), Fraction(1))) != (
        Fraction(0),
        Fraction(0),
    )
    for vector in ((Fraction(1), Fraction(2)), (Fraction(-3), Fraction(5))):
        assert _alternating_bilinear(vector, vector) == (Fraction(0), Fraction(0))
    assert not ledger.formal_multiplicity_implies_lower_bound
    assert ledger.cancellation_can_defeat_symmetric_tensor_lower_bound


def test_source_and_mathematical_digests_are_independent() -> None:
    certificate = build_certificate()
    alternate_locks = SOURCE_LOCKS[:-1]
    assert _source_lock_digest(alternate_locks) != certificate.provenance.source_lock_digest
    assert _mathematical_digest(certificate.mathematics) == certificate.mathematical_digest
    assert certificate.mathematical_digest == EXPECTED_MATHEMATICAL_DIGEST
    assert certificate.mathematical_digest != certificate.provenance.source_lock_digest


@pytest.mark.parametrize(
    ("section", "field", "mutation"),
    (
        ("words", "horizontal_generator_count", 39),
        ("graph", "physical_majorant_constructed", True),
        ("carleman", "physical_block_lower_bound_proved", True),
        ("scope", "propagator_or_evolution_family_proved", True),
        ("scope", "c2_positive_time_infinite_support_asserted", True),
    ),
)
def test_material_claim_mutations_are_rejected(
    section: NonemptyText,
    field: NonemptyText,
    mutation: MutationValue,
) -> None:
    certificate = build_certificate()
    sections: dict[NonemptyText, FrozenCertificateModel] = {
        "words": certificate.mathematics.words,
        "graph": certificate.mathematics.graph,
        "carleman": certificate.mathematics.carleman,
        "counterexamples": certificate.mathematics.counterexamples,
        "scope": certificate.mathematics.scope,
    }
    forged_section = sections[section].model_copy(update={field: mutation})
    forged_mathematics = certificate.mathematics.model_copy(update={section: forged_section})
    with pytest.raises(ValidationError):
        B133Certificate.model_validate(
            {
                "schema_version": certificate.schema_version,
                "provenance": certificate.provenance,
                "mathematics": forged_mathematics,
                "mathematical_digest": certificate.mathematical_digest,
            }
        )


def test_source_lock_and_digest_mutations_are_rejected() -> None:
    certificate = build_certificate()
    forged_provenance = certificate.provenance.model_copy(update={"source_lock_digest": "f" * 64})
    with pytest.raises(ValidationError):
        B133Certificate.model_validate(
            {
                "schema_version": certificate.schema_version,
                "provenance": forged_provenance,
                "mathematics": certificate.mathematics,
                "mathematical_digest": certificate.mathematical_digest,
            }
        )

    with pytest.raises(ValidationError):
        B133Certificate.model_validate(
            {
                "schema_version": certificate.schema_version,
                "provenance": certificate.provenance,
                "mathematics": certificate.mathematics,
                "mathematical_digest": "e" * 64,
            }
        )

    forged_locks = (*SOURCE_LOCKS[:-1], (SOURCE_LOCKS[-1][0], "d" * 64))
    with pytest.raises(ValueError, match="B133 source lock drifted"):
        _verify_source_locks(forged_locks)


def test_pydantic_boundary_rejects_extra_and_coerced_fields() -> None:
    with pytest.raises(ValidationError) as extra_error:
        GraphFactorInput.model_validate({"theta": Decimal(0), "core_range": 1, "unexpected": True})
    assert extra_error.value.errors()[0]["type"] == "extra_forbidden"

    graph_payload = GraphFactorInput(theta=Decimal(0), core_range=1).model_dump()
    graph_payload["core_range"] = "1"
    with pytest.raises(ValidationError) as strict_error:
        GraphFactorInput.model_validate(graph_payload)
    assert strict_error.value.errors()[0]["type"] == "int_type"


def test_truth_boundary_excludes_every_unproved_result() -> None:
    scope = build_certificate().mathematics.scope
    assert scope.metric_and_finite_core_range_facts_proved
    assert scope.graph_estimate_conditional_on_declared_majorant
    assert scope.carleman_obstruction_conditional_on_physical_lower_bound
    assert not scope.c2_positive_time_infinite_support_asserted
    assert not scope.exact_center_finite_range_proved
    assert not scope.propagator_or_evolution_family_proved
    assert not scope.b56_trajectory_proved
    assert not scope.b95_entry_proved
    assert not scope.global_continuation_proved
    assert not scope.arbitrary_data_regularity_proved
    assert not scope.clay_problem_solved
    assert scope.nonclaims == NONCLAIMS


def test_promoted_route_preserves_the_repaired_nonclaim_wording() -> None:
    route = ROUTE_PATH.read_text()
    review = REVIEW_PATH.read_text()
    assert "B125 proves no horizontal-support theorem for `c_2(t)` at positive time" in route
    assert "It does not prove a propagator bound" in route
    assert "not a no-go theorem for\nCarleman linearization" in route
    assert "## Verdict: GO" in review
    assert "No replacement overclaim was introduced" in review
