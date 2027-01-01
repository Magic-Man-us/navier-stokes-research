from __future__ import annotations

from collections import Counter, defaultdict, deque
from collections.abc import Iterable
from fractions import Fraction
from itertools import pairwise, permutations
from math import comb
from pathlib import Path
from typing import Annotated, Self

import pytest
import test_balanced_multiseed_second_jet_obstruction as b42
import test_finite_support_clean_edge_obstruction as exact
import test_h1_compact_h2_bounded_p1_neighborhood as b37
import test_moving_normal_residual_sign_obstruction as moving
import test_temporal_bernstein_initial_jet_obstruction as jet
from pydantic import BaseModel, ConfigDict, Field, model_validator

type Rational = Fraction
type IntegerCoefficient = int
type NonnegativeInteger = Annotated[int, Field(ge=0)]
type PositiveInteger = Annotated[int, Field(ge=1)]
type ModeCollection = tuple[exact.Mode, ...]
type SourcePair = tuple[exact.Mode, exact.Mode]
type SourceMap = dict[exact.Mode, tuple[SourcePair, ...]]
type ExactField = exact.ExactField
type ScalarField = dict[exact.Mode, exact.Gaussian]
type TerminalJets = tuple[exact.Gaussian, exact.Gaussian, exact.Gaussian, exact.Gaussian]
type FullVectorJets = tuple[ExactField, ExactField, ExactField, ExactField]

PROOF_PATH = (
    Path(__file__).resolve().parents[1] / "proofs" / "dilated-phase-balanced-depth-three-launch.md"
)
DILATION = 13**3
BASE_RADIUS_SQUARED = 10 * DILATION**2
SCALAR_RADIUS_SQUARED = 65 * DILATION**2
STRENGTH = 61
SCALAR_SCALE = Fraction(1, 100)
CUTOFF = 4 * DILATION
EPSILON = Fraction(1193187184800, 3979371285238477)
ALPHA = Fraction(3979383217110325, 3979371285238477)
Q_LINEAR = Fraction(-2223918127881909406519104)
Q_QUADRATIC = Fraction(185423461874885313607677802874, 25)
OLD_BASE_POSITIVE: ModeCollection = (
    (-6591, -2197, 0),
    (-6591, 2197, 0),
)
NEW_CHORDS: ModeCollection = (
    (6929, 507, 0),
    (6201, 3133, 0),
    (4519, 5277, 0),
)
SCALAR_POSITIVE: ModeCollection = (
    (-17576, -2197, 0),
    (-17576, 2197, 0),
    (-15379, -8788, 0),
    (-8788, -15379, 0),
    (-2197, -17576, 0),
)
PHASE_AMPLITUDES = (
    (Fraction(35), Fraction()),
    (Fraction(35), Fraction()),
    (Fraction(5), Fraction()),
    (Fraction(7), Fraction()),
    (Fraction(), Fraction(-16)),
)
ORBIT: ModeCollection = (
    (-8788, -15379, 0),
    (-2197, -17576, 0),
    (4732, -17069, 0),
    (10933, -13936, 0),
    (15452, -8659, 0),
)
TERMINAL = ORBIT[-1]
PATH_DETERMINANT_PRODUCTS = (
    -1757115733624334267640625,
    -1258053276736949386890625,
    -1258053276736949386890625,
    -598391294579022352890625,
    -598391294579022352890625,
    -384391102077433592578125,
)
PATH_DETERMINANT_SUM = Fraction(-5854395978333711339781250)
DEFECT_NORM_SQUARED = Fraction(
    15622736001551867063723037967244001686271695992838704463670158592000,
    15835395825780528276922761279529,
)
CUBIC_RETURN = Fraction(
    259512618055167757540669594537126521048339275202024151932771840000,
    15835395825780528276922761279529,
)
THRESHOLD = Fraction(
    2882783756305190502406842533532083,
    47886539195910189265474702135410,
)
TERMINAL_THIRD_JET: exact.Gaussian = (
    Fraction(
        -361174701282394473114860580687516733852244864981809236480000000000,
        63014919439496274627661627440563270266423237333,
    ),
    Fraction(),
)
LOW_ENERGY = Fraction(
    5688268184715631230324548996990411111135060,
    15835395825780528276922761279529,
)
ENSTROPHY = Fraction(
    27456184068537188280192030893456921399469837765520527,
    791769791289026413846138063976450,
)
PALINSTROPHY = Fraction(
    265051512742677143517807776543394113724229111723640679848459,
    158353958257805282769227612795290,
)
NORMALIZED_PALINSTROPHY = Fraction(
    21120141591766793748911052076608767799582348035702635,
    437559091134172753121671877814370041597474531,
)
P2_MARGIN = Fraction(
    12672084954125130288248370561492058538226683060322629,
    437559091134172753121671877814370041597474531,
)
STRETCHING_SECOND = Fraction(
    386116448502767715112650480758292299728058117638912360267912447104,
    79176979128902641384613806397645,
)
BRACKET_SECOND = Fraction(
    233347762849777524772231852646878960849452105360591477720567530998592401943234467259881561328244684800,
    2309640468426133657688841300482111073411113328775680801387636369800183058633,
)
DELTA_FORWARD_LIMIT = Fraction(
    117847384984896465352669827975178034000,
    5688268184744245790581734411586810540767168903,
)
GAMMA_FORWARD_LIMIT = Fraction(
    191457958238497337142749638890961661335462714707057806532376302049964099034954031378430000,
    191457958234163296803774646193686754910917636094612986073971859944401771970827357193669961,
)
CHILD_RADII_SQUARED = (
    116214709,
    120274765,
    120670225,
    130266721,
    139977461,
    156657085,
    157799525,
    178591933,
    179971649,
    197899169,
    224632265,
    226345925,
    255820877,
    313742585,
    410278765,
    468200473,
    497675425,
    499389085,
    526122181,
    544049701,
    545429417,
    566221825,
    567364265,
    584043889,
    593754629,
    603351125,
    603746585,
    607806641,
)


class DepthThreeLaunchLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    dilation: PositiveInteger
    cutoff: PositiveInteger
    epsilon: Rational
    alpha: Rational
    first_form: Rational
    defect_norm_squared: Rational
    cubic_return: Rational
    threshold: Rational
    low_energy: Rational
    enstrophy: Rational
    palinstrophy: Rational
    normalized_palinstrophy: Rational
    p2_margin: Rational
    stretching: Rational
    stretching_first: Rational
    stretching_second: Rational
    flux: Rational
    flux_first: Rational
    flux_second: Rational
    bracket_second: Rational
    signal_second_fourth: Rational
    delta_forward_limit: Rational
    gamma_forward_limit: Rational

    @model_validator(mode="after")
    def has_the_exact_balanced_depth_three_launch(self) -> Self:
        if (self.dilation, self.cutoff, self.epsilon, self.alpha) != (
            DILATION,
            CUTOFF,
            EPSILON,
            ALPHA,
        ):
            raise ValueError("the depth-three parameters changed")
        if (self.first_form, self.defect_norm_squared, self.cubic_return) != (
            Fraction(),
            DEFECT_NORM_SQUARED,
            CUBIC_RETURN,
        ):
            raise ValueError("the operator ledger changed")
        if self.threshold != THRESHOLD or not 60 < self.threshold < STRENGTH:
            raise ValueError("the strength threshold changed")
        if (self.low_energy, self.enstrophy, self.palinstrophy) != (
            LOW_ENERGY,
            ENSTROPHY,
            PALINSTROPHY,
        ):
            raise ValueError("the launch norms changed")
        if self.normalized_palinstrophy != NORMALIZED_PALINSTROPHY:
            raise ValueError("the normalized palinstrophy changed")
        if self.p2_margin != P2_MARGIN or self.p2_margin <= 0:
            raise ValueError("strict P2 changed")
        if (
            self.stretching,
            self.stretching_first,
            self.flux,
            self.flux_first,
            self.flux_second,
        ) != (Fraction(), Fraction(), Fraction(), Fraction(), Fraction()):
            raise ValueError("the clean balanced launch changed")
        if self.stretching_second != STRETCHING_SECOND:
            raise ValueError("the positive stretching second jet changed")
        if self.bracket_second != BRACKET_SECOND:
            raise ValueError("the positive bracket second jet changed")
        expected_signal = self.palinstrophy * self.bracket_second**4 / self.enstrophy**5
        if self.signal_second_fourth != expected_signal or self.signal_second_fourth <= 0:
            raise ValueError("the positive signal second jet changed")
        if (
            self.delta_forward_limit,
            self.gamma_forward_limit,
        ) != (DELTA_FORWARD_LIMIT, GAMMA_FORWARD_LIMIT):
            raise ValueError("the positive-chart limits changed")
        return self


