from __future__ import annotations

import hashlib
import sys
from decimal import Decimal
from functools import cache
from pathlib import Path

import pytest
from pydantic import ValidationError

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
TEST_ROOT = REPOSITORY_ROOT / "tests"
if str(TEST_ROOT) not in sys.path:
    sys.path.insert(0, str(TEST_ROOT))

import test_b96_first_picard_entry_frontier as b96  # noqa: E402
import test_b116_first_picard_defect_support as b116  # noqa: E402

from ns_persistence.certification.first_feedback import (  # noqa: E402
    B144FirstFeedbackCertificate,
    _context_free_decimal_abs,
    build_b144_first_feedback_certificate,
)

type SourceLock = tuple[str, str]

PROOF_PATH = REPOSITORY_ROOT / "proofs" / "b144-first-feedback.md"
EXPECTED_MATHEMATICAL_DIGEST = "51da7457209d732099abf40249ec98e3ca3691161cd505c140197cfb01dc14a8"
SOURCE_LOCKS: tuple[SourceLock, ...] = (
    (
        "proofs/b144-first-feedback.md",
        "bf4df71398357ab92074e991ee216ff9b6f459665f92d2786c3bc85e1e9e4fc6",
    ),
    (
        "src/ns_persistence/certification/first_feedback.py",
        "01f9880130e88e74ab6b0a709d69dd90f86ede5a0013b1b711504793dfde80a9",
    ),
    (
        "research/b144-python-findings.md",
        "cb5c1d9ff8a8fdb91b05de9b6be3a89a53a09cfd9fb8630bd09acdbb9b006a85",
    ),
    (
        "research/b144-python-design.md",
        "4865030a0c68af1b900898a5f08600ee2195f3f34449a123bf862efb3c18e995",
    ),
    (
        "src/ns_persistence/types.py",
        "6e834b200ebe584fe85f81b12c5d98ba1e7cee2c6b076e35347a47eceb65f416",
    ),
    (
        "proofs/b116-first-picard-defect-support.md",
        "eac96beaf6cb8adc5c1e5d337240041ba5c3d78ceef5bcfdd9423d9494dbd266",
    ),
    (
        "tests/test_b116_first_picard_defect_support.py",
        "983b1d4bb77d29c5493b0e69dd880f835385a98f1a0ca9f381a21a0da13e370d",
    ),
    (
        "proofs/b121-first-picard-positive-majorant-no-go.md",
        "0aa2860133723ea3407dbaf60058a54c6223ddb625f0a62821d8eb9889dd4867",
    ),
    (
        "tests/test_b121_first_picard_positive_majorant_no_go.py",
        "7d3a4d44fdaefd64e4ff0f7c0bbe40ecc9067377d2e1cf31fa6ca37368cc0d6e",
    ),
    (
        "proofs/b143-resonance-boundary.md",
        "c3316389f9625fd751ca7f13bc520b6bdd09edf2ddd7ae11c1eae12c2d3c0ed4",
    ),
    (
        "tests/test_b143_resonance_boundary.py",
        "2d1dcf7306e0991e5c4b7b3545badc996f008fded8c4add2ce5bb30449babee3",
    ),
    (
        "proofs/b106-intermediate-handoff-frontier.md",
        "22630efb5c5fc3ac0f34eb5bb189bbd70fa8b0205f4c099420f3a42cca7ad8ea",
    ),
    (
        "tests/test_b106_intermediate_handoff_frontier.py",
        "994a882d079f81a5706fb2ee5ce4a4a1badcf116af1a5bfc1ac699eb77fbb5c6",
    ),
    (
        "proofs/b95-lattice-shear-wiener-basin.md",
        "29f3699eeb3b5ed89a5e3bdf3836c1b9e6fa7ef4c6f74356139728cbf270f66e",
    ),
    (
        "tests/test_b95_lattice_shear_wiener_basin.py",
        "7f62fca360d6db6dfe4e2f9431525723378584d72330afda350c0c8cfcdebb04",
    ),
)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_decimal_absolute_value_preserves_directed_precision() -> None:
    value = Decimal(
        "-1122626.01684782180742481698875591987863513160429587900033997715826468530005765238820299069"
    )

    absolute = _context_free_decimal_abs(value)

    assert absolute == value.copy_abs()
    assert absolute.as_tuple().digits == value.as_tuple().digits


@cache
def _certificate() -> B144FirstFeedbackCertificate:
    launch = b96._launch()
    groups = b96._active_rate_groups(launch)
    heat, d1, center = b116._symbolic_center(launch, groups)
    cross = b116._field_add(b116._bilinear(heat, d1), b116._bilinear(d1, heat))
    defect = b116._field_add(cross, b116._bilinear(d1, d1))
    return build_b144_first_feedback_certificate(center, defect)


