from __future__ import annotations

import hashlib
import os
import shutil
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np
import pytest
from pydantic import TypeAdapter, ValidationError

from ns_persistence.certification import absolute_helicity_centered_action_no_go as b199

type JsonObject = dict[str, object]

JSON_OBJECT_ADAPTER: TypeAdapter[JsonObject] = TypeAdapter(JsonObject)
ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "src/ns_persistence/certification/absolute_helicity_centered_action_no_go.py"
PROOF = ROOT / "proofs/b199-absolute-helicity-centered-action-no-go.md"
RESEARCH = ROOT / "research/b199-absolute-helicity-centered-action-no-go.md"
EVIDENCE = ROOT / "research/runs/b199-absolute-helicity-centered-action-no-go"
EVIDENCE_README = EVIDENCE / "README.md"
CERTIFICATE = EVIDENCE / "b199-certificate.json"
SUMMARY = EVIDENCE / "b199-summary.json"
EXPECTED_MATHEMATICAL_SHA256 = "3a2c44bfb3d310e11f002876f61c3a80b653084c0c861b130d1742e6520de675"
MATHEMATICAL_SECTION_NAMES = (
    "parseval",
    "triad",
    "moments",
    "absolute_helicity",
    "fisher_action",
    "doubling_toll",
    "truth",
)


def _certificate() -> b199.B199AbsoluteHelicityCenteredActionCertificate:
    return b199.build_b199_absolute_helicity_centered_action_no_go()


def _certificate_payload() -> JsonObject:
    return JSON_OBJECT_ADAPTER.validate_json(CERTIFICATE.read_text())


def _summary_payload() -> JsonObject:
    return JSON_OBJECT_ADAPTER.validate_json(SUMMARY.read_text())


def _section(payload: JsonObject, name: str) -> JsonObject:
    value = payload[name]
    assert isinstance(value, dict)
    return value


def _resign_raw_mathematics(payload: JsonObject) -> None:
    mathematical_payload = {name: payload[name] for name in MATHEMATICAL_SECTION_NAMES}
    payload["mathematical_sha256"] = hashlib.sha256(
        JSON_OBJECT_ADAPTER.dump_json(mathematical_payload)
    ).hexdigest()


def _validate_certificate(
    payload: JsonObject,
) -> b199.B199AbsoluteHelicityCenteredActionCertificate:
    return b199.B199AbsoluteHelicityCenteredActionCertificate.model_validate_json(
        JSON_OBJECT_ADAPTER.dump_json(payload), strict=True
    )


def test_exact_triad_convolution_reconstructs_centered_moments() -> None:
    assert b199.exact_centered_values() == (
        Fraction(1_138),
        Fraction(43_076),
        Fraction(912_164),
        Fraction(81_216, 25),
        Fraction(562_752, 5),
    )
    certificate = _certificate()

    assert certificate.moments.x.as_fraction() == Fraction(10_769, 569)
    assert certificate.moments.beta.as_fraction() == Fraction(20_731, 979)
    assert certificate.moments.variance.as_fraction() == Fraction(1_253_088, 557_051)
    assert certificate.moments.centered_transfer.as_fraction() == Fraction(363_207_168, 153_189_025)
    assert certificate.triad.nonlinear_pair_sum_mode_count == 19
    assert certificate.triad.nonlinear_nonzero_output_mode_count == 12
    assert certificate.triad.full_pair_sum_support_retained_for_norms


def test_exact_absolute_helicity_tuning_has_positive_log_x_rate() -> None:
    assert b199.exact_absolute_helicity_values() == (
        Fraction(2_772, 5),
        Fraction(20_096, 25),
        Fraction(9_732),
    )
    certificate = _certificate().absolute_helicity

    assert certificate.tuned_amplitude_over_viscosity.as_fraction() == Fraction(60_825, 2_512)
    assert certificate.log_x_rate_over_viscosity.as_fraction() == Fraction(
        50_902_024_032, 962_027_077
    )
    assert certificate.log_x_rate_over_viscosity.as_fraction() > 0
    assert certificate.strict_log_x_growth


def test_full_nonlinear_support_is_required_for_centered_action_and_fisher_bound() -> None:
    certificate = _certificate().fisher_action

    assert b199.exact_centered_action() == Fraction(33_748_603_978, 2_179_113_880_625)
    assert b199.exact_centered_action() != Fraction(13_213_086_149, 2_179_113_880_625)
    assert b199.exact_fisher_action() == Fraction(96_547_015_657_472, 2_004_282_940_625)
    assert certificate.fisher_over_x_value_for_u.as_fraction() == Fraction(
        96_547_015_657_472, 37_933_432_315_625
    )
    assert certificate.four_e_centered_action_value_for_u.as_fraction() == Fraction(
        269_988_831_824, 3_829_725_625
    )
    assert (
        certificate.fisher_over_x_value_for_u.as_fraction()
        < certificate.four_e_centered_action_value_for_u.as_fraction()
    )


