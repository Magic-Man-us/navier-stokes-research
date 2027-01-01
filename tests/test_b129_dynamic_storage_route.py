from __future__ import annotations

import hashlib
from fractions import Fraction
from functools import cache
from pathlib import Path
from typing import Annotated, Literal, Self

import pytest
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

type Rational = Fraction
type Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
type NonemptyText = Annotated[str, Field(min_length=1, max_length=256)]
type FieldName = str
type WaveNumber = int
type Count = int
type Decision = bool
type Coordinate = Literal[0, 1, 2]
type Mode = tuple[WaveNumber, WaveNumber, WaveNumber]
type Gaussian = tuple[Rational, Rational]
type ExactVector = tuple[Gaussian, Gaussian, Gaussian]
type ExactField = dict[Mode, ExactVector]
type Payload = dict[str, object]

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
ROUTE_PATH = REPOSITORY_ROOT / "research" / "b129-dynamic-storage-route.md"
REVIEW_PATH = REPOSITORY_ROOT / "research" / "b129-dynamic-storage-route-review.md"
SCHEMA_VERSION: Literal["b129-dynamic-storage-route-v1"] = "b129-dynamic-storage-route-v1"
EXPECTED_MATHEMATICAL_DIGEST: Digest = (
    "60321998fe706349453ca2a949a2ad2c9a319a32f6fe8e3f2816a3cfade7e8f9"
)

SOURCE_LOCKS: tuple[tuple[NonemptyText, Digest], ...] = (
    (
        "research/b129-dynamic-storage-route.md",
        "6a347ceea7c6abf7ab06fa7daab5417ab139d544f3defa56d91c8382bae33297",
    ),
    (
        "research/b129-dynamic-storage-route-review.md",
        "6d0ccce16833ac4a67931905cb7c09c216879920b33f6033e766bfcc32fcc705",
    ),
    (
        "proofs/b125-fixed-vertical-band-global-center.md",
        "8c44c9a613dde98afa830843d35e554f5d4211e78ab8c65c01c3cabb11edafcd",
    ),
    (
        "research/b126-fixed-band-source-relative-energy.md",
        "1f2ba8837ff062f3b92f68f8abba1e7677a5dd8b21cc7c5859080ac62dca2c31",
    ),
    (
        "research/b126-fixed-band-source-relative-energy-review.md",
        "c5f126889388ac89e6e72450c616085b34d2cc2d94abc42eb89c5714fa5b8c75",
    ),
)

NONCLAIMS: tuple[NonemptyText, ...] = (
    "no existence proof for a non-diagonal strong storage",
    "no small, strong, or unique B125 correction",
    "no globally regular B56 unprojected trajectory",
    "no finite-truncation control of the Fourier tails",
    "no estimate uniform in the vertical-band cutoff",
    "no arbitrary-data three-dimensional regularity theorem",
    "no singularity or blowup theorem",
    "no Clay Millennium solution",
)

ZERO_GAUSSIAN: Gaussian = (Fraction(0), Fraction(0))
ZERO_VECTOR: ExactVector = (ZERO_GAUSSIAN, ZERO_GAUSSIAN, ZERO_GAUSSIAN)


class FrozenCertificateModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        revalidate_instances="always",
        strict=True,
        validate_default=True,
    )


class TriadTransferOracle(FrozenCertificateModel):
    support_count: Count
    retained_support_count: Count
    exterior_support_count: Count
    hermitian: Decision
    divergence_free: Decision
    retained_transfer: Rational
    exterior_transfer: Rational
    total_energy_transfer: Rational
    weighted_cubic_prefactor: Rational


