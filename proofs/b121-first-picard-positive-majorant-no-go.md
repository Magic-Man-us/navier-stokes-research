# B121: first-Picard positive-majorant no-go

Date: 2026-08-29

## Theorem and exact scope

Let `H` be the exact B56 heat evolution, let `D1` be the exact first Duhamel
iterate reconstructed by B96, and put

```text
a=H+D1,
g=B(H,D1)+B(D1,H)+B(D1,D1).                             (1)
```

At the two B106 horizons

```text
T35=7/20000000,             T4=1/2500000,                (2)
```

the following statements hold.

1. The standard scalar Kato/Wiener positive-majorant linear coefficient
   satisfies

   ```text
   L(T35)>85.018,              L(T4)>85.171.              (3)
   ```

   Such a closure requires `L<1`. Therefore no positive scalar radii
   polynomial of this form can close around `a=H+D1` at either horizon.
2. The cancellation-preserving pure heat response

   ```text
   y(T)=integral_0^T exp[(T-s)Delta]g(s)ds               (4)
   ```

   has `R(y(T35))>15048` and `R(y(T4))>12317`. At each
   horizon one mode alone is greater than `1694` and `1460`, respectively.
   These lower bounds exceed the widest corresponding B106 balanced
   remainder caps `97/25` and `213/50`.
3. On the whole `T4` slab the prescribed defect satisfies the coefficient
   Parseval bound `G_coefficient<10^19`. In unnormalized physical `L2` on
   `[0,2pi]^3`, `G_physical<10^20`.

The last item supplies the source-size premise missing from B120 for this one
prescribed defect. Conditional on every other hypothesis of B120's signed
linear source-entry theorem, its endpoint tail consequence becomes

```text
||Q_500000 v(T4)||_2<10^-15487.                          (5)
```

This conditional implication does not promote a nonlinear response theorem.

Most importantly, the bounds for `y` are **not a lower bound on the actual
signed nonlinear remainder**. The nonlinear and linearized signed terms can
cancel `y`. This theorem does not rule out signed cancellations, a
non-diagonal or mode-resolved metric, the true 2D3C-plus-shear center, or any
other center.

It proves no B106 endpoint box, B95 entry, trajectory, continuation,
arbitrary-data regularity, blowup or singularity statement, maximality claim,
or Clay result.

## Frozen inputs

The executable locks this proof and the stable exact dependencies below.
The two B120 hashes are filled only after the independently reviewed B120
packet is frozen; no pre-freeze B120 byte is an accepted dependency.

| artifact | SHA-256 |
| --- | --- |
| `proofs/b96-first-picard-entry-frontier.md` | `c0a6c1efa181a70fa6c168599bdfb730e2a7cff418cb257a9a35339c9a4551d4` |
| `tests/test_b96_first_picard_entry_frontier.py` | `08e9c633b140c68562ee92917704e7bd474fe273b36f8fd630bd8df2b0a8120b` |
| `proofs/b106-intermediate-handoff-frontier.md` | `22630efb5c5fc3ac0f34eb5bb189bbd70fa8b0205f4c099420f3a42cca7ad8ea` |
| `tests/test_b106_intermediate_handoff_frontier.py` | `994a882d079f81a5706fb2ee5ce4a4a1badcf116af1a5bfc1ac699eb77fbb5c6` |
| `proofs/b116-first-picard-defect-support.md` | `eac96beaf6cb8adc5c1e5d337240041ba5c3d78ceef5bcfdd9423d9494dbd266` |
| `tests/test_b116_first_picard_defect_support.py` | `983b1d4bb77d29c5493b0e69dd880f835385a98f1a0ca9f381a21a0da13e370d` |
| `proofs/b120-low-grade-source-entry-ladder.md` | `46ba8bff1612f1b09a53bef73ee4375188509ba8388d4caf37bb8a15373a3bab` |
| `tests/test_b120_low_grade_source_entry_ladder.py` | `06ea8da277ac7ff1e45ab95bdc9049e59cb4d597e7cc6506080df8d175611750` |

