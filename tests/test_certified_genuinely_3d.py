from __future__ import annotations

import ast
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

import numpy as np
import pytest
from pydantic import ValidationError

import ns_persistence.certification.genuinely_3d as certificate_module
from ns_persistence import (
    ModeNetworkParameters,
    SpectralOperators,
    SpectralRunConfig,
    minimal_connected_rank_three_family,
    normalized_mode_network_hat,
)
from ns_persistence.certification.genuinely_3d import (
    GenuinelyThreeDimensionalPersistenceCertificate,
    certify_genuinely_3d_persistence,
    exact_genuinely_3d_initial_velocity,
)
from ns_persistence.certification.intervals import (
    add_intervals,
    complex_conjugate,
    complex_times_i,
    divide_intervals,
    multiply_intervals,
    point_interval,
    scale_interval,
    sqrt_interval,
    subtract_intervals,
    zero_vector_interval,
)
from ns_persistence.diagnostics import compute_critical_efficiency_diagnostics
from ns_persistence.lattice import integer_lattice_rank, primitive_integer_normal
from ns_persistence.sparse_diagnostics import sparse_rhs
from ns_persistence.types import (
    ExactComplexInterval,
    ExactSparseFourierField,
    FourierMode,
    FourierSupport,
    FourierVelocityCoefficient,
    FourierVelocityField,
    GridSize,
    HelicitySign,
    RationalIntervalBounds,
)

AMPLITUDE = Fraction(39, 10)
VISCOSITY = Fraction(1, 100)
REPRESENTATIVE_SUPPORT: FourierSupport = (
    (0, 0, 1),
    (0, 1, 0),
    (1, 0, 0),
    (1, 0, 1),
    (1, 1, 0),
)
EXPECTED_CERTIFICATE_JSON_SHA256 = (
    "6a8da5d981935e78e5ec730da56d01cd0286d94b424111fb7aae86f01364ebf8"
)


def coefficient_at_mode(
    velocity_hat: FourierVelocityField,
    mode: FourierMode,
) -> FourierVelocityCoefficient:
    grid_size = velocity_hat.shape[1]
    index = tuple(component % grid_size for component in mode)
    return velocity_hat[:, index[0], index[1], index[2]]


def assert_float_in_interval(
    value: float,
    enclosure: RationalIntervalBounds,
    tolerance: float = 1.0e-10,
) -> None:
    assert float(enclosure[0]) - tolerance <= value <= float(enclosure[1]) + tolerance


def assert_complex_in_interval(
    value: complex,
    enclosure: ExactComplexInterval,
) -> None:
    assert_float_in_interval(value.real, enclosure[0], 2.0e-13)
    assert_float_in_interval(value.imag, enclosure[1], 2.0e-13)


def planar_substitution() -> ExactSparseFourierField:
    source = exact_genuinely_3d_initial_velocity()
    planar_modes: FourierSupport = (
        (1, 0, 0),
        (0, 1, 0),
        (1, 1, 0),
        (2, 1, 0),
        (1, 2, 0),
    )
    field: ExactSparseFourierField = {}
    for source_mode, planar_mode in zip(REPRESENTATIVE_SUPPORT, planar_modes, strict=True):
        coefficient = source[source_mode]
        field[planar_mode] = coefficient
        negative_mode: FourierMode = (
            -planar_mode[0],
            -planar_mode[1],
            -planar_mode[2],
        )
        field[negative_mode] = (
            complex_conjugate(coefficient[0]),
            complex_conjugate(coefficient[1]),
            complex_conjugate(coefficient[2]),
        )
    return field


def phase_mutation() -> ExactSparseFourierField:
    field = dict(exact_genuinely_3d_initial_velocity())
    mode: FourierMode = (0, 1, 0)
    coefficient = (
        complex_times_i(field[mode][0]),
        complex_times_i(field[mode][1]),
        complex_times_i(field[mode][2]),
    )
    field[mode] = coefficient
    negative_mode: FourierMode = (-mode[0], -mode[1], -mode[2])
    field[negative_mode] = (
        complex_conjugate(coefficient[0]),
        complex_conjugate(coefficient[1]),
        complex_conjugate(coefficient[2]),
    )
    return field


