from __future__ import annotations

import math
import multiprocessing

import numpy as np
import pytest
from pydantic import ValidationError

import ns_persistence.experiments.full_bandwidth_stationarity as campaign_module
from ns_persistence.experiments.full_bandwidth_stationarity import (
    ACTIVE_PARAMETER_COUNT,
    ACTIVE_REPRESENTATIVE_SUPPORT,
    COMPLETE_PARAMETER_COUNT,
    COMPLETE_REPRESENTATIVE_SUPPORT,
    BandwidthOneCampaignConfig,
    BandwidthOneCampaignReport,
    BandwidthOneStartKind,
    _best_candidate,
    _complete_residuals,
    _enstrophy_coordinate_weights,
    _known_seed_parameters,
    _spectral_config,
    _start_schedule,
    run_bandwidth_one_campaign,
)
from ns_persistence.experiments.tangential_stationarity import (
    _log_theta_gradient,
    _ray_invariants,
    parameters_from_velocity,
    velocity_from_parameters,
)
from ns_persistence.spectral import SpectralOperators

# Numerical replay is stubbed in the child, so this bounds only spawn and validation overhead.
STUBBED_DAEMON_VALIDATION_TIMEOUT_SECONDS = 10.0


def _validate_campaign_report_json_in_daemon(
    report_json: str,
    expected_endpoints: tuple[campaign_module.BandwidthOneCandidate, ...],
    expected_refinements: tuple[campaign_module.BandwidthOneResolutionEvidence, ...],
) -> None:
    assert multiprocessing.current_process().daemon
    refinements_by_grid = {refinement.grid_size: refinement for refinement in expected_refinements}

    def sequential_replay(
        config: BandwidthOneCampaignConfig,
        requested_workers: int,
    ) -> tuple[campaign_module.BandwidthOneCandidate, ...]:
        del config
        if requested_workers != 1:
            raise AssertionError("persisted validation did not force sequential replay")
        return expected_endpoints

    def refinement_replay(
        config: BandwidthOneCampaignConfig,
        grid_size: int,
        parameters: np.ndarray[tuple[int], np.dtype[np.float64]],
    ) -> campaign_module.BandwidthOneResolutionEvidence:
        del config, parameters
        return refinements_by_grid[grid_size]

    campaign_module._search_candidates = sequential_replay
    campaign_module._resolution_evidence = refinement_replay
    BandwidthOneCampaignReport.model_validate_json(report_json)


def _config(*, iterations: int = 1) -> BandwidthOneCampaignConfig:
    return BandwidthOneCampaignConfig(
        seed=22051,
        random_starts=1,
        iterations=iterations,
        grid_size=14,
        viscosity=0.01,
        side_length=2.0 * math.pi,
        gradient_tolerance=1.0e-8,
        refinement_grid_sizes=(14, 26, 38),
    )


def _translated_parameters(
    parameters: np.ndarray[tuple[int], np.dtype[np.float64]],
    axis: int,
    distance: float,
    side_length: float,
) -> np.ndarray[tuple[int], np.dtype[np.float64]]:
    translated = parameters.copy()
    fundamental_wave_number = 2.0 * math.pi / side_length
    for mode_index, mode in enumerate(ACTIVE_REPRESENTATIVE_SUPPORT):
        phase = np.exp(1j * fundamental_wave_number * mode[axis] * distance)
        offset = 4 * mode_index
        for component_offset in (0, 2):
            coefficient = complex(
                parameters[offset + component_offset],
                parameters[offset + component_offset + 1],
            )
            translated_coefficient = coefficient * phase
            translated[offset + component_offset] = translated_coefficient.real
            translated[offset + component_offset + 1] = translated_coefficient.imag
    return translated


@pytest.fixture(scope="module")
def smoke_report() -> BandwidthOneCampaignReport:
    return run_bandwidth_one_campaign(_config())


def test_full_bandwidth_campaign_exposes_the_complete_b1_contract() -> None:
    assert len(ACTIVE_REPRESENTATIVE_SUPPORT) == 13
    assert ACTIVE_PARAMETER_COUNT == 52
    assert len(COMPLETE_REPRESENTATIVE_SUPPORT) == 62
    assert COMPLETE_PARAMETER_COUNT == 248
    assert max(abs(component) for mode in ACTIVE_REPRESENTATIVE_SUPPORT for component in mode) == 1
    assert (
        max(abs(component) for mode in COMPLETE_REPRESENTATIVE_SUPPORT for component in mode) == 2
    )


