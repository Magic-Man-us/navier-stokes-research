from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import pytest
from pydantic import TypeAdapter, ValidationError

from ns_persistence.certification import spectral_fisher_action_continuation as b198

type JsonObject = dict[str, object]

JSON_OBJECT_ADAPTER: TypeAdapter[JsonObject] = TypeAdapter(JsonObject)
ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "src/ns_persistence/certification/spectral_fisher_action_continuation.py"
PROOF = ROOT / "proofs/b198-spectral-fisher-action-continuation.md"
RESEARCH = ROOT / "research/b198-spectral-fisher-action-continuation.md"
EVIDENCE = ROOT / "research/runs/b198-spectral-fisher-action-continuation"
EVIDENCE_README = EVIDENCE / "README.md"
CERTIFICATE = EVIDENCE / "b198-certificate.json"
SUMMARY = EVIDENCE / "b198-summary.json"
EXPECTED_MATHEMATICAL_SHA256 = "6679fe4acc9ca3e5b08a60e47527d3ce38415955061cca13612f1ee913856de0"
EXPECTED_EXTERNAL_ARTIFACT_HASHES: tuple[tuple[b198.EvidenceRole, str], ...] = (
    ("python_source", "430effcde735cb167916eea9a05639f990ef810eaec44185332b05b1f7f1e828"),
    ("proof", "5a56ed3893d645b153e1ea3d0335167a5bbb85976464723b2fe1e7507b1fc417"),
    (
        "research_record",
        "b857900174104ad6da1fe2550a0670f6867194a46bec679c464492bb9c127c3d",
    ),
    (
        "evidence_readme",
        "27096db6a71273011e398bd3fc93e0460f1d1924e7f57f64d1fa6adf85e6f959",
    ),
    ("certificate", "d9f857c1b180a460574d18f69814b71a6a8113a256904d3af3217bebd4b1dd27"),
)


def _certificate() -> b198.B198SpectralFisherActionCertificate:
    return b198.build_b198_spectral_fisher_action_continuation()


def _certificate_payload() -> JsonObject:
    return JSON_OBJECT_ADAPTER.validate_json(CERTIFICATE.read_text())


def _summary_payload() -> JsonObject:
    return JSON_OBJECT_ADAPTER.validate_json(SUMMARY.read_text())


def _mapping(value: object) -> JsonObject:
    assert isinstance(value, dict)
    return value


def _sequence(value: object) -> list[object]:
    assert isinstance(value, list)
    return value


def _resign_raw_mathematics(payload: JsonObject) -> None:
    mathematics = _mapping(payload["mathematics"])
    payload["mathematical_sha256"] = hashlib.sha256(
        json.dumps(mathematics, ensure_ascii=False, separators=(",", ":")).encode()
    ).hexdigest()


def _validate_certificate(payload: JsonObject) -> b198.B198SpectralFisherActionCertificate:
    return b198.B198SpectralFisherActionCertificate.model_validate_json(
        JSON_OBJECT_ADAPTER.dump_json(payload), strict=True
    )


def test_extended_fisher_convention_handles_zero_probability_exactly() -> None:
    assert b198.extended_fisher_term(Fraction(), Fraction()) == 0
    assert b198.extended_fisher_term(Fraction(), Fraction(1)) is None
    assert b198.extended_fisher_term(Fraction(2, 3), Fraction(-5, 7)) == Fraction(75, 98)
    with pytest.raises(ValueError, match="probability must be nonnegative"):
        b198.extended_fisher_term(Fraction(-1), Fraction())


def test_weighted_cauchy_sample_is_reconstructed_independently() -> None:
    lambdas = (Fraction(1), Fraction(4))
    probabilities = (Fraction(1, 2), Fraction(1, 2))
    currents = (Fraction(-1, 10), Fraction(1, 10))
    x = sum(
        (value * probability for value, probability in zip(lambdas, probabilities, strict=True)),
        Fraction(),
    )
    variance = sum(
        (
            (value - x) ** 2 * probability
            for value, probability in zip(lambdas, probabilities, strict=True)
        ),
        Fraction(),
    )
    v = variance / x
    x_c = sum(
        (value * current for value, current in zip(lambdas, currents, strict=True)), Fraction()
    )
    c = x_c / x
    fisher = sum(
        (
            current**2 / probability
            for probability, current in zip(probabilities, currents, strict=True)
        ),
        Fraction(),
    )
    ledger = _certificate().mathematics.spectral_current

    assert (x, v, c, fisher) == (
        Fraction(5, 2),
        Fraction(9, 10),
        Fraction(3, 25),
        Fraction(1, 25),
    )
    assert c**2 == v / x * fisher
    assert ledger.sample_x.as_fraction() == x
    assert ledger.sample_v.as_fraction() == v
    assert ledger.sample_c.as_fraction() == c
    assert ledger.sample_fisher.as_fraction() == fisher