def _determinant(left: exact.Mode, right: exact.Mode) -> IntegerCoefficient:
    return left[0] * right[1] - left[1] * right[0]


def _signed(modes: ModeCollection) -> ModeCollection:
    return tuple(
        sorted({mode for positive in modes for mode in (positive, exact._negate_mode(positive))})
    )


def _scaled_gaussian(value: exact.Gaussian, scale: Rational) -> exact.Gaussian:
    return value[0] * scale, value[1] * scale


def _shape_base(parameter: Rational = EPSILON) -> ExactField:
    field: ExactField = {}
    weights = (
        Fraction(1) + parameter / 100,
        Fraction(1),
        parameter,
        parameter,
        parameter,
    )
    for mode, weight in zip((*OLD_BASE_POSITIVE, *NEW_CHORDS), weights, strict=True):
        if weight == 0:
            continue
        exact._set_hermitian_mode(
            field,
            mode,
            (
                (weight * -mode[1], Fraction()),
                (weight * mode[0], Fraction()),
                exact.ZERO_GAUSSIAN,
            ),
        )
    return field


def _scalar_field(scale: Rational) -> ExactField:
    field: ExactField = {}
    for mode, amplitude in zip(SCALAR_POSITIVE, PHASE_AMPLITUDES, strict=True):
        exact._set_hermitian_mode(
            field,
            mode,
            (
                exact.ZERO_GAUSSIAN,
                exact.ZERO_GAUSSIAN,
                _scaled_gaussian(amplitude, scale),
            ),
        )
    return field


def _advection(base: ExactField, scalar: ExactField) -> ExactField:
    return exact._nonlinear(moving._add(base, scalar))


def _operator_terms(parameter: Rational) -> tuple[Rational, Rational, Rational]:
    base = _shape_base(parameter)
    scalar = _scalar_field(Fraction(1))
    advected = _advection(base, scalar)
    defect = moving._add(
        moving._lambda(advected),
        moving._scale(advected, Fraction(-SCALAR_RADIUS_SQUARED)),
    )
    advected_twice = _advection(base, advected)
    return (
        jet._l2_inner(advected, defect),
        jet._l2_inner(defect, defect),
        3 * jet._l2_inner(defect, advected_twice),
    )


def _shortest_graph() -> tuple[dict[exact.Mode, NonnegativeInteger], Counter[exact.Mode]]:
    starts = _signed(SCALAR_POSITIVE)
    generators = _signed((*OLD_BASE_POSITIVE, *NEW_CHORDS))
    distances = {mode: 0 for mode in starts}
    path_counts: Counter[exact.Mode] = Counter({mode: 1 for mode in starts})
    queue = deque(starts)
    while queue:
        source = queue.popleft()
        source_distance = distances[source]
        if source_distance == 3:
            continue
        for generator in generators:
            if _determinant(generator, source) == 0:
                continue
            target = exact._add_modes(source, generator)
            candidate_distance = source_distance + 1
            if target not in distances:
                distances[target] = candidate_distance
                path_counts[target] = path_counts[source]
                queue.append(target)
            elif distances[target] == candidate_distance:
                path_counts[target] += path_counts[source]
    return distances, path_counts


