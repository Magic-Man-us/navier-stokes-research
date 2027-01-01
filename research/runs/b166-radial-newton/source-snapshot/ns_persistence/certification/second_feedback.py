from __future__ import annotations

import hashlib
import json
import multiprocessing
import os
import threading
from decimal import Decimal
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.certification.first_feedback import (
    B106_PAIR_CAP,
    DOWNWARD,
    NEGATIVE_TARGET_MODE,
    PER_HERMITIAN_MODE_CAP,
    SIGN_CONVENTION,
    T4,
    TARGET_MODE,
    UPWARD,
    ZERO_VECTOR,
    DecimalComponents,
    SymbolicRowsByMode,
    _add_symbolic,
    _bilinear_value,
    _canonical_digest,
    _decimal_fraction_exact,
    _direct_values_inside,
    _duhamel,
    _evaluate_forcing_direct_decimal,
    _evaluate_mode,
    _field_add,
    _first_feedback_core,
    _is_hermitian_pair,
    _is_transverse,
    _mode_squared,
    _negate_mode,
    _row_digest,
    _rows_by_mode,
    _subtract_modes,
    _support_digest,
    _vector_conjugate,
    build_b144_first_feedback_certificate,
)
from ns_persistence.certification.first_feedback import (
    EXPECTED_MATHEMATICAL_DIGEST as B144_MATHEMATICAL_DIGEST,
)
from ns_persistence.types import (
    DirectedDecimalInterval,
    DirectedFourierComponentIntervals,
    ExactGaussianFourierVector,
    ExactRational,
    ExactSymbolicHeatField,
    ExactSymbolicHeatKey,
    FourierHeatRate,
    FourierMode,
    InteractionRowCount,
    PositiveInteger,
    Sha256Digest,
)

SCHEMA_VERSION: Literal["b145-second-feedback-v1"] = "b145-second-feedback-v1"
EXPECTED_INTERMEDIATE_MODE_COUNT = 658
EXPECTED_INTERMEDIATE_MODE_DIGEST = (
    "7fe1d82ebe5a22d272925f128e85ddcc44cf205389f5bc2103673035875a014f"
)
EXPECTED_SOURCE_ANCESTOR_MODE_COUNT = 14_074
EXPECTED_SOURCE_ANCESTOR_MODE_DIGEST = (
    "7415958bd0ef0e2e54a1272cd3d8bfeed96cf93d57d20afcae49eb7afe553b35"
)
EXPECTED_SOURCE_CORE_ROW_COUNT = 96_419
EXPECTED_SOURCE_CORE_DIGEST = "4af2a581641189c7dd0e96d69df81fa8269b7f18f8669f20eace9cc878e6060c"
EXPECTED_FREE_CORE_ROW_COUNT = 143_885
EXPECTED_FREE_CORE_DIGEST = "64c50e1e195f136f3553273da61162c247f5d6cddd8f9133880720c6bc6766ae"
EXPECTED_INTERMEDIATE_LEDGER_BYTE_COUNT = 171_438
EXPECTED_INTERMEDIATE_LEDGER_DIGEST = (
    "1cf8ecaf1df4afed9fbdac027b6c32f8a4936c72d86dc6b1dcd72671d22486e8"
)
EXPECTED_INNER_ACTIVE_MODE_PAIR_COUNT = 128_483
EXPECTED_INNER_RAW_INTERACTION_COUNT = 4_277_984
EXPECTED_INNER_AGGREGATED_SOURCE_ROW_COUNT = 368_646
EXPECTED_INNER_DUHAMEL_ROW_COUNT = 394_205
EXPECTED_OUTER_RAW_INTERACTION_COUNT = 1_221_949
EXPECTED_OUTER_PARTIAL_ROW_COUNT = 246_483
EXPECTED_OUTER_SOURCE_ROW_COUNT = 30_923
EXPECTED_OUTER_SOURCE_DIGEST = "dd1d69683aabab142fa6d10ed7711b5a6dd27753950c84dad79f245dfa3c1eb4"
EXPECTED_SECOND_FEEDBACK_ROW_COUNT = 37_000
EXPECTED_SECOND_FEEDBACK_DIGEST = "dc4fcc1aa0124921290f2fd54d866c2f2e7d0bf4c938f147ffe783f21d2e4652"
EXPECTED_SECOND_COMPONENT_DIGEST = (
    "98261fa8fc463dfecc08c166ed54951c3038a5d42b4a22d3efaf6463f3ef4b91"
)
EXPECTED_PREFIX_COMPONENT_DIGEST = (
    "ee9ce305e788b3736314998d6ebea1aa8a3d4a650e697abeae7a66e43a2bb911"
)
B144_FIRST_PREFIX_MAGNITUDE_UPPER = Decimal(
    "2841.75810647345933572239309645995984704256435279149395542259095539432586566333167001148994"
)
EXPECTED_MATHEMATICAL_DIGEST = "00e4f238b8921f260888c8ea9399d567559ff18de279b13be4c981e914bed2c1"

type EndpointName = Literal["second_feedback", "depth_two_prefix"]
type InteractionSide = Literal["a_y", "y_a"]
type HermitianObjectName = Literal[
    "source_core",
    "free_core",
    "outer_source",
    "second_feedback",
    "depth_two_prefix_forcing",
    "depth_two_prefix_response",
]

DepthTwoWorkerCount = Annotated[
    int,
    Strict(),
    Field(ge=1, le=32, description="Number of fork workers for the B145 exact replay"),
]

_WORKER_CENTER_INDEX: SymbolicRowsByMode | None = None
_WORKER_FREE_INDEX: SymbolicRowsByMode | None = None


class SecondFeedbackError(ArithmeticError):
    pass


class _FrozenCertificateModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        revalidate_instances="always",
        strict=True,
        validate_default=True,
    )


class B145ExecutionConfig(_FrozenCertificateModel):
    worker_count: DepthTwoWorkerCount


