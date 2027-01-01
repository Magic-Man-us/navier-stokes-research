from __future__ import annotations

import hashlib
import json
import math
import os
import subprocess
import sys
from fractions import Fraction
from functools import cache
from pathlib import Path
from unittest.mock import patch

import pytest
import test_b96_first_picard_entry_frontier as b96
from pydantic import ValidationError

import ns_persistence.experiments.b122_spacetime_resource_pilot as b157
from ns_persistence.certification.first_feedback import _canonical_digest
from ns_persistence.experiments.b122_spacetime_resource_pilot import (
    EXPECTED_CANONICAL_SMALL_GRID_STATE_DIGEST,
    EXPECTED_INITIAL_ADJOINT_PAIRING,
    EXPECTED_KERNEL_DIRECT_DIGEST,
    EXPECTED_KERNEL_FFT_DIGEST,
    EXPECTED_KERNEL_MAXIMUM_ABSOLUTE_ERROR,
    EXPECTED_KERNEL_RELATIVE_L2_ERROR,
    EXPECTED_LOCAL_IMPORT_SOURCE_PATHS,
    EXPECTED_MATHEMATICAL_DIGEST,
    EXPECTED_TERMINAL_TANGENT_PAIRING,
    B122SpacetimeResourcePilotError,
    B157B122SpacetimeResourcePilotCertificate,
    PhysicalRunResourceEstimate,
    PreallocationGateLedger,
    ResourceSnapshot,
    SmallGridKernelOracleLedger,
    SmallGridPilotConfig,
    SmallGridPilotLedger,
    _retained_signed_coordinates,
    build_b157_b122_spacetime_resource_pilot_certificate,
    capture_resource_snapshot,
    evaluate_phi_pair,
    validate_resource_snapshot,
)