def test_exact_rank_three_certificate_closes_every_required_inequality() -> None:
    certificate = certify_genuinely_3d_persistence()
    diagnostics = certificate.diagnostics

    assert certificate == certify_genuinely_3d_persistence()
    assert certificate.shape_kinetic_energy == 1
    assert certificate.datum_kinetic_energy == Fraction(1_521, 100)
    assert diagnostics.kinetic_energy[0] <= Fraction(1_521, 100) <= diagnostics.kinetic_energy[1]
    assert certificate.h1_squared_lower_margin > 0
    assert certificate.h3_squared_upper_margin > 0
    assert certificate.h4_squared_upper_margin > 0
    assert certificate.h5_squared_upper_margin > 0
    assert certificate.residual_h3_squared_upper_margin > 0
    assert diagnostics.residual_h3_squared[1] < Fraction(43, 10) ** 2
    assert certificate.enstrophy_production_lower_margin > 0
    assert certificate.q_initial_lower_margin > 0
    assert diagnostics.q[0] > 14
    assert certificate.initial_efficiency_lower > 0
    assert certificate.initial_efficiency_derivative_lower > 0
    assert certificate.embedding_h2_squared_upper < Fraction(335, 1_000) ** 2
    assert certificate.k3 == Fraction(323, 1_000)
    assert certificate.g3 == Fraction(219, 500)
    assert certificate.epsilon3 == Fraction(43, 10)
    assert certificate.target_time == Fraction(1, 1_000_000)
    assert certificate.control_theorem_time > certificate.target_time
    assert certificate.control_supersolution_margin > 0
    assert certificate.h3_control_upper == Fraction(3, 500_000)
    assert certificate.h3_radius_margin > 0
    assert certificate.q_time_lower > 10
    assert certificate.q_time_margin > 0
    assert certificate.enstrophy_time_lower > 0


def test_certificate_json_roundtrip_retains_sealed_canonical_payload() -> None:
    certificate = certify_genuinely_3d_persistence()
    payload = certificate.model_dump_json()

    assert sha256(payload.encode()).hexdigest() == EXPECTED_CERTIFICATE_JSON_SHA256
    replayed = GenuinelyThreeDimensionalPersistenceCertificate.model_validate_json(payload)
    assert replayed == certificate


def test_certificate_json_rejects_review_eleven_multi_field_forgery() -> None:
    certificate = certify_genuinely_3d_persistence()
    forged_diagnostics = certificate.diagnostics.model_copy(
        update={
            "residual_support": certificate.diagnostics.residual_support[:-1],
            "linearized_support": certificate.diagnostics.linearized_support[:-1],
            "residual_ordered_pair_count": 36,
            "linearized_ordered_pair_count": 648,
        }
    )
    forged_certificate = certificate.model_copy(
        update={
            "support_rank": 2,
            "determinant_witness": Fraction(0),
            "has_common_normal": True,
            "connected": False,
            "off_base_lattice_energy_fraction": Fraction(0),
            "diagnostics": forged_diagnostics,
            "q_time_margin": Fraction(-1),
        }
    )

    with pytest.raises(ValidationError, match="canonical replay"):
        GenuinelyThreeDimensionalPersistenceCertificate.model_validate_json(
            forged_certificate.model_dump_json()
        )