class IntermediateWorkLedger(_FrozenCertificateModel):
    target_mode: FourierMode
    intermediate_mode: FourierMode
    outer_center_mode: FourierMode
    active_inner_mode_pair_count: InteractionRowCount
    inner_raw_interaction_count: InteractionRowCount
    inner_source_row_count: InteractionRowCount
    inner_source_digest: Sha256Digest
    normalized_inner_source_digest: Sha256Digest
    inner_response_row_count: InteractionRowCount
    inner_response_digest: Sha256Digest
    normalized_inner_response_digest: Sha256Digest
    outer_raw_interaction_count: InteractionRowCount
    outer_source_row_count: InteractionRowCount
    outer_source_digest: Sha256Digest
    normalized_outer_source_digest: Sha256Digest

    @model_validator(mode="after")
    def reconstructs_target_split(self: Self) -> Self:
        if self.intermediate_mode != _subtract_modes(
            self.target_mode,
            self.outer_center_mode,
        ):
            raise ValueError("an intermediate mode is inconsistent with its outer split")
        if self.target_mode not in (TARGET_MODE, NEGATIVE_TARGET_MODE):
            raise ValueError("an intermediate row has an unknown target sign")
        if self.target_mode == TARGET_MODE and (
            self.inner_source_digest,
            self.inner_response_digest,
            self.outer_source_digest,
        ) != (
            self.normalized_inner_source_digest,
            self.normalized_inner_response_digest,
            self.normalized_outer_source_digest,
        ):
            raise ValueError("a positive intermediate row changed under normalization")
        return self


class _WorkerTask(_FrozenCertificateModel):
    target_mode: FourierMode
    intermediate_mode: FourierMode
    outer_center_mode: FourierMode


class _WorkerContribution(_FrozenCertificateModel):
    ledger: IntermediateWorkLedger
    outer_source: ExactSymbolicHeatField


class _TargetSubstrate(_FrozenCertificateModel):
    target_mode: FourierMode
    tasks: tuple[_WorkerTask, ...]
    source_ancestor_modes: frozenset[FourierMode]
    source_core: ExactSymbolicHeatField
    free_core: ExactSymbolicHeatField


class SecondFeedbackAncestryLedger(_FrozenCertificateModel):
    target_mode: FourierMode
    target_rate: FourierHeatRate
    negative_target_mode: FourierMode
    intermediate_mode_count: PositiveInteger
    intermediate_mode_digest: Sha256Digest
    source_ancestor_mode_count: PositiveInteger
    source_ancestor_mode_digest: Sha256Digest
    source_core_row_count: PositiveInteger
    source_core_digest: Sha256Digest
    free_core_row_count: PositiveInteger
    free_core_digest: Sha256Digest
    intermediate_ledger_byte_count: PositiveInteger
    intermediate_ledger_digest: Sha256Digest
    negative_normalized_intermediate_ledger_byte_count: PositiveInteger
    negative_normalized_intermediate_ledger_digest: Sha256Digest
    positive_intermediate_ledgers: tuple[IntermediateWorkLedger, ...]
    negative_intermediate_ledgers: tuple[IntermediateWorkLedger, ...]
    inner_active_mode_pair_count: InteractionRowCount
    inner_raw_nonzero_ordered_interaction_count: InteractionRowCount
    inner_aggregated_source_row_count: InteractionRowCount
    inner_duhamel_row_count: InteractionRowCount
    outer_raw_nonzero_ordered_interaction_count: InteractionRowCount
    outer_partial_aggregated_row_count: InteractionRowCount
    outer_source_row_count: PositiveInteger
    outer_source_digest: Sha256Digest
    second_feedback_row_count: PositiveInteger
    second_feedback_digest: Sha256Digest
    negative_target_replayed: Literal[True]
    intermediate_modes_are_hermitian: Literal[True]
    positive_and_negative_sources_are_hermitian: Literal[True]
    positive_and_negative_responses_are_hermitian: Literal[True]
    every_outer_field_is_transverse: Literal[True]

    @model_validator(mode="after")
    def reconstructs_frozen_depth_two_rows(self: Self) -> Self:
        if (
            self.target_mode,
            self.target_rate,
            self.negative_target_mode,
        ) != (
            TARGET_MODE,
            _mode_squared(TARGET_MODE),
            NEGATIVE_TARGET_MODE,
        ):
            raise ValueError("the B145 target pair drifted")
        observed = (
            self.intermediate_mode_count,
            self.intermediate_mode_digest,
            self.source_ancestor_mode_count,
            self.source_ancestor_mode_digest,
            self.source_core_row_count,
            self.source_core_digest,
            self.free_core_row_count,
            self.free_core_digest,
            self.intermediate_ledger_byte_count,
            self.intermediate_ledger_digest,
            self.inner_active_mode_pair_count,
            self.inner_raw_nonzero_ordered_interaction_count,
            self.inner_aggregated_source_row_count,
            self.inner_duhamel_row_count,
            self.outer_raw_nonzero_ordered_interaction_count,
            self.outer_partial_aggregated_row_count,
            self.outer_source_row_count,
            self.outer_source_digest,
            self.second_feedback_row_count,
            self.second_feedback_digest,
        )
        expected = (
            EXPECTED_INTERMEDIATE_MODE_COUNT,
            EXPECTED_INTERMEDIATE_MODE_DIGEST,
            EXPECTED_SOURCE_ANCESTOR_MODE_COUNT,
            EXPECTED_SOURCE_ANCESTOR_MODE_DIGEST,
            EXPECTED_SOURCE_CORE_ROW_COUNT,
            EXPECTED_SOURCE_CORE_DIGEST,
            EXPECTED_FREE_CORE_ROW_COUNT,
            EXPECTED_FREE_CORE_DIGEST,
            EXPECTED_INTERMEDIATE_LEDGER_BYTE_COUNT,
            EXPECTED_INTERMEDIATE_LEDGER_DIGEST,
            EXPECTED_INNER_ACTIVE_MODE_PAIR_COUNT,
            EXPECTED_INNER_RAW_INTERACTION_COUNT,
            EXPECTED_INNER_AGGREGATED_SOURCE_ROW_COUNT,
            EXPECTED_INNER_DUHAMEL_ROW_COUNT,
            EXPECTED_OUTER_RAW_INTERACTION_COUNT,
            EXPECTED_OUTER_PARTIAL_ROW_COUNT,
            EXPECTED_OUTER_SOURCE_ROW_COUNT,
            EXPECTED_OUTER_SOURCE_DIGEST,
            EXPECTED_SECOND_FEEDBACK_ROW_COUNT,
            EXPECTED_SECOND_FEEDBACK_DIGEST,
        )
        if observed != expected:
            raise ValueError("one or more exact depth-two ledgers drifted")
        positive_rows = tuple(
            sorted(
                self.positive_intermediate_ledgers,
                key=lambda row: (row.intermediate_mode, row.outer_center_mode),
            )
        )
        negative_rows = tuple(
            sorted(
                self.negative_intermediate_ledgers,
                key=lambda row: (
                    _negate_mode(row.intermediate_mode),
                    _negate_mode(row.outer_center_mode),
                ),
            )
        )
        if (
            len(positive_rows) != EXPECTED_INTERMEDIATE_MODE_COUNT
            or len(negative_rows) != EXPECTED_INTERMEDIATE_MODE_COUNT
        ):
            raise ValueError("the complete signed intermediate ledgers are missing rows")
        positive_keys = {(row.intermediate_mode, row.outer_center_mode) for row in positive_rows}
        negative_keys = {(row.intermediate_mode, row.outer_center_mode) for row in negative_rows}
        if len(positive_keys) != len(positive_rows) or len(negative_keys) != len(negative_rows):
            raise ValueError("a signed intermediate ledger contains duplicate tasks")
        positive_payload = [_intermediate_payload(row) for row in positive_rows]
        negative_payload = [_normalized_intermediate_payload(row) for row in negative_rows]
        if positive_payload != negative_payload:
            raise ValueError("the independent negative intermediate replay is not Hermitian")
        positive_bytes = _canonical_bytes(positive_payload)
        negative_bytes = _canonical_bytes(negative_payload)
        if (
            len(positive_bytes),
            hashlib.sha256(positive_bytes).hexdigest(),
            len(negative_bytes),
            hashlib.sha256(negative_bytes).hexdigest(),
        ) != (
            self.intermediate_ledger_byte_count,
            self.intermediate_ledger_digest,
            self.negative_normalized_intermediate_ledger_byte_count,
            self.negative_normalized_intermediate_ledger_digest,
        ):
            raise ValueError("a signed intermediate ledger payload does not reconstruct")
        if (
            self.negative_normalized_intermediate_ledger_byte_count,
            self.negative_normalized_intermediate_ledger_digest,
        ) != (
            EXPECTED_INTERMEDIATE_LEDGER_BYTE_COUNT,
            EXPECTED_INTERMEDIATE_LEDGER_DIGEST,
        ):
            raise ValueError("the normalized negative intermediate ledger drifted")
        return self