type SourceLock = tuple[str, str]

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
SOURCE_LOCKS: tuple[SourceLock, ...] = (
    (
        "src/ns_persistence/experiments/b122_spacetime_resource_pilot.py",
        "d3af98e8da019205dde7e31c5880c1cefec4889a2f957dc4c2b892dc15c23a80",
    ),
    (
        "research/b157-python-design.md",
        "a178db22a1b64138b519376d9cd693f4c411aa81640fbfa13aa22d24b3be2d7e",
    ),
    (
        "research/b157-python-findings.md",
        "e90e41c92ddb5c9a87746ad0b7506e8b2497d86d34a5116b3ea034515b1f0c3c",
    ),
    (
        "research/b155-two-center-adjoint-scout-contract.md",
        "af2ff15006508ab68c5243ba0227f752353b63f44ec4dd713c32aaadf493c34e",
    ),
    (
        "research/b155-two-center-adjoint-scout-contract-review.md",
        "370c00f7e72e40c4e463993b82461405812c801ada13951642e7c304cc578377",
    ),
    (
        "research/b156-spacetime-radii-polynomial-preflight.md",
        "a78f621079993d6e75aaa845ca93f4e25f25e73e4402c3fe4be76636c0d9286b",
    ),
    (
        "proofs/b122-2d3c-linearized-shear-recenter.md",
        "37e42f9c1adbcbec7b33811a4a7759f1dfcebece94e691ce9303550981195f82",
    ),
    (
        "tests/test_b122_2d3c_linearized_shear_recenter.py",
        "ba34ddb0cfec3dfafc3574e034586028af6a2e18e6ade0eacde02c3e41a38e55",
    ),
    (
        "research/b123-v1-triangular-preflight-contract-retired.md",
        "99df1f275f38d6e6bcb6034d0bdd6152664342f3ab829cb1d69748fbe23d4ae7",
    ),
    (
        "research/b123-v1-triangular-preflight-contract-review.md",
        "986307254bc6dc102fce439dcc5d8aee003006c51ebfce9053411bb07be03cb8",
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
        "tests/test_b96_first_picard_entry_frontier.py",
        "08e9c633b140c68562ee92917704e7bd474fe273b36f8fd630bd8df2b0a8120b",
    ),
    (
        "src/ns_persistence/certification/degree_three_storage.py",
        "14b2176a0c9bd9d4eaeb3d8e29f2da6d76da7cd5c12281249e8b59cf23a8a52c",
    ),
    (
        "src/ns_persistence/certification/first_feedback.py",
        "01f9880130e88e74ab6b0a709d69dd90f86ede5a0013b1b711504793dfde80a9",
    ),
    (
        "src/ns_persistence/certification/fock_ladder_resummation.py",
        "d1297c950306fa7ba2b610c38c2eb53491f19fd84d87e72b004c87e0b0cc83fb",
    ),
    (
        "src/ns_persistence/certification/fock_residual_obstruction.py",
        "b56ce9e48869b6cd7213f3f40cc8d7f0d483a13463605899d86bd826a69e3714",
    ),
    (
        "src/ns_persistence/certification/infinite_normal_form_quartic.py",
        "3ec94b9957e57a3981669892a54e60358aeb4b1addf7007069869ec2ab9d6a72",
    ),
    (
        "src/ns_persistence/certification/reachable_fock_jet_boundary.py",
        "46106fa4b2fffa7a54331d5e9960a7b38d45859d8edf74fd9476f855a38b6dd3",
    ),
    (
        "src/ns_persistence/certification/second_feedback.py",
        "ba78c5ad9b2298eaf724e536cef85099884989c8f7f692b34ca0767c964be2b3",
    ),
    (
        "src/ns_persistence/certification/signed_energy_adjoint.py",
        "ad97ad7252dcd23514e868650e54dbee1f3b87341ce4b3d2c19741365ce66903",
    ),
    (
        "src/ns_persistence/certification/tail_allowance.py",
        "63106ebb79ec0ed8911982b7048a6db28eeb9b4702504eb6fd1d5d9b92bda793",
    ),
    (
        "src/ns_persistence/types.py",
        "6e834b200ebe584fe85f81b12c5d98ba1e7cee2c6b076e35347a47eceb65f416",
    ),
    (
        "src/ns_persistence/__init__.py",
        "3172ab29115e925501591239b3b9f0b3a3761fd9f94b9d7cfb7aee5078878cb4",
    ),
    (
        "src/ns_persistence/certification/__init__.py",
        "3c6dbc8a8e403b7bc9c77677d137c8ef51b02f4e6107d13cfdb285285a299213",
    ),
    (
        "src/ns_persistence/certification/genuinely_3d.py",
        "dde05de014b9dcd8c1a2306f3c9d278689c5d6786e4b48d39b83762b48fed422",
    ),
    (
        "src/ns_persistence/certification/intervals.py",
        "c51fe17ec80564ea2f27d89b24d138de433b0da2a0573dcc9a566bd09981b480",
    ),
    (
        "src/ns_persistence/certification/local_persistence.py",
        "0df82f9b7b814dd2484e6fdfa67523d5b173d138f3a25b388eb9e1c0b144f76e",
    ),
    (
        "src/ns_persistence/diagnostics.py",
        "02212cdc8e1c22cd93f4271aa105dff52dc4dc6cb54c0737e2913fb7bffc9e71",
    ),
    (
        "src/ns_persistence/experiments/__init__.py",
        "5384bfdb2df380b6557cc7a71d16891415bccaa87699406e236f752c6415389f",
    ),
    (
        "src/ns_persistence/lattice.py",
        "facbbaf6fe23d829ce80f0c2ba046640850fc634cb5cbf5e4ecc33f1f52a5b45",
    ),
    (
        "src/ns_persistence/mode_networks.py",
        "167aded3339fcee77788847dde2cdc7af1ea0fe37a4a42ece5b28a6a17122854",
    ),
    (
        "src/ns_persistence/models.py",
        "8e6b754384d82a19afb3028b8e3e5e6801a21019ce9d1bd6f4e7755cca302462",
    ),
    (
        "src/ns_persistence/optimizers.py",
        "12550c00b2fc2b8252915650bc9d02187e12fca10923e50ab2b6c4dda5d3eeff",
    ),
    (
        "src/ns_persistence/sparse_diagnostics.py",
        "eff3bc65d228a9ab7bebbc10144c09880280d4a83c73fdf09ac6c3047378e483",
    ),
    (
        "src/ns_persistence/spectral.py",
        "37201c33c531ca2962cc0559636c6a8c10f759a40ddbc94ba4dee75534929708",
    ),
    (
        "src/ns_persistence/triads.py",
        "e5adf901ec348bc09d5f3e117f782afc3170aaa1366d6baa22cb5e43de803911",
    ),
)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


