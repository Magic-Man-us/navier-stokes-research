from __future__ import annotations

import hashlib

import numpy as np
import pytest
from pydantic import ValidationError

from ns_persistence.certification import b250_exact_trial_injectivity as b250

type GaussianInteger = tuple[int, int]
type GaussianMatrix = list[list[GaussianInteger]]


def _multiply(
    left: GaussianInteger,
    right: GaussianInteger,
    prime: int,
) -> GaussianInteger:
    return (
        (left[0] * right[0] - left[1] * right[1]) % prime,
        (left[0] * right[1] + left[1] * right[0]) % prime,
    )


def _inverse(value: GaussianInteger, prime: int) -> GaussianInteger:
    inverse_norm = pow(
        (value[0] * value[0] + value[1] * value[1]) % prime,
        -1,
        prime,
    )
    return value[0] * inverse_norm % prime, -value[1] * inverse_norm % prime


def _scalar_determinant(matrix: GaussianMatrix, prime: int) -> GaussianInteger:
    order = len(matrix)
    determinant = (1, 0)
    sign = 1
    for column in range(order):
        pivot_row = next(row for row in range(column, order) if matrix[row][column] != (0, 0))
        if pivot_row != column:
            matrix[column], matrix[pivot_row] = matrix[pivot_row], matrix[column]
            sign = -sign
        pivot = matrix[column][column]
        determinant = _multiply(determinant, pivot, prime)
        inverse_pivot = _inverse(pivot, prime)
        for row in range(column + 1, order):
            factor = _multiply(matrix[row][column], inverse_pivot, prime)
            for tail_column in range(column, order):
                product = _multiply(factor, matrix[column][tail_column], prime)
                current = matrix[row][tail_column]
                matrix[row][tail_column] = (
                    (current[0] - product[0]) % prime,
                    (current[1] - product[1]) % prime,
                )
    if sign < 0:
        return -determinant[0] % prime, -determinant[1] % prime
    return determinant