class TriadTransferLedger(FrozenCertificateModel):
    support_count: Literal[6]
    retained_support_count: Literal[2]
    exterior_support_count: Literal[4]
    hermitian: Literal[True]
    divergence_free: Literal[True]
    retained_transfer: Rational
    exterior_transfer: Rational
    total_energy_transfer: Rational
    weighted_cubic_prefactor: Rational

    @model_validator(mode="after")
    def reconstructs_exact_transfer(self: Self) -> Self:
        expected = _triad_transfer_ledger()
        observed: tuple[object, ...] = (
            self.support_count,
            self.retained_support_count,
            self.exterior_support_count,
            self.hermitian,
            self.divergence_free,
            self.retained_transfer,
            self.exterior_transfer,
            self.total_energy_transfer,
            self.weighted_cubic_prefactor,
        )
        reconstructed: tuple[object, ...] = (
            expected.support_count,
            expected.retained_support_count,
            expected.exterior_support_count,
            expected.hermitian,
            expected.divergence_free,
            expected.retained_transfer,
            expected.exterior_transfer,
            expected.total_energy_transfer,
            expected.weighted_cubic_prefactor,
        )
        if observed != reconstructed:
            raise ValueError("the exact six-mode transfer drifted")
        return self


class TwoWeightNoGoLedger(FrozenCertificateModel):
    storage_class: Literal["S(t)=a(t)E2+b(t)(I-E2)"]
    state_quantifier: Literal["every smooth divergence-free state"]
    amplitude_quantifier: Literal["every real lambda"]
    maximum_other_state_degree: Literal[2]
    prescribed_source_degree: Literal[1]
    exact_cubic_formula: Literal["2(a-b)lambda^3"]
    unequal_weights_excluded: Literal[True]
    local_ball_excluded: Literal[False]
    nonquadratic_storage_excluded: Literal[False]


class ScalarEquivalenceLedger(FrozenCertificateModel):
    energy: Rational
    dissipation: Rational
    center_gradient_fourth: Rational
    source_squared: Rational
    coefficient: Rational
    scalar_weight: Rational
    scalar_weight_derivative: Rational
    energy_derivative_at_equality: Rational
    weighted_balance_residual: Rational
    controlled_space: Literal["Linf_tL2_x intersect L2_tH1_x"]
    stronger_than_b126: Literal[False]

    @model_validator(mode="after")
    def reconstructs_integrating_factor_identity(self: Self) -> Self:
        expected_derivative = (
            self.coefficient * self.center_gradient_fourth * self.energy
            + 2 * self.source_squared
            - self.dissipation
        )
        expected_weight_derivative = (
            -self.coefficient * self.center_gradient_fourth * self.scalar_weight
        )
        weighted_residual = (
            self.scalar_weight_derivative * self.energy
            + self.scalar_weight * self.energy_derivative_at_equality
            + self.scalar_weight * self.dissipation
            - 2 * self.scalar_weight * self.source_squared
        )
        if self.energy_derivative_at_equality != expected_derivative:
            raise ValueError("the B126 equality-case energy derivative drifted")
        if self.scalar_weight_derivative != expected_weight_derivative:
            raise ValueError("the scalar integrating-factor derivative drifted")
        if self.weighted_balance_residual != weighted_residual or weighted_residual != 0:
            raise ValueError("the scalar storage is not algebraically equivalent to B126")
        return self


class InvariantRadiusLedger(FrozenCertificateModel):
    metric_lower: Rational
    metric_upper: Rational
    dissipation_constant: Rational
    linear_dissipation: Rational
    linear_growth: Rational
    source_dual: Rational
    cubic_defect: Rational
    radius: Rational
    reduced_dissipation: Rational
    linear_margin: Rational
    source_margin: Rational
    boundary_derivative_upper: Rational
    gate_is_strict: Literal[True]

    @model_validator(mode="after")
    def reconstructs_corrected_radius_algebra(self: Self) -> Self:
        reduced, linear, source, boundary = _radius_terms(self)
        if (
            self.reduced_dissipation,
            self.linear_margin,
            self.source_margin,
            self.boundary_derivative_upper,
        ) != (reduced, linear, source, boundary):
            raise ValueError("the corrected kappa_D radius algebra drifted")
        if not (reduced > 0 and linear > 0 and source > 0 and boundary < 0):
            raise ValueError("the strict invariant-radius gate does not close")
        if boundary != -source / (2 * reduced):
            raise ValueError("the first-contact upper bound and source margin disagree")
        return self