@cache
def _certificate() -> B157B122SpacetimeResourcePilotCertificate:
    snapshots = iter((_safe_snapshot(), _safe_snapshot()))
    with patch.object(b157, "capture_resource_snapshot", side_effect=lambda: next(snapshots)):
        return build_b157_b122_spacetime_resource_pilot_certificate(
            b96._launch(),
            SmallGridPilotConfig(grid_size=6, step_count=16),
        )


def _safe_snapshot() -> ResourceSnapshot:
    return ResourceSnapshot(
        process_tree_pid_count=1,
        process_tree_pss_bytes=128 * 2**20,
        maximum_single_process_rss_bytes=160 * 2**20,
        process_tree_vm_swap_bytes=0,
        host_mem_available_bytes=64 * 2**30,
        process_tree_live_threads=1,
    )


def _json_payload(model: B157B122SpacetimeResourcePilotCertificate) -> dict[str, object]:
    payload = json.loads(model.model_dump_json())
    assert isinstance(payload, dict)
    return payload


def test_exact_source_lattice_launch_and_terminal_covector_reconstruct() -> None:
    certificate = _certificate()
    source = certificate.ledger.source
    exact = certificate.ledger.exact
    terminal = certificate.ledger.terminal

    assert source.source_lock_count == 34
    assert source.b155_contract_digest == SOURCE_LOCKS[3][1]
    assert source.b156_preflight_digest == SOURCE_LOCKS[5][1]
    assert source.upstream_bytes_rehashed_before_array_allocation
    assert source.launch_strictly_validated

    assert exact.generator_one == (-46, 9, 0)
    assert exact.generator_two == (9, 46, 0)
    assert exact.generator_dot_product == 0
    assert exact.generator_one_square == exact.generator_two_square == 2_197
    assert (exact.launch_support_count, exact.planar_support_count, exact.shear_support_count) == (
        44,
        40,
        4,
    )
    assert exact.launch_digest == (
        "090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4"
    )
    assert exact.maximum_launch_horizontal_coordinate == 754
    assert exact.planar_quadratic_support_count == 462
    assert exact.grade_oracle_output_counts == (40, 40, 40, 40)
    assert exact.shear_self_interaction_support_count == 0
    assert exact.every_launch_mode_has_integral_lattice_coordinate
    assert exact.every_launch_heat_rate_reconstructed_in_lattice_coordinates
    assert exact.launch_mean_zero and exact.launch_hermitian and exact.launch_transverse

    assert terminal.target_mode == (-338, 1_690, 0)
    assert terminal.target_lattice_coordinate == (14, 34, 0)
    assert terminal.target_heat_rate == 2_970_344
    assert terminal.positive_mode_coefficient == (
        ((Fraction(0), Fraction(-25, 52))),
        ((Fraction(0), Fraction(-5, 52))),
        ((Fraction(0), Fraction(0))),
    )
    assert terminal.negative_mode_coefficient == tuple(
        (real, -imaginary) for real, imaginary in terminal.positive_mode_coefficient
    )
    assert terminal.real_pairing_identity == "[g,u(T4)]_R=-Im u_(k0,x)(T4)"


