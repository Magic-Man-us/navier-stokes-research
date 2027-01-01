from __future__ import annotations

import argparse
import gc
import hashlib
import logging
from functools import cache
from pathlib import Path
from typing import Annotated, Literal, Self

import numpy as np
import numpy.typing as npt
from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.certification import b233_periodic_adjoint_feshbach as b233
from ns_persistence.certification import b248_true_action_gram_boundary as b248
from ns_persistence.experiments import b234_heat_layer_adjoint_scout as b234
from ns_persistence.experiments import b245_block_schur_continuation as b245
from ns_persistence.types import Sha256Digest

type ComplexMatrix = npt.NDArray[np.complex128]
type ComplexSingleMatrix = npt.NDArray[np.complex64]
type IntegerMatrix = npt.NDArray[np.int64]
type QuantizedTrial = npt.NDArray[np.int16]
type RealVector = npt.NDArray[np.float64]

FiniteFloat = Annotated[float, Strict(), Field(allow_inf_nan=False)]
PositiveFloat = Annotated[float, Strict(), Field(gt=0.0, allow_inf_nan=False)]
PositiveInteger = Annotated[int, Strict(), Field(gt=0)]

ROOT = Path(__file__).resolve().parents[3]
TRIAL_PATH = ROOT / "research/runs/b249-directed-compact-trial/b249-trial.npz"
PROOF_PATH = ROOT / "proofs/drafts/b249-exact-dyadic-trial.md"
REPORT_PATH = ROOT / "research/runs/b249-directed-compact-trial/b249-report.json"
TRIAL_SHA256: Sha256Digest = "cd70fe32b4c502ef2d0e1c75cd283c7f8ce9dfc70c4eeb80f609c01341c97688"
QUANTIZED_SHA256: Sha256Digest = "a692eba6cf34b988acb99a41614e099b581e4075b941d45a10de53ff42cffa80"
EXPONENTS_SHA256: Sha256Digest = "1d0480e80d5809fef006a6d508afe49a5b67901cdc953dd970b593e46c2294bd"
MODES_SHA256: Sha256Digest = "eb90b8c4da1d476e1decd43a6978a48beb9a53462e425a9e5689d051a32942d7"
DECODED_SHA256: Sha256Digest = "de840287dce8a47e94ec86366736ff25ebdb3e22f7c7ecdfa14c96a0bdffd700"
NONZERO_MODES_SHA256: Sha256Digest = (
    "366dbd7d5029347c58135ba024926ee890fe96618d857a2cc410151bbb5bb6be"
)
B233_SOURCE_SHA256: Sha256Digest = (
    "558e1b69d5a25b4df6e1ed99d33c9a9ed313ef5d9d4d26ae54c64ea1d65eae1e"
)
B234_SOURCE_SHA256: Sha256Digest = (
    "65becf1463a54ab27080e75ab26fedaf5f1dc4a0794ccd5d1adbfbec231c90b0"
)
B235_SOURCE_SHA256: Sha256Digest = (
    "3630f8b00a4b3d1598cac7f2cd320dbfc8552ba730bf3ac6e49105d325e48f3c"
)
B241_SOURCE_SHA256: Sha256Digest = (
    "486ea0332c981b2a280ef50818a2ac74001443913985a5b6201daa7c987868bb"
)
B245_SOURCE_SHA256: Sha256Digest = (
    "cf244c85f9b105012c836b3c292aa1f311aa80c67479f75919c4c8e3ab89ea85"
)
B245_REPORT_SHA256: Sha256Digest = (
    "4a8c4670dd4dd985b06e244792e176bcfd96ee6d0f494627287b188feb98059a"
)
B245_PAYLOAD_SHA256: Sha256Digest = (
    "df3e702634313743d4fd7835a7228a35d9cec5286f9cdb856f42fcb4dc5e73af"
)
B248_SOURCE_SHA256: Sha256Digest = (
    "424740e9fc534a7ea133bccc45cd16f272829e017ccd268f9fe63bbbf3d7e083"
)
B248_REPORT_SHA256: Sha256Digest = (
    "2ed9940cfaef5772d0d8f7142a1aa2896c10ee950ba3ef0d53aef010695ebb33"
)
B248_PAYLOAD_SHA256: Sha256Digest = (
    "3ae21a25e3c8701c4c990bed6ce1fc78a63c5afa9554504202018b6504a48ffa"
)
PROOF_SHA256: Sha256Digest = "ab9d0ac9c11dc4a7e55a3e8643acae26f8dde8d5033732936d15bfd73b86966c"
PAYLOAD_SHA256: Sha256Digest = "071608afcd7bf06769b0564da2d65c98f75dc32425860ab3b3425711db02d1b7"
VERDICT: Literal["EXACT_DYADIC_TRIAL_FROZEN_NONDIRECTED_REPLAY_POSITIVE"] = (
    "EXACT_DYADIC_TRIAL_FROZEN_NONDIRECTED_REPLAY_POSITIVE"
)
TRIAL_ROWS: Literal[271616] = 271_616
TRIAL_COLUMNS: Literal[153] = 153
NONZERO_TRIAL_ROWS: Literal[215072] = 215_072
ZERO_TRIAL_ROWS: Literal[56544] = 56_544
LOW_DIMENSION: Literal[8] = 8
BLOCK_ROWS: Literal[4096] = 4096
BLOCK_COUNT: Literal[67] = 67
SIGNIFICAND_BITS: Literal[15] = 15
INPUT_Y_CUTOFF: Literal[132] = 132
INPUT_Z_CUTOFF: Literal[512] = 512
PROFILE_CUTOFF: Literal[768] = 768
OUTPUT_Y_CUTOFF: Literal[135] = 135
OUTPUT_Z_CUTOFF: Literal[1280] = 1280
FFT_SIZE: Literal[4096] = 4096
ACTION_BLOCK_COLUMNS: Literal[4] = 4
CANDIDATE_GATE = 1.2e-10
LOGGER = logging.getLogger(__name__)