class HermitianDigestReplay(_FrozenCertificateModel):
    name: HermitianObjectName
    positive_digest: Sha256Digest
    negative_digest: Sha256Digest
    normalized_negative_digest: Sha256Digest

    @model_validator(mode="after")
    def reconstructs_normalized_pair(self: Self) -> Self:
        if self.positive_digest != self.normalized_negative_digest:
            raise ValueError("a signed field digest is not exactly Hermitian")
        return self


class SecondEndpointLedger(_FrozenCertificateModel):
    name: EndpointName
    target_mode: FourierMode
    forcing_row_count: PositiveInteger
    forcing_digest: Sha256Digest
    normalized_forcing_digest: Sha256Digest
    response_row_count: PositiveInteger
    response_digest: Sha256Digest
    normalized_response_digest: Sha256Digest
    component_intervals: DirectedFourierComponentIntervals
    component_interval_digest: Sha256Digest
    normalized_component_interval_digest: Sha256Digest
    magnitude: DirectedDecimalInterval
    exponential_count: PositiveInteger
    direct_kernel_values: DecimalComponents
    direct_values_inside_intervals: Literal[True]

    @model_validator(mode="after")
    def reconstructs_directed_endpoint(self: Self) -> Self:
        if self.target_mode not in (TARGET_MODE, NEGATIVE_TARGET_MODE):
            raise ValueError("a depth-two endpoint has an unknown target sign")
        if self.magnitude[0] <= 0:
            raise ValueError("a depth-two endpoint magnitude must be positive")
        if self.target_mode == TARGET_MODE and (
            self.forcing_digest,
            self.response_digest,
        ) != (
            self.normalized_forcing_digest,
            self.normalized_response_digest,
        ):
            raise ValueError("a positive endpoint changed under normalization")
        component_payload = [[str(lower), str(upper)] for lower, upper in self.component_intervals]
        if self.component_interval_digest != _canonical_digest(component_payload):
            raise ValueError("a depth-two component interval digest drifted")
        normalized_components = _normalize_component_intervals(
            self.component_intervals,
            self.target_mode,
        )
        if self.normalized_component_interval_digest != _component_digest(normalized_components):
            raise ValueError("a normalized signed component digest drifted")
        if not _direct_values_inside(
            self.direct_kernel_values,
            self.component_intervals,
        ):
            raise ValueError("a depth-two direct-kernel value escaped its interval")
        expected_digest = (
            EXPECTED_SECOND_COMPONENT_DIGEST
            if self.name == "second_feedback"
            else EXPECTED_PREFIX_COMPONENT_DIGEST
        )
        if (
            self.target_mode == TARGET_MODE
            and self.normalized_component_interval_digest != expected_digest
        ):
            raise ValueError("a frozen depth-two endpoint digest drifted")
        return self