class ScopeLedger(FrozenCertificateModel):
    exact_route_theorem: Literal[True]
    successor_packet_is_conditional: Literal[True]
    b56_continuation_proved: Literal[False]
    arbitrary_data_regularity_proved: Literal[False]
    blowup_proved: Literal[False]
    clay_problem_solved: Literal[False]
    graph_metric_classification_proved: Literal[False]
    finite_box_energy_helicity_counterexample_retained: Literal[True]


class CertificateFacts(FrozenCertificateModel):
    schema_version: Literal["b129-dynamic-storage-route-v1"]
    source_lock_count: Literal[5]
    source_lock_digest: Digest
    triad: TriadTransferLedger
    two_weight_no_go: TwoWeightNoGoLedger
    scalar_equivalence: ScalarEquivalenceLedger
    invariant_radius: InvariantRadiusLedger
    scope: ScopeLedger
    nonclaims: tuple[NonemptyText, ...]


class DynamicStorageRouteCertificate(CertificateFacts):
    mathematical_digest: Digest

    @model_validator(mode="after")
    def reconstructs_all_material_fields(self: Self) -> Self:
        expected = _expected_facts()
        if self.model_dump(exclude={"mathematical_digest"}) != expected.model_dump():
            raise ValueError("the B129 certificate facts do not reconstruct")
        digest = _mathematical_digest(expected)
        if self.mathematical_digest != digest:
            raise ValueError("the B129 mathematical digest does not reconstruct")
        if digest != EXPECTED_MATHEMATICAL_DIGEST:
            raise ValueError("the frozen B129 mathematical digest drifted")
        return self


def _g_add(left: Gaussian, right: Gaussian) -> Gaussian:
    return (left[0] + right[0], left[1] + right[1])


def _g_neg(value: Gaussian) -> Gaussian:
    return (-value[0], -value[1])


def _g_conjugate(value: Gaussian) -> Gaussian:
    return (value[0], -value[1])


def _g_multiply(left: Gaussian, right: Gaussian) -> Gaussian:
    return (
        left[0] * right[0] - left[1] * right[1],
        left[0] * right[1] + left[1] * right[0],
    )


def _g_scale(value: Gaussian, scalar: Rational) -> Gaussian:
    return (scalar * value[0], scalar * value[1])


def _v_add(left: ExactVector, right: ExactVector) -> ExactVector:
    return tuple(_g_add(left[index], right[index]) for index in range(3))  # type: ignore[return-value]


def _v_neg(value: ExactVector) -> ExactVector:
    return tuple(_g_neg(component) for component in value)  # type: ignore[return-value]


def _v_scale(value: ExactVector, scalar: Rational) -> ExactVector:
    return tuple(_g_scale(component, scalar) for component in value)  # type: ignore[return-value]


def _mode_add(left: Mode, right: Mode) -> Mode:
    return (
        left[0] + right[0],
        left[1] + right[1],
        left[2] + right[2],
    )


def _mode_neg(mode: Mode) -> Mode:
    return (-mode[0], -mode[1], -mode[2])


def _complex_dot_mode(mode: Mode, vector: ExactVector) -> Gaussian:
    total = ZERO_GAUSSIAN
    for index in range(3):
        total = _g_add(total, _g_scale(vector[index], Fraction(mode[index])))
    return total


def _leray(mode: Mode, vector: ExactVector) -> ExactVector:
    norm_squared = sum(component * component for component in mode)
    if norm_squared == 0:
        return vector
    longitudinal = _complex_dot_mode(mode, vector)
    correction = tuple(
        _g_scale(longitudinal, Fraction(component, norm_squared)) for component in mode
    )
    return tuple(  # type: ignore[return-value]
        _g_add(vector[index], _g_neg(correction[index])) for index in range(3)
    )


def _triad_field() -> ExactField:
    p: Mode = (1, 0, 3)
    q: Mode = (0, 1, -4)
    r: Mode = (-1, -1, 1)
    a: ExactVector = ((Fraction(0), Fraction(0)), (Fraction(1), Fraction(0)), ZERO_GAUSSIAN)
    ib: ExactVector = ((Fraction(0), Fraction(1)), ZERO_GAUSSIAN, ZERO_GAUSSIAN)
    c: ExactVector = ((Fraction(1), Fraction(0)), ZERO_GAUSSIAN, (Fraction(1), Fraction(0)))
    return {
        p: a,
        _mode_neg(p): a,
        q: ib,
        _mode_neg(q): _v_neg(ib),
        r: c,
        _mode_neg(r): c,
    }


