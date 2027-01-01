from __future__ import annotations

import math
import multiprocessing

import numpy as np
import pytest
from pydantic import ValidationError

import ns_persistence.experiments.tangential_stationarity as stationarity_module
from ns_persistence.experiments.tangential_stationarity import (
    MINIMAL_REPRESENTATIVE_SUPPORT,
    SearchTermination,
    ThetaRayInvariants,
    ThetaSearchConfig,
    ThetaSearchReport,
    _finite_difference_gradient_error,
    _log_theta_gradient,
    _material_evidence,
    _optimize_start,
    _project_gauges,
    _ray_invariants,
    _spectral_config,
    material_third_enstrophy_derivative,
    parameters_from_velocity,
    representative_cube_support,
    run_theta_search,
    velocity_from_parameters,
)
from ns_persistence.mode_networks import (
    minimal_connected_rank_three_family,
    normalized_mode_network_hat,
)
from ns_persistence.models import ModeNetworkParameters, SpectralRunConfig
from ns_persistence.spectral import SpectralOperators
from ns_persistence.types import FourierMode, FourierVelocityField, HelicitySign

DAEMON_VALIDATION_TIMEOUT_SECONDS = 30.0


def _validate_search_report_json(report_json: str) -> None:
    ThetaSearchReport.model_validate_json(report_json)


def _config() -> ThetaSearchConfig:
    return ThetaSearchConfig(
        seed=19033,
        starts=1,
        iterations=3,
        workers=1,
        grid_size=14,
        viscosity=0.01,
        side_length=2.0 * math.pi,
        gradient_tolerance=1.0e-9,
        finite_difference_step=1.0e-6,
    )


@pytest.fixture(scope="module")
def persisted_report() -> ThetaSearchReport:
    return run_theta_search(
        ThetaSearchConfig(
            seed=19033,
            starts=1,
            iterations=1,
            workers=1,
            grid_size=14,
            viscosity=0.01,
            side_length=2.0 * math.pi,
            gradient_tolerance=1.0e-9,
            finite_difference_step=1.0e-6,
            refinement_grid_sizes=(14,),
        )
    )


def _canonical_parameters(
    operators: SpectralOperators,
) -> np.ndarray[tuple[int], np.dtype[np.float64]]:
    family_config = operators.config.model_copy(update={"active_bandwidth": 1})
    family = minimal_connected_rank_three_family(
        family_config,
        ModeNetworkParameters(
            genuinely_3d_energy_fraction=0.05,
            new_mode_energy_share=0.8,
            relative_phase_radians=math.pi / 2.0,
            vertical_helicity=HelicitySign.NEGATIVE,
            oblique_helicity=HelicitySign.POSITIVE,
        ),
    )
    return parameters_from_velocity(
        operators,
        MINIMAL_REPRESENTATIVE_SUPPORT,
        normalized_mode_network_hat(family),
    )


def _coefficient_at_mode(
    field: FourierVelocityField,
    mode: FourierMode,
) -> np.ndarray[tuple[int], np.dtype[np.complex128]]:
    grid_size = field.shape[1]
    index = tuple(component % grid_size for component in mode)
    return field[:, index[0], index[1], index[2]]


def test_parameterization_is_unit_energy_divergence_free_and_hermitian() -> None:
    config = _config()
    operators = SpectralOperators(_spectral_config(14, config))
    parameters = np.random.default_rng(91).standard_normal(20)
    velocity_hat = velocity_from_parameters(
        operators,
        MINIMAL_REPRESENTATIVE_SUPPORT,
        parameters,
    )

    kinetic_energy = 0.5 * operators.energy_inner_product(velocity_hat, velocity_hat)
    divergence = np.sum(operators.wave_numbers * velocity_hat, axis=0)

    assert kinetic_energy == pytest.approx(1.0, abs=2.0e-15)
    assert np.max(np.abs(divergence)) < 2.0e-15
    assert np.max(np.abs(velocity_hat[:, 0, 0, 0])) == 0.0
    for mode in MINIMAL_REPRESENTATIVE_SUPPORT:
        negative = (-mode[0], -mode[1], -mode[2])
        assert _coefficient_at_mode(velocity_hat, negative) == pytest.approx(
            np.conjugate(_coefficient_at_mode(velocity_hat, mode)),
            abs=2.0e-15,
        )