class OmittedResponseIdentityLedger(_FrozenCertificateModel):
    omitted_response_name: Literal["h2=w-y0-y1-y2"]
    linear_remainder: Literal["L^3w"]
    nonlinear_remainder: Literal["(I+L+L^2)N(w)"]
    requires_neumann_convergence: Literal[False]


class SecondFeedbackTruthBoundary(_FrozenCertificateModel):
    omitted_linear_response_bounded: Literal[False]
    nonlinear_response_bounded: Literal[False]
    full_response_enclosed: Literal[False]
    complete_b106_endpoint_box_proved: Literal[False]
    trajectory_through_t4_proved: Literal[False]
    b95_entry_proved: Literal[False]
    global_regularity_proved: Literal[False]
    clay_solution_proved: Literal[False]


class B145SecondFeedbackLedger(_FrozenCertificateModel):
    sign_convention: Literal["w_t-Delta w-[Q(a,w)+Q(w,a)]=g+Q(w,w)"]
    horizon: ExactRational
    predecessor_mathematical_digest: Sha256Digest
    ancestry: SecondFeedbackAncestryLedger
    second_feedback: SecondEndpointLedger
    negative_second_feedback: SecondEndpointLedger
    depth_two_prefix: SecondEndpointLedger
    negative_depth_two_prefix: SecondEndpointLedger
    hermitian_replay: tuple[HermitianDigestReplay, ...]
    b106_pair_cap: ExactRational
    per_hermitian_mode_cap: ExactRational
    necessary_omitted_cancellation: DirectedDecimalInterval
    second_feedback_reduces_first_prefix: Literal[False]
    depth_two_prefix_exceeds_first_prefix: Literal[True]
    depth_two_prefix_exceeds_per_pair_cap: Literal[True]
    omitted_response_identity: OmittedResponseIdentityLedger
    truth_boundary: SecondFeedbackTruthBoundary

    @model_validator(mode="after")
    def reconstructs_exact_scope(self: Self) -> Self:
        if self.sign_convention != SIGN_CONVENTION or self.horizon != T4:
            raise ValueError("the B145 equation or horizon drifted")
        if self.predecessor_mathematical_digest != B144_MATHEMATICAL_DIGEST:
            raise ValueError("the sealed B144 predecessor digest drifted")
        if (
            self.second_feedback.name,
            self.second_feedback.target_mode,
            self.negative_second_feedback.name,
            self.negative_second_feedback.target_mode,
            self.depth_two_prefix.name,
            self.depth_two_prefix.target_mode,
            self.negative_depth_two_prefix.name,
            self.negative_depth_two_prefix.target_mode,
        ) != (
            "second_feedback",
            TARGET_MODE,
            "second_feedback",
            NEGATIVE_TARGET_MODE,
            "depth_two_prefix",
            TARGET_MODE,
            "depth_two_prefix",
            NEGATIVE_TARGET_MODE,
        ):
            raise ValueError("the signed depth-two endpoint identities drifted")
        if (
            self.second_feedback.forcing_digest,
            self.second_feedback.response_digest,
        ) != (
            self.ancestry.outer_source_digest,
            self.ancestry.second_feedback_digest,
        ):
            raise ValueError("the positive depth-two endpoint detached from its ancestry")
        signed_pairs = (
            (self.second_feedback, self.negative_second_feedback),
            (self.depth_two_prefix, self.negative_depth_two_prefix),
        )
        for positive_endpoint, negative_endpoint in signed_pairs:
            if (
                positive_endpoint.forcing_digest,
                positive_endpoint.response_digest,
            ) != (
                negative_endpoint.normalized_forcing_digest,
                negative_endpoint.normalized_response_digest,
            ):
                raise ValueError("a signed depth-two endpoint is not exactly Hermitian")
            normalized_negative_components = _normalize_component_intervals(
                negative_endpoint.component_intervals,
                NEGATIVE_TARGET_MODE,
            )
            for index, (positive_interval, negative_interval) in enumerate(
                zip(
                    positive_endpoint.component_intervals,
                    normalized_negative_components,
                    strict=True,
                )
            ):
                if max(positive_interval[0], negative_interval[0]) > min(
                    positive_interval[1],
                    negative_interval[1],
                ):
                    raise ValueError(
                        "signed component enclosures are disjoint at "
                        f"{positive_endpoint.name}[{index}]: "
                        f"{positive_interval!r} versus {negative_interval!r}"
                    )
            if max(
                positive_endpoint.magnitude[0],
                negative_endpoint.magnitude[0],
            ) > min(
                positive_endpoint.magnitude[1],
                negative_endpoint.magnitude[1],
            ):
                raise ValueError(
                    "signed magnitude enclosures are disjoint at "
                    f"{positive_endpoint.name}: {positive_endpoint.magnitude!r} "
                    f"versus {negative_endpoint.magnitude!r}"
                )
        expected_replay_names = {
            "source_core",
            "free_core",
            "outer_source",
            "second_feedback",
            "depth_two_prefix_forcing",
            "depth_two_prefix_response",
        }
        if (
            len(self.hermitian_replay) != len(expected_replay_names)
            or {replay.name for replay in self.hermitian_replay} != expected_replay_names
        ):
            raise ValueError("the complete Hermitian digest replay is missing")
        replay_by_name = {replay.name: replay for replay in self.hermitian_replay}
        if (
            replay_by_name["source_core"].positive_digest,
            replay_by_name["free_core"].positive_digest,
            replay_by_name["outer_source"].positive_digest,
            replay_by_name["second_feedback"].positive_digest,
            replay_by_name["depth_two_prefix_forcing"].positive_digest,
            replay_by_name["depth_two_prefix_response"].positive_digest,
        ) != (
            self.ancestry.source_core_digest,
            self.ancestry.free_core_digest,
            self.second_feedback.forcing_digest,
            self.second_feedback.response_digest,
            self.depth_two_prefix.forcing_digest,
            self.depth_two_prefix.response_digest,
        ):
            raise ValueError("a Hermitian digest replay detached from its positive field")
        if (self.b106_pair_cap, self.per_hermitian_mode_cap) != (
            B106_PAIR_CAP,
            PER_HERMITIAN_MODE_CAP,
        ):
            raise ValueError("the B145 Hermitian-pair cap drifted")
        cap = _decimal_fraction_exact(self.per_hermitian_mode_cap)
        expected_cancellation = (
            DOWNWARD.subtract(self.depth_two_prefix.magnitude[0], cap),
            UPWARD.subtract(self.depth_two_prefix.magnitude[1], cap),
        )
        if self.necessary_omitted_cancellation != expected_cancellation:
            raise ValueError("the depth-two necessary cancellation interval drifted")
        if self.second_feedback.magnitude[0] <= B144_FIRST_PREFIX_MAGNITUDE_UPPER:
            raise ValueError("the second feedback no longer exceeds the B144 prefix")
        if self.depth_two_prefix.magnitude[0] <= B144_FIRST_PREFIX_MAGNITUDE_UPPER:
            raise ValueError("the depth-two prefix growth comparison drifted")
        if self.depth_two_prefix.magnitude[0] <= cap:
            raise ValueError("the depth-two prefix no longer exceeds the per-pair cap")
        return self