def test_certificate_json_rejects_coherent_arithmetic_forgery() -> None:
    certificate = certify_genuinely_3d_persistence()
    forged_lipschitz = certificate.q_lipschitz_upper + 1
    forged_drift = forged_lipschitz * certificate.h3_control_upper
    forged_q_time_lower = certificate.diagnostics.q[0] - forged_drift
    forged_certificate = certificate.model_copy(
        update={
            "q_lipschitz_upper": forged_lipschitz,
            "q_drift_upper": forged_drift,
            "q_time_lower": forged_q_time_lower,
            "q_time_margin": forged_q_time_lower - 10,
        }
    )

    with pytest.raises(ValidationError, match="canonical replay"):
        GenuinelyThreeDimensionalPersistenceCertificate.model_validate_json(
            forged_certificate.model_dump_json()
        )


def test_certificate_json_rejects_coherent_timing_forgery() -> None:
    certificate = certify_genuinely_3d_persistence()
    forged_target_time = certificate.target_time / 2
    forged_h3_control = certificate.h3_control_upper / 2
    forged_q_drift = certificate.q_lipschitz_upper * forged_h3_control
    forged_q_time_lower = certificate.diagnostics.q[0] - forged_q_drift
    forged_certificate = certificate.model_copy(
        update={
            "target_time": forged_target_time,
            "h3_control_upper": forged_h3_control,
            "h3_radius_margin": certificate.h3_radius - (9 + forged_h3_control),
            "q_drift_upper": forged_q_drift,
            "q_time_lower": forged_q_time_lower,
            "q_time_margin": forged_q_time_lower - 10,
            "enstrophy_time_lower": (Fraction(5) - forged_h3_control) ** 2 / 2,
        }
    )

    with pytest.raises(ValidationError, match="canonical replay"):
        GenuinelyThreeDimensionalPersistenceCertificate.model_validate_json(
            forged_certificate.model_dump_json()
        )


def test_certificate_json_rejects_coherent_diagnostic_forgery() -> None:
    certificate = certify_genuinely_3d_persistence()
    forged_h5_squared = add_intervals(
        certificate.diagnostics.h5_squared,
        point_interval(Fraction(1, 1_000)),
    )
    forged_diagnostics = certificate.diagnostics.model_copy(
        update={"h5_squared": forged_h5_squared}
    )
    forged_certificate = certificate.model_copy(
        update={
            "diagnostics": forged_diagnostics,
            "h5_squared_upper_margin": 14**2 - forged_h5_squared[1],
        }
    )

    with pytest.raises(ValidationError, match="canonical replay"):
        GenuinelyThreeDimensionalPersistenceCertificate.model_validate_json(
            forged_certificate.model_dump_json()
        )


def test_certificate_rejects_planar_substitution(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        certificate_module,
        "exact_genuinely_3d_initial_velocity",
        planar_substitution,
    )

    with pytest.raises(
        certificate_module.GenuinelyThreeDimensionalCertificateError,
        match="evaluated velocity must exactly match the canonical datum",
    ):
        certificate_module.certify_genuinely_3d_persistence()


