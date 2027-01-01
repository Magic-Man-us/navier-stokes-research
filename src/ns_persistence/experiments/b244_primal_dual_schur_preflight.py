from __future__ import annotations

import argparse
import gc
import hashlib
import logging
from fractions import Fraction
from functools import cache
from pathlib import Path
from typing import Annotated, Literal, Self

import numpy as np
from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

from ns_persistence.certification import b227_point_layer_resonance as b227
from ns_persistence.certification import b233_periodic_adjoint_feshbach as b233
from ns_persistence.experiments import b234_heat_layer_adjoint_scout as b234
from ns_persistence.experiments import b235_separated_near_null_residual as b235
from ns_persistence.experiments import b241_vertical_extension_falsifier as b241
from ns_persistence.types import Sha256Digest

type ComplexMatrix = np.ndarray[tuple[int, int], np.dtype[np.complex128]]
type IntegerMatrix = np.ndarray[tuple[int, int], np.dtype[np.int64]]
type ResidualLabel = Literal["primal", "dual"]
type SingularValues = tuple[
    float,
    float,
    float,
    float,
    float,
    float,
    float,
    float,
]

FiniteFloat = Annotated[float, Strict(), Field(allow_inf_nan=False)]
NonnegativeFloat = Annotated[float, Strict(), Field(ge=0.0, allow_inf_nan=False)]
PositiveFloat = Annotated[float, Strict(), Field(gt=0.0, allow_inf_nan=False)]

MAXIMUM_Y_FREQUENCY: Literal[17] = 17
MAXIMUM_Z_FREQUENCY: Literal[224] = 224
FULL_DIMENSION: Literal[15_714] = 15_714
HIGH_DIMENSION: Literal[15_706] = 15_706
LOW_DIMENSION: Literal[8] = 8
VERTICAL_GRID: Literal[8192] = 8192
HORIZONTAL_PADDING: Literal[3] = 3

EXACT_BETA = Fraction(1, 10**8)
EXACT_HIGH_GAP = Fraction(3, 2)
EXACT_GLOBAL_INVERSE_BOUND = 1 / (EXACT_BETA * EXACT_HIGH_GAP)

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
B241_COMMIT: Literal["0154275944c9d624c0e1ebad902baf20d2a91019"] = (
    "0154275944c9d624c0e1ebad902baf20d2a91019"
)
B241_REPORT_SHA256: Sha256Digest = (
    "0dc22971a511a930bc458448619ba4742eef3e94319083cb13d1e6e9a621227f"
)
B241_PAYLOAD_SHA256: Sha256Digest = (
    "875b4ed815762562079e2f050386b550bf02e2abf68ee0c2df59f43a47b35eb3"
)

VERDICT: Literal["PRIMAL_DUAL_SCHUR_PREFLIGHT_FAILED"] = "PRIMAL_DUAL_SCHUR_PREFLIGHT_FAILED"
LOGGER = logging.getLogger(__name__)
ROOT = Path(__file__).resolve().parents[3]


class _B244Model(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        validate_default=True,
        revalidate_instances="always",
    )


