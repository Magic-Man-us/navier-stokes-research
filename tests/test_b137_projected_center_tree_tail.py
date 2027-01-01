from __future__ import annotations

import hashlib
from fractions import Fraction
from pathlib import Path

import pytest
import test_b134_continuous_newton_recenter as b134
from pydantic import ValidationError

from ns_persistence.certification.projected_center_tail import (
    B137ProjectedCenterTailCertificate,
    build_b137_projected_center_tail_certificate,
)

type SourceLock = tuple[str, str]

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
EXPECTED_LAUNCH_UPPER = Fraction(1_096_992_607_706_061, 512_000_000)
EXPECTED_TREE_PARAMETER = Fraction(9_487_809_033, 62_500_000_000)
EXPECTED_RATIO_UPPER = Fraction(825_439_385_871, 2_000_000_000_000)
EXPECTED_COEFFICIENT_DIGEST = (
    "1f724f994d69ed3a89d98c2d901fa9dfc27a4fa04d00a6b990ad192b6e675ca6"
)
EXPECTED_MATHEMATICAL_DIGEST = (
    "a3436eb30e1427885014a7509ce3b43dc8f6172249049426503c12c94bcce37c"
)
EXPECTED_TAIL_DIGESTS = (
    (1, "f55f1e10fbd9216746962f312ab97dcccfa7579f0bf3c6aef6aa85277f369d8a"),
    (3, "ef7eeac49c07cbb76f840c6b72bff64d1733adf8593721090f2aa48cff3be319"),
    (4, "62b612152be0169ed7559215d543ef5e27bcb94d24e8b4465cb2b6d5f824cf34"),
    (5, "64ceac8b0fdff2a82e8d22644acba9dbbbdf8d5ee96e1841b17495bd3cbf051a"),
    (6, "024fdf0fe73615a106032d3eeb3e030f5f93b911cc81b996136c0b76e8adf412"),
    (8, "f65555048572149a4a5d4c37af6caf76a1ea2da8b0d25d5e9f78f4e5f5496b88"),
    (10, "d6b65aadd27088400087f21cd65a27cc4b0e84792b38fea0cb06e22dba5ab93d"),
)
SOURCE_LOCKS: tuple[SourceLock, ...] = (
    (
        "proofs/b125-fixed-vertical-band-global-center.md",
        "8c44c9a613dde98afa830843d35e554f5d4211e78ab8c65c01c3cabb11edafcd",
    ),
    (
        "tests/test_b125_fixed_vertical_band_global_center.py",
        "b442b923490d86d28d77dde586dcb8cec252cfebff90fd29bf820f2fb48fb577",
    ),
    (
        "research/b133-cayley-graph-agmon-route.md",
        "2ceb137722242321a025748efdd62df184cff0205ffac233c3ef7f36f085eac9",
    ),
    (
        "research/b133-cayley-graph-agmon-route-review.md",
        "bc8bae407f2429873e766d612a4e6542e0942744a5342f0b22f6e2883a0e40f1",
    ),
    (
        "tests/test_b133_cayley_graph_agmon_route.py",
        "8c06142902784c56be31f5014607178e90dc6bd369ac46f215da2e2fdf747ba2",
    ),
    (
        "tests/test_b134_continuous_newton_recenter.py",
        "9c6f9a6140719d2348ece40cc56d06c315a4b056b2b3b2b26409d4dadcbcd38c",
    ),
    (
        "research/b135-signed-newton-core-preflight-design.md",
        "cc2e47b9e87fe6764e3fb204ae813ea4c81a15e2efee665309466147886e994a",
    ),
    (
        "research/b135-signed-newton-core-preflight-design-review.md",
        "9b0ba1e707ce2e088f9eea84acd9adbfd837bce6e38e9214707d74cb58b1496e",
    ),
    (
        "research/b136-exact-byte-feasibility-and-infinite-tail-boundary.md",
        "d2189cda77a8fa561d56b6a0d520ee346e7a586d504cc83097e52baa8b7e9d13",
    ),
    (
        "research/b136-exact-byte-feasibility-and-infinite-tail-boundary-review.md",
        "c118ce895c4af9861b314064a5eeba61be4dee8e67db452d8eb79a52b85e1cd1",
    ),
)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_exact_label_majorant_closes_the_projected_center_remote_tail() -> None:
    certificate = build_b137_projected_center_tail_certificate(b134.reconstruct_launch())
    ledger = certificate.ledger

    assert ledger.launch_support == 44
    assert ledger.launch_digest == b134.EXPECTED_LAUNCH_DIGEST
    assert ledger.weighted_launch_upper == EXPECTED_LAUNCH_UPPER
    assert ledger.maximum_frequency_square == 1_254_970_340
    assert ledger.frequency_ceiling == 35_426
    assert ledger.tree_parameter == EXPECTED_TREE_PARAMETER
    assert ledger.ratio_upper == EXPECTED_RATIO_UPPER
    assert ledger.ratio_upper < 1
    assert ledger.coefficient_digest == EXPECTED_COEFFICIENT_DIGEST
    assert tuple((bound.shell, bound.digest) for bound in ledger.tail_bounds) == (
        EXPECTED_TAIL_DIGESTS
    )
    assert tuple((bound.shell, bound.strict_ceiling) for bound in ledger.tail_bounds) == (
        (1, 2_222_670),
        (3, 4_453),
        (4, 296),
        (5, 22),
        (6, 2),
        (8, 1),
        (10, 1),
    )
    assert ledger.center_remote_shell == 3
    assert ledger.center_remote_strict_ceiling == 4_453
    assert ledger.remote_volterra_upper == Fraction(4_453, 500_000)
    assert ledger.remote_volterra_upper < Fraction(9, 1_000)
    assert certificate.mathematical_digest == EXPECTED_MATHEMATICAL_DIGEST