def test_certificate_rejects_omitted_declared_mode(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def omitted_mode() -> ExactSparseFourierField:
        field = dict(exact_genuinely_3d_initial_velocity())
        del field[(0, 0, 1)]
        return field

    monkeypatch.setattr(
        certificate_module,
        "exact_genuinely_3d_initial_velocity",
        omitted_mode,
    )

    with pytest.raises(
        certificate_module.GenuinelyThreeDimensionalCertificateError,
        match="evaluated velocity must exactly match the canonical datum",
    ):
        certificate_module.certify_genuinely_3d_persistence()


def test_certificate_rejects_added_exact_zero_mode(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def added_zero_mode() -> ExactSparseFourierField:
        field = dict(exact_genuinely_3d_initial_velocity())
        field[(2, 0, 0)] = zero_vector_interval()
        return field

    monkeypatch.setattr(
        certificate_module,
        "exact_genuinely_3d_initial_velocity",
        added_zero_mode,
    )

    with pytest.raises(
        certificate_module.GenuinelyThreeDimensionalCertificateError,
        match="evaluated velocity must exactly match the canonical datum",
    ):
        certificate_module.certify_genuinely_3d_persistence()


def test_certificate_rejects_energy_preserving_phase_mutation(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        certificate_module,
        "exact_genuinely_3d_initial_velocity",
        phase_mutation,
    )

    with pytest.raises(
        certificate_module.GenuinelyThreeDimensionalCertificateError,
        match="evaluated velocity must exactly match the canonical datum",
    ):
        certificate_module.certify_genuinely_3d_persistence()


def test_certificate_rejects_control_interval_shorter_than_target(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        certificate_module,
        "CONTROL_THEOREM_TIME",
        Fraction(1, 2_000_000),
    )

    with pytest.raises(
        certificate_module.GenuinelyThreeDimensionalCertificateError,
        match="target time must be positive and shorter than the control theorem interval",
    ):
        certificate_module.certify_genuinely_3d_persistence()


def test_exact_datum_is_connected_rank_three_and_five_percent_off_base_lattice() -> None:
    certificate = certify_genuinely_3d_persistence()

    assert certificate.initial_support == tuple(
        sorted(
            (
                *REPRESENTATIVE_SUPPORT,
                *[tuple(-x for x in mode) for mode in REPRESENTATIVE_SUPPORT],
            )
        )
    )
    assert certificate.support_rank == 3
    assert integer_lattice_rank(REPRESENTATIVE_SUPPORT) == 3
    assert primitive_integer_normal(REPRESENTATIVE_SUPPORT) is None
    assert certificate.determinant_witness == 1
    assert certificate.has_common_normal is False
    assert certificate.connected is True
    assert certificate.off_base_lattice_energy_fraction == Fraction(1, 20)


def test_exact_datum_is_hermitian_divergence_free_and_zero_mean() -> None:
    velocity = exact_genuinely_3d_initial_velocity()

    assert len(velocity) == 10
    assert (0, 0, 0) not in velocity
    for mode, coefficient in velocity.items():
        negative_mode = (-mode[0], -mode[1], -mode[2])
        negative = velocity[negative_mode]
        for component, negative_component in zip(coefficient, negative, strict=True):
            assert negative_component[0] == component[0]
            assert negative_component[1] == (-component[1][1], -component[1][0])
        divergence_real = point_interval(Fraction(0))
        divergence_imaginary = point_interval(Fraction(0))
        for index in range(3):
            divergence_real = add_intervals(
                divergence_real,
                scale_interval(coefficient[index][0], Fraction(mode[index])),
            )
            divergence_imaginary = add_intervals(
                divergence_imaginary,
                scale_interval(coefficient[index][1], Fraction(mode[index])),
            )
        assert divergence_real[0] <= 0 <= divergence_real[1]
        assert divergence_imaginary[0] <= 0 <= divergence_imaginary[1]


def test_sparse_replay_accounts_for_all_one_hundred_ordered_pairs() -> None:
    certificate = certify_genuinely_3d_persistence()
    residual = sparse_rhs(
        exact_genuinely_3d_initial_velocity(),
        certificate.inverse_sqrt_volume,
        VISCOSITY,
    )

    assert residual.ordered_pair_count == 100
    assert len(residual.generated_support) == 45
    assert residual.generated_support == certificate.diagnostics.residual_support
    assert certificate.diagnostics.linearized_ordered_pair_count == 900
    assert len(certificate.diagnostics.linearized_support) == 119


def test_closed_ray_identities_independently_overlap_sparse_diagnostics() -> None:
    certificate = certify_genuinely_3d_persistence()
    one = point_interval(Fraction(1))
    modal_ratio = certificate.modal_ratio
    planar_pair_share = divide_intervals(
        point_interval(Fraction(19, 20)),
        add_intervals(point_interval(Fraction(2)), modal_ratio),
    )
    enstrophy_quadratic = add_intervals(
        multiply_intervals(
            scale_interval(planar_pair_share, Fraction(2)),
            add_intervals(one, modal_ratio),
        ),
        point_interval(Fraction(3, 50)),
    )
    viscous_production_quadratic = add_intervals(
        multiply_intervals(
            scale_interval(planar_pair_share, Fraction(4)),
            add_intervals(one, scale_interval(modal_ratio, Fraction(2))),
        ),
        point_interval(Fraction(4, 25)),
    )
    nonlinear_production_cubic = multiply_intervals(
        multiply_intervals(
            sqrt_interval(scale_interval(planar_pair_share, Fraction(2))),
            certificate.inverse_sqrt_volume,
        ),
        add_intervals(
            multiply_intervals(planar_pair_share, sqrt_interval(modal_ratio)),
            point_interval(Fraction(1, 50)),
        ),
    )
    closed_enstrophy = scale_interval(enstrophy_quadratic, AMPLITUDE**2)
    closed_enstrophy_production = subtract_intervals(
        scale_interval(nonlinear_production_cubic, AMPLITUDE**3),
        scale_interval(
            viscous_production_quadratic,
            VISCOSITY * AMPLITUDE**2,
        ),
    )
    diagnostics = certificate.diagnostics

    assert max(closed_enstrophy[0], diagnostics.enstrophy[0]) <= min(
        closed_enstrophy[1], diagnostics.enstrophy[1]
    )
    assert max(
        closed_enstrophy_production[0],
        diagnostics.enstrophy_production[0],
    ) <= min(
        closed_enstrophy_production[1],
        diagnostics.enstrophy_production[1],
    )
    assert closed_enstrophy_production[0] > 0

    cubic_second_derivative = scale_interval(
        nonlinear_production_cubic,
        Fraction(-10),
    )
    quadratic_second_derivative = add_intervals(
        multiply_intervals(
            scale_interval(planar_pair_share, Fraction(8)),
            add_intervals(one, scale_interval(modal_ratio, Fraction(4))),
        ),
        point_interval(Fraction(12, 25)),
    )
    quartic_second_derivative = divide_intervals(
        subtract_intervals(
            subtract_intervals(
                diagnostics.second_enstrophy_derivative,
                scale_interval(
                    cubic_second_derivative,
                    VISCOSITY * AMPLITUDE**3,
                ),
            ),
            scale_interval(
                quadratic_second_derivative,
                VISCOSITY**2 * AMPLITUDE**2,
            ),
        ),
        point_interval(AMPLITUDE**4),
    )
    assert quartic_second_derivative[0] > 0


@pytest.mark.parametrize("grid_size", (14, 26, 38))
def test_numpy_oracle_contains_coefficients_norms_and_diagnostics(
    grid_size: GridSize,
) -> None:
    certificate = certify_genuinely_3d_persistence()
    config = SpectralRunConfig(
        grid_size=grid_size,
        viscosity=0.01,
        side_length=2.0 * np.pi,
        seed=0,
        active_bandwidth=1,
        absolute_tolerance=1.0e-12,
        relative_tolerance=1.0e-12,
    )
    parameters = ModeNetworkParameters(
        genuinely_3d_energy_fraction=0.05,
        new_mode_energy_share=0.8,
        relative_phase_radians=np.pi / 2.0,
        vertical_helicity=HelicitySign.NEGATIVE,
        oblique_helicity=HelicitySign.POSITIVE,
    )
    family = minimal_connected_rank_three_family(config, parameters)
    operators = SpectralOperators(config)
    velocity_hat = float(AMPLITUDE) * normalized_mode_network_hat(family)
    orthonormal_scale = np.sqrt(operators.volume)
    exact_velocity = exact_genuinely_3d_initial_velocity()
    for mode, enclosure in exact_velocity.items():
        coefficient = orthonormal_scale * coefficient_at_mode(velocity_hat, mode)
        for value, component_enclosure in zip(coefficient, enclosure, strict=True):
            assert_complex_in_interval(complex(value), component_enclosure)

    oracle = compute_critical_efficiency_diagnostics(operators, velocity_hat)
    rhs_hat = operators.rhs_hat(velocity_hat)
    exact_rhs = sparse_rhs(
        exact_velocity,
        certificate.inverse_sqrt_volume,
        VISCOSITY,
    )
    for mode, enclosure in exact_rhs.field.items():
        coefficient = orthonormal_scale * coefficient_at_mode(rhs_hat, mode)
        for value, component_enclosure in zip(coefficient, enclosure, strict=True):
            assert_complex_in_interval(complex(value), component_enclosure)
    norms_squared = {
        order: operators.volume
        * float(
            np.sum(operators.wave_number_squared**order * np.sum(np.abs(velocity_hat) ** 2, axis=0))
        )
        for order in (1, 3, 4, 5)
    }
    residual_h3_squared = operators.volume * float(
        np.sum(operators.wave_number_squared**3 * np.sum(np.abs(rhs_hat) ** 2, axis=0))
    )
    q = oracle.enstrophy * oracle.second_enstrophy_derivative - 2.0 * oracle.enstrophy_production**2
    diagnostics = certificate.diagnostics
    assert_float_in_interval(oracle.kinetic_energy, diagnostics.kinetic_energy)
    assert_float_in_interval(norms_squared[1], diagnostics.h1_squared)
    assert_float_in_interval(norms_squared[3], diagnostics.h3_squared)
    assert_float_in_interval(norms_squared[4], diagnostics.h4_squared)
    assert_float_in_interval(norms_squared[5], diagnostics.h5_squared)
    assert_float_in_interval(residual_h3_squared, diagnostics.residual_h3_squared)
    assert_float_in_interval(oracle.enstrophy, diagnostics.enstrophy)
    assert_float_in_interval(
        oracle.enstrophy_production,
        diagnostics.enstrophy_production,
    )
    assert_float_in_interval(
        oracle.second_enstrophy_derivative,
        diagnostics.second_enstrophy_derivative,
    )
    assert_float_in_interval(q, diagnostics.q)
    assert_float_in_interval(oracle.critical_efficiency, diagnostics.critical_efficiency)
    assert_float_in_interval(
        oracle.critical_efficiency_derivative,
        diagnostics.critical_efficiency_derivative,
    )


def test_certificate_modules_contain_no_float_or_numpy_arithmetic() -> None:
    module_paths = (
        Path("src/ns_persistence/certification/intervals.py"),
        Path("src/ns_persistence/sparse_diagnostics.py"),
        Path("src/ns_persistence/certification/genuinely_3d.py"),
    )
    for module_path in module_paths:
        syntax_tree = ast.parse(module_path.read_text(), filename=module_path.as_posix())
        imported_roots = {
            node.module.split(".")[0]
            for node in ast.walk(syntax_tree)
            if isinstance(node, ast.ImportFrom) and node.module is not None
        } | {
            alias.name.split(".")[0]
            for node in ast.walk(syntax_tree)
            if isinstance(node, ast.Import)
            for alias in node.names
        }
        float_literals = [
            node.value
            for node in ast.walk(syntax_tree)
            if isinstance(node, ast.Constant) and isinstance(node.value, float)
        ]

        assert "numpy" not in imported_roots
        assert "math" not in imported_roots
        assert "decimal" not in imported_roots
        assert float_literals == []


def test_theorem_and_readme_state_only_datum_specific_local_scope() -> None:
    proof = " ".join(Path("proofs/certified-genuinely-3d-persistence.md").read_text().split())
    readme = " ".join(Path("README.md").read_text().split())
    required_proof_statements = (
        "rank three",
        "determinant witness 1",
        "100 ordered pairs",
        "Q(t) > 10",
        "0 <= t <= 1e-6",
        "does not prove global regularity",
        "does not prove blowup",
        "does not solve the Clay problem",
        "constant approximate solution",
        "Rbar(t)=6t",
    )
    for statement in required_proof_statements:
        assert statement in proof
    assert "genuinely rank-three datum" in readme
    assert "datum-specific local continuum theorem" in readme