class DependencyLedger(_B244Model):
    b233_source_sha256: Sha256Digest
    b234_source_sha256: Sha256Digest
    b235_source_sha256: Sha256Digest
    b241_source_sha256: Sha256Digest
    b241_commit: Literal["0154275944c9d624c0e1ebad902baf20d2a91019"]
    b241_report_sha256: Sha256Digest
    b241_payload_sha256: Sha256Digest

    @model_validator(mode="after")
    def dependencies_match_runtime(self: Self) -> Self:
        observed = (
            self.b233_source_sha256,
            self.b234_source_sha256,
            self.b235_source_sha256,
            self.b241_source_sha256,
            self.b241_commit,
            self.b241_report_sha256,
            self.b241_payload_sha256,
        )
        expected = (
            B233_SOURCE_SHA256,
            B234_SOURCE_SHA256,
            B235_SOURCE_SHA256,
            B241_SOURCE_SHA256,
            B241_COMMIT,
            B241_REPORT_SHA256,
            B241_PAYLOAD_SHA256,
        )
        if observed != expected:
            raise ValueError("the B244 sealed dependency identities drifted")
        paths = (
            ROOT / "src/ns_persistence/certification/b233_periodic_adjoint_feshbach.py",
            ROOT / "src/ns_persistence/experiments/b234_heat_layer_adjoint_scout.py",
            ROOT / "src/ns_persistence/experiments/b235_separated_near_null_residual.py",
            ROOT / "src/ns_persistence/experiments/b241_vertical_extension_falsifier.py",
            ROOT / "research/runs/b241-vertical-extension-falsifier/b241-report.json",
        )
        runtime = tuple(_sha256(path) for path in paths)
        if runtime != (
            self.b233_source_sha256,
            self.b234_source_sha256,
            self.b235_source_sha256,
            self.b241_source_sha256,
            self.b241_report_sha256,
        ):
            raise ValueError("the B244 runtime dependency bytes drifted")
        report = b241.B241VerticalExtensionFalsifierReport.model_validate_json(
            paths[-1].read_text(encoding="utf-8"),
            strict=True,
        )
        if report.payload_sha256 != self.b241_payload_sha256:
            raise ValueError("B244 requires the sealed B241 payload")
        return self


class PrimalDualTheorem(_B244Model):
    inner_product: Literal["conjugate_linear_first_linear_second"]
    block_operator: Literal["L=[[M,K_star],[-K,B]]"]
    exact_schur: Literal["F=M+K_star*B_inverse*K"]
    primal_residual: Literal["R=K-B*Y_hat"]
    dual_residual: Literal["R_dagger=K-B_star*W_hat"]
    corrected_schur: Literal["F_pd=M+K_star*Y_hat+W_hat_star*R"]
    exact_remainder: Literal["F-F_pd=R_dagger_star*B_inverse*R"]
    global_bound: Literal["norm(F-F_pd)<=2/(3*beta)*norm(R_dagger)*norm(R)"]
    weighted_bound: Literal["norm(F-F_pd)<=1/beta*norm(D_Q^-1/2*R_dagger)*norm(D_Q^-1/2*R)"]
    weighted_bound_source: Literal[
        "real_inner(v,Bv)=beta*norm(D_Q^1/2*v)^2_and_weighted_Cauchy_Schwarz"
    ]
    beta: b227.ExactRational
    high_gap: b227.ExactRational
    global_inverse_bound: b227.ExactRational
    exact_theorem_proved: Literal[True]

    @model_validator(mode="after")
    def exact_constants_reconstruct(self: Self) -> Self:
        if self.beta.as_fraction() != EXACT_BETA:
            raise ValueError("the B244 exact beta drifted")
        if self.high_gap.as_fraction() != EXACT_HIGH_GAP:
            raise ValueError("the B244 exact high gap drifted")
        expected = 1 / (self.beta.as_fraction() * self.high_gap.as_fraction())
        if self.global_inverse_bound.as_fraction() != expected:
            raise ValueError("the B244 high-block inverse constant drifted")
        return self


class PreflightConfiguration(_B244Model):
    maximum_y_frequency: Literal[17]
    maximum_z_frequency: Literal[224]
    vertical_grid: Literal[8192]
    horizontal_padding: Literal[3]
    full_dimension: Literal[15_714]
    low_dimension: Literal[8]
    high_dimension: Literal[15_706]
    source_profile: Literal["sealed_B234_binary64_profile_arrays"]
    matrix_arithmetic: Literal["binary64_reconnaissance"]
    primal_coordinate_solve: Literal["B_N*Z_N=Q_N*L*P=-K_N_and_Y_hat_N=-Z_N"]
    dual_response_solve: Literal["B_N_star*W_hat_N=(P*L*Q_N)_star=K_N"]
    exterior_action: Literal["horizontal_padding_three_and_full_signed_8192_vertical_grid"]
    dual_exterior_identity: Literal["Q_ext*L_star*(P-W_hat_N)=-Q_ext*L*(P-W_hat_N)"]
    numpy_accuracy_used_as_proof_premise: Literal[False]