class _B249Model(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        validate_default=True,
        revalidate_instances="always",
    )


class DependencyLedger(_B249Model):
    b233_source_sha256: Sha256Digest
    b234_source_sha256: Sha256Digest
    b235_source_sha256: Sha256Digest
    b241_source_sha256: Sha256Digest
    b245_source_sha256: Sha256Digest
    b245_report_sha256: Sha256Digest
    b245_payload_sha256: Sha256Digest
    b248_source_sha256: Sha256Digest
    b248_report_sha256: Sha256Digest
    b248_payload_sha256: Sha256Digest
    proof_sha256: Sha256Digest

    @model_validator(mode="after")
    def dependencies_match_runtime(self: Self) -> Self:
        if (
            self.b233_source_sha256,
            self.b234_source_sha256,
            self.b235_source_sha256,
            self.b241_source_sha256,
            self.b245_source_sha256,
            self.b245_report_sha256,
            self.b245_payload_sha256,
            self.b248_source_sha256,
            self.b248_report_sha256,
            self.b248_payload_sha256,
            self.proof_sha256,
        ) != (
            B233_SOURCE_SHA256,
            B234_SOURCE_SHA256,
            B235_SOURCE_SHA256,
            B241_SOURCE_SHA256,
            B245_SOURCE_SHA256,
            B245_REPORT_SHA256,
            B245_PAYLOAD_SHA256,
            B248_SOURCE_SHA256,
            B248_REPORT_SHA256,
            B248_PAYLOAD_SHA256,
            PROOF_SHA256,
        ):
            raise ValueError("the B249 sealed dependency identities drifted")
        paths = (
            ROOT / "src/ns_persistence/certification/b233_periodic_adjoint_feshbach.py",
            ROOT / "src/ns_persistence/experiments/b234_heat_layer_adjoint_scout.py",
            ROOT / "src/ns_persistence/experiments/b235_separated_near_null_residual.py",
            ROOT / "src/ns_persistence/experiments/b241_vertical_extension_falsifier.py",
            ROOT / "src/ns_persistence/experiments/b245_block_schur_continuation.py",
            ROOT / "research/runs/b245-block-schur-continuation/b245-report.json",
            ROOT / "src/ns_persistence/certification/b248_true_action_gram_boundary.py",
            ROOT / "research/runs/b248-true-action-gram-boundary/b248-report.json",
            PROOF_PATH,
        )
        if tuple(_sha256(path) for path in paths) != (
            self.b233_source_sha256,
            self.b234_source_sha256,
            self.b235_source_sha256,
            self.b241_source_sha256,
            self.b245_source_sha256,
            self.b245_report_sha256,
            self.b248_source_sha256,
            self.b248_report_sha256,
            self.proof_sha256,
        ):
            raise ValueError("the B249 runtime dependency bytes drifted")
        sealed_b245 = b245.B245BlockSchurContinuationReport.model_validate_json(
            paths[5].read_text(encoding="utf-8"),
            strict=True,
        )
        if sealed_b245.payload_sha256 != self.b245_payload_sha256:
            raise ValueError("B249 requires the sealed B245 payload")
        sealed_b248 = b248.B248TrueActionGramBoundaryReport.model_validate_json(
            paths[7].read_text(encoding="utf-8"),
            strict=True,
        )
        if sealed_b248.payload_sha256 != self.b248_payload_sha256:
            raise ValueError("B249 requires the sealed B248 payload")
        return self


class ArchiveIdentity(_B249Model):
    path: Literal["research/runs/b249-directed-compact-trial/b249-trial.npz"]
    byte_count: Literal[86628830]
    archive_sha256: Sha256Digest
    quantized_sha256: Sha256Digest
    scale_exponents_sha256: Sha256Digest
    modes_sha256: Sha256Digest
    nonzero_modes_sha256: Sha256Digest
    decoded_c_order_sha256: Sha256Digest
    quantized_shape: tuple[Literal[271616], Literal[153], Literal[2]]
    quantized_dtype: Literal["<i2"]
    scale_exponents_shape: tuple[Literal[67], Literal[153]]
    scale_exponents_dtype: Literal["<i2"]
    modes_shape: tuple[Literal[271616], Literal[2]]
    modes_dtype: Literal["<i8"]
    block_rows: Literal[4096]
    significand_bits: Literal[15]
    nonzero_trial_rows: Literal[215072]
    zero_trial_rows: Literal[56544]

    @model_validator(mode="after")
    def archive_reconstructs(self: Self) -> Self:
        identity = _archive_identity()
        if self.model_dump() != identity:
            raise ValueError("the B249 exact trial archive identity drifted")
        return self


