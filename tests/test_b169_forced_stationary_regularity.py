from __future__ import annotations

import hashlib
from fractions import Fraction
from pathlib import Path

import pytest
from pydantic import ValidationError

from ns_persistence.certification.forced_stationary_regularity import (
    ExactRational,
    ForcedRegularityCertificate,
    build_forced_regularity_certificate,
    combined_coordinate_dual_norm_squared,
    raw_e_norm_squared,
    raw_x_norm_squared,
    wave_number_squared,
    x_coordinate_e_star_norm_squared,
    x_coordinate_x_star_norm_squared,
)

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "research" / "runs" / "b169-forced-regularity"
CERTIFICATE_PATH = EVIDENCE / "b169-forced-regularity-certificate.json"

type ArtifactPath = str
type Sha256Digest = str
type JsonText = str

EXPECTED_SHA256: dict[ArtifactPath, Sha256Digest] = {
    "proofs/b169-forced-stationary-shape-regularity.md": (
        "8e3a2a772a6278fbf41dfa69e8432f51a7a7fd4d540fe27fba7fac936cbca214"
    ),
    "src/ns_persistence/certification/forced_stationary_regularity.py": (
        "60d4e7f903ded8b4e876a8c2b74f4b21e10e3de3f657ae93c329efeee22a3cf2"
    ),
    "research/runs/b169-forced-regularity/README.md": (
        "6f6280f2f34353215208c85a1f4982f756ab01b87e76b5d4c986892add80c983"
    ),
    "research/runs/b169-forced-regularity/b169-forced-regularity-certificate.json": (
        "4dc1c6235855c7997a881968d13ddb09ae0f5396e3d1c76003f758442d17246b"
    ),
}


def _certificate_text() -> JsonText:
    return CERTIFICATE_PATH.read_text()


def _certificate() -> ForcedRegularityCertificate:
    return ForcedRegularityCertificate.model_validate_json(_certificate_text(), strict=True)


def test_b169_packet_is_strict_source_locked_and_reconstructible() -> None:
    certificate = _certificate()
    assert certificate == build_forced_regularity_certificate()
    assert {path.name for path in EVIDENCE.iterdir()} == {
        "README.md",
        "b169-forced-regularity-certificate.json",
    }
    for relative_path, expected_digest in EXPECTED_SHA256.items():
        artifact = ROOT / relative_path
        assert artifact.is_file()
        assert hashlib.sha256(artifact.read_bytes()).hexdigest() == expected_digest

    with pytest.raises(ValidationError):
        ForcedRegularityCertificate.model_validate_json(
            _certificate_text().replace(
                '"schema_version": "b169-forced-stationary-regularity-v1",',
                '"schema_version": "b169-forced-stationary-regularity-v1", "extra": 1,',
            ),
            strict=True,
        )


def test_b169_variation_factors_and_forced_prefactor_are_exact() -> None:
    variations = _certificate().variations
    assert variations.stretching_log_factor.as_fraction() == Fraction(4, 1)
    assert variations.enstrophy_log_factor.as_fraction() == Fraction(-3, 1)
    assert variations.dissipation_log_factor.as_fraction() == Fraction(-3, 1)
    assert variations.dissipation_first_variation_factor.as_fraction() == Fraction(2, 1)
    assert variations.highest_order_log_factor.as_fraction() == Fraction(-6, 1)
    assert variations.isolated_highest_order_prefactor.as_fraction() == Fraction(1, 6)
    assert (
        variations.dissipation_log_factor.as_fraction()
        * variations.dissipation_first_variation_factor.as_fraction()
        == variations.highest_order_log_factor.as_fraction()
    )
    assert (
        -variations.highest_order_log_factor.as_fraction()
        * variations.isolated_highest_order_prefactor.as_fraction()
        == Fraction(1, 1)
    )
    assert variations.cs_mixed_factor.as_fraction() == Fraction(2, 1)
    assert variations.cs_square_factor.as_fraction() == Fraction(1, 1)
    assert _certificate().bootstrap.fourier_identity.startswith("V*sum_nonzero_k")

    with pytest.raises(ValidationError):
        ExactRational.model_validate({"numerator": 2, "denominator": 12}, strict=True)