def _nonlinearity(field: ExactField) -> ExactField:
    convective: ExactField = {}
    for left_mode, left_vector in field.items():
        for right_mode, right_vector in field.items():
            output_mode = _mode_add(left_mode, right_mode)
            contribution: list[Gaussian] = []
            for output_coordinate in range(3):
                component = ZERO_GAUSSIAN
                for derivative_coordinate in range(3):
                    derivative_factor: Gaussian = (
                        Fraction(0),
                        Fraction(right_mode[derivative_coordinate]),
                    )
                    factor = _g_multiply(left_vector[derivative_coordinate], derivative_factor)
                    component = _g_add(
                        component,
                        _g_multiply(factor, right_vector[output_coordinate]),
                    )
                contribution.append(component)
            exact_contribution: ExactVector = tuple(contribution)  # type: ignore[assignment]
            convective[output_mode] = _v_add(
                convective.get(output_mode, ZERO_VECTOR), exact_contribution
            )
    result: ExactField = {}
    for mode, vector in convective.items():
        coefficient = _v_neg(_leray(mode, vector))
        if coefficient != ZERO_VECTOR:
            result[mode] = coefficient
    return result


def _restrict(field: ExactField, retained: bool) -> ExactField:
    return {mode: vector for mode, vector in field.items() if (abs(mode[2]) <= 2) is retained}


def _field_inner(left: ExactField, right: ExactField) -> Rational:
    total = Fraction(0)
    for mode, left_vector in left.items():
        right_vector = right.get(mode, ZERO_VECTOR)
        for index in range(3):
            total += (
                left_vector[index][0] * right_vector[index][0]
                + left_vector[index][1] * right_vector[index][1]
            )
    return total


def _is_hermitian(field: ExactField) -> bool:
    return all(
        field.get(_mode_neg(mode)) == tuple(_g_conjugate(component) for component in vector)
        for mode, vector in field.items()
    )


def _is_divergence_free(field: ExactField) -> bool:
    return all(_complex_dot_mode(mode, vector) == ZERO_GAUSSIAN for mode, vector in field.items())


def _triad_transfer_ledger() -> TriadTransferOracle:
    field = _triad_field()
    nonlinear = _nonlinearity(field)
    retained_state = _restrict(field, retained=True)
    exterior_state = _restrict(field, retained=False)
    retained_transfer = _field_inner(retained_state, _restrict(nonlinear, retained=True))
    exterior_transfer = _field_inner(exterior_state, _restrict(nonlinear, retained=False))
    return TriadTransferOracle(
        support_count=len(field),
        retained_support_count=len(retained_state),
        exterior_support_count=len(exterior_state),
        hermitian=_is_hermitian(field),
        divergence_free=_is_divergence_free(field),
        retained_transfer=retained_transfer,
        exterior_transfer=exterior_transfer,
        total_energy_transfer=retained_transfer + exterior_transfer,
        weighted_cubic_prefactor=retained_transfer,
    )


def _weighted_transfer(
    low_weight: Rational, high_weight: Rational, amplitude: Rational
) -> Rational:
    triad = _triad_transfer_ledger()
    return amplitude**3 * (
        low_weight * triad.retained_transfer + high_weight * triad.exterior_transfer
    )


def _force_equal_weight_witness(
    low_weight: Rational,
    high_weight: Rational,
    quadratic_bound: Rational,
    linear_bound: Rational,
) -> tuple[Rational, Rational, Rational]:
    difference = low_weight - high_weight
    if difference == 0:
        raise ValueError("an unequal-weight witness requires a != b")
    if quadratic_bound < 0 or linear_bound < 0:
        raise ValueError("lower-order bounds must be nonnegative")
    magnitude = Fraction(1) + (quadratic_bound + linear_bound + 1) / (2 * abs(difference))
    amplitude = magnitude if difference > 0 else -magnitude
    cubic = _weighted_transfer(low_weight, high_weight, amplitude)
    lower_orders = quadratic_bound * amplitude**2 + linear_bound * abs(amplitude)
    return amplitude, cubic, lower_orders


