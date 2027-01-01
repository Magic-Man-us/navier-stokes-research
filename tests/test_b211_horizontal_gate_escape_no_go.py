from __future__ import annotations

import hashlib
import os
import shutil
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import pytest
from pydantic import TypeAdapter, ValidationError

from ns_persistence.certification import finite_mode_nonzero_beta_isolation as b210
from ns_persistence.certification import horizontal_gate_escape_no_go as b211

type GaussianRational = tuple[Fraction, Fraction]
type ExactVector = tuple[GaussianRational, GaussianRational, GaussianRational]
type ExactField = dict[Mode, ExactVector]
type JsonObject = dict[str, object]
type Mode = tuple[int, int, int]
type ProcessEnvironment = dict[str, str]
type SummaryArtifactTuple = tuple[str, str, str]

JSON_OBJECT_ADAPTER: TypeAdapter[JsonObject] = TypeAdapter(JsonObject)
ROOT = Path(__file__).resolve().parents[1]
TEST = Path(__file__).resolve()
SOURCE = ROOT / "src/ns_persistence/certification/horizontal_gate_escape_no_go.py"
PROOF = ROOT / "proofs/b211-horizontal-gate-escape-no-go.md"
RESEARCH = ROOT / "research/b211-horizontal-gate-escape-no-go.md"
EVIDENCE = ROOT / "research/runs/b211-horizontal-gate-escape-no-go"
EVIDENCE_README = EVIDENCE / "README.md"
CERTIFICATE = EVIDENCE / "b211-certificate.json"
SUMMARY = EVIDENCE / "b211-summary.json"
EXPECTED_MATHEMATICAL_SHA256 = "ae72191a85c89558f03745b26bf8657655551ef6246aaccd90ed77bece8dec18"
EXPECTED_INDEPENDENT_SUMMARY_ARTIFACTS: tuple[SummaryArtifactTuple, ...] = (
    (
        "python_source",
        "src/ns_persistence/certification/horizontal_gate_escape_no_go.py",
        "155d3fda6cf0e9b1e93aaa7e4d4b2c7485c22c77f06e1e64238c53597e1002e1",
    ),
    (
        "proof",
        "proofs/b211-horizontal-gate-escape-no-go.md",
        "e3d2f49c75d8c3b6e3cb727d1e357d82b45eba046c9a9246f3531bf29b245a1a",
    ),
    (
        "research_record",
        "research/b211-horizontal-gate-escape-no-go.md",
        "e006c37b816822d48bb36d11b795c6bf69d8e2d9499f64f9543c312636be39b1",
    ),
    (
        "evidence_readme",
        "research/runs/b211-horizontal-gate-escape-no-go/README.md",
        "123bdad44289dfa6165d59781af5f791a1ef3d967001e27eebc4f015761b7ef5",
    ),
    (
        "certificate",
        "research/runs/b211-horizontal-gate-escape-no-go/b211-certificate.json",
        "47148dabc94d14a4c2acdcc9a979265247ea996f7d33085c45ba1ed4782be594",
    ),
)


def _certificate() -> b211.B211HorizontalGateEscapeNoGoCertificate:
    return b211.build_b211_horizontal_gate_escape_no_go(ROOT)


def _certificate_payload() -> JsonObject:
    return JSON_OBJECT_ADAPTER.validate_json(CERTIFICATE.read_bytes())


def _summary_payload() -> JsonObject:
    return JSON_OBJECT_ADAPTER.validate_json(SUMMARY.read_bytes())


def _mapping(payload: JsonObject, name: str) -> JsonObject:
    value = payload[name]
    assert isinstance(value, dict)
    return value


def _sequence(payload: JsonObject, name: str) -> list[object]:
    value = payload[name]
    assert isinstance(value, list)
    return value