def test_certificate_boundary_is_strict_frozen_and_reconstructs_every_digest() -> None:
    certificate = build_b137_projected_center_tail_certificate(b134.reconstruct_launch())
    rebuilt = B137ProjectedCenterTailCertificate.model_validate_json(
        certificate.model_dump_json(),
        strict=True,
    )

    assert rebuilt == certificate
    schema = B137ProjectedCenterTailCertificate.model_json_schema()
    assert schema["additionalProperties"] is False
    assert schema["required"] == ["ledger", "mathematical_digest"]

    with pytest.raises(ValidationError) as extra_error:
        B137ProjectedCenterTailCertificate.model_validate(
            {
                "ledger": certificate.ledger,
                "mathematical_digest": certificate.mathematical_digest,
                "unexpected": True,
            },
            strict=True,
        )
    assert extra_error.value.errors(include_input=False)[0]["type"] == "extra_forbidden"

    with pytest.raises(ValidationError, match="frozen"):
        certificate.ledger.frequency_ceiling = 35_425  # type: ignore[misc]


def test_named_arithmetic_forgeries_fail_at_the_recomputed_oracle() -> None:
    certificate = build_b137_projected_center_tail_certificate(b134.reconstruct_launch())
    ledger = certificate.ledger
    for forged in (
        ledger.model_copy(update={"tree_parameter": ledger.tree_parameter / 2}),
        ledger.model_copy(update={"ratio_upper": ledger.ratio_upper * 2}),
        ledger.model_copy(update={"coefficients": ledger.coefficients[1:]}),
        ledger.model_copy(
            update={
                "tail_bounds": (
                    ledger.tail_bounds[0],
                    ledger.tail_bounds[1].model_copy(
                        update={"upper": ledger.tail_bounds[2].upper}
                    ),
                    *ledger.tail_bounds[2:],
                )
            }
        ),
        ledger.model_copy(update={"center_remote_strict_ceiling": 4_452}),
        ledger.model_copy(update={"remote_volterra_upper": Fraction(4_452, 500_000)}),
    ):
        with pytest.raises(ValidationError):
            type(ledger).model_validate_json(forged.model_dump_json(), strict=True)


def test_source_locks_are_current_and_runtime_has_no_temporary_dependency() -> None:
    assert tuple(
        (relative_path, _sha256(REPOSITORY_ROOT / relative_path))
        for relative_path, _ in SOURCE_LOCKS
    ) == SOURCE_LOCKS
    source = Path(__file__).read_text(encoding="utf-8")
    assert ("/" + "tmp/") not in source