The accepted reconnaissance provenance is

```text
/tmp/b120_heat_smoothed_wiener.md
  3aaaa4bdcd4ce3efe1130050daed1711ba20230d5eedd00796bb07845d492d73
/tmp/b120_heat_smoothed_wiener_checker.py
  bc2b707047ed2462a51906c080862004bb1d57b8ca4019fa359ab4cd5f6949d1.
```

The permanent executable does not import either `/tmp` artifact. It rebuilds
the arithmetic from the locked repository sources.

## 1. Scalar Kato/Wiener coefficient

For a divergence-free Fourier field define

```text
chi^j(v)=sum_(k!=0)|k|^j|v_k|_2.                         (6)
```

Use the ordered advective form `C(v,w)=-P div(v tensor w)`. It satisfies
`C(u,u)=B(u,u)` in B95's rotational convention. Leray contraction,
convolution, and the output derivative give

```text
chi^-1(C(v,w))<=chi^0(v)chi^0(w).                        (7)
```

For a zero-initial correction on `[0,T]`, use

```text
N(w)=max(sup_(0<=t<=T)chi^-1(w(t)),
         integral_0^T chi^1(w(t))dt).                   (8)
```

Modewise heat integration has norm one from
`L1_t chi^-1` to each component of (8). Also

```text
chi^0(w)^2<=chi^-1(w)chi^1(w).                           (9)
```

Consequently the two linearized ordered terms satisfy

```text
integral_0^T chi^-1[C(a,w)+C(w,a)]dt
 <=L(T)N(w),
L(T)=2 sqrt[integral_0^T chi^0(a(t))^2dt].              (10)
```

A positive scalar fixed-point majorant has

```text
p(r)=Y+[L(T)-1]r+C r^2,        Y>=0, C>=0.              (11)
```

If `L>1`, then `p(r)>0` for every `r>0`.  When `L=1`,
`p(r)=Y+C r^2>=0`; `L=1` is degenerate, with equality possible only
when `Y=C=0`, and it does not provide the strict negative margin used
by this argument.  Thus a strict self-map/contraction requires `L<1`.

## 2. Exact heat-only witness

The complete B96 replay finds no D1 rate group at

```text
k*=(6591,2197,0),             |k*|^2=48268090.           (12)
```

Thus `a_k*(t)=exp(-48268090t)H_k*` exactly. Its squared
coefficient magnitude is

```text
2844142236729382973782454276669287715256250
------------------------------------------------.
15835395825780528276922761279529                       (13)
```

The elementary rational inequality `1-exp(-x)>=x/(1+x)` gives

```text
integral_0^T chi^0(a)^2dt
 >=|H_k*|^2 T/(1+2|k*|^2T).                             (14)
```

Therefore the exact lower bounds for `L^2` are

```text
T35:
3981799131421136163295435987337002801358750
-------------------------------------------------,
550876413458859729659559696421703650727

T4:
7792170511587350613102614456628185521250
------------------------------------------------.
1074162405050170574608501665874290657       (15)
```

Exact integer cross multiplication proves that the first fraction exceeds
`(85018/1000)^2` and the second exceeds `(85171/1000)^2`. This proves the
claimed inequalities in (3) without a floating square root.

The same witness cannot be improved by a normalized symmetric
submultiplicative Fourier-algebra weight: `omega(0)<=omega(k)omega(-k)` and
Hermitian symmetry give `omega(k)>=1`. This observation does not apply to a
non-diagonal signed metric.

## 3. Directed exact-kernel response

B116 reconstructs `246460` nonzero symbolic rows on `48828` output modes,
with canonical row digest

```text
c9b7e9e2c0f59518f082996f07f041137b215c4c2c84bafbb801ecece5a8114b.
```