@pytest.mark.parametrize(
    ("mutation", "message"),
    (
        ({"grid_size": 6}, "search grid must be 14"),
        ({"refinement_grid_sizes": (14, 26)}, "exactly 14, 26, 38"),
        ({"active_bandwidth": 2}, "literal_error"),
    ),
)
def test_campaign_config_rejects_underresolved_or_incomplete_support_contracts(
    mutation: dict[str, object],
    message: str,
) -> None:
    payload = _config().model_dump()
    payload.update(mutation)

    with pytest.raises(ValidationError, match=message):
        BandwidthOneCampaignConfig.model_validate(payload)


def test_schedule_contains_seeded_random_and_both_embedded_known_starts() -> None:
    schedule = _start_schedule(_config())

    assert tuple(start.start_index for start in schedule) == (0, 1, 2)
    assert tuple(start.kind for start in schedule) == (
        BandwidthOneStartKind.RANDOM,
        BandwidthOneStartKind.HETEROCHIRAL_TRIAD,
        BandwidthOneStartKind.RANK_THREE_NETWORK,
    )
    assert schedule[0].random_seed == 22051
    assert schedule[1].random_seed is None
    assert schedule[2].random_seed is None


@pytest.mark.parametrize(
    "kind",
    (
        BandwidthOneStartKind.HETEROCHIRAL_TRIAD,
        BandwidthOneStartKind.RANK_THREE_NETWORK,
    ),
)
def test_embedded_known_shapes_are_unit_energy_and_positively_oriented(
    kind: BandwidthOneStartKind,
) -> None:
    config = _config()
    operators = SpectralOperators(_spectral_config(config, config.grid_size))
    parameters = _known_seed_parameters(config, kind)
    velocity_hat = velocity_from_parameters(
        operators,
        ACTIVE_REPRESENTATIVE_SUPPORT,
        parameters,
    )
    invariants = _ray_invariants(operators, velocity_hat)

    assert parameters.shape == (ACTIVE_PARAMETER_COUNT,)
    assert float(np.dot(parameters, parameters)) == pytest.approx(1.0, abs=2.0e-15)
    assert 0.5 * operators.energy_inner_product(velocity_hat, velocity_hat) == pytest.approx(
        1.0,
        abs=2.0e-15,
    )
    assert invariants.stretching_cubic > 0.0


def test_complete_analytic_first_variation_matches_independent_coordinate_differences() -> None:
    config = _config()
    operators = SpectralOperators(_spectral_config(config, config.grid_size))
    parameters = _known_seed_parameters(config, BandwidthOneStartKind.RANK_THREE_NETWORK)
    velocity_hat = velocity_from_parameters(
        operators,
        ACTIVE_REPRESENTATIVE_SUPPORT,
        parameters,
    )
    complete_parameters = parameters_from_velocity(
        operators,
        COMPLETE_REPRESENTATIVE_SUPPORT,
        velocity_hat,
    )
    analytic = _log_theta_gradient(
        operators,
        COMPLETE_REPRESENTATIVE_SUPPORT,
        velocity_hat,
    )
    finite_difference_step = 1.0e-6
    coordinate_indices = (
        4 * COMPLETE_REPRESENTATIVE_SUPPORT.index((1, 1, 0)) + 1,
        4 * COMPLETE_REPRESENTATIVE_SUPPORT.index((2, 1, 0)) + 3,
    )

    for coordinate_index in coordinate_indices:
        direction = np.zeros(COMPLETE_PARAMETER_COUNT, dtype=np.float64)
        direction[coordinate_index] = 1.0
        plus = velocity_from_parameters(
            operators,
            COMPLETE_REPRESENTATIVE_SUPPORT,
            complete_parameters + finite_difference_step * direction,
        )
        minus = velocity_from_parameters(
            operators,
            COMPLETE_REPRESENTATIVE_SUPPORT,
            complete_parameters - finite_difference_step * direction,
        )
        finite_difference = (
            _ray_invariants(operators, plus).log_theta_maximum
            - _ray_invariants(operators, minus).log_theta_maximum
        ) / (2.0 * finite_difference_step)

        assert analytic[coordinate_index] == pytest.approx(finite_difference, abs=5.0e-9)


