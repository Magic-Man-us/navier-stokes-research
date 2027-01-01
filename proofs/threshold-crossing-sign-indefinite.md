# The threshold-crossing scalar has no universal sign

## Scope

This note gives an exact finite-Fourier family of smooth, real, mean-zero,
divergence-free shapes for which the threshold-crossing scalar takes both
signs.  The nonlinearity and every generated Fourier mode are reconstructed
from first principles with rational Gaussian arithmetic.  Thus no universal
inequality `C(v)>=0` or `C(v)<=0` holds on the smooth positive-stretching
domain.

This is a statewise sign result.  No trajectory, continuation, or regularity conclusion is made,
and nothing here is a claim about the Navier--Stokes Millennium problem.

## Differential identity

Work on the periodic cube `Q=(R/2pi Z)^3`, whose volume is `V=(2pi)^3`, and use

```text
(f,g)_E = integral_Q curl(f).curl(g)
        = V sum_k |k|^2 conjugate(f_hat(k)).g_hat(k).       (1)
```

Let `Lambda=-Delta` and write the projected Euler nonlinearity as

```text
N(v)=P(v cross curl(v)).                                    (2)
```

On the normalized enstrophy sphere `(v,v)_E=1`, define

```text
S=(v,N(v))_E>0,       D=(v,Lambda v)_E,
H=log(S/D),           Z=N(v)/S-Lambda v/D,
C(v)=DH(v)[Z].                                             (3)
```

For a smooth direction `h`, quadratic homogeneity and self-adjointness give

```text
DS[h]=(h,N)_E+(v,N'_v[h])_E,
DD[h]=2(h,Lambda v)_E.                                     (4)
```

Introduce the complete-support ray coefficients

```text
q4=(N,N)_E+(v,N'_v[N])_E,
q3=-2(N,Lambda v)_E
   -(v,N'_v[Lambda v]+Lambda N)_E,
q2=(Lambda v,Lambda v)_E+(v,Lambda^2 v)_E.                 (5)
```

The identities

```text
DS[N]=q4,
q3=-DS[Lambda v]-2(N,Lambda v)_E,
q2=2(Lambda v,Lambda v)_E                                 (6)
```

follow immediately from (4)--(5).  Evaluating `D log(S/D)` on `Z` and using
(6) therefore yields

```text
C(v)=DS[Z]/S-DD[Z]/D
    =q4/S^2 + q3/(S D) + q2/D^2.                          (7)
```

The positive last term in (7) does not control the other two terms.

## A rank-three Hermitian family

For real `delta!=0`, set

```text
a=( 1, 0,0),     w_hat(a)=(       0, -2+3i,  2-2i),
b=( 0, 1,0),     w_hat(b)=(    1+2i,      0,     2i),
c=(-1,-1,0),     w_hat(c)=(   -2+3i,   2-3i, -1+3i),
r=( 0, 0,1),     w_hat(r)=(   delta,      0,      0),       (8)

w_hat(-k)=conjugate(w_hat(k)),
```

with all other coefficients zero.  Each displayed coefficient is orthogonal
to its wavevector.  Hermitian symmetry makes `w_delta` real, absence of the
zero mode makes it mean-zero, and `det[a,b,r]=1` proves that its Fourier support
has rank three.  It is therefore a smooth admissible Navier--Stokes initial
shape with genuinely three-dimensional Fourier dependence.

Put `x=delta^2`.  The exact per-volume enstrophy norm is

```text
h_delta=(w_delta,w_delta)_E/V=204+2x.                       (9)
```

Hence

```text
v_delta=w_delta/sqrt(V h_delta)                             (10)
```

is normalized as in (3).  In particular, normalization introduces no sign
choice.

## Complete exact reconstruction

For Fourier fields `f,g`, the regression constructs the operators literally as

```text
curl(f)_hat(k)=i k cross f_hat(k),

B(f,g)_hat(k)=P_k sum_(p+q=k) f_hat(p) cross [i q cross g_hat(q)],

N(f)=B(f,f),
N'_f[g]=B(g,f)+B(f,g),

P_k z=z-k(k.z)/|k|^2                                      (11)
```

for every generated `k`; no projection back to the occupied support occurs.
The resulting exact sums, divided by `V`, are

| quantity | exact value |
|---|---:|
| `(w,w)_E` | `204+2x` |
| `(w,N)_E` | `4` |
| `(w,Lambda w)_E` | `348+2x` |
| `(N,Lambda w)_E` | `12` |
| `(N,N)_E` | `2888+528x` |
| `(w,N'_w[N])_E` | `-14584/5-316x` |
| `(w,N'_w[Lambda w]+Lambda N)_E` | `16` |
| `(Lambda w,Lambda w)_E` | `636+2x` |
| `(w,Lambda^2 w)_E` | `636+2x` |

All entries in the table mean the displayed inner product divided by `V`.
Substitution into (5) gives

```text
S(w)/V=4,
D(w)/V=348+2x,
q4(w)/V=-144/5+212x,
q3(w)/V=-40,
q2(w)/V=1272+4x.                                           (12)
```

In particular,

```text
S(v_delta)=4/[sqrt(V) h_delta^(3/2)]>0.                    (13)
```

The homogeneities of `S,D,q4,q3,q2` are respectively
`3,2,4,3,2`.  Applying (7) to the normalized field (10) cancels the volume and
gives

```text
C(v_delta)
  =h_delta{(-144/5+212x)/16
            -40/[4(348+2x)]
            +(1272+4x)/(348+2x)^2}

  =(x+102) P(x)/[10(x+174)^2],                             (14)

P(x)=265x^3+92184x^2+8010532x-1100976.                    (15)
```

For `x>=0`,

```text
P'(x)=795x^2+184368x+8010532>0.                            (16)
```

Thus there is exactly one nonnegative sign transition.  Two rational members
of the rank-three family lie on opposite sides:

```text
delta=1/3:
P(1/9)=-152928491/729,
C(v_(1/3))=-140541283229/1988946090 < 0;

delta=1/2:
P(1/4)=58075049/64,
C(v_(1/2))=23752695041/77729440 > 0.                       (17)
```

Both examples are smooth genuine divergence-free periodic data with `S>0` and
rank-three Fourier support.  Equation (17), rather than sampling, proves that
the threshold-crossing scalar is sign-indefinite.

## Reproducibility boundary

The exact regression
[test_threshold_crossing_sign_indefinite.py](../tests/test_threshold_crossing_sign_indefinite.py)
implements (11) using only `fractions.Fraction`, reconstructs all nine rows in
the table, checks the complete 24-mode support of `N(w_delta)`, and derives
(12)--(17).  Floating-point spectral calculations are unnecessary for the
certificate.