def test_b169_coordinate_norms_retain_hermitian_and_fourier_weights() -> None:
    certificate = _certificate()
    for row in (*certificate.fixed_coordinates, certificate.nonunit_coordinate_audit):
        assert row.wave_number_squared.as_fraction() == wave_number_squared(row.mode)
        assert row.raw_e_norm_squared.as_fraction() == raw_e_norm_squared(row.mode)
        assert row.raw_x_norm_squared.as_fraction() == raw_x_norm_squared(row.mode)
        assert row.x_star_norm_squared.as_fraction() == x_coordinate_x_star_norm_squared(row.mode)
        assert row.e_star_norm_squared.as_fraction() == x_coordinate_e_star_norm_squared(row.mode)

    multipliers = (Fraction(1), Fraction(2), Fraction(3), Fraction(4))
    assert combined_coordinate_dual_norm_squared(
        certificate.fixed_coordinates,
        multipliers,
        "X*",
    ) == Fraction(30, 1)
    assert combined_coordinate_dual_norm_squared(
        certificate.fixed_coordinates,
        multipliers,
        "E*",
    ) == Fraction(30, 1)
    assert combined_coordinate_dual_norm_squared(
        (certificate.nonunit_coordinate_audit,),
        (Fraction(3),),
        "X*",
    ) == Fraction(9, 1)
    assert combined_coordinate_dual_norm_squared(
        (certificate.nonunit_coordinate_audit,),
        (Fraction(3),),
        "E*",
    ) == Fraction(18, 1)


def test_b169_h3_nonunit_norm_and_noncircularity_mutations_are_rejected() -> None:
    certificate_text = _certificate_text()
    h3_false = certificate_text.replace(
        '"h3_conclusion_proved": true',
        '"h3_conclusion_proved": false',
    )
    false_nonunit_e_star_norm = certificate_text.replace(
        '"e_star_norm_squared": {"numerator": 2, "denominator": 1}\n  },\n  "multiplier": {',
        '"e_star_norm_squared": {"numerator": 1, "denominator": 1}\n  },\n  "multiplier": {',
    )
    false_nonunit_index = certificate_text.replace(
        '"nonunit_coordinate_audit": {\n    "coordinate_index": 1836',
        '"nonunit_coordinate_audit": {\n    "coordinate_index": 999',
    )
    false_fundamental_wave_number = certificate_text.replace(
        '"fundamental_wave_number": {\n      "numerator": 1,',
        '"fundamental_wave_number": {\n      "numerator": 2,',
    )
    missing_volume_factor = certificate_text.replace(
        '"fourier_identity": "V*sum_nonzero_k',
        '"fourier_identity": "sum_nonzero_k',
    )
    circular_ward = certificate_text.replace(
        '"ward_identity_used_in_lambda_bound": false',
        '"ward_identity_used_in_lambda_bound": true',
    )
    premature_translation = certificate_text.replace(
        '"translation_tangent_used_before_bootstrap": false',
        '"translation_tangent_used_before_bootstrap": true',
    )
    false_clay = certificate_text.replace(
        '"clay_problem_solved": false',
        '"clay_problem_solved": true',
    )
    for mutation in (
        h3_false,
        false_nonunit_e_star_norm,
        false_nonunit_index,
        false_fundamental_wave_number,
        missing_volume_factor,
        circular_ward,
        premature_translation,
        false_clay,
    ):
        assert mutation != certificate_text
        with pytest.raises(ValidationError):
            ForcedRegularityCertificate.model_validate_json(mutation, strict=True)


def test_b169_proof_states_density_riesz_fourier_and_hard_truth_boundary() -> None:
    proof = (ROOT / "proofs" / "b169-forced-stationary-shape-regularity.md").read_text()
    readme = (EVIDENCE / "README.md").read_text()
    combined = proof + "\n" + readme
    required_phrases = (
        "trigonometric polynomials",
        "Riesz representation",
        "coefficient by coefficient",
        "sum_(k!=0) |k|^6",
        "No translation",
        "analytic bootstrap only",
        "no constrained root",
        "no stationary point",
        "local maximum",
        "sharp constant",
        "trajectory theorem",
        "Navier--Stokes regularity",
        "Clay result",
    )
    for phrase in required_phrases:
        assert phrase.lower() in combined.lower()
