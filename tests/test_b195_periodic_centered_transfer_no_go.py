from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
from fractions import Fraction
from math import factorial
from pathlib import Path

import pytest
from pydantic import TypeAdapter, ValidationError

from ns_persistence.certification import periodic_centered_transfer_no_go as b195

type JsonObject = dict[str, object]

JSON_OBJECT_ADAPTER: TypeAdapter[JsonObject] = TypeAdapter(JsonObject)
ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "src/ns_persistence/certification/periodic_centered_transfer_no_go.py"
PROOF = ROOT / "proofs/b195-periodic-centered-transfer-no-go.md"
RESEARCH = ROOT / "research/b195-periodic-centered-transfer-no-go.md"
EVIDENCE = ROOT / "research/runs/b195-periodic-centered-transfer-no-go"
EVIDENCE_README = EVIDENCE / "README.md"
CERTIFICATE = EVIDENCE / "b195-certificate.json"
SUMMARY = EVIDENCE / "b195-summary.json"
EXPECTED_MATHEMATICAL_SHA256 = "d454545ad3411067b57b8efaef1d792eda4e143f02cab89ad3bbe64dc60750b8"
MATHEMATICAL_SECTION_NAMES = (
    "source",
    "inventory",
    "euclidean_moments",
    "image_tails",
    "periodic_centered_transfer",
    "pointwise_absorption_no_go",
    "truth",
)


def _certificate() -> b195.B195PeriodicCenteredTransferNoGoCertificate:
    return b195.build_b195_periodic_centered_transfer_no_go(b195.B195DependencyPaths(root=ROOT))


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
        json.dumps(mathematical_payload, ensure_ascii=False, separators=(",", ":")).encode()
    ).hexdigest()


def _validate_certificate(
    payload: JsonObject,
) -> b195.B195PeriodicCenteredTransferNoGoCertificate:
    return b195.B195PeriodicCenteredTransferNoGoCertificate.model_validate_json(
        JSON_OBJECT_ADAPTER.dump_json(payload), strict=True
    )


def _odd_double_factorial(maximum: int) -> int:
    result = 1
    for value in range(1, maximum + 1, 2):
        result *= value
    return result


