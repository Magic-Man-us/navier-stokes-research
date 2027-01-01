# B146 first finite omitted-response allowance preflight

Date: 2026-08-30
Status: analytic preflight; exact executable constants not yet sealed

## Purpose

B145 exposes the concrete no-cancellation gate

```text
E_linear+E_nonlinear
<1145512.18971040524395068684682528631767339233044199579546057011033376901638283775085761667.
```

This note records the first finite allowance found for all omitted linear
chains and a radius-conditional allowance for the nonlinear response. They
are theorem-valid candidate bounds once their input constants are replayed,
but those exact constants still need an executable rational certificate and
independent review before promotion to a proof.

## Wiener half-kernel bound

Use the coefficient Wiener norms

```text
||u||_W=sum_k |u_k|,
||u||_W-1=sum_(k nonzero) |u_k|/|k|.
```

The rotational nonlinearity and heat flow give

```text
||Q(x,y)||_W-1 <= ||x||_W ||y||_W,
||exp(r Delta)||_(W-1 -> W) <= (2 e r)^(-1/2).
```

For the exact B96 center `a=H+D1`, rowwise use of the B143 divided-difference
bound gives the candidate exact rational upper sum

```text
C_* =
168435379475678380339275996629895566355256716505156680804125146242315631976357421604678140435683161711345788303001697430752978932724225310170121354948520355506145323079448729263
/
16583330193321217134484708332630765807383017922146174218600365835773154170908533612267375101957237218713021796703342767624902034945084388243642729696723213925000000000000
<10156910.
```

The fraction-text digest reported by the preflight is
`c531e7845258673b6ad2f6a1454f18c2075afefee728657b9828c01dbe711706`.
All 630 `D1` groups satisfy `max(mu,r)>2500000`, so
`min(T4,1/max(mu,r))=1/max(mu,r)` for this sum.

Let

```text
Cbar=10156910,
kappa=Cbar sqrt(2/e),
q_*=C_* sqrt(2 pi T4/e),
qbar=Cbar sqrt(2 pi T4/e).
```

Ordered half-kernel simplices then give, for every `n>=1`,

```text
||L^n|| <= q_*^n/Gamma(n/2+1)
         < qbar^n/Gamma(n/2+1).
```

At `n=0` the two sides are equal to one, so the strict comparison would be
false. The omitted-tail application begins at `n=3` and is unaffected.

Using `pi<22/7` and `e>19/7` yields

```text
qbar^2 < (44/19) Cbar^2 T4
       = 11347910282291/118750
       < 9776^2.
```

## Complete linear allowance

If `D0` bounds `y0` in `C([0,T4];W)`, then the entire omitted linear prefix
after B145 is finite without requiring `q_*<1`:

```text
||sum_(n>=3) y_n||_CW
 <= D0 sum_(n>=3) q_*^n/Gamma(n/2+1).
```

The preflight exact source replay gives `D0<1.44e15`, hence the coarse closed
bound

```text
||sum_(n>=3) y_n||_CW < 2(1.44e15) exp(9776^2).
```

Once `C_*` and `D0` are replayed, this is finite and analytically
unconditional for the sealed center/source pair, but it is larger than the
B145 margin by tens of millions of decimal orders.

## Conditional nonlinear allowance

For the causal inverse `S=(I-L)^(-1)K`, the same half-order convolution gives

```text
||S|| <= [E_(1/2)(q_*)-1]/(2 C_*),
E_(1/2)(q_*)=sum_(n>=0) q_*^n/Gamma(n/2+1).
```

The denominator cannot simply be replaced downward. Instead expand the
operator cap term by term with `c=sqrt(2 pi T4/e)`:

```text
S(C)=sum_(m>=1) C^(m-1)c^m/[2 Gamma(m/2+1)].
```

Every term is nondecreasing in `C`. Using `C_*<Cbar` and `Cbar c<9776`
therefore gives the justified ceiling-only version

```text
Sbar=[E_(1/2)(9776)-1]/20313820.
```

Therefore any independently certified path radius `||w||_CW<=R` gives

