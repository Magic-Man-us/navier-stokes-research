# B182 design and hostile review: a kinetically compatible algebraic contact

## Decision

“One-peak” is only a construction label: one periodized Euclidean packet per
fundamental cell. B182 does not prove a unique spatial maximum. Its primitive
Fourier coefficient excludes nontrivial isotropic integer replication
`T_nU(x)=U(nx)` and nothing stronger.

B182 has two exact layers. First, a compactly supported positive-stretching
profile and critical scaling give a zero-image-error existence theorem for
`Xi_D>1`. Second, an explicit periodized Gaussian at `lambda=10^7` passes the
stronger kinetic-energy gate and defines a static algebraic `F=0` state/reference
pair. The packet does not construct a preimage, trajectory, or first contact.

The verdict is

```text
EXACT_ONE_PEAK_PERIODIZED_GAUSSIAN_KINETICALLY_COMPATIBLE_ALGEBRAIC_CONTACT_ONLY
```

## Load-bearing zero-error core

The sealed compact-profile proof gives a real divergence-free
`W in C_c^infinity(R3;R3)` with

```text
E(W)=e>0,  S(W)=s>0,  D(W)=d>0,
supp W subset B(0,R_supp).
```

Place the rescaled field

```text
V_lambda(x)=lambda^(1/2)W(lambda(x-x0))
```

inside a single flat torus chart. For `lambda>R_supp/pi`, extension by zero is
smooth and periodic with no cutoff or image error. The sealed critical-scaling
proof gives

```text
E(V_lambda)=e,
D(V_lambda)=lambda^2 d,
S(V_lambda)=lambda^(3/2)s.
```

At the positive-production ray optimum,

```text
Xi_D=lambda^2 pi^4 s^4/(64 e^4 d^2).
```

Thus

```text
lambda>max(R_supp/pi,8e^2d/(pi^2s^2))
```

implies `Xi_D>1` exactly. This theorem survives independently of every
periodized-Gaussian tail estimate below.

## Explicit witness and normalization

On `R3`, set

```text
A(x,y,z)=-(0,x^3z^2,x^3y^3z^2)exp(-(x^2+y^2+z^2)),
W=curl A.
```

For `lambda=10000000` and any torus center `x0`, define

```text
A_lambda(x)=lambda^(-1/2) sum_(m in Z3)
             A(lambda(x-x0+2pi m)),
V_lambda=curl A_lambda.
```

Gaussian decay makes all differentiated image series absolutely and locally
uniformly convergent. Hence `V_lambda` is real, smooth, periodic,
divergence-free, and mean zero.

The physical pairing is the raw torus integral. If `V_T=(2pi)^3`, raw Fourier
coefficients are

```text
hat f_k=V_T^(-1) integral_T3 f(x)exp(-ikx)dx,
```

whereas B181 uses unitary coefficients `f_k=sqrt(V_T)hat f_k`. Parseval then
reproduces the same physical integral, so the unfolded Euclidean moments have
no hidden `(2pi)^(-3)` factor.

## Exact Euclidean calculus

A local exact polynomial algebra represents `P exp(-a|x|^2)` over `Fraction`
and differentiates it as

```text
partial_i(P exp(-a|x|^2))
=(partial_i P-2a x_iP)exp(-a|x|^2).
```

Even monomials are integrated using

```text
int_R t^(2j)exp(-a t^2)dt/sqrt(pi/a)
=(2j-1)!!/(2a)^j.
```

The exact invariants are

```text
h0=(1/2)int_R3|W|^2
  =8013/65536 (pi/2)^(3/2),
e0=(1/2)int_R3|curl W|^2
  =87129/65536 (pi/2)^(3/2),
d0=int_R3|grad curl W|^2
  =1316919/32768 (pi/2)^(3/2),
s0=int_R3 omega_i partial_i W_j omega_j
  =185/7776 (pi/3)^(3/2)>0.
```

Independent coefficient scans give

```text
|W|coeff,1=19<40,                 degree 9,
|omega|coeff,1=146<880,           degree 10,
|grad omega|coeff,1=1870<31680,   degree 11,
|grad W|coeff,1=236<1320,         degree 10.
```

## Infinite image-tail design

For a quadratic pairing, fix one image index and put `h=n-m`. Exact unfolding
is

```text
lambda^(-3) sum_(h in Z3)
int_R3 P(y)P(y+2pi lambda h)dy.
```

After `z=y+pi lambda h`, the Gaussian penalty is
`exp(-|2pi lambda h|^2/2)`. For stretching, fix one of three image indices and
put `p=n-m`, `q=l-m`. The double-sum penalty is

```text
exp[-(|2pi lambda p|^2+|2pi lambda q|^2
      +|2pi lambda(p-q)|^2)/3].
```

The zero difference indices are the Euclidean main terms. With max-norm shell
index `j>=1`, use

