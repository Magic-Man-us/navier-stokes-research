# G2 fixed-field trajectory and depletion diagnostics

Status: sealed E1 non-production finite-dimensional diagnostic evidence.

## Claim and boundary

Two fixed `N=48` fields were reconstructed from the sealed five-step G2
reconnaissance and integrated under the frozen temporal configuration. Every
declared preflight, pointwise identity, structure, CFL, Lu--Doering, Simpson
prefix-balance, and decomposition gate passed.

This is not a refined-grid optimization, a completed cascade generation, a
causal depletion proof, a continuum result, or a Clay result. The tail
fractions are record-only. `eta`, `tau`, and `sigma` remain undefined. The
diagnostic terms have not yet received independent spatial and timestep
refinement.

```text
Claim: the accepted iteration-5 field has 1.4368213453032297 more terminal
       enstrophy than the initial field in the frozen N=48, T=0.015 execution,
       and the trajectory-level balance accounts for that separation.
Status/evidence: reproduced E1 non-production finite-dimensional observation.
Clay door: none.
Missing implication: no cutoff-uniform trajectory, completed generation,
                     continuation-norm divergence, or all-data bound.
Classification: calibration reconnaissance.
```

## Provenance

Implementation commit `eaa5646194c056d43703ab8f80695429dc24f48c`
created the diagnostic runner. Hostile review found certificate gaps without
changing a scientific number. Repair commit
`2a0ecc84b815f4b5edfce93110d3e0debd3060d2` closed them. The final complete
result JSON SHA-256 is
`2146dcf288e0d5a8e2e1becac8c88adf72414e7a821cfec64cbc78a321916f69`.

The upstream sealed result identities are:

```text
N=24 reconnaissance result
dbf43aaca713ef4a1a1896979717b80e5c3d6863887449ea60ad20f36f9be90b

N=48 fixed-field reevaluation result
a39e02a804069bd54cdb73c6d9a0a0b7b1eedd749374c565153cdf2fce06c7db
```

The raw transferred and once-projected integration-state identities are:

| Role | Raw transferred SHA-256 | Integrated initial-state SHA-256 |
| --- | --- | --- |
| initial | `4efdefcc7b5a98c9096b510b33bbefc83252a4488c6a1475d3a1ec76b3ccd83d` | `4efdefcc7b5a98c9096b510b33bbefc83252a4488c6a1475d3a1ec76b3ccd83d` |
| accepted iteration 5 | `760af334598b4daa6530ff4fe23ad1375777b7db7556346d5ba056021c34ae99` | `f7433b1283fd7c3ca9e4f1070d74a5e23faaf9631bbd2d51b11f2c1ea62156fa` |

The source and both transfer preflights run before either diagnostic
trajectory. The fixed-field result hash is recomputed rather than trusted as a
label. The implementation performs no filesystem writes and does not import
the rejected Packet 2C evaluator.

## Frozen execution and gates

The domain is `[0,1)^3`; Fourier wave numbers are `2*pi*k`. The exact temporal
configuration is `N=48`, `nu=0.01`, `L=1`, `E0=37`, `T=0.015`,
`dt=0.00025`, and 60 IFRK4 steps. All four numerical thread variables equal
one. Strict componentwise dealiasing retains `abs(k_i)<N/3`.

Both raw inputs must have shape `(3,48,48,48)`, little-endian `complex128`
C layout, finite entries, an exact zero mean, exact zero outside the strict
mask, Hermitian and relative-divergence errors at most `1e-12`, and relative
initial-enstrophy error at most `1e-14`. Observed `(Hermitian, divergence,
enstrophy)` errors were `(0.0, 0.0, 1.9203857723245952e-16)` for the initial
field and `(3.1697194375765533e-15, 1.0779824708908044e-17,
9.601928861622976e-16)` for the accepted fifth field.