class ResidualEvidence(_B244Model):
    residual: ResidualLabel
    interior_frobenius: NonnegativeFloat
    sampled_residual_operator_norm: PositiveFloat
    exterior_operator_norm: PositiveFloat
    horizontal_exterior_operator_norm: PositiveFloat
    vertical_exterior_operator_norm: PositiveFloat
    weighted_horizontal_operator_norm: PositiveFloat
    weighted_vertical_operator_norm: PositiveFloat
    weighted_sampled_residual_operator_norm: PositiveFloat

    @model_validator(mode="after")
    def component_bounds_are_consistent(self: Self) -> Self:
        if self.exterior_operator_norm < max(
            self.horizontal_exterior_operator_norm,
            self.vertical_exterior_operator_norm,
        ):
            raise ValueError("a B244 exterior operator norm is below one component")
        if self.sampled_residual_operator_norm < self.exterior_operator_norm:
            raise ValueError("a B244 sampled residual norm is below its exterior restriction")
        if self.weighted_sampled_residual_operator_norm < max(
            self.weighted_horizontal_operator_norm,
            self.weighted_vertical_operator_norm,
        ):
            raise ValueError("a B244 weighted sampled norm is below one exterior component")
        return self


class SchurEvidence(_B244Model):
    transport_skew_adjoint_relative_defect: NonnegativeFloat
    finite_singular_values_descending: tuple[
        PositiveFloat,
        PositiveFloat,
        PositiveFloat,
        PositiveFloat,
        PositiveFloat,
        PositiveFloat,
        PositiveFloat,
        PositiveFloat,
    ]
    corrected_singular_values_descending: tuple[
        PositiveFloat,
        PositiveFloat,
        PositiveFloat,
        PositiveFloat,
        PositiveFloat,
        PositiveFloat,
        PositiveFloat,
        PositiveFloat,
    ]
    correction_operator_norm: NonnegativeFloat
    sampled_model_global_product_proxy: PositiveFloat
    sampled_model_weighted_product_proxy: PositiveFloat
    sampled_model_global_proxy_to_corrected_margin_ratio: PositiveFloat
    sampled_model_weighted_proxy_to_corrected_margin_ratio: PositiveFloat
    sampled_model_global_proxy_below_margin: Literal[False]
    sampled_model_weighted_proxy_below_margin: Literal[False]

    @model_validator(mode="after")
    def singular_values_and_gates_reconstruct(self: Self) -> Self:
        if tuple(sorted(self.finite_singular_values_descending, reverse=True)) != (
            self.finite_singular_values_descending
        ):
            raise ValueError("the B244 finite singular values are not descending")
        if tuple(sorted(self.corrected_singular_values_descending, reverse=True)) != (
            self.corrected_singular_values_descending
        ):
            raise ValueError("the B244 corrected singular values are not descending")
        margin = self.corrected_singular_values_descending[-1]
        if not np.isclose(
            self.sampled_model_global_proxy_to_corrected_margin_ratio,
            self.sampled_model_global_product_proxy / margin,
            rtol=5e-15,
            atol=0.0,
        ):
            raise ValueError("the B244 global proxy ratio drifted")
        if not np.isclose(
            self.sampled_model_weighted_proxy_to_corrected_margin_ratio,
            self.sampled_model_weighted_product_proxy / margin,
            rtol=5e-15,
            atol=0.0,
        ):
            raise ValueError("the B244 weighted proxy ratio drifted")
        if self.sampled_model_global_product_proxy <= margin:
            raise ValueError("the B244 sampled-model global proxy unexpectedly fell below margin")
        if self.sampled_model_weighted_product_proxy <= margin:
            raise ValueError("the B244 sampled-model weighted proxy unexpectedly fell below margin")
        return self