```text
N2(j)=24j^2+2<=26j^2,
N3(j)=(2j+1)^6-(2j-1)^6<=729j^6,
3<pi<4.
```

The resulting penalties are `exp(-18lambda^2j^2)` and
`exp(-12lambda^2j^2)`. Rational normalized Gaussian moments bound every
shifted polynomial factor. The order-40 exponential series gives

```text
j^K exp(-Tj^2)<=40! j^(-(80-K))/T^40.
```

The remaining negative shell powers are summed by the correctly oriented
integral test

```text
sum_(j>=1)j^(-p)<=p/(p-1),  p>1.
```

No inversion of `j^K<=2^(K(j-1))` is used. The independent tests explicitly
reject that reversed-reciprocal mistake.

The four exact rational relative tails are below `1/100`, giving two-sided
enclosures

```text
99 lambda^(-2)h0/100 <=H_lambda<=101 lambda^(-2)h0/100,
99 e0/100             <=E_lambda<=101 e0/100,
99 lambda^2d0/100     <=D_lambda<=101 lambda^2d0/100,
99 lambda^(3/2)s0/100 <=S_lambda<=101 lambda^(3/2)s0/100.
```

Both sides are retained because the upper bound on `Theta` needs the upper
stretching and lower enstrophy/dissipation bounds.

## Strong scalar gates

Exact simplification gives

```text
q_D=177009501798029142866914181120000
    /254051444187062923611805981900241552808587289,
q_H=177009501798029142866914181120000
    /353142848046167144634886775570590434067623363.
```

Using `pi>3`, `lambda^2=10^14`, and the two-sided tails,

```text
Xi_D>=3q_D 10^14(99/100)^4/(101/100)^6>1,
Xi_H>=3q_H 10^14(99/100)^4/(101/100)^6>136.
```

The same arithmetic with `3<pi<4` proves

```text
10^(-14)<Theta(V_lambda)<1.
```

For `g(z)=(1+z)exp(-z)`, there is therefore a unique `z_*>0` with
`g(z_*)=Theta`. Since

```text
g(100)<101*20!/100^20<10^(-14)<Theta,
```

strict monotonicity gives `z_*<100`.

At `u_*=c_theta V_lambda`, define `E_ref=E_*exp(-z_*)`. Then

```text
F/C0=Theta exp(z_*)-(1+z_*)=0,
E_ref/H(u_*)=Xi_H/(1+z_*)>136/101>1.
```

This is exact static algebraic contact and compatibility with the actual
kinetic-energy budget. It is not a semigroup reachability theorem.

## Primitive Fourier mode

At `k=(1,0,0)` and `xi=1/lambda`, the second transformed potential component
is a nonzero imaginary multiple of

```text
xi(6-xi^2)exp(-xi^2/4).
```

The gate `0<lambda^(-2)<6` proves nonvanishing. Consequently the third
component of `hat V_lambda(1,0,0)=ik cross hat A_lambda(k)` is nonzero. A
nontrivial isotropic replication `T_nU(x)=U(nx)` would have support in `nZ3`
for some `n>=2`, so this primitive mode excludes that mechanism only. It does
not exclude anisotropic replication in only the `y` or `z` directions.

## Behavior and hostile-test matrix

| Behavior | Risk | Independent evidence |
|---|---:|---|
| Exact curls and four Euclidean moments | high | separate polynomial algebra and hard-coded fractions |
| Infinite quadratic/cubic tails | high | independent shell, moment, exponential, and integral-test arithmetic |
| `Xi_D`, `Xi_H`, and `Theta` | high | independent `Fraction` identities and inequalities |
| Implicit root and kinetic contact | high | hard-coded `g(100)` bound and exact quotient chain |
| Primitive Fourier coefficient | medium | analytic nonzero factor and primitive-support implication |
| B181 provenance | high | local strict replay, dependency bytes, summary artifact rehash |
| Runtime provenance | high | literal fresh `python -B -m ... build` observer |
| JSON integrity | high | raw independent resigning and intended boundary locations |
| Scope restraint | high | all trajectory, first-contact, regularity, and Clay flags false |

## Hostile review disposition

- The theorem has a compact-support zero-error core before the concrete
  Gaussian witness.
- Numerical quadrature is absent from every decisive step.
- No finite image cutoff appears; the entire lattice tail is bounded.
- The image-tail argument keeps negative shell powers and uses the integral
  test in the correct direction.
- The certificate exposes two-sided `H`, `E`, `D`, and `S` enclosures.
- B181 implementation classes are not imported; local strict schemas replay
  its sealed certificate and summary.
- `F=0` is static algebra, not a claimed trajectory or first crossing.
- No `DlogTheta` or `F'` sign is asserted.
- No continuation, blowup, Navier--Stokes regularity, or Clay conclusion is
  promoted.