def _independent_cleared_matrix(prime: int) -> GaussianMatrix:
    with np.load(b250.B249_ARCHIVE_PATH, allow_pickle=False) as archive:
        quantized = np.asarray(archive["quantized"])[np.asarray(b250.SELECTED_ROWS)]
        exponent_blocks = np.asarray(archive["scale_exponents"])
    exponent_rows = exponent_blocks[np.asarray(b250.SELECTED_ROWS) // b250.BLOCK_ROWS]
    shifts = np.maximum(0, -exponent_rows.min(axis=0))
    cleared = exponent_rows + shifts[None, :]
    return [
        [
            (
                int(quantized[row, column, 0]) * pow(2, int(cleared[row, column]), prime) % prime,
                int(quantized[row, column, 1]) * pow(2, int(cleared[row, column]), prime) % prime,
            )
            for column in range(b250.MINOR_ORDER)
        ]
        for row in range(b250.MINOR_ORDER)
    ]


def test_persisted_report_reconstructs_exactly() -> None:
    built = b250.build_b250_exact_trial_injectivity()
    persisted = b250.B250ExactTrialInjectivityReport.model_validate_json(
        b250.REPORT_PATH.read_text(encoding="utf-8"),
        strict=True,
    )

    assert persisted == built
    assert persisted.verdict == "EXACT_DYADIC_TRIAL_COERCIVE"
    assert persisted.payload_sha256 == (
        "6d1eb6934adad9b50449566cbd5c1ebad5e69e081afc3c714796cb48c32e9336"
    )
    assert hashlib.sha256(b250.REPORT_PATH.read_bytes()).hexdigest() == (
        "4199cd56bb3247333b1b09afa875eeb8921df0ee13ce555143223ff0d11a71ef"
    )


def test_b249_dependencies_and_proof_are_sealed() -> None:
    dependencies = b250.build_b250_exact_trial_injectivity().payload.dependencies

    assert dependencies.b249_source_sha256 == (
        "028ec5822816872bd7bc8c043972b931e213ac08f22e58da69be320cb4057d8f"
    )
    assert dependencies.b249_report_sha256 == (
        "c893025206979477cd84454f7dd56cc6eb64c8b5f505a2d2f6b40923b278a043"
    )
    assert dependencies.b249_payload_sha256 == (
        "071608afcd7bf06769b0564da2d65c98f75dc32425860ab3b3425711db02d1b7"
    )
    assert dependencies.b249_archive_sha256 == (
        "cd70fe32b4c502ef2d0e1c75cd283c7f8ce9dfc70c4eeb80f609c01341c97688"
    )
    assert dependencies.proof_sha256 == (
        "e787429616854d3534d72deba1b66408a81b0b82886f3aa4310fd5b3384a52f1"
    )


def test_selected_minor_and_denominator_clearing_reconstruct() -> None:
    minor = b250.build_b250_exact_trial_injectivity().payload.minor

    assert len(minor.row_indices) == 153
    assert minor.row_indices_sha256 == (
        "02d5ec8ef7bf2c5824536ab03ce27d707c2c330fb52c56b723c67019451eb379"
    )
    assert minor.selected_modes_sha256 == (
        "096ac54bb9997895bd8356604caceae6455183c7fab411d1b1ab4fc5d04efbd0"
    )
    assert minor.selected_quantized_sha256 == (
        "00c9c34f87e37b0f9ea5c4006670ab14b14b7a64209c72586866e2874eff52a2"
    )
    assert minor.selected_exponents_sha256 == (
        "0cd6f74a2e02ce24c638da145d75cabf2fd40874a81567133e4e328bf116ed01"
    )
    assert minor.clearing_shifts_sha256 == (
        "70c17f190dda44f74522b112a9f76cb9cd89211ad644d8df2a61b11acea46df0"
    )
    assert minor.cleared_exponents_sha256 == (
        "5ce600c0e9b31797e9739a3af93489d95adc36a1ff6ce8680d9b25147b973ecd"
    )
    assert minor.exact_minor_sha256 == (
        "6df453aafb739edc681a1692b427ba26775bf585351e06529bf8935bd32a7198"
    )
    assert minor.archive_selection_sha256 == (
        "3f38534a6200f77a300021cdc22b030316133104725fd97e6c51312f741b3d26"
    )
    assert minor.clearing_shift_sum == 5985
    assert minor.minimum_cleared_exponent == 0
    assert minor.maximum_cleared_exponent == 59


@pytest.mark.parametrize(
    ("prime", "expected"),
    (
        (65_519, (34_161, 421)),
        (65_479, (2_872, 32_696)),
        (99_991, (398, 32_920)),
    ),
)
def test_independent_scalar_elimination_reproduces_determinant(
    prime: int,
    expected: GaussianInteger,
) -> None:
    assert _scalar_determinant(_independent_cleared_matrix(prime), prime) == expected


def test_four_basis_grams_are_exact_and_canonically_frozen() -> None:
    exact = b250.build_b250_exact_trial_injectivity().payload.exact_grams

    assert exact.no_product_or_partial_sum_overflow_proved
    assert exact.theoretical_complex_block_bound == 4_917_567_943_581_990_912
    assert exact.theoretical_complex_block_bound < exact.signed_int64_maximum
    assert exact.gram_zero.canonical_sha256 == (
        "769b9265eaccffc9aab80dd5cbfd4b3eafc0ea911fe35d22b8633c59c7710d09"
    )
    assert exact.gram_n.canonical_sha256 == (
        "72170439b19630e5587495ef57b2deca19b0d24101e0501d906f7cb4ff0be52d"
    )
    assert exact.gram_m.canonical_sha256 == (
        "cce7db0c65395cef4b78b447748c452a7b444f0d49e4a8b599a2a9a20d522c1a"
    )
    assert exact.gram_diffusion.canonical_sha256 == (
        "f4d9e41ebfd42a2157d78f7f8bafbe8200232efe9c131923a0271c9aed2e4e8c"
    )
    assert exact.combined_canonical_sha256 == (
        "22bd48c7c3ef3c2b60fdaaf00500d80675e0da4c869e233efd19c625110a4d33"
    )
    assert exact.direct_diffusion_replay_matches_identity
    assert exact.gram_zero.map_norm_upper_numerator_over_2p64 == (
        11_548_624_847_419_943_215_306_114
    )
    assert exact.gram_n.map_norm_upper_numerator_over_2p64 == (245_068_159_919_026_054_927_061_423)
    assert exact.gram_m.map_norm_upper_numerator_over_2p64 == (354_489_514_289_563_105_080_003_604)
    assert exact.gram_diffusion.map_norm_upper_numerator_over_2p64 == (
        428_367_838_872_297_201_049_456_266
    )


def test_exact_dyadic_congruence_proves_quantitative_coercivity() -> None:
    payload = b250.build_b250_exact_trial_injectivity().payload
    preconditioner = payload.preconditioner
    coercivity = payload.coercivity

    assert preconditioner.file_sha256 == (
        "97f7b50bed70ba01a19cafc408021b18482d1b14f65db4957a599e6ba11ac972"
    )
    assert preconditioner.raw_sha256 == (
        "d7a9938d3375198af57a8e7a99152527aca4fb979212a433e384eedae6a2a5f2"
    )
    assert not preconditioner.eigensolver_used_in_certificate_replay
    assert coercivity.congruence_gershgorin_lower_numerator == (
        17_111_592_783_167_941_954_347_941_144_978_797_875_555_805_246_539_583_500_703_585_424
    )
    assert coercivity.preconditioner_norm_upper_numerator == 18_446_744_540_326_797_869
    assert coercivity.certified_integer_floor == 21_808_271
    assert coercivity.floor_comparison_margin > 0
    assert coercivity.gram_diffusion_positive_definite
    assert coercivity.preconditioner_invertible
    assert coercivity.exact_quantitative_coercivity_proved


def test_exact_injectivity_theorem_and_scope_boundary() -> None:
    payload = b250.build_b250_exact_trial_injectivity().payload

    assert payload.theorem.one_nonzero_modular_determinant_suffices
    assert payload.theorem.exact_trial_injective
    assert payload.theorem.complex_column_rank == 153
    assert payload.theorem.gaussian_rational_column_rank == 153
    assert payload.theorem.rational_realification_rank == 306
    assert payload.truth.exact_trial_injectivity_proved
    assert payload.truth.quantitative_weighted_gram_lower_bound_proved
    assert payload.truth.basis_grams_exact
    assert payload.truth.exact_basis_norm_upper_bounds_proved
    assert not payload.truth.finite_head_action_gram_directed
    assert not payload.truth.exact_current_profile_lower_matrix_positive
    assert not payload.truth.current_adjoint_kernel_decided
    assert not payload.truth.external_source_compatibility_decided
    assert not payload.truth.stationary_root_constructed
    assert not payload.truth.trajectory_controlled
    assert not payload.truth.navier_stokes_regularity_proved
    assert not payload.truth.clay_problem_solved
    assert not payload.truth.literature_novelty_claimed


def test_report_rejects_dependency_minor_and_witness_tampering() -> None:
    report = b250.build_b250_exact_trial_injectivity()

    dependency_tampered = report.model_dump()
    dependency_tampered["payload"]["dependencies"]["b249_source_sha256"] = "0" * 64
    with pytest.raises(ValidationError, match="sealed dependency identities drifted"):
        b250.B250ExactTrialInjectivityReport.model_validate(dependency_tampered, strict=True)

    minor_tampered = report.model_dump()
    minor_tampered["payload"]["minor"]["clearing_shift_sum"] = 5984
    with pytest.raises(ValidationError):
        b250.B250ExactTrialInjectivityReport.model_validate(minor_tampered, strict=True)

    witness_tampered = report.model_dump()
    witness_tampered["payload"]["witnesses"][0]["determinant"] = (34_160, 421)
    with pytest.raises(ValidationError):
        b250.B250ExactTrialInjectivityReport.model_validate(witness_tampered, strict=True)


def test_strict_schema_rejects_missing_and_extra_fields() -> None:
    report = b250.build_b250_exact_trial_injectivity()
    missing = report.model_dump()
    missing.pop("verdict")
    with pytest.raises(ValidationError):
        b250.B250ExactTrialInjectivityReport.model_validate(missing, strict=True)

    extra = report.model_dump()
    extra["claim"] = "directed Gram positivity"
    with pytest.raises(ValidationError):
        b250.B250ExactTrialInjectivityReport.model_validate(extra, strict=True)