def _first_generation_sources() -> SourceMap:
    mutable: defaultdict[exact.Mode, list[SourcePair]] = defaultdict(list)
    for base_mode in _signed((*OLD_BASE_POSITIVE, *NEW_CHORDS)):
        for scalar_mode in _signed(SCALAR_POSITIVE):
            if _determinant(base_mode, scalar_mode) != 0:
                mutable[exact._add_modes(base_mode, scalar_mode)].append((base_mode, scalar_mode))
    return {output: tuple(sorted(sources)) for output, sources in sorted(mutable.items())}


def _reachable_same_shell_graph() -> tuple[set[exact.Mode], set[SourcePair]]:
    generators = _signed((*OLD_BASE_POSITIVE, *NEW_CHORDS))
    vertices = set(_signed(SCALAR_POSITIVE))
    edges: set[SourcePair] = set()
    queue = deque(vertices)
    while queue:
        source = queue.popleft()
        for generator in generators:
            if _determinant(generator, source) == 0:
                continue
            target = exact._add_modes(source, generator)
            if exact._mode_squared(target) != SCALAR_RADIUS_SQUARED:
                continue
            edges.add((source, target))
            if target not in vertices:
                vertices.add(target)
                queue.append(target)
    return vertices, edges


def _scalar_advection(base: ExactField, scalar: ScalarField) -> ScalarField:
    result: ScalarField = {}
    negative_imaginary_unit = (Fraction(), Fraction(-1))
    for base_mode, velocity in base.items():
        for scalar_mode, amplitude in scalar.items():
            coupling = exact._gaussian_multiply(
                negative_imaginary_unit,
                exact._vector_dot(velocity, exact._mode_vector(scalar_mode)),
            )
            contribution = exact._gaussian_multiply(coupling, amplitude)
            output = exact._add_modes(base_mode, scalar_mode)
            combined = exact._gaussian_add(
                result.get(output, exact.ZERO_GAUSSIAN),
                contribution,
            )
            if combined == exact.ZERO_GAUSSIAN:
                result.pop(output, None)
            else:
                result[output] = combined
    return result


def _scalar_add(left: ScalarField, right: ScalarField) -> ScalarField:
    result = dict(left)
    for mode, value in right.items():
        combined = exact._gaussian_add(result.get(mode, exact.ZERO_GAUSSIAN), value)
        if combined == exact.ZERO_GAUSSIAN:
            result.pop(mode, None)
        else:
            result[mode] = combined
    return result


def _scalar_scale(field: ScalarField, scale: Rational) -> ScalarField:
    return {
        mode: exact._gaussian_scale(value, scale)
        for mode, value in field.items()
        if exact._gaussian_scale(value, scale) != exact.ZERO_GAUSSIAN
    }


def _scalar_heat(field: ScalarField) -> ScalarField:
    return {
        mode: exact._gaussian_scale(value, Fraction(exact._mode_squared(mode)))
        for mode, value in field.items()
    }


def _actual_terminal_jets() -> TerminalJets:
    base = moving._scale(_shape_base(), Fraction(STRENGTH))
    scalar_field = _scalar_field(SCALAR_SCALE)
    scalar = {mode: coefficient[2] for mode, coefficient in scalar_field.items()}
    jets = [scalar]
    for derivative_order in range(3):
        next_jet = _scalar_scale(_scalar_heat(jets[derivative_order]), Fraction(-1))
        for base_derivative_order in range(derivative_order + 1):
            scalar_derivative_order = derivative_order - base_derivative_order
            advected = _scalar_advection(base, jets[scalar_derivative_order])
            factor = Fraction(
                comb(derivative_order, base_derivative_order)
                * (-BASE_RADIUS_SQUARED) ** base_derivative_order
            )
            next_jet = _scalar_add(next_jet, _scalar_scale(advected, factor))
        jets.append(next_jet)
    return (
        jets[0].get(TERMINAL, exact.ZERO_GAUSSIAN),
        jets[1].get(TERMINAL, exact.ZERO_GAUSSIAN),
        jets[2].get(TERMINAL, exact.ZERO_GAUSSIAN),
        jets[3].get(TERMINAL, exact.ZERO_GAUSSIAN),
    )