def test_fft_mask_phi_recurrence_and_independent_kernel_oracle_reconstruct() -> None:
    certificate = _certificate()
    fft = certificate.ledger.fft
    phi = certificate.ledger.phi
    oracle = certificate.ledger.kernel_oracle

    assert fft.array_index_map == "i=a mod N; j=b mod N"
    assert fft.coefficient_to_physical == "ifftn(...,axes=(0,1),norm='forward')"
    assert fft.physical_to_coefficient == "fftn(...,axes=(0,1),norm='forward')"
    assert fft.coefficient_to_physical_exponential_sign == 1
    assert fft.physical_to_coefficient_exponential_sign == -1
    assert fft.mask_semantics == "3*abs(a)<N and 3*abs(b)<N"
    assert fft.equality_boundary_is_excluded
    assert fft.small_grid_backend == "numpy.fft diagnostic only"
    assert fft.scipy_backend_validated is False
    assert fft.backend_equivalence_claimed is False
    assert _retained_signed_coordinates(6) == (-1, 0, 1)

    assert phi.small_x_threshold == Fraction(1, 8)
    assert phi.term_indices == tuple(range(25))
    zero = evaluate_phi_pair(0.0, 0.25)
    boundary = evaluate_phi_pair(1.0, 0.125)
    large = evaluate_phi_pair(2.0, 0.125)
    assert (zero.branch, zero.term_count, zero.phi1, zero.phi2) == (
        "series-25",
        25,
        0.25,
        0.125,
    )
    assert (boundary.branch, boundary.term_count) == ("series-25", 25)
    assert (large.branch, large.term_count) == ("expm1", 0)
    assert math.isclose(large.phi1, -math.expm1(-0.25) / 2.0)
    assert math.isclose(large.phi2, (math.expm1(-0.25) + 0.25) / 0.5)

    assert oracle.ordered_mixed_terms == 2
    assert oracle.fft_nonzero_coefficient_count == oracle.direct_nonzero_coefficient_count == 6
    assert oracle.fft_output_digest == EXPECTED_KERNEL_FFT_DIGEST
    assert oracle.direct_output_digest == EXPECTED_KERNEL_DIRECT_DIGEST
    assert oracle.maximum_absolute_error == EXPECTED_KERNEL_MAXIMUM_ABSOLUTE_ERROR
    assert oracle.relative_l2_error == EXPECTED_KERNEL_RELATIVE_L2_ERROR
    assert oracle.maximum_absolute_error < oracle.acceptance_tolerance == 1.0e-12
    assert oracle.direct_coefficient_convolution_independent_of_fft
    assert oracle.rotational_sign_and_leray_projection_compared


def test_resource_estimates_and_process_tree_preallocation_gate_reconstruct() -> None:
    certificate = _certificate()
    coarse, fine = certificate.ledger.resource_estimates
    gate = certificate.ledger.preallocation
    determinism = certificate.ledger.determinism

    assert (
        coarse.grid_size,
        coarse.adjoint_grade_radius,
        coarse.plane_bytes,
        coarse.center_bytes,
        coarse.adjoint_bytes,
        coarse.center_plus_adjoint_bytes,
    ) == (2_304, 4, 84_934_656, 764_411_904, 2_293_235_712, 3_057_647_616)
    assert (
        fine.grid_size,
        fine.adjoint_grade_radius,
        fine.plane_bytes,
        fine.center_bytes,
        fine.adjoint_bytes,
        fine.center_plus_adjoint_bytes,
    ) == (3_072, 6, 150_994_944, 1_358_954_496, 5_888_802_816, 7_247_757_312)
    assert coarse.pilot_to_target_step_multiplier == fine.pilot_to_target_step_multiplier == 125
    assert coarse.workspace_bound_certified is False
    assert fine.workspace_bound_certified is False

    assert gate.larger_endpoint_process_tree_pss_bytes == max(
        gate.before.process_tree_pss_bytes, gate.after.process_tree_pss_bytes
    )
    assert gate.process_tree_vm_swap_required_bytes == 0
    assert gate.observed_resource_gate_passed
    assert gate.physical_grid_allocation_attempted is False
    assert gate.physical_grid_allocation_authorized is False
    assert gate.full_physical_pilot_requires_separate_review
    assert determinism.reduction_chunk_coefficients == 2**16
    assert determinism.dense_transpose_is_algebraic_wiring_check_only
    assert determinism.physical_matrix_free_adjoint_implemented is False