def _radius_terms(
    ledger: InvariantRadiusLedger,
) -> tuple[Rational, Rational, Rational, Rational]:
    reduced = ledger.linear_dissipation - ledger.cubic_defect * ledger.radius
    linear = ledger.dissipation_constant * reduced / ledger.metric_upper - 2 * ledger.linear_growth
    source = reduced * linear * ledger.radius**2 - ledger.source_dual**2
    boundary = (
        -Fraction(1, 2)
        * reduced
        * ledger.dissipation_constant
        * ledger.radius**2
        / ledger.metric_upper
        + ledger.linear_growth * ledger.radius**2
        + ledger.source_dual**2 / (2 * reduced)
    )
    return reduced, linear, source, boundary


def _sha256(path: Path) -> Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _source_lock_digest(source_locks: tuple[tuple[NonemptyText, Digest], ...]) -> Digest:
    digest = hashlib.sha256()
    for relative_path, expected_digest in source_locks:
        digest.update(relative_path.encode())
        digest.update(b"\0")
        digest.update(expected_digest.encode())
        digest.update(b"\n")
    return digest.hexdigest()


def _verify_sources() -> None:
    for relative_path, expected_digest in SOURCE_LOCKS:
        if _sha256(REPOSITORY_ROOT / relative_path) != expected_digest:
            raise ValueError(f"source lock drifted: {relative_path}")


def _expected_facts() -> CertificateFacts:
    _verify_sources()
    triad = _triad_transfer_ledger()
    return CertificateFacts(
        schema_version=SCHEMA_VERSION,
        source_lock_count=5,
        source_lock_digest=_source_lock_digest(SOURCE_LOCKS),
        triad=TriadTransferLedger(
            support_count=6,
            retained_support_count=2,
            exterior_support_count=4,
            hermitian=True,
            divergence_free=True,
            retained_transfer=triad.retained_transfer,
            exterior_transfer=triad.exterior_transfer,
            total_energy_transfer=triad.total_energy_transfer,
            weighted_cubic_prefactor=triad.weighted_cubic_prefactor,
        ),
        two_weight_no_go=TwoWeightNoGoLedger(
            storage_class="S(t)=a(t)E2+b(t)(I-E2)",
            state_quantifier="every smooth divergence-free state",
            amplitude_quantifier="every real lambda",
            maximum_other_state_degree=2,
            prescribed_source_degree=1,
            exact_cubic_formula="2(a-b)lambda^3",
            unequal_weights_excluded=True,
            local_ball_excluded=False,
            nonquadratic_storage_excluded=False,
        ),
        scalar_equivalence=ScalarEquivalenceLedger(
            energy=Fraction(5),
            dissipation=Fraction(7),
            center_gradient_fourth=Fraction(2),
            source_squared=Fraction(11),
            coefficient=Fraction(3),
            scalar_weight=Fraction(13),
            scalar_weight_derivative=Fraction(-78),
            energy_derivative_at_equality=Fraction(45),
            weighted_balance_residual=Fraction(0),
            controlled_space="Linf_tL2_x intersect L2_tH1_x",
            stronger_than_b126=False,
        ),
        invariant_radius=InvariantRadiusLedger(
            metric_lower=Fraction(1),
            metric_upper=Fraction(2),
            dissipation_constant=Fraction(2),
            linear_dissipation=Fraction(4),
            linear_growth=Fraction(1),
            source_dual=Fraction(1, 2),
            cubic_defect=Fraction(1),
            radius=Fraction(1),
            reduced_dissipation=Fraction(3),
            linear_margin=Fraction(1),
            source_margin=Fraction(11, 4),
            boundary_derivative_upper=Fraction(-11, 24),
            gate_is_strict=True,
        ),
        scope=ScopeLedger(
            exact_route_theorem=True,
            successor_packet_is_conditional=True,
            b56_continuation_proved=False,
            arbitrary_data_regularity_proved=False,
            blowup_proved=False,
            clay_problem_solved=False,
            graph_metric_classification_proved=False,
            finite_box_energy_helicity_counterexample_retained=True,
        ),
        nonclaims=NONCLAIMS,
    )