def _actual_full_vector_jets() -> FullVectorJets:
    field = moving._add(
        moving._scale(_shape_base(), Fraction(STRENGTH)),
        _scalar_field(SCALAR_SCALE),
    )
    first = b42._actual_first(field)
    second = b42._actual_second(field, first)
    third = moving._add(
        exact._linearized_nonlinear(first, first),
        moving._add(
            exact._linearized_nonlinear(field, second),
            moving._scale(moving._lambda(second), Fraction(-1)),
        ),
    )
    return field, first, second, third


def _launch_ledger() -> DepthThreeLaunchLedger:
    first_form, defect_norm_squared, cubic_return = _operator_terms(EPSILON)
    field = moving._add(
        moving._scale(_shape_base(), Fraction(STRENGTH)),
        _scalar_field(SCALAR_SCALE),
    )
    first = b42._actual_first(field)
    second = b42._actual_second(field, first)
    low = b37._sharp_low(field, CUTOFF)
    low_energy = Fraction(1, 2) * jet._l2_inner(low, low)
    enstrophy = moving._inner(field, field)
    palinstrophy = moving._inner(field, moving._lambda(field))
    stretching = moving._inner(field, exact._nonlinear(field))
    stretching_first = moving._stretching_derivative(field, first)
    stretching_second = moving._stretching_second_derivative(
        field,
        first,
        first,
    ) + moving._stretching_derivative(field, second)
    flux = b42._low_flux(field, CUTOFF)
    flux_first = b42._low_flux_first(field, first, CUTOFF)
    flux_second = b42._low_flux_second(field, first, second, CUTOFF)
    bracket_second = 2 * low_energy * stretching_second / enstrophy - flux_second
    normalized_palinstrophy = palinstrophy / enstrophy
    delta_forward_limit = bracket_second / stretching_second
    return DepthThreeLaunchLedger(
        dilation=DILATION,
        cutoff=CUTOFF,
        epsilon=EPSILON,
        alpha=ALPHA,
        first_form=first_form,
        defect_norm_squared=defect_norm_squared,
        cubic_return=cubic_return,
        threshold=defect_norm_squared / cubic_return,
        low_energy=low_energy,
        enstrophy=enstrophy,
        palinstrophy=palinstrophy,
        normalized_palinstrophy=normalized_palinstrophy,
        p2_margin=Fraction(CUTOFF**2) - normalized_palinstrophy,
        stretching=stretching,
        stretching_first=stretching_first,
        stretching_second=stretching_second,
        flux=flux,
        flux_first=flux_first,
        flux_second=flux_second,
        bracket_second=bracket_second,
        signal_second_fourth=palinstrophy * bracket_second**4 / enstrophy**5,
        delta_forward_limit=delta_forward_limit,
        gamma_forward_limit=normalized_palinstrophy * delta_forward_limit,
    )


def test_rotation_orbit_and_every_chord_are_exactly_on_the_prescribed_shells() -> None:
    assert ORBIT[1] == exact._add_modes(ORBIT[0], (6591, -2197, 0))
    assert (
        tuple(
            (
                (12 * mode[0] - 5 * mode[1]) // 13,
                (5 * mode[0] + 12 * mode[1]) // 13,
                0,
            )
            for mode in ORBIT[:-1]
        )
        == ORBIT[1:]
    )
    assert (
        tuple(
            (
                ORBIT[index + 2][0] - ORBIT[index + 1][0],
                ORBIT[index + 2][1] - ORBIT[index + 1][1],
                0,
            )
            for index in range(3)
        )
        == NEW_CHORDS
    )
    assert {exact._mode_squared(mode) for mode in ORBIT} == {SCALAR_RADIUS_SQUARED}
    assert {exact._mode_squared(mode) for mode in NEW_CHORDS} == {BASE_RADIUS_SQUARED}
    assert all(coordinate % 13**2 == 0 for coordinate in NEW_CHORDS[0][:2])
    assert any(coordinate % 13**3 != 0 for coordinate in NEW_CHORDS[0][:2])
    assert all(coordinate % 13 == 0 for coordinate in NEW_CHORDS[1][:2])
    assert any(coordinate % 13**2 != 0 for coordinate in NEW_CHORDS[1][:2])
    assert any(coordinate % 13 != 0 for coordinate in NEW_CHORDS[2][:2])
    assert tuple(
        _determinant(chord, ORBIT[index + 1]) for index, chord in enumerate(NEW_CHORDS)
    ) == (
        -120670225,
        -120670225,
        -120670225,
    )