def test_complete_residual_records_raw_quotient_inner_outer_and_ward_evidence() -> None:
    config = _config()
    operators = SpectralOperators(_spectral_config(config, config.grid_size))
    parameters = _known_seed_parameters(config, BandwidthOneStartKind.RANK_THREE_NETWORK)

    residuals = _complete_residuals(operators, parameters)

    assert residuals.active_mode_count == 13
    assert residuals.active_coordinate_count == 52
    assert residuals.complete_mode_count == 62
    assert residuals.complete_coordinate_count == 248
    assert residuals.shape_invariants.kinetic_energy == pytest.approx(1.0, abs=2.0e-15)
    assert residuals.shape_invariants.kinetic_energy_absolute_error < 2.0e-15
    assert residuals.shape_invariants.divergence_maximum_absolute < 2.0e-15
    assert residuals.shape_invariants.hermitian_maximum_absolute_error < 2.0e-15
    assert residuals.shape_invariants.mean_mode_maximum_absolute == 0.0
    assert residuals.ward_defects.maximum_absolute < 3.0e-14
    assert residuals.restricted_quotient_residual == pytest.approx(
        residuals.quotient_inner_residual,
        abs=1.0e-13,
    )
    assert residuals.complete_raw_dual_enstrophy_residual == pytest.approx(
        math.hypot(residuals.raw_inner_residual, residuals.raw_outer_residual),
        abs=1.0e-13,
    )
    assert residuals.complete_quotient_dual_enstrophy_residual == pytest.approx(
        math.hypot(residuals.quotient_inner_residual, residuals.quotient_outer_residual),
        abs=1.0e-13,
    )
    assert residuals.quotient_outer_residual > 1.0
    assert residuals.weighted_maximum_coordinate.region == "outer"
    assert residuals.weighted_maximum_coordinate.mode == (2, 1, 0)


def test_dual_enstrophy_weights_include_the_physical_wave_number() -> None:
    config = _config().model_copy(update={"side_length": 4.0 * math.pi})
    operators = SpectralOperators(_spectral_config(config, config.grid_size))

    weights = _enstrophy_coordinate_weights(operators, ((1, 0, 0), (1, 1, 0)))

    assert tuple(weights[:4]) == pytest.approx((1.0 / math.sqrt(2.0),) * 4)
    assert tuple(weights[4:]) == pytest.approx((1.0,) * 4)


def test_raw_translation_ward_defect_uses_the_physical_generator() -> None:
    config = _config().model_copy(update={"side_length": 4.0 * math.pi})
    operators = SpectralOperators(_spectral_config(config, config.grid_size))
    parameters = np.random.default_rng(57).standard_normal(ACTIVE_PARAMETER_COUNT)
    parameters /= np.linalg.norm(parameters)
    gradient = np.linspace(-2.0, 3.0, ACTIVE_PARAMETER_COUNT, dtype=np.float64)
    step = 1.0e-6

    defects = campaign_module._ward_defects(
        operators,
        ACTIVE_REPRESENTATIVE_SUPPORT,
        parameters,
        gradient,
    )
    plus = _translated_parameters(parameters, 0, step, config.side_length)
    minus = _translated_parameters(parameters, 0, -step, config.side_length)
    centered_difference = float(np.dot(gradient, plus - minus) / (2.0 * step))

    assert defects.translations[0] == pytest.approx(centered_difference, abs=2.0e-10)


def test_workers_are_explicitly_unauthenticated_execution_metadata(
    smoke_report: BandwidthOneCampaignReport,
) -> None:
    assert "workers" not in BandwidthOneCampaignConfig.model_fields
    assert smoke_report.execution_metadata.requested_workers == 1
    assert (
        smoke_report.execution_metadata.trust_label
        == "unauthenticated_requested_execution_metadata"
    )


def test_cli_help_warns_that_bulk_json_replay_is_sequential() -> None:
    help_text = campaign_module._argument_parser().format_help()

    assert "intentionally sequential" in help_text
    assert "79 minutes" in help_text


def test_smoke_campaign_retains_one_endpoint_per_start_and_selects_by_complete_residual(
    smoke_report: BandwidthOneCampaignReport,
) -> None:
    report = smoke_report
    expected_best = min(
        report.endpoints,
        key=lambda candidate: (
            candidate.residuals.complete_quotient_dual_enstrophy_residual,
            candidate.start.start_index,
        ),
    )

    assert report.evidence_tier == "E1"
    assert report.scope_label == "numerical_no_proof"
    assert report.residual_metric == "complete_quotient_dual_enstrophy_l2"
    assert report.known_starts == 2
    assert report.random_starts == 1
    assert report.total_starts == 3
    assert tuple(candidate.start for candidate in report.endpoints) == _start_schedule(
        report.config
    )
    assert report.best == expected_best
    assert tuple(evidence.grid_size for evidence in report.refinements) == (14, 26, 38)
    assert (
        max(evidence.log_theta_maximum for evidence in report.refinements)
        - min(evidence.log_theta_maximum for evidence in report.refinements)
        < 2.0e-12
    )
    assert (
        max(
            evidence.residuals.complete_quotient_dual_enstrophy_residual
            for evidence in report.refinements
        )
        - min(
            evidence.residuals.complete_quotient_dual_enstrophy_residual
            for evidence in report.refinements
        )
        < 2.0e-11
    )


