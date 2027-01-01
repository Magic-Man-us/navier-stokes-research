from __future__ import annotations

import argparse
import hashlib
import json
from fractions import Fraction
from pathlib import Path
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, Strict, model_validator

type DependencyRole = Literal[
    "b181_proof",
    "b182_python_source",
    "b182_proof",
    "b182_certificate",
    "b182_summary",
    "b51_test",
    "b51_proof",
    "b52_test",
    "b52_proof",
    "b46_execution_closure",
    "b183_execution_closure",
]
type EvidenceRole = Literal[
    "python_source",
    "proof",
    "research_record",
    "evidence_readme",
    "certificate",
    "test",
]
type Polynomial = tuple[Fraction, Fraction, Fraction]

PositiveInteger = Annotated[int, Strict(), Field(gt=0)]
NonnegativeInteger = Annotated[int, Strict(), Field(ge=0)]
Sha256Digest = Annotated[
    str,
    Strict(),
    Field(min_length=64, max_length=64, pattern=r"^[0-9a-f]{64}$"),
]
ArtifactPath = Annotated[str, Strict(), Field(min_length=1, max_length=512)]

SEALED_B182_COMMIT: Literal["f0613d4d7c54a6e8677b45900090f0b0a1a73c0b"] = (
    "f0613d4d7c54a6e8677b45900090f0b0a1a73c0b"
)
CONCENTRATION: Literal[10_000_000] = 10_000_000
LINEAR_INVERSE_HEAT_RADIUS = Fraction(1, 4)
EUCLIDEAN_ENSTROPHY_RATIO = Fraction(87_129, 65_536)
EUCLIDEAN_DISSIPATION_RATIO = Fraction(1_316_919, 32_768)
RELATIVE_LOWER = Fraction(99, 100)
RELATIVE_UPPER = Fraction(101, 100)
THETA_UPPER = Fraction(
    736_787_189_516_525_344_656_695_172_797_353_164_800_000_000,
    3_615_173_706_106_759_134_270_210_474_796_053_923_331_123_562_673_933_301_279,
)
THETA_LOWER = Fraction(
    25_915_961_158_249_446_807_144_905_257_779_200_000_000,
    207_088_008_786_604_997_516_372_395_991_059_468_163_951_683_358_689_413,
)