class ExactDyadicRepresentation(_B249Model):
    normative_trial: Literal["unnormalized_U"]
    entry_formula: Literal["U_row_column=2^scale_exponent_block_column*(q_real+i*q_imag)"]
    every_component_exact_dyadic: Literal[True]
    decoded_complex64_exact: Literal[True]
    row_order_stored_with_trial: Literal[True]
    ambient_row_census: Literal["unique_(n,m)_with_-132<=n<=132_and_-512<=m<=512_and_n^2+m^2-5/2>0"]
    exact_nonzero_support: Literal["215072_stored_modes_subset_of_ambient_row_census"]
    b247_unnormalized_metric: Literal["M_U=beta^2*U_star*D_Q*U+(A_q*U)_star*D_Q^-1*(A_q*U)"]
    b247_source_cross: Literal["C_U=U_star*K"]
    finite_head_action_support_enclosure: Literal[
        "contained_in_abs(n)<=135_and_abs(m)<=1280_for_abs(j)<=768"
    ]
    archive_identity_proved: Literal[True]
    exact_support_containment_proved: Literal[True]
    trial_injectivity_proved: Literal[False]


class NondirectedReplay(_B249Model):
    arithmetic: Literal["binary64_fft_blas_solve_eigensolve_nondirected"]
    source: Literal["recorded_replay_rederived_from_sealed_B234_B245_binary64_code"]
    source_raw_sha256: Sha256Digest
    profile_cutoff: Literal[768]
    profile_one_raw_sha256: Sha256Digest
    profile_two_raw_sha256: Sha256Digest
    profile_three_raw_sha256: Sha256Digest
    ambient_output_rows: Literal[694022]
    metric_minimum_eigenvalue: PositiveFloat
    metric_maximum_eigenvalue: PositiveFloat
    metric_gershgorin_lower: PositiveFloat
    metric_condition: PositiveFloat
    source_cross_norm: PositiveFloat
    solve_residual: PositiveFloat
    lower_eigenvalues: tuple[
        PositiveFloat,
        PositiveFloat,
        PositiveFloat,
        PositiveFloat,
        PositiveFloat,
        PositiveFloat,
        PositiveFloat,
        PositiveFloat,
    ]
    survival_gate: PositiveFloat
    candidate_gate_passed: Literal[True]
    unsealed_predecessor_quantization_operator_norm: PositiveFloat
    predecessor_trial_persisted: Literal[False]
    quantization_transition_replayable: Literal[False]
    source_derivation_wall_seconds: PositiveFloat
    source_derivation_maximum_resident_kib: PositiveInteger
    action_replay_wall_seconds: PositiveFloat
    action_replay_maximum_resident_kib: PositiveInteger
    process_swap_count: Literal[0]

    @model_validator(mode="after")
    def replay_values_are_consistent(self: Self) -> Self:
        if self.metric_minimum_eigenvalue >= self.metric_maximum_eigenvalue:
            raise ValueError("the B249 sampled metric endpoints are not ordered")
        if self.metric_gershgorin_lower > self.metric_minimum_eigenvalue:
            raise ValueError("the B249 Gershgorin floor exceeds the sampled minimum")
        if tuple(sorted(self.lower_eigenvalues)) != self.lower_eigenvalues:
            raise ValueError("the B249 sampled lower spectrum is not ordered")
        if self.survival_gate != CANDIDATE_GATE:
            raise ValueError("the B249 candidate gate drifted")
        if self.lower_eigenvalues[0] < self.survival_gate:
            raise ValueError("the B249 exact-byte trial lost the candidate gate")
        return self


class AnalyticPreflight(_B249Model):
    normalized_trial_norm: PositiveFloat
    unnormalized_trial_norm: PositiveFloat
    vertical_weighted_trial_norm: PositiveFloat
    horizontal_weighted_trial_norm: PositiveFloat
    action_error: PositiveFloat
    source_cross_error: PositiveFloat
    metric_error: PositiveFloat
    final_metric_contribution: PositiveFloat
    final_cross_contribution: PositiveFloat
    total_analytic_contribution: PositiveFloat
    fraction_of_sampled_margin: PositiveFloat
    remaining_half_margin_finite_budget: PositiveFloat
    basis_norms_directed: Literal[False]
    analytic_bridge_certified: Literal[False]

    @model_validator(mode="after")
    def budget_reconstructs(self: Self) -> Self:
        if self.total_analytic_contribution != (
            self.final_metric_contribution + self.final_cross_contribution
        ):
            raise ValueError("the B249 analytic contribution does not reconstruct")
        if self.fraction_of_sampled_margin >= 0.01:
            raise ValueError("the B249 analytic preflight exceeded one percent of the margin")
        return self


class TruthBoundary(_B249Model):
    exact_dyadic_trial_archive_persisted: Literal[True]
    ambient_mode_census_proved: Literal[True]
    exact_nonzero_support_containment_proved: Literal[True]
    historical_b248_trial_reconstructed: Literal[False]
    finite_head_replay_observed_positive: Literal[True]
    finite_head_replay_directed: Literal[False]
    exact_trial_injectivity_proved: Literal[False]
    analytic_profile_action_gram_directed: Literal[False]
    exact_current_profile_lower_matrix_positive: Literal[False]
    current_adjoint_kernel_decided: Literal[False]
    external_source_compatibility_decided: Literal[False]
    stationary_root_constructed: Literal[False]
    trajectory_controlled: Literal[False]
    navier_stokes_regularity_proved: Literal[False]
    clay_problem_solved: Literal[False]
    literature_novelty_claimed: Literal[False]


