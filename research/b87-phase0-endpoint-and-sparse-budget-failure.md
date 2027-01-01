# B87 Phase 0: sparse Duhamel floating-feasibility pilot

Date: 2026-08-29

## Record status

This permanent note records a bounded floating feasibility failure. The `/tmp` scripts, ledgers,
logs, caches, and timing files below are identified by SHA-256, but they are not stored here and do
not constitute a permanent executable theorem packet. Their hashes detect byte drift only while
those scratch artifacts remain available. No repository test or validated certificate is attached
to this record.

## Outcome

The terminal discriminated outcome is **`BudgetFailure`**. Both independently configured sparse
branches hit their predeclared ordered-pair cap before the first shared fast-layer checkpoint.
This is a useful representation falsifier, not a Navier-Stokes conclusion.

- Attempt 1 froze 6,000 active modes, 9,000,000 ordered pairs per nonlinear call, 24 GiB RSS,
  512 accepted steps per branch, and 60 minutes. The coarse first corrector retained 7,212 modes,
  exceeding the active-mode cap. Result status: `BudgetFailure` at the B80 start time.
- Attempt 2 was separately frozen before launch at 20,000 active modes, 64,000,000 ordered pairs,
  48 GiB RSS, 512 steps, and 60 minutes, with 32/64 fast-layer steps. The coarse path produced a
  9,422-mode incomplete second predictor, requiring 88,774,084 ordered pairs. The independently
  run tight path completed one step with 8,520 modes, requiring 72,590,400 pairs on its next
  nonlinear call. Both exceed the frozen 64-million cap.

No branch reached the shared fast checkpoint `2.02189831021239593e-9`, a `10^-6...10^-3`
complement checkpoint, or `T=2`. There is no refinement comparison at a shared evolved time and
no evidence of entry into any terminal basin.

## Exact dependency and scaling gate

The endpoint reconstruction locked the final B80 bytes:

- proof: `20d105c8418daaa484a4738b4c4bcd0117f8c1bd263f764cba7066ddf051f835`;
- executable test: `c90fa57c5e35e37dc6e42f30a0664de37f2722ccd90ffcee1002626043c4ca22`.

The exact B57 coefficient supports and digests were reconstructed transitively:

| field | support | SHA-256 |
| --- | ---: | --- |
| `c0` | 44 | `2a0cd26a1536110f4619a73a2c13ff88b9571a0d16ef08eecbcb1f78275ba608` |
| `c1` | 658 | `d6b2f9295fe8163b04738881a88fb8bebdf633078cd21dc908b1c73897b009df` |
| `c2` | 7,478 | `1e63f625c5c7ef14c7ff4c4d8a218ccd6e9b8b0895fd551ca10fa505491e1555` |
| `c3` | 58,142 | `585f81d801464b84fd30108fafb530b09c2357680ac509047ba2135c7c346b7a` |
| `c4` | 341,258 | `20884b8a3761ae3c615426421d82fb6bf4612cf37627d70e65e5f455ca668b64` |

The normalized-to-physical conversion is

```text
U_hat(k) = L_c sum_(n=0)^4 H_*^n c_n(k),
t_* = H_*/L_c^2,
L_c = 4394,
H_* = 12877599369500853/10^21,
t_* = 990584566884681/1485172000000000000000000000
    ~= 6.66983061143545e-13.
```

The locked B80 adapted-error radius and its physical state-amplitude scaling are

```text
R_norm = 864686140958824632119701765648919
         /1250000000000000000000000000000000000000
       ~= 6.917489127670598e-7,

R_phys = L_c R_norm
       = 1899715451686537716766984779130675043
         /625000000000000000000000000000000000000
       ~= 0.0030395447226984605.
```

This radius is `||(I+Lambda/L_c^2)(U-U_center)||_2` in physical amplitude scaling. It was recorded
but never evolved as an enclosure. Therefore the center computations cannot answer whether the
whole certified B80 endpoint ball enters a basin.