def test_full_gradient_covers_twice_bandwidth_and_matches_finite_difference() -> None:
    config = _config()
    operators = SpectralOperators(_spectral_config(14, config))
    family_parameters = _canonical_parameters(operators)
    family_velocity = velocity_from_parameters(
        operators,
        MINIMAL_REPRESENTATIVE_SUPPORT,
        family_parameters,
    )
    support = representative_cube_support(2)
    parameters = parameters_from_velocity(operators, support, family_velocity)
    analytic = _project_gauges(
        support,
        parameters,
        _log_theta_gradient(operators, support, family_velocity),
    )

    error = _finite_difference_gradient_error(
        operators,
        support,
        parameters,
        analytic,
        config.finite_difference_step,
    )

    assert len(support) == 62
    assert max(abs(component) for mode in support for component in mode) == 2
    assert error < 2.0e-8


def test_material_third_derivative_is_direct_and_resolution_stable() -> None:
    config = _config()
    values: list[float] = []
    for grid_size in (14, 26, 38):
        operators = SpectralOperators(_spectral_config(grid_size, config))
        parameters = _canonical_parameters(operators)
        shape_hat = velocity_from_parameters(
            operators,
            MINIMAL_REPRESENTATIVE_SUPPORT,
            parameters,
        )
        invariants = _ray_invariants(operators, shape_hat)
        evidence = _material_evidence(
            operators,
            shape_hat,
            invariants,
            config.finite_difference_step,
            1,
        )
        amplitude = (
            4.0
            * operators.config.viscosity
            * invariants.dissipation_quadratic
            / (3.0 * invariants.stretching_cubic)
        )
        values.append(material_third_enstrophy_derivative(operators, amplitude * shape_hat, 1))

        assert evidence.enstrophy_production > 0.0
        assert evidence.rhs_bandwidth == 2
        assert evidence.second_material_bandwidth == 3
        assert evidence.third_material_bandwidth == 4
        assert evidence.finite_difference_third_derivative_error < 2.0e-10

    assert max(values) - min(values) < 2.0e-13
    assert values[1] == pytest.approx(values[2], abs=2.0e-13)


def test_family_optimizer_is_deterministic_and_improves_theta() -> None:
    config = _config()
    operators = SpectralOperators(_spectral_config(14, config))
    initial_parameters = np.random.default_rng(config.seed).standard_normal(20)
    initial = _ray_invariants(
        operators,
        velocity_from_parameters(
            operators,
            MINIMAL_REPRESENTATIVE_SUPPORT,
            initial_parameters,
        ),
    )

    first = _optimize_start((config, 0))
    second = _optimize_start((config, 0))

    assert first == second
    assert first.invariants.log_theta_maximum > initial.log_theta_maximum
    assert first.invariants.stretching_cubic > 0.0


def test_material_support_guard_rejects_grid_twelve() -> None:
    with pytest.raises(ValidationError, match="bandwidth four"):
        ThetaSearchConfig(
            seed=1,
            starts=1,
            iterations=1,
            workers=1,
            grid_size=12,
            viscosity=0.01,
            side_length=2.0 * math.pi,
            gradient_tolerance=1.0e-9,
            finite_difference_step=1.0e-6,
        )


def test_material_third_derivative_rejects_underresolved_bandwidth_three() -> None:
    config = _config()
    operators = SpectralOperators(_spectral_config(14, config))
    support = representative_cube_support(3)
    parameters = np.random.default_rng(193).standard_normal(4 * len(support))
    velocity_hat = velocity_from_parameters(operators, support, parameters)

    with pytest.raises(ValueError, match="12 \\* active bandwidth"):
        material_third_enstrophy_derivative(operators, velocity_hat, 3)


def test_report_schema_records_persisted_provenance() -> None:
    assert {
        "config",
        "refinement_grid_sizes",
        "evidence_tier",
        "scope_label",
        "residual_metric",
        "candidates",
    } <= ThetaSearchReport.model_fields.keys()


def test_material_third_derivative_rejects_support_beyond_certified_bandwidth() -> None:
    config = _config()
    operators = SpectralOperators(_spectral_config(38, config))
    support = representative_cube_support(3)
    parameters = np.random.default_rng(194).standard_normal(4 * len(support))
    velocity_hat = velocity_from_parameters(operators, support, parameters)

    with pytest.raises(ValueError, match="exceeds the certified active bandwidth"):
        material_third_enstrophy_derivative(operators, velocity_hat, 1)