EXPECTED_DEPENDENCIES: tuple[tuple[DependencyRole, str, str], ...] = (
    (
        "b181_proof",
        "proofs/b181-kinetic-contact-exclusion.md",
        "23af65f1d04d0172f2f2dfa0adde82ab53f85cd6b632c6927224ed6cd490d8e7",
    ),
    (
        "b182_python_source",
        "src/ns_persistence/certification/periodized_gaussian_ray_optimum.py",
        "1d11868e8ca76d82225fb10ac8331810675ad62ea610c6f96370651217f30b43",
    ),
    (
        "b182_proof",
        "proofs/b182-one-peak-periodized-gaussian-ray-optimum.md",
        "fb99042e6b1514ecf196fdefddd5f45ffcf7e0738642027a35b981ec5c82f01b",
    ),
    (
        "b182_certificate",
        (
            "research/runs/b182-one-peak-periodized-gaussian-ray-optimum/"
            "b182-one-peak-periodized-gaussian-ray-optimum.json"
        ),
        "566e7cbeb66930dc44f5ef07289470e8416c4f79ffd1071102b2378fb39aedef",
    ),
    (
        "b182_summary",
        "research/runs/b182-one-peak-periodized-gaussian-ray-optimum/b182-summary.json",
        "6ab3c0725dec0093e27155e8bb03eea8f392a5667e351f80d586b557948cdcdf",
    ),
    (
        "b51_test",
        "tests/test_b46_sixth_order_h2_tail_residence.py",
        "03dcd90cf766d7b57cad4aa19e0a7fab0779cd0d929c2633f637c4f967822633",
    ),
    (
        "b51_proof",
        "proofs/b46-sixth-order-h2-tail-residence.md",
        "9056d140099af5e3dae0c1e4ac735e1cba211b56cae370b23d273087ebc4ea48",
    ),
    (
        "b52_test",
        "tests/test_b46_hgamma_sign_reversal_bracket.py",
        "5be939ef31d614abf0ee584761b21126be87acb06b5e4e2df7be1b42f705fe36",
    ),
    (
        "b52_proof",
        "proofs/b46-hgamma-sign-reversal-bracket.md",
        "c9637680d65966c5cdfe67abe35b4f6e97dd48d37512800de8b421a0716ab9fd",
    ),
    (
        "b46_execution_closure",
        "src/ns_persistence/__init__.py",
        "3172ab29115e925501591239b3b9f0b3a3761fd9f94b9d7cfb7aee5078878cb4",
    ),
    (
        "b46_execution_closure",
        "src/ns_persistence/diagnostics.py",
        "02212cdc8e1c22cd93f4271aa105dff52dc4dc6cb54c0737e2913fb7bffc9e71",
    ),
    (
        "b46_execution_closure",
        "src/ns_persistence/lattice.py",
        "facbbaf6fe23d829ce80f0c2ba046640850fc634cb5cbf5e4ecc33f1f52a5b45",
    ),
    (
        "b46_execution_closure",
        "src/ns_persistence/mode_networks.py",
        "167aded3339fcee77788847dde2cdc7af1ea0fe37a4a42ece5b28a6a17122854",
    ),
    (
        "b46_execution_closure",
        "src/ns_persistence/models.py",
        "8e6b754384d82a19afb3028b8e3e5e6801a21019ce9d1bd6f4e7755cca302462",
    ),
    (
        "b46_execution_closure",
        "src/ns_persistence/optimizers.py",
        "12550c00b2fc2b8252915650bc9d02187e12fca10923e50ab2b6c4dda5d3eeff",
    ),
    (
        "b46_execution_closure",
        "src/ns_persistence/spectral.py",
        "37201c33c531ca2962cc0559636c6a8c10f759a40ddbc94ba4dee75534929708",
    ),
    (
        "b46_execution_closure",
        "src/ns_persistence/triads.py",
        "e5adf901ec348bc09d5f3e117f782afc3170aaa1366d6baa22cb5e43de803911",
    ),
    (
        "b46_execution_closure",
        "src/ns_persistence/types.py",
        "6e834b200ebe584fe85f81b12c5d98ba1e7cee2c6b076e35347a47eceb65f416",
    ),
    (
        "b46_execution_closure",
        "tests/test_b46_paired_wiener_five_residence.py",
        "133fbf8b7aea46747025deca5dbc0132753fe19dd3928b8e86c1813ca92ee0de",
    ),
    (
        "b46_execution_closure",
        "tests/test_b46_scalar_scale_residence_optimization.py",
        "7ce296294988e14d8716609bc9d2c64d6c36103215ccdc1c226a414c1d948a23",
    ),
    (
        "b46_execution_closure",
        "tests/test_b46_time_weighted_wiener_four_residence.py",
        "5f46bcf27380e56dd70b0c860550e445aeef4a2fd3757fe3ff437111251d1652",
    ),
    (
        "b46_execution_closure",
        "tests/test_b46_wiener_residence_majorant.py",
        "b7fabdd1f6603023bb8ded33283bb947d31e0796ad2265789d8bf68f1bde7622",
    ),
    (
        "b46_execution_closure",
        "tests/test_balanced_multiseed_second_jet_obstruction.py",
        "da88dd6141299b94606a6ba77fdf4868b2b2ad46a5e58114b77022a2bbf5cc5d",
    ),
    (
        "b46_execution_closure",
        "tests/test_dilated_phase_balanced_depth_three_launch.py",
        "f53441007a8da9d70661044e1552e9b4bd9d7981e0c60f7664440143d89d3e29",
    ),
    (
        "b46_execution_closure",
        "tests/test_finite_support_clean_edge_obstruction.py",
        "a95aacb3357e51a0d394601410bee3224891af18b7b71b346b98878e24530346",
    ),
    (
        "b46_execution_closure",
        "tests/test_h1_compact_h2_bounded_p1_neighborhood.py",
        "e4a302a7813f95d6dcf31d38fef89822050e9b1b5b8db3981c2953f3e5f8758f",
    ),
    (
        "b46_execution_closure",
        "tests/test_moving_normal_residual_sign_obstruction.py",
        "c446f4c81e1606368e12cbc6986fe23148d1938e7373693e786d69c7361b671a",
    ),
    (
        "b46_execution_closure",
        "tests/test_temporal_bernstein_initial_jet_obstruction.py",
        "c95c6563e4e1b502c6ed9018b63786243057367215768cd0285edb55ed66c49a",
    ),
    (
        "b183_execution_closure",
        "src/ns_persistence/certification/__init__.py",
        "3c6dbc8a8e403b7bc9c77677d137c8ef51b02f4e6107d13cfdb285285a299213",
    ),
    (
        "b183_execution_closure",
        "src/ns_persistence/certification/genuinely_3d.py",
        "dde05de014b9dcd8c1a2306f3c9d278689c5d6786e4b48d39b83762b48fed422",
    ),
    (
        "b183_execution_closure",
        "src/ns_persistence/certification/intervals.py",
        "c51fe17ec80564ea2f27d89b24d138de433b0da2a0573dcc9a566bd09981b480",
    ),
    (
        "b183_execution_closure",
        "src/ns_persistence/certification/local_persistence.py",
        "0df82f9b7b814dd2484e6fdfa67523d5b173d138f3a25b388eb9e1c0b144f76e",
    ),
    (
        "b183_execution_closure",
        "src/ns_persistence/sparse_diagnostics.py",
        "eff3bc65d228a9ab7bebbc10144c09880280d4a83c73fdf09ac6c3047378e483",
    ),
)

EXPECTED_EVIDENCE_ARTIFACTS: tuple[tuple[EvidenceRole, str], ...] = (
    ("python_source", "src/ns_persistence/certification/b182_semigroup_range_frontier.py"),
    ("proof", "proofs/b183-b182-semigroup-range-frontier.md"),
    ("research_record", "research/b183-b182-semigroup-range-frontier.md"),
    ("evidence_readme", "research/runs/b183-b182-semigroup-range-frontier/README.md"),
    (
        "certificate",
        (
            "research/runs/b183-b182-semigroup-range-frontier/"
            "b183-b182-semigroup-range-frontier.json"
        ),
    ),
    ("test", "tests/test_b183_b182_semigroup_range_frontier.py"),
)