class NumericalEvidence(_B244Model):
    primal: ResidualEvidence
    dual: ResidualEvidence
    schur: SchurEvidence

    @model_validator(mode="after")
    def product_proxies_reconstruct(self: Self) -> Self:
        if (self.primal.residual, self.dual.residual) != ("primal", "dual"):
            raise ValueError("the B244 residual rows are missing or reordered")
        global_expected = (
            self.primal.sampled_residual_operator_norm
            * self.dual.sampled_residual_operator_norm
            / (b234.BETA * float(EXACT_HIGH_GAP))
        )
        weighted_expected = (
            self.primal.weighted_sampled_residual_operator_norm
            * self.dual.weighted_sampled_residual_operator_norm
            / b234.BETA
        )
        if not np.isclose(
            self.schur.sampled_model_global_product_proxy,
            global_expected,
            rtol=5e-15,
            atol=0.0,
        ):
            raise ValueError("the B244 global product proxy drifted")
        if not np.isclose(
            self.schur.sampled_model_weighted_product_proxy,
            weighted_expected,
            rtol=5e-15,
            atol=0.0,
        ):
            raise ValueError("the B244 weighted product proxy drifted")
        return self


class TruthBoundary(_B244Model):
    primal_dual_schur_identity_proved: Literal[True]
    diffusion_weighted_refinement_proved: Literal[True]
    binary64_preflight_replayed: Literal[True]
    full_exterior_residuals_included_on_signed_grid: Literal[True]
    square_only_residual_used_for_gate: Literal[False]
    analytic_profile_residuals_directed: Literal[False]
    numerical_singular_values_directed: Literal[False]
    sampled_model_proxy_used_as_analytic_bound: Literal[False]
    global_gate_closed: Literal[False]
    weighted_gate_closed: Literal[False]
    current_adjoint_kernel_decided: Literal[False]
    external_source_compatibility_decided: Literal[False]
    stationary_root_constructed: Literal[False]
    trajectory_controlled: Literal[False]
    navier_stokes_regularity_proved: Literal[False]
    clay_problem_solved: Literal[False]
    literature_novelty_claimed: Literal[False]


class B244Payload(_B244Model):
    dependencies: DependencyLedger
    theorem: PrimalDualTheorem
    configuration: PreflightConfiguration
    numerical: NumericalEvidence
    truth: TruthBoundary

    @model_validator(mode="after")
    def numerical_preflight_replays(self: Self) -> Self:
        if self.numerical != binary64_preflight():
            raise ValueError("the B244 binary64 preflight does not replay")
        return self


class B244PrimalDualSchurPreflightReport(_B244Model):
    schema_version: Literal["b244-primal-dual-schur-preflight-v3"]
    verdict: Literal["PRIMAL_DUAL_SCHUR_PREFLIGHT_FAILED"]
    payload: B244Payload
    payload_sha256: Sha256Digest

    @model_validator(mode="after")
    def digest_reconstructs(self: Self) -> Self:
        observed = hashlib.sha256(self.payload.model_dump_json().encode()).hexdigest()
        if observed != self.payload_sha256:
            raise ValueError("the B244 report digest does not reconstruct")
        return self


def _sha256(path: Path) -> Sha256Digest:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _operator_norm(values: ComplexMatrix) -> float:
    if values.shape[0] == 0:
        return 0.0
    return float(np.linalg.svd(values, compute_uv=False)[0])


def _weighted_operator_norm(values: ComplexMatrix, modes: IntegerMatrix) -> float:
    gaps = modes[:, 0].astype(np.float64) ** 2
    gaps += modes[:, 1].astype(np.float64) ** 2
    gaps -= b234.SPECTRAL_VALUE
    if np.any(gaps <= 0.0):
        raise ArithmeticError("the B244 weighted residual escaped the high space")
    return _operator_norm(values / np.sqrt(gaps)[:, None])


def _exterior_residual(
    configuration: b241.B241Configuration,
    profile: b234._ProfileSamples,
    modes: tuple[b235.PlanarMode, ...],
    graph: ComplexMatrix,
) -> tuple[ComplexMatrix, IntegerMatrix]:
    action = b235.apply_fft_resolved_adjoint(
        configuration,
        profile.coefficients,
        modes,
        graph,
        MAXIMUM_Y_FREQUENCY + configuration.horizontal_padding,
    )
    output_y = action.output_y_frequencies[:, None]
    output_z = action.vertical_frequencies[None, :]
    exterior = (np.abs(output_y) > MAXIMUM_Y_FREQUENCY) | (np.abs(output_z) > MAXIMUM_Z_FREQUENCY)
    exterior_values = action.coefficients[exterior, :]
    exterior_modes = np.column_stack(
        (
            np.broadcast_to(output_y, exterior.shape)[exterior],
            np.broadcast_to(output_z, exterior.shape)[exterior],
        )
    )
    return (
        np.asarray(exterior_values, dtype=np.complex128),
        np.asarray(exterior_modes, dtype=np.int64),
    )


