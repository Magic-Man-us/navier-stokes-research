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

from ns_persistence.certification.periodized_gaussian_ray_optimum import (
    PROMOTED_ARTIFACT_PATHS,
    B182DependencyPaths,
    B182EvidenceSummary,
    B182OnePeakPeriodizedGaussianCertificate,
    build_b182_one_peak_periodized_gaussian,
    build_b182_summary,
)

type Monomial = tuple[int, int, int]
type Polynomial = dict[Monomial, Fraction]
type PolynomialVector = tuple[Polynomial, Polynomial, Polynomial]

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "research/runs/b182-one-peak-periodized-gaussian-ray-optimum"
CERTIFICATE = EVIDENCE / "b182-one-peak-periodized-gaussian-ray-optimum.json"
SUMMARY = EVIDENCE / "b182-summary.json"
PROOF = ROOT / "proofs/b182-one-peak-periodized-gaussian-ray-optimum.md"
DESIGN_REVIEW = ROOT / "research/b182-one-peak-periodized-gaussian-ray-optimum.md"
README = EVIDENCE / "README.md"
SOURCE = ROOT / "src/ns_persistence/certification/periodized_gaussian_ray_optimum.py"
LAMBDA = 10_000_000
H_RATIO = Fraction(8013, 65_536)
E_RATIO = Fraction(87_129, 65_536)
D_RATIO = Fraction(1_316_919, 32_768)
S_RATIO = Fraction(185, 7776)
Q_D = Fraction(
    177_009_501_798_029_142_866_914_181_120_000,
    254_051_444_187_062_923_611_805_981_900_241_552_808_587_289,
)
Q_H = Fraction(
    177_009_501_798_029_142_866_914_181_120_000,
    353_142_848_046_167_144_634_886_775_570_590_434_067_623_363,
)

TEST_EXPECTED_DEPENDENCIES: tuple[tuple[str, str, str], ...] = (
    (
        "b181_python_source",
        "src/ns_persistence/certification/stationary_shape_kinetic_contact_exclusion.py",
        "ce715f4f40d6e4e88f31379bb83ebfafa8d0fe21e2989d25df7b454a60db84ef",
    ),
    (
        "b181_proof",
        "proofs/b181-kinetic-contact-exclusion.md",
        "23af65f1d04d0172f2f2dfa0adde82ab53f85cd6b632c6927224ed6cd490d8e7",
    ),
    (
        "b181_certificate",
        "research/runs/b181-kinetic-contact-exclusion/b181-kinetic-contact-exclusion.json",
        "c370c6c09732abb46c2a1a835f140dd962c9b0bc4ad056a7ccd3dc0f7e9ace2d",
    ),
    (
        "b181_summary",
        "research/runs/b181-kinetic-contact-exclusion/b181-summary.json",
        "33f6a8245d16db2a3378e6e7a389259d1e38c4bee410b046160d6d7960a32c08",
    ),
    (
        "compact_positive_stretching_proof",
        "proofs/stretching-envelope-variational-dichotomy.md",
        "d1217c83020ec91e55c8213c77373feeedfc9867021da412239a0e738674dbed",
    ),
    (
        "localized_critical_scaling_proof",
        "proofs/stationary-sequence-compactness-tail.md",
        "884d912f994870fcaae1ddc7f8b7e0511064ed3040947a0e83ff7200decfa7f4",
    ),
)