class B145SecondFeedbackCertificate(_FrozenCertificateModel):
    schema_version: Literal["b145-second-feedback-v1"]
    ledger: B145SecondFeedbackLedger
    mathematical_digest: Sha256Digest

    @model_validator(mode="after")
    def reconstructs_mathematical_digest(self: Self) -> Self:
        observed = hashlib.sha256(self.ledger.model_dump_json().encode()).hexdigest()
        if self.mathematical_digest != observed:
            raise ValueError("the B145 mathematical digest does not reconstruct")
        if self.mathematical_digest != EXPECTED_MATHEMATICAL_DIGEST:
            raise ValueError(
                f"the frozen B145 mathematical digest drifted to {self.mathematical_digest}"
            )
        return self


def _target_substrate(
    center_index: SymbolicRowsByMode,
    defect: ExactSymbolicHeatField,
    target: FourierMode,
) -> _TargetSubstrate:
    tasks = tuple(
        _WorkerTask(
            target_mode=target,
            intermediate_mode=_subtract_modes(target, outer_center_mode),
            outer_center_mode=outer_center_mode,
        )
        for outer_center_mode in sorted(center_index)
    )
    defect_modes = {mode for mode, _, _ in defect}
    source_ancestor_modes = frozenset(
        source_mode
        for task in tasks
        for inner_center_mode in center_index
        if (
            source_mode := _subtract_modes(
                task.intermediate_mode,
                inner_center_mode,
            )
        )
        in defect_modes
    )
    source_core = {key: value for key, value in defect.items() if key[0] in source_ancestor_modes}
    return _TargetSubstrate(
        target_mode=target,
        tasks=tasks,
        source_ancestor_modes=source_ancestor_modes,
        source_core=source_core,
        free_core=_duhamel(source_core),
    )


def _canonical_bytes(value: object) -> bytes:
    return json.dumps(value, separators=(",", ":"), sort_keys=False).encode()


def _normalize_mode(mode: FourierMode, target: FourierMode) -> FourierMode:
    if target == TARGET_MODE:
        return mode
    if target == NEGATIVE_TARGET_MODE:
        return _negate_mode(mode)
    raise SecondFeedbackError("a signed replay has an unknown target mode")


def _normalize_field(
    field: ExactSymbolicHeatField,
    target: FourierMode,
) -> ExactSymbolicHeatField:
    if target == TARGET_MODE:
        return dict(field)
    if target != NEGATIVE_TARGET_MODE:
        raise SecondFeedbackError("a signed replay has an unknown target mode")
    return {
        (_negate_mode(mode), rate, degree): _vector_conjugate(value)
        for (mode, rate, degree), value in field.items()
    }


def _normalized_field_digest(
    field: ExactSymbolicHeatField,
    target: FourierMode,
) -> Sha256Digest:
    return _row_digest(_normalize_field(field, target))


def _normalize_component_intervals(
    components: DirectedFourierComponentIntervals,
    target: FourierMode,
) -> DirectedFourierComponentIntervals:
    if target == TARGET_MODE:
        return components
    if target != NEGATIVE_TARGET_MODE:
        raise SecondFeedbackError("a signed endpoint has an unknown target mode")
    return tuple(
        (lower, upper) if index % 2 == 0 else (upper.copy_negate(), lower.copy_negate())
        for index, (lower, upper) in enumerate(components)
    )  # type: ignore[return-value]


def _component_digest(
    components: DirectedFourierComponentIntervals,
) -> Sha256Digest:
    return _canonical_digest([[str(lower), str(upper)] for lower, upper in components])


