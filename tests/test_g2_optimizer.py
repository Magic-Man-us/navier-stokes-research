from __future__ import annotations

from hashlib import sha256
from itertools import product
from math import pi
from typing import Literal

import numpy as np
import pytest
from pydantic import ValidationError
from pydantic_core import PydanticSerializationError

from ns_persistence import g2_optimizer as optimizer
from ns_persistence.experiments import g2_adjoint_manifold as sealed_gate8b
from ns_persistence.g2_optimizer import (
    enstrophy,
    evaluate_fixed_enstrophy_geometry,
    h1_apply,
    h1_riesz_inverse,
    retract_to_enstrophy,
    retraction_derivative,
    terminal_enstrophy_covector,
    transfer_resolution,
)
from ns_persistence.g2_optimizer_models import (
    G2FixedEnstrophyGeometryRequest,
    G2FixedEnstrophyGeometryResult,
    G2ProductionH1Metric,
    G2ResolutionTransferRequest,
    G2ResolutionTransferResult,
    G2RetractionRequest,
    G2RetractionResult,
)
from ns_persistence.models import FixedStepIntegrationConfig, SpectralRunConfig
from ns_persistence.spectral import SpectralOperators
from ns_persistence.time_integration import FixedStepIntegratingFactorRK4
from ns_persistence.types import (
    FourierVelocityField,
    G2OptimizerDiagnosticLengthScale,
    G2OptimizerFourierField,
    G2OptimizerRawScalar,
    G2OptimizerTargetEnstrophy,
    ImmutableFourierField,
    NonblankText,
    RandomSeed,
    VelocityShape,
    freeze_optimizer_fourier_field,
)

TARGET_ENSTROPHY = 100.0
STRUCTURE_TOLERANCE = 1.0e-12
TRANSFER_ENSTROPHY_TOLERANCE = 1.0e-14
type _TransferRequestMutation = Literal[
    "duplicate_identity",
    "non_doubling_grid",
    "wrong_shape",
    "wrong_dtype",
    "nonfinite",
    "nonpositive_target",
    "extra_field",
]
type _Gate8BFields = tuple[
    SpectralRunConfig,
    FourierVelocityField,
    FourierVelocityField,
]
type _GeometryOutputs = tuple[
    FourierVelocityField,
    FourierVelocityField,
    FourierVelocityField,
    FourierVelocityField,
    FourierVelocityField,
]


def _snapshot(field: FourierVelocityField) -> G2OptimizerFourierField:
    return freeze_optimizer_fourier_field(field)


def _velocity_shape(field: FourierVelocityField) -> VelocityShape:
    component_count, first, second, third = field.shape
    return component_count, first, second, third


def _array(
    field: FourierVelocityField | G2OptimizerFourierField,
) -> FourierVelocityField:
    if isinstance(field, ImmutableFourierField):
        return field.as_array()
    return field


@pytest.fixture(scope="module")
def gate8b_fields() -> _Gate8BFields:
    config = sealed_gate8b.frozen_g2_adjoint_config().integrations[-1]
    operators = SpectralOperators(config)
    construction = sealed_gate8b.build_connected_rank_three_probe(
        sealed_gate8b.frozen_g2_adjoint_config()
    )
    base = construction.probe
    l2_covector = operators.project(np.roll(base, shift=1, axis=0))
    return config, base, l2_covector


def _target_config(source: SpectralRunConfig) -> SpectralRunConfig:
    return SpectralRunConfig(
        grid_size=2 * source.grid_size,
        viscosity=source.viscosity,
        side_length=source.side_length,
        seed=source.seed,
        active_bandwidth=source.active_bandwidth,
        absolute_tolerance=source.absolute_tolerance,
        relative_tolerance=source.relative_tolerance,
    )


def _transfer_request(
    config: SpectralRunConfig,
    field: FourierVelocityField,
) -> G2ResolutionTransferRequest:
    return G2ResolutionTransferRequest(
        request_kind="resolution_transfer",
        source_field_id="connected_rank_three_n32",
        target_field_id="connected_rank_three_n64",
        source_config=config,
        target_config=_target_config(config),
        source_field=_snapshot(field),
        target_enstrophy=TARGET_ENSTROPHY,
        structure_tolerance=STRUCTURE_TOLERANCE,
        enstrophy_relative_tolerance=TRANSFER_ENSTROPHY_TOLERANCE,
    )


def _signed_zero_shear(config: SpectralRunConfig) -> FourierVelocityField:
    operators = SpectralOperators(config)
    source = np.zeros(operators.velocity_shape, dtype="<c16", order="C")
    source[0, 0, 1, 0] = complex(-0.0, 1.0)
    source[0, 0, -1, 0] = complex(-0.0, -1.0)
    scale = np.sqrt(TARGET_ENSTROPHY / enstrophy(operators, source))
    source *= scale
    source[0, 0, 1, 0] = complex(-0.0, source[0, 0, 1, 0].imag)
    source[0, 0, -1, 0] = complex(-0.0, source[0, 0, -1, 0].imag)
    return source


def _asymmetric_mixed_sign_source(config: SpectralRunConfig) -> FourierVelocityField:
    operators = SpectralOperators(config)
    source = np.zeros(operators.velocity_shape, dtype="<c16", order="C")
    mode = (2, -3, 1)
    coefficient = np.asarray(
        (complex(1.0, 2.0), complex(-2.0, 1.0), complex(-8.0, -1.0)),
        dtype="<c16",
    )
    assert sum(component * value for component, value in zip(mode, coefficient, strict=True)) == 0j
    source[:, mode[0], mode[1] % config.grid_size, mode[2]] = coefficient
    source[:, -mode[0], (-mode[1]) % config.grid_size, -mode[2]] = np.conjugate(coefficient)
    source *= np.sqrt(TARGET_ENSTROPHY / enstrophy(operators, source))
    return source


