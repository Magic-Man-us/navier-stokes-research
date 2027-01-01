# Exact quartic tail for the attenuated two-scale center

## Result and boundary

For the fixed composite from the launch theorem,

```text
U_0=u_*+(1/9)D_2u_*,       L_c=4394,
q_1=8788,                  q_2=17576,                    (1)
```

the exact normalized Taylor recurrence through order four closes the cutoff-independent `H2`
state-tail bootstrap on the full predeclared slow horizon

```text
0<=s<=H,                   H=13/4,000,000,000.            (2)
```

This is a state-tail theorem, not yet a two-passage theorem. No cutoff-specific endpoint or bridge
sign enclosure has been applied. It proves no fast passage, slow passage, second crossing,
open-ball neighborhood, P1 estimate, arbitrary-data continuation, singularity or blowup, no global regularity,
or solution of the Clay problem.

## Exact recurrence

Write `U(t)=L_c v(s)`, `s=L_c^2t`, and

```text
v_4(s)=sum_(n=0)^4 c_n s^n.
```

For `B(a,b)=P(a cross curl(b))`, the normalized equation gives

```text
(n+1)c_(n+1)
=L_c^-1 sum_(j=0)^n B(c_j,c_(n-j))-L_c^-2 Lambda c_n.    (3)
```

The executable generator obtains the same recurrence from exact physical derivatives divided by
`L_c^(2n+1)n!`. Parent state is not mutated between contractions: each disposable fork pool owns
its right field, curl, and linearization flag through child initialization.

The exact support and digest ledger is

| coefficient | support | canonical SHA-256 |
| --- | ---: | --- |
| `c_0` | 44 | `2a0cd26a1536110f4619a73a2c13ff88b9571a0d16ef08eecbcb1f78275ba608` |
| `c_1` | 658 | `d6b2f9295fe8163b04738881a88fb8bebdf633078cd21dc908b1c73897b009df` |
| `c_2` | 7,478 | `1e63f625c5c7ef14c7ff4c4d8a218ccd6e9b8b0895fd551ca10fa505491e1555` |
| `c_3` | 58,142 | `585f81d801464b84fd30108fafb530b09c2357680ac509047ba2135c7c346b7a` |
| `c_4` | 341,258 | `20884b8a3761ae3c615426421d82fb6bf4612cf37627d70e65e5f455ca668b64` |

The first four entries were independently reconstructed before the full run. The 25-entry upward-
rounded Wiener table has canonical digest

```text
973dbec3395f316436a8d9d83a200f01e72193df3a17f87122203a4d436f7b29. (4)
```

## Residual and bootstrap

Let `M_(r,n)` be the stored Wiener majorant of weight `r` for `c_n`. The quartic residual begins at
degree four and ends at degree eight. The exact majorants are

```text
rho_d = 1_(d=4) M_(4,4)
        +3 sum_(i+j=d,0<=i,j<=4) M_(2,i)M_(3,j),
                                                        4<=d<=8.   (5)
```

For `h=|k|_2^2/L_c^2` and `rho=|k|_1/L_c`, one has `h<=rho^2` and

```text
h/2+2rho+2rho(1+h) <=2(1+rho)^3.                         (6)
```

Consequently the stored weight-three Wiener row reconstructs the rigorous finite-center cap

```text
C_mix=2 sum_(n=0)^4 M_(3,n)H^n.                          (7)
```

This coefficient enters linearly, as required by the finite-center commutator theorem. The
certificate freezes the Wiener table, reconstructs (7), and rejects synchronized changes to the
cap, denominator, or tail. The corresponding forcing and denominator are

```text
F_res=sum_(d=4)^8 rho_d H^(d+1)/(d+1),
D=1-(C_mix+1/4)H.                                         (8)
```

Scale dependence matters here. Recomputing the full-lattice shell constant at `L_c`, rather than
copying the B55 value, gives

```text
C_lat(4394)=1,647,721,
C_N=5C_lat/2=8,238,605/2,
Y_boot=1/(4C_N)=1/16,477,210.                             (9)
```

The exact certificate yields

```text
C_mix =54,241.42899286054...,
D       =0.9998237145432732... >0,
F_res   =1.9644214564772296...e-24,
Y_4     =F_res/D=1.964767816469118...e-24
          <1/16,477,210.                                 (10)
```

Every decision in (10) is an exact `Fraction` comparison. The decimals are displayed only to show
scale. Thus the generic finite-center `H2` residual argument encloses the exact strong solution by
the quartic center throughout (2). The derived physical state-error scale is `L_c Y_4`, less than
`8.64e-21`.

## Run evidence and next gate

The clean 32-worker replay took `453.716985699255` seconds under Python `3.14.3`. A separate process
sampled the runner tree every `0.5` seconds for 797 samples. It observed peak aggregate RSS
`112,010,153,984` bytes and peak aggregate PSS `27,596,119,040` bytes, with
`119,433,383,936` bytes available at launch. Summed RSS double-counts fork-shared pages; PSS is the
relevant physical-memory estimate. Runtime and memory are telemetry, not canonical theorem inputs.

Because the quartic state tail closes, order five is not the next move. The next proof gate is to
replay `c_0,...,c_4`, construct the omitted-degree-five quadratic and cubic diagnostic remainders,
and test separate exact endpoint and bridge enclosures on

```text
q_2: [1/2,000,000,000, 13/16,000,000,000],
q_1: [1/500,000,000,   13/4,000,000,000].                (11)
```

Failure of a quartic diagnostic enclosure would show only that this certificate is insufficient;
it would not prove that the actual composite trajectory lacks either passage.

The canonical mathematical certificate is
[b57-two-scale-p4-certificate.json](b57-two-scale-p4-certificate.json). The generator and focused
replay are [b57_two_scale_p4_generator.py](../tests/b57_two_scale_p4_generator.py) and
[test_b57_two_scale_p4_recurrence.py](../tests/test_b57_two_scale_p4_recurrence.py). Machine
telemetry is isolated under [research/runs/b57-two-scale-p4](../research/runs/b57-two-scale-p4/).