def test_exact_first_feedback_reconstructs_the_complete_target_ancestry() -> None:
    certificate = _certificate()
    ledger = certificate.ledger

    assert ledger.inputs.center_row_count == 1_128
    assert ledger.inputs.center_digest == (
        "8b759e627c30a8fe8eff72c9475bd7574d891d53155c886396dbccbf2611f63d"
    )
    assert ledger.inputs.defect_row_count == 246_460
    assert ledger.inputs.defect_digest == (
        "c9b7e9e2c0f59518f082996f07f041137b215c4c2c84bafbb801ecece5a8114b"
    )
    assert ledger.ancestry.target_mode == (-338, 1_690, 0)
    assert ledger.ancestry.target_rate == 2_970_344
    assert ledger.ancestry.ancestor_mode_count == 491
    assert ledger.ancestry.raw_nonzero_ordered_interaction_count == 21_484
    assert ledger.ancestry.linear_source_row_count == 369
    assert ledger.ancestry.linear_source_digest == (
        "2dd544b839feca559510c0a00c12c6fcb9ce143e3e493ba2469e32448f110192"
    )
    assert ledger.ancestry.first_feedback_row_count == 487
    assert ledger.ancestry.every_field_is_transverse
    assert ledger.ancestry.every_field_is_hermitian


def test_directed_endpoint_prefix_is_larger_not_a_full_response_claim() -> None:
    certificate = _certificate()
    ledger = certificate.ledger
    free = ledger.free_response
    feedback = ledger.first_feedback
    prefix = ledger.first_prefix

    assert free.magnitude[0] > 1_460
    assert feedback.magnitude[0] > 2_765
    assert prefix.magnitude[0] > 2_841
    assert prefix.magnitude[0] > free.magnitude[1]
    assert free.direct_values_inside_intervals
    assert feedback.direct_values_inside_intervals
    assert ledger.first_feedback_reduces_critical_magnitude is False
    assert ledger.first_prefix_exceeds_free_response
    assert ledger.first_prefix_exceeds_per_pair_cap
    assert ledger.necessary_omitted_cancellation[0] > 2_839

    assert ledger.truth_boundary.higher_linear_chains_enclosed is False
    assert ledger.truth_boundary.omitted_linear_tail_bounded is False
    assert ledger.truth_boundary.nonlinear_remainder_bounded is False
    assert ledger.truth_boundary.complete_b106_endpoint_box_proved is False
    assert ledger.truth_boundary.trajectory_through_t4_proved is False
    assert ledger.truth_boundary.b95_entry_proved is False
    assert ledger.truth_boundary.global_regularity_proved is False
    assert ledger.truth_boundary.clay_solution_proved is False


def test_certificate_is_strict_frozen_and_rejects_material_forgery() -> None:
    certificate = _certificate()
    rebuilt = B144FirstFeedbackCertificate.model_validate_json(
        certificate.model_dump_json(),
        strict=True,
    )

    assert rebuilt == certificate
    assert certificate.model_config["extra"] == "forbid"
    assert certificate.model_config["frozen"] is True
    assert certificate.model_config["strict"] is True
    assert certificate.mathematical_digest == EXPECTED_MATHEMATICAL_DIGEST

    with pytest.raises(ValidationError, match="frozen"):
        certificate.ledger.ancestry.linear_source_row_count = 1  # type: ignore[misc]

    forged_ancestry = certificate.ledger.ancestry.model_copy(
        update={"raw_nonzero_ordered_interaction_count": 21_483}
    )
    forged_prefix = certificate.ledger.first_prefix.model_copy(
        update={"magnitude": certificate.ledger.free_response.magnitude}
    )
    forged_truth = certificate.ledger.truth_boundary.model_copy(
        update={"higher_linear_chains_enclosed": True}
    )
    for forged in (
        certificate.model_copy(
            update={"ledger": certificate.ledger.model_copy(update={"ancestry": forged_ancestry})}
        ),
        certificate.model_copy(
            update={"ledger": certificate.ledger.model_copy(update={"first_prefix": forged_prefix})}
        ),
        certificate.model_copy(
            update={
                "ledger": certificate.ledger.model_copy(update={"truth_boundary": forged_truth})
            }
        ),
        certificate.model_copy(update={"mathematical_digest": "0" * 64}),
    ):
        with pytest.raises(ValidationError):
            B144FirstFeedbackCertificate.model_validate(forged.model_dump())

    payload = certificate.model_dump()
    payload["unknown"] = True
    with pytest.raises(ValidationError, match="Extra inputs"):
        B144FirstFeedbackCertificate.model_validate(payload)


def test_proof_and_locked_dependencies_match_frozen_bytes() -> None:
    assert PROOF_PATH.is_file()
    assert tuple((path, _sha256(REPOSITORY_ROOT / path)) for path, _ in SOURCE_LOCKS) == (
        SOURCE_LOCKS
    )