def test_best_selection_ignores_log_theta_when_complete_residual_is_worse(
    smoke_report: BandwidthOneCampaignReport,
) -> None:
    worst_residual = max(
        smoke_report.endpoints,
        key=lambda candidate: candidate.residuals.complete_quotient_dual_enstrophy_residual,
    ).model_copy(update={"log_theta_maximum": 1.0e6})
    best_residual = smoke_report.best.model_copy(update={"log_theta_maximum": -1.0e6})

    assert _best_candidate((worst_residual, best_residual)) == best_residual


def test_persisted_report_json_roundtrip_replays_all_e1_endpoints(
    smoke_report: BandwidthOneCampaignReport,
) -> None:
    replay = BandwidthOneCampaignReport.model_validate_json(smoke_report.model_dump_json())

    assert replay == smoke_report
    assert len(replay.endpoints) == replay.total_starts


def test_invalid_structure_fails_before_any_numerical_replay(
    smoke_report: BandwidthOneCampaignReport,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def forbidden_search(
        config: BandwidthOneCampaignConfig,
        requested_workers: int,
    ) -> tuple[campaign_module.BandwidthOneCandidate, ...]:
        del config, requested_workers
        raise AssertionError("candidate replay ran before structural validation")

    def forbidden_refinement(
        config: BandwidthOneCampaignConfig,
        grid_size: int,
        parameters: np.ndarray[tuple[int], np.dtype[np.float64]],
    ) -> campaign_module.BandwidthOneResolutionEvidence:
        del config, grid_size, parameters
        raise AssertionError("refinement replay ran before structural validation")

    monkeypatch.setattr(campaign_module, "_search_candidates", forbidden_search)
    monkeypatch.setattr(campaign_module, "_resolution_evidence", forbidden_refinement)
    reversed_endpoints = tuple(reversed(smoke_report.endpoints))
    invalid_execution_metadata = smoke_report.execution_metadata.model_copy(
        update={"trust_label": "authenticated_scientific_provenance"}
    )
    invalid_reports = (
        (
            smoke_report.model_copy(update={"active_support": smoke_report.active_support[:-1]}),
            "bandwidth-one representative support",
        ),
        (
            smoke_report.model_copy(update={"total_starts": smoke_report.total_starts + 1}),
            "total must equal",
        ),
        (
            smoke_report.model_copy(update={"endpoints": reversed_endpoints}),
            "configured start schedule",
        ),
        (
            smoke_report.model_copy(
                update={"refinements": tuple(reversed(smoke_report.refinements))}
            ),
            "refinement schedule",
        ),
        (
            smoke_report.model_copy(update={"execution_metadata": invalid_execution_metadata}),
            "literal_error",
        ),
    )

    for invalid_report, message in invalid_reports:
        with pytest.raises(ValidationError, match=message):
            BandwidthOneCampaignReport.model_validate(invalid_report.model_dump())


def test_live_run_uses_trusted_candidates_without_repeating_search(
    smoke_report: BandwidthOneCampaignReport,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    search_invocations = 0
    refinement_invocations = 0
    refinements_by_grid = {
        refinement.grid_size: refinement for refinement in smoke_report.refinements
    }

    def counted_search(
        config: BandwidthOneCampaignConfig,
        requested_workers: int,
    ) -> tuple[campaign_module.BandwidthOneCandidate, ...]:
        nonlocal search_invocations
        search_invocations += 1
        assert config == smoke_report.config
        assert requested_workers == 1
        return smoke_report.endpoints

    def counted_refinement(
        config: BandwidthOneCampaignConfig,
        grid_size: int,
        parameters: np.ndarray[tuple[int], np.dtype[np.float64]],
    ) -> campaign_module.BandwidthOneResolutionEvidence:
        nonlocal refinement_invocations
        refinement_invocations += 1
        assert config == smoke_report.config
        assert tuple(parameters) == smoke_report.best.parameters
        return refinements_by_grid[grid_size]

    monkeypatch.setattr(campaign_module, "_search_candidates", counted_search)
    monkeypatch.setattr(campaign_module, "_resolution_evidence", counted_refinement)

    replay = run_bandwidth_one_campaign(smoke_report.config)

    assert replay == smoke_report
    assert search_invocations == 1
    assert refinement_invocations == 3


def test_workers_two_json_validation_uses_a_stubbed_sequential_daemon_probe(
    smoke_report: BandwidthOneCampaignReport,
) -> None:
    parallel_execution = smoke_report.execution_metadata.model_copy(update={"requested_workers": 2})
    parallel_report = smoke_report.model_copy(update={"execution_metadata": parallel_execution})
    process = multiprocessing.get_context("spawn").Process(
        target=_validate_campaign_report_json_in_daemon,
        args=(
            parallel_report.model_dump_json(),
            smoke_report.endpoints,
            smoke_report.refinements,
        ),
        daemon=True,
    )

    process.start()
    try:
        process.join(timeout=STUBBED_DAEMON_VALIDATION_TIMEOUT_SECONDS)
        assert not process.is_alive()
        assert process.exitcode == 0
    finally:
        if process.is_alive():
            process.terminate()
            process.join()
        process.close()


def test_persisted_report_rejects_candidate_duplication(
    smoke_report: BandwidthOneCampaignReport,
) -> None:
    source = smoke_report.best
    duplicated = tuple(
        source.model_copy(update={"start": endpoint.start}) for endpoint in smoke_report.endpoints
    )
    forged = smoke_report.model_copy(update={"endpoints": duplicated, "best": duplicated[0]})

    with pytest.raises(ValidationError, match="do not replay"):
        BandwidthOneCampaignReport.model_validate_json(forged.model_dump_json())


def test_persisted_report_rejects_kinetic_energy_evidence_mutation(
    smoke_report: BandwidthOneCampaignReport,
) -> None:
    source = smoke_report.endpoints[0]
    invariants = source.residuals.shape_invariants
    forged_invariants = invariants.model_copy(
        update={
            "kinetic_energy": invariants.kinetic_energy + 1.0e-10,
            "kinetic_energy_absolute_error": invariants.kinetic_energy_absolute_error + 1.0e-10,
        }
    )
    forged_residuals = source.residuals.model_copy(update={"shape_invariants": forged_invariants})
    forged_candidate = source.model_copy(update={"residuals": forged_residuals})
    forged = smoke_report.model_copy(
        update={
            "endpoints": (forged_candidate, *smoke_report.endpoints[1:]),
        }
    )

    with pytest.raises(ValidationError, match="shape normalization"):
        BandwidthOneCampaignReport.model_validate_json(forged.model_dump_json())


def test_worker_mutation_remains_unauthenticated_and_does_not_change_scientific_evidence(
    smoke_report: BandwidthOneCampaignReport,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def sequential_replay(
        config: BandwidthOneCampaignConfig,
        requested_workers: int,
    ) -> tuple[campaign_module.BandwidthOneCandidate, ...]:
        assert config == smoke_report.config
        assert requested_workers == 1
        return smoke_report.endpoints

    refinements_by_grid = {
        refinement.grid_size: refinement for refinement in smoke_report.refinements
    }

    def refinement_replay(
        config: BandwidthOneCampaignConfig,
        grid_size: int,
        parameters: np.ndarray[tuple[int], np.dtype[np.float64]],
    ) -> campaign_module.BandwidthOneResolutionEvidence:
        assert config == smoke_report.config
        assert tuple(parameters) == smoke_report.best.parameters
        return refinements_by_grid[grid_size]

    monkeypatch.setattr(campaign_module, "_search_candidates", sequential_replay)
    monkeypatch.setattr(campaign_module, "_resolution_evidence", refinement_replay)
    mutated_execution = smoke_report.execution_metadata.model_copy(update={"requested_workers": 32})
    forged = smoke_report.model_copy(update={"execution_metadata": mutated_execution})

    replay = BandwidthOneCampaignReport.model_validate_json(forged.model_dump_json())

    assert replay.config == smoke_report.config
    assert replay.endpoints == smoke_report.endpoints
    assert replay.execution_metadata.requested_workers == 32
    assert replay.execution_metadata.trust_label.startswith("unauthenticated")


def test_cli_parser_exposes_the_bounded_bulk_campaign_controls() -> None:
    namespace = campaign_module._argument_parser().parse_args(
        [
            "--seed",
            "9",
            "--random-starts",
            "126",
            "--iterations",
            "240",
            "--workers",
            "32",
        ]
    )

    assert namespace.seed == 9
    assert namespace.random_starts == 126
    assert namespace.iterations == 240
    assert namespace.requested_workers == 32
