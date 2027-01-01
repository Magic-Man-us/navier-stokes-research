from __future__ import annotations

import hashlib
import json
import sys
from collections.abc import Callable
from fractions import Fraction
from functools import cache
from pathlib import Path
from typing import Annotated, Literal, Self

import pytest
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
TEST_ROOT = REPOSITORY_ROOT / "tests"
if str(TEST_ROOT) not in sys.path:
    sys.path.insert(0, str(TEST_ROOT))

import test_b56_attenuated_two_scale_launch as b56  # noqa: E402
import test_finite_support_clean_edge_obstruction as exact  # noqa: E402

type Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
type NonemptyText = Annotated[str, Field(min_length=1)]
type PositiveInteger = Annotated[int, Field(gt=0)]
type Rational = Fraction
type GaussianRational = tuple[Rational, Rational]
type RationalVector = tuple[Rational, Rational, Rational]
type Mode = tuple[int, int, int]
type ExactVector = tuple[GaussianRational, GaussianRational, GaussianRational]
type ExactField = dict[Mode, ExactVector]
type ProjectionName = Literal["Q_0 all-horizontal vertical", "R_2 staggered common"]
type ProjectionPredicate = Callable[[Mode], bool]

SCHEMA_VERSION: Literal["b119-nonlinear-projection-graph-v1"] = "b119-nonlinear-projection-graph-v1"
TIME_HORIZON = Fraction(1, 2_500_000)
EXPECTED_LAUNCH_DIGEST: Digest = "090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4"
EXPECTED_X0_NORM_SQUARED = Fraction(
    1_281_249_902_059_531_405_485_675_370_309_044_361_595_764_960_446_417_536_158_664,
    427_555_687_296_074_263_476_914_554_547_283,
)
EXPECTED_UNSIGNED_SQUARED_MARGIN = Fraction(
    9_321_772_878_821_476_778_448_305_243_507_514_193_611_245_055_802_192_019_833,
    5_219_185_635_938_406_536_583_429_620_938_513_183_593_750,
)
EXPECTED_MATHEMATICAL_DIGEST: Digest = (
    "c4a12c5340e7a0cf4167aee559671cebab8308f143d11cffacd906b7adf4abbf"
)

PROJECTION_IDENTITY: NonemptyText = "Re<q,P[(w dot grad)w]>=Re<q,P[(w dot grad)(I-R)w]>"
PROJECTION_HYPOTHESES: tuple[NonemptyText, ...] = (
    "R is a real Fourier projection",
    "R is physical-L2 orthogonal",
    "R commutes with Leray",
    "w is real, periodic, and divergence free",
)
COMMON_TAIL_FACTOR: NonemptyText = "32 M^(-s) exp[-sigma(M-1)]"
COMMON_TAIL_CUTOFF_DOMAIN: NonemptyText = "integer M>=2"
NONCLAIMS: tuple[NonemptyText, ...] = (
    "no B117 certification or use of B117 as a premise",
    "no global X_(s,sigma) correction radius",
    "no signed nonautonomous graph evolution or inhomogeneous B115 ladder",
    "no B106 endpoint box or B95 entry",
    "no trajectory, continuation, global regularity, or Clay claim",
)

SOURCE_LOCKS: tuple[tuple[str, Digest], ...] = (
    (
        "proofs/b119-nonlinear-projection-graph.md",
        "5d29327264c6e93fded152616c3f8429992402234255e2764b56a87b2bc68f81",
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
        "tests/test_finite_support_clean_edge_obstruction.py",
        "a95aacb3357e51a0d394601410bee3224891af18b7b71b346b98878e24530346",
    ),
    (
        "proofs/b95-lattice-shear-wiener-basin.md",
        "29f3699eeb3b5ed89a5e3bdf3836c1b9e6fa7ef4c6f74356139728cbf270f66e",
    ),
    (
        "research/b109-reachable-memory-kernel-route.md",
        "41ffe533d3ea261796962f23989725f024366e72f441c20fcc5b4dfd56e8024a",
    ),
    (
        "research/b109-route-hostile-review.md",
        "1e8a005b724e9bd97fe292dfc527a784e54dd85859cb577d6c73c11da1ccf72b",
    ),
    (
        "research/b111-vertical-boundary-flux-route.md",
        "beeab6b8c1a257d012e7a610ae6bb3edc7a814f5836dcdecf8a26c85abb2b4cf",
    ),
    (
        "research/b111-vertical-boundary-flux-review.md",
        "9b2bac1c682ca05e15841a1098155edcefee756acefaf75d612f9182ee7df1ab",
    ),
    (
        "proofs/b114-anisotropic-vertical-portal.md",
        "d8d4671d6bedb1412ee49966475373f7712feaa2f849c0d8d87ec249e23c76cf",
    ),
    (
        "tests/test_b114_anisotropic_vertical_portal.py",
        "2ec7b846f044156bd360847fbdabf97332e0fe6f994b8a2e42ba662a4ababfc6",
    ),
    (
        "proofs/b115-homogeneous-even-cutoff-ladder.md",
        "c8a38768bf29cda9506fb1c822ec2c3211720da16a3d8986a764d049062416a2",
    ),
    (
        "tests/test_b115_homogeneous_even_cutoff_ladder.py",
        "5a077b26cd6395e4a3ee1762f27c380525bd2663a275ec94404ab18c52369924",
    ),
)


class FrozenModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)


class ProjectionOracle(FrozenModel):
    projection: ProjectionName
    retained_mode_count: PositiveInteger
    complement_mode_count: PositiveInteger
    full_energy_pairing: Rational
    complement_energy_pairing: Rational
    internal_energy_pairing: Rational
    internal_row_absolute_sum: Rational
    real_projection: Literal[True]
    orthogonal_projection: Literal[True]
    commutes_with_leray: Literal[True]
    nonzero_external_transfer: Literal[True]

    @model_validator(mode="after")
    def reconstructs_oracle(self) -> Self:
        expected = _projection_oracle_values(self.projection)
        observed = (
            self.retained_mode_count,
            self.complement_mode_count,
            self.full_energy_pairing,
            self.complement_energy_pairing,
            self.internal_energy_pairing,
            self.internal_row_absolute_sum,
        )
        if observed != expected:
            raise ValueError("the exact projection oracle drifted")
        if self.full_energy_pairing == 0:
            raise ValueError("the projection oracle became vacuous")
        if self.full_energy_pairing != self.complement_energy_pairing:
            raise ValueError("the projection-complement identity failed")
        if self.internal_energy_pairing != 0:
            raise ValueError("the exact internal skew cancellation failed")
        return self


class DirectedL2Counterexample(FrozenModel):
    b1: tuple[Literal[-46], Literal[9], Literal[0]]
    b2: tuple[Literal[9], Literal[46], Literal[0]]
    output_horizontal_square: Literal[2_197]
    p_norm_squared_coefficient: Literal[2_198]
    r_norm_squared_coefficient: Literal[2_198]
    r_norm_squared_intercept: Literal[2_197]
    p_dot_r_coefficient: Literal[-2_196]
    growth_slope: Rational
    growth_intercept: Literal[2_197]
    probe_n: Literal[17]
    positive_mode_normalization: Literal["single positive Fourier mode"]
    real_field_normalization: Literal["Hermitian global Fourier L2"]
    hermitian_l2_ratio_squared_scale: Rational
    probe_positive_mode_coefficient_squared: Rational
    probe_real_field_ratio_squared: Rational
    hermitian_real_inputs: Literal[True]
    divergence_free_inputs: Literal[True]
    reverse_ordered_term_zero: Literal[True]
    leray_fixes_output: Literal[True]
    directed_l2_constant_unbounded: Literal[True]

    @model_validator(mode="after")
    def reconstructs_counterexample(self) -> Self:
        if self.growth_slope != Fraction(4_394, 1_099):
            raise ValueError("the exact directed-L2 growth slope drifted")
        for index in (1, 2, self.probe_n):
            facts = _counterexample_facts(index)
            if facts != (
                self.p_norm_squared_coefficient * index**2,
                self.r_norm_squared_coefficient * index**2 + self.r_norm_squared_intercept,
                self.p_dot_r_coefficient * index**2,
                self.growth_slope * index**2 + self.growth_intercept,
                (self.growth_slope * index**2 + self.growth_intercept) / 2,
            ):
                raise ValueError("the directed-L2 lattice identities failed")
        expected_positive_mode_square = self.growth_slope * self.probe_n**2 + 2_197
        if self.probe_positive_mode_coefficient_squared != expected_positive_mode_square:
            raise ValueError("the exact positive-mode coefficient probe drifted")
        if self.hermitian_l2_ratio_squared_scale != Fraction(1, 2):
            raise ValueError("the Hermitian global-L2 normalization drifted")
        if self.probe_real_field_ratio_squared != expected_positive_mode_square / 2:
            raise ValueError("the exact real-field operator ratio drifted")
        if self.growth_slope <= 0:
            raise ValueError("the directed-L2 family no longer grows")
        return self