def _worker(task: _WorkerTask) -> _WorkerContribution:
    center_index = _WORKER_CENTER_INDEX
    free_index = _WORKER_FREE_INDEX
    if center_index is None or free_index is None:
        raise SecondFeedbackError("the depth-two worker substrate is unavailable")

    inner_source: ExactSymbolicHeatField = {}
    inner_raw_count = 0
    active_inner_mode_pair_count = 0
    for center_mode, center_rows in center_index.items():
        free_mode = _subtract_modes(task.intermediate_mode, center_mode)
        free_rows = free_index.get(free_mode, ())
        if not free_rows:
            continue
        active_inner_mode_pair_count += 1
        for center_key, center_value in center_rows:
            for free_key, free_value in free_rows:
                interactions: tuple[
                    tuple[InteractionSide, ExactGaussianFourierVector],
                    tuple[InteractionSide, ExactGaussianFourierVector],
                ] = (
                    (
                        "a_y",
                        _bilinear_value(
                            center_mode,
                            center_value,
                            free_mode,
                            free_value,
                        ),
                    ),
                    (
                        "y_a",
                        _bilinear_value(
                            free_mode,
                            free_value,
                            center_mode,
                            center_value,
                        ),
                    ),
                )
                for _, value in interactions:
                    if value == ZERO_VECTOR:
                        continue
                    inner_raw_count += 1
                    result_key: ExactSymbolicHeatKey = (
                        task.intermediate_mode,
                        center_key[1] + free_key[1],
                        center_key[2] + free_key[2],
                    )
                    _add_symbolic(inner_source, result_key, value)

    inner_response = _duhamel(inner_source)
    outer_source: ExactSymbolicHeatField = {}
    outer_raw_count = 0
    for outer_key, outer_value in center_index[task.outer_center_mode]:
        for inner_key, inner_value in sorted(inner_response.items()):
            outer_interactions: tuple[
                ExactGaussianFourierVector,
                ExactGaussianFourierVector,
            ] = (
                _bilinear_value(
                    task.outer_center_mode,
                    outer_value,
                    task.intermediate_mode,
                    inner_value,
                ),
                _bilinear_value(
                    task.intermediate_mode,
                    inner_value,
                    task.outer_center_mode,
                    outer_value,
                ),
            )
            for value in outer_interactions:
                if value == ZERO_VECTOR:
                    continue
                outer_raw_count += 1
                result_key = (
                    task.target_mode,
                    outer_key[1] + inner_key[1],
                    outer_key[2] + inner_key[2],
                )
                _add_symbolic(outer_source, result_key, value)

    return _WorkerContribution(
        ledger=IntermediateWorkLedger(
            target_mode=task.target_mode,
            intermediate_mode=task.intermediate_mode,
            outer_center_mode=task.outer_center_mode,
            active_inner_mode_pair_count=active_inner_mode_pair_count,
            inner_raw_interaction_count=inner_raw_count,
            inner_source_row_count=len(inner_source),
            inner_source_digest=_row_digest(inner_source),
            normalized_inner_source_digest=_normalized_field_digest(
                inner_source,
                task.target_mode,
            ),
            inner_response_row_count=len(inner_response),
            inner_response_digest=_row_digest(inner_response),
            normalized_inner_response_digest=_normalized_field_digest(
                inner_response,
                task.target_mode,
            ),
            outer_raw_interaction_count=outer_raw_count,
            outer_source_row_count=len(outer_source),
            outer_source_digest=_row_digest(outer_source),
            normalized_outer_source_digest=_normalized_field_digest(
                outer_source,
                task.target_mode,
            ),
        ),
        outer_source=outer_source,
    )


def _intermediate_payload(ledger: IntermediateWorkLedger) -> list[object]:
    return [
        list(ledger.intermediate_mode),
        list(ledger.outer_center_mode),
        ledger.active_inner_mode_pair_count,
        ledger.inner_raw_interaction_count,
        ledger.inner_source_row_count,
        ledger.inner_source_digest,
        ledger.inner_response_row_count,
        ledger.inner_response_digest,
        ledger.outer_raw_interaction_count,
        ledger.outer_source_row_count,
        ledger.outer_source_digest,
    ]


def _normalized_intermediate_payload(ledger: IntermediateWorkLedger) -> list[object]:
    return [
        list(_normalize_mode(ledger.intermediate_mode, ledger.target_mode)),
        list(_normalize_mode(ledger.outer_center_mode, ledger.target_mode)),
        ledger.active_inner_mode_pair_count,
        ledger.inner_raw_interaction_count,
        ledger.inner_source_row_count,
        ledger.normalized_inner_source_digest,
        ledger.inner_response_row_count,
        ledger.normalized_inner_response_digest,
        ledger.outer_raw_interaction_count,
        ledger.outer_source_row_count,
        ledger.normalized_outer_source_digest,
    ]


def _endpoint_ledger(
    name: EndpointName,
    target: FourierMode,
    forcing: ExactSymbolicHeatField,
    response: ExactSymbolicHeatField,
) -> SecondEndpointLedger:
    components, magnitude, exponential_count = _evaluate_mode(response, target, T4)
    direct_values = _evaluate_forcing_direct_decimal(forcing, target, T4)
    if not _direct_values_inside(direct_values, components):
        raise SecondFeedbackError("a depth-two direct-kernel check escaped its interval")
    direct_values_inside_intervals: Literal[True] = True
    return SecondEndpointLedger(
        name=name,
        target_mode=target,
        forcing_row_count=len(forcing),
        forcing_digest=_row_digest(forcing),
        normalized_forcing_digest=_normalized_field_digest(forcing, target),
        response_row_count=len(response),
        response_digest=_row_digest(response),
        normalized_response_digest=_normalized_field_digest(response, target),
        component_intervals=components,
        component_interval_digest=_component_digest(components),
        normalized_component_interval_digest=_component_digest(
            _normalize_component_intervals(components, target)
        ),
        magnitude=magnitude,
        exponential_count=exponential_count,
        direct_kernel_values=direct_values,
        direct_values_inside_intervals=direct_values_inside_intervals,
    )


def _initialize_worker() -> None:
    if _WORKER_CENTER_INDEX is None or _WORKER_FREE_INDEX is None:
        raise SecondFeedbackError("a fork worker started without an exact substrate")


def _validate_parallel_execution() -> None:
    if os.name != "posix" or "fork" not in multiprocessing.get_all_start_methods():
        raise SecondFeedbackError("parallel B145 replay requires POSIX fork")
    if multiprocessing.current_process().daemon:
        raise SecondFeedbackError("a daemon process cannot launch the B145 fork pool")
    if threading.current_thread() is not threading.main_thread():
        raise SecondFeedbackError("parallel B145 replay must start on the main thread")
    if threading.active_count() != 1:
        raise SecondFeedbackError("parallel B145 replay requires a single-threaded process")