The hashed scratch endpoint script and JSON dropped three zeros from the normalized-radius
denominator and consequently logged `R_phys~=3.0395447`. Their radius fields are wrong and are
superseded by the exact values above. The error did not enter the endpoint center, `K`, `E`, `chi`,
pruning, ETD2 center evolution, active-mode counts, ordered-pair counts, or either `BudgetFailure`;
the integrators carried the radius only in an unpropagated diagnostic field.

The 341,258-mode floating center has digest
`0e2af5f12ce1ef71a8dd4192e61d1175eabf8fcd4226c62a097507c960998327`.
Its cache digest is `3c8ee58ce70348813c8256b033dd9b06941e1b274973684951dc4399ab735979`.
Using the physical periodic volume `(2 pi)^3`, its diagnostics are

```text
K   = 9.34962269735850625e13,
E   = 5.14996774385554869e21,
chi = 27 E K/(16 pi^4) = 8.34147562314553300e33.
```

These are center values only.

## Horizontal-lattice support audit

The launch horizontal lattice has orthogonal basis `(-46,9),(9,46)`, determinant and squared
basis length 2,197. Every exact mode in `c0...c4` and in the exact `p4(H*)` center satisfies

```text
k_x + 1958 k_y == 0 mod 2197.
```

The full per-shell tables are in `/tmp/b87_phase0_structure.json`. Their digest is
`d0297b65218daadbfd64c5991d766a72bfa99acaea9966d2108fa90f1370f300`.

| field | minimum nonzero `|k_h|^2` | occupied horizontal shells | count at `|k_h|^2=2197` |
| --- | ---: | ---: | ---: |
| `c0` | 48,268,090 | 5 | 0 |
| `c1` | 15,223,013 | 125 | 0 |
| `c2` | 248,261 | 1,533 | 0 |
| `c3` | 228,488 | 9,337 | 0 |
| `c4` | 186,745 | 39,895 | 0 |
| exact `p4(H*)` | 186,745 | 39,895 | 0 |

The primitive `|k_h|^2=2197` lattice vectors exist abstractly but are not occupied through degree
four. Horizontal-zero shear modes are present; the minima above deliberately exclude `|k_h|=0`.

## Sparse engine and kernel checks

The pilot used no FFT. For every active ordered pair it formed exact signed-integer mode sums and
the binary64 rotational nonlinearity

```text
P_k sum_(p+q=k) u_p cross (i q cross u_q).
```

The Leray projection was applied modewise, Hermitian pairs were symmetrized and retained together,
and heat was advanced with ETD2 semigroup/phi factors. Two kernel checks passed:

1. The exact four-mode slow shear has zero sparse nonlinear term over its 16 ordered pairs.
2. On the exact 44-mode launch, the 622 genuinely nonzero rational output modes agree with the
   exact engine to relative `L2` error `1.212e-16`. Binary64 cancellation leaves 198 extra residues,
   maximum magnitude `1.562e-2` against nonlinear maximum `3.720e14`; ordinary applied pruning
   removes and records them.

No dense aliased FFT was used as evidence.

## Applied versus unpropagated quantities

“Applied” below means the value was actually removed from the floating state. It does **not** mean
the value was charged to a validated error enclosure. Every prune ledger explicitly has
`charged_to_validated_error_bound=false`.

Initial endpoint pruning:

| branch | retained | discarded | discarded `l1` | discarded `l2^2` | discarded enstrophy density |
| --- | ---: | ---: | ---: | ---: | ---: |
| `10^-10` | 700 | 340,558 | `6.969814639e-3` | `1.458563300e-7` | `6.301317796e1` |
| `10^-12` | 1,620 | 339,638 | `1.913532688e-4` | `4.130484428e-11` | `2.279476596e-2` |

The detailed stage ledger is `/tmp/b87_phase0_precap_diagnostics.json`, digest
`7184145cf707783ae1cb432195534a1d832fb53a8ca24c1491f7396c07b74942`.

Coarse applied stages before failure:

| stage/time | pre | retained | discarded `l2^2` | discarded enstrophy density |
| --- | ---: | ---: | ---: | ---: |
| predictor, `6.383046203e-11` | 52,338 | 1,856 | `3.518434515e-7` | `2.112355848e2` |
| corrector, `6.383046203e-11` | 196,218 | 5,170 | `9.511155200e-7` | `6.249766014e2` |
| next predictor, `1.269939410e-10` | 513,406 | 9,422 | `1.653584681e-6` | `1.339177227e3` |

