# B177 fixed-shape periodic NSE no-go

## Scope

Work on the side-`2pi` torus with the unforced projected equation

```text
u_t=N(u)-nu Lambda u,
N(u)=P(u cross curl u),
Lambda=-Delta,
nu>0.
```

Let `w` be a nonzero real mean-zero divergence-free `H2` field. This note proves a
necessary one-shell condition for a solution of the form

```text
u(t,x)=a(t)w(x-q(t))
```

on a nondegenerate interval, where `a>0` is `C1` and `q` is `C1`. It then uses two
exact Fourier coordinates to show that the B175 stationary-shape root does not meet
that condition.

## Fixed-shape necessity

Translation equivariance and quadratic homogeneity give

```text
u_t=a' w-a q'.grad w,
N(a tau_q w)=a^2 tau_q N(w).
```

Cancel the translation and divide by `a`:

```text
a N(w)-nu Lambda w=(a'/a)w-q'.grad w.                 (1)
```

The amplitude factor multiplying `N(w)` in (1) is essential. Pair (1) with `w` in
kinetic `L2`. Leray projection removes pressure, while periodic incompressibility and
integration by parts give

```text
<w,N(w)>_2=0,
<w,q'.grad w>_2=0.
```

Thus

```text
a'/a=-nu lambda,
lambda=||grad w||_2^2/||w||_2^2>0.                   (2)
```

The strict sign uses `nu>0`, nonzero `w`, and the mean-zero Poincare inequality.
Consequently

```text
a(t)=a(t0) exp(-nu lambda (t-t0)),                    (3)
```

so `a` is not constant. Choose two distinct times. Subtracting (1) at those times,
without assuming that `q'` is constant, gives

```text
N(w)=-b.grad w                                        (4)
```

for a real vector `b`. This is the Euler relative-equilibrium necessity. Substitution
into (1) gives, for a real vector `d=q'-ab`,

```text
nu (Lambda-lambda)w=d.grad w.                         (5)
```

For every Fourier mode,

```text
nu (|k|^2-lambda) w_hat_k=i(d.k) w_hat_k.             (6)
```

If `w_hat_k` is nonzero, the complex scalar multiplying it must vanish. Its real and
imaginary parts give

```text
|k|^2=lambda,
d.k=0.                                                (7)
```

Every occupied mode therefore lies on one Laplacian shell. The argument uses neither
a constant translation speed nor an unprojected pressure equation.

## Exact B175 contradiction

Let the canonical rho32 parameter artifact have exact binary64 dyadics `q_(k,j)` and

```text
Q32=sum_(k,j) q_(k,j)^2,
p_(k,j)=q_(k,j)/sqrt(Q32),
x_(k,j)=sqrt(2)|k|^2 p_(k,j).
```

The factor `2` in

```text
x_(k,j)^2=2|k|^4 q_(k,j)^2/Q32                       (8)
```

is the real Hermitian-coordinate factor. The torus volume cancels from these normalized
X coordinates.

The semantic rho32 lookups are:

| mode | component | shell `|k|^2` | rho32 index | rho12 index | exact raw coordinate |
|---|---:|---:|---:|---:|---:|
| `(1,0,0)` | 0 | 1 | 12816 | 1744 | `-8170148654762897/18014398509481984` |
| `(1,-1,0)` | 2 | 2 | 12566 | 1654 | `-6012134070615551/36028797018963968` |

Direct rational evaluation of (8) gives respectively

```text
0.41138682696819445... > 1/5,
0.22276542080920070... > 1/5.                         (9)
```

The frozen certificate stores the complete reduced fractions and strict margins. It also
reconstructs the B175 radius

```text
r0=3/250000000000,
r0^2=9/62500000000000000000000 < 1/5.                (10)
```

Every normalized X coordinate is a norm-one real functional on `X`. For the B175 root
`w=v32+h`, `||h||X<r0`; hence either selected coordinate could vanish only if its center
square were at most `r0^2`. Equations (9)--(10) rule this out. The actual root has nonzero
coefficients on the distinct shells `1` and `2`, contradicting (7).

## Result and boundary

The B175 root cannot lie on an unforced viscous amplitude-plus-translation fixed-shape NSE
trajectory. The certificate also records the general one-shell and Euler-relative-equilibrium
necessities under the stated hypotheses.

This does not exclude a general NSE trajectory through the root. It does not treat forcing,
`nu=0`, the zero field, or nonzero constant-mean fields. It constructs no stationary NSE
solution and proves neither blowup, NSE regularity, nor the Clay Millennium problem.