class B249Payload(_B249Model):
    dependencies: DependencyLedger
    archive: ArchiveIdentity
    representation: ExactDyadicRepresentation
    replay: NondirectedReplay
    analytic_preflight: AnalyticPreflight
    truth: TruthBoundary

    @model_validator(mode="after")
    def identity_is_frozen(self: Self) -> Self:
        observed = hashlib.sha256(self.model_dump_json().encode()).hexdigest()
        if observed != PAYLOAD_SHA256:
            raise ValueError("the B249 frozen payload identity drifted")
        return self


class B249ExactDyadicTrialReport(_B249Model):
    schema_version: Literal["b249-exact-dyadic-trial-v1"]
    verdict: Literal["EXACT_DYADIC_TRIAL_FROZEN_NONDIRECTED_REPLAY_POSITIVE"]
    payload: B249Payload
    payload_sha256: Sha256Digest

    @model_validator(mode="after")
    def digest_reconstructs(self: Self) -> Self:
        observed = hashlib.sha256(self.payload.model_dump_json().encode()).hexdigest()
        if observed != self.payload_sha256:
            raise ValueError("the B249 report digest does not reconstruct")
        return self


class ReplayResult(_B249Model):
    metric_minimum_eigenvalue: PositiveFloat
    metric_maximum_eigenvalue: PositiveFloat
    metric_gershgorin_lower: PositiveFloat
    metric_condition: PositiveFloat
    source_cross_norm: PositiveFloat
    solve_residual: PositiveFloat
    lower_eigenvalues: tuple[
        PositiveFloat,
        PositiveFloat,
        PositiveFloat,
        PositiveFloat,
        PositiveFloat,
        PositiveFloat,
        PositiveFloat,
        PositiveFloat,
    ]
    source_raw_sha256: Sha256Digest


def _sha256(path: Path) -> Sha256Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _array_sha256(array: npt.NDArray[np.generic]) -> Sha256Digest:
    return hashlib.sha256(np.ascontiguousarray(array).tobytes()).hexdigest()


def _ambient_census_is_complete(modes: IntegerMatrix) -> bool:
    horizontal = modes[:, 0]
    vertical = modes[:, 1]
    if np.any(np.abs(horizontal) > INPUT_Y_CUTOFF) or np.any(np.abs(vertical) > INPUT_Z_CUTOFF):
        return False
    keys = (horizontal + INPUT_Y_CUTOFF) * (2 * INPUT_Z_CUTOFF + 1)
    keys += vertical + INPUT_Z_CUTOFF
    if np.unique(keys).size != TRIAL_ROWS:
        return False
    expected = np.zeros((2 * INPUT_Y_CUTOFF + 1, 2 * INPUT_Z_CUTOFF + 1), dtype=np.bool_)
    expected_horizontal = np.arange(-INPUT_Y_CUTOFF, INPUT_Y_CUTOFF + 1, dtype=np.int64)
    expected_vertical = np.arange(-INPUT_Z_CUTOFF, INPUT_Z_CUTOFF + 1, dtype=np.int64)
    gaps = expected_horizontal[:, None] ** 2 + expected_vertical[None, :] ** 2 - b234.SPECTRAL_VALUE
    expected[gaps > 0.0] = True
    observed = np.zeros_like(expected)
    observed[horizontal + INPUT_Y_CUTOFF, vertical + INPUT_Z_CUTOFF] = True
    return bool(np.array_equal(observed, expected))


@cache
def _decoded_trial() -> tuple[ComplexSingleMatrix, IntegerMatrix]:
    with np.load(TRIAL_PATH, allow_pickle=False) as archive:
        if tuple(archive.files) != (
            "quantized",
            "scale_exponents",
            "modes",
            "block_rows",
            "significand_bits",
        ):
            raise ValueError("the B249 archive member order drifted")
        quantized = np.asarray(archive["quantized"])
        scale_exponents = np.asarray(archive["scale_exponents"])
        modes = np.asarray(archive["modes"])
        block_rows = int(np.asarray(archive["block_rows"]).item())
        significand_bits = int(np.asarray(archive["significand_bits"]).item())
    if quantized.shape != (TRIAL_ROWS, TRIAL_COLUMNS, 2) or quantized.dtype.str != "<i2":
        raise ValueError("the B249 quantized trial shape or dtype drifted")
    if scale_exponents.shape != (BLOCK_COUNT, TRIAL_COLUMNS) or (
        scale_exponents.dtype.str != "<i2"
    ):
        raise ValueError("the B249 exponent shape or dtype drifted")
    if modes.shape != (TRIAL_ROWS, 2) or modes.dtype.str != "<i8":
        raise ValueError("the B249 mode shape or dtype drifted")
    if block_rows != BLOCK_ROWS or significand_bits != SIGNIFICAND_BITS:
        raise ValueError("the B249 encoding parameters drifted")
    if not _ambient_census_is_complete(modes):
        raise ValueError("the B249 ambient row census is incomplete or duplicated")
    nonzero_rows = np.any(quantized != 0, axis=(1, 2))
    if int(np.count_nonzero(nonzero_rows)) != NONZERO_TRIAL_ROWS:
        raise ValueError("the B249 nonzero trial-row count drifted")
    if _array_sha256(modes[nonzero_rows, :]) != NONZERO_MODES_SHA256:
        raise ValueError("the B249 exact nonzero mode support drifted")
    decoded = np.empty((TRIAL_ROWS, TRIAL_COLUMNS), dtype=np.complex64)
    for block_index, row_start in enumerate(range(0, TRIAL_ROWS, BLOCK_ROWS)):
        row_stop = min(row_start + BLOCK_ROWS, TRIAL_ROWS)
        scales = np.exp2(scale_exponents[block_index, :].astype(np.float64))
        decoded_block = (
            quantized[row_start:row_stop, :, 0].astype(np.float64)
            + 1j * quantized[row_start:row_stop, :, 1].astype(np.float64)
        ) * scales[None, :]
        converted = decoded_block.astype(np.complex64)
        if not np.array_equal(converted.astype(np.complex128), decoded_block):
            raise ValueError("the B249 integer-power decoding is not exact in complex64")
        decoded[row_start:row_stop, :] = converted
    if _array_sha256(quantized) != QUANTIZED_SHA256:
        raise ValueError("the B249 quantized raw bytes drifted")
    if _array_sha256(scale_exponents) != EXPONENTS_SHA256:
        raise ValueError("the B249 exponent raw bytes drifted")
    if _array_sha256(modes) != MODES_SHA256:
        raise ValueError("the B249 mode raw bytes drifted")
    if _array_sha256(decoded) != DECODED_SHA256:
        raise ValueError("the B249 decoded trial bytes drifted")
    return decoded, modes