class ExactRational(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    numerator: int
    denominator: PositiveInteger

    @model_validator(mode="after")
    def reduced(self) -> Self:
        value = Fraction(self.numerator, self.denominator)
        if value.numerator != self.numerator or value.denominator != self.denominator:
            raise ValueError("exact rational must be reduced with positive denominator")
        return self

    @classmethod
    def from_fraction(cls, value: Fraction) -> ExactRational:
        return cls(numerator=value.numerator, denominator=value.denominator)

    def as_fraction(self) -> Fraction:
        return Fraction(self.numerator, self.denominator)


class DependencyArtifact(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    role: DependencyRole
    path: ArtifactPath
    sha256: Sha256Digest


class SourceLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    sealed_b182_commit: Literal["f0613d4d7c54a6e8677b45900090f0b0a1a73c0b"]
    dependencies: tuple[DependencyArtifact, ...]

    @model_validator(mode="after")
    def exact_dependencies(self) -> Self:
        expected = tuple(
            DependencyArtifact(role=role, path=path, sha256=digest)
            for role, path, digest in EXPECTED_DEPENDENCIES
        )
        if self.dependencies != expected:
            raise ValueError("B183 dependencies or execution closure drifted")
        return self


class ScaleFreeTargetLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    concentration: Literal[10_000_000]
    terminal_state: Literal["u_star(x)=nu*lambda*U_lambda(lambda*(x-x0))"]
    normalized_profile: Literal["U_lambda(y)=alpha_lambda*sum_m W(y+2*pi*lambda*m)"]
    normalized_amplitude: Literal["alpha_lambda=4*D(V_lambda)/(3*lambda^(1/2)*S(V_lambda))"]
    backward_clock: Literal["sigma=nu*lambda^2*(t_star-t)"]
    backward_equation: Literal["v_sigma+Delta_v=Q(v,v)"]
    backward_mild_equation: Literal[
        "v(sigma)=exp(-sigma*Delta)U+integral_0^sigma exp(-(sigma-r)*Delta)Q(v,v)dr"
    ]
    retained_concentration_dependence: Literal[
        "U_lambda_and_the_2*pi*lambda_torus_retain_lambda_dependence"
    ]
    increasing_lambda_cannot_improve_reachability_certified: Literal[False]


class LinearInverseHeatLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    fourier_periodization: Literal[
        "hat_V_lambda(k)=V_T^(-1)*lambda^(-5/2)*exp(-i*k*x0)*hat_W(k/lambda)"
    ]
    gaussian_form: Literal["hat_W(xi)=P(xi)*exp(-abs(xi)^2/4)"]
    axis_component: Literal["hat_W_3(xi,0,0)=pi^(3/2)*xi^2*(xi^2-6)*exp(-xi^2/4)/16"]
    radius: ExactRational
    physical_window: Literal["0<T<1/(4*nu*lambda^2)"]
    physical_window_at_lambda: Literal["0<T<2.5e-15/nu"]
    membership: Literal["exp(-sigma*Delta_y)U_lambda_is_L2_if_and_only_if_0<=sigma<1/4"]
    square_obstruction_two_adic_valuation: Literal[15]
    fixed_gaussian_weight_ratio: Literal[
        "exp(a*abs(p+q)^2)/(exp(a*abs(p)^2)*exp(a*abs(q)^2))=exp(2*a*p_dot_q)"
    ]
    fixed_gaussian_weight_not_convolution_algebra: Literal[True]
    nonlinear_backward_solution_certified: Literal[False]
    forward_range_obstruction_certified: Literal[False]

    @model_validator(mode="after")
    def exact_radius_and_axis_obstruction(self) -> Self:
        if self.radius.as_fraction() != LINEAR_INVERSE_HEAT_RADIUS:
            raise ValueError("linear inverse-heat radius must remain exactly one quarter")
        valuation = _two_adic_valuation(6 * CONCENTRATION**2)
        if valuation != self.square_obstruction_two_adic_valuation or valuation % 2 != 1:
            raise ValueError("axis nonvanishing must use the exact nonsquare obstruction")
        return self


class EnstrophyDropLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    theta_lower: ExactRational
    theta_upper: ExactRational
    theta_upper_comparison: Literal["Theta_upper<33*(4/11)^32<33*exp(-32)=g(32)"]
    root_equation: Literal["g(z_star)=(1+z_star)*exp(-z_star)=Theta"]
    root_interval: Literal["32<z_star<100"]
    reference_ratio: Literal["exp(-100)<E_ref/E_star=exp(-z_star)<exp(-32)<2^(-32)"]
    required_relative_drop: Literal["1-E_ref/E_star>1-2^(-32)"]
    dissipation_ratio_lower: ExactRational
    dissipation_ratio_upper: ExactRational
    backward_log_enstrophy_slope_upper: ExactRational
    backward_log_enstrophy_slope_lower: ExactRational
    endpoint_slope_identity: Literal["d_sigma_log_E_at_zero=-D(V_lambda)/(3*lambda^2*E(V_lambda))"]
    frozen_slope_time_lower: ExactRational
    frozen_slope_time_upper: ExactRational
    frozen_slope_comparison_is_diagnostic_only: Literal[True]

    @model_validator(mode="after")
    def exact_gap(self) -> Self:
        ratio_lower = (
            RELATIVE_LOWER
            * EUCLIDEAN_DISSIPATION_RATIO
            / (RELATIVE_UPPER * EUCLIDEAN_ENSTROPHY_RATIO)
        )
        ratio_upper = (
            RELATIVE_UPPER
            * EUCLIDEAN_DISSIPATION_RATIO
            / (RELATIVE_LOWER * EUCLIDEAN_ENSTROPHY_RATIO)
        )
        slope_lower = ratio_lower / 3
        slope_upper = ratio_upper / 3
        frozen_time_lower = Fraction(32, 1) / slope_upper
        frozen_time_upper = Fraction(32, 1) / slope_lower
        if self.theta_lower.as_fraction() != THETA_LOWER:
            raise ValueError("B182 theta lower bound drifted")
        if self.theta_upper.as_fraction() != THETA_UPPER:
            raise ValueError("B182 theta upper bound drifted")
        if not THETA_UPPER < 33 * Fraction(4, 11) ** 32:
            raise ValueError("the exact z_star lower bound comparison failed")
        if self.dissipation_ratio_lower.as_fraction() != ratio_lower:
            raise ValueError("dissipation-to-enstrophy lower bound drifted")
        if self.dissipation_ratio_upper.as_fraction() != ratio_upper:
            raise ValueError("dissipation-to-enstrophy upper bound drifted")
        if self.backward_log_enstrophy_slope_upper.as_fraction() != -slope_lower:
            raise ValueError("backward endpoint slope upper bound drifted")
        if self.backward_log_enstrophy_slope_lower.as_fraction() != -slope_upper:
            raise ValueError("backward endpoint slope lower bound drifted")
        if self.frozen_slope_time_lower.as_fraction() != frozen_time_lower:
            raise ValueError("diagnostic frozen-slope lower time drifted")
        if self.frozen_slope_time_upper.as_fraction() != frozen_time_upper:
            raise ValueError("diagnostic frozen-slope upper time drifted")
        if not frozen_time_lower > 3 > LINEAR_INVERSE_HEAT_RADIUS:
            raise ValueError("the diagnostic time comparison lost its strict margin")
        return self


class HeatRayContactLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    exact_full_pde_family: Literal[
        "u(t)=a*exp(-nu*Lambda*t)*v_for_Lambda_v=lambda*v_and_P(v_dot_grad_v)=0"
    ]
    normalized_time: Literal["s=2*nu*lambda*t"]
    normalized_gap: Literal["F/C0=s-1-kappa*exp(s)"]
    kappa: Literal["kappa=exp(-3/2)/2"]
    launch_enstrophy: Literal["E0^2=4*nu^4*lambda*exp(3/2)/gamma"]
    contact_time: Literal["t_star=3/(4*nu*lambda)"]
    contact_state: Literal["z=-3/2_and_r=exp(-3/2)_and_theta*r=-1/2_and_F=0"]
    crossing_derivative: Literal["d_t(F/C0)_at_contact=nu*lambda>0"]
    first_upward_crossing: Literal[True]
    negative_production_sector_only: Literal[True]
    dangerous_nonnegative_gap_sector_addressed: Literal[False]


class TwoDThreeCAmplitudeGateLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    family: Literal["u_alpha=(v,alpha*b)_with_a=alpha^2"]
    affine_invariants: Literal["H=Hv+a*Hb_and_E=Ev+a*Eb_and_R=Rv+a*Rb_and_E0=Ev0+a*Eb0"]
    necessary_gate: Literal["Xi_H=nu^3*R/(gamma*E^2*H)>=1"]
    derivative_numerator: Literal["Rb*E*H-2*Eb*R*H-Hb*R*E"]
    derivative_polynomial_coefficients: tuple[str, str, str]
    polynomial_degree: Literal[2]
    exact_candidates: Literal[
        "a=0_positive_roots_of_derivative_polynomial_and_a_to_infinity_with_R>0"
    ]
    b46_all_amplitudes_decided_on_b52_slab: Literal[True]
    general_two_d_three_c_contact_decided: Literal[False]

    @model_validator(mode="after")
    def exact_quadratic(self) -> Self:
        expected = (
            "Rb*Ev*Hv-2*Eb*Rv*Hv-Hb*Rv*Ev",
            ("Rb*(Ev*Hb+Eb*Hv)-2*Eb*(Rv*Hb+Rb*Hv)-Hb*(Rv*Eb+Rb*Ev)"),
            "-2*Rb*Eb*Hb",
        )
        if self.derivative_polynomial_coefficients != expected:
            raise ValueError("2D3C all-amplitude derivative polynomial drifted")
        sample = AmplitudeInvariants(
            Ev=Fraction(2),
            Eb=Fraction(3),
            Hv=Fraction(5),
            Hb=Fraction(7),
            Rv=Fraction(11),
            Rb=Fraction(13),
        )
        coefficients = amplitude_gate_polynomial(sample)
        if polynomial_value(coefficients, Fraction(17, 19)) != amplitude_gate_numerator(
            sample, Fraction(17, 19)
        ):
            raise ValueError("2D3C quadratic failed exact independent evaluation")
        return self


class B46AmplitudeOrbitNoGoLedger(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    certified_slab: ExactRational
    scalar_unit_palinstrophy_lower: ExactRational
    scalar_unit_stretching_upper: ExactRational
    scalar_unit_production_upper: ExactRational
    scalar_unit_production: Literal["Rb=Tb-Pb<-539999999999999000000<0"]
    planar_base_production: Literal["Rv=-Pv<0"]
    all_amplitude_production: Literal["R(a,s)=Rv(s)+a*Rb(s)<0_for_every_finite_a>=0"]
    gate_result: Literal["Xi_H(a,s)<0<1_for_every_finite_a>=0"]
    boundary_supremum: Literal["sup_a>=0_Xi_H(a,s)=0_approached_only_as_a_to_infinity"]
    scalar_kinetic_upper: ExactRational
    scalar_enstrophy_upper: ExactRational
    stationary_coarse_upper: ExactRational
    stationary_constant_comparison: Literal["40*L^2*Eb+200*L^4*Hb<187743975073488600000<q=Pb-Tb"]
    stationary_quadratic_geometry: Literal[
        "one_negative_root_and_one_positive_root_with_positive_root_a_strict_minimum"
    ]
    dangerous_contact_excluded_on_slab: Literal[True]
    outside_slab_decided: Literal[False]

    @model_validator(mode="after")
    def exact_coarse_no_go(self) -> Self:
        if self.certified_slab.as_fraction() != Fraction(19, 20_000_000_000):
            raise ValueError("B52 common horizon drifted")
        palinstrophy = self.scalar_unit_palinstrophy_lower.as_fraction()
        stretching = self.scalar_unit_stretching_upper.as_fraction()
        if palinstrophy != 540_000_000_000_000_000_000:
            raise ValueError("B46 scalar palinstrophy coarse lower bound drifted")
        if stretching != 1_000_000 or not stretching - palinstrophy < 0:
            raise ValueError("B46 scalar production coarse upper bound failed")
        if self.scalar_unit_production_upper.as_fraction() != stretching - palinstrophy:
            raise ValueError("B46 scalar production bound detached from P and T")
        kinetic = self.scalar_kinetic_upper.as_fraction()
        enstrophy = self.scalar_enstrophy_upper.as_fraction()
        if kinetic != 3_000 or enstrophy != 900_000_000_000:
            raise ValueError("B46 scalar H/E coarse upper bounds drifted")
        stationary_upper = 40 * 2197**2 * enstrophy + 200 * 2197**4 * kinetic
        if self.stationary_coarse_upper.as_fraction() != stationary_upper:
            raise ValueError("B46 stationary coarse upper bound drifted")
        if not stationary_upper == 187_743_975_073_488_600_000 < palinstrophy - stretching:
            raise ValueError("B46 stationary-root geometry comparison failed")
        return self


class TruthBoundary(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    exact_coefficient_normalized_backward_reduction_certified: Literal[True]
    exact_linear_inverse_heat_radius_certified: Literal[True]
    exact_required_enstrophy_drop_certified: Literal[True]
    exact_negative_sector_actual_contact_certified: Literal[True]
    exact_two_d_three_c_amplitude_screen_certified: Literal[True]
    exact_b46_all_amplitude_slab_no_go_certified: Literal[True]
    nonlinear_backward_solution_certified: Literal[False]
    b182_forward_preimage_certified: Literal[False]
    b182_forward_preimage_excluded: Literal[False]
    dangerous_first_contact_certified: Literal[False]
    dangerous_first_contact_excluded: Literal[False]
    global_continuation_certified: Literal[False]
    blowup_certified: Literal[False]
    nse_regularity_certified: Literal[False]
    clay_problem_solved: Literal[False]
    verdict: Literal[
        "EXACT_B182_LINEAR_BACKWARD_RADIUS_AND_POSITIVE_SECTOR_REACHABILITY_FRONTIER_ONLY"
    ]


class MathematicalPayload(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    source: SourceLedger
    scale_free_target: ScaleFreeTargetLedger
    linear_inverse_heat: LinearInverseHeatLedger
    enstrophy_drop: EnstrophyDropLedger
    heat_ray_contact: HeatRayContactLedger
    two_d_three_c_amplitude_gate: TwoDThreeCAmplitudeGateLedger
    b46_amplitude_orbit_no_go: B46AmplitudeOrbitNoGoLedger
    truth: TruthBoundary


class B183SemigroupRangeFrontierCertificate(MathematicalPayload):
    schema_version: Literal["b183-b182-semigroup-range-frontier-v1"]
    mathematical_sha256: Sha256Digest

    @model_validator(mode="after")
    def exact_digest(self) -> Self:
        payload = MathematicalPayload.model_validate(
            self.model_dump(exclude={"schema_version", "mathematical_sha256"})
        )
        if self.mathematical_sha256 != mathematical_digest(payload):
            raise ValueError("B183 mathematical payload digest mismatch")
        return self


class EvidenceArtifact(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    role: EvidenceRole
    path: ArtifactPath
    sha256: Sha256Digest


class B183EvidenceSummary(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    schema_version: Literal["b183-b182-semigroup-range-frontier-summary-v1"]
    scope: Literal["b182_semigroup_range_frontier_only"]
    artifacts: tuple[
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
        EvidenceArtifact,
    ]
    mathematical_sha256: Sha256Digest
    linear_radius: Literal["sigma<1/4_if_and_only_if_for_linear_inverse_heat_L2_range"]
    reachability_gap: Literal["E_ref/E_star<2^(-32)_but_no_nonlinear_range_theorem"]
    next_gate: Literal["exact_2D3C_all_amplitude_Xi_H_screen_then_genuinely_3D_action_search"]
    truth_boundary: TruthBoundary

    @model_validator(mode="after")
    def canonical_artifacts(self) -> Self:
        observed = tuple((artifact.role, artifact.path) for artifact in self.artifacts)
        if observed != EXPECTED_EVIDENCE_ARTIFACTS:
            raise ValueError("B183 summary artifact roles or paths drifted")
        return self


class B183DependencyPaths(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    root: Path


class AmplitudeInvariants(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    Ev: Fraction
    Eb: Fraction
    Hv: Fraction
    Hb: Fraction
    Rv: Fraction
    Rb: Fraction


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _two_adic_valuation(value: PositiveInteger) -> NonnegativeInteger:
    valuation = 0
    current = value
    while current % 2 == 0:
        current //= 2
        valuation += 1
    return valuation


def polynomial_value(coefficients: Polynomial, value: Fraction) -> Fraction:
    return coefficients[0] + coefficients[1] * value + coefficients[2] * value**2


def amplitude_gate_polynomial(values: AmplitudeInvariants) -> Polynomial:
    constant = (
        values.Rb * values.Ev * values.Hv
        - 2 * values.Eb * values.Rv * values.Hv
        - values.Hb * values.Rv * values.Ev
    )
    linear = (
        values.Rb * (values.Ev * values.Hb + values.Eb * values.Hv)
        - 2 * values.Eb * (values.Rv * values.Hb + values.Rb * values.Hv)
        - values.Hb * (values.Rv * values.Eb + values.Rb * values.Ev)
    )
    quadratic = -2 * values.Rb * values.Eb * values.Hb
    return constant, linear, quadratic


def amplitude_gate_numerator(values: AmplitudeInvariants, amplitude_squared: Fraction) -> Fraction:
    enstrophy = values.Ev + amplitude_squared * values.Eb
    kinetic = values.Hv + amplitude_squared * values.Hb
    production = values.Rv + amplitude_squared * values.Rb
    return (
        values.Rb * enstrophy * kinetic
        - 2 * values.Eb * production * kinetic
        - values.Hb * production * enstrophy
    )


def _source_ledger(root: Path) -> SourceLedger:
    dependencies = tuple(
        DependencyArtifact(role=role, path=path, sha256=sha256(root / path))
        for role, path, _ in EXPECTED_DEPENDENCIES
    )
    return SourceLedger(sealed_b182_commit=SEALED_B182_COMMIT, dependencies=dependencies)


def _scale_free_target() -> ScaleFreeTargetLedger:
    return ScaleFreeTargetLedger(
        concentration=CONCENTRATION,
        terminal_state="u_star(x)=nu*lambda*U_lambda(lambda*(x-x0))",
        normalized_profile="U_lambda(y)=alpha_lambda*sum_m W(y+2*pi*lambda*m)",
        normalized_amplitude=("alpha_lambda=4*D(V_lambda)/(3*lambda^(1/2)*S(V_lambda))"),
        backward_clock="sigma=nu*lambda^2*(t_star-t)",
        backward_equation="v_sigma+Delta_v=Q(v,v)",
        backward_mild_equation=(
            "v(sigma)=exp(-sigma*Delta)U+integral_0^sigma exp(-(sigma-r)*Delta)Q(v,v)dr"
        ),
        retained_concentration_dependence=(
            "U_lambda_and_the_2*pi*lambda_torus_retain_lambda_dependence"
        ),
        increasing_lambda_cannot_improve_reachability_certified=False,
    )


def _linear_inverse_heat() -> LinearInverseHeatLedger:
    return LinearInverseHeatLedger(
        fourier_periodization=(
            "hat_V_lambda(k)=V_T^(-1)*lambda^(-5/2)*exp(-i*k*x0)*hat_W(k/lambda)"
        ),
        gaussian_form="hat_W(xi)=P(xi)*exp(-abs(xi)^2/4)",
        axis_component=("hat_W_3(xi,0,0)=pi^(3/2)*xi^2*(xi^2-6)*exp(-xi^2/4)/16"),
        radius=ExactRational.from_fraction(LINEAR_INVERSE_HEAT_RADIUS),
        physical_window="0<T<1/(4*nu*lambda^2)",
        physical_window_at_lambda="0<T<2.5e-15/nu",
        membership=("exp(-sigma*Delta_y)U_lambda_is_L2_if_and_only_if_0<=sigma<1/4"),
        square_obstruction_two_adic_valuation=15,
        fixed_gaussian_weight_ratio=(
            "exp(a*abs(p+q)^2)/(exp(a*abs(p)^2)*exp(a*abs(q)^2))=exp(2*a*p_dot_q)"
        ),
        fixed_gaussian_weight_not_convolution_algebra=True,
        nonlinear_backward_solution_certified=False,
        forward_range_obstruction_certified=False,
    )


def _enstrophy_drop() -> EnstrophyDropLedger:
    ratio_lower = (
        RELATIVE_LOWER * EUCLIDEAN_DISSIPATION_RATIO / (RELATIVE_UPPER * EUCLIDEAN_ENSTROPHY_RATIO)
    )
    ratio_upper = (
        RELATIVE_UPPER * EUCLIDEAN_DISSIPATION_RATIO / (RELATIVE_LOWER * EUCLIDEAN_ENSTROPHY_RATIO)
    )
    slope_lower = ratio_lower / 3
    slope_upper = ratio_upper / 3
    return EnstrophyDropLedger(
        theta_lower=ExactRational.from_fraction(THETA_LOWER),
        theta_upper=ExactRational.from_fraction(THETA_UPPER),
        theta_upper_comparison="Theta_upper<33*(4/11)^32<33*exp(-32)=g(32)",
        root_equation="g(z_star)=(1+z_star)*exp(-z_star)=Theta",
        root_interval="32<z_star<100",
        reference_ratio=("exp(-100)<E_ref/E_star=exp(-z_star)<exp(-32)<2^(-32)"),
        required_relative_drop="1-E_ref/E_star>1-2^(-32)",
        dissipation_ratio_lower=ExactRational.from_fraction(ratio_lower),
        dissipation_ratio_upper=ExactRational.from_fraction(ratio_upper),
        backward_log_enstrophy_slope_upper=ExactRational.from_fraction(-slope_lower),
        backward_log_enstrophy_slope_lower=ExactRational.from_fraction(-slope_upper),
        endpoint_slope_identity=("d_sigma_log_E_at_zero=-D(V_lambda)/(3*lambda^2*E(V_lambda))"),
        frozen_slope_time_lower=ExactRational.from_fraction(Fraction(32, 1) / slope_upper),
        frozen_slope_time_upper=ExactRational.from_fraction(Fraction(32, 1) / slope_lower),
        frozen_slope_comparison_is_diagnostic_only=True,
    )


def _heat_ray_contact() -> HeatRayContactLedger:
    return HeatRayContactLedger(
        exact_full_pde_family=(
            "u(t)=a*exp(-nu*Lambda*t)*v_for_Lambda_v=lambda*v_and_P(v_dot_grad_v)=0"
        ),
        normalized_time="s=2*nu*lambda*t",
        normalized_gap="F/C0=s-1-kappa*exp(s)",
        kappa="kappa=exp(-3/2)/2",
        launch_enstrophy="E0^2=4*nu^4*lambda*exp(3/2)/gamma",
        contact_time="t_star=3/(4*nu*lambda)",
        contact_state="z=-3/2_and_r=exp(-3/2)_and_theta*r=-1/2_and_F=0",
        crossing_derivative="d_t(F/C0)_at_contact=nu*lambda>0",
        first_upward_crossing=True,
        negative_production_sector_only=True,
        dangerous_nonnegative_gap_sector_addressed=False,
    )


def _two_d_three_c_gate() -> TwoDThreeCAmplitudeGateLedger:
    return TwoDThreeCAmplitudeGateLedger(
        family="u_alpha=(v,alpha*b)_with_a=alpha^2",
        affine_invariants=("H=Hv+a*Hb_and_E=Ev+a*Eb_and_R=Rv+a*Rb_and_E0=Ev0+a*Eb0"),
        necessary_gate="Xi_H=nu^3*R/(gamma*E^2*H)>=1",
        derivative_numerator="Rb*E*H-2*Eb*R*H-Hb*R*E",
        derivative_polynomial_coefficients=(
            "Rb*Ev*Hv-2*Eb*Rv*Hv-Hb*Rv*Ev",
            ("Rb*(Ev*Hb+Eb*Hv)-2*Eb*(Rv*Hb+Rb*Hv)-Hb*(Rv*Eb+Rb*Ev)"),
            "-2*Rb*Eb*Hb",
        ),
        polynomial_degree=2,
        exact_candidates=("a=0_positive_roots_of_derivative_polynomial_and_a_to_infinity_with_R>0"),
        b46_all_amplitudes_decided_on_b52_slab=True,
        general_two_d_three_c_contact_decided=False,
    )


def _b46_amplitude_orbit_no_go() -> B46AmplitudeOrbitNoGoLedger:
    return B46AmplitudeOrbitNoGoLedger(
        certified_slab=ExactRational.from_fraction(Fraction(19, 20_000_000_000)),
        scalar_unit_palinstrophy_lower=ExactRational.from_fraction(
            Fraction(540_000_000_000_000_000_000)
        ),
        scalar_unit_stretching_upper=ExactRational.from_fraction(Fraction(1_000_000)),
        scalar_unit_production_upper=ExactRational.from_fraction(
            Fraction(-539_999_999_999_999_000_000)
        ),
        scalar_unit_production="Rb=Tb-Pb<-539999999999999000000<0",
        planar_base_production="Rv=-Pv<0",
        all_amplitude_production="R(a,s)=Rv(s)+a*Rb(s)<0_for_every_finite_a>=0",
        gate_result="Xi_H(a,s)<0<1_for_every_finite_a>=0",
        boundary_supremum="sup_a>=0_Xi_H(a,s)=0_approached_only_as_a_to_infinity",
        scalar_kinetic_upper=ExactRational.from_fraction(Fraction(3_000)),
        scalar_enstrophy_upper=ExactRational.from_fraction(Fraction(900_000_000_000)),
        stationary_coarse_upper=ExactRational.from_fraction(Fraction(187_743_975_073_488_600_000)),
        stationary_constant_comparison=("40*L^2*Eb+200*L^4*Hb<187743975073488600000<q=Pb-Tb"),
        stationary_quadratic_geometry=(
            "one_negative_root_and_one_positive_root_with_positive_root_a_strict_minimum"
        ),
        dangerous_contact_excluded_on_slab=True,
        outside_slab_decided=False,
    )


def _truth_boundary() -> TruthBoundary:
    return TruthBoundary(
        exact_coefficient_normalized_backward_reduction_certified=True,
        exact_linear_inverse_heat_radius_certified=True,
        exact_required_enstrophy_drop_certified=True,
        exact_negative_sector_actual_contact_certified=True,
        exact_two_d_three_c_amplitude_screen_certified=True,
        exact_b46_all_amplitude_slab_no_go_certified=True,
        nonlinear_backward_solution_certified=False,
        b182_forward_preimage_certified=False,
        b182_forward_preimage_excluded=False,
        dangerous_first_contact_certified=False,
        dangerous_first_contact_excluded=False,
        global_continuation_certified=False,
        blowup_certified=False,
        nse_regularity_certified=False,
        clay_problem_solved=False,
        verdict=(
            "EXACT_B182_LINEAR_BACKWARD_RADIUS_AND_POSITIVE_SECTOR_REACHABILITY_FRONTIER_ONLY"
        ),
    )


def mathematical_digest(payload: MathematicalPayload) -> str:
    canonical = json.dumps(payload.model_dump(mode="json"), sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode()).hexdigest()


def build_b183_semigroup_range_frontier(
    paths: B183DependencyPaths,
) -> B183SemigroupRangeFrontierCertificate:
    payload = MathematicalPayload(
        source=_source_ledger(paths.root),
        scale_free_target=_scale_free_target(),
        linear_inverse_heat=_linear_inverse_heat(),
        enstrophy_drop=_enstrophy_drop(),
        heat_ray_contact=_heat_ray_contact(),
        two_d_three_c_amplitude_gate=_two_d_three_c_gate(),
        b46_amplitude_orbit_no_go=_b46_amplitude_orbit_no_go(),
        truth=_truth_boundary(),
    )
    return B183SemigroupRangeFrontierCertificate(
        schema_version="b183-b182-semigroup-range-frontier-v1",
        **payload.model_dump(),
        mathematical_sha256=mathematical_digest(payload),
    )


def _relative(path: Path, root: Path) -> str:
    return path.resolve().relative_to(root.resolve()).as_posix()


def build_b183_summary(
    root: Path,
    evidence_paths: tuple[Path, Path, Path, Path, Path, Path],
) -> B183EvidenceSummary:
    certificate_path = evidence_paths[-2]
    certificate = B183SemigroupRangeFrontierCertificate.model_validate_json(
        certificate_path.read_text(), strict=True
    )
    roles: tuple[EvidenceRole, ...] = (
        "python_source",
        "proof",
        "research_record",
        "evidence_readme",
        "certificate",
        "test",
    )
    rows = tuple(
        EvidenceArtifact(role=role, path=_relative(path, root), sha256=sha256(path))
        for role, path in zip(roles, evidence_paths, strict=True)
    )
    return B183EvidenceSummary(
        schema_version="b183-b182-semigroup-range-frontier-summary-v1",
        scope="b182_semigroup_range_frontier_only",
        artifacts=(rows[0], rows[1], rows[2], rows[3], rows[4], rows[5]),
        mathematical_sha256=certificate.mathematical_sha256,
        linear_radius="sigma<1/4_if_and_only_if_for_linear_inverse_heat_L2_range",
        reachability_gap="E_ref/E_star<2^(-32)_but_no_nonlinear_range_theorem",
        next_gate="exact_2D3C_all_amplitude_Xi_H_screen_then_genuinely_3D_action_search",
        truth_boundary=certificate.truth,
    )


def verify_b183_summary(paths: B183DependencyPaths, summary_path: Path) -> B183EvidenceSummary:
    summary = B183EvidenceSummary.model_validate_json(summary_path.read_text(), strict=True)
    for artifact in summary.artifacts:
        artifact_path = paths.root / artifact.path
        if not artifact_path.is_file():
            raise ValueError(f"B183 summary artifact missing: {artifact.role}")
        if sha256(artifact_path) != artifact.sha256:
            raise ValueError(f"B183 summary artifact digest mismatch: {artifact.role}")
    certificate_artifact = summary.artifacts[4]
    certificate = B183SemigroupRangeFrontierCertificate.model_validate_json(
        (paths.root / certificate_artifact.path).read_text(), strict=True
    )
    for dependency in certificate.source.dependencies:
        dependency_path = paths.root / dependency.path
        if not dependency_path.is_file():
            raise ValueError(f"B183 dependency missing: {dependency.role}")
        if sha256(dependency_path) != dependency.sha256:
            raise ValueError(f"B183 dependency digest mismatch: {dependency.role}")
    if summary.mathematical_sha256 != certificate.mathematical_sha256:
        raise ValueError("B183 summary mathematical digest mismatch")
    if summary.truth_boundary != certificate.truth:
        raise ValueError("B183 summary truth boundary mismatch")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command", required=True)
    build_parser = subparsers.add_parser("build")
    build_parser.add_argument("root", type=Path)
    build_parser.add_argument("output", type=Path)
    summary_parser = subparsers.add_parser("summary")
    summary_parser.add_argument("root", type=Path)
    summary_parser.add_argument("proof", type=Path)
    summary_parser.add_argument("research", type=Path)
    summary_parser.add_argument("evidence_readme", type=Path)
    summary_parser.add_argument("certificate", type=Path)
    summary_parser.add_argument("output", type=Path)
    arguments = parser.parse_args()
    if arguments.command == "build":
        built = build_b183_semigroup_range_frontier(B183DependencyPaths(root=arguments.root))
        arguments.output.write_text(built.model_dump_json(indent=2) + "\n")
        return
    summary = build_b183_summary(
        arguments.root,
        (
            Path(__file__).resolve(),
            arguments.proof,
            arguments.research,
            arguments.evidence_readme,
            arguments.certificate,
            arguments.root / "tests/test_b183_b182_semigroup_range_frontier.py",
        ),
    )
    arguments.output.write_text(summary.model_dump_json(indent=2) + "\n")
    verify_b183_summary(B183DependencyPaths(root=arguments.root), arguments.output)


if __name__ == "__main__":
    main()