@pytest.mark.parametrize("torus_volume", (Fraction(1), Fraction(7, 3), Fraction(125, 11)))
def test_raw_fourier_volume_normalization_preserves_probability_current_and_toll(
    torus_volume: Fraction,
) -> None:
    lambdas = (Fraction(1), Fraction(4))
    raw_vorticity_weights = (Fraction(3), Fraction(3))
    raw_nonlinear_products = (Fraction(-3, 10), Fraction(3, 10))
    enstrophy = torus_volume * sum(raw_vorticity_weights, Fraction()) / 2
    dissipation = torus_volume * sum(
        (
            eigenvalue * weight
            for eigenvalue, weight in zip(lambdas, raw_vorticity_weights, strict=True)
        ),
        Fraction(),
    )
    stretching = torus_volume * sum(raw_nonlinear_products, Fraction())
    transfer = torus_volume * sum(
        (
            eigenvalue * product
            for eigenvalue, product in zip(lambdas, raw_nonlinear_products, strict=True)
        ),
        Fraction(),
    )
    probabilities = tuple(
        torus_volume * weight / (2 * enstrophy) for weight in raw_vorticity_weights
    )
    currents = tuple(
        torus_volume * product / enstrophy - stretching * probability / enstrophy
        for product, probability in zip(raw_nonlinear_products, probabilities, strict=True)
    )
    x = dissipation / (2 * enstrophy)
    c = 2 * transfer / dissipation - stretching / enstrophy
    variance = sum(
        (
            (eigenvalue - x) ** 2 * probability
            for eigenvalue, probability in zip(lambdas, probabilities, strict=True)
        ),
        Fraction(),
    )
    v = variance / x
    fisher = sum(
        (
            current**2 / probability
            for probability, current in zip(probabilities, currents, strict=True)
        ),
        Fraction(),
    )
    ledger = _certificate().mathematics.spectral_current

    assert _certificate().schema_version == "b198-spectral-fisher-action-continuation-v2"
    assert sum(probabilities, Fraction()) == 1
    assert sum(currents, Fraction()) == 0
    assert (
        sum(
            (eigenvalue * current for eigenvalue, current in zip(lambdas, currents, strict=True)),
            Fraction(),
        )
        == x * c
    )
    assert (x, v, c, fisher) == (
        Fraction(5, 2),
        Fraction(9, 10),
        Fraction(3, 25),
        Fraction(1, 25),
    )
    assert c**2 == v / x * fisher
    assert ledger.raw_fourier_coefficient_convention == "hat_f=(1/c_T)*integral_T_f*exp(-ikx)"
    assert ledger.parseval == "norm_f_2^2=c_T*sum_k_abs(hat_f_k)^2"
    assert "c_T*abs(omega_hat_k)^2" in ledger.probability
    assert "c_T*Re" in ledger.centered_current


def test_episode_toll_has_exact_eight_and_zero_action_convention() -> None:
    ell = Fraction(3, 7)
    minimizing_action = ell / 2
    exact_minimum = b198.episode_action_lower(ell, minimizing_action)
    off_minimum = b198.episode_action_lower(ell, ell)

    assert exact_minimum == 8 * ell
    assert off_minimum is not None and off_minimum > 8 * ell
    assert b198.episode_action_lower(ell, Fraction()) is None
    assert _certificate().mathematics.episode_toll.toll_coefficient.as_fraction() == 8
    with pytest.raises(ValueError, match="log_ratio must be positive"):
        b198.episode_action_lower(Fraction(), Fraction(1))
    with pytest.raises(ValueError, match="variance_action must be nonnegative"):
        b198.episode_action_lower(Fraction(1), Fraction(-1))