Tight applied stages before failure:

| stage/time | pre | retained | discarded `l2^2` | discarded enstrophy density |
| --- | ---: | ---: | ---: | ---: |
| predictor, `3.224872255e-11` | 174,396 | 3,818 | `5.420738752e-11` | `3.062403053e-2` |
| corrector, `3.224872255e-11` | 467,042 | 8,520 | `1.290036733e-10` | `9.225747249e-2` |

The following remain unpropagated/unvalidated:

- the physical B80 adapted radius `R_phys ~= 0.00303954`;
- all initial and step pruning errors as trajectory errors;
- binary64 rounding and ETD2 local error;
- all modes beyond each retained sparse state;
- any comparison between the two branches at a shared evolved time.

## Earliest shear and sensitivity diagnostics

The exact slow heat shear used for recentering is

```text
u_shear(+/-(0,0,1),t) = exp(-t) e1,
u_shear(+/-(0,0,2),t) = (2/9) exp(-4t) e1.
```

Physical Fourier distances use

```text
||w||_Hs^2 = (2 pi)^3 sum_k (1+|k|^2)^s |w_hat(k)|^2.
```

At `t_*`, both initial pruned branches agree to printed binary64 precision:

```text
||u-u_shear||_H1 = 1.0148859874243782e11,
||u-u_shear||_H2 = 8.6210083660739012e14.
```

The last available pre-cap values are not shared checkpoints:

| branch/state | time | modes | `K` | `E` | `chi` | shear `H1` | shear `H2` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| coarse incomplete ETD predictor | `1.269939410e-10` | 9,422 | `9.252590468e13` | `5.103052730e21` | `8.179705859e33` | `1.010252723e11` | `8.741096367e14` |
| tight completed ETD2 state | `3.224872255e-11` | 8,520 | `9.317188854e13` | `5.126630749e21` | `8.274870906e33` | `1.012583907e11` | `8.600083928e14` |

There is no observed complement collapse: these times are much earlier than the intended
`10^-6...10^-3` checkpoints, and the two rows are not comparable as a refinement pair.

For sensitivity only, the scratch code formed the finite-support proxy

```text
L(u)=sum |k||u_k| + max_active|k| sum |u_k|,
R_proxy(t)=R_phys exp(integral L(u) dt)
```

using its erroneous radius. It logged:

- coarse incomplete predictor: `log amplification=23.7860`, `R_proxy~=6.50043e10`;
- tight completed first step: `log amplification=5.40045`, `R_proxy~=6.73278e2`.

Both displayed `R_proxy` values are invalid and superseded because they inherit the three-zero
radius error. Merely correcting the scalar input would divide them by `1000`, but even those
rescaled values would remain a deliberately pessimistic, finite-support diagnostic, **not
norm-compatible propagation of the full B80 adapted `L2` ball**. The independently computed log
amplifications do not repair that missing enclosure and cannot justify a center-only basin claim.

## Resource ledger

All timings used `/usr/bin/time -v`.

| run | wall | maximum process RSS | result |
| --- | ---: | ---: | --- |
| exact endpoint reconstruction | 7:45.42 | 4,046,468 KiB | five supports/digests pass |
| exact structural replay | 7:46.10 | 4,045,616 KiB | congruence/shell record passes |
| sparse attempt 1 | 0:03.30 | 1,215,176 KiB | `BudgetFailure` |
| sparse attempt 2 coarse | 0:13.84 | 6,480,564 KiB | `BudgetFailure` |
| independent attempt 2 tight | 0:08.33 | 3,585,784 KiB | `BudgetFailure` |
| pre-cap diagnostic replay | 0:20.09 | 6,484,912 KiB | reproduces both cap loci |

The endpoint mode cap was 400,000 and the exact support was 341,258. The endpoint reconstruction
stayed under its 30-minute and 48-GiB process-RSS declarations. `/usr/bin/time` did not record an
aggregate child-tree PSS, so the report does not claim a current-run exact tree-memory peak.

## Strongest next floating representation