def _run_target_replay(
    center_index: SymbolicRowsByMode,
    substrate: _TargetSubstrate,
    worker_count: DepthTwoWorkerCount,
) -> tuple[tuple[IntermediateWorkLedger, ...], ExactSymbolicHeatField]:
    global _WORKER_CENTER_INDEX, _WORKER_FREE_INDEX
    if _WORKER_CENTER_INDEX is not None or _WORKER_FREE_INDEX is not None:
        raise SecondFeedbackError("a depth-two replay is already active")
    _WORKER_CENTER_INDEX = center_index
    _WORKER_FREE_INDEX = _rows_by_mode(substrate.free_core)
    try:
        if worker_count == 1:
            _initialize_worker()
            contributions = [_worker(task) for task in substrate.tasks]
        else:
            _validate_parallel_execution()
            with multiprocessing.get_context("fork").Pool(
                processes=worker_count,
                initializer=_initialize_worker,
            ) as pool:
                contributions = list(pool.imap_unordered(_worker, substrate.tasks, chunksize=1))
    finally:
        _WORKER_CENTER_INDEX = None
        _WORKER_FREE_INDEX = None

    expected_keys = {
        (task.target_mode, task.intermediate_mode, task.outer_center_mode)
        for task in substrate.tasks
    }
    observed_keys = [
        (
            contribution.ledger.target_mode,
            contribution.ledger.intermediate_mode,
            contribution.ledger.outer_center_mode,
        )
        for contribution in contributions
    ]
    if len(observed_keys) != len(expected_keys) or set(observed_keys) != expected_keys:
        raise SecondFeedbackError("the depth-two worker replay is incomplete or duplicated")
    contributions.sort(
        key=lambda contribution: (
            contribution.ledger.intermediate_mode,
            contribution.ledger.outer_center_mode,
        )
    )
    outer_source: ExactSymbolicHeatField = {}
    for contribution in contributions:
        for key, value in sorted(contribution.outer_source.items()):
            _add_symbolic(outer_source, key, value)
    return tuple(contribution.ledger for contribution in contributions), outer_source


def _hermitian_digest_replay(
    name: HermitianObjectName,
    positive: ExactSymbolicHeatField,
    negative: ExactSymbolicHeatField,
) -> HermitianDigestReplay:
    if not _is_hermitian_pair(positive, negative):
        raise SecondFeedbackError(f"the {name} fields are not exactly Hermitian")
    return HermitianDigestReplay(
        name=name,
        positive_digest=_row_digest(positive),
        negative_digest=_row_digest(negative),
        normalized_negative_digest=_normalized_field_digest(
            negative,
            NEGATIVE_TARGET_MODE,
        ),
    )