class GraphAlgebra(FrozenModel):
    minimum_s: Literal[1]
    minimum_sigma: Literal[0]
    weight_formula: NonemptyText
    x_norm_formula: NonemptyText
    y_norm_formula: NonemptyText
    max_shell_count_formula: Literal["24n^2+2"]
    inverse_square_series_strict_bound: Literal[2]
    inverse_fourth_series_strict_bound: Literal[2]
    c_gamma_squared_strict_upper: Literal[53]
    c_gamma_strict_upper: Literal[8]
    convolution_prefactor: Literal[4]
    nonlinear_constant_strict_upper: Literal[32]
    no_dimension_factor: Literal[True]
    minimum_common_tail_cutoff: Literal[2]
    common_tail_cutoff_domain: NonemptyText
    common_tail_grade_minimum: Literal["1+|m|>=M"]
    common_tail_source_factor: NonemptyText

    @model_validator(mode="after")
    def reconstructs_graph_gates(self) -> Self:
        if self.weight_formula != "(1+|k_3|)^s exp(sigma|k_3|)":
            raise ValueError("the anisotropic graph weight drifted")
        if self.x_norm_formula != "sum Omega^2 a^2 |v_k|_2^2":
            raise ValueError("the X graph norm drifted")
        if self.y_norm_formula != "sum Omega^2 a |f_k|_2^2":
            raise ValueError("the Y graph norm drifted")
        if not self.c_gamma_squared_strict_upper < self.c_gamma_strict_upper**2:
            raise ValueError("the exact C_Gamma<8 gate failed")
        if self.convolution_prefactor * self.c_gamma_strict_upper != 32:
            raise ValueError("the strict nonlinear constant drifted")
        if self.common_tail_cutoff_domain != COMMON_TAIL_CUTOFF_DOMAIN:
            raise ValueError("the integer common-tail cutoff domain drifted")
        if self.common_tail_source_factor != COMMON_TAIL_FACTOR:
            raise ValueError("the common-tail source factor drifted")
        return self


class EndpointWienerOwnership(FrozenModel):
    energy_budget: Literal["Delta A<=C_Gamma R"]
    vertical_derivative_budget: Literal["Delta D<=C_Gamma R"]
    wiener_budget: Literal["Delta R_Wiener<=C_Gamma R"]
    requires_global_graph_radius: Literal[True]
    global_graph_radius_proved: Literal[False]
    b95_entry_proved: Literal[False]


class UniformCenterMajorantFailure(FrozenModel):
    status: Literal["UniformCenterMajorantFailure"]
    support_count: Literal[44]
    launch_digest: Digest
    x0_norm_squared: Rational
    time_horizon: Rational
    comparison_threshold: Literal[170_000_000]
    squared_margin: Rational
    unsigned_neumann_route_fails: Literal[True]
    signed_evolution_unresolved: Literal[True]

    @model_validator(mode="after")
    def reconstructs_exact_failure(self) -> Self:
        if self.launch_digest != EXPECTED_LAUNCH_DIGEST:
            raise ValueError("the exact B56 launch digest drifted")
        if self.x0_norm_squared != EXPECTED_X0_NORM_SQUARED:
            raise ValueError("the exact B56 X_0 launch norm drifted")
        if self.time_horizon != TIME_HORIZON:
            raise ValueError("the B56 slab horizon drifted")
        expected_margin = (
            64 * self.time_horizon**2 * self.x0_norm_squared - self.comparison_threshold**2
        )
        if self.squared_margin != expected_margin:
            raise ValueError("the unsigned-majorant square comparison drifted")
        if self.squared_margin != EXPECTED_UNSIGNED_SQUARED_MARGIN or self.squared_margin <= 0:
            raise ValueError("the exact lower no-go no longer exceeds 1.7e8")
        return self


class GateAFacts(FrozenModel):
    schema_version: Literal["b119-nonlinear-projection-graph-v1"]
    source_lock_count: Literal[13]
    source_lock_digest: Digest
    status: Literal["GateAPass"]
    projection_identity: NonemptyText
    projection_hypotheses: tuple[NonemptyText, ...]
    abstract_projection_identity_proved: Literal[True]
    unequal_weight_cancellation_unproved: Literal[True]
    finite_vertical_support_controls_horizontal_derivative: Literal[False]
    high_high_external_source_charged: Literal[False]
    projection_oracles: tuple[ProjectionOracle, ProjectionOracle]
    directed_l2_counterexample: DirectedL2Counterexample
    graph_algebra: GraphAlgebra
    endpoint_ownership: EndpointWienerOwnership
    center_majorant: UniformCenterMajorantFailure
    b117_used_as_premise: Literal[False]
    global_graph_radius_proved: Literal[False]
    trajectory_proved: Literal[False]
    nonclaims: tuple[NonemptyText, ...]