@cache
def _archive_identity() -> dict[str, object]:
    decoded, modes = _decoded_trial()
    with np.load(TRIAL_PATH, allow_pickle=False) as archive:
        quantized = np.asarray(archive["quantized"])
        scale_exponents = np.asarray(archive["scale_exponents"])
    nonzero_rows = np.any(quantized != 0, axis=(1, 2))
    return {
        "path": "research/runs/b249-directed-compact-trial/b249-trial.npz",
        "byte_count": TRIAL_PATH.stat().st_size,
        "archive_sha256": _sha256(TRIAL_PATH),
        "quantized_sha256": _array_sha256(quantized),
        "scale_exponents_sha256": _array_sha256(scale_exponents),
        "modes_sha256": _array_sha256(modes),
        "nonzero_modes_sha256": _array_sha256(modes[nonzero_rows, :]),
        "decoded_c_order_sha256": _array_sha256(decoded),
        "quantized_shape": quantized.shape,
        "quantized_dtype": quantized.dtype.str,
        "scale_exponents_shape": scale_exponents.shape,
        "scale_exponents_dtype": scale_exponents.dtype.str,
        "modes_shape": modes.shape,
        "modes_dtype": modes.dtype.str,
        "block_rows": BLOCK_ROWS,
        "significand_bits": SIGNIFICAND_BITS,
        "nonzero_trial_rows": int(np.count_nonzero(nonzero_rows)),
        "zero_trial_rows": int(np.count_nonzero(~nonzero_rows)),
    }


def _derive_active_source(expected_modes: IntegerMatrix) -> ComplexMatrix:
    maximum_y = b245.Y_CUTOFFS[-1]
    maximum_z = b245.MAXIMUM_Z_FREQUENCY
    block_modes, _, _, _ = b245._assemble_blocks(maximum_y, maximum_z)
    high_modes = tuple(mode for block in block_modes for mode in block)
    _, _, high_low = b245._assemble_cross_blocks(maximum_y, maximum_z, block_modes)
    cutoff = b234.CutoffSpec(
        maximum_y_frequency=maximum_y,
        maximum_z_frequency=maximum_z,
    )
    retained_modes = b234._mode_census(cutoff)
    mode_index = {mode: index for index, mode in enumerate(retained_modes)}
    low_indices = np.asarray(
        [mode_index[mode] for mode in b233.LOW_MODES],
        dtype=np.int64,
    )
    low_embedding = np.zeros(
        (len(retained_modes), LOW_DIMENSION),
        dtype=np.complex128,
    )
    low_embedding[low_indices, np.arange(LOW_DIMENSION)] = 1.0
    source_exterior, exterior_modes = b245._exterior_residual(
        maximum_y,
        retained_modes,
        low_embedding,
    )
    sampled_modes = np.vstack((np.asarray(high_modes, dtype=np.int64), exterior_modes))
    source = np.vstack((-high_low, source_exterior))
    gaps = (
        sampled_modes[:, 0].astype(np.float64) ** 2
        + sampled_modes[:, 1].astype(np.float64) ** 2
        - b234.SPECTRAL_VALUE
    )
    active = np.abs(sampled_modes[:, 1]) <= INPUT_Z_CUTOFF
    if not np.array_equal(sampled_modes[active, :], expected_modes):
        raise ValueError("the B249 rederived source mode order drifted")
    result = source[active, :] / np.sqrt(gaps[active])[:, None]
    del block_modes, high_low, low_embedding, source_exterior, sampled_modes, source
    gc.collect()
    return np.asarray(result, dtype=np.complex128)