Do not launch a third sparse all-pairs attempt. The measured mode explosion makes its quadratic
pair representation the immediate obstruction.

The next bounded experiment should instead start from the **exact 44-mode launch at `t=0`**, where
the initial approximation error is exactly zero. This removes the need to propagate the physical
B80 endpoint radius through the fast layer.

Represent horizontal modes in the exact lattice basis

```text
k_h = a(-46,9) + b(9,46),
-754 <= a,b <= 754.
```

Use a transformed-lattice convolution grid with strict one-third dealiasing (`|a|<N_a/3`,
`|b|<N_b/3`, with a separately declared vertical bound). This is allowed only as a floating pilot;
later evidence would require validated truncation, time integration, and roundoff enclosures.

The terminal target should be recentered around the horizontal mean projector `M_xy`:

```text
||(I-M_xy)u(delta)||_H1
```

together with a separate enclosure of `M_xy u(delta)`. If the non-horizontal-mean complement
collapses rapidly, a shear-centered analytic terminal basin may end the validated integration far
before `T=2`. If it does not collapse under resolution/time refinement, that route is falsified
without spending another quadratic sparse-pair budget.

## Artifact hashes

Primary artifacts:

```text
1fb018726550b10a07b2fa236e00b78b7da9e9083ca27ba4b76c3cfe0493573f  b87_phase0_design.md
96e0334bc8cfd23ec0adb5cf7bfccc8195f673bbe4b2494940f8085e22432374  b87_phase0_endpoint.py
d440c4789e4dde5463c6479ffe956c2224537e1ff0e67a6ee3c7b03dc97396ca  b87_phase0_endpoint.json
3c8ee58ce70348813c8256b033dd9b06941e1b274973684951dc4399ab735979  b87_phase0_endpoint.npz
836d0cee381260dc62dc1c93c3ab24d4db46a33a4ca18b47a87eff1c650e94f7  b87_phase0_structure.py
d0297b65218daadbfd64c5991d766a72bfa99acaea9966d2108fa90f1370f300  b87_phase0_structure.json
b102f1998111ecb4036f2451b5333795d24d8ea7e7d2758677cf4c0bf365f519  b87_phase0_attempt1_integrator.py
779c9339f471d357f075f073afc25a15d645d8042df25cd0c7484b84c2643a48  b87_phase0_attempt1_result.json
9424708819c71d76d8aa7142cb77b8a9f5b16a4808fa535d25e82af974e04030  b87_phase0_attempt2_integrator.py
70d8147ee6611c60926bd316e60acd44e8b30740a0f077dc65b260237eb55367  b87_phase0_attempt2_result.json
e453c202e53e1a84c07c46e472728652b195fffd19b94016cc0c57bc38297ce6  b87_phase0_attempt2_tight_probe.py
92f41cb4bea4fd5eab231251401a8244ee91d8f97206a1261686cb054d8a5aff  b87_phase0_attempt2_tight_probe.json
ab8ad1fa038e3e7b59a000e3bc4b04228c48f486223aff8a83c1f2d8d54edad6  b87_phase0_precap_diagnostics.py
7184145cf707783ae1cb432195534a1d832fb53a8ca24c1491f7396c07b74942  b87_phase0_precap_diagnostics.json
```

These hashes intentionally preserve the executed scratch bytes, including the endpoint
script/JSON radius transcription defect and every derived `R_proxy` field. Hash preservation is
not endorsement of those superseded radius values.

All six final scratch scripts pass Ruff. No repository file was created or modified by Phase 0.

## Truth boundary

This report establishes only that:

1. the final B80 center and physical time were reconstructed from locked bytes, while this record
   corrects the scratch radius transcription and invalidates its derived radius proxies;
2. exact horizontal-lattice support through degree four has the stated congruence and shell data;
3. the binary64 sparse kernel agrees with the exact 44-mode nonlinear kernel at its nonzero modes;
4. both bounded all-pairs branches fail the declared pair budgets before a shared fast checkpoint.

It does not validate a trajectory, propagate the B80 ball, prove basin entry or non-entry, rule out
another representation, establish maximality/reentry/global regularity, or solve the Clay problem.