def test_synthetic_small_grid_dataflow_duality_and_truth_boundary_reconstruct() -> None:
    certificate = _certificate()
    pilot = certificate.ledger.small_grid
    truth = certificate.ledger.truth

    assert (pilot.grid_size, pilot.step_count) == (6, 16)
    assert (pilot.retained_axis_count, pilot.retained_site_count) == (3, 9)
    assert pilot.horizon == Fraction(1, 10_000)
    assert pilot.step_size == Fraction(1, 160_000)
    assert pilot.center_nonlinear_evaluation_count == 32
    assert pilot.state_real_dimension == 162
    assert pilot.dense_tangent_column_evaluation_count == 2_592
    assert pilot.final_state_digest == EXPECTED_CANONICAL_SMALL_GRID_STATE_DIGEST
    assert pilot.terminal_tangent_pairing == EXPECTED_TERMINAL_TANGENT_PAIRING
    assert pilot.initial_adjoint_pairing == EXPECTED_INITIAL_ADJOINT_PAIRING
    assert pilot.discrete_duality_absolute_defect < 2.0e-20
    assert pilot.discrete_duality_relative_defect < pilot.duality_tolerance
    assert pilot.actual_b122_rotational_kernel_used
    assert pilot.all_sixteen_ordered_defect_grade_pairs_enumerated
    assert pilot.defect_output_grades_within_minus_four_to_four
    assert pilot.synthetic_lattice_only
    assert pilot.physical_b56_state_evolved is False
    assert pilot.theorem_truth_effect == "none"

    assert truth.exact_b122_lattice_and_launch_oracles_replayed
    assert truth.terminal_covector_replayed
    assert truth.small_grid_b122_dataflow_executed
    assert truth.small_grid_discrete_duality_validated
    false_claims = (
        truth.small_grid_discrete_duality_proves_physical_adjoint_correctness,
        truth.physical_n2304_grid_allocated,
        truth.physical_n3072_grid_allocated,
        truth.scipy_ducc_backend_validated,
        truth.physical_matrix_free_adjoint_validated,
        truth.physical_b122_center_trajectory_computed,
        truth.floating_physical_target_computed,
        truth.center_trajectory_enclosed,
        truth.adjoint_trajectory_enclosed,
        truth.complete_residual_budget_proved,
        truth.endpoint_target_bound_proved,
        truth.lifespan_through_t4_proved,
        truth.uniqueness_through_t4_proved,
        truth.continuation_proved,
        truth.global_regularity_proved,
        truth.arbitrary_data_regularity_proved,
        truth.clay_solution_proved,
    )
    assert not any(false_claims)
    assert certificate.mathematical_digest == EXPECTED_MATHEMATICAL_DIGEST


def test_strict_json_boundary_and_hostile_top_level_mutations_fail_closed() -> None:
    certificate = _certificate()
    assert (
        B157B122SpacetimeResourcePilotCertificate.model_validate_json(
            certificate.model_dump_json(), strict=True
        )
        == certificate
    )

    payload = _json_payload(certificate)
    payload["mathematical_digest"] = "0" * 64
    with pytest.raises(ValidationError) as digest_error:
        B157B122SpacetimeResourcePilotCertificate.model_validate_json(
            json.dumps(payload), strict=True
        )
    assert digest_error.value.errors()[0]["loc"] == ()
    assert "mathematical digest does not reconstruct" in digest_error.value.errors()[0]["msg"]

    payload = _json_payload(certificate)
    ledger = payload["ledger"]
    assert isinstance(ledger, dict)
    source = ledger["source"]
    assert isinstance(source, dict)
    source["source_lock_count"] += 1
    with pytest.raises(ValidationError) as source_error:
        B157B122SpacetimeResourcePilotCertificate.model_validate_json(
            json.dumps(payload), strict=True
        )
    assert source_error.value.errors()[0]["loc"] == ("ledger", "source")
    assert "source attachment drifted" in source_error.value.errors()[0]["msg"]

    payload = _json_payload(certificate)
    ledger = payload["ledger"]
    assert isinstance(ledger, dict)
    exact = ledger["exact"]
    assert isinstance(exact, dict)
    exact["maximum_launch_horizontal_coordinate"] += 1
    with pytest.raises(ValidationError) as exact_error:
        B157B122SpacetimeResourcePilotCertificate.model_validate_json(
            json.dumps(payload), strict=True
        )
    assert exact_error.value.errors()[0]["loc"] == ("ledger", "exact")
    assert "lattice or convolution oracle drifted" in exact_error.value.errors()[0]["msg"]

    payload = _json_payload(certificate)
    ledger = payload["ledger"]
    assert isinstance(ledger, dict)
    truth = ledger["truth"]
    assert isinstance(truth, dict)
    truth["clay_solution_proved"] = True
    with pytest.raises(ValidationError) as truth_error:
        B157B122SpacetimeResourcePilotCertificate.model_validate_json(
            json.dumps(payload), strict=True
        )
    assert truth_error.value.errors()[0]["loc"] == (
        "ledger",
        "truth",
        "clay_solution_proved",
    )
    assert "Input should be False" in truth_error.value.errors()[0]["msg"]

    payload = _json_payload(certificate)
    ledger = payload["ledger"]
    assert isinstance(ledger, dict)
    pilot = ledger["small_grid"]
    assert isinstance(pilot, dict)
    pilot["terminal_tangent_pairing"] += 1.0
    pilot["initial_adjoint_pairing"] += 1.0
    pilot["discrete_duality_absolute_defect"] = abs(
        pilot["terminal_tangent_pairing"] - pilot["initial_adjoint_pairing"]
    )
    pilot["discrete_duality_relative_defect"] = pilot["discrete_duality_absolute_defect"] / max(
        1.0,
        abs(pilot["terminal_tangent_pairing"]),
        abs(pilot["initial_adjoint_pairing"]),
    )
    stable_ledger = json.loads(json.dumps(ledger))
    stable_ledger["preallocation"] = {
        "resource_policy": "B155 process-tree gates; runtime samples excluded from math digest"
    }
    stable_ledger["small_grid"]["elapsed_nanoseconds"] = 0
    payload["mathematical_digest"] = _canonical_digest(
        [payload["schema_version"], payload["outcome"], stable_ledger]
    )
    with pytest.raises(ValidationError) as pilot_error:
        B157B122SpacetimeResourcePilotCertificate.model_validate_json(
            json.dumps(payload), strict=True
        )
    assert pilot_error.value.errors()[0]["loc"] == ("ledger", "small_grid")
    assert "pairing scalars drifted" in pilot_error.value.errors()[0]["msg"]