def _residual_evidence(
    label: ResidualLabel,
    interior: ComplexMatrix,
    interior_modes: IntegerMatrix,
    exterior: ComplexMatrix,
    exterior_modes: IntegerMatrix,
) -> ResidualEvidence:
    horizontal = np.abs(exterior_modes[:, 0]) > MAXIMUM_Y_FREQUENCY
    vertical = ~horizontal
    horizontal_values = exterior[horizontal, :]
    vertical_values = exterior[vertical, :]
    sampled_values = np.vstack((interior, exterior))
    sampled_modes = np.vstack((interior_modes, exterior_modes))
    exterior_norm = _operator_norm(exterior)
    weighted_exterior_norm = _weighted_operator_norm(exterior, exterior_modes)
    return ResidualEvidence(
        residual=label,
        interior_frobenius=float(np.linalg.norm(interior, ord="fro")),
        sampled_residual_operator_norm=max(_operator_norm(sampled_values), exterior_norm),
        exterior_operator_norm=exterior_norm,
        horizontal_exterior_operator_norm=_operator_norm(horizontal_values),
        vertical_exterior_operator_norm=_operator_norm(vertical_values),
        weighted_horizontal_operator_norm=_weighted_operator_norm(
            horizontal_values,
            exterior_modes[horizontal, :],
        ),
        weighted_vertical_operator_norm=_weighted_operator_norm(
            vertical_values,
            exterior_modes[vertical, :],
        ),
        weighted_sampled_residual_operator_norm=max(
            _weighted_operator_norm(sampled_values, sampled_modes),
            weighted_exterior_norm,
        ),
    )


def _singular_values(values: np.ndarray[tuple[int], np.dtype[np.float64]]) -> SingularValues:
    if values.shape != (LOW_DIMENSION,):
        raise ArithmeticError("the B244 singular-value census drifted")
    return (
        float(values[0]),
        float(values[1]),
        float(values[2]),
        float(values[3]),
        float(values[4]),
        float(values[5]),
        float(values[6]),
        float(values[7]),
    )