At all 61 endpoints, raw accepted states pass finite, exact mean/mask,
Hermitian, projection, and divergence checks before projected diagnostics are
used. Each accepted step's CFL is the maximum over all four RK stages and its
terminal. The frozen gates are:

| Gate | Frozen ceiling | Verdict |
| --- | ---: | --- |
| finite and structure | `1e-12` relative, exact mean/mask | passed |
| Fourier/direct `dK/dt` and `dE/dt` | `1e-10` relative | passed |
| chi reconstruction and algebraic bounds | `1e-12` | passed |
| every even Simpson K/E prefix | `1e-3` relative | passed |
| paired between-field balance | `1e-3` relative | passed |
| stored derived arithmetic | `1e-14` relative | passed |
| maximum RK-stage/terminal CFL | `0.4` | passed |
| Lu--Doering ratio | `1` | passed |
| N=48 tail fractions | record-only, unfrozen | not a pass gate |

The Lu--Doering convention is
`domain=[0,1)^3;E=one_half_vorticity_l2_squared;constant=27/(8*pi^4*nu^3)`.
The signed cubic stretching mean is spectrally exact under the strict mask.
`S_abs`, `G_inf`, and all chi quantities are collocation-grid diagnostics; no
continuum integral or supremum is claimed for them.

Modal enstrophy density is `(V/2)|omega_hat(k)|^2`. The largest complete
integer ball has `M_N=15`. The recorded tail uses
`25|k|^2>=16M_N^2`; the strict exterior uses `|k|^2>M_N^2`. Peak ties prefer
larger `|k|^2`, then lexicographically ascending mode.

## Reproduced trajectory values

The earliest enstrophy peaks and balance maxima are:

| Role | Earliest peak `(step,t,E)` | Max K-prefix residual `(step)` | Max E-prefix residual `(step)` | Max CFL `(step)` | Max Lu ratio `(step)` |
| --- | --- | --- | --- | --- | --- |
| initial | `(0,0.0,36.99999999999999)` | `8.235895838870262e-13 (2)` | `4.744151174872458e-13 (2)` | `0.024454087760416826 (60)` | `-1.1120950389953198e-08 (60)` |
| accepted iteration 5 | `(60,0.015,38.05088944810164)` | `1.9879318339651812e-12 (6)` | `6.389454069254421e-13 (12)` | `0.03357880127858375 (1)` | `3.839853552694686e-08 (28)` |

All 30 even Simpson prefixes, steps 2 through 60, passed separately for each
trajectory. The fifth field's earliest observed enstrophy maximum is still the
terminal `T=0.015` sample. This run therefore has not located its genuine
post-growth peak.

The endpoint chi diagnostics are:

| Role | `t` | `G_inf` | `S_abs` | `chi_mag` | `chi_cancel` | `chi_stretch` | `S/(nu P)` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| initial | `0.0` | `10.114879948823763` | `114.94766480120614` | `0.1535704654427022` | `0.1146764961646906` | `0.01761092289134979` | `0.2862430297313499` |
| initial | `0.015` | `10.271617204059723` | `113.98888710654107` | `0.15154642888734896` | `0.23781932051203097` | `0.036040668744014154` | `0.5890423789374619` |
| accepted iteration 5 | `0.0` | `17.497685621748307` | `170.73129654763795` | `0.13185627705006542` | `0.7722503709325261` | `0.10182605886169495` | `2.0269949537217165` |
| accepted iteration 5 | `0.015` | `17.899833073594813` | `177.216166237134` | `0.13009468310226402` | `0.818445073097123` | `0.10647535242117952` | `2.0021316357739325` |

The endpoint spectral records are:

| Role | `t` | Tail fraction | Strict exterior fraction | Peak mode | Peak modal density |
| --- | ---: | ---: | ---: | --- | ---: |
| initial | `0.0` | `0.0` | `0.0` | `(-1,0,-1)` | `8.296414705825267` |
| initial | `0.015` | `1.5490937371755504e-26` | `3.0624715017306342e-33` | `(-1,0,-1)` | `8.068562651549971` |
| accepted iteration 5 | `0.0` | `2.3288079414033772e-14` | `0.0` | `(0,1,0)` | `4.336879982028238` |
| accepted iteration 5 | `0.015` | `9.635206292463162e-10` | `4.546186017244353e-12` | `(0,1,0)` | `4.032552601131718` |