TEST_EXPECTED_EXECUTION_CLOSURE: tuple[tuple[str, str, str, str], ...] = (
    (
        "ns_persistence_package_init",
        "ns_persistence",
        "src/ns_persistence/__init__.py",
        "3172ab29115e925501591239b3b9f0b3a3761fd9f94b9d7cfb7aee5078878cb4",
    ),
    (
        "certification_package_init",
        "ns_persistence.certification",
        "src/ns_persistence/certification/__init__.py",
        "3c6dbc8a8e403b7bc9c77677d137c8ef51b02f4e6107d13cfdb285285a299213",
    ),
    (
        "genuinely_3d_module",
        "ns_persistence.certification.genuinely_3d",
        "src/ns_persistence/certification/genuinely_3d.py",
        "dde05de014b9dcd8c1a2306f3c9d278689c5d6786e4b48d39b83762b48fed422",
    ),
    (
        "intervals_module",
        "ns_persistence.certification.intervals",
        "src/ns_persistence/certification/intervals.py",
        "c51fe17ec80564ea2f27d89b24d138de433b0da2a0573dcc9a566bd09981b480",
    ),
    (
        "local_persistence_module",
        "ns_persistence.certification.local_persistence",
        "src/ns_persistence/certification/local_persistence.py",
        "0df82f9b7b814dd2484e6fdfa67523d5b173d138f3a25b388eb9e1c0b144f76e",
    ),
    (
        "diagnostics_module",
        "ns_persistence.diagnostics",
        "src/ns_persistence/diagnostics.py",
        "02212cdc8e1c22cd93f4271aa105dff52dc4dc6cb54c0737e2913fb7bffc9e71",
    ),
    (
        "lattice_module",
        "ns_persistence.lattice",
        "src/ns_persistence/lattice.py",
        "facbbaf6fe23d829ce80f0c2ba046640850fc634cb5cbf5e4ecc33f1f52a5b45",
    ),
    (
        "mode_networks_module",
        "ns_persistence.mode_networks",
        "src/ns_persistence/mode_networks.py",
        "167aded3339fcee77788847dde2cdc7af1ea0fe37a4a42ece5b28a6a17122854",
    ),
    (
        "models_module",
        "ns_persistence.models",
        "src/ns_persistence/models.py",
        "8e6b754384d82a19afb3028b8e3e5e6801a21019ce9d1bd6f4e7755cca302462",
    ),
    (
        "optimizers_module",
        "ns_persistence.optimizers",
        "src/ns_persistence/optimizers.py",
        "12550c00b2fc2b8252915650bc9d02187e12fca10923e50ab2b6c4dda5d3eeff",
    ),
    (
        "sparse_diagnostics_module",
        "ns_persistence.sparse_diagnostics",
        "src/ns_persistence/sparse_diagnostics.py",
        "eff3bc65d228a9ab7bebbc10144c09880280d4a83c73fdf09ac6c3047378e483",
    ),
    (
        "spectral_module",
        "ns_persistence.spectral",
        "src/ns_persistence/spectral.py",
        "37201c33c531ca2962cc0559636c6a8c10f759a40ddbc94ba4dee75534929708",
    ),
    (
        "triads_module",
        "ns_persistence.triads",
        "src/ns_persistence/triads.py",
        "e5adf901ec348bc09d5f3e117f782afc3170aaa1366d6baa22cb5e43de803911",
    ),
    (
        "types_module",
        "ns_persistence.types",
        "src/ns_persistence/types.py",
        "6e834b200ebe584fe85f81b12c5d98ba1e7cee2c6b076e35347a47eceb65f416",
    ),
)

EXPECTED_B182_SOURCE_SHA256 = "1d11868e8ca76d82225fb10ac8331810675ad62ea610c6f96370651217f30b43"
EXPECTED_CERTIFICATE_SHA256 = "566e7cbeb66930dc44f5ef07289470e8416c4f79ffd1071102b2378fb39aedef"
EXPECTED_SUMMARY_SHA256 = "6ab3c0725dec0093e27155e8bb03eea8f392a5667e351f80d586b557948cdcdf"
EXPECTED_MATHEMATICAL_SHA256 = "a49bd995c7c90cbe51a9fafdfd7c2ceab108820bcedd557dbc2f26f87929d2e6"
EXPECTED_ARTIFACT_HASHES: tuple[tuple[str, str], ...] = (
    (
        "src/ns_persistence/certification/periodized_gaussian_ray_optimum.py",
        "1d11868e8ca76d82225fb10ac8331810675ad62ea610c6f96370651217f30b43",
    ),
    (
        "proofs/b182-one-peak-periodized-gaussian-ray-optimum.md",
        "fb99042e6b1514ecf196fdefddd5f45ffcf7e0738642027a35b981ec5c82f01b",
    ),
    (
        "research/b182-one-peak-periodized-gaussian-ray-optimum.md",
        "417bcd05bd030db37de98208ec188fd98b9e2d9fbe9acb7a359ab4ed7ff92b2f",
    ),
    (
        "research/runs/b182-one-peak-periodized-gaussian-ray-optimum/README.md",
        "10144c6a8e9acca6f61ef180fdf02a6bcba0c452afd55055484197d582eaeb1c",
    ),
    (
        "research/runs/b182-one-peak-periodized-gaussian-ray-optimum/"
        "b182-one-peak-periodized-gaussian-ray-optimum.json",
        "566e7cbeb66930dc44f5ef07289470e8416c4f79ffd1071102b2378fb39aedef",
    ),
)

JSON_OBJECT_ADAPTER = TypeAdapter(dict[str, object])
FRESH_EXECUTION_ADAPTER = TypeAdapter(list[tuple[str, str, str]])


def _add(left: Polynomial, right: Polynomial) -> Polynomial:
    result = left.copy()
    for monomial, coefficient in right.items():
        result[monomial] = result.get(monomial, Fraction(0)) + coefficient
        if not result[monomial]:
            del result[monomial]
    return result