def _mathematical_digest(facts: CertificateFacts) -> Digest:
    return hashlib.sha256(facts.model_dump_json().encode()).hexdigest()


@cache
def build_certificate() -> DynamicStorageRouteCertificate:
    facts = _expected_facts()
    return DynamicStorageRouteCertificate(
        schema_version=facts.schema_version,
        source_lock_count=facts.source_lock_count,
        source_lock_digest=facts.source_lock_digest,
        triad=facts.triad,
        two_weight_no_go=facts.two_weight_no_go,
        scalar_equivalence=facts.scalar_equivalence,
        invariant_radius=facts.invariant_radius,
        scope=facts.scope,
        nonclaims=facts.nonclaims,
        mathematical_digest=_mathematical_digest(facts),
    )


def _mutation_payload(certificate: DynamicStorageRouteCertificate) -> Payload:
    payload = certificate.model_dump()
    payload["triad"] = certificate.triad
    payload["two_weight_no_go"] = certificate.two_weight_no_go
    payload["scalar_equivalence"] = certificate.scalar_equivalence
    payload["invariant_radius"] = certificate.invariant_radius
    payload["scope"] = certificate.scope
    return payload


def test_exact_six_mode_divergence_free_hermitian_transfer_reconstructs() -> None:
    ledger = build_certificate().triad
    assert ledger.support_count == 6
    assert ledger.retained_support_count == 2
    assert ledger.exterior_support_count == 4
    assert ledger.hermitian and ledger.divergence_free
    assert ledger.retained_transfer == 2
    assert ledger.exterior_transfer == -2
    assert ledger.total_energy_transfer == 0


@pytest.mark.parametrize(
    ("low_weight", "high_weight", "amplitude"),
    (
        (Fraction(3), Fraction(1), Fraction(5)),
        (Fraction(1), Fraction(3), Fraction(-5)),
        (Fraction(7, 3), Fraction(2, 3), Fraction(-4, 5)),
    ),
)
def test_weighted_transfer_is_exactly_two_a_minus_b_lambda_cubed(
    low_weight: Rational,
    high_weight: Rational,
    amplitude: Rational,
) -> None:
    assert _weighted_transfer(low_weight, high_weight, amplitude) == (
        2 * (low_weight - high_weight) * amplitude**3
    )


@pytest.mark.parametrize(
    ("low_weight", "high_weight", "quadratic_bound", "linear_bound"),
    (
        (Fraction(2), Fraction(1), Fraction(0), Fraction(0)),
        (Fraction(1), Fraction(2), Fraction(11), Fraction(5)),
        (Fraction(7, 3), Fraction(2, 5), Fraction(100), Fraction(99)),
    ),
)
def test_all_state_all_amplitude_quadratic_bound_forces_equal_weights(
    low_weight: Rational,
    high_weight: Rational,
    quadratic_bound: Rational,
    linear_bound: Rational,
) -> None:
    amplitude, cubic, lower_orders = _force_equal_weight_witness(
        low_weight,
        high_weight,
        quadratic_bound,
        linear_bound,
    )
    assert cubic > lower_orders
    assert (low_weight - high_weight) * amplitude > 0
    assert build_certificate().two_weight_no_go.exact_cubic_formula == "2(a-b)lambda^3"


def test_scalar_dynamic_storage_is_exactly_the_b126_integrating_factor() -> None:
    ledger = build_certificate().scalar_equivalence
    left = (
        ledger.scalar_weight_derivative * ledger.energy
        + ledger.scalar_weight * ledger.energy_derivative_at_equality
        + ledger.scalar_weight * ledger.dissipation
    )
    right = 2 * ledger.scalar_weight * ledger.source_squared
    assert left == right
    assert ledger.weighted_balance_residual == 0
    assert not ledger.stronger_than_b126


def test_corrected_kappa_d_invariant_radius_gate_reconstructs() -> None:
    ledger = build_certificate().invariant_radius
    reduced, linear, source, boundary = _radius_terms(ledger)
    assert reduced == 3
    assert linear == 1
    assert source == Fraction(11, 4)
    assert boundary == Fraction(-11, 24)
    assert boundary == -source / (2 * reduced)