def test_standalone_owning_ledgers_reject_coordinated_mutations() -> None:
    certificate = _certificate()

    oracle_json = certificate.ledger.kernel_oracle.model_dump_json()
    assert (
        SmallGridKernelOracleLedger.model_validate_json(oracle_json, strict=True)
        == certificate.ledger.kernel_oracle
    )
    oracle_payload = json.loads(oracle_json)
    oracle_payload["maximum_absolute_error"] = 0.0
    with pytest.raises(ValidationError) as absolute_error:
        SmallGridKernelOracleLedger.model_validate_json(json.dumps(oracle_payload), strict=True)
    assert absolute_error.value.errors()[0]["loc"] == ()
    assert "rotational oracle failed" in absolute_error.value.errors()[0]["msg"]

    oracle_payload = json.loads(oracle_json)
    oracle_payload["relative_l2_error"] = 0.0
    with pytest.raises(ValidationError) as relative_error:
        SmallGridKernelOracleLedger.model_validate_json(json.dumps(oracle_payload), strict=True)
    assert relative_error.value.errors()[0]["loc"] == ()
    assert "rotational oracle failed" in relative_error.value.errors()[0]["msg"]

    estimate_json = certificate.ledger.resource_estimates[0].model_dump_json()
    assert (
        PhysicalRunResourceEstimate.model_validate_json(estimate_json, strict=True)
        == certificate.ledger.resource_estimates[0]
    )
    estimate_payload = json.loads(estimate_json)
    estimate_payload["plane_bytes"] += 16
    estimate_payload["center_bytes"] = 9 * estimate_payload["plane_bytes"]
    estimate_payload["adjoint_bytes"] = 27 * estimate_payload["plane_bytes"]
    estimate_payload["center_plus_adjoint_bytes"] = (
        estimate_payload["center_bytes"] + estimate_payload["adjoint_bytes"]
    )
    with pytest.raises(ValidationError) as estimate_error:
        PhysicalRunResourceEstimate.model_validate_json(json.dumps(estimate_payload), strict=True)
    assert estimate_error.value.errors()[0]["loc"] == ()
    assert "resource arithmetic drifted" in estimate_error.value.errors()[0]["msg"]

    estimate_payload = json.loads(estimate_json)
    estimate_payload["b155_projected_pss_lower_bytes"] = 80 * 2**30
    estimate_payload["b155_projected_pss_upper_bytes"] = 75 * 2**30
    with pytest.raises(ValidationError) as ordered_range_error:
        PhysicalRunResourceEstimate.model_validate_json(json.dumps(estimate_payload), strict=True)
    assert ordered_range_error.value.errors()[0]["loc"] == ()
    assert "contract range drifted" in ordered_range_error.value.errors()[0]["msg"]

    pilot_json = certificate.ledger.small_grid.model_dump_json()
    assert SmallGridPilotLedger.model_validate_json(pilot_json, strict=True) == (
        certificate.ledger.small_grid
    )
    pilot_payload = json.loads(pilot_json)
    pilot_payload["final_state_digest"] = "0" * 64
    with pytest.raises(ValidationError) as state_error:
        SmallGridPilotLedger.model_validate_json(json.dumps(pilot_payload), strict=True)
    assert state_error.value.errors()[0]["loc"] == ()
    assert "center replay digest drifted" in state_error.value.errors()[0]["msg"]

    boundary_payload = _json_payload(certificate)
    ledger = boundary_payload["ledger"]
    assert isinstance(ledger, dict)
    preallocation = ledger["preallocation"]
    assert isinstance(preallocation, dict)
    preallocation["physical_grid_allocation_authorized"] = True
    with pytest.raises(ValidationError) as authorization_error:
        B157B122SpacetimeResourcePilotCertificate.model_validate_json(
            json.dumps(boundary_payload), strict=True
        )
    assert authorization_error.value.errors()[0]["loc"] == (
        "ledger",
        "preallocation",
        "physical_grid_allocation_authorized",
    )
    assert "Input should be False" in authorization_error.value.errors()[0]["msg"]