def _scale(polynomial: Polynomial, scalar: int) -> Polynomial:
    return {monomial: scalar * coefficient for monomial, coefficient in polynomial.items()}


def _multiply(left: Polynomial, right: Polynomial) -> Polynomial:
    result: Polynomial = {}
    for first, first_coefficient in left.items():
        for second, second_coefficient in right.items():
            monomial: Monomial = (
                first[0] + second[0],
                first[1] + second[1],
                first[2] + second[2],
            )
            result[monomial] = (
                result.get(monomial, Fraction(0)) + first_coefficient * second_coefficient
            )
    return result


def _derivative(polynomial: Polynomial, axis: int) -> Polynomial:
    result: Polynomial = {}
    for monomial, coefficient in polynomial.items():
        if not monomial[axis]:
            continue
        differentiated = list(monomial)
        differentiated[axis] -= 1
        result[(differentiated[0], differentiated[1], differentiated[2])] = (
            coefficient * monomial[axis]
        )
    return result


def _coordinate(polynomial: Polynomial, axis: int) -> Polynomial:
    result: Polynomial = {}
    for monomial, coefficient in polynomial.items():
        shifted = list(monomial)
        shifted[axis] += 1
        result[(shifted[0], shifted[1], shifted[2])] = coefficient
    return result


def _gaussian_derivative(polynomial: Polynomial, axis: int) -> Polynomial:
    return _add(_derivative(polynomial, axis), _scale(_coordinate(polynomial, axis), -2))


def _curl(field: PolynomialVector) -> PolynomialVector:
    values = []
    for axis in range(3):
        positive = _gaussian_derivative(field[(axis + 2) % 3], (axis + 1) % 3)
        negative = _gaussian_derivative(field[(axis + 1) % 3], (axis + 2) % 3)
        values.append(_add(positive, _scale(negative, -1)))
    return (values[0], values[1], values[2])


def _gradient(
    field: PolynomialVector,
) -> tuple[PolynomialVector, PolynomialVector, PolynomialVector]:
    return (
        (
            _gaussian_derivative(field[0], 0),
            _gaussian_derivative(field[1], 0),
            _gaussian_derivative(field[2], 0),
        ),
        (
            _gaussian_derivative(field[0], 1),
            _gaussian_derivative(field[1], 1),
            _gaussian_derivative(field[2], 1),
        ),
        (
            _gaussian_derivative(field[0], 2),
            _gaussian_derivative(field[1], 2),
            _gaussian_derivative(field[2], 2),
        ),
    )


def _odd_double_factorial(maximum: int) -> int:
    result = 1
    for value in range(1, maximum + 1, 2):
        result *= value
    return result