def build_b145_second_feedback_certificate(
    center: ExactSymbolicHeatField,
    defect: ExactSymbolicHeatField,
    execution: B145ExecutionConfig,
) -> B145SecondFeedbackCertificate:
    predecessor = build_b144_first_feedback_certificate(center, defect)
    center_index = _rows_by_mode(center)
    positive = _target_substrate(center_index, defect, TARGET_MODE)
    negative = _target_substrate(center_index, defect, NEGATIVE_TARGET_MODE)
    source_core_replay = _hermitian_digest_replay(
        "source_core",
        positive.source_core,
        negative.source_core,
    )
    free_core_replay = _hermitian_digest_replay(
        "free_core",
        positive.free_core,
        negative.free_core,
    )
    if positive.source_ancestor_modes != frozenset(
        _negate_mode(mode) for mode in negative.source_ancestor_modes
    ):
        raise SecondFeedbackError("the depth-two source ancestries lost Hermitian symmetry")

    positive_ledgers, positive_outer_source = _run_target_replay(
        center_index,
        positive,
        execution.worker_count,
    )
    negative_ledgers, negative_outer_source = _run_target_replay(
        center_index,
        negative,
        execution.worker_count,
    )
    positive_payload = [_intermediate_payload(row) for row in positive_ledgers]
    negative_rows_normalized = sorted(
        negative_ledgers,
        key=lambda row: (
            _negate_mode(row.intermediate_mode),
            _negate_mode(row.outer_center_mode),
        ),
    )
    negative_payload = [_normalized_intermediate_payload(row) for row in negative_rows_normalized]
    if positive_payload != negative_payload:
        raise SecondFeedbackError("the signed intermediate work ledgers are not Hermitian")
    intermediate_bytes = _canonical_bytes(positive_payload)
    negative_intermediate_bytes = _canonical_bytes(negative_payload)

    positive_second = _duhamel(positive_outer_source)
    negative_second = _duhamel(negative_outer_source)
    outer_source_replay = _hermitian_digest_replay(
        "outer_source",
        positive_outer_source,
        negative_outer_source,
    )
    second_replay = _hermitian_digest_replay(
        "second_feedback",
        positive_second,
        negative_second,
    )
    if not all(
        _is_transverse(field)
        for field in (
            positive_outer_source,
            negative_outer_source,
            positive_second,
            negative_second,
        )
    ):
        raise SecondFeedbackError("a depth-two outer field lost transversality")

    positive_depth_one = _first_feedback_core(center, defect, TARGET_MODE)
    negative_depth_one = _first_feedback_core(center, defect, NEGATIVE_TARGET_MODE)
    positive_target_source = {key: value for key, value in defect.items() if key[0] == TARGET_MODE}
    negative_target_source = {
        key: value for key, value in defect.items() if key[0] == NEGATIVE_TARGET_MODE
    }
    positive_prefix_forcing = _field_add(
        _field_add(positive_target_source, positive_depth_one.linear_source),
        positive_outer_source,
    )
    negative_prefix_forcing = _field_add(
        _field_add(negative_target_source, negative_depth_one.linear_source),
        negative_outer_source,
    )
    positive_prefix_response = _duhamel(positive_prefix_forcing)
    negative_prefix_response = _duhamel(negative_prefix_forcing)
    expected_positive_prefix = _field_add(
        _field_add(_duhamel(positive_target_source), positive_depth_one.first_feedback),
        positive_second,
    )
    expected_negative_prefix = _field_add(
        _field_add(_duhamel(negative_target_source), negative_depth_one.first_feedback),
        negative_second,
    )
    if positive_prefix_response != expected_positive_prefix or (
        negative_prefix_response != expected_negative_prefix
    ):
        raise SecondFeedbackError("the combined forcing does not equal y0+y1+y2")
    prefix_forcing_replay = _hermitian_digest_replay(
        "depth_two_prefix_forcing",
        positive_prefix_forcing,
        negative_prefix_forcing,
    )
    prefix_response_replay = _hermitian_digest_replay(
        "depth_two_prefix_response",
        positive_prefix_response,
        negative_prefix_response,
    )

    second_endpoint = _endpoint_ledger(
        "second_feedback",
        TARGET_MODE,
        positive_outer_source,
        positive_second,
    )
    negative_second_endpoint = _endpoint_ledger(
        "second_feedback",
        NEGATIVE_TARGET_MODE,
        negative_outer_source,
        negative_second,
    )
    prefix_endpoint = _endpoint_ledger(
        "depth_two_prefix",
        TARGET_MODE,
        positive_prefix_forcing,
        positive_prefix_response,
    )
    negative_prefix_endpoint = _endpoint_ledger(
        "depth_two_prefix",
        NEGATIVE_TARGET_MODE,
        negative_prefix_forcing,
        negative_prefix_response,
    )

    positive_intermediate_modes = frozenset(row.intermediate_mode for row in positive_ledgers)
    cap_decimal = _decimal_fraction_exact(PER_HERMITIAN_MODE_CAP)
    necessary_cancellation = (
        DOWNWARD.subtract(prefix_endpoint.magnitude[0], cap_decimal),
        UPWARD.subtract(prefix_endpoint.magnitude[1], cap_decimal),
    )
    ledger = B145SecondFeedbackLedger(
        sign_convention=SIGN_CONVENTION,
        horizon=T4,
        predecessor_mathematical_digest=predecessor.mathematical_digest,
        ancestry=SecondFeedbackAncestryLedger(
            target_mode=TARGET_MODE,
            target_rate=_mode_squared(TARGET_MODE),
            negative_target_mode=NEGATIVE_TARGET_MODE,
            intermediate_mode_count=len(positive_intermediate_modes),
            intermediate_mode_digest=_support_digest(positive_intermediate_modes),
            source_ancestor_mode_count=len(positive.source_ancestor_modes),
            source_ancestor_mode_digest=_support_digest(positive.source_ancestor_modes),
            source_core_row_count=len(positive.source_core),
            source_core_digest=_row_digest(positive.source_core),
            free_core_row_count=len(positive.free_core),
            free_core_digest=_row_digest(positive.free_core),
            intermediate_ledger_byte_count=len(intermediate_bytes),
            intermediate_ledger_digest=hashlib.sha256(intermediate_bytes).hexdigest(),
            negative_normalized_intermediate_ledger_byte_count=len(negative_intermediate_bytes),
            negative_normalized_intermediate_ledger_digest=hashlib.sha256(
                negative_intermediate_bytes
            ).hexdigest(),
            positive_intermediate_ledgers=positive_ledgers,
            negative_intermediate_ledgers=negative_ledgers,
            inner_active_mode_pair_count=sum(
                row.active_inner_mode_pair_count for row in positive_ledgers
            ),
            inner_raw_nonzero_ordered_interaction_count=sum(
                row.inner_raw_interaction_count for row in positive_ledgers
            ),
            inner_aggregated_source_row_count=sum(
                row.inner_source_row_count for row in positive_ledgers
            ),
            inner_duhamel_row_count=sum(row.inner_response_row_count for row in positive_ledgers),
            outer_raw_nonzero_ordered_interaction_count=sum(
                row.outer_raw_interaction_count for row in positive_ledgers
            ),
            outer_partial_aggregated_row_count=sum(
                row.outer_source_row_count for row in positive_ledgers
            ),
            outer_source_row_count=len(positive_outer_source),
            outer_source_digest=_row_digest(positive_outer_source),
            second_feedback_row_count=len(positive_second),
            second_feedback_digest=_row_digest(positive_second),
            negative_target_replayed=True,
            intermediate_modes_are_hermitian=True,
            positive_and_negative_sources_are_hermitian=True,
            positive_and_negative_responses_are_hermitian=True,
            every_outer_field_is_transverse=True,
        ),
        second_feedback=second_endpoint,
        negative_second_feedback=negative_second_endpoint,
        depth_two_prefix=prefix_endpoint,
        negative_depth_two_prefix=negative_prefix_endpoint,
        hermitian_replay=(
            source_core_replay,
            free_core_replay,
            outer_source_replay,
            second_replay,
            prefix_forcing_replay,
            prefix_response_replay,
        ),
        b106_pair_cap=B106_PAIR_CAP,
        per_hermitian_mode_cap=PER_HERMITIAN_MODE_CAP,
        necessary_omitted_cancellation=necessary_cancellation,
        second_feedback_reduces_first_prefix=False,
        depth_two_prefix_exceeds_first_prefix=True,
        depth_two_prefix_exceeds_per_pair_cap=True,
        omitted_response_identity=OmittedResponseIdentityLedger(
            omitted_response_name="h2=w-y0-y1-y2",
            linear_remainder="L^3w",
            nonlinear_remainder="(I+L+L^2)N(w)",
            requires_neumann_convergence=False,
        ),
        truth_boundary=SecondFeedbackTruthBoundary(
            omitted_linear_response_bounded=False,
            nonlinear_response_bounded=False,
            full_response_enclosed=False,
            complete_b106_endpoint_box_proved=False,
            trajectory_through_t4_proved=False,
            b95_entry_proved=False,
            global_regularity_proved=False,
            clay_solution_proved=False,
        ),
    )
    return B145SecondFeedbackCertificate(
        schema_version=SCHEMA_VERSION,
        ledger=ledger,
        mathematical_digest=hashlib.sha256(ledger.model_dump_json().encode()).hexdigest(),
    )