```text
||S Q(w,w)||_CW <= Sbar R^2.
```

If only a B119 graph radius is available and `||w||_W<8||w||_X`, the right
side becomes `64 Sbar R_X^2`.

For a source-containing Schur core, such as word radius at least four and
vertical cutoff at least four, `f_T=0`, `t0=0`, and the coordinate projections
are Wiener contractions. Under that hypothesis, B144's normalized
half-kernel convention has the explicit constants

```text
a=b=kappa sqrt(pi) F(qbar),
D<=D0 E_(1/2)(qbar),
F(qbar)=1+sqrt(pi) qbar E_(1/2)(qbar),
ab T4=qbar^2 F(qbar)^2.
```

Thus B144's factorial remainder is computable, but even larger numerically.

## Exact resource failure of the unsigned rectangular split

For the literal B133 rectangular core
`C={ell<=R_h, |m|<=M}`, the diagonal tail estimate with the simple ceiling is

```text
beta_T=2 Cbar/K,
K=min(sqrt(2197/200)(R_h+1), M+1).
```

The smallest integer cutoffs making this ceiling satisfy the strict condition
`beta_T<1` are

```text
R_h=6129027,
M=20313820.
```

The B133 inclusion `ell(a,b)<=10(|a|+|b|)` gives at least
`floor(R_h/10)=612902` full horizontal diamonds inside this core. Including
the vertical grades, materializing the corresponding full rectangular Fourier
array has at least `30523503984177468333` scalar sites. One binary64 scalar per
site would need about 244.188 exabytes, roughly 1.7767 billion times 128 GiB.
This is a resource impossibility for materializing the naive absolute B133
rectangle, not a statement about applying the same projection sparsely or
matrix-free, or about a signed sparse core.

## Coefficient-specific nonlinear gate

At one Fourier mode, Cauchy--Schwarz gives

```text
|Q(w,w)_k| <= |k| ||w||_2^2,
|KQ(w,w)_k(T4)| <= sup_t ||w(t)||_2^2/|k|.
```

For `k0`, `|k0|^2=2970344` and `|k0|>1723`. The preflight reports exact
outward bounds `||U0||_2<868277` and `sup||a||_2<4074712`. Leray energy plus
the triangle inequality then gives `sup||w||_2<4942989` and

```text
|KQ(w,w)_k0(T4)|
 <24433140254121/1723
 ~=1.418058053e10.
```

Even this coefficient-specific energy bound is about 12,379 times too large.
Using `|k0|>1723`, a sufficient condition for this raw nonlinear majorant to
lie below the B145 margin is an independently certified correction radius
below approximately `44426.54`. Using the exact
`|k0|=sqrt(2970344)` raises that scalar-majorant threshold to approximately
`44432.58`. Neither condition is necessary: convolution cancellation could
make the actual coefficient smaller at a larger radius. The full linearized
nonlinear response requires more.

## Route decision

The omitted terms are finite, but the present global absolute constants erase
the signed scale needed at `k0`. B146 should build an executable,
coefficient-specific, time-resolved portal certificate around a small signed
core. Repeating these global constants or materializing this literal
rectangular core cannot close the B145 endpoint gate at available resources;
this calculation does not exclude every unsigned time-resolved,
grade-resolved, nonrectangular, sparse, or matrix-free construction.

## Required promotion checks

Before any statement here becomes a sealed theorem:

1. reconstruct the exact `C_*`, `D0`, `L2` center, and launch bounds from the
   sealed B96/B116 rows;
2. source-lock the bound implementation and every dependency;
3. verify all rational inequalities by exact cross multiplication;
4. independently review the half-kernel normalization and the factor of two
   in `DN(a)`;
5. test the resource-count formulas and minimum integer cutoffs; and
6. keep the truth ledger false for B106 entry, strong/mild existence and
   uniqueness through `T4`, B95 entry, global regularity, and a Clay solution.

Global Leray--Hopf weak existence is standard and is not the missing claim in
item 6. The unresolved endpoint claim is a strong or mild trajectory in the
B106 path space through `T4`.