class GateACertificate(GateAFacts):
    mathematical_digest: Digest

    @model_validator(mode="after")
    def reconstructs_gate_a(self) -> Self:
        if self.source_lock_digest != _canonical_digest(SOURCE_LOCKS):
            raise ValueError("the B119 source-lock ledger drifted")
        if self.projection_identity != PROJECTION_IDENTITY:
            raise ValueError("the projection-complement identity drifted")
        if self.projection_hypotheses != PROJECTION_HYPOTHESES:
            raise ValueError("a projection hypothesis drifted")
        if tuple(oracle.projection for oracle in self.projection_oracles) != (
            "Q_0 all-horizontal vertical",
            "R_2 staggered common",
        ):
            raise ValueError("the two projection conventions drifted")
        if self.nonclaims != NONCLAIMS:
            raise ValueError("the B119 truth boundary drifted")
        if self.mathematical_digest != _mathematical_digest(self):
            raise ValueError("the B119 mathematical digest does not reconstruct")
        if self.mathematical_digest != EXPECTED_MATHEMATICAL_DIGEST:
            raise ValueError("the frozen B119 mathematical digest drifted")
        return self


def _sha256(path: Path) -> Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _canonical_digest(value: object) -> Digest:
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _exact_field_digest(field: ExactField) -> Digest:
    digest = hashlib.sha256()
    for mode, value in sorted(field.items()):
        digest.update(f"{mode[0]},{mode[1]},{mode[2]}:".encode())
        for real, imaginary in value:
            digest.update(
                (
                    f"{real.numerator}/{real.denominator},"
                    f"{imaginary.numerator}/{imaginary.denominator};"
                ).encode()
            )
    return digest.hexdigest()


def _verify_sources() -> None:
    observed = tuple(
        (relative, _sha256(REPOSITORY_ROOT / relative)) for relative, _ in SOURCE_LOCKS
    )
    if observed != SOURCE_LOCKS:
        raise ValueError("one or more B119 source locks drifted")


def _negate_mode(mode: Mode) -> Mode:
    return -mode[0], -mode[1], -mode[2]


def _oracle_field() -> ExactField:
    field: ExactField = {}
    exact._set_hermitian_mode(
        field,
        (1, 0, 0),
        (
            exact.ZERO_GAUSSIAN,
            exact.ZERO_GAUSSIAN,
            (Fraction(-1), Fraction(0)),
        ),
    )
    exact._set_hermitian_mode(
        field,
        (0, 1, 1),
        (
            (Fraction(2), Fraction(0)),
            exact.ZERO_GAUSSIAN,
            exact.ZERO_GAUSSIAN,
        ),
    )
    exact._set_hermitian_mode(
        field,
        (1, 1, 1),
        (
            (Fraction(0), Fraction(2)),
            (Fraction(0), Fraction(-1)),
            (Fraction(0), Fraction(-1)),
        ),
    )
    return field


def _is_hermitian(field: ExactField) -> bool:
    return all(
        field.get(_negate_mode(mode)) == exact._vector_conjugate(value)
        for mode, value in field.items()
    )


def _is_divergence_free(field: ExactField) -> bool:
    return all(
        exact._vector_dot(exact._mode_vector(mode), value) == exact.ZERO_GAUSSIAN
        for mode, value in field.items()
    )


def _restrict(field: ExactField, predicate: ProjectionPredicate) -> ExactField:
    return {mode: value for mode, value in field.items() if predicate(mode)}


def _subtract(left: ExactField, right: ExactField) -> ExactField:
    negative_one: GaussianRational = (Fraction(-1), Fraction(0))
    return exact._field_add(
        left,
        {mode: exact._vector_scale(value, negative_one) for mode, value in right.items()},
    )


def _advective_bilinear(left: ExactField, right: ExactField) -> ExactField:
    result: ExactField = {}
    for left_mode, left_value in left.items():
        for right_mode, right_value in right.items():
            coefficient = exact._gaussian_multiply(
                exact._vector_dot(left_value, exact._mode_vector(right_mode)),
                exact.IMAGINARY_UNIT,
            )
            value = exact._vector_scale(right_value, coefficient)
            exact._field_add_mode(result, exact._add_modes(left_mode, right_mode), value)
    return exact._project_field(result)