def test_direct_endpoint_and_continuation_bound_have_no_factor_two() -> None:
    mathematics = _certificate().mathematics
    endpoint = mathematics.direct_endpoint
    continuation = mathematics.continuation

    assert endpoint.exact_bound == "x(t)<=x(0)*exp(Fisher_t/8)"
    assert endpoint.factor_two_present is False
    assert endpoint.first_crossing_or_dyadic_partition_needed is False
    assert "directly_on_[0,t]" in endpoint.growing_case
    assert continuation.fourier_cauchy == "(2*E)^2<=2*H*D"
    assert continuation.centroid_consequence == "E<=H*x<=H(0)*x"
    assert "if_E_reaches_zero_at_any_time" in continuation.zero_solution_dispatch
    assert "blowup_alternative" in continuation.continuation_premise
    assert "finite_maximal_smooth_interval_[0,Tstar)" in continuation.conditional_hypothesis
    assert "continues_past_Tstar" in continuation.conditional_conclusion
    assert continuation.all_data_finiteness_proved is False


def test_exact_scaling_table_and_kinetic_no_go_are_independent() -> None:
    expected = (
        ("H", "nu^2*Lambda^-1"),
        ("E", "nu^2*Lambda"),
        ("D", "nu^2*Lambda^3"),
        ("Q3", "nu^2*Lambda^5"),
        ("S", "nu^3*Lambda^3"),
        ("T", "nu^3*Lambda^5"),
        ("x", "Lambda^2"),
        ("V", "Lambda^2"),
        ("C", "nu*Lambda^2"),
        ("j", "nu*Lambda^2"),
        ("I_N", "nu^2*Lambda^4"),
        ("dt", "(nu*Lambda^2)^-1"),
        ("log_q", "1"),
        ("A", "1"),
        ("Fisher_action", "1"),
        ("kinetic_budget", "Lambda^-1"),
    )
    mathematics = _certificate().mathematics
    observed = tuple((row.quantity, row.factor) for row in mathematics.scaling.rows)

    assert observed == expected
    assert mathematics.scaling.fixed_torus_replication_claimed is False
    assert mathematics.scaling.torus_volume_scaling == "c_T_scales_as_Lambda^-3"
    assert "p_k_invariant" in mathematics.scaling.normalized_current_scaling
    left_side = Fraction(1) + Fraction(1) * Fraction(1, 2)
    scaled_right_side = Fraction(3 * 7, 15)
    assert left_side == Fraction(3, 2) > scaled_right_side == Fraction(7, 5)
    assert mathematics.kinetic_budget_no_go.realized_seed_episode_assumed
    assert mathematics.kinetic_budget_no_go.fixed_torus_or_trajectory_conclusion is False


def test_resigned_mathematical_forgeries_are_rejected_at_the_json_boundary() -> None:
    payload = _certificate_payload()
    mathematics = _mapping(payload["mathematics"])
    spectral_current = _mapping(mathematics["spectral_current"])
    spectral_current["probability"] = "p_k=abs(omega_hat_k)^2/(2*E)_sum_p_k=1"
    _resign_raw_mathematics(payload)
    with pytest.raises(ValidationError) as normalization_error:
        _validate_certificate(payload)
    assert normalization_error.value.errors()[0]["loc"] == (
        "mathematics",
        "spectral_current",
        "probability",
    )

    payload = _certificate_payload()
    mathematics = _mapping(payload["mathematics"])
    sample = _mapping(_mapping(mathematics["spectral_current"])["sample_v"])
    sample["numerator"] = 1
    _resign_raw_mathematics(payload)
    with pytest.raises(ValidationError, match="spectral-current sample drifted"):
        _validate_certificate(payload)

    payload = _certificate_payload()
    mathematics = _mapping(payload["mathematics"])
    toll = _mapping(_mapping(mathematics["episode_toll"])["toll_coefficient"])
    toll["numerator"] = 9
    _resign_raw_mathematics(payload)
    with pytest.raises(ValidationError, match="Fisher toll coefficient drifted"):
        _validate_certificate(payload)

    payload = _certificate_payload()
    mathematics = _mapping(payload["mathematics"])
    _mapping(mathematics["direct_endpoint"])["factor_two_present"] = True
    _resign_raw_mathematics(payload)
    with pytest.raises(ValidationError) as endpoint_error:
        _validate_certificate(payload)
    assert endpoint_error.value.errors()[0]["loc"] == (
        "mathematics",
        "direct_endpoint",
        "factor_two_present",
    )

    payload = _certificate_payload()
    mathematics = _mapping(payload["mathematics"])
    rows = _sequence(_mapping(mathematics["scaling"])["rows"])
    _mapping(rows[0])["factor"] = "1"
    _resign_raw_mathematics(payload)
    with pytest.raises(ValidationError, match="scaling table drifted"):
        _validate_certificate(payload)

    payload = _certificate_payload()
    mathematics = _mapping(payload["mathematics"])
    _mapping(mathematics["truth"])["all_data_global_continuation_proved"] = True
    _resign_raw_mathematics(payload)
    with pytest.raises(ValidationError) as truth_error:
        _validate_certificate(payload)
    assert truth_error.value.errors()[0]["loc"] == (
        "mathematics",
        "truth",
        "all_data_global_continuation_proved",
    )