Every row is `gamma t^d exp(-rt)` with `d` in `{0,1,2}`. For
`mu=|k|^2`, `delta=mu-r`, the heat kernel in (4) is enclosed using

```text
J_0=[exp(-rT)-exp(-mu T)]/delta,
J_1=[exp(-rT)(T delta-1)+exp(-mu T)]/delta^2,
J_2={exp(-rT)(T^2 delta^2-2T delta+2)
     -2exp(-mu T)}/delta^3.                              (16)
```

For `delta=0`, `J_d=exp(-mu T)T^(d+1)/(d+1)`. The executable uses
90-digit directed Decimal intervals and orients the `d=0` subtraction before
division. Context-free `Decimal.copy_abs()` preserves all 90 digits before
directed squaring. It aggregates exact complex vector components by spatial
mode before taking magnitudes. Thus it retains every symbolic cancellation,
including `g(0)=0`.

The resulting nonhorizontal Wiener intervals are

```text
T35 lower:
15048.2231172958225580272638423532164252444894877414355110707811598419170477632227757109137
T35 upper:
15048.2231172958225580272638423532164252444894877414355110707811598419170477632227757133656

T4 lower:
12317.8763110399203969721019458444834016220572768055258143293290996246796281250880375867606
T4 upper:
12317.8763110399203969721019458444834016220572768055258143293290996246796281250880375891720. (17)
```

Their complete component-interval digests are

```text
T35 ce8eebdb7baa2e408ae39879ca5d3a069c1e5e86dedb9de0b84821551c5ccb86
T4  0873edc4abb4ad999d67d48593869d5c40364d629e046121f3874f40c0293ab6.
```

At both horizons the largest response mode is `(-338,1690,0)`. Its directed
lower magnitudes are

```text
T35 1694.36120408606493305499548334222725996936139947188219076936982181498618402551965544895294
T4  1460.51424901047936348646572844591169622021115358229361464555880665366844130877774867014050. (18)
```

The exact comparisons with `97/25` and `213/50` prove item 2. They reject a
zero-centered nonnegative `Y+Z(r)<=r` majorant whose `Y` owns (4). They do not
reject a signed fixed point whose remaining terms cancel (4).

## 4. Uniform defect size and conditional B120 consequence

For `0<=t<=T4`, each symbolic row obeys

```text
|gamma t^d exp(-rt)|<=|gamma|_up T4^d.                  (19)
```

Summing the B96 rational square-root ceilings over every B116 row and using
coefficient `L2<=l1` gives

```text
G_coefficient
 <=2652101937744834338.32436404864395811354624704
 <10^19.                                                 (20)
```

The reduced exact bound has digest

```text
dcf72e1b5fc24bc8b4813a10635ae23fd287f8899d8d8d3141475661e77f1822.
```

For unnormalized physical `L2`, Parseval contributes
`sqrt((2pi)^3)`. Since `pi<22/7`, this factor is below `16`; exact rational
comparison gives

```text
G_physical<16 G_coefficient<10^20.                       (21)
```

B120 separately assumes a sufficiently regular zero-initial solution of its
signed linear equation, the exact low-grade support, and all of its energy and
cutoff-ladder hypotheses. Under those hypotheses only, its proved factor
`10^-15507 G_physical` and (21) imply (5). B121 does not assert that the
actual nonlinear correction satisfies the B120 linear equation.

## Executable and truth boundary

The strict, frozen Pydantic-v2 executable reconstructs every source hash,
exact row count and digest, rational witness, directed response interval,
one-mode comparison, uniform source cap, conditional exponent, mathematical
digest, proof phrase, and nonclaim. It rejects missing rows, kernel endpoint
forgeries, cap changes, unconditional-tail promotion, signed-remainder
promotion, another-center exclusion, unknown fields, and mutation of every
material ledger.

The certificate is a no-go for one positive scalar proof architecture. It is
not a negative result about the Navier--Stokes solution.
