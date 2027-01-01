from __future__ import annotations

import hashlib
import os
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

from ns_persistence.certification.second_feedback import (  # noqa: E402
    B145ExecutionConfig,
    B145SecondFeedbackCertificate,
    B145SecondFeedbackLedger,
    HermitianDigestReplay,
    SecondEndpointLedger,
    SecondFeedbackAncestryLedger,
    _normalize_component_intervals,
    build_b145_second_feedback_certificate,
)
from ns_persistence.types import DirectedFourierComponentIntervals  # noqa: E402

type SourceLock = tuple[str, str]

PROOF_PATH = REPOSITORY_ROOT / "proofs" / "b145-second-feedback.md"
EXPECTED_MATHEMATICAL_DIGEST = "00e4f238b8921f260888c8ea9399d567559ff18de279b13be4c981e914bed2c1"
SOURCE_LOCKS: tuple[SourceLock, ...] = (
    (
        "proofs/b145-second-feedback.md",
        "b1afbc073e8fe18189598fc83cd158ad089dde7d6a594852a6dcfea49b70b3ff",
    ),
    (
        "src/ns_persistence/certification/second_feedback.py",
        "ba78c5ad9b2298eaf724e536cef85099884989c8f7f692b34ca0767c964be2b3",
    ),
    (
        "research/b145-python-findings.md",
        "53b38890ae24f75998a8a52077bb320c6e0b35b50387aabff68ee59f9ff39087",
    ),
    (
        "research/b145-python-design.md",
        "f56386a84afbb6fd810eabfb3633593992c786ced3bdafb6787b3cd603f69ad3",
    ),
    (
        "pyproject.toml",
        "82ef6e288e9ffd153ddfc041db1e48506dd16d6534113156b05bfa40e1807715",
    ),
    (
        "proofs/b144-first-feedback.md",
        "bf4df71398357ab92074e991ee216ff9b6f459665f92d2786c3bc85e1e9e4fc6",
    ),
    (
        "src/ns_persistence/certification/first_feedback.py",
        "01f9880130e88e74ab6b0a709d69dd90f86ede5a0013b1b711504793dfde80a9",
    ),
    (
        "tests/test_b144_first_feedback.py",
        "47e594551ca015b3b615a258accbf6cd9033f989f9dec26401015c74896e58c0",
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
        "proofs/b116-first-picard-defect-support.md",
        "eac96beaf6cb8adc5c1e5d337240041ba5c3d78ceef5bcfdd9423d9494dbd266",
    ),
    (
        "tests/test_b116_first_picard_defect_support.py",
        "983b1d4bb77d29c5493b0e69dd880f835385a98f1a0ca9f381a21a0da13e370d",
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
WORKER_COUNT = min(32, os.cpu_count() or 1)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_negative_component_normalization_preserves_decimal_precision() -> None:
    value = Decimal(
        "1122626.01684782180742481698875591987863513160429587900033997715826468530005765238820299069"
    )
    zero = Decimal()
    components: DirectedFourierComponentIntervals = (
        (zero, zero),
        (value, value),
        (zero, zero),
        (value, value),
        (zero, zero),
        (value, value),
    )

    normalized = _normalize_component_intervals(components, (338, -1690, 0))

    assert normalized[1] == (value.copy_negate(), value.copy_negate())
    assert normalized[1][0].as_tuple().digits == value.as_tuple().digits


@cache
def _certificate() -> B145SecondFeedbackCertificate:
    launch = b96._launch()
    groups = b96._active_rate_groups(launch)
    heat, d1, center = b116._symbolic_center(launch, groups)
    cross = b116._field_add(b116._bilinear(heat, d1), b116._bilinear(d1, heat))
    defect = b116._field_add(cross, b116._bilinear(d1, d1))
    return build_b145_second_feedback_certificate(
        center,
        defect,
        B145ExecutionConfig(worker_count=WORKER_COUNT),
    )


def test_depth_two_reverse_reach_and_exact_rows_are_complete() -> None:
    ledger = _certificate().ledger
    ancestry = ledger.ancestry

    assert ledger.predecessor_mathematical_digest == (
        "51da7457209d732099abf40249ec98e3ca3691161cd505c140197cfb01dc14a8"
    )
    assert ancestry.intermediate_mode_count == 658
    assert ancestry.intermediate_mode_digest == (
        "7fe1d82ebe5a22d272925f128e85ddcc44cf205389f5bc2103673035875a014f"
    )
    assert ancestry.source_ancestor_mode_count == 14_074
    assert ancestry.source_core_row_count == 96_419
    assert ancestry.free_core_row_count == 143_885
    assert ancestry.inner_raw_nonzero_ordered_interaction_count == 4_277_984
    assert ancestry.outer_raw_nonzero_ordered_interaction_count == 1_221_949
    assert ancestry.outer_source_row_count == 30_923
    assert ancestry.outer_source_digest == (
        "dd1d69683aabab142fa6d10ed7711b5a6dd27753950c84dad79f245dfa3c1eb4"
    )
    assert ancestry.second_feedback_row_count == 37_000
    assert ancestry.second_feedback_digest == (
        "dc4fcc1aa0124921290f2fd54d866c2f2e7d0bf4c938f147ffe783f21d2e4652"
    )
    assert len(ancestry.positive_intermediate_ledgers) == 658
    assert len(ancestry.negative_intermediate_ledgers) == 658
    assert ancestry.negative_normalized_intermediate_ledger_byte_count == 171_438
    assert ancestry.negative_normalized_intermediate_ledger_digest == (
        "1cf8ecaf1df4afed9fbdac027b6c32f8a4936c72d86dc6b1dcd72671d22486e8"
    )
    assert ancestry.positive_and_negative_sources_are_hermitian
    assert ancestry.positive_and_negative_responses_are_hermitian
    assert ancestry.every_outer_field_is_transverse


def test_second_layer_and_prefix_are_directed_and_directly_cross_checked() -> None:
    ledger = _certificate().ledger
    second = ledger.second_feedback
    negative_second = ledger.negative_second_feedback
    prefix = ledger.depth_two_prefix
    negative_prefix = ledger.negative_depth_two_prefix

    assert second.magnitude[0] > 1_146_625
    assert prefix.magnitude[0] > 1_145_514
    assert second.component_interval_digest == (
        "98261fa8fc463dfecc08c166ed54951c3038a5d42b4a22d3efaf6463f3ef4b91"
    )
    assert prefix.component_interval_digest == (
        "ee9ce305e788b3736314998d6ebea1aa8a3d4a650e697abeae7a66e43a2bb911"
    )
    assert second.direct_values_inside_intervals
    assert prefix.direct_values_inside_intervals
    assert negative_second.direct_values_inside_intervals
    assert negative_prefix.direct_values_inside_intervals
    assert negative_second.normalized_forcing_digest == second.forcing_digest
    assert negative_second.normalized_response_digest == second.response_digest
    assert negative_prefix.normalized_forcing_digest == prefix.forcing_digest
    assert negative_prefix.normalized_response_digest == prefix.response_digest
    for replay in ledger.hermitian_replay:
        assert replay.positive_digest == replay.normalized_negative_digest
    assert ledger.second_feedback_reduces_first_prefix is False
    assert ledger.depth_two_prefix_exceeds_first_prefix
    assert ledger.depth_two_prefix_exceeds_per_pair_cap
    assert ledger.necessary_omitted_cancellation[0] > 1_145_512


def test_finite_substitution_identity_and_truth_boundary_are_fail_closed() -> None:
    ledger = _certificate().ledger
    identity = ledger.omitted_response_identity
    truth = ledger.truth_boundary

    assert identity.omitted_response_name == "h2=w-y0-y1-y2"
    assert identity.linear_remainder == "L^3w"
    assert identity.nonlinear_remainder == "(I+L+L^2)N(w)"
    assert identity.requires_neumann_convergence is False

    assert truth.omitted_linear_response_bounded is False
    assert truth.nonlinear_response_bounded is False
    assert truth.full_response_enclosed is False
    assert truth.complete_b106_endpoint_box_proved is False
    assert truth.trajectory_through_t4_proved is False
    assert truth.b95_entry_proved is False
    assert truth.global_regularity_proved is False
    assert truth.clay_solution_proved is False


def test_certificate_is_strict_frozen_source_locked_and_rejects_forgery() -> None:
    certificate = _certificate()
    rebuilt = B145SecondFeedbackCertificate.model_validate_json(
        certificate.model_dump_json(),
        strict=True,
    )

    assert rebuilt == certificate
    assert certificate.model_config["extra"] == "forbid"
    assert certificate.model_config["frozen"] is True
    assert certificate.model_config["strict"] is True
    assert certificate.mathematical_digest == EXPECTED_MATHEMATICAL_DIGEST

    with pytest.raises(ValidationError, match="frozen"):
        certificate.ledger.ancestry.second_feedback_row_count = 1  # type: ignore[misc]

    forged_ancestry = certificate.ledger.ancestry.model_copy(
        update={"outer_raw_nonzero_ordered_interaction_count": 1_221_948}
    )
    forged_prefix = certificate.ledger.depth_two_prefix.model_copy(
        update={"magnitude": certificate.ledger.second_feedback.magnitude}
    )
    forged_truth = certificate.ledger.truth_boundary.model_copy(
        update={"full_response_enclosed": True}
    )
    for forged in (
        certificate.model_copy(
            update={"ledger": certificate.ledger.model_copy(update={"ancestry": forged_ancestry})}
        ),
        certificate.model_copy(
            update={
                "ledger": certificate.ledger.model_copy(update={"depth_two_prefix": forged_prefix})
            }
        ),
        certificate.model_copy(
            update={
                "ledger": certificate.ledger.model_copy(update={"truth_boundary": forged_truth})
            }
        ),
        certificate.model_copy(update={"mathematical_digest": "0" * 64}),
    ):
        with pytest.raises(ValidationError):
            B145SecondFeedbackCertificate.model_validate(forged.model_dump())

    payload = certificate.model_dump()
    payload["worker_count"] = WORKER_COUNT
    with pytest.raises(ValidationError, match="Extra inputs"):
        B145SecondFeedbackCertificate.model_validate(payload)

    schema = B145SecondFeedbackCertificate.model_json_schema()
    assert "worker_count" not in str(schema)
    with pytest.raises(ValidationError):
        B145ExecutionConfig(worker_count=0)
    with pytest.raises(ValidationError):
        B145ExecutionConfig(worker_count=33)


def test_owning_validators_reject_locally_rehashed_forgery() -> None:
    ledger = _certificate().ledger

    ancestry_payload = ledger.ancestry.model_dump()
    ancestry_payload["positive_intermediate_ledgers"] = ancestry_payload[
        "positive_intermediate_ledgers"
    ][:-1]
    with pytest.raises(ValidationError, match="missing rows"):
        SecondFeedbackAncestryLedger.model_validate(ancestry_payload)

    endpoint_payload = ledger.second_feedback.model_dump()
    endpoint_payload["name"] = "depth_two_prefix"
    with pytest.raises(ValidationError, match="endpoint digest drifted"):
        SecondEndpointLedger.model_validate(endpoint_payload)

    replay_payload = ledger.hermitian_replay[0].model_dump()
    replay_payload["normalized_negative_digest"] = "0" * 64
    with pytest.raises(ValidationError, match="not exactly Hermitian"):
        HermitianDigestReplay.model_validate(replay_payload)

    forged_ledger = ledger.model_copy(update={"predecessor_mathematical_digest": "0" * 64})
    with pytest.raises(ValidationError, match="predecessor digest drifted"):
        B145SecondFeedbackLedger.model_validate(forged_ledger)


def test_proof_and_locked_dependencies_match_frozen_bytes() -> None:
    assert PROOF_PATH.is_file()
    assert tuple((path, _sha256(REPOSITORY_ROOT / path)) for path, _ in SOURCE_LOCKS) == (
        SOURCE_LOCKS
    )