def test_independent_strict_spectral_replay_matches_exact_rationals() -> None:
    resolution = 36
    frequencies = np.fft.fftfreq(resolution) * resolution
    kx, ky, kz = np.meshgrid(frequencies, frequencies, frequencies, indexing="ij")
    k_squared = kx**2 + ky**2 + kz**2
    velocity = np.zeros((resolution, resolution, resolution, 3), dtype=np.complex128)
    positive = {
        (3, 0, 0): (0j, 1 + 3j, 3 - 3j),
        (0, 4, 0): (-3 - 1j, 0j, 3 - 1j),
        (-3, -4, 0): (-84 / 25 + 8j / 5, 63 / 25 - 6j / 5, 1 + 0j),
    }
    coefficients = dict(positive)
    coefficients.update(
        {
            (-mode[0], -mode[1], -mode[2]): tuple(np.conjugate(value) for value in vector)
            for mode, vector in positive.items()
        }
    )
    for mode, vector in coefficients.items():
        velocity[tuple(component % resolution for component in mode)] = vector

    strict_mask = (
        (np.abs(kx) < resolution / 3)
        & (np.abs(ky) < resolution / 3)
        & (np.abs(kz) < resolution / 3)
    )
    assert np.max(np.abs(velocity[~strict_mask])) == 0
    vorticity = np.empty_like(velocity)
    vorticity[..., 0] = 1j * (ky * velocity[..., 2] - kz * velocity[..., 1])
    vorticity[..., 1] = 1j * (kz * velocity[..., 0] - kx * velocity[..., 2])
    vorticity[..., 2] = 1j * (kx * velocity[..., 1] - ky * velocity[..., 0])
    physical_velocity = np.fft.ifftn(velocity, axes=(0, 1, 2)) * resolution**3
    physical_vorticity = np.fft.ifftn(vorticity, axes=(0, 1, 2)) * resolution**3
    nonlinearity = (
        np.fft.fftn(np.cross(physical_velocity, physical_vorticity), axes=(0, 1, 2)) / resolution**3
    )
    pressure_dot = kx * nonlinearity[..., 0] + ky * nonlinearity[..., 1] + kz * nonlinearity[..., 2]
    nonzero = k_squared > 0
    for component, wave_number in enumerate((kx, ky, kz)):
        nonlinearity[..., component][nonzero] -= (
            wave_number[nonzero] * pressure_dot[nonzero] / k_squared[nonzero]
        )
    assert np.max(np.abs(nonlinearity[~strict_mask])) < 1e-12

    mode_energy = np.sum(np.abs(velocity) ** 2, axis=-1)
    nonlinear_pairing = np.sum((velocity.conjugate() * nonlinearity).real, axis=-1)
    enstrophy = 0.5 * np.sum(k_squared * mode_energy)
    dissipation = np.sum(k_squared**2 * mode_energy)
    third_stokes = np.sum(k_squared**3 * mode_energy)
    stretching = np.sum(k_squared * nonlinear_pairing)
    nonlinear_palinstrophy = np.sum(k_squared**2 * nonlinear_pairing)
    coefficient = stretching / (2 * enstrophy)
    centered = nonlinearity - coefficient * velocity
    centered_action = np.sum(k_squared * np.sum(np.abs(centered) ** 2, axis=-1)) / (
        dissipation * enstrophy
    )

    assert enstrophy == pytest.approx(1_138)
    assert dissipation == pytest.approx(43_076)
    assert third_stokes == pytest.approx(912_164)
    assert stretching == pytest.approx(81_216 / 25)
    assert nonlinear_palinstrophy == pytest.approx(562_752 / 5)
    assert centered_action == pytest.approx(33_748_603_978 / 2_179_113_880_625)


def test_resigned_mathematical_and_truth_forgery_mutations_are_rejected() -> None:
    payload = _certificate_payload()
    moments = _section(payload, "moments")
    _section(moments, "stretching")["numerator"] = 1
    _resign_raw_mathematics(payload)
    with pytest.raises(ValidationError, match="centered moments drifted"):
        _validate_certificate(payload)

    payload = _certificate_payload()
    absolute_helicity = _section(payload, "absolute_helicity")
    _section(absolute_helicity, "tuned_amplitude_over_viscosity")["numerator"] = 1
    _resign_raw_mathematics(payload)
    with pytest.raises(ValidationError, match="absolute-helicity ledger drifted"):
        _validate_certificate(payload)

    payload = _certificate_payload()
    fisher = _section(payload, "fisher_action")
    _section(fisher, "centered_action_value_for_u")["numerator"] = 1
    _resign_raw_mathematics(payload)
    with pytest.raises(ValidationError, match="centered action drifted"):
        _validate_certificate(payload)

    payload = _certificate_payload()
    _section(payload, "triad")["nonlinear_pair_sum_mode_count"] = 6
    _resign_raw_mathematics(payload)
    with pytest.raises(ValidationError) as error:
        _validate_certificate(payload)
    assert error.value.errors()[0]["loc"] == ("triad", "nonlinear_pair_sum_mode_count")

    payload = _certificate_payload()
    _section(payload, "truth")["cumulative_centered_action_upper_bound_certified"] = True
    _resign_raw_mathematics(payload)
    with pytest.raises(ValidationError) as error:
        _validate_certificate(payload)
    assert error.value.errors()[0]["loc"] == (
        "truth",
        "cumulative_centered_action_upper_bound_certified",
    )