def _resign_mathematics(payload: JsonObject) -> None:
    mathematics = _mapping(payload, "mathematics")
    payload["mathematical_sha256"] = hashlib.sha256(
        JSON_OBJECT_ADAPTER.dump_json(mathematics)
    ).hexdigest()


def _isolated_environment() -> ProcessEnvironment:
    environment = dict(os.environ)
    environment.pop("PYTHONPATH", None)
    environment["PYTHONNOUSERSITE"] = "1"
    return environment


def _run_isolated_cli(
    root: Path,
    command: str,
    output: Path,
    *,
    check: bool,
) -> subprocess.CompletedProcess[str]:
    bootstrap = (
        "import sys; from pathlib import Path; "
        "sys.path.insert(0, str(Path('src').resolve())); "
        "from ns_persistence.certification.horizontal_gate_escape_no_go import main; "
        f"sys.argv=['b211','{command}','.',r'{output}']; main()"
    )
    return subprocess.run(
        (sys.executable, "-I", "-B", "-c", bootstrap),
        cwd=root,
        check=check,
        capture_output=True,
        env=_isolated_environment(),
        text=True,
    )


def _copy_packet(root: Path) -> None:
    relative_paths = {
        *(path for _, path in b211.EXPECTED_EVIDENCE_ARTIFACTS),
        *(path for _, path, _ in b211.EXPECTED_B208_ARTIFACTS),
        *(path for _, path, _ in b211.EXPECTED_B210_ARTIFACTS),
        *(path for _, path, _ in b210.EXPECTED_B209_ARTIFACTS),
        str(SUMMARY.relative_to(ROOT)),
    }
    for relative_path in relative_paths:
        source = ROOT / relative_path
        destination = root / relative_path
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)
    for package in (root / "src/ns_persistence", root / "src/ns_persistence/certification"):
        package.mkdir(parents=True, exist_ok=True)
        (package / "__init__.py").write_text("")