def test_exact_complete_bfs_has_depth_three_and_six_paths_without_shortcuts() -> None:
    distances, path_counts = _shortest_graph()
    assert Counter(distances.values()) == Counter({0: 10, 1: 92, 2: 420, 3: 1298})
    assert distances[TERMINAL] == 3
    assert path_counts[TERMINAL] == 6
    assert all(
        TERMINAL not in _shortest_graph_from_single_seed(seed, 2)
        for seed in _signed(SCALAR_POSITIVE)
    )
    assert {
        seed
        for seed in _signed(SCALAR_POSITIVE)
        if _shortest_graph_from_single_seed(seed, 3).get(TERMINAL) == 3
    } == {ORBIT[1]}


def _shortest_graph_from_single_seed(
    seed: exact.Mode,
    max_depth: NonnegativeInteger,
) -> dict[exact.Mode, NonnegativeInteger]:
    generators = _signed((*OLD_BASE_POSITIVE, *NEW_CHORDS))
    distances = {seed: 0}
    queue = deque((seed,))
    while queue:
        source = queue.popleft()
        if distances[source] == max_depth:
            continue
        for generator in generators:
            if _determinant(generator, source) == 0:
                continue
            target = exact._add_modes(source, generator)
            if target not in distances:
                distances[target] = distances[source] + 1
                queue.append(target)
    return distances


def test_all_six_shortest_path_products_are_nonzero_and_sum_without_cancellation() -> None:
    products: list[IntegerCoefficient] = []
    for order in permutations(NEW_CHORDS):
        current = ORBIT[1]
        product = 1
        for generator in order:
            product *= _determinant(generator, current)
            current = exact._add_modes(current, generator)
        assert current == TERMINAL
        products.append(product)
    assert tuple(products) == PATH_DETERMINANT_PRODUCTS
    assert sum(products) == PATH_DETERMINANT_SUM


def test_complete_reachable_same_shell_graph_is_only_the_path_and_its_conjugate() -> None:
    vertices, edges = _reachable_same_shell_graph()
    positive_edges = {
        directed_edge
        for left, right in pairwise(ORBIT)
        for directed_edge in ((left, right), (right, left))
    }
    expected_edges = positive_edges | {
        (exact._negate_mode(source), exact._negate_mode(target))
        for source, target in positive_edges
    }
    expected_vertices = (
        set(_signed(SCALAR_POSITIVE)) | set(ORBIT) | {exact._negate_mode(mode) for mode in ORBIT}
    )
    assert vertices == expected_vertices
    assert len(edges) == 16
    assert edges == expected_edges


def test_first_generation_collisions_remain_exactly_the_original_b43_four() -> None:
    source_map = _first_generation_sources()
    assert max(map(len, source_map.values())) == 2
    collisions = {output: sources for output, sources in source_map.items() if len(sources) > 1}
    assert all(len(sources) == 2 for sources in collisions.values())
    assert {
        output: exact._mode_squared(output) - SCALAR_RADIUS_SQUARED for output in collisions
    } == {
        (-24167, 0, 0): 270301304,
        (-10985, 0, 0): -193072360,
        (10985, 0, 0): -193072360,
        (24167, 0, 0): 270301304,
    }
    assert all(
        base_mode not in _signed(NEW_CHORDS)
        for sources in collisions.values()
        for base_mode, _scalar_mode in sources
    )


def test_conic_first_form_has_the_exact_nonzero_rational_root() -> None:
    zero_form, _zero_norm, _zero_return = _operator_terms(Fraction())
    positive_form, _positive_norm, _positive_return = _operator_terms(Fraction(1))
    negative_form, _negative_norm, _negative_return = _operator_terms(Fraction(-1))
    linear = (positive_form - negative_form) / 2
    quadratic = (positive_form + negative_form) / 2
    assert zero_form == 0
    assert (linear, quadratic) == (Q_LINEAR, Q_QUADRATIC)
    assert -linear / quadratic == EPSILON
    assert ALPHA == 1 + EPSILON / 100
    assert Q_LINEAR * EPSILON + Q_QUADRATIC * EPSILON**2 == 0
    assert _operator_terms(EPSILON)[0] == 0
    assert _operator_terms(Fraction(2))[0] == 2 * Q_LINEAR + 4 * Q_QUADRATIC