@cache
def binary64_preflight() -> NumericalEvidence:
    profile_configuration = b234.deep_configuration()
    configuration = b241.canonical_configuration()
    profile = b234._profile_samples(profile_configuration, configuration.vertical_grid)
    cutoff = b234.CutoffSpec(
        maximum_y_frequency=MAXIMUM_Y_FREQUENCY,
        maximum_z_frequency=MAXIMUM_Z_FREQUENCY,
    )
    assembly = b234._assemble_adjoint_matrix(profile_configuration, profile, cutoff)
    modes = assembly.modes
    mode_index = {mode: index for index, mode in enumerate(modes)}
    low_indices = np.array([mode_index[mode] for mode in b233.LOW_MODES], dtype=np.int64)
    low_set = set(int(index) for index in low_indices)
    high_indices = np.array(
        [index for index in range(len(modes)) if index not in low_set],
        dtype=np.int64,
    )
    if (len(modes), len(high_indices)) != (FULL_DIMENSION, HIGH_DIMENSION):
        raise ArithmeticError("the B244 matrix dimension census drifted")
    low_low = assembly.matrix[np.ix_(low_indices, low_indices)]
    low_high = assembly.matrix[np.ix_(low_indices, high_indices)]
    high_low = assembly.matrix[np.ix_(high_indices, low_indices)]
    high_high = assembly.matrix[np.ix_(high_indices, high_indices)]
    negative_primal_response = np.asarray(
        np.linalg.solve(high_high, high_low),
        dtype=np.complex128,
    )
    dual_response = np.asarray(
        np.linalg.solve(high_high.conjugate().T, low_high.conjugate().T),
        dtype=np.complex128,
    )
    primal_residual_interior = np.asarray(
        -high_low + high_high @ negative_primal_response,
        dtype=np.complex128,
    )
    dual_residual_interior = np.asarray(
        low_high.conjugate().T - high_high.conjugate().T @ dual_response,
        dtype=np.complex128,
    )
    finite_schur = np.asarray(
        low_low - low_high @ negative_primal_response,
        dtype=np.complex128,
    )
    corrected_schur = np.asarray(
        finite_schur + dual_response.conjugate().T @ primal_residual_interior,
        dtype=np.complex128,
    )
    correction_norm = _operator_norm(corrected_schur - finite_schur)
    finite_singular = np.asarray(
        np.linalg.svd(finite_schur, compute_uv=False),
        dtype=np.float64,
    )
    corrected_singular = np.asarray(
        np.linalg.svd(corrected_schur, compute_uv=False),
        dtype=np.float64,
    )
    transport_skew_defect = assembly.transport_skew_adjoint_defect

    low_embedding = np.zeros((len(modes), LOW_DIMENSION), dtype=np.complex128)
    low_embedding[low_indices, np.arange(LOW_DIMENSION)] = 1.0
    primal_graph = low_embedding.copy()
    primal_graph[high_indices, :] = -negative_primal_response
    dual_graph = low_embedding.copy()
    dual_graph[high_indices, :] = -dual_response
    del assembly, high_high
    gc.collect()

    primal_l_exterior, exterior_modes = _exterior_residual(
        configuration,
        profile,
        modes,
        primal_graph,
    )
    dual_l_exterior, dual_modes = _exterior_residual(
        configuration,
        profile,
        modes,
        dual_graph,
    )
    if not np.array_equal(exterior_modes, dual_modes):
        raise ArithmeticError("the B244 primal and dual exterior modes drifted")
    primal_residual_exterior = np.asarray(-primal_l_exterior, dtype=np.complex128)
    dual_residual_exterior = np.asarray(-dual_l_exterior, dtype=np.complex128)
    interior_modes = np.asarray([modes[index] for index in high_indices], dtype=np.int64)
    primal_evidence = _residual_evidence(
        "primal",
        primal_residual_interior,
        interior_modes,
        primal_residual_exterior,
        exterior_modes,
    )
    dual_evidence = _residual_evidence(
        "dual",
        dual_residual_interior,
        interior_modes,
        dual_residual_exterior,
        exterior_modes,
    )
    global_proxy = (
        primal_evidence.sampled_residual_operator_norm
        * dual_evidence.sampled_residual_operator_norm
        / (configuration.beta * float(EXACT_HIGH_GAP))
    )
    weighted_proxy = (
        primal_evidence.weighted_sampled_residual_operator_norm
        * dual_evidence.weighted_sampled_residual_operator_norm
        / configuration.beta
    )
    margin = float(corrected_singular[-1])
    return NumericalEvidence(
        primal=primal_evidence,
        dual=dual_evidence,
        schur=SchurEvidence(
            transport_skew_adjoint_relative_defect=transport_skew_defect,
            finite_singular_values_descending=_singular_values(finite_singular),
            corrected_singular_values_descending=_singular_values(corrected_singular),
            correction_operator_norm=correction_norm,
            sampled_model_global_product_proxy=global_proxy,
            sampled_model_weighted_product_proxy=weighted_proxy,
            sampled_model_global_proxy_to_corrected_margin_ratio=global_proxy / margin,
            sampled_model_weighted_proxy_to_corrected_margin_ratio=weighted_proxy / margin,
            sampled_model_global_proxy_below_margin=False,
            sampled_model_weighted_proxy_below_margin=False,
        ),
    )