def _resign_artifact(payload: JsonObject, role: str, path: Path) -> None:
    for artifact in _sequence(payload, "artifacts"):
        assert isinstance(artifact, dict)
        if artifact["role"] == role:
            artifact["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
            return
    raise AssertionError(f"missing artifact role: {role}")


def _assert_independent_summary_anchors(payload: JsonObject) -> None:
    observed: list[SummaryArtifactTuple] = []
    for artifact in _sequence(payload, "artifacts"):
        assert isinstance(artifact, dict)
        role = artifact["role"]
        path = artifact["path"]
        sha256 = artifact["sha256"]
        assert isinstance(role, str)
        assert isinstance(path, str)
        assert isinstance(sha256, str)
        observed.append((role, path, sha256))
    expected = (
        *EXPECTED_INDEPENDENT_SUMMARY_ARTIFACTS,
        (
            "test",
            "tests/test_b211_horizontal_gate_escape_no_go.py",
            hashlib.sha256(TEST.read_bytes()).hexdigest(),
        ),
    )
    assert tuple(observed) == expected, "B211 independent summary anchors drifted"


def _gadd(left: GaussianRational, right: GaussianRational) -> GaussianRational:
    return left[0] + right[0], left[1] + right[1]


def _gmul(left: GaussianRational, right: GaussianRational) -> GaussianRational:
    return left[0] * right[0] - left[1] * right[1], left[0] * right[1] + left[1] * right[0]


def _gscale(value: GaussianRational, scalar: Fraction) -> GaussianRational:
    return scalar * value[0], scalar * value[1]


def _vadd(left: ExactVector, right: ExactVector) -> ExactVector:
    return tuple(_gadd(a, b) for a, b in zip(left, right, strict=True))  # type: ignore[return-value]


def _dot_mode(vector: ExactVector, mode: Mode) -> GaussianRational:
    value = (Fraction(), Fraction())
    for component, wave_number in zip(vector, mode, strict=True):
        value = _gadd(value, _gscale(component, Fraction(wave_number)))
    return value


def _project(mode: Mode, vector: ExactVector) -> ExactVector:
    norm_squared = sum(component * component for component in mode)
    if norm_squared == 0:
        return vector
    coefficient = _dot_mode(vector, mode)
    return tuple(
        _gadd(value, _gscale(coefficient, Fraction(-wave_number, norm_squared)))
        for value, wave_number in zip(vector, mode, strict=True)
    )  # type: ignore[return-value]


def _independent_field(N: int) -> ExactField:
    zero = Fraction()

    def real_vector(values: tuple[Fraction, Fraction, Fraction]) -> ExactVector:
        return tuple((value, zero) for value in values)  # type: ignore[return-value]

    def multiply(vector: ExactVector, scalar: GaussianRational) -> ExactVector:
        return tuple(_gmul(scalar, value) for value in vector)  # type: ignore[return-value]

    positive: ExactField = {
        (N, 0, -N): real_vector((Fraction(1), zero, Fraction(1))),
        (-N, 0, N + 1): multiply(
            real_vector((Fraction(1), zero, Fraction(N, N + 1))), (zero, Fraction(-1))
        ),
        (0, N, -N): real_vector((zero, Fraction(1), Fraction(1))),
        (0, -N, N + 2): multiply(real_vector((Fraction(1), zero, zero)), (zero, Fraction(1))),
    }
    result = dict(positive)
    for mode, vector in positive.items():
        opposite = (-mode[0], -mode[1], -mode[2])
        result[opposite] = tuple((component[0], -component[1]) for component in vector)  # type: ignore[assignment]
    return result


def _independent_convolution(N: int) -> ExactField:
    field = _independent_field(N)
    zero_scalar = (Fraction(), Fraction())
    zero_vector = (zero_scalar, zero_scalar, zero_scalar)
    negative_i = (Fraction(), Fraction(-1))
    raw: ExactField = {}
    for left_mode, left_vector in field.items():
        for right_mode, right_vector in field.items():
            mode = tuple(left + right for left, right in zip(left_mode, right_mode, strict=True))
            output_mode = (mode[0], mode[1], mode[2])
            scalar = _gmul(negative_i, _dot_mode(left_vector, right_mode))
            contribution = tuple(_gmul(scalar, component) for component in right_vector)
            raw[output_mode] = _vadd(
                raw.get(output_mode, zero_vector),
                (contribution[0], contribution[1], contribution[2]),
            )
    return {mode: _project(mode, vector) for mode, vector in raw.items()}


@pytest.mark.parametrize("N", (2, 3, 5, 9))
def test_full_convolution_independently_certifies_horizontal_outputs_and_escape_mode(
    N: int,
) -> None:
    outputs = _independent_convolution(N)
    zero = (Fraction(), Fraction())
    nonzero = {
        mode: vector
        for mode, vector in outputs.items()
        if any(component != zero for component in vector)
    }
    horizontal = {mode: vector for mode, vector in nonzero.items() if mode[0:2] == (0, 0)}
    C_N = Fraction(2 * N + 1, N + 1)
    expected_horizontal: ExactField = {
        (0, 0, -2): ((Fraction(2), Fraction()), zero, zero),
        (0, 0, -1): ((-C_N, Fraction()), zero, zero),
        (0, 0, 1): ((-C_N, Fraction()), zero, zero),
        (0, 0, 2): ((Fraction(2), Fraction()), zero, zero),
    }

    assert horizontal == expected_horizontal
    assert outputs[(0, 0, 0)] == (zero, zero, zero)
    expected_escape = tuple((Fraction(), Fraction(4 * N, 3)) for _ in range(3))
    assert nonzero[(N, N, -2 * N)] == expected_escape
    assert dict(b211.nonzero_outputs(N)) == nonzero


@pytest.mark.parametrize(("N", "decay_exponent"), ((2, 4), (5, 8), (11, 7)))
def test_projected_family_is_exact_but_full_residual_is_nonzero(
    N: int, decay_exponent: int
) -> None:
    values = b211.projected_family_values(N, decay_exponent)
    (
        a1,
        C_N,
        _H1,
        _D1,
        _E1,
        _E2,
        A1_squared,
        A2_squared,
        beta,
        rayleigh,
        residual_e3,
        residual_2e3,
        nonhorizontal_squared,
    ) = values

    assert a1 == Fraction(1) + Fraction(1, N ** (2 * decay_exponent - 2))
    assert C_N == Fraction(2 * N + 1, N + 1)
    assert A1_squared > 0
    assert A2_squared == C_N * A1_squared / (2 * a1)
    assert beta == Fraction(8, 3) * A2_squared
    assert rayleigh == Fraction(5, 2)
    assert residual_e3 == 0
    assert residual_2e3 == 0
    assert nonhorizontal_squared == Fraction(16, 3) * N * N * A1_squared * A2_squared
    assert nonhorizontal_squared > 0


def test_quadratic_gate_and_sequential_superquadratic_theorem_are_exactly_scoped() -> None:
    mathematics = _certificate().mathematics
    gate = mathematics.horizontal_gate
    sequential = mathematics.sequential_no_go

    assert gate.shear_split == "v=S+r_with_S=Pi_h_v_and_r=Qv"
    assert gate.identity.startswith("Pi_h*N(v)=Pi_h*N(r)")
    assert "norm(g0)^2=9/4" in gate.ell
    assert "norm(g0_prime)_infinity<=9/2" in gate.sharp_bound
    assert "ell((L-lambda(v))*v)>1/2" in gate.neighborhood
    assert "ell((L-lambda(v))*v)>=1/2" in gate.conclusion
    assert gate.conclusion.endswith("<=2*norm(Q(v-v0))_L2^2")
    assert "epsilon_j>0" in sequential.epsilon_positive
    assert "Rellich_strong" in sequential.compactness
    assert "B208" in sequential.kernel_use
    assert sequential.conclusion == "beta_j/epsilon_j^2_to_zero"


def test_inverse_abstract_model_tail_and_heuristic_boundaries_are_preserved() -> None:
    mathematics = _certificate().mathematics

    assert "Theta(delta^4)" in mathematics.inverse_no_go.quasimode_ratio
    assert "not_closed" in mathematics.inverse_no_go.nonclosed_range
    assert "Theta(N^-1)" in mathematics.inverse_no_go.fourier_witness
    assert mathematics.abstract_model.degree == 2
    assert "n^(-3/2)*e_n" in mathematics.abstract_model.escaping_roots
    assert "do_not_by_themselves_exclude" in mathematics.abstract_model.logical_conclusion
    assert mathematics.tail_envelope.inequality == ("T1(2R)<=4*A0/(abs(beta)*R)*T1(R)")
    assert "1/abs(beta)" in mathematics.tail_envelope.boundary
    assert mathematics.heuristic.theorem_status.startswith("heuristic_only")
    assert "not_excluded" in mathematics.heuristic.loophole


def test_truth_boundary_never_promotes_the_projected_family_to_a_root() -> None:
    mathematics = _certificate().mathematics
    truth = mathematics.truth

    assert mathematics.projected_family.projected_equation_only
    assert not mathematics.projected_family.full_root
    assert truth.horizontal_identity_and_quadratic_bound_certified
    assert truth.projected_high_pair_family_certified
    assert truth.nonhorizontal_residual_nonzero_certified
    assert not truth.high_pair_full_root_certified
    assert not truth.nonhorizontal_equations_solved
    assert not truth.exact_nonzero_beta_root_constructed
    assert not truth.infinite_support_root_excluded
    assert not truth.branch_existence_certified
    assert not truth.continuation_certified
    assert not truth.all_data_global_regularity_certified
    assert not truth.clay_problem_solved
    assert not truth.literature_novelty_claimed


def test_sealed_dependencies_are_exact_and_canonically_verified() -> None:
    dependency = _certificate().mathematics.dependency

    b211.verify_dependencies(ROOT)
    assert dependency.b208_commit == "e5a9941"
    assert dependency.b208_tag == "breakthrough-208-shear-kernel-taylor-obstruction"
    assert dependency.b208_mathematical_sha256 == b211.B208_MATHEMATICAL_SHA256
    assert len(dependency.b208_artifacts) == 7
    assert dependency.b210_commit == "c383908"
    assert dependency.b210_tag == "breakthrough-210-finite-mode-eigenstate-isolation"
    assert dependency.b210_mathematical_sha256 == b211.B210_MATHEMATICAL_SHA256
    assert len(dependency.b210_artifacts) == 7


@pytest.mark.parametrize(
    ("mutation", "message"),
    (
        ("identity", "Input should be"),
        ("root", "Input should be False"),
        ("residual", "Input should be True"),
        ("sequential", "Input should be"),
        ("inverse", "Input should be True"),
        ("heuristic", "Input should be"),
        ("dependency", "dependency artifact closure drifted"),
        ("clay", "Input should be False"),
    ),
)
def test_resigned_mathematical_mutations_are_rejected(mutation: str, message: str) -> None:
    payload = _certificate_payload()
    mathematics = _mapping(payload, "mathematics")
    if mutation == "identity":
        _mapping(mathematics, "horizontal_gate")["identity"] = "assumed"
    elif mutation == "root":
        _mapping(mathematics, "projected_family")["full_root"] = True
    elif mutation == "residual":
        _mapping(mathematics, "truth")["nonhorizontal_residual_nonzero_certified"] = False
    elif mutation == "sequential":
        _mapping(mathematics, "sequential_no_go")["conclusion"] = "beta=O(epsilon^2)"
    elif mutation == "inverse":
        _mapping(mathematics, "truth")["no_uniform_inverse_certified"] = False
    elif mutation == "heuristic":
        _mapping(mathematics, "heuristic")["theorem_status"] = "theorem"
    elif mutation == "dependency":
        dependency = _mapping(mathematics, "dependency")
        artifacts = _sequence(dependency, "b210_artifacts")
        source = artifacts[0]
        assert isinstance(source, dict)
        source["sha256"] = "0" * 64
    else:
        assert mutation == "clay"
        _mapping(mathematics, "truth")["clay_problem_solved"] = True
    _resign_mathematics(payload)

    with pytest.raises(ValidationError, match=message):
        b211.B211HorizontalGateEscapeNoGoCertificate.model_validate_json(
            JSON_OBJECT_ADAPTER.dump_json(payload), strict=True
        )


def test_certificate_is_strict_frozen_and_schema_forbids_extras() -> None:
    certificate = _certificate()

    assert certificate.__class__.model_config["strict"] is True
    assert certificate.__class__.model_config["frozen"] is True
    with pytest.raises(ValidationError, match="Extra inputs are not permitted"):
        b211.B211HorizontalGateEscapeNoGoCertificate.model_validate(
            certificate.model_dump() | {"unexpected": True}, strict=True
        )
    schema = certificate.__class__.model_json_schema()
    assert schema["additionalProperties"] is False


def test_certificate_and_summary_rebuild_byte_for_byte(tmp_path: Path) -> None:
    certificate = _certificate()
    rebuilt = tmp_path / "certificate.json"
    rebuilt.write_text(certificate.model_dump_json(indent=2) + "\n")

    assert rebuilt.read_bytes() == CERTIFICATE.read_bytes()
    assert certificate.target_source_sha256 == hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    assert certificate.mathematical_sha256 == EXPECTED_MATHEMATICAL_SHA256
    summary = b211.build_b211_summary(ROOT)
    assert summary.model_dump_json(indent=2) + "\n" == SUMMARY.read_text()
    assert b211.verify_b211_summary(ROOT, SUMMARY) == summary


def test_summary_has_exact_order_and_independent_literal_anchors() -> None:
    _assert_independent_summary_anchors(_summary_payload())


def test_fresh_isolated_builds_are_byte_identical(tmp_path: Path) -> None:
    standalone = tmp_path / "b211-only"
    _copy_packet(standalone)
    certificate = standalone / CERTIFICATE.relative_to(ROOT)
    summary = standalone / SUMMARY.relative_to(ROOT)

    _run_isolated_cli(standalone, "build", certificate.relative_to(standalone), check=True)
    _run_isolated_cli(standalone, "summary", summary.relative_to(standalone), check=True)
    _run_isolated_cli(standalone, "verify", summary.relative_to(standalone), check=True)

    assert certificate.read_bytes() == CERTIFICATE.read_bytes()
    assert summary.read_bytes() == SUMMARY.read_bytes()


def test_verifier_rejects_deleted_dependency(tmp_path: Path) -> None:
    standalone = tmp_path / "deleted-dependency"
    _copy_packet(standalone)
    dependency = standalone / b211.EXPECTED_B208_ARTIFACTS[1][1]
    dependency.unlink()

    with pytest.raises(FileNotFoundError):
        b211.verify_b211_summary(standalone, standalone / SUMMARY.relative_to(ROOT))


def test_verifier_rejects_coordinated_proof_and_summary_resign(tmp_path: Path) -> None:
    standalone = tmp_path / "proof-resign"
    _copy_packet(standalone)
    proof = standalone / PROOF.relative_to(ROOT)
    proof.write_bytes(proof.read_bytes() + b"\n")
    summary = standalone / SUMMARY.relative_to(ROOT)
    payload = JSON_OBJECT_ADAPTER.validate_json(summary.read_bytes())
    _resign_artifact(payload, "proof", proof)
    summary.write_bytes(JSON_OBJECT_ADAPTER.dump_json(payload, indent=2) + b"\n")

    with pytest.raises(ValueError, match="independent artifact digest mismatch: proof"):
        b211.verify_b211_summary(standalone, summary)


def test_copied_cli_rejects_coordinated_source_and_summary_resign(tmp_path: Path) -> None:
    standalone = tmp_path / "source-resign"
    _copy_packet(standalone)
    source = standalone / SOURCE.relative_to(ROOT)
    source.write_bytes(source.read_bytes() + b"\n")
    summary = standalone / SUMMARY.relative_to(ROOT)
    payload = JSON_OBJECT_ADAPTER.validate_json(summary.read_bytes())
    _resign_artifact(payload, "python_source", source)
    summary.write_bytes(JSON_OBJECT_ADAPTER.dump_json(payload, indent=2) + b"\n")

    result = _run_isolated_cli(standalone, "verify", summary.relative_to(standalone), check=False)
    assert result.returncode != 0
    assert "B211 canonical certificate bytes drifted" in result.stderr


def test_proof_research_and_readme_preserve_the_stop_line() -> None:
    proof = " ".join(PROOF.read_text().split())
    research = " ".join(RESEARCH.read_text().split())
    readme = " ".join(EVIDENCE_README.read_text().split())

    assert "\\Pi_hN(v)=\\Pi_hN(r)" in proof
    assert "\\frac{4i}{3}NA_1A_2" in proof
    assert "is never asserted to be a root" in proof
    assert "\\beta_j}{\\epsilon_j^2}" in proof
    assert "logical countermodel" in proof
    assert "nonhorizontal equations remain unsolved" in proof
    assert "not a root" in research
    assert "heuristic only" in research
    assert "no exact" in readme
    assert "no Clay claim" in readme


def test_artifact_paths_are_complete_and_exist() -> None:
    expected = (SOURCE, PROOF, RESEARCH, EVIDENCE_README, CERTIFICATE, TEST, SUMMARY)
    assert all(path.is_file() for path in expected)