def _profile_head_data() -> tuple[
    dict[int, ComplexMatrix],
    dict[int, ComplexMatrix],
    tuple[Sha256Digest, Sha256Digest, Sha256Digest],
]:
    profile_frequencies = np.arange(-PROFILE_CUTOFF, PROFILE_CUTOFF + 1, dtype=np.int64)
    coefficients = b234._profile_samples(
        b234.deep_configuration(),
        b245.VERTICAL_GRID,
    ).coefficients
    profile_ffts: dict[int, ComplexMatrix] = {}
    derivative_ffts: dict[int, ComplexMatrix] = {}
    raw_hashes: list[Sha256Digest] = []
    for absolute_shift in (1, 2, 3):
        head = np.asarray(
            coefficients[absolute_shift][profile_frequencies % b245.VERTICAL_GRID],
            dtype=np.complex128,
        )
        raw_hashes.append(_array_sha256(head))
        profile_ffts[absolute_shift] = np.fft.fft(head, n=FFT_SIZE)
        derivative_ffts[absolute_shift] = np.fft.fft(
            profile_frequencies * head,
            n=FFT_SIZE,
        )
    return profile_ffts, derivative_ffts, (raw_hashes[0], raw_hashes[1], raw_hashes[2])


def _finite_head_action(
    trial: ComplexMatrix,
    modes: IntegerMatrix,
) -> tuple[ComplexMatrix, tuple[Sha256Digest, Sha256Digest, Sha256Digest]]:
    input_y_frequencies = np.arange(-INPUT_Y_CUTOFF, INPUT_Y_CUTOFF + 1, dtype=np.int64)
    input_vertical_frequencies = np.arange(
        -INPUT_Z_CUTOFF,
        INPUT_Z_CUTOFF + 1,
        dtype=np.int64,
    )
    output_y_frequencies = np.arange(-OUTPUT_Y_CUTOFF, OUTPUT_Y_CUTOFF + 1, dtype=np.int64)
    output_vertical_frequencies = np.arange(
        -OUTPUT_Z_CUTOFF,
        OUTPUT_Z_CUTOFF + 1,
        dtype=np.int64,
    )
    input_y_indices = modes[:, 0] + INPUT_Y_CUTOFF
    input_vertical_indices = modes[:, 1] + INPUT_Z_CUTOFF
    output_y_indices = {
        shift: input_y_frequencies + shift + OUTPUT_Y_CUTOFF for shift in b245.PLANAR_SHIFTS
    }
    profile_ffts, derivative_ffts, profile_hashes = _profile_head_data()
    output_gaps = (
        output_y_frequencies[:, None].astype(np.float64) ** 2
        + output_vertical_frequencies[None, :].astype(np.float64) ** 2
        - b234.SPECTRAL_VALUE
    )
    output_high = output_gaps > 0.0
    if int(np.count_nonzero(output_high)) != 694_022:
        raise ValueError("the B249 active output census drifted")
    action = np.empty(
        (int(np.count_nonzero(output_high)), TRIAL_COLUMNS),
        dtype=np.complex128,
    )
    for column_start in range(0, TRIAL_COLUMNS, ACTION_BLOCK_COLUMNS):
        column_stop = min(column_start + ACTION_BLOCK_COLUMNS, TRIAL_COLUMNS)
        dense_input = np.zeros(
            (
                input_y_frequencies.size,
                input_vertical_frequencies.size,
                column_stop - column_start,
            ),
            dtype=np.complex128,
        )
        dense_input[input_y_indices, input_vertical_indices, :] = trial[
            :,
            column_start:column_stop,
        ]
        input_fft = np.fft.fft(dense_input, n=FFT_SIZE, axis=1)
        differentiated_input_fft = np.fft.fft(
            input_vertical_frequencies[None, :, None] * dense_input,
            n=FFT_SIZE,
            axis=1,
        )
        output_fft = np.zeros(
            (
                output_y_frequencies.size,
                FFT_SIZE,
                column_stop - column_start,
            ),
            dtype=np.complex128,
        )
        for planar_shift in b245.PLANAR_SHIFTS:
            absolute_shift = abs(planar_shift)
            output_fft[output_y_indices[planar_shift], :, :] += 1j * (
                differentiated_input_fft * profile_ffts[absolute_shift][None, :, None]
                - input_y_frequencies[:, None, None]
                / planar_shift
                * input_fft
                * derivative_ffts[absolute_shift][None, :, None]
            )
        output = np.fft.ifft(output_fft, axis=1)[:, : output_vertical_frequencies.size, :]
        normalized_output = output / np.sqrt(np.where(output_high, output_gaps, 1.0))[:, :, None]
        action[:, column_start:column_stop] = normalized_output[output_high, :]
        LOGGER.info("B249 replayed action columns %d:%d", column_start, column_stop)
    return action, profile_hashes