def test_material_support_certification_ignores_loose_run_tolerances() -> None:
    operators = SpectralOperators(
        SpectralRunConfig(
            grid_size=14,
            viscosity=0.01,
            side_length=2.0 * math.pi,
            seed=0,
            active_bandwidth=3,
            absolute_tolerance=0.01,
            relative_tolerance=1.0e-12,
        )
    )
    support = representative_cube_support(3)
    parameters = np.random.default_rng(194).standard_normal(4 * len(support))
    velocity_hat = velocity_from_parameters(operators, support, parameters)

    assert np.max(np.abs(velocity_hat)) < operators.config.absolute_tolerance
    with pytest.raises(ValueError, match="exceeds the certified active bandwidth"):
        material_third_enstrophy_derivative(operators, velocity_hat, 1)


def test_material_third_derivative_rejects_nonfinite_input_and_output(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    config = _config()
    operators = SpectralOperators(_spectral_config(14, config))
    parameters = _canonical_parameters(operators)
    velocity_hat = velocity_from_parameters(
        operators,
        MINIMAL_REPRESENTATIVE_SUPPORT,
        parameters,
    )
    nonfinite_input = velocity_hat.copy()
    nonfinite_input[0, 1, 0, 0] = complex(math.nan, 0.0)

    with pytest.raises(ValueError, match="finite"):
        material_third_enstrophy_derivative(operators, nonfinite_input, 1)

    def nonfinite_inner_product(
        left_hat: FourierVelocityField,
        right_hat: FourierVelocityField,
    ) -> float:
        del left_hat, right_hat
        return math.nan

    monkeypatch.setattr(operators, "energy_inner_product", nonfinite_inner_product)
    with pytest.raises(ValueError, match="finite"):
        material_third_enstrophy_derivative(operators, velocity_hat, 1)


def test_material_third_derivative_rejects_projection_changes() -> None:
    config = _config()
    operators = SpectralOperators(_spectral_config(14, config))
    parameters = _canonical_parameters(operators)
    velocity_hat = velocity_from_parameters(
        operators,
        MINIMAL_REPRESENTATIVE_SUPPORT,
        parameters,
    )
    velocity_hat[:, 0, 0, 0] = 1.0

    with pytest.raises(ValueError, match="already be dealiased"):
        material_third_enstrophy_derivative(operators, velocity_hat, 1)


def test_material_evidence_uses_general_nonstationary_curvature_identity(
    persisted_report: ThetaSearchReport,
) -> None:
    curvature = persisted_report.refinements[0].curvature
    expected_q_ratio = (
        curvature.enstrophy
        * curvature.second_enstrophy_derivative
        / curvature.enstrophy_production**2
        - 2.0
    )
    expected_first_derivative = (
        curvature.second_enstrophy_derivative / curvature.enstrophy_production
        - 3.0 * curvature.enstrophy_production / curvature.enstrophy
    )
    expected_general_curvature = (
        curvature.third_enstrophy_derivative / curvature.enstrophy_production
        - (curvature.second_enstrophy_derivative / curvature.enstrophy_production) ** 2
        - 3.0 * curvature.second_enstrophy_derivative / curvature.enstrophy
        + 3.0 * (curvature.enstrophy_production / curvature.enstrophy) ** 2
    )
    invalid_stationary_shortcut = (
        curvature.third_enstrophy_derivative / curvature.enstrophy_production
        - 5.0 * curvature.second_enstrophy_derivative / curvature.enstrophy
    )

    assert curvature.q_over_production_squared == pytest.approx(expected_q_ratio)
    assert abs(curvature.first_log_saturation_derivative) > 1.0e-6
    assert curvature.first_log_saturation_derivative == pytest.approx(expected_first_derivative)
    assert curvature.second_log_saturation_derivative == pytest.approx(expected_general_curvature)
    assert curvature.second_log_saturation_derivative != pytest.approx(
        invalid_stationary_shortcut,
        abs=1.0e-6,
    )


def test_report_default_json_roundtrip_retains_all_e1_evidence(
    persisted_report: ThetaSearchReport,
) -> None:
    replay = ThetaSearchReport.model_validate_json(persisted_report.model_dump_json())

    assert replay == persisted_report
    assert replay.evidence_tier == "E1"
    assert replay.scope_label == "numerical_reconnaissance_no_proof"
    assert len(replay.candidates) == replay.total_starts


def test_live_run_searches_candidates_once(monkeypatch: pytest.MonkeyPatch) -> None:
    original_search = stationarity_module._search_candidates
    invocation_count = 0

    def counted_search(
        config: ThetaSearchConfig,
    ) -> tuple[stationarity_module.ThetaSearchCandidate, ...]:
        nonlocal invocation_count
        invocation_count += 1
        return original_search(config)

    monkeypatch.setattr(stationarity_module, "_search_candidates", counted_search)
    report = run_theta_search(
        _config().model_copy(update={"iterations": 1, "refinement_grid_sizes": (14,)})
    )

    assert invocation_count == 1
    assert report.total_starts == 2


def test_workers_two_json_validation_succeeds_inside_daemon(
    persisted_report: ThetaSearchReport,
) -> None:
    parallel_config = persisted_report.config.model_copy(update={"workers": 2})
    parallel_report = persisted_report.model_copy(update={"config": parallel_config, "workers": 2})
    process = multiprocessing.get_context("spawn").Process(
        target=_validate_search_report_json,
        args=(parallel_report.model_dump_json(),),
        daemon=True,
    )

    process.start()
    try:
        process.join(timeout=DAEMON_VALIDATION_TIMEOUT_SECONDS)
        assert not process.is_alive()
        assert process.exitcode == 0
    finally:
        if process.is_alive():
            process.terminate()
            process.join()
        process.close()


@pytest.mark.parametrize(
    ("field_name", "invalid_value", "message"),
    (
        ("total_starts", 3, "total start count"),
        ("random_starts", 2, "random start count"),
        ("canonical_starts", 2, "exactly one canonical"),
        ("refinement_grid_sizes", (14, 26), "refinement schedule"),
        ("refinements", (), "nonempty refinement"),
        ("evidence_tier", "proof", "literal_error"),
    ),
)
def test_report_json_rejects_count_schedule_and_scope_mutations(
    persisted_report: ThetaSearchReport,
    field_name: str,
    invalid_value: object,
    message: str,
) -> None:
    forged = persisted_report.model_copy(update={field_name: invalid_value})

    with pytest.raises(ValidationError, match=message):
        ThetaSearchReport.model_validate_json(forged.model_dump_json())


def test_report_json_rejects_candidate_parameter_and_fraction_mutations(
    persisted_report: ThetaSearchReport,
) -> None:
    candidate = persisted_report.candidates[0]
    malformed_parameters = candidate.model_copy(update={"parameters": candidate.parameters[:-1]})
    invalid_fraction = candidate.model_copy(update={"minimum_mode_energy_fraction": 1.1})
    coefficient_mutation = candidate.model_copy(
        update={
            "parameters": (
                candidate.parameters[1],
                candidate.parameters[0],
                *candidate.parameters[2:],
            )
        }
    )

    for malformed in (malformed_parameters, invalid_fraction, coefficient_mutation):
        candidates = (malformed, *persisted_report.candidates[1:])
        forged = persisted_report.model_copy(update={"candidates": candidates})
        with pytest.raises(ValidationError):
            ThetaSearchReport.model_validate_json(forged.model_dump_json())


def test_report_json_rejects_convergence_and_best_selection_mutations(
    persisted_report: ThetaSearchReport,
) -> None:
    candidate = persisted_report.candidates[0]
    false_convergence = candidate.model_copy(
        update={
            "family_converged": True,
            "termination_reason": SearchTermination.FAMILY_TOLERANCE,
        }
    )
    forged_candidates = (false_convergence, *persisted_report.candidates[1:])
    forged_convergence = persisted_report.model_copy(update={"candidates": forged_candidates})
    worst = min(
        persisted_report.candidates,
        key=lambda item: item.invariants.log_theta_maximum,
    )
    assert worst.invariants.log_theta_maximum < persisted_report.best.invariants.log_theta_maximum
    forged_best = persisted_report.model_copy(update={"best": worst})

    with pytest.raises(ValidationError, match="convergence flag"):
        ThetaSearchReport.model_validate_json(forged_convergence.model_dump_json())
    with pytest.raises(ValidationError, match="must maximize"):
        ThetaSearchReport.model_validate_json(forged_best.model_dump_json())


def test_report_json_rejects_forged_start_and_termination_provenance(
    persisted_report: ThetaSearchReport,
) -> None:
    best = persisted_report.best
    duplicate_candidates = tuple(
        best.model_copy(update={"start_index": start_index})
        for start_index in range(persisted_report.total_starts)
    )
    forged_starts = persisted_report.model_copy(
        update={"candidates": duplicate_candidates, "best": duplicate_candidates[0]}
    )
    forged_termination = best.model_copy(
        update={
            "iterations": 0,
            "family_converged": False,
            "termination_reason": SearchTermination.LINE_SEARCH_FAILURE,
        }
    )
    termination_candidates = tuple(
        forged_termination if candidate.start_index == best.start_index else candidate
        for candidate in persisted_report.candidates
    )
    forged_termination_report = persisted_report.model_copy(
        update={"candidates": termination_candidates, "best": forged_termination}
    )

    for forged in (forged_starts, forged_termination_report):
        with pytest.raises(ValidationError, match="configured deterministic start"):
            ThetaSearchReport.model_validate_json(forged.model_dump_json())
        with pytest.raises(ValidationError, match="configured deterministic start"):
            ThetaSearchReport.model_validate(forged.model_dump())


def test_optimizer_classifies_convergence_after_the_final_accepted_step() -> None:
    report = run_theta_search(
        ThetaSearchConfig(
            seed=19033,
            starts=1,
            iterations=20,
            workers=1,
            grid_size=14,
            viscosity=0.01,
            side_length=2.0 * math.pi,
            gradient_tolerance=0.01,
            finite_difference_step=1.0e-6,
            refinement_grid_sizes=(14,),
        )
    )
    candidate = next(item for item in report.candidates if item.start_index == 0)

    assert candidate.iterations == report.config.iterations
    assert candidate.family_stationarity_residual < report.config.gradient_tolerance
    assert candidate.family_converged
    assert candidate.termination_reason is SearchTermination.FAMILY_TOLERANCE


def test_theta_json_rejects_multiplicative_corruption_below_absolute_tolerance(
    persisted_report: ThetaSearchReport,
) -> None:
    invariants = min(
        persisted_report.candidates,
        key=lambda candidate: candidate.invariants.theta_maximum,
    ).invariants
    assert invariants.theta_maximum < stationarity_module.EVIDENCE_ABSOLUTE_TOLERANCE
    forged = invariants.model_copy(update={"theta_maximum": 1.0e-30})

    with pytest.raises(ValidationError, match="inconsistent with its logarithm"):
        ThetaRayInvariants.model_validate_json(forged.model_dump_json())


def test_report_json_rejects_coordinate_count_and_coherent_curvature_forgery(
    persisted_report: ThetaSearchReport,
) -> None:
    refinement = persisted_report.refinements[0]
    forged_stationarity = refinement.stationarity.model_copy(update={"full_coordinate_count": 247})
    count_refinement = refinement.model_copy(update={"stationarity": forged_stationarity})
    count_report = persisted_report.model_copy(update={"refinements": (count_refinement,)})

    curvature = refinement.curvature
    forged_second_derivative = 1.01 * curvature.second_enstrophy_derivative
    forged_q_ratio = (
        curvature.enstrophy * forged_second_derivative / curvature.enstrophy_production**2 - 2.0
    )
    forged_first_derivative = (
        forged_second_derivative / curvature.enstrophy_production
        - 3.0 * curvature.enstrophy_production / curvature.enstrophy
    )
    forged_second_log_derivative = (
        curvature.third_enstrophy_derivative / curvature.enstrophy_production
        - (forged_second_derivative / curvature.enstrophy_production) ** 2
        - 3.0 * forged_second_derivative / curvature.enstrophy
        + 3.0 * (curvature.enstrophy_production / curvature.enstrophy) ** 2
    )
    forged_curvature = curvature.model_copy(
        update={
            "second_enstrophy_derivative": forged_second_derivative,
            "q_over_production_squared": forged_q_ratio,
            "first_log_saturation_derivative": forged_first_derivative,
            "second_log_saturation_derivative": forged_second_log_derivative,
        }
    )
    curvature_refinement = refinement.model_copy(update={"curvature": forged_curvature})
    curvature_report = persisted_report.model_copy(update={"refinements": (curvature_refinement,)})

    with pytest.raises(ValidationError, match="wrong real coordinate count"):
        ThetaSearchReport.model_validate_json(count_report.model_dump_json())
    with pytest.raises(ValidationError, match="does not replay"):
        ThetaSearchReport.model_validate_json(curvature_report.model_dump_json())


def test_optimizer_records_line_search_failure(monkeypatch: pytest.MonkeyPatch) -> None:
    config = _config()
    monkeypatch.setattr(
        stationarity_module,
        "MINIMUM_LINE_SEARCH_STEP",
        stationarity_module.INITIAL_LINE_SEARCH_STEP * 2.0,
    )

    candidate = _optimize_start((config, 0))

    assert candidate.termination_reason is SearchTermination.LINE_SEARCH_FAILURE
    assert not candidate.family_converged
    assert candidate.iterations == 0