def test_configuration_and_launch_boundaries_fail_closed() -> None:
    canonical = SmallGridPilotConfig(grid_size=6, step_count=16)
    canonical_json = canonical.model_dump_json()
    assert SmallGridPilotConfig.model_validate_json(canonical_json, strict=True) == (
        SmallGridPilotConfig(grid_size=6, step_count=16)
    )
    with pytest.raises(ValidationError):
        SmallGridPilotConfig.model_validate_json(
            json.dumps({"grid_size": 4, "step_count": 16}), strict=True
        )
    with pytest.raises(ValidationError):
        SmallGridPilotConfig.model_validate_json(
            json.dumps({"grid_size": 64, "step_count": 16}), strict=True
        )
    with pytest.raises(ValidationError):
        SmallGridPilotConfig.model_validate_json(
            json.dumps({"grid_size": 6, "step_count": 1}), strict=True
        )

    copied_invalid = canonical.model_copy(update={"grid_size": 64})

    def forbidden_capture() -> ResourceSnapshot:
        raise AssertionError("the invalid copied config reached the resource probe")

    def forbidden_run(config: SmallGridPilotConfig) -> SmallGridPilotLedger:
        del config
        raise AssertionError("the invalid copied config reached the small-grid allocation")

    with (
        patch.object(b157, "capture_resource_snapshot", side_effect=forbidden_capture),
        patch.object(b157, "_run_small_grid", side_effect=forbidden_run),
        pytest.raises(ValidationError) as copied_config_error,
    ):
        build_b157_b122_spacetime_resource_pilot_certificate(b96._launch(), copied_invalid)
    assert copied_config_error.value.errors()[0]["loc"] == ("grid_size",)
    assert "Input should be 6" in copied_config_error.value.errors()[0]["msg"]

    launch = dict(b96._launch())
    mode = next(iter(launch))
    coefficient = launch[mode]
    launch[mode] = (
        (coefficient[0][0] + Fraction(1), coefficient[0][1]),
        coefficient[1],
        coefficient[2],
    )
    with (
        patch.object(b157, "capture_resource_snapshot", return_value=_safe_snapshot()),
        pytest.raises(B122SpacetimeResourcePilotError, match="launch digest drifted"),
    ):
        build_b157_b122_spacetime_resource_pilot_certificate(launch, canonical)


def test_phi_outputs_are_recomputed_from_inputs() -> None:
    for evaluation in (evaluate_phi_pair(0.0, 0.25), evaluate_phi_pair(2.0, 0.125)):
        evaluation_json = evaluation.model_dump_json()
        assert type(evaluation).model_validate_json(evaluation_json, strict=True) == evaluation
        for field in ("phi1", "phi2"):
            payload = json.loads(evaluation_json)
            payload[field] *= 1.01
            with pytest.raises(ValidationError) as phi_error:
                type(evaluation).model_validate_json(json.dumps(payload), strict=True)
            assert phi_error.value.errors()[0]["loc"] == ()
            assert "Phi output detached" in phi_error.value.errors()[0]["msg"]