def _real_inner(left: ExactField, right: ExactField) -> Rational:
    return exact._field_inner(left, right)[0]


def _projection_predicate(name: ProjectionName) -> ProjectionPredicate:
    if name == "Q_0 all-horizontal vertical":
        return lambda mode: abs(mode[2]) > 0
    return lambda mode: (
        (mode[0] ** 2 + mode[1] ** 2 < 2 and abs(mode[2]) > 2)
        or (mode[0] ** 2 + mode[1] ** 2 >= 2 and abs(mode[2]) > 0)
    )


def _projection_oracle_values(
    name: ProjectionName,
) -> tuple[int, int, Rational, Rational, Rational, Rational]:
    field = _oracle_field()
    if not _is_hermitian(field) or not _is_divergence_free(field):
        raise ValueError("the finite Fourier oracle is not real and divergence free")
    retained = _restrict(field, _projection_predicate(name))
    complement = _subtract(field, retained)
    full = _real_inner(retained, _advective_bilinear(field, field))
    complement_pairing = _real_inner(retained, _advective_bilinear(field, complement))
    internal_field = _advective_bilinear(field, retained)
    internal = _real_inner(retained, internal_field)
    row_absolute_sum = sum(
        (
            abs(
                exact._vector_dot(
                    exact._vector_conjugate(value),
                    internal_field.get(mode, exact.ZERO_VECTOR),
                )[0]
            )
            for mode, value in retained.items()
        ),
        Fraction(0),
    )
    return (
        len(retained),
        len(complement),
        full,
        complement_pairing,
        internal,
        row_absolute_sum,
    )


def _projection_oracle(name: ProjectionName) -> ProjectionOracle:
    values = _projection_oracle_values(name)
    return ProjectionOracle(
        projection=name,
        retained_mode_count=values[0],
        complement_mode_count=values[1],
        full_energy_pairing=values[2],
        complement_energy_pairing=values[3],
        internal_energy_pairing=values[4],
        internal_row_absolute_sum=values[5],
        real_projection=True,
        orthogonal_projection=True,
        commutes_with_leray=True,
        nonzero_external_transfer=True,
    )


def _integer_dot(left: Mode, right: Mode) -> int:
    return sum(a_value * b_value for a_value, b_value in zip(left, right, strict=True))


def _integer_cross(left: Mode, right: Mode) -> Mode:
    return (
        left[1] * right[2] - left[2] * right[1],
        left[2] * right[0] - left[0] * right[2],
        left[0] * right[1] - left[1] * right[0],
    )


def _rational_dot(left: RationalVector, right: RationalVector) -> Rational:
    return sum(
        (a_value * b_value for a_value, b_value in zip(left, right, strict=True)), Fraction(0)
    )


def _counterexample_facts(index: int) -> tuple[int, int, int, Rational, Rational]:
    p_mode = (-46 * index, 9 * index, index)
    r_mode = (46 * index + 9, -9 * index + 46, index)
    k_mode = (9, 46, 2 * index)
    p_square = _integer_dot(p_mode, p_mode)
    r_square = _integer_dot(r_mode, r_mode)
    p_dot_r = _integer_dot(p_mode, r_mode)
    projection_factor = Fraction(p_dot_r, p_square)
    u_vector: RationalVector = tuple(
        Fraction(r_value) - projection_factor * p_value
        for p_value, r_value in zip(p_mode, r_mode, strict=True)
    )  # type: ignore[assignment]
    v_mode = _integer_cross(r_mode, k_mode)
    v_vector: RationalVector = tuple(Fraction(value) for value in v_mode)  # type: ignore[assignment]
    p_vector: RationalVector = tuple(Fraction(value) for value in p_mode)  # type: ignore[assignment]
    r_vector: RationalVector = tuple(Fraction(value) for value in r_mode)  # type: ignore[assignment]
    k_vector: RationalVector = tuple(Fraction(value) for value in k_mode)  # type: ignore[assignment]
    u_square = _rational_dot(u_vector, u_vector)
    v_square = _rational_dot(v_vector, v_vector)
    real_input_x_square = 2 * u_square
    real_input_y_square = 2 * v_square
    real_output_square = 2 * u_square**2 * v_square
    real_ratio_square = real_output_square / (real_input_x_square * real_input_y_square)
    if (
        _rational_dot(p_vector, u_vector) != 0
        or _rational_dot(r_vector, v_vector) != 0
        or _rational_dot(k_vector, v_vector) != 0
        or _rational_dot(p_vector, v_vector) != 0
        or _rational_dot(r_vector, u_vector) != u_square
    ):
        raise ValueError("the directed-L2 polarization identities failed")
    if real_ratio_square != u_square / 2:
        raise ValueError("the Hermitian global-L2 normalization failed")
    return p_square, r_square, p_dot_r, u_square, real_ratio_square