def test_exact_operator_threshold_is_strictly_between_sixty_and_sixty_one() -> None:
    first_form, defect_norm_squared, cubic_return = _operator_terms(EPSILON)
    assert first_form == 0
    assert defect_norm_squared == DEFECT_NORM_SQUARED
    assert cubic_return == CUBIC_RETURN
    assert defect_norm_squared / cubic_return == THRESHOLD
    assert defect_norm_squared - 60 * cubic_return > 0
    assert 61 * cubic_return - defect_norm_squared > 0


def test_actual_navier_stokes_terminal_jet_first_appears_at_order_three() -> None:
    assert exact._nonlinear(_shape_base()) == {}
    assert _actual_terminal_jets() == (
        exact.ZERO_GAUSSIAN,
        exact.ZERO_GAUSSIAN,
        exact.ZERO_GAUSSIAN,
        TERMINAL_THIRD_JET,
    )
    compact_formula = Fraction(4, 25) * STRENGTH**3 * EPSILON**3 * PATH_DETERMINANT_SUM
    assert TERMINAL_THIRD_JET == (compact_formula, Fraction())
    assert tuple(
        field.get(TERMINAL, exact.ZERO_VECTOR) for field in _actual_full_vector_jets()
    ) == (
        exact.ZERO_VECTOR,
        exact.ZERO_VECTOR,
        exact.ZERO_VECTOR,
        (
            exact.ZERO_GAUSSIAN,
            exact.ZERO_GAUSSIAN,
            TERMINAL_THIRD_JET,
        ),
    )


def test_cutoff_is_clean_and_the_full_launch_ledger_is_exact() -> None:
    field = moving._add(
        moving._scale(_shape_base(), Fraction(STRENGTH)),
        _scalar_field(SCALAR_SCALE),
    )
    child_radii = tuple(sorted({exact._mode_squared(mode) for mode in exact._nonlinear(field)}))
    assert child_radii == CHILD_RADII_SQUARED
    assert child_radii[0] == Fraction(313, 13) * DILATION**2
    assert child_radii[0] > CUTOFF**2 > BASE_RADIUS_SQUARED
    ledger = _launch_ledger()
    assert ledger.normalized_palinstrophy < CUTOFF**2
    assert ledger.stretching_second == (
        Fraction(STRENGTH**2, 10000) * (STRENGTH * CUBIC_RETURN - DEFECT_NORM_SQUARED)
    )
    assert ledger.bracket_second > 0
    assert ledger.signal_second_fourth > 0
    assert ledger.delta_forward_limit > 0
    assert ledger.gamma_forward_limit > 1


def test_launch_ledger_rejects_a_nonpositive_second_jet() -> None:
    ledger = _launch_ledger()
    with pytest.raises(ValueError, match="positive stretching second jet"):
        DepthThreeLaunchLedger.model_validate(
            {
                **ledger.model_dump(),
                "stretching_second": Fraction(),
            }
        )


def test_proof_freezes_the_local_result_and_every_nonclaim() -> None:
    proof = PROOF_PATH.read_text()
    required_phrases: Iterable[str] = (
        "complete signed on/off-shell distance is exactly three",
        "six shortest paths",
        "13-adic",
        "Q(epsilon)=L_1 epsilon+L_2 epsilon^2",
        "nonzero rational root",
        "zero below order three",
        "actual third terminal jet",
        "strict `eta=1` P2",
        "punctured forward positive chart",
        "no prescribed residence length",
        "not a centered-P1 theorem or counterexample",
        "parabolic Morrey",
        "continuation criterion",
        "global regularity",
        "Clay problem",
    )
    assert all(phrase in proof for phrase in required_phrases)