@pytest.mark.parametrize(
    ("field_name", "forged_value"),
    (
        ("reduced_dissipation", Fraction(0)),
        ("linear_margin", Fraction(0)),
        ("source_margin", Fraction(0)),
        ("boundary_derivative_upper", Fraction(0)),
    ),
)
def test_radius_ledger_rejects_each_derived_algebra_mutation(
    field_name: FieldName,
    forged_value: object,
) -> None:
    ledger = build_certificate().invariant_radius
    payload = ledger.model_dump()
    payload[field_name] = forged_value
    with pytest.raises(ValidationError):
        InvariantRadiusLedger.model_validate(payload)


def test_certificate_rejects_material_nested_and_top_level_mutations() -> None:
    certificate = build_certificate()
    for field_name, forged_model in (
        ("triad", certificate.triad.model_copy(update={"retained_transfer": Fraction(3)})),
        (
            "two_weight_no_go",
            certificate.two_weight_no_go.model_copy(update={"local_ball_excluded": True}),
        ),
        (
            "scalar_equivalence",
            certificate.scalar_equivalence.model_copy(
                update={"energy_derivative_at_equality": Fraction(44)}
            ),
        ),
        (
            "scope",
            certificate.scope.model_copy(update={"b56_continuation_proved": True}),
        ),
    ):
        payload = _mutation_payload(certificate)
        payload[field_name] = forged_model
        with pytest.raises(ValidationError):
            DynamicStorageRouteCertificate.model_validate(payload)

    for field_name, forged_value in (
        ("schema_version", "b129-forged"),
        ("source_lock_count", 4),
        ("source_lock_digest", "0" * 64),
        ("nonclaims", NONCLAIMS[:-1]),
        ("mathematical_digest", "0" * 64),
    ):
        payload = _mutation_payload(certificate)
        payload[field_name] = forged_value
        with pytest.raises(ValidationError):
            DynamicStorageRouteCertificate.model_validate(payload)


def test_strict_frozen_roundtrip_schema_and_source_locks() -> None:
    certificate = build_certificate()
    _verify_sources()
    assert certificate.source_lock_count == len(SOURCE_LOCKS)
    assert certificate.source_lock_digest == _source_lock_digest(SOURCE_LOCKS)
    assert certificate.mathematical_digest == EXPECTED_MATHEMATICAL_DIGEST
    assert (
        DynamicStorageRouteCertificate.model_validate_json(certificate.model_dump_json())
        == certificate
    )
    assert DynamicStorageRouteCertificate.model_json_schema()["additionalProperties"] is False
    with pytest.raises(ValidationError):
        DynamicStorageRouteCertificate.model_validate(certificate.model_dump() | {"extra": True})
    payload = _mutation_payload(certificate)
    payload["source_lock_count"] = "5"
    with pytest.raises(ValidationError):
        DynamicStorageRouteCertificate.model_validate(payload)
    with pytest.raises(ValidationError):
        certificate.source_lock_count = 6  # type: ignore[misc,assignment]


def test_frozen_truth_boundary_and_review_go_are_present() -> None:
    certificate = build_certificate()
    route = ROUTE_PATH.read_text()
    review = REVIEW_PATH.read_text()
    required_route_phrases = (
        "This is a route result, not a proof that the gate closes.",
        "T_S(lambda w)=lambda^3 T_S(w)",
        "T_S(lambda w)=2(a-b)lambda^3",
        "Then the ball",
        ">=kappa_D V/M=kappa_D R^2/M",
        "This comparison is not a classification",
        "No B56 continuation has",
        "arbitrary-data three-dimensional regularity",
        "Clay Millennium problem",
    )
    assert all(phrase in route for phrase in required_route_phrases)
    assert "## Verdict: GO" in review
    assert "No B56" in review
    assert "No duplicated sentence or paragraph remains" in review
    assert certificate.nonclaims == NONCLAIMS
    assert not certificate.scope.b56_continuation_proved
    assert not certificate.scope.arbitrary_data_regularity_proved
    assert not certificate.scope.blowup_proved
    assert not certificate.scope.clay_problem_solved