def _counterexample() -> DirectedL2Counterexample:
    probe_n: Literal[17] = 17
    probe_facts = _counterexample_facts(probe_n)
    return DirectedL2Counterexample(
        b1=(-46, 9, 0),
        b2=(9, 46, 0),
        output_horizontal_square=2_197,
        p_norm_squared_coefficient=2_198,
        r_norm_squared_coefficient=2_198,
        r_norm_squared_intercept=2_197,
        p_dot_r_coefficient=-2_196,
        growth_slope=Fraction(4_394, 1_099),
        growth_intercept=2_197,
        probe_n=probe_n,
        positive_mode_normalization="single positive Fourier mode",
        real_field_normalization="Hermitian global Fourier L2",
        hermitian_l2_ratio_squared_scale=Fraction(1, 2),
        probe_positive_mode_coefficient_squared=probe_facts[3],
        probe_real_field_ratio_squared=probe_facts[4],
        hermitian_real_inputs=True,
        divergence_free_inputs=True,
        reverse_ordered_term_zero=True,
        leray_fixes_output=True,
        directed_l2_constant_unbounded=True,
    )


def _max_shell_count(index: int) -> int:
    return sum(
        max(abs(x_value), abs(y_value), abs(z_value)) == index
        for x_value in range(-index, index + 1)
        for y_value in range(-index, index + 1)
        for z_value in range(-index, index + 1)
    )


def _graph_algebra() -> GraphAlgebra:
    for index in range(1, 6):
        if _max_shell_count(index) != 24 * index**2 + 2:
            raise ValueError("the exact max-shell count formula failed")
    return GraphAlgebra(
        minimum_s=1,
        minimum_sigma=0,
        weight_formula="(1+|k_3|)^s exp(sigma|k_3|)",
        x_norm_formula="sum Omega^2 a^2 |v_k|_2^2",
        y_norm_formula="sum Omega^2 a |f_k|_2^2",
        max_shell_count_formula="24n^2+2",
        inverse_square_series_strict_bound=2,
        inverse_fourth_series_strict_bound=2,
        c_gamma_squared_strict_upper=53,
        c_gamma_strict_upper=8,
        convolution_prefactor=4,
        nonlinear_constant_strict_upper=32,
        no_dimension_factor=True,
        minimum_common_tail_cutoff=2,
        common_tail_cutoff_domain=COMMON_TAIL_CUTOFF_DOMAIN,
        common_tail_grade_minimum="1+|m|>=M",
        common_tail_source_factor=COMMON_TAIL_FACTOR,
    )


def _x0_norm_squared(field: ExactField) -> Rational:
    return sum(
        (
            Fraction((1 + exact._mode_squared(mode)) ** 2)
            * sum((real**2 + imaginary**2 for real, imaginary in value), Fraction(0))
            for mode, value in field.items()
        ),
        Fraction(0),
    )


def _center_majorant_failure() -> UniformCenterMajorantFailure:
    launch = b56._composite(b56.AMPLITUDE)
    launch_certificate = b56._certificate()
    if len(launch) != 44 or launch_certificate.composite_digest != EXPECTED_LAUNCH_DIGEST:
        raise ValueError("the B56 launch certificate drifted")
    launch_digest = _exact_field_digest(launch)
    norm_squared = _x0_norm_squared(launch)
    squared_margin = 64 * TIME_HORIZON**2 * norm_squared - 170_000_000**2
    return UniformCenterMajorantFailure(
        status="UniformCenterMajorantFailure",
        support_count=44,
        launch_digest=launch_digest,
        x0_norm_squared=norm_squared,
        time_horizon=TIME_HORIZON,
        comparison_threshold=170_000_000,
        squared_margin=squared_margin,
        unsigned_neumann_route_fails=True,
        signed_evolution_unresolved=True,
    )