def _moment(power: int, rate: int) -> Fraction:
    assert power % 2 == 0
    return Fraction(_odd_double_factorial(power - 1), (2 * rate) ** (power // 2))


def _integral_ratio(polynomial: Polynomial, rate: int) -> Fraction:
    result = Fraction(0)
    for monomial, coefficient in polynomial.items():
        if any(power % 2 for power in monomial):
            continue
        moment = Fraction(1)
        for power in monomial:
            moment *= _moment(power, rate)
        result += coefficient * moment
    return result


def _independent_invariants() -> tuple[Fraction, Fraction, Fraction, Fraction]:
    potential: PolynomialVector = (
        {},
        {(3, 0, 2): Fraction(-1)},
        {(3, 3, 2): Fraction(-1)},
    )
    velocity = _curl(potential)
    vorticity = _curl(velocity)
    grad_velocity = _gradient(velocity)
    grad_vorticity = _gradient(vorticity)
    kinetic = sum(
        (_integral_ratio(_multiply(row, row), 2) for row in velocity),
        start=Fraction(0),
    ) / Fraction(2)
    enstrophy = sum(
        (_integral_ratio(_multiply(row, row), 2) for row in vorticity),
        start=Fraction(0),
    ) / Fraction(2)
    dissipation = sum(
        (
            _integral_ratio(_multiply(row, row), 2)
            for gradient_row in grad_vorticity
            for row in gradient_row
        ),
        start=Fraction(0),
    )
    stretching = Fraction(0)
    for axis in range(3):
        for component in range(3):
            stretching += _integral_ratio(
                _multiply(
                    _multiply(vorticity[axis], grad_velocity[axis][component]),
                    vorticity[component],
                ),
                3,
            )
    return kinetic, enstrophy, dissipation, stretching


def _shift_multiplier(degree: int, rate: int) -> Fraction:
    moment = _moment(degree, rate)
    centered = Fraction(2 ** (degree - 1)) * (1 + Fraction(3**degree) * moment)
    return Fraction(2 ** (degree - 1)) * (centered + 1)


def _quadratic_tail(cap: int, degree: int, base: Fraction, *, half: bool) -> Fraction:
    total_degree = 2 * degree
    shell_power = total_degree + 2
    inverse_power = 80 - shell_power
    exp_upper = Fraction(factorial(40), (18 * LAMBDA**2) ** 40)
    tail = (
        26
        * cap**2
        * _shift_multiplier(total_degree, 2)
        * (12 * LAMBDA) ** total_degree
        * exp_upper
        * Fraction(inverse_power, inverse_power - 1)
    )
    relative_tail: Fraction = tail / (2 * base if half else base)
    return relative_tail


def _cubic_tail() -> Fraction:
    total_degree = 30
    inverse_power = 80 - (total_degree + 6)
    exp_upper = Fraction(factorial(40), (12 * LAMBDA**2) ** 40)
    tail = (
        729
        * 880**2
        * 1320
        * _shift_multiplier(total_degree, 3)
        * (24 * LAMBDA) ** total_degree
        * exp_upper
        * Fraction(inverse_power, inverse_power - 1)
    )
    relative_tail: Fraction = tail / S_RATIO
    return relative_tail


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _payload() -> dict[str, object]:
    return JSON_OBJECT_ADAPTER.validate_json(CERTIFICATE.read_text(), strict=True)


def _summary_payload() -> dict[str, object]:
    return JSON_OBJECT_ADAPTER.validate_json(SUMMARY.read_text(), strict=True)


def _section(value: object, name: str) -> dict[str, object]:
    assert isinstance(value, dict)
    section = value[name]
    assert isinstance(section, dict)
    return section


def _list(value: object) -> list[object]:
    assert isinstance(value, list)
    return value


def _object(value: object) -> dict[str, object]:
    assert isinstance(value, dict)
    return value


def _validate_payload(payload: dict[str, object]) -> B182OnePeakPeriodizedGaussianCertificate:
    return B182OnePeakPeriodizedGaussianCertificate.model_validate_json(
        json.dumps(payload), strict=True
    )


def _validate_summary(payload: dict[str, object]) -> B182EvidenceSummary:
    return B182EvidenceSummary.model_validate_json(json.dumps(payload), strict=True)


def _resign(payload: dict[str, object]) -> None:
    mathematical = {
        key: value
        for key, value in payload.items()
        if key not in {"schema_version", "mathematical_sha256"}
    }
    payload["mathematical_sha256"] = hashlib.sha256(
        json.dumps(mathematical, separators=(",", ":")).encode()
    ).hexdigest()


def _assert_certificate_error(
    payload: dict[str, object],
    location: tuple[str | int, ...],
    *,
    resign: bool = False,
) -> None:
    if resign:
        _resign(payload)
    with pytest.raises(ValidationError) as caught:
        _validate_payload(payload)
    assert location in tuple(tuple(row["loc"]) for row in caught.value.errors())


def _assert_summary_error(payload: dict[str, object], location: tuple[str | int, ...]) -> None:
    with pytest.raises(ValidationError) as caught:
        _validate_summary(payload)
    assert location in tuple(tuple(row["loc"]) for row in caught.value.errors())


def _certificate() -> B182OnePeakPeriodizedGaussianCertificate:
    assert _sha256(CERTIFICATE) == EXPECTED_CERTIFICATE_SHA256
    certificate = B182OnePeakPeriodizedGaussianCertificate.model_validate_json(
        CERTIFICATE.read_text(), strict=True
    )
    assert certificate.mathematical_sha256 == EXPECTED_MATHEMATICAL_SHA256
    return certificate


def _b181_summary_artifact_paths() -> set[str]:
    summary_path = ROOT / TEST_EXPECTED_DEPENDENCIES[3][1]
    summary = JSON_OBJECT_ADAPTER.validate_json(summary_path.read_text(), strict=True)
    paths: set[str] = set()
    for row in _list(summary["artifacts"]):
        paths.add(str(_object(row)["path"]))
    return paths


def _copy_dependency_closure(target: Path) -> None:
    paths = {row[1] for row in TEST_EXPECTED_DEPENDENCIES}
    paths.update(row[2] for row in TEST_EXPECTED_EXECUTION_CLOSURE)
    paths.update(_b181_summary_artifact_paths())
    for relative_path in paths:
        destination = target / relative_path
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / relative_path, destination)


def test_b182_source_builds_and_independent_gaussian_calculus_matches() -> None:
    certificate = build_b182_one_peak_periodized_gaussian(B182DependencyPaths(root=ROOT))
    assert _independent_invariants() == (H_RATIO, E_RATIO, D_RATIO, S_RATIO)
    invariants = certificate.euclidean_invariants
    assert invariants.kinetic_energy_ratio.as_fraction() == H_RATIO
    assert invariants.enstrophy_ratio.as_fraction() == E_RATIO
    assert invariants.dissipation_ratio.as_fraction() == D_RATIO
    assert invariants.stretching_ratio.as_fraction() == S_RATIO > 0
    assert certificate.polynomial_majorants.model_dump() == {
        "w_actual_l1": 19,
        "w_cap": 40,
        "w_degree": 9,
        "vorticity_actual_l1": 146,
        "vorticity_cap": 880,
        "vorticity_degree": 10,
        "grad_vorticity_actual_l1": 1870,
        "grad_vorticity_cap": 31_680,
        "grad_vorticity_degree": 11,
        "grad_w_actual_l1": 236,
        "grad_w_cap": 1320,
        "grad_w_degree": 10,
    }


def test_b182_independent_integral_test_tails_are_below_one_percent() -> None:
    certificate = build_b182_one_peak_periodized_gaussian(B182DependencyPaths(root=ROOT))
    expected = (
        _quadratic_tail(40, 9, H_RATIO, half=True),
        _quadratic_tail(880, 10, E_RATIO, half=True),
        _quadratic_tail(31_680, 11, D_RATIO, half=False),
        _cubic_tail(),
    )
    observed = (
        certificate.image_tails.kinetic_energy_relative_tail_upper.as_fraction(),
        certificate.image_tails.enstrophy_relative_tail_upper.as_fraction(),
        certificate.image_tails.dissipation_relative_tail_upper.as_fraction(),
        certificate.image_tails.stretching_relative_tail_upper.as_fraction(),
    )
    assert observed == expected
    assert all(value < Fraction(1, 100) for value in observed)


def test_b182_rejects_reversed_reciprocal_shell_reasoning() -> None:
    shell = 3
    power = 7
    assert shell**power <= 2 ** (power * (shell - 1))
    assert Fraction(1, shell**power) >= Fraction(1, 2 ** (power * (shell - 1)))
    assert (
        "integral_test"
        in build_b182_one_peak_periodized_gaussian(
            B182DependencyPaths(root=ROOT)
        ).image_tails.model_dump()
    )


def test_b182_xi_theta_and_static_contact_compatibility_are_exact() -> None:
    certificate = build_b182_one_peak_periodized_gaussian(B182DependencyPaths(root=ROOT))
    q_d = Fraction(8, 3**6) * S_RATIO**4 / (E_RATIO**4 * D_RATIO**2)
    q_h = Fraction(16, 3**6) * S_RATIO**4 / (E_RATIO**2 * D_RATIO**3 * H_RATIO)
    theta_q = Fraction(16, 3**6) * S_RATIO**4 / (E_RATIO**3 * D_RATIO**3)
    assert q_d == Q_D == certificate.xi_gate.q_d.as_fraction()
    assert q_h == Q_H == certificate.xi_gate.q_h.as_fraction()
    relative_lower = Fraction(99, 100)
    relative_upper = Fraction(101, 100)
    xi_h_lower = 3 * q_h * LAMBDA**2 * relative_lower**4 / relative_upper**6
    theta_lower = 3 * theta_q * relative_lower**4 / relative_upper**6
    theta_upper = 4 * theta_q * relative_upper**4 / relative_lower**6
    assert xi_h_lower == certificate.xi_gate.xi_h_certified_lower.as_fraction() > 136
    assert Fraction(1, 10**14) < theta_lower
    assert theta_lower == certificate.xi_gate.theta_lower.as_fraction()
    assert theta_upper == certificate.xi_gate.theta_upper.as_fraction() < 1
    g_100_upper = Fraction(101 * factorial(20), 100**20)
    assert g_100_upper == Fraction(
        1_499_774_797_521,
        61_035_156_250_000_000_000_000_000_000_000,
    )
    assert g_100_upper < Fraction(1, 10**14) < theta_lower
    assert certificate.algebraic_contact.static_algebraic_contact_certified
    assert not certificate.algebraic_contact.forward_preimage_or_first_contact_certified


def test_b182_primitive_mode_and_truth_boundary_remain_narrow() -> None:
    certificate = build_b182_one_peak_periodized_gaussian(B182DependencyPaths(root=ROOT))
    assert Fraction(0) < Fraction(1, LAMBDA**2) < 6
    assert certificate.primitive_fourier.velocity_third_component_nonzero
    assert certificate.primitive_fourier.nontrivial_isotropic_integer_replication_excluded
    truth = certificate.truth
    assert truth.kinetically_compatible_algebraic_contact_certified
    assert not truth.first_contact_certified
    assert not truth.contact_derivative_sign_certified
    assert not truth.reachability_certified
    assert not truth.nse_trajectory_constructed
    assert not truth.nse_regularity_certified
    assert not truth.clay_problem_solved
    assert truth.verdict == (
        "EXACT_ONE_PEAK_PERIODIZED_GAUSSIAN_KINETICALLY_COMPATIBLE_ALGEBRAIC_CONTACT_ONLY"
    )


def test_b182_certificate_and_summary_rebuild_byte_identically() -> None:
    certificate = _certificate()
    replay = build_b182_one_peak_periodized_gaussian(B182DependencyPaths(root=ROOT))
    assert replay == certificate
    assert replay.model_dump_json(indent=2) + "\n" == CERTIFICATE.read_text()
    assert tuple((row.role, row.path, row.sha256) for row in replay.source.dependencies) == (
        TEST_EXPECTED_DEPENDENCIES
    )
    assert (
        tuple(
            (row.role, row.module, row.path, row.sha256) for row in replay.source.execution_closure
        )
        == TEST_EXPECTED_EXECUTION_CLOSURE
    )

    assert _sha256(SUMMARY) == EXPECTED_SUMMARY_SHA256
    summary = B182EvidenceSummary.model_validate_json(SUMMARY.read_text(), strict=True)
    rebuilt_summary = build_b182_summary(ROOT, PROOF, DESIGN_REVIEW, README, CERTIFICATE)
    assert rebuilt_summary == summary
    assert rebuilt_summary.model_dump_json(indent=2) + "\n" == SUMMARY.read_text()
    assert tuple((row.path, row.sha256) for row in summary.artifacts) == EXPECTED_ARTIFACT_HASHES
    for relative_path, expected_sha256 in EXPECTED_ARTIFACT_HASHES:
        assert _sha256(ROOT / relative_path) == expected_sha256


def test_b182_test_side_raw_json_resigning_matches_unmodified_certificate() -> None:
    payload = _payload()
    expected = payload["mathematical_sha256"]
    _resign(payload)
    assert payload["mathematical_sha256"] == expected
    assert _validate_payload(payload) == _certificate()


def test_b182_dependency_closure_rejects_missing_changed_and_b181_summary_artifact_bytes(
    tmp_path: Path,
) -> None:
    _copy_dependency_closure(tmp_path)
    missing = tmp_path / TEST_EXPECTED_DEPENDENCIES[2][1]
    missing.unlink()
    with pytest.raises(FileNotFoundError, match="dependency is missing"):
        build_b182_one_peak_periodized_gaussian(B182DependencyPaths(root=tmp_path))

    _copy_dependency_closure(tmp_path)
    changed = tmp_path / TEST_EXPECTED_DEPENDENCIES[0][1]
    changed.write_bytes(changed.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="dependency drifted"):
        build_b182_one_peak_periodized_gaussian(B182DependencyPaths(root=tmp_path))

    _copy_dependency_closure(tmp_path)
    b181_readme = tmp_path / "research/runs/b181-kinetic-contact-exclusion/README.md"
    b181_readme.write_bytes(b181_readme.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="summary artifact drifted"):
        build_b182_one_peak_periodized_gaussian(B182DependencyPaths(root=tmp_path))


def test_b182_execution_closure_rejects_missing_and_changed_bytes(tmp_path: Path) -> None:
    _copy_dependency_closure(tmp_path)
    missing = tmp_path / TEST_EXPECTED_EXECUTION_CLOSURE[0][2]
    missing.unlink()
    with pytest.raises(FileNotFoundError, match="execution-closure artifact is missing"):
        build_b182_one_peak_periodized_gaussian(B182DependencyPaths(root=tmp_path))

    _copy_dependency_closure(tmp_path)
    changed = tmp_path / TEST_EXPECTED_EXECUTION_CLOSURE[-1][2]
    changed.write_bytes(changed.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="execution-closure artifact drifted"):
        build_b182_one_peak_periodized_gaussian(B182DependencyPaths(root=tmp_path))


def test_b182_fresh_python_m_build_executes_exact_locked_project_module_set(
    tmp_path: Path,
) -> None:
    certificate_output = tmp_path / "fresh-certificate.json"
    closure_output = tmp_path / "fresh-execution-closure.json"
    observer_directory = tmp_path / "observer"
    observer_directory.mkdir()
    observer = observer_directory / "sitecustomize.py"
    observer.write_text(
        """
import atexit
import hashlib
import json
import os
from pathlib import Path
import sys

root = Path(os.environ["B182_IMPORT_ROOT"]).resolve()
output = Path(os.environ["B182_IMPORT_OUTPUT"]).resolve()
source_root = (root / "src/ns_persistence").resolve()
target_path = (
    source_root / "certification/periodized_gaussian_ray_optimum.py"
).resolve()
target_name = "ns_persistence.certification.periodized_gaussian_ray_optimum"


def record_execution_closure() -> None:
    rows = []
    for loaded_name, loaded_module in tuple(sys.modules.items()):
        loaded_file = getattr(loaded_module, "__file__", None)
        if loaded_file is None:
            continue
        loaded_path = Path(loaded_file).resolve()
        if not loaded_path.is_relative_to(source_root):
            continue
        normalized_name = target_name if loaded_path == target_path else loaded_name
        rows.append(
            (
                normalized_name,
                loaded_path.relative_to(root).as_posix(),
                hashlib.sha256(loaded_path.read_bytes()).hexdigest(),
            )
        )
    output.write_text(json.dumps(sorted(rows)))


atexit.register(record_execution_closure)
"""
    )
    environment = os.environ.copy()
    environment.update(
        {
            "PYTHONPATH": os.pathsep.join((str(observer_directory), str(ROOT / "src"))),
            "PYTHONDONTWRITEBYTECODE": "1",
            "B182_IMPORT_ROOT": str(ROOT),
            "B182_IMPORT_OUTPUT": str(closure_output),
        }
    )
    completed = subprocess.run(
        [
            sys.executable,
            "-B",
            "-m",
            "ns_persistence.certification.periodized_gaussian_ray_optimum",
            "build",
            str(ROOT),
            str(certificate_output),
        ],
        cwd=ROOT,
        check=True,
        capture_output=True,
        env=environment,
        text=True,
    )
    assert completed.stdout == ""
    observed = FRESH_EXECUTION_ADAPTER.validate_json(closure_output.read_text(), strict=True)
    expected = sorted(
        [
            (module, relative_path, expected_sha256)
            for _, module, relative_path, expected_sha256 in TEST_EXPECTED_EXECUTION_CLOSURE
        ]
        + [
            (
                "ns_persistence.certification.periodized_gaussian_ray_optimum",
                "src/ns_persistence/certification/periodized_gaussian_ray_optimum.py",
                EXPECTED_B182_SOURCE_SHA256,
            )
        ]
    )
    assert observed == expected
    assert certificate_output.read_bytes() == CERTIFICATE.read_bytes()


def test_b182_source_has_no_b181_runtime_import_and_promotes_itself_separately() -> None:
    source = SOURCE.read_text()
    forbidden_import = (
        "from ns_persistence.certification.stationary_shape_kinetic_contact_exclusion import"
    )
    assert forbidden_import not in source
    ledger = _certificate().source
    assert ledger.no_b181_runtime_import
    assert ledger.b182_module_promoted_separately_from_execution_closure
    assert all(row.path != PROMOTED_ARTIFACT_PATHS[0] for row in ledger.execution_closure)
    summary = B182EvidenceSummary.model_validate_json(SUMMARY.read_text(), strict=True)
    assert summary.artifacts[0].path == PROMOTED_ARTIFACT_PATHS[0]


@pytest.mark.parametrize(
    ("section", "field", "forged"),
    (
        ("compact_existence", "zero_image_error", False),
        ("gaussian_definition", "unique_spatial_maximum_certified", True),
        ("image_tails", "integral_test", "reversed_geometric_reciprocal"),
        ("image_tails", "kinetic_energy_two_sided", "H_lambda<=E_lambda"),
        (
            "algebraic_contact",
            "kinetic_compatibility",
            "E_ref/H_star=Xi_D/(1+z_star)",
        ),
        ("algebraic_contact", "forward_preimage_or_first_contact_certified", True),
        ("primitive_fourier", "nontrivial_isotropic_integer_replication_excluded", False),
        ("truth", "first_contact_certified", True),
        ("truth", "reachability_certified", True),
        ("truth", "nse_trajectory_constructed", True),
        ("truth", "nse_regularity_certified", True),
        ("truth", "clay_problem_solved", True),
    ),
)
def test_b182_literal_mutations_fail_at_intended_json_locations(
    section: str, field: str, forged: object
) -> None:
    payload = _payload()
    _section(payload, section)[field] = forged
    _assert_certificate_error(payload, (section, field), resign=True)


def test_b182_dependency_digest_tail_numeric_and_extra_mutations_are_rejected() -> None:
    payload = _payload()
    payload["schema_version"] = "b182-one-peak-periodized-gaussian-ray-optimum-v2"
    _assert_certificate_error(payload, ("schema_version",))

    payload = _payload()
    _section(payload, "source")["sealed_b181_commit"] = "1724501e"
    _assert_certificate_error(payload, ("source", "sealed_b181_commit"), resign=True)

    payload = _payload()
    dependencies = _list(_section(payload, "source")["dependencies"])
    _object(dependencies[0])["sha256"] = "0" * 64
    _assert_certificate_error(payload, ("source",), resign=True)

    payload = _payload()
    execution = _list(_section(payload, "source")["execution_closure"])
    execution.reverse()
    _assert_certificate_error(payload, ("source",), resign=True)

    payload = _payload()
    kinetic = _section(_section(payload, "euclidean_invariants"), "kinetic_energy_ratio")
    kinetic["numerator"] = 1
    kinetic["denominator"] = 1
    _assert_certificate_error(payload, ("euclidean_invariants",), resign=True)

    payload = _payload()
    kinetic_tail = _section(_section(payload, "image_tails"), "kinetic_energy_relative_tail_upper")
    kinetic_tail["numerator"] = 1
    kinetic_tail["denominator"] = 100
    _assert_certificate_error(payload, ("image_tails",), resign=True)

    payload = _payload()
    tail = _section(_section(payload, "image_tails"), "stretching_relative_tail_upper")
    tail["numerator"] = 1
    tail["denominator"] = 100
    _assert_certificate_error(payload, ("image_tails",), resign=True)

    payload = _payload()
    q_h = _section(_section(payload, "xi_gate"), "q_h")
    q_h["numerator"] = 1
    q_h["denominator"] = 1
    _assert_certificate_error(payload, ("xi_gate",), resign=True)

    payload = _payload()
    payload["mathematical_sha256"] = "0" * 64
    _assert_certificate_error(payload, ())

    payload = _payload()
    payload["unexpected"] = True
    _assert_certificate_error(payload, ("unexpected",))


def test_b182_summary_hostile_mutations_fail_at_intended_json_locations() -> None:
    payload = _summary_payload()
    artifacts = _list(payload["artifacts"])
    artifacts.pop()
    _assert_summary_error(payload, ("artifacts", 4))

    payload = _summary_payload()
    artifacts = _list(payload["artifacts"])
    _object(artifacts[0])["sha256"] = "not-a-sha256"
    _assert_summary_error(payload, ("artifacts", 0, "sha256"))

    payload = _summary_payload()
    artifacts = _list(payload["artifacts"])
    _object(artifacts[0])["sha256"] = "0" * 64
    forged_artifact_summary = _validate_summary(payload)
    assert tuple((row.path, row.sha256) for row in forged_artifact_summary.artifacts) != (
        EXPECTED_ARTIFACT_HASHES
    )

    payload = _summary_payload()
    payload["mathematical_sha256"] = "0" * 64
    forged_digest_summary = _validate_summary(payload)
    assert forged_digest_summary.mathematical_sha256 != EXPECTED_MATHEMATICAL_SHA256
    assert tuple((row.path, row.sha256) for row in forged_digest_summary.artifacts) == (
        EXPECTED_ARTIFACT_HASHES
    )

    payload = _summary_payload()
    _section(payload, "truth_boundary")["reachability_certified"] = True
    _assert_summary_error(payload, ("truth_boundary", "reachability_certified"))

    payload = _summary_payload()
    payload["unexpected"] = True
    _assert_summary_error(payload, ("unexpected",))


def test_b182_proof_design_and_evidence_keep_the_static_only_boundary_explicit() -> None:
    proof = PROOF.read_text()
    design = DESIGN_REVIEW.read_text()
    evidence = README.read_text()
    for required in (
        "lambda=10000000",
        "sum_(j>=1)j^(-p)<=1+int_1^infinity x^(-p)dx=p/(p-1)",
        "Xi_H>=3q_H 10^14 (99/100)^4/(101/100)^6",
        "gamma=27/(8pi^4)",
        "F=Acal-C0(1+log(E/E_ref))",
        "E_ref/H(u_*)",
        "It does not\nexclude anisotropic replication",
        "Equation (15) is necessary compatibility, not a semigroup preimage.",
        ("EXACT_ONE_PEAK_PERIODIZED_GAUSSIAN_KINETICALLY_COMPATIBLE_ALGEBRAIC_CONTACT_ONLY"),
    ):
        assert required in proof
    assert "No inversion of `j^K<=2^(K(j-1))` is used" in design
    assert "does not exclude\nanisotropic replication" in evidence
    for forbidden in (
        "proves a forward preimage",
        "proves a first contact",
        "proves global continuation",
        "proves blowup",
        "proves Navier--Stokes regularity",
        "solves the Clay problem",
    ):
        assert forbidden not in proof
        assert forbidden not in design
        assert forbidden not in evidence