def replay_nondirected() -> ReplayResult:
    stored_trial, modes = _decoded_trial()
    trial = np.asarray(stored_trial, dtype=np.complex128)
    input_gaps = (
        modes[:, 0].astype(np.float64) ** 2
        + modes[:, 1].astype(np.float64) ** 2
        - b234.SPECTRAL_VALUE
    )
    normalized_trial = np.sqrt(input_gaps)[:, None] * trial
    source = _derive_active_source(modes)
    source_sha256 = _array_sha256(source)
    action, profile_hashes = _finite_head_action(trial, modes)
    if profile_hashes != (
        "b8aa25d1227e5f9a47ae30be49e83f5d512ce9f288cd885e13977e709fd97fa9",
        "762f50a602ee421c535077a1e727b518e3f1b6bba82b05cdbb8c6869de2de7ed",
        "142ba127818b5277543a929ea0df746f90e9c448cf88a1939ad17a60953c0ba9",
    ):
        raise ValueError("the B249 finite profile-head bytes drifted")
    weighted_basis_gram = normalized_trial.conjugate().T @ normalized_trial
    action_gram = action.conjugate().T @ action
    metric = b234.BETA**2 * weighted_basis_gram + action_gram
    metric = (metric + metric.conjugate().T) / 2.0
    cross = normalized_trial.conjugate().T @ source
    coefficients = np.linalg.solve(metric, cross)
    low_gaps = np.asarray(
        [n * n + m * m - b234.SPECTRAL_VALUE for n, m in b233.LOW_MODES],
        dtype=np.float64,
    )
    diffusion_low = np.diag(b234.BETA * low_gaps).astype(np.complex128)
    correction = b234.BETA * cross.conjugate().T @ coefficients
    correction = (correction + correction.conjugate().T) / 2.0
    lower = diffusion_low + correction
    metric_eigenvalues = np.linalg.eigvalsh(metric)
    lower_eigenvalues = np.linalg.eigvalsh(lower)
    off_diagonal_rows = np.sum(np.abs(metric), axis=1) - np.abs(np.diag(metric))
    gershgorin_lower = float(np.min(np.real(np.diag(metric)) - off_diagonal_rows))
    solve_residual = float(
        np.linalg.norm(metric @ coefficients - cross)
        / (np.linalg.norm(metric) * np.linalg.norm(coefficients) + np.linalg.norm(cross))
    )
    lower_values = tuple(float(value) for value in lower_eigenvalues)
    if len(lower_values) != LOW_DIMENSION:
        raise ValueError("the B249 low spectrum dimension drifted")
    return ReplayResult(
        metric_minimum_eigenvalue=float(metric_eigenvalues[0]),
        metric_maximum_eigenvalue=float(metric_eigenvalues[-1]),
        metric_gershgorin_lower=gershgorin_lower,
        metric_condition=float(metric_eigenvalues[-1] / metric_eigenvalues[0]),
        source_cross_norm=float(np.linalg.svd(cross, compute_uv=False)[0]),
        solve_residual=solve_residual,
        lower_eigenvalues=(
            lower_values[0],
            lower_values[1],
            lower_values[2],
            lower_values[3],
            lower_values[4],
            lower_values[5],
            lower_values[6],
            lower_values[7],
        ),
        source_raw_sha256=source_sha256,
    )