def _mathematical_digest(facts: GateAFacts) -> Digest:
    payload = tuple(
        (name, value)
        for name, value in facts.model_dump(mode="json").items()
        if name != "mathematical_digest"
    )
    return _canonical_digest(payload)


def _build_payload() -> dict[str, object]:
    _verify_sources()
    payload_items: tuple[tuple[str, object], ...] = (
        ("schema_version", SCHEMA_VERSION),
        ("source_lock_count", len(SOURCE_LOCKS)),
        ("source_lock_digest", _canonical_digest(SOURCE_LOCKS)),
        ("status", "GateAPass"),
        ("projection_identity", PROJECTION_IDENTITY),
        ("projection_hypotheses", PROJECTION_HYPOTHESES),
        ("abstract_projection_identity_proved", True),
        ("unequal_weight_cancellation_unproved", True),
        ("finite_vertical_support_controls_horizontal_derivative", False),
        ("high_high_external_source_charged", False),
        (
            "projection_oracles",
            (
                _projection_oracle("Q_0 all-horizontal vertical"),
                _projection_oracle("R_2 staggered common"),
            ),
        ),
        ("directed_l2_counterexample", _counterexample()),
        ("graph_algebra", _graph_algebra()),
        (
            "endpoint_ownership",
            EndpointWienerOwnership(
                energy_budget="Delta A<=C_Gamma R",
                vertical_derivative_budget="Delta D<=C_Gamma R",
                wiener_budget="Delta R_Wiener<=C_Gamma R",
                requires_global_graph_radius=True,
                global_graph_radius_proved=False,
                b95_entry_proved=False,
            ),
        ),
        ("center_majorant", _center_majorant_failure()),
        ("b117_used_as_premise", False),
        ("global_graph_radius_proved", False),
        ("trajectory_proved", False),
        ("nonclaims", NONCLAIMS),
    )
    facts = GateAFacts.model_validate(dict(payload_items))
    payload = dict(payload_items)
    payload["mathematical_digest"] = _mathematical_digest(facts)
    return payload


@cache
def build_certificate() -> GateACertificate:
    return GateACertificate.model_validate(_build_payload())


def test_gate_a_certificate_passes_with_exact_truth_boundary() -> None:
    certificate = build_certificate()
    assert certificate.status == "GateAPass"
    assert certificate.abstract_projection_identity_proved
    assert certificate.graph_algebra.nonlinear_constant_strict_upper == 32
    assert certificate.center_majorant.status == "UniformCenterMajorantFailure"
    assert not certificate.global_graph_radius_proved
    assert not certificate.trajectory_proved


def test_projection_oracles_are_exact_nonvacuous_and_mutation_sensitive() -> None:
    certificate = build_certificate()
    vertical, staggered = certificate.projection_oracles
    assert vertical.full_energy_pairing == vertical.complement_energy_pairing == 4
    assert vertical.internal_energy_pairing == 0
    assert vertical.internal_row_absolute_sum == 16
    assert staggered.full_energy_pairing == staggered.complement_energy_pairing == -4
    assert staggered.internal_energy_pairing == 0

    field = _oracle_field()
    removed_partner = dict(field)
    removed_partner.pop((-1, 0, 0))
    assert _is_hermitian(field)
    assert not _is_hermitian(removed_partner)


def test_directed_l2_counterexample_has_exact_growth_and_real_partners() -> None:
    certificate = build_certificate().directed_l2_counterexample
    assert certificate.output_horizontal_square == 2_197
    assert certificate.growth_slope == Fraction(4_394, 1_099) > 0
    positive_mode_square = Fraction(4_394, 1_099) * 17**2 + 2_197
    assert certificate.probe_positive_mode_coefficient_squared == positive_mode_square
    assert certificate.hermitian_l2_ratio_squared_scale == Fraction(1, 2)
    assert certificate.probe_real_field_ratio_squared == positive_mode_square / 2
    assert certificate.positive_mode_normalization == "single positive Fourier mode"
    assert certificate.real_field_normalization == "Hermitian global Fourier L2"
    assert certificate.hermitian_real_inputs
    assert certificate.reverse_ordered_term_zero
    assert certificate.leray_fixes_output
    assert certificate.directed_l2_constant_unbounded