def build_b244_primal_dual_schur_preflight() -> B244PrimalDualSchurPreflightReport:
    payload = B244Payload(
        dependencies=DependencyLedger(
            b233_source_sha256=B233_SOURCE_SHA256,
            b234_source_sha256=B234_SOURCE_SHA256,
            b235_source_sha256=B235_SOURCE_SHA256,
            b241_source_sha256=B241_SOURCE_SHA256,
            b241_commit=B241_COMMIT,
            b241_report_sha256=B241_REPORT_SHA256,
            b241_payload_sha256=B241_PAYLOAD_SHA256,
        ),
        theorem=PrimalDualTheorem(
            inner_product="conjugate_linear_first_linear_second",
            block_operator="L=[[M,K_star],[-K,B]]",
            exact_schur="F=M+K_star*B_inverse*K",
            primal_residual="R=K-B*Y_hat",
            dual_residual="R_dagger=K-B_star*W_hat",
            corrected_schur="F_pd=M+K_star*Y_hat+W_hat_star*R",
            exact_remainder="F-F_pd=R_dagger_star*B_inverse*R",
            global_bound="norm(F-F_pd)<=2/(3*beta)*norm(R_dagger)*norm(R)",
            weighted_bound=("norm(F-F_pd)<=1/beta*norm(D_Q^-1/2*R_dagger)*norm(D_Q^-1/2*R)"),
            weighted_bound_source=(
                "real_inner(v,Bv)=beta*norm(D_Q^1/2*v)^2_and_weighted_Cauchy_Schwarz"
            ),
            beta=b227.ExactRational.from_fraction(EXACT_BETA),
            high_gap=b227.ExactRational.from_fraction(EXACT_HIGH_GAP),
            global_inverse_bound=b227.ExactRational.from_fraction(EXACT_GLOBAL_INVERSE_BOUND),
            exact_theorem_proved=True,
        ),
        configuration=PreflightConfiguration(
            maximum_y_frequency=MAXIMUM_Y_FREQUENCY,
            maximum_z_frequency=MAXIMUM_Z_FREQUENCY,
            vertical_grid=VERTICAL_GRID,
            horizontal_padding=HORIZONTAL_PADDING,
            full_dimension=FULL_DIMENSION,
            low_dimension=LOW_DIMENSION,
            high_dimension=HIGH_DIMENSION,
            source_profile="sealed_B234_binary64_profile_arrays",
            matrix_arithmetic="binary64_reconnaissance",
            primal_coordinate_solve="B_N*Z_N=Q_N*L*P=-K_N_and_Y_hat_N=-Z_N",
            dual_response_solve="B_N_star*W_hat_N=(P*L*Q_N)_star=K_N",
            exterior_action="horizontal_padding_three_and_full_signed_8192_vertical_grid",
            dual_exterior_identity=("Q_ext*L_star*(P-W_hat_N)=-Q_ext*L*(P-W_hat_N)"),
            numpy_accuracy_used_as_proof_premise=False,
        ),
        numerical=binary64_preflight(),
        truth=TruthBoundary(
            primal_dual_schur_identity_proved=True,
            diffusion_weighted_refinement_proved=True,
            binary64_preflight_replayed=True,
            full_exterior_residuals_included_on_signed_grid=True,
            square_only_residual_used_for_gate=False,
            analytic_profile_residuals_directed=False,
            numerical_singular_values_directed=False,
            sampled_model_proxy_used_as_analytic_bound=False,
            global_gate_closed=False,
            weighted_gate_closed=False,
            current_adjoint_kernel_decided=False,
            external_source_compatibility_decided=False,
            stationary_root_constructed=False,
            trajectory_controlled=False,
            navier_stokes_regularity_proved=False,
            clay_problem_solved=False,
            literature_novelty_claimed=False,
        ),
    )
    digest = hashlib.sha256(payload.model_dump_json().encode()).hexdigest()
    return B244PrimalDualSchurPreflightReport(
        schema_version="b244-primal-dual-schur-preflight-v3",
        verdict=VERDICT,
        payload=payload,
        payload_sha256=digest,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the B244 primal-dual Schur preflight.")
    parser.add_argument("output", type=Path)
    arguments = parser.parse_args()
    report = build_b244_primal_dual_schur_preflight()
    arguments.output.parent.mkdir(parents=True, exist_ok=True)
    arguments.output.write_text(report.model_dump_json(indent=2) + "\n", encoding="utf-8")
    LOGGER.info("wrote B244 preflight=%s digest=%s", arguments.output, report.payload_sha256)


if __name__ == "__main__":
    main()