def _payload_fields() -> tuple[
    DependencyLedger,
    ArchiveIdentity,
    ExactDyadicRepresentation,
    NondirectedReplay,
    AnalyticPreflight,
    TruthBoundary,
]:
    dependencies = DependencyLedger(
        b233_source_sha256=B233_SOURCE_SHA256,
        b234_source_sha256=B234_SOURCE_SHA256,
        b235_source_sha256=B235_SOURCE_SHA256,
        b241_source_sha256=B241_SOURCE_SHA256,
        b245_source_sha256=B245_SOURCE_SHA256,
        b245_report_sha256=B245_REPORT_SHA256,
        b245_payload_sha256=B245_PAYLOAD_SHA256,
        b248_source_sha256=B248_SOURCE_SHA256,
        b248_report_sha256=B248_REPORT_SHA256,
        b248_payload_sha256=B248_PAYLOAD_SHA256,
        proof_sha256=PROOF_SHA256,
    )
    archive = ArchiveIdentity.model_validate(_archive_identity(), strict=True)
    representation = ExactDyadicRepresentation(
        normative_trial="unnormalized_U",
        entry_formula="U_row_column=2^scale_exponent_block_column*(q_real+i*q_imag)",
        every_component_exact_dyadic=True,
        decoded_complex64_exact=True,
        row_order_stored_with_trial=True,
        ambient_row_census=("unique_(n,m)_with_-132<=n<=132_and_-512<=m<=512_and_n^2+m^2-5/2>0"),
        exact_nonzero_support="215072_stored_modes_subset_of_ambient_row_census",
        b247_unnormalized_metric=("M_U=beta^2*U_star*D_Q*U+(A_q*U)_star*D_Q^-1*(A_q*U)"),
        b247_source_cross="C_U=U_star*K",
        finite_head_action_support_enclosure=(
            "contained_in_abs(n)<=135_and_abs(m)<=1280_for_abs(j)<=768"
        ),
        archive_identity_proved=True,
        exact_support_containment_proved=True,
        trial_injectivity_proved=False,
    )
    replay = NondirectedReplay(
        arithmetic="binary64_fft_blas_solve_eigensolve_nondirected",
        source="recorded_replay_rederived_from_sealed_B234_B245_binary64_code",
        source_raw_sha256="3c2e5bd7eb545c904924803bfaa8963c9466094e76bfd9fcaf525a49ea4caf93",
        profile_cutoff=PROFILE_CUTOFF,
        profile_one_raw_sha256=("b8aa25d1227e5f9a47ae30be49e83f5d512ce9f288cd885e13977e709fd97fa9"),
        profile_two_raw_sha256=("762f50a602ee421c535077a1e727b518e3f1b6bba82b05cdbb8c6869de2de7ed"),
        profile_three_raw_sha256=(
            "142ba127818b5277543a929ea0df746f90e9c448cf88a1939ad17a60953c0ba9"
        ),
        ambient_output_rows=694_022,
        metric_minimum_eigenvalue=0.978904333744135,
        metric_maximum_eigenvalue=1.0231588314618807,
        metric_gershgorin_lower=0.8224523960614185,
        metric_condition=1.0452081947052785,
        source_cross_norm=13.80460875143927,
        solve_residual=3.2875263528439706e-17,
        lower_eigenvalues=(
            1.3245012774002082e-10,
            2.4256870272069423e-9,
            1.3514790784948913e-8,
            2.565241973265495e-8,
            2.8606699853237592e-8,
            6.698080286747197e-7,
            1.1085038025583134e-6,
            1.8973582691143422e-6,
        ),
        survival_gate=CANDIDATE_GATE,
        candidate_gate_passed=True,
        unsealed_predecessor_quantization_operator_norm=118.57743955909628,
        predecessor_trial_persisted=False,
        quantization_transition_replayable=False,
        source_derivation_wall_seconds=4.53,
        source_derivation_maximum_resident_kib=7_283_508,
        action_replay_wall_seconds=14.63,
        action_replay_maximum_resident_kib=5_165_988,
        process_swap_count=0,
    )
    analytic_preflight = AnalyticPreflight(
        normalized_trial_norm=22_759_727.5699772,
        unnormalized_trial_norm=576_746.6729428952,
        vertical_weighted_trial_norm=18_517_215.62365975,
        horizontal_weighted_trial_norm=13_264_627.579869537,
        action_error=6.61210183731466e-8,
        source_cross_error=7.118337763113758e-8,
        metric_error=1.3376456214038394e-7,
        final_metric_contribution=2.66016658634845e-13,
        final_cross_contribution=2.0076705076559422e-14,
        total_analytic_contribution=2.860933637114044e-13,
        fraction_of_sampled_margin=0.0021600082128494552,
        remaining_half_margin_finite_budget=6.593897050629901e-11,
        basis_norms_directed=False,
        analytic_bridge_certified=False,
    )
    truth = TruthBoundary(
        exact_dyadic_trial_archive_persisted=True,
        ambient_mode_census_proved=True,
        exact_nonzero_support_containment_proved=True,
        historical_b248_trial_reconstructed=False,
        finite_head_replay_observed_positive=True,
        finite_head_replay_directed=False,
        exact_trial_injectivity_proved=False,
        analytic_profile_action_gram_directed=False,
        exact_current_profile_lower_matrix_positive=False,
        current_adjoint_kernel_decided=False,
        external_source_compatibility_decided=False,
        stationary_root_constructed=False,
        trajectory_controlled=False,
        navier_stokes_regularity_proved=False,
        clay_problem_solved=False,
        literature_novelty_claimed=False,
    )
    return dependencies, archive, representation, replay, analytic_preflight, truth


def build_b249_exact_dyadic_trial() -> B249ExactDyadicTrialReport:
    dependencies, archive, representation, replay, analytic_preflight, truth = _payload_fields()
    payload = B249Payload(
        dependencies=dependencies,
        archive=archive,
        representation=representation,
        replay=replay,
        analytic_preflight=analytic_preflight,
        truth=truth,
    )
    return B249ExactDyadicTrialReport(
        schema_version="b249-exact-dyadic-trial-v1",
        verdict=VERDICT,
        payload=payload,
        payload_sha256=hashlib.sha256(payload.model_dump_json().encode()).hexdigest(),
    )


def _replay_matches_recorded(observed: ReplayResult, recorded: NondirectedReplay) -> bool:
    observed_values = np.asarray(
        (
            observed.metric_minimum_eigenvalue,
            observed.metric_maximum_eigenvalue,
            observed.metric_gershgorin_lower,
            observed.metric_condition,
            observed.source_cross_norm,
            observed.solve_residual,
            *observed.lower_eigenvalues,
        ),
        dtype=np.float64,
    )
    recorded_values = np.asarray(
        (
            recorded.metric_minimum_eigenvalue,
            recorded.metric_maximum_eigenvalue,
            recorded.metric_gershgorin_lower,
            recorded.metric_condition,
            recorded.source_cross_norm,
            recorded.solve_residual,
            *recorded.lower_eigenvalues,
        ),
        dtype=np.float64,
    )
    return bool(
        observed.source_raw_sha256 == recorded.source_raw_sha256
        and np.allclose(observed_values, recorded_values, rtol=5e-12, atol=5e-18)
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the B249 exact-dyadic trial checkpoint.")
    parser.add_argument("output", type=Path)
    parser.add_argument("--replay", action="store_true")
    arguments = parser.parse_args()
    report = build_b249_exact_dyadic_trial()
    if arguments.replay:
        observed = replay_nondirected()
        if not _replay_matches_recorded(observed, report.payload.replay):
            raise RuntimeError("the B249 nondirected replay drifted outside its tolerance")
    arguments.output.parent.mkdir(parents=True, exist_ok=True)
    arguments.output.write_text(report.model_dump_json(indent=2) + "\n", encoding="utf-8")
    LOGGER.info("wrote B249 report=%s digest=%s", arguments.output, report.payload_sha256)


if __name__ == "__main__":
    main()