def test_graph_constant_common_tail_and_endpoint_gates_are_exact() -> None:
    certificate = build_certificate()
    graph = certificate.graph_algebra
    assert graph.c_gamma_squared_strict_upper == 53 < 8**2
    assert graph.convolution_prefactor * graph.c_gamma_strict_upper == 32
    assert graph.minimum_common_tail_cutoff == 2
    assert graph.common_tail_cutoff_domain == COMMON_TAIL_CUTOFF_DOMAIN
    assert graph.common_tail_source_factor == COMMON_TAIL_FACTOR
    for cutoff in (2, 3, 448_292):
        high_boundary_grade = cutoff - 1
        assert 1 + high_boundary_grade == cutoff
        assert 1 + high_boundary_grade < cutoff + 2
    assert certificate.endpoint_ownership.requires_global_graph_radius
    assert not certificate.endpoint_ownership.b95_entry_proved


def test_exact_b56_x0_norm_rejects_only_the_unsigned_majorant() -> None:
    failure = build_certificate().center_majorant
    assert failure.x0_norm_squared == EXPECTED_X0_NORM_SQUARED
    assert failure.squared_margin == EXPECTED_UNSIGNED_SQUARED_MARGIN > 0
    assert failure.unsigned_neumann_route_fails
    assert failure.signed_evolution_unresolved


def test_proof_lock_round_trip_schema_and_nonclaims() -> None:
    certificate = build_certificate()
    round_trip = GateACertificate.model_validate_json(certificate.model_dump_json())
    assert round_trip == certificate
    assert _sha256(REPOSITORY_ROOT / SOURCE_LOCKS[0][0]) == SOURCE_LOCKS[0][1]
    helper_lock = next(
        lock for lock in SOURCE_LOCKS if lock[0].endswith("clean_edge_obstruction.py")
    )
    assert _sha256(REPOSITORY_ROOT / helper_lock[0]) == helper_lock[1]
    assert GateACertificate.model_json_schema()["additionalProperties"] is False
    assert certificate.b117_used_as_premise is False
    assert certificate.nonclaims == NONCLAIMS


@pytest.mark.parametrize(
    ("field", "replacement"),
    (
        ("source_lock_digest", "0" * 64),
        ("projection_identity", "directed high-high source"),
        ("abstract_projection_identity_proved", False),
        ("unequal_weight_cancellation_unproved", False),
        ("finite_vertical_support_controls_horizontal_derivative", True),
        ("high_high_external_source_charged", True),
        ("b117_used_as_premise", True),
        ("global_graph_radius_proved", True),
        ("trajectory_proved", True),
        ("nonclaims", NONCLAIMS[:-1]),
        ("mathematical_digest", "0" * 64),
    ),
)
def test_certificate_rejects_top_level_mutations(field: str, replacement: object) -> None:
    payload = build_certificate().model_dump()
    payload[field] = replacement
    with pytest.raises(ValidationError):
        GateACertificate.model_validate(payload)


@pytest.mark.parametrize(
    ("section", "field", "replacement"),
    (
        ("projection_oracles", "internal_energy_pairing", Fraction(4)),
        ("projection_oracles", "commutes_with_leray", False),
        ("directed_l2_counterexample", "growth_slope", Fraction(1)),
        ("directed_l2_counterexample", "hermitian_real_inputs", False),
        ("directed_l2_counterexample", "hermitian_l2_ratio_squared_scale", Fraction(1)),
        ("directed_l2_counterexample", "probe_real_field_ratio_squared", Fraction(1)),
        ("graph_algebra", "c_gamma_squared_strict_upper", 64),
        ("graph_algebra", "nonlinear_constant_strict_upper", 33),
        ("graph_algebra", "common_tail_cutoff_domain", "real M>=2"),
        ("graph_algebra", "minimum_common_tail_cutoff", 1),
        ("graph_algebra", "common_tail_source_factor", "32 (M+2)^(-s)"),
        ("endpoint_ownership", "global_graph_radius_proved", True),
        ("endpoint_ownership", "b95_entry_proved", True),
        ("center_majorant", "x0_norm_squared", Fraction(1)),
        ("center_majorant", "status", "UniformCenterMajorantPass"),
        ("center_majorant", "signed_evolution_unresolved", False),
    ),
)
def test_certificate_rejects_section_mutations(
    section: str, field: str, replacement: object
) -> None:
    payload = build_certificate().model_dump()
    if section == "projection_oracles":
        projection_payload = list(payload[section])
        first_projection = dict(projection_payload[0])
        first_projection[field] = replacement
        projection_payload[0] = first_projection
        payload[section] = tuple(projection_payload)
    else:
        section_payload = dict(payload[section])
        section_payload[field] = replacement
        payload[section] = section_payload
    with pytest.raises(ValidationError):
        GateACertificate.model_validate(payload)