def test_certificate_and_summary_rebuild_byte_for_byte(tmp_path: Path) -> None:
    certificate = _certificate()
    rebuilt_certificate = tmp_path / "certificate.json"
    rebuilt_certificate.write_text(certificate.model_dump_json(indent=2) + "\n")

    assert rebuilt_certificate.read_bytes() == CERTIFICATE.read_bytes()
    assert certificate.mathematical_sha256 == EXPECTED_MATHEMATICAL_SHA256
    summary = b199.build_b199_summary(
        ROOT, (SOURCE, PROOF, RESEARCH, EVIDENCE_README, CERTIFICATE, Path(__file__))
    )
    assert summary.model_dump_json(indent=2) + "\n" == SUMMARY.read_text()
    assert b199.verify_b199_summary(b199.B199Paths(root=ROOT), SUMMARY) == summary


def test_fresh_module_builds_are_byte_identical(tmp_path: Path) -> None:
    standalone = tmp_path / "standalone"
    shutil.copytree(ROOT, standalone, ignore=shutil.ignore_patterns(".venv", "__pycache__"))
    certificate = standalone / CERTIFICATE.relative_to(ROOT)
    summary = standalone / SUMMARY.relative_to(ROOT)
    environment = dict(os.environ, PYTHONPATH=str(standalone / "src"))
    subprocess.run(
        (
            sys.executable,
            "-B",
            "-m",
            "ns_persistence.certification.absolute_helicity_centered_action_no_go",
            "build",
            str(certificate.relative_to(standalone)),
        ),
        cwd=standalone,
        check=True,
        capture_output=True,
        env=environment,
        text=True,
    )
    subprocess.run(
        (
            sys.executable,
            "-B",
            "-m",
            "ns_persistence.certification.absolute_helicity_centered_action_no_go",
            "summary",
            ".",
            str(PROOF.relative_to(ROOT)),
            str(RESEARCH.relative_to(ROOT)),
            str(EVIDENCE_README.relative_to(ROOT)),
            str(certificate.relative_to(standalone)),
            str(summary.relative_to(standalone)),
        ),
        cwd=standalone,
        check=True,
        capture_output=True,
        env=environment,
        text=True,
    )

    assert certificate.read_bytes() == CERTIFICATE.read_bytes()
    assert summary.read_bytes() == SUMMARY.read_bytes()


def test_summary_rejects_artifact_path_and_digest_mutations(tmp_path: Path) -> None:
    payload = _summary_payload()
    artifacts = payload["artifacts"]
    assert isinstance(artifacts, list)
    source = artifacts[0]
    assert isinstance(source, dict)
    source["sha256"] = "0" * 64
    forged = tmp_path / "forged-summary.json"
    forged.write_bytes(JSON_OBJECT_ADAPTER.dump_json(payload, indent=2))
    with pytest.raises(ValueError, match="artifact digest mismatch: python_source"):
        b199.verify_b199_summary(b199.B199Paths(root=ROOT), forged)

    payload = _summary_payload()
    artifacts = payload["artifacts"]
    assert isinstance(artifacts, list)
    proof = artifacts[1]
    assert isinstance(proof, dict)
    proof["path"] = "proofs/missing.md"
    forged.write_bytes(JSON_OBJECT_ADAPTER.dump_json(payload, indent=2))
    with pytest.raises(ValidationError, match="roles or paths drifted"):
        b199.verify_b199_summary(b199.B199Paths(root=ROOT), forged)


def test_proof_and_research_preserve_three_part_scope_and_truth_boundary() -> None:
    proof = " ".join(PROOF.read_text().split())
    research = " ".join(RESEARCH.read_text().split())

    assert "globally smooth 2D3C trajectory" in proof
    assert "full 19-mode nonlinear pair-sum set" in proof
    assert "I_N/x\\le 4E\\mathcal A_c" in proof
    assert "2\\log 2" in proof
    assert "lower toll, not an upper budget" in research
    assert "does not prove that the B195 profile reaches an x-doubling" in research
    assert "Nothing here proves all-data continuation or global regularity" in research