def test_certificate_and_summary_rebuild_byte_for_byte(tmp_path: Path) -> None:
    certificate = _certificate()
    rebuilt_certificate = tmp_path / "b198-certificate.json"
    rebuilt_certificate.write_text(certificate.model_dump_json(indent=2) + "\n")

    assert rebuilt_certificate.read_bytes() == CERTIFICATE.read_bytes()
    assert certificate.mathematical_sha256 == EXPECTED_MATHEMATICAL_SHA256
    summary = b198.build_b198_summary(ROOT)
    assert summary.model_dump_json(indent=2) + "\n" == SUMMARY.read_text()
    assert b198.verify_b198_summary(ROOT, SUMMARY) == summary
    assert (
        tuple((artifact.role, artifact.sha256) for artifact in summary.artifacts[:5])
        == EXPECTED_EXTERNAL_ARTIFACT_HASHES
    )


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
            "ns_persistence.certification.spectral_fisher_action_continuation",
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
            "ns_persistence.certification.spectral_fisher_action_continuation",
            "summary",
            ".",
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


def test_summary_rejects_hash_path_and_mathematical_digest_mutations(tmp_path: Path) -> None:
    payload = _summary_payload()
    artifacts = _sequence(payload["artifacts"])
    _mapping(artifacts[0])["sha256"] = "0" * 64
    forged = tmp_path / "forged-summary.json"
    forged.write_bytes(JSON_OBJECT_ADAPTER.dump_json(payload, indent=2))
    with pytest.raises(ValueError, match="artifact digest mismatch: python_source"):
        b198.verify_b198_summary(ROOT, forged)

    payload = _summary_payload()
    artifacts = _sequence(payload["artifacts"])
    _mapping(artifacts[1])["path"] = "proofs/missing.md"
    forged.write_bytes(JSON_OBJECT_ADAPTER.dump_json(payload, indent=2))
    with pytest.raises(ValidationError, match="roles or paths drifted"):
        b198.verify_b198_summary(ROOT, forged)

    payload = _summary_payload()
    payload["mathematical_sha256"] = "0" * 64
    forged.write_bytes(JSON_OBJECT_ADAPTER.dump_json(payload, indent=2))
    with pytest.raises(ValueError, match="summary mathematical digest mismatch"):
        b198.verify_b198_summary(ROOT, forged)


def test_proof_and_research_lock_zero_cases_direct_bound_and_scope() -> None:
    proof = " ".join(PROOF.read_text().split())
    research = " ".join(RESEARCH.read_text().split())
    evidence = " ".join(EVIDENCE_README.read_text().split())

    assert "There is no factor 2" in proof
    assert "p_k=c_T |omega_hat_k|^2/(2E)" in proof
    assert "The factors `c_T` must remain explicit" in proof
    assert "phi(0,0)=0" in proof
    assert "A=0" in proof and "infinite Fisher action" in proof
    assert "E<=Hx<=H(0)x" in proof
    assert "scaled domains, not a claim about fixed-torus replication" in proof
    assert "does not prove that the Fisher action is finite for arbitrary data" in proof
    assert "load-bearing missing gate" in research
    assert "volume factors are load-bearing" in research
    assert "no all-data regularity, blowup, Clay, or novelty claim" in research
    assert "does not prove Fisher-action finiteness for arbitrary data" in evidence


def test_models_are_strict_and_schema_exposes_the_truth_boundary() -> None:
    payload = _certificate_payload()
    payload["unexpected"] = True
    with pytest.raises(ValidationError) as error:
        _validate_certificate(payload)
    assert error.value.errors()[0]["type"] == "extra_forbidden"

    schema = b198.B198SpectralFisherActionCertificate.model_json_schema()
    definitions = _mapping(schema["$defs"])
    truth_schema = _mapping(definitions["TruthBoundary"])
    truth_properties = _mapping(truth_schema["properties"])
    assert "fisher_action_finite_for_all_smooth_data" in truth_properties
    assert "clay_problem_solved" in truth_properties