def _dense_projected_field(
    config: SpectralRunConfig,
    seed: RandomSeed,
) -> FourierVelocityField:
    operators = SpectralOperators(config)
    physical = np.random.default_rng(seed).standard_normal(operators.velocity_shape)
    projected = operators.project(operators.forward(physical))
    projected[projected == 0.0] = complex(0.0, 0.0)
    projected *= np.sqrt(TARGET_ENSTROPHY / enstrophy(operators, projected))
    projected[projected == 0.0] = complex(0.0, 0.0)
    return np.asarray(projected, dtype="<c16", order="C")


def _assert_same_field_bytes(
    observed: FourierVelocityField | G2OptimizerFourierField,
    expected: FourierVelocityField,
) -> None:
    observed_array = _array(observed)
    assert observed_array.shape == expected.shape
    assert observed_array.dtype.str == expected.dtype.str == "<c16"
    assert observed_array.flags.c_contiguous
    assert expected.flags.c_contiguous
    assert observed_array.tobytes(order="C") == expected.tobytes(order="C")


def _assign_snapshot_metadata(
    field: G2OptimizerFourierField,
    name: NonblankText,
    value: object,
) -> None:
    setattr(field, name, value)


def _assert_immutable_snapshot(field: G2OptimizerFourierField) -> None:
    original_shape = field.shape
    original_bytes = field.to_bytes()
    original_digest = sha256(original_bytes).hexdigest()
    for name, value in (
        ("shape", (len(original_bytes),)),
        ("dtype", np.dtype("u1")),
        ("strides", (0, 0, 0, 0)),
    ):
        with pytest.raises(TypeError, match="metadata cannot change"):
            _assign_snapshot_metadata(field, name, value)
    with pytest.raises(TypeError, match="doesn't apply"):
        np.ndarray.setflags(field, write=True)  # type: ignore[arg-type]
    with pytest.raises(TypeError, match="doesn't apply"):
        np.ndarray.resize(field, (len(original_bytes) // 16,))  # type: ignore[call-overload]
    with pytest.raises(TypeError, match="doesn't apply"):
        np.ndarray.shape.__set__(field, (len(original_bytes) // 16,))  # type: ignore[attr-defined]
    with pytest.raises(TypeError, match="doesn't apply"):
        np.ndarray.dtype.__set__(field, np.dtype("u1"))  # type: ignore[attr-defined]
    with pytest.raises(TypeError, match="doesn't apply"):
        np.ndarray.strides.__set__(field, (0, 0, 0, 0))  # type: ignore[attr-defined]
    first = field.as_array()
    second = field.as_array()
    assert first is not second
    assert not first.flags.writeable
    assert not second.flags.writeable
    with pytest.raises(ValueError, match="cannot set WRITEABLE flag"):
        first.setflags(write=True)
    first.shape = (len(original_bytes) // 16,)
    assert field.shape == original_shape
    assert second.shape == original_shape
    assert field.byte_length == len(original_bytes)
    assert sha256(field.to_bytes()).hexdigest() == original_digest


@pytest.mark.parametrize("length_scale", (0.0, 1.0 / (2.0 * pi)))
def test_generic_geometry_matches_sealed_gate8b_oracle(
    gate8b_fields: _Gate8BFields,
    length_scale: G2OptimizerDiagnosticLengthScale,
) -> None:
    config, base, l2_covector = gate8b_fields
    operators = SpectralOperators(config)
    request = G2FixedEnstrophyGeometryRequest(
        request_kind="fixed_enstrophy_geometry",
        base_field_id="connected_rank_three_probe",
        covector_field_id="rolled_connected_rank_three_probe",
        base_field=_snapshot(base),
        l2_covector=_snapshot(l2_covector),
        target_enstrophy=TARGET_ENSTROPHY,
        length_scale=length_scale,
        structure_tolerance=STRUCTURE_TOLERANCE,
    )

    result = evaluate_fixed_enstrophy_geometry(operators, request)
    sealed = sealed_gate8b.h1_projected_gradient(
        operators,
        sealed_gate8b.frozen_g2_adjoint_config().integrations[-1].run_id,
        base,
        l2_covector,
        length_scale,
    )

    _assert_same_field_bytes(
        result.terminal_covector,
        sealed_gate8b.terminal_enstrophy_covector(operators, base),
    )
    _assert_same_field_bytes(result.riesz_covector, sealed.riesz_gradient)
    _assert_same_field_bytes(result.riesz_normal, sealed.riesz_normal)
    _assert_same_field_bytes(result.projected_tangent, sealed.projected_gradient)
    _assert_same_field_bytes(result.retraction_tangent, sealed.retraction_derivative)
    assert result.base_enstrophy == pytest.approx(TARGET_ENSTROPHY, rel=2.0e-15)
    assert result.target_relative_error <= STRUCTURE_TOLERANCE


@pytest.mark.parametrize(("base_seed", "covector_seed"), ((17, 19), (31, 37), (43, 47)))
@pytest.mark.parametrize("length_scale", (0.0, 1.0 / (2.0 * pi)))
def test_dense_projected_geometry_uses_one_reconstructable_operation_order(
    gate8b_fields: _Gate8BFields,
    base_seed: RandomSeed,
    covector_seed: RandomSeed,
    length_scale: G2OptimizerDiagnosticLengthScale,
) -> None:
    config, _, _ = gate8b_fields
    operators = SpectralOperators(config)
    base = _dense_projected_field(config, base_seed)
    covector = _dense_projected_field(config, covector_seed)
    request = G2FixedEnstrophyGeometryRequest(
        request_kind="fixed_enstrophy_geometry",
        base_field_id=f"dense_base_{base_seed}",
        covector_field_id=f"dense_covector_{covector_seed}",
        base_field=_snapshot(base),
        l2_covector=_snapshot(covector),
        target_enstrophy=TARGET_ENSTROPHY,
        length_scale=length_scale,
        structure_tolerance=STRUCTURE_TOLERANCE,
    )

    result = evaluate_fixed_enstrophy_geometry(operators, request)

    assert result.target_relative_error <= STRUCTURE_TOLERANCE
    assert result.terminal_covector.shape == operators.velocity_shape
    assert result.retraction_tangent.shape == operators.velocity_shape


@pytest.mark.parametrize("target_enstrophy", (50.0, 100.0, 1000.0))
def test_retraction_uses_generic_target_and_recomputes_constraint(
    gate8b_fields: _Gate8BFields,
    target_enstrophy: G2OptimizerTargetEnstrophy,
) -> None:
    config, base, displacement = gate8b_fields
    operators = SpectralOperators(config)
    request = G2RetractionRequest(
        request_kind="fixed_enstrophy_retraction",
        base_field_id="connected_rank_three_probe",
        displacement_field_id="rolled_connected_rank_three_probe",
        base_field=_snapshot(base),
        displacement=_snapshot(1.0e-4 * displacement),
        target_enstrophy=target_enstrophy,
        structure_tolerance=STRUCTURE_TOLERANCE,
    )

    result = retract_to_enstrophy(operators, request)
    direct_curl = operators.curl_hat(result.field.as_array())
    direct_enstrophy = 0.5 * operators.energy_inner_product(direct_curl, direct_curl)

    assert result.measured_enstrophy == pytest.approx(target_enstrophy, rel=1.0e-12)
    assert direct_enstrophy == result.measured_enstrophy
    assert result.relative_error <= 1.0e-12
    assert result.target_enstrophy == target_enstrophy
    if target_enstrophy == TARGET_ENSTROPHY:
        sealed = sealed_gate8b.retract_to_enstrophy(
            operators,
            base,
            1.0e-4 * displacement,
        )
        _assert_same_field_bytes(result.field, sealed)


def test_retraction_projects_before_measurement_and_rescaling(
    gate8b_fields: _Gate8BFields,
) -> None:
    config, base, _ = gate8b_fields
    operators = SpectralOperators(config)
    longitudinal = np.zeros_like(base)
    longitudinal[0, 1, 0, 0] = complex(0.25, 0.0)
    longitudinal[0, -1, 0, 0] = complex(0.25, 0.0)
    request = G2RetractionRequest(
        request_kind="fixed_enstrophy_retraction",
        base_field_id="connected_rank_three_probe",
        displacement_field_id="longitudinal_projection_mutant",
        base_field=_snapshot(base),
        displacement=_snapshot(longitudinal),
        target_enstrophy=TARGET_ENSTROPHY,
        structure_tolerance=STRUCTURE_TOLERANCE,
    )

    result = retract_to_enstrophy(operators, request)
    unprojected = base + longitudinal
    unprojected *= np.sqrt(TARGET_ENSTROPHY / enstrophy(operators, unprojected))

    assert not np.array_equal(result.field.as_array(), unprojected)
    divergence_numerator, _ = operators.registered_divergence_norms(result.field.as_array())
    assert divergence_numerator <= STRUCTURE_TOLERANCE


def test_retraction_derivative_centered_and_h1_identities(
    gate8b_fields: _Gate8BFields,
) -> None:
    config, base, l2_covector = gate8b_fields
    operators = SpectralOperators(config)
    length_scale = 1.0 / (2.0 * pi)
    tangent = retraction_derivative(
        operators,
        base,
        l2_covector,
        TARGET_ENSTROPHY,
        STRUCTURE_TOLERANCE,
    )
    epsilon = 1.0e-5
    plus = retract_to_enstrophy(
        operators,
        G2RetractionRequest(
            request_kind="fixed_enstrophy_retraction",
            base_field_id="connected_rank_three_probe",
            displacement_field_id="positive_centered_direction",
            base_field=_snapshot(base),
            displacement=_snapshot(epsilon * l2_covector),
            target_enstrophy=TARGET_ENSTROPHY,
            structure_tolerance=STRUCTURE_TOLERANCE,
        ),
    ).field
    minus = retract_to_enstrophy(
        operators,
        G2RetractionRequest(
            request_kind="fixed_enstrophy_retraction",
            base_field_id="connected_rank_three_probe",
            displacement_field_id="negative_centered_direction",
            base_field=_snapshot(base),
            displacement=_snapshot(-epsilon * l2_covector),
            target_enstrophy=TARGET_ENSTROPHY,
            structure_tolerance=STRUCTURE_TOLERANCE,
        ),
    ).field
    centered = (plus.as_array() - minus.as_array()) / (2.0 * epsilon)
    relative_error = np.linalg.norm(centered - tangent) / np.linalg.norm(tangent)
    normal = terminal_enstrophy_covector(operators, base)
    riesz = h1_riesz_inverse(operators, l2_covector, length_scale)

    assert relative_error <= 1.0e-8
    assert operators.energy_inner_product(normal, tangent) == pytest.approx(0.0, abs=2.0e-12)
    np.testing.assert_allclose(
        h1_apply(operators, riesz, length_scale),
        operators.project(l2_covector),
        rtol=2.0e-15,
        atol=2.0e-15,
    )


def test_retraction_derivative_rejects_off_manifold_base(
    gate8b_fields: _Gate8BFields,
) -> None:
    config, base, direction = gate8b_fields

    with pytest.raises(ValueError, match="not on the requested manifold"):
        retraction_derivative(
            SpectralOperators(config),
            2.0 * base,
            direction,
            TARGET_ENSTROPHY,
            STRUCTURE_TOLERANCE,
        )


@pytest.mark.parametrize(
    "changed_tolerance",
    (
        1.0,
        float(np.nextafter(STRUCTURE_TOLERANCE, 0.0)),
        float(np.nextafter(STRUCTURE_TOLERANCE, np.inf)),
    ),
)
def test_retraction_derivative_rejects_every_changed_runtime_tolerance(
    gate8b_fields: _Gate8BFields,
    changed_tolerance: G2OptimizerRawScalar,
) -> None:
    config, base, direction = gate8b_fields

    with pytest.raises(ValueError, match="tolerance must equal"):
        retraction_derivative(
            SpectralOperators(config),
            base,
            direction,
            TARGET_ENSTROPHY,
            changed_tolerance,
        )


def test_retraction_derivative_includes_near_manifold_radial_scale(
    gate8b_fields: _Gate8BFields,
) -> None:
    config, base, direction = gate8b_fields
    operators = SpectralOperators(config)
    near_base = np.sqrt(1.0 + 5.0e-13) * base
    observed = retraction_derivative(
        operators,
        near_base,
        direction,
        TARGET_ENSTROPHY,
        STRUCTURE_TOLERANCE,
    )
    projected_base = operators.project(near_base)
    projected_direction = operators.project(direction)
    normal = terminal_enstrophy_covector(operators, projected_base)
    base_enstrophy = enstrophy(operators, projected_base)
    coefficient = operators.energy_inner_product(normal, projected_direction) / (
        2.0 * base_enstrophy
    )
    expected = np.array(
        np.sqrt(TARGET_ENSTROPHY / base_enstrophy)
        * operators.project(projected_direction - coefficient * projected_base),
        dtype="<c16",
        order="C",
        copy=True,
    )
    expected[expected == 0.0] = complex(0.0, 0.0)
    _assert_same_field_bytes(observed, expected)

    epsilon = 1.0e-5
    endpoints: list[FourierVelocityField] = []
    for sign, displacement_id in (
        (1.0, "near_manifold_plus"),
        (-1.0, "near_manifold_minus"),
    ):
        endpoint = retract_to_enstrophy(
            operators,
            G2RetractionRequest(
                request_kind="fixed_enstrophy_retraction",
                base_field_id="near_manifold_base",
                displacement_field_id=displacement_id,
                base_field=_snapshot(near_base),
                displacement=_snapshot(sign * epsilon * direction),
                target_enstrophy=TARGET_ENSTROPHY,
                structure_tolerance=STRUCTURE_TOLERANCE,
            ),
        )
        endpoints.append(endpoint.field.as_array())
    centered = (endpoints[0] - endpoints[1]) / (2.0 * epsilon)
    relative_error = np.linalg.norm(centered - observed) / np.linalg.norm(observed)

    assert relative_error <= 1.0e-8


@pytest.mark.parametrize("field_role", ("base", "covector"))
def test_geometry_rejects_one_sided_nonhermitian_inputs(
    gate8b_fields: _Gate8BFields,
    field_role: Literal["base", "covector"],
) -> None:
    config, base, covector = gate8b_fields
    one_sided = _asymmetric_mixed_sign_source(config)
    one_sided[:, -2, 3, -1] = complex(0.0, 0.0)
    request = G2FixedEnstrophyGeometryRequest(
        request_kind="fixed_enstrophy_geometry",
        base_field_id="structural_base",
        covector_field_id="structural_covector",
        base_field=_snapshot(one_sided if field_role == "base" else base),
        l2_covector=_snapshot(one_sided if field_role == "covector" else covector),
        target_enstrophy=TARGET_ENSTROPHY,
        length_scale=0.0,
        structure_tolerance=STRUCTURE_TOLERANCE,
    )

    with pytest.raises(ValueError, match="Hermitian"):
        evaluate_fixed_enstrophy_geometry(SpectralOperators(config), request)


@pytest.mark.parametrize("output_index", (0, 1, 2, 3, 4))
def test_geometry_structurally_validates_every_returned_field(
    gate8b_fields: _Gate8BFields,
    monkeypatch: pytest.MonkeyPatch,
    output_index: Literal[0, 1, 2, 3, 4],
) -> None:
    config, base, covector = gate8b_fields
    request = G2FixedEnstrophyGeometryRequest(
        request_kind="fixed_enstrophy_geometry",
        base_field_id="structural_base",
        covector_field_id="structural_covector",
        base_field=_snapshot(base),
        l2_covector=_snapshot(covector),
        target_enstrophy=TARGET_ENSTROPHY,
        length_scale=0.0,
        structure_tolerance=STRUCTURE_TOLERANCE,
    )
    original = optimizer._projected_h1_tangent

    def one_sided_output(
        operators: SpectralOperators,
        projected_base: FourierVelocityField,
        projected_covector: FourierVelocityField,
        geometry_request: G2FixedEnstrophyGeometryRequest,
    ) -> _GeometryOutputs:
        fields = list(
            original(
                operators,
                projected_base,
                projected_covector,
                geometry_request,
            )
        )
        mutated = fields[output_index].copy()
        mutated[0, 0, 1, 0] += complex(0.0, 0.25)
        fields[output_index] = mutated
        return (fields[0], fields[1], fields[2], fields[3], fields[4])

    monkeypatch.setattr(optimizer, "_projected_h1_tangent", one_sided_output)

    with pytest.raises(ValueError, match="Hermitian"):
        evaluate_fixed_enstrophy_geometry(SpectralOperators(config), request)


def test_resolution_transfer_copies_common_coefficients_byte_for_byte(
    gate8b_fields: _Gate8BFields,
) -> None:
    config, source, _ = gate8b_fields

    result = transfer_resolution(_transfer_request(config, source))

    assert result.source_grid_size == config.grid_size
    assert result.target_grid_size == 2 * config.grid_size
    assert result.common_source_sha256 == sha256(source.tobytes(order="C")).hexdigest()
    assert result.common_target_sha256 == result.common_source_sha256
    assert result.new_modes_positive_zero
    assert result.source_nyquist_positive_zero
    assert result.target_structure_passed
    assert result.target_relative_error <= STRUCTURE_TOLERANCE
    assert result.enstrophy_relative_error <= TRANSFER_ENSTROPHY_TOLERANCE


def test_resolution_transfer_integer_map_has_independent_asymmetric_oracle(
    gate8b_fields: _Gate8BFields,
) -> None:
    config, _, _ = gate8b_fields
    source = _asymmetric_mixed_sign_source(config)
    result = transfer_resolution(_transfer_request(config, source))
    target = result.target_field.as_array()
    source_size = config.grid_size
    target_size = 2 * source_size

    for source_index in product(range(source_size), repeat=3):
        signed_mode = tuple(
            index if index < source_size // 2 else index - source_size for index in source_index
        )
        target_index = tuple(component % target_size for component in signed_mode)
        assert target[:, target_index[0], target_index[1], target_index[2]].tobytes(
            order="C"
        ) == source[:, source_index[0], source_index[1], source_index[2]].tobytes(order="C")

    source_index = (2, source_size - 3, 1)
    correct_target = (2, target_size - 3, 1)
    identical_index_mutant = source_index
    negated_mode_mutant = (target_size - 2, 3, target_size - 1)
    assert np.any(target[(slice(None), *correct_target)] != 0.0)
    assert np.all(target[(slice(None), *identical_index_mutant)] == 0.0)
    assert target[(slice(None), *correct_target)].tobytes(order="C") != target[
        (slice(None), *negated_mode_mutant)
    ].tobytes(order="C")


def test_resolution_transfer_never_projects_the_copied_field(
    gate8b_fields: _Gate8BFields,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    config, source, _ = gate8b_fields
    request = _transfer_request(config, source)

    def forbidden_project(
        operators: SpectralOperators,
        field: FourierVelocityField,
    ) -> FourierVelocityField:
        del operators, field
        raise AssertionError("resolution transfer invoked the Fourier projector")

    monkeypatch.setattr(SpectralOperators, "project", forbidden_project)

    result = transfer_resolution(request)

    assert result.common_source_sha256 == result.common_target_sha256


def test_resolution_transfer_rejects_projection_or_rescaling_mutants(
    gate8b_fields: _Gate8BFields,
) -> None:
    config, _, _ = gate8b_fields
    source = _signed_zero_shear(config)
    request = _transfer_request(config, source)
    result = transfer_resolution(request)
    target_operators = SpectralOperators(request.target_config)
    target = result.target_field.as_array()
    projected_mutant = target_operators.project(target)
    rescaled_mutant = target * np.nextafter(1.0, 2.0)

    assert projected_mutant.tobytes(order="C") != result.target_field.to_bytes()
    assert sha256(rescaled_mutant.tobytes(order="C")).hexdigest() != result.target_field_sha256
    for mutant in (projected_mutant, rescaled_mutant):
        with pytest.raises(ValidationError, match="changed a raw Fourier coefficient"):
            G2ResolutionTransferResult(
                result_kind="resolution_transfer",
                request=result.request,
                target_field=_snapshot(mutant),
            )


def test_resolution_transfer_preserves_active_component_signed_zero_bytes(
    gate8b_fields: _Gate8BFields,
) -> None:
    config, _, _ = gate8b_fields
    source = _signed_zero_shear(config)

    result = transfer_resolution(_transfer_request(config, source))

    assert np.signbit(source[0, 0, 1, 0].real)
    assert np.signbit(result.target_field.as_array()[0, 0, 1, 0].real)
    assert result.common_source_sha256 == result.common_target_sha256


def test_transient_models_copy_and_freeze_fields_and_are_not_durable_json(
    gate8b_fields: _Gate8BFields,
) -> None:
    config, source, covector = gate8b_fields
    caller_owned_source = source.copy()
    transfer_request = _transfer_request(config, caller_owned_source)
    source_digest = sha256(transfer_request.source_field.to_bytes()).hexdigest()
    caller_owned_source[0, 0, 0, 0] = complex(-0.0, 0.0)
    geometry_request = G2FixedEnstrophyGeometryRequest(
        request_kind="fixed_enstrophy_geometry",
        base_field_id="immutable_base",
        covector_field_id="immutable_covector",
        base_field=_snapshot(source),
        l2_covector=_snapshot(covector),
        target_enstrophy=TARGET_ENSTROPHY,
        length_scale=0.0,
        structure_tolerance=STRUCTURE_TOLERANCE,
    )
    geometry_result = evaluate_fixed_enstrophy_geometry(
        SpectralOperators(config),
        geometry_request,
    )
    retraction_request = G2RetractionRequest(
        request_kind="fixed_enstrophy_retraction",
        base_field_id="immutable_base",
        displacement_field_id="immutable_displacement",
        base_field=_snapshot(source),
        displacement=_snapshot(1.0e-4 * covector),
        target_enstrophy=TARGET_ENSTROPHY,
        structure_tolerance=STRUCTURE_TOLERANCE,
    )
    retraction_result = retract_to_enstrophy(
        SpectralOperators(config),
        retraction_request,
    )
    transfer_result = transfer_resolution(transfer_request)

    snapshots = (
        geometry_request.base_field,
        geometry_request.l2_covector,
        geometry_result.terminal_covector,
        geometry_result.riesz_covector,
        geometry_result.riesz_normal,
        geometry_result.projected_tangent,
        geometry_result.retraction_tangent,
        retraction_request.base_field,
        retraction_request.displacement,
        retraction_result.field,
        transfer_request.source_field,
        transfer_result.target_field,
    )
    for snapshot in snapshots:
        _assert_immutable_snapshot(snapshot)

    assert sha256(transfer_request.source_field.to_bytes()).hexdigest() == source_digest
    with pytest.raises(PydanticSerializationError):
        transfer_result.model_dump_json()


def test_optimizer_field_type_is_honest_and_raw_boundary_freezes_exact_bytes(
    gate8b_fields: _Gate8BFields,
) -> None:
    config, source, _ = gate8b_fields
    request = G2ResolutionTransferRequest.model_validate(
        {
            "request_kind": "resolution_transfer",
            "source_field_id": "raw_boundary_n32",
            "target_field_id": "raw_boundary_n64",
            "source_config": config,
            "target_config": _target_config(config),
            "source_field": source,
            "target_enstrophy": TARGET_ENSTROPHY,
            "structure_tolerance": STRUCTURE_TOLERANCE,
            "enstrophy_relative_tolerance": TRANSFER_ENSTROPHY_TOLERANCE,
        }
    )

    assert G2ResolutionTransferRequest.model_fields["source_field"].annotation is (
        ImmutableFourierField
    )
    assert ImmutableFourierField.__mro__ == (ImmutableFourierField, object)
    assert {"nbytes", "real", "conj", "resize", "setflags"}.isdisjoint(
        ImmutableFourierField.__dict__
    )
    assert request.source_field.byte_length == source.nbytes
    assert request.source_field.to_bytes() == source.tobytes(order="C")
    _assert_immutable_snapshot(request.source_field)


@pytest.mark.parametrize("storage_kind", ("bytearray", "memoryview"))
def test_snapshot_copies_writable_bytes_like_storage(
    gate8b_fields: _Gate8BFields,
    storage_kind: Literal["bytearray", "memoryview"],
) -> None:
    _, source, _ = gate8b_fields
    writable = bytearray(source.tobytes(order="C"))
    storage = writable if storage_kind == "bytearray" else memoryview(writable)
    snapshot = ImmutableFourierField(storage, _velocity_shape(source))
    retained_digest = sha256(snapshot.to_bytes()).hexdigest()

    writable[0] ^= 0x01

    assert sha256(snapshot.to_bytes()).hexdigest() == retained_digest
    assert snapshot.to_bytes() != bytes(writable)


@pytest.mark.parametrize(
    "shape",
    (
        (2, 32, 32, 32),
        (3, 32, 32, 34),
        (3, 5, 5, 5),
        (3, 7, 7, 7),
    ),
)
def test_snapshot_constructor_rejects_illegal_or_mismatched_shape(
    gate8b_fields: _Gate8BFields,
    shape: VelocityShape,
) -> None:
    _, source, _ = gate8b_fields

    with pytest.raises(ValueError, match="shape"):
        ImmutableFourierField(source.tobytes(order="C"), shape)


def test_snapshot_constructor_rejects_wrong_byte_length_and_nonfinite_coefficients(
    gate8b_fields: _Gate8BFields,
) -> None:
    _, source, _ = gate8b_fields
    source_bytes = source.tobytes(order="C")
    shape = _velocity_shape(source)

    with pytest.raises(ValueError, match="byte length"):
        ImmutableFourierField(source_bytes[:-16], shape)
    for value in (complex(np.nan, 0.0), complex(np.inf, 0.0)):
        nonfinite = bytearray(source_bytes)
        nonfinite[:16] = np.asarray((value,), dtype="<c16").tobytes(order="C")
        with pytest.raises(ValueError, match="finite"):
            ImmutableFourierField(nonfinite, shape)


def test_preconstructed_snapshot_is_revalidated_at_every_request_boundary(
    gate8b_fields: _Gate8BFields,
) -> None:
    config, source, covector = gate8b_fields
    source_snapshot = ImmutableFourierField(source.tobytes(order="C"), _velocity_shape(source))
    covector_snapshot = ImmutableFourierField(
        covector.tobytes(order="C"),
        _velocity_shape(covector),
    )
    geometry = G2FixedEnstrophyGeometryRequest(
        request_kind="fixed_enstrophy_geometry",
        base_field_id="preconstructed_base",
        covector_field_id="preconstructed_covector",
        base_field=source_snapshot,
        l2_covector=covector_snapshot,
        target_enstrophy=TARGET_ENSTROPHY,
        length_scale=0.0,
        structure_tolerance=STRUCTURE_TOLERANCE,
    )
    retraction = G2RetractionRequest(
        request_kind="fixed_enstrophy_retraction",
        base_field_id="preconstructed_base",
        displacement_field_id="preconstructed_displacement",
        base_field=source_snapshot,
        displacement=covector_snapshot,
        target_enstrophy=TARGET_ENSTROPHY,
        structure_tolerance=STRUCTURE_TOLERANCE,
    )
    transfer = G2ResolutionTransferRequest(
        request_kind="resolution_transfer",
        source_field_id="preconstructed_n32",
        target_field_id="preconstructed_n64",
        source_config=config,
        target_config=_target_config(config),
        source_field=source_snapshot,
        target_enstrophy=TARGET_ENSTROPHY,
        structure_tolerance=STRUCTURE_TOLERANCE,
        enstrophy_relative_tolerance=TRANSFER_ENSTROPHY_TOLERANCE,
    )

    observed = (
        geometry.base_field,
        geometry.l2_covector,
        retraction.base_field,
        retraction.displacement,
        transfer.source_field,
    )
    expected = (source, covector, source, covector, source)
    for snapshot, expected_array in zip(observed, expected, strict=True):
        assert snapshot is not source_snapshot
        assert snapshot is not covector_snapshot
        assert snapshot.to_bytes() == expected_array.tobytes(order="C")


def test_tampered_preconstructed_snapshot_is_rejected_at_every_request_boundary(
    gate8b_fields: _Gate8BFields,
) -> None:
    config, source, covector = gate8b_fields
    tampered = ImmutableFourierField(source.tobytes(order="C"), _velocity_shape(source))
    object.__setattr__(tampered, "_coefficient_bytes", tampered.to_bytes()[:-16])

    with pytest.raises(ValueError, match="byte length"):
        G2FixedEnstrophyGeometryRequest.model_validate(
            {
                "request_kind": "fixed_enstrophy_geometry",
                "base_field_id": "tampered_base",
                "covector_field_id": "valid_covector",
                "base_field": tampered,
                "l2_covector": covector,
                "target_enstrophy": TARGET_ENSTROPHY,
                "length_scale": 0.0,
                "structure_tolerance": STRUCTURE_TOLERANCE,
            }
        )
    with pytest.raises(ValueError, match="byte length"):
        G2RetractionRequest.model_validate(
            {
                "request_kind": "fixed_enstrophy_retraction",
                "base_field_id": "valid_base",
                "displacement_field_id": "tampered_displacement",
                "base_field": source,
                "displacement": tampered,
                "target_enstrophy": TARGET_ENSTROPHY,
                "structure_tolerance": STRUCTURE_TOLERANCE,
            }
        )
    with pytest.raises(ValueError, match="byte length"):
        G2ResolutionTransferRequest.model_validate(
            {
                "request_kind": "resolution_transfer",
                "source_field_id": "tampered_n32",
                "target_field_id": "tampered_n64",
                "source_config": config,
                "target_config": _target_config(config),
                "source_field": tampered,
                "target_enstrophy": TARGET_ENSTROPHY,
                "structure_tolerance": STRUCTURE_TOLERANCE,
                "enstrophy_relative_tolerance": TRANSFER_ENSTROPHY_TOLERANCE,
            }
        )


def test_explicit_snapshot_arrays_enter_current_state_tangent_and_adjoint_rk4(
    gate8b_fields: _Gate8BFields,
) -> None:
    config, base, direction = gate8b_fields
    integration = FixedStepIntegrationConfig(
        grid_size=config.grid_size,
        viscosity=config.viscosity,
        side_length=config.side_length,
        seed=config.seed,
        active_bandwidth=config.active_bandwidth,
        absolute_tolerance=config.absolute_tolerance,
        relative_tolerance=config.relative_tolerance,
        final_time=1.0e-4,
        time_step=1.0e-4,
        step_count=1,
    )
    integrator = FixedStepIntegratingFactorRK4(integration)
    state = _snapshot(base)
    tangent = _snapshot(direction)

    state_terminal = integrator.step(state.as_array())
    (paired_terminal, tangent_terminal), _ = integrator.step_with_tangent(
        state.as_array(),
        tangent.as_array(),
    )
    terminal_covector = _snapshot(
        terminal_enstrophy_covector(integrator.operators, paired_terminal)
    )
    (adjoint_terminal, initial_covector), _ = integrator.step_with_adjoint(
        state.as_array(),
        terminal_covector.as_array(),
    )

    for field in (
        state_terminal,
        paired_terminal,
        tangent_terminal,
        adjoint_terminal,
        initial_covector,
    ):
        assert field.shape == integrator.operators.velocity_shape
        assert np.isfinite(field).all()


def test_transient_results_reject_coherent_field_cotampering(
    gate8b_fields: _Gate8BFields,
) -> None:
    config, base, covector = gate8b_fields
    operators = SpectralOperators(config)
    geometry_request = G2FixedEnstrophyGeometryRequest(
        request_kind="fixed_enstrophy_geometry",
        base_field_id="cotamper_base",
        covector_field_id="cotamper_covector",
        base_field=_snapshot(base),
        l2_covector=_snapshot(covector),
        target_enstrophy=TARGET_ENSTROPHY,
        length_scale=0.0,
        structure_tolerance=STRUCTURE_TOLERANCE,
    )
    geometry = evaluate_fixed_enstrophy_geometry(operators, geometry_request)
    mutated_normal = geometry.terminal_covector.as_array().copy()
    mutated_normal[0, 0, 1, 0] += complex(0.0, 0.25)
    with pytest.raises(ValidationError, match="does not reconstruct"):
        G2FixedEnstrophyGeometryResult(
            result_kind="fixed_enstrophy_geometry",
            request=geometry.request,
            operator_config=geometry.operator_config,
            terminal_covector=_snapshot(mutated_normal),
            riesz_covector=geometry.riesz_covector,
            riesz_normal=geometry.riesz_normal,
            projected_tangent=geometry.projected_tangent,
            retraction_tangent=geometry.retraction_tangent,
        )

    retraction_request = G2RetractionRequest(
        request_kind="fixed_enstrophy_retraction",
        base_field_id="cotamper_base",
        displacement_field_id="cotamper_displacement",
        base_field=_snapshot(base),
        displacement=_snapshot(1.0e-4 * covector),
        target_enstrophy=TARGET_ENSTROPHY,
        structure_tolerance=STRUCTURE_TOLERANCE,
    )
    retraction = retract_to_enstrophy(operators, retraction_request)
    mutated_retraction = retraction.field.as_array().copy()
    mutated_retraction *= np.nextafter(1.0, 2.0)
    with pytest.raises(ValidationError, match="does not reconstruct"):
        G2RetractionResult(
            result_kind="fixed_enstrophy_retraction",
            request=retraction.request,
            operator_config=retraction.operator_config,
            field=_snapshot(mutated_retraction),
        )

    transfer = transfer_resolution(_transfer_request(config, base))
    mutated_transfer = transfer.target_field.as_array().copy()
    mutated_transfer *= np.nextafter(1.0, 2.0)
    with pytest.raises(ValidationError, match="changed a raw Fourier coefficient"):
        G2ResolutionTransferResult(
            result_kind="resolution_transfer",
            request=transfer.request,
            target_field=_snapshot(mutated_transfer),
        )


def test_production_h1_length_is_strictly_positive() -> None:
    metric = G2ProductionH1Metric(
        metric_kind="h1",
        length_scale=1.0 / (2.0 * pi),
    )

    assert metric.length_scale > 0.0
    assert G2ProductionH1Metric.model_validate_json(metric.model_dump_json()) == metric
    with pytest.raises(ValidationError, match="greater than 0"):
        G2ProductionH1Metric(metric_kind="h1", length_scale=0.0)


def test_geometry_and_retraction_requests_reject_duplicate_identities(
    gate8b_fields: _Gate8BFields,
) -> None:
    _, base, covector = gate8b_fields

    with pytest.raises(ValidationError, match="geometry field identities must be distinct"):
        G2FixedEnstrophyGeometryRequest(
            request_kind="fixed_enstrophy_geometry",
            base_field_id="duplicate_field",
            covector_field_id="duplicate_field",
            base_field=_snapshot(base),
            l2_covector=_snapshot(covector),
            target_enstrophy=TARGET_ENSTROPHY,
            length_scale=0.0,
            structure_tolerance=STRUCTURE_TOLERANCE,
        )
    with pytest.raises(ValidationError, match="retraction field identities must be distinct"):
        G2RetractionRequest(
            request_kind="fixed_enstrophy_retraction",
            base_field_id="duplicate_field",
            displacement_field_id="duplicate_field",
            base_field=_snapshot(base),
            displacement=_snapshot(covector),
            target_enstrophy=TARGET_ENSTROPHY,
            structure_tolerance=STRUCTURE_TOLERANCE,
        )


def test_passing_requests_reject_every_changed_gate_tolerance(
    gate8b_fields: _Gate8BFields,
) -> None:
    config, base, covector = gate8b_fields
    geometry = G2FixedEnstrophyGeometryRequest(
        request_kind="fixed_enstrophy_geometry",
        base_field_id="tolerance_base",
        covector_field_id="tolerance_covector",
        base_field=_snapshot(base),
        l2_covector=_snapshot(covector),
        target_enstrophy=TARGET_ENSTROPHY,
        length_scale=0.0,
        structure_tolerance=STRUCTURE_TOLERANCE,
    )
    retraction = G2RetractionRequest(
        request_kind="fixed_enstrophy_retraction",
        base_field_id="tolerance_base",
        displacement_field_id="tolerance_displacement",
        base_field=_snapshot(base),
        displacement=_snapshot(covector),
        target_enstrophy=TARGET_ENSTROPHY,
        structure_tolerance=STRUCTURE_TOLERANCE,
    )
    transfer = _transfer_request(config, base)

    for model, field_name, changed_value in (
        (geometry, "structure_tolerance", 1.0e-11),
        (retraction, "structure_tolerance", 1.0e-13),
        (transfer, "structure_tolerance", 1.0e-11),
        (transfer, "enstrophy_relative_tolerance", 1.0e-13),
    ):
        payload = model.model_dump()
        payload[field_name] = changed_value
        with pytest.raises(ValidationError, match="tolerance must equal"):
            type(model).model_validate(payload)


def test_resolution_transfer_rejects_negative_signed_structural_zero(
    gate8b_fields: _Gate8BFields,
) -> None:
    config, source, _ = gate8b_fields
    mutated = source.copy()
    mutated[0, 0, 0, 0] = np.array([complex(-0.0, 0.0)], dtype="<c16")[0]
    request = _transfer_request(config, mutated)

    with pytest.raises(ValueError, match="positive-zero"):
        transfer_resolution(request)


@pytest.mark.parametrize(
    ("mutation", "message"),
    (
        ("mean", "mean"),
        ("outside_mask", "outside-mask"),
        ("nonhermitian", "Hermitian"),
    ),
)
def test_resolution_transfer_rejects_structurally_invalid_sources(
    gate8b_fields: _Gate8BFields,
    mutation: Literal["mean", "outside_mask", "nonhermitian"],
    message: NonblankText,
) -> None:
    config, source, _ = gate8b_fields
    mutated = source.copy()
    if mutation == "mean":
        mutated[0, 0, 0, 0] = complex(1.0, 0.0)
    elif mutation == "outside_mask":
        mutated[0, 0, config.grid_size // 2, 0] = complex(1.0, 0.0)
    else:
        mutated[0, 0, 1, 0] += complex(0.0, 0.25)

    with pytest.raises(ValueError, match=message):
        transfer_resolution(_transfer_request(config, mutated))


@pytest.mark.parametrize(
    ("mutation", "message"),
    (
        ("duplicate_identity", "distinct"),
        ("non_doubling_grid", "twice"),
        ("wrong_shape", "shape"),
        ("wrong_dtype", "little-endian complex128"),
        ("nonfinite", "finite"),
        ("nonpositive_target", "greater than 0"),
        ("extra_field", "Extra inputs"),
    ),
)
def test_resolution_transfer_request_rejects_invalid_boundaries(
    gate8b_fields: _Gate8BFields,
    mutation: _TransferRequestMutation,
    message: NonblankText,
) -> None:
    config, source, _ = gate8b_fields
    target_config = _target_config(config)
    target_id = "connected_rank_three_n64"
    target_enstrophy = TARGET_ENSTROPHY
    field = source
    extra: dict[NonblankText, NonblankText] = {}
    if mutation == "duplicate_identity":
        target_id = "connected_rank_three_n32"
    elif mutation == "non_doubling_grid":
        target_config = config
    elif mutation == "wrong_shape":
        field = source[:, :-1]
    elif mutation == "wrong_dtype":
        field = source.astype(np.complex64)
    elif mutation == "nonfinite":
        field = source.copy()
        field[0, 1, 1, 1] = complex(np.nan, 0.0)
    elif mutation == "nonpositive_target":
        target_enstrophy = 0.0
    elif mutation == "extra_field":
        extra = {"unregistered": "forbidden"}

    with pytest.raises(ValidationError, match=message):
        G2ResolutionTransferRequest.model_validate(
            {
                "request_kind": "resolution_transfer",
                "source_field_id": "connected_rank_three_n32",
                "target_field_id": target_id,
                "source_config": config,
                "target_config": target_config,
                "source_field": field,
                "target_enstrophy": target_enstrophy,
                "structure_tolerance": STRUCTURE_TOLERANCE,
                "enstrophy_relative_tolerance": TRANSFER_ENSTROPHY_TOLERANCE,
                **extra,
            }
        )