def _moment(power: int, rate: int) -> Fraction:
    return Fraction(_odd_double_factorial(power - 1), (2 * rate) ** (power // 2))


def _shifted_multiplier(degree: int, rate: int) -> Fraction:
    centered = Fraction(2 ** (degree - 1)) * (1 + Fraction(3**degree) * _moment(degree, rate))
    return Fraction(2 ** (degree - 1)) * (centered + 1)


def _quadratic_tail(cap: int, degree: int, ratio: Fraction, *, half: bool) -> Fraction:
    total_degree = 2 * degree
    inverse_power = 80 - (total_degree + 2)
    value = (
        Fraction(26)
        * cap**2
        * _shifted_multiplier(total_degree, 2)
        * (12 * 10_000_000) ** total_degree
        * Fraction(factorial(40), (18 * 10_000_000**2) ** 40)
        * Fraction(inverse_power, inverse_power - 1)
    )
    result: Fraction = value / (2 * ratio if half else ratio)
    return result


def _cubic_tail(coefficient_product: int, degree: int, ratio: Fraction) -> Fraction:
    inverse_power = 80 - (degree + 6)
    result: Fraction = (
        Fraction(729)
        * coefficient_product
        * _shifted_multiplier(degree, 3)
        * (24 * 10_000_000) ** degree
        * Fraction(factorial(40), (12 * 10_000_000**2) ** 40)
        * Fraction(inverse_power, inverse_power - 1)
        / ratio
    )
    return result


def test_exact_polynomial_inventory_and_euclidean_q3_t_are_reconstructed() -> None:
    certificate = _certificate()
    inventory = tuple(
        (row.role, row.coefficient_l1, row.degree) for row in certificate.inventory.rows
    )
    moments = certificate.euclidean_moments

    assert inventory == (
        ("W", 19, 9),
        ("omega", 146, 10),
        ("LW", 1_046, 11),
        ("curl_LW", 8_444, 12),
        ("grad_LW", 13_412, 12),
        ("L2W", 61_468, 13),
        ("W_cross_omega", 1_660, 19),
    )
    assert moments.third_stokes_ratio.as_fraction() == Fraction(24_430_743, 32_768)
    assert moments.nonlinear_palinstrophy_ratio.as_fraction() == Fraction(238, 243)
    assert moments.t_projection_removed_because_l2w_is_divergence_free
    assert certificate.inventory.collapsed_same_image_nonlinearity_not_used_for_t_tail


def test_order_40_q3_and_full_three_image_t_tail_formulas_are_independent() -> None:
    tails = _certificate().image_tails
    q3_tail = _quadratic_tail(8_444, 12, Fraction(24_430_743, 32_768), half=False)
    t_tail = _cubic_tail(61_468 * 19 * 146, 32, Fraction(238, 243))

    assert _shifted_multiplier(24, 2) == 374_609_490_699_366_415_019_563_548_672
    assert _shifted_multiplier(32, 3) == 581_288_992_043_294_335_845_769_431_265_472_151_552
    assert tails.third_stokes_relative_tail_upper.as_fraction() == q3_tail
    assert tails.nonlinear_palinstrophy_relative_tail_upper.as_fraction() == t_tail
    assert q3_tail < Fraction(1, 10**100)
    assert t_tail < Fraction(1, 10**100)
    assert "sum_(p,q)" in tails.t_full_three_image_unfolding
    assert "L2W(y)" in tails.t_full_three_image_unfolding


def test_all_five_tail_rows_and_uniform_power_gates_are_independent() -> None:
    tails = _certificate().image_tails
    expected = (
        _quadratic_tail(880, 10, Fraction(87_129, 65_536), half=True),
        _quadratic_tail(31_680, 11, Fraction(1_316_919, 32_768), half=False),
        _cubic_tail(880**2 * 1_320, 30, Fraction(185, 7_776)),
        _quadratic_tail(8_444, 12, Fraction(24_430_743, 32_768), half=False),
        _cubic_tail(61_468 * 19 * 146, 32, Fraction(238, 243)),
    )
    observed = (
        tails.enstrophy_relative_tail_upper.as_fraction(),
        tails.dissipation_relative_tail_upper.as_fraction(),
        tails.stretching_relative_tail_upper.as_fraction(),
        tails.third_stokes_relative_tail_upper.as_fraction(),
        tails.nonlinear_palinstrophy_relative_tail_upper.as_fraction(),
    )
    assert observed == expected
    assert all(value < Fraction(1, 10**100) for value in observed)
    assert tails.q3_tail_power == "Lambda^-56"
    assert tails.t_tail_power == "Lambda^-48"


def test_common_interval_closes_signs_and_general_viscosity_flux_margin() -> None:
    e = Fraction(87_129, 65_536)
    d = Fraction(1_316_919, 32_768)
    q3 = Fraction(24_430_743, 32_768)
    s = Fraction(185, 7_776)
    t = Fraction(238, 243)
    lower = Fraction(99, 100)
    upper = Fraction(101, 100)
    a_minus = 2 * lower * e * lower * t - upper * d * upper * s
    b_minus = 2 * lower * e * lower * q3 - (upper * d) ** 2
    b_plus = 2 * upper * e * upper * q3 - (lower * d) ** 2
    flux_lower = 8 * lower * d * a_minus / (3 * upper * s * b_plus)
    ledger = _certificate().periodic_centered_transfer

    assert a_minus == Fraction(1_339_474_512_883, 849_346_560_000) > 0
    assert b_minus == Fraction(1_585_659_760_766_343, 5_368_709_120_000) > 0
    assert b_plus == Fraction(2_358_240_132_647_943, 5_368_709_120_000) > 0
    assert flux_lower == Fraction(25_871_698_395_126_722_996, 1_631_989_514_019_511_665)
    assert ledger.normalized_flux_lower.as_fraction() == flux_lower
    assert flux_lower > 15 > 2
    assert ledger.viscosity_normalization.endswith("8*D*A/(3*S*B)")


def test_pointwise_absorption_scale_is_exact_and_parameter_checked() -> None:
    e = Fraction(87_129, 65_536)
    d = Fraction(1_316_919, 32_768)
    s = Fraction(185, 7_776)
    b_minus = Fraction(1_585_659_760_766_343, 5_368_709_120_000)
    kbar = (
        36
        * (Fraction(101, 100) * e) ** 2
        * (Fraction(101, 100) * d) ** 3
        / ((Fraction(99, 100) * s) ** 2 * b_minus)
    )
    certificate = _certificate()

    assert kbar == Fraction(
        132_842_502_105_168_758_926_714_694_229_259_295_103_051,
        5_013_905_760_267_986_229_298_273_976_320_000,
    )
    assert certificate.pointwise_absorption_no_go.rational_kbar.as_fraction() == kbar
    assert b195.rational_sufficient_concentration(Fraction(), Fraction(1)) == Fraction(
        b195.LAMBDA_ZERO
    )
    assert b195.rational_sufficient_concentration(Fraction(1, 10**9), Fraction(1, 2)) == Fraction(
        b195.LAMBDA_ZERO
    )
    assert b195.rational_sufficient_concentration(Fraction(10**20), Fraction(1, 5)) > Fraction(
        b195.LAMBDA_ZERO
    )
    assert certificate.pointwise_absorption_no_go.time_integrated_or_trajectory_estimate_not_refuted


@pytest.mark.parametrize(
    ("c1", "epsilon", "message"),
    (
        (Fraction(-1), Fraction(1), "C1 must be nonnegative"),
        (Fraction(), Fraction(), "epsilon must satisfy"),
        (Fraction(), Fraction(2), "epsilon must satisfy"),
        (Fraction(), Fraction(3), "epsilon must satisfy"),
    ),
)
def test_absorption_scale_rejects_out_of_scope_parameters(
    c1: Fraction, epsilon: Fraction, message: str
) -> None:
    with pytest.raises(ValueError, match=message):
        b195.rational_sufficient_concentration(c1, epsilon)


def test_resigned_mathematical_dependency_and_truth_forgeries_are_rejected() -> None:
    payload = _certificate_payload()
    rows = _section(payload, "inventory")["rows"]
    assert isinstance(rows, list)
    row = rows[3]
    assert isinstance(row, dict)
    row["coefficient_l1"] = 1
    _resign_raw_mathematics(payload)
    with pytest.raises(ValidationError, match="polynomial inventory drifted"):
        _validate_certificate(payload)

    payload = _certificate_payload()
    tails = _section(payload, "image_tails")
    _section(tails, "nonlinear_palinstrophy_relative_tail_upper")["numerator"] = 1
    _resign_raw_mathematics(payload)
    with pytest.raises(ValidationError, match="image-tail bounds drifted"):
        _validate_certificate(payload)

    payload = _certificate_payload()
    centered = _section(payload, "periodic_centered_transfer")
    _section(centered, "normalized_flux_lower")["numerator"] = 1
    _resign_raw_mathematics(payload)
    with pytest.raises(ValidationError, match="centered interval chain drifted"):
        _validate_certificate(payload)

    payload = _certificate_payload()
    dependencies = _section(payload, "source")["dependencies"]
    assert isinstance(dependencies, list)
    dependency = dependencies[0]
    assert isinstance(dependency, dict)
    dependency["sha256"] = "0" * 64
    _resign_raw_mathematics(payload)
    with pytest.raises(ValidationError, match="dependency closure drifted"):
        _validate_certificate(payload)

    payload = _certificate_payload()
    _section(payload, "truth")["nse_trajectory_or_history_estimate_refuted"] = True
    _resign_raw_mathematics(payload)
    with pytest.raises(ValidationError) as error:
        _validate_certificate(payload)
    assert error.value.errors()[0]["loc"] == (
        "truth",
        "nse_trajectory_or_history_estimate_refuted",
    )


def test_certificate_and_summary_rebuild_byte_for_byte(tmp_path: Path) -> None:
    certificate = _certificate()
    rebuilt_certificate = tmp_path / "certificate.json"
    rebuilt_certificate.write_text(certificate.model_dump_json(indent=2) + "\n")

    assert rebuilt_certificate.read_bytes() == CERTIFICATE.read_bytes()
    assert certificate.mathematical_sha256 == EXPECTED_MATHEMATICAL_SHA256
    summary = b195.build_b195_summary(
        ROOT, (SOURCE, PROOF, RESEARCH, EVIDENCE_README, CERTIFICATE, Path(__file__))
    )
    assert summary.model_dump_json(indent=2) + "\n" == SUMMARY.read_text()
    assert b195.verify_b195_summary(b195.B195DependencyPaths(root=ROOT), SUMMARY) == summary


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
            "ns_persistence.certification.periodic_centered_transfer_no_go",
            "build",
            ".",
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
            "ns_persistence.certification.periodic_centered_transfer_no_go",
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


def test_summary_rejects_artifact_and_dependency_mutations(tmp_path: Path) -> None:
    payload = _summary_payload()
    artifacts = payload["artifacts"]
    assert isinstance(artifacts, list)
    source = artifacts[0]
    assert isinstance(source, dict)
    source["sha256"] = "0" * 64
    forged = tmp_path / "forged-summary.json"
    forged.write_bytes(JSON_OBJECT_ADAPTER.dump_json(payload, indent=2))
    with pytest.raises(ValueError, match="artifact digest mismatch: python_source"):
        b195.verify_b195_summary(b195.B195DependencyPaths(root=ROOT), forged)

    payload = _summary_payload()
    artifacts = payload["artifacts"]
    assert isinstance(artifacts, list)
    proof = artifacts[1]
    assert isinstance(proof, dict)
    proof["path"] = "proofs/missing.md"
    forged.write_bytes(JSON_OBJECT_ADAPTER.dump_json(payload, indent=2))
    with pytest.raises(ValidationError, match="roles or paths drifted"):
        b195.verify_b195_summary(b195.B195DependencyPaths(root=ROOT), forged)

    standalone = tmp_path / "standalone"
    shutil.copytree(ROOT, standalone, ignore=shutil.ignore_patterns(".venv", "__pycache__"))
    dependency_path = standalone / b195.EXPECTED_DEPENDENCIES[0][1]
    dependency_path.write_bytes(dependency_path.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="dependency byte drifted"):
        b195.verify_b195_summary(
            b195.B195DependencyPaths(root=standalone), standalone / SUMMARY.relative_to(ROOT)
        )


def test_proof_and_research_preserve_full_unfolding_viscosity_and_scope() -> None:
    proof = " ".join(PROOF.read_text().split())
    research = " ".join(RESEARCH.read_text().split())

    assert "Full three-image" in proof
    assert "R_{\\rm flux}(u_{\\Lambda,\\nu})}{\\nu}" in proof
    assert "does not refute a trajectory-only or time-integrated estimate" in proof
    assert "No NSE trajectory or history is constructed or excluded" in research
    assert "Nothing here proves all-data continuation" in research