These N=48 fractions alone cannot pass an E2 spectral-resolution gate and do
not prove high-mode transfer in a continuum solution.

## Between-field accounting

The separately integrated Simpson quantities give:

```text
delta J              1.4368213453032297
delta initial E     -2.842170943040401e-14
delta integral S     1.7762043987318958
delta (-nu int P)   -0.3393830534287622
closure residual     1.2434497875801753e-13
relative residual    7.000600766825735e-14
arithmetic error     0.0
```

Relative to the net terminal separation, the signed stretching and viscous
terms are `1.2362040726483237` and `-0.23620407264839047`. The extra viscous
loss has magnitude `0.19107207124982994` of the extra stretching. Ignoring the
`2.842170943040401e-14` initial roundoff difference, their two-term absolute
shares are `0.8395797568745509` and `0.1604202431254491`.

The optimized field's extra terminal enstrophy is therefore accounted for by
more accumulated signed vortex stretching, partly offset by more viscous
palinstrophy loss. At both endpoints its `chi_mag` is lower, while its
`chi_cancel` is much larger. In this finite execution, reduced sign
cancellation is the larger observed distinction. These terms are a balance
decomposition, not independent interventions. They do not establish pressure
causation or a causal depletion mechanism.

## Hostile review and repair

The initial implementation correctly reproduced the execution but did not yet
make every serialized conclusion reconstructible. Review found that a forged
record could:

- lower the stored Lu--Doering ratio while retaining a passing flag;
- co-tamper direct kinetic or enstrophy derivatives and their relative errors;
- sever the once-projected initial-state hash by changing both references;
- report exterior mass above tail mass or impossible peak summaries;
- reject the valid positive-denominator `S_abs=0`, `chi_mag=0`,
  `chi_cancel=None`, `chi_stretch=0` case;
- omit the unit-cube domain from the Lu--Doering convention.

Repair `2a0ecc84b815f4b5edfce93110d3e0debd3060d2` reconstructs the two direct
derivatives and Lu--Doering ratio from primitive values, freezes each
projected-state hash by role, validates the spectral subset and peak sanity
relations, handles the degenerate chi case, and admits coherent complete
`passed=false` results. The scientific values did not change. The convention
label changed the final result hash.

Verification after repair was:

```text
writer diagnostic suite       30 passed
writer adjacent regression    92 passed
hostile reviewer combined    122 passed
root diagnostic replay        30 passed
Ruff format/check             passed
strict mypy                   passed
git diff --check              passed
```

The [runner](../src/ns_persistence/experiments/g2_trajectory_depletion_diagnostics.py)
and [tests](../tests/test_g2_trajectory_depletion_diagnostics.py) are the
executable record. No persistent numerical artifact was authorized; the
canonical evidence is deterministic in-memory replay bound to the hashes and
commits above.

## Next falsifiable gate

Before any further run, preregister a fixed-field post-horizon continuation of
these same once-projected identities. The plan must freeze a longer horizon,
event and tie rules, independent spatial refinement, independent timestep
refinement, prefix balances, tail criteria, and a refinement-uncertainty
denominator. It must locate an interior enstrophy peak for the fifth field
before any generation event or `eta`, `tau`, or `sigma` metric is defined.

Reject the peak and cancellation interpretation if the peak remains on the
new terminal boundary, if any identity or balance gate fails, or if the peak
time, terminal/peak gain, `chi_cancel`, or stretching/viscous decomposition
drifts beyond the preregistered spatial-plus-temporal refinement uncertainty.
Passing that gate would remain finite-dimensional numerical evidence.