def test_deterministic_resource_snapshots_and_live_probe_are_separate() -> None:
    safe = _safe_snapshot()
    validate_resource_snapshot(safe, phase="before-run")
    live = capture_resource_snapshot()
    validate_resource_snapshot(live, phase="live-integration")

    gate = PreallocationGateLedger(
        before=safe,
        after=safe,
        larger_endpoint_process_tree_pss_bytes=safe.process_tree_pss_bytes,
        process_tree_pss_cap_bytes=80 * 2**30,
        single_process_rss_cap_bytes=96 * 2**30,
        minimum_mem_available_bytes=16 * 2**30,
        physical_pilot_pss_stop_bytes=70 * 2**30,
        maximum_live_threads=30,
        process_tree_vm_swap_required_bytes=0,
        observed_resource_gate_passed=True,
        physical_grid_allocation_attempted=False,
        physical_grid_allocation_authorized=False,
        full_physical_pilot_requires_separate_review=True,
    )
    assert gate.larger_endpoint_process_tree_pss_bytes == safe.process_tree_pss_bytes


def test_live_builder_checks_before_and_after_the_small_allocation(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    pilot = _certificate().ledger.small_grid
    unsafe = _safe_snapshot().model_copy(update={"process_tree_pss_bytes": 80 * 2**30})
    run_called = False

    def forbidden_run(config: SmallGridPilotConfig) -> SmallGridPilotLedger:
        del config
        nonlocal run_called
        run_called = True
        return _certificate().ledger.small_grid

    monkeypatch.setattr(b157, "capture_resource_snapshot", lambda: unsafe)
    monkeypatch.setattr(b157, "_run_small_grid", forbidden_run)
    with pytest.raises(B122SpacetimeResourcePilotError, match="before-run resource gate"):
        build_b157_b122_spacetime_resource_pilot_certificate(
            b96._launch(), SmallGridPilotConfig(grid_size=6, step_count=16)
        )
    assert run_called is False

    snapshots = iter((_safe_snapshot(), unsafe))
    monkeypatch.setattr(b157, "capture_resource_snapshot", lambda: next(snapshots))
    monkeypatch.setattr(b157, "_run_small_grid", lambda config: pilot)
    with pytest.raises(B122SpacetimeResourcePilotError, match="after-run resource gate"):
        build_b157_b122_spacetime_resource_pilot_certificate(
            b96._launch(), SmallGridPilotConfig(grid_size=6, step_count=16)
        )


def test_b157_source_locks_are_complete_and_current() -> None:
    assert tuple(
        (relative, _sha256(REPOSITORY_ROOT / relative)) for relative, _ in SOURCE_LOCKS
    ) == (SOURCE_LOCKS)


def test_isolated_b157_import_manifest_is_exactly_source_locked() -> None:
    script = """
import json
import sys
from pathlib import Path

root = Path.cwd().resolve()
import ns_persistence.experiments.b122_spacetime_resource_pilot

observed = set()
for module in tuple(sys.modules.values()):
    raw_path = getattr(module, "__file__", None)
    if raw_path is None:
        continue
    path = Path(raw_path).resolve()
    try:
        relative = path.relative_to(root)
    except ValueError:
        continue
    if relative.parts[:2] == ("src", "ns_persistence") and path.suffix == ".py":
        observed.add(relative.as_posix())
sys.stdout.write(json.dumps(sorted(observed)))
"""
    environment = os.environ.copy()
    environment["PYTHONPATH"] = "src"
    completed = subprocess.run(
        [sys.executable, "-c", script],
        cwd=REPOSITORY_ROOT,
        env=environment,
        check=True,
        capture_output=True,
        text=True,
    )
    observed = frozenset(json.loads(completed.stdout))
    assert observed == EXPECTED_LOCAL_IMPORT_SOURCE_PATHS
    module_path = "src/ns_persistence/experiments/b122_spacetime_resource_pilot.py"
    locked_paths = frozenset(relative for relative, _ in SOURCE_LOCKS)
    assert EXPECTED_LOCAL_IMPORT_SOURCE_PATHS - {module_path} <= locked_paths
