# Smooth flat-top flux and the commutator frontier

## Exact scope

This note separates two superficially similar multiplier choices. A smooth radial low-pass profile
that is not exactly constant at low frequency can have a leading order `q^(-2)` flux. A real
flat-top profile instead has an exact commutator cancellation and satisfies a uniform bounded-`D`
estimate of order `q^(-7/2)`. The finite-support counterexample, the commutator estimate, the
adaptive-gap consequence, and the sparse-triad calculation below are exact.

The suggested dense-annulus saturation mechanism is **not sealed here**. In particular, this note
does not assert that `q^(-7/2)` is the optimal exponent.

All exact statements are for smooth, real, mean-zero, divergence-free fields on the fixed periodic
three-torus, with the repository's per-volume Fourier normalization. Write

```text
Lambda=-P_Leray Delta,                 ||Lambda^(1/2)v||_2=1,
K=(1/2)||v||_2^2,                     D=||Lambda v||_2^2,
S=(Lambda v,N(v))_2>0.
```

The repository convention is

```text
N(v)=P_Leray(v cross curl v)=-P_Leray((v dot grad)v).
```

Changing the sign convention for `N` changes every displayed flux sign but none of the estimates.
No weak chain rule, Galerkin-uniform persistence statement, or moving-multiplier theorem is proved.
The result does not prove a continuation criterion and does not solve Navier--Stokes regularity.

## Weighted kinetic flux

Let `a:[0,infinity)->R` be a real radial profile and define the self-adjoint Fourier multiplier

```text
(a_q v)_hat(k)=a(|k|/q) v_hat(k),             q>0.
```

Its kinetic energy and nonlinear flux are

```text
K_(a,q)=(1/2)(a_qv,v)_2,
Phi_(a,q)=(a_qv,N(v))_2.                                    (1)
```

For a nonnegative profile, `K_(a,q)` is a genuine weighted kinetic energy. The flux estimate itself
only needs a real bounded profile.

## Smoothness without a flat top fails

Let a finite Fourier field `v` have `S>0`. Suppose that for some `epsilon,c>0` and
`a_0>c epsilon^2`,

```text
a(s)=a_0-cs^2,                       0<=s<=epsilon.           (2)
```

The profile can be continued smoothly, nonnegatively, and compactly to a low pass outside this
interval. If

```text
q >= max{|k|:v_hat(k)!=0}/epsilon,
```

then on the complete support of `v`,

```text
a_q=a_0 I-c Lambda/q^2.
```

Euler energy cancellation `(v,N(v))_2=0` therefore gives the exact identity

```text
boxed:
Phi_(a,q)=-c S/q^2.                                         (3)
```

This is not an asymptotic expansion. It is an exact finite-support equality. The rational witness
used by the regression is the four-representative clean-edge field from B13. Direct convolution
gives

```text
(v,N(v))_2=0,                 S=(Lambda v,N(v))_2=2.
```

For `c=3/5`, `epsilon=1/2`, and `q=6`, its largest occupied squared wavenumber is `4` and (3) is
exactly

```text
Phi_(a,6)=-1/30.                                             (4)
```

Thus `C^infinity` radial smoothness by itself does not reproduce B29's sharp-projector `q^(-3)`
bound. A Gaussian has the same non-flat quadratic leading jet, so its fixed-field leading term is
order `q^(-2)`, although (3) is exact only under (2). For a merely radial `C^1` profile whose first
nonconstant jet is linear, a fixed finite field can produce order `q^(-1)` whenever the
corresponding `|grad|`-weighted nonlinear pairing is nonzero. These witnesses show that nonzero
linear and quadratic low-frequency jets are incompatible with the desired estimate. The theorem
below uses an exact flat passband as a sufficient hypothesis; it does not exclude every flatter
nonconstant profile.

## Exact commutator identity

Put

```text
b(u,w,z)=((u dot grad)w,z)_2.
```

For divergence-free `u`, integration by parts gives `b(u,w,z)=-b(u,z,w)`. Since
`Phi_(a,q)=-b(v,v,a_qv)`, subtracting the skew partner gives

```text
2 Phi_(a,q)
 =b(v,a_qv,v)-b(v,v,a_qv)
 =(v,[(v dot grad),a_q]v)_2.                                (5)
```

With `ell+m=k`, the same identity is the exact Fourier sum

```text
2 Phi_(a,q)
 =-Re sum_(ell+m=k)
      i (v_hat(ell) dot m)
        [a(|k|/q)-a(|m|/q)]
        (v_hat(m) dot conjugate(v_hat(k))).                  (6)
```

The overall minus sign in (6) comes from `N=-P_Leray(v dot grad v)`. Formula (6) retains both
orientations of every interaction. Replacing its symbol difference by either symbol separately
loses the cancellation.

## Flat-top hypotheses

Assume from now on that

```text
a in W^(1,infinity)([0,infinity)),
a(s)=a_0             for 0<=s<=rho,
a(s)=a_infinity      for s>=beta,                            (7)
```

where `0<rho<beta<infinity`. Define

```text
M=||a-a_0||_infinity,              L=||a'||_infinity,
c=rho/3,                           r=cq.                     (8)
```

The proof below uses the compact-transition form because it gives a clean explicit constant.
Assume `r>=1`.

Fix constants `C_F,C_6` in the repository normalization such that

```text
[sum_(0<|j|<=R)|j|^(-2)]^(1/2) <= C_F R^(1/2),       R>=1,
||f||_L6 <= C_6 ||Lambda^(1/2)f||_2.                       (9)
```

## Uniform flat-top theorem

Under (7)--(9), every unit-enstrophy field satisfies

```text
boxed:
|Phi_(a,q)| <= C_a D^(3/2) q^(-7/2),                       (10)

C_a
 :=c^(-7/2){
      C_F[M+(beta+c)L/2]+M C_6^(3/2)
    }.                                                       (11)
```

### Support split

Subtracting the harmless constant `a_0` does not change the flux. Let

```text
m_q=a_q-a_0I,                 ell=P_rv,                 g=Q_rv.
```

Because `r=rho q/3`, one has `m_q ell=0`. Moreover, two modes in `ell` sum to a mode of length at
most `2rho q/3`, where `m_q` is still zero. Hence

```text
b(ell,ell,m_qg)=0.                                           (12)
```

Consequently, up to the immaterial `N` sign,

```text
Phi_(a,q)
 =b(ell,g,m_qg)+b(g,ell,m_qg)+b(g,g,m_qg).                  (13)
```

The split is only a proof device. The observed multiplier remains the smooth fixed `a_q`; no
moving sharp projector has been introduced into (1).

### Low-advector commutator

Skew symmetry in the last two slots gives

```text
2b(ell,g,m_qg)=b(ell,g,m_qg)-b(ell,m_qg,g).                 (14)
```

For a Fourier interaction `ell_mode+m=k`, its multiplier difference obeys

```text
|a(|k|/q)-a(|m|/q)| <= L |ell_mode|/q.                      (15)
```

If this difference is nonzero, the interval between `|m|/q` and `|k|/q` meets `[rho,beta]`.
Because `|ell_mode|<=cq`, the differentiated frequency also satisfies

```text
|m| <= (beta+c)q.                                           (16)
```

Thus the derivative in `b` cancels the `q^(-1)` from (15), but leaves one derivative on the low
factor. For each fixed low mode, Fourier Cauchy--Schwarz gives

```text
sum_m |g_hat(m)| |g_hat(m+ell_mode)| <= ||g||_2^2.
```

Using (9) and `D=sum_k |k|^4|v_hat(k)|^2`,

```text
sum_(0<|ell_mode|<=r)|ell_mode| |v_hat(ell_mode)|
 <=C_F r^(1/2)D^(1/2),

||g||_2<=r^(-2)D^(1/2).                                    (17)
```

Equations (14)--(17) prove

```text
|b(ell,g,m_qg)|
 <=[(beta+c)L/2] C_F r^(-7/2)D^(3/2).                       (18)
```

### Remaining interactions

The same Fourier count and high-frequency tails give

```text
||grad ell||_infinity <=C_F r^(1/2)D^(1/2),
||g||_2               <=r^(-2)D^(1/2),
||grad g||_2          <=r^(-1)D^(1/2),
||g||_L6              <=C_6 r^(-1)D^(1/2),
||m_qg||_2            <=M r^(-2)D^(1/2),
||m_qg||_L3           <=M C_6^(1/2)r^(-3/2)D^(1/2).         (19)
```

The last line follows by interpolating `L^2` and `L^6`; a Fourier multiplier theorem on `L^3` is
not being assumed. Therefore

```text
|b(g,ell,m_qg)| <=M C_F r^(-7/2)D^(3/2),
|b(g,g,m_qg)|   <=M C_6^(3/2)r^(-7/2)D^(3/2).               (20)
```

Adding (18) and (20), then substituting `r=cq`, proves (10)--(11).

The estimate gains one half-power over B29's order-`q^(-3)` sharp-projector term at fixed bounded
`D`; it does not gain a full inverse power. The proof-level obstruction is the interaction in
(18): the commutator supplies `|ell_mode|/q`, the differentiated transition frequency is order
`q`, and the uniform bounded-`H^2` Fourier count costs `r^(1/2)`. Comparable-frequency transition
interactions therefore stop this argument at `q^(-7/2)`.

When `q>=D^(1/2)`,

```text
D^(3/2)q^(-7/2)
 =D^(5/4)q^(-3)[D^(1/4)q^(-1/2)]
 <=D^(5/4)q^(-3).                                          (21)
```

Thus the flat-top result is uniformly compatible with the adaptive B29 regime.

## Improved adaptive gap

Now impose the additional energy-weight assumptions

```text
a_0=1,                         0<=a(s)<=1,
H=||1-a||_infinity.                                           (22)
```

For a fixed multiplier `a_q`, define

```text
L_(a,q)=(a_qv,Lambda v)_2,
delta_(a,q)=2K_(a,q)-Phi_(a,q)/S,
Gamma_(a,q)=D delta_(a,q).                                  (23)
```

The B29 fixed-coordinate calculation applies verbatim because `a_q` is self-adjoint and commutes
with `Lambda`:

```text
(K_(a,q))_theta
 =-L_(a,q)+2D K_(a,q)-(Dz/3)delta_(a,q),

R_(a,q)
 :=2D K_(a,q)-L_(a,q)-(K_(a,q))_theta
 =(z/3)Gamma_(a,q).                                         (24)
```

Assume the scale-critical stretching floor

```text
sigma=S/D^(3/4)>=sigma_0>0                                  (25)
```

and choose a fixed, upward-rounded cutoff satisfying

```text
q>=eta D^(1/2),                  eta>=1.                     (26)
```

Since `1-a_q` vanishes below `rho q`, unit enstrophy gives

```text
2D K_(a,q)
 >=1-H D/(rho^2q^2)
 >=1-H/(rho^2eta^2).                                        (27)
```

Equations (10), (25), and (26) give

```text
D |Phi_(a,q)|/S <=C_a/(sigma_0 eta^(7/2)).                  (28)
```

Therefore

```text
boxed:
Gamma_(a,q)>=gamma_(a,eta),

gamma_(a,eta)
 :=1-H/(rho^2eta^2)-C_a/(sigma_0eta^(7/2)).                 (29)
```

For the illustrative algebraic ledger `rho=H=sigma_0=1`, `eta=4`, and `C_a=2`,

```text
gamma_(a,eta)=1-1/16-2/128=59/64.                           (30)
```

If `gamma_(a,eta)>0` and the separate centered-rate record

```text
D^(1/4)|R_(a,q)|<=R_0                                      (31)
```

holds, (24) and the exact physical factorization from B29 imply

```text
c_phys<=nu R_0/(sigma_0 gamma_(a,eta)).                     (32)
```

This is an improved conditional gap: the sharp-projector order-`eta^(-3)` flux error is replaced
by the flat-top order-`eta^(-7/2)` error. It does not create or estimate the record (31). The
cutoff must be frozen before differentiation; selecting it afterward does not turn (24) into a
moving-multiplier identity.

## Why the B29 sparse family is not decisive

For comparison, use the exact B29 modes

```text
p=(0,1,0),                 k=(n,0,0),                 r=(n,-1,0)
```

and the rational flat-top profile

```text
a_*(s)=1                         for 0<=s<=1,
a_*(s)=(4-s^2)/3                for 1<s<2,
a_*(s)=0                         for s>=2.                    (33)
```

This profile lies in `W^(1,infinity)`, with `rho=1`, `beta=2`, `M=1`, and `L=4/3`. At `q=n`,

```text
a_*(|p|/n)=a_*(|k|/n)=1,
a_*(|r|/n)=1-1/(3n^2).                                    (34)
```

The three exact repository nonlinear energy transfers are

```text
E_p=2/n^5,              E_k=-2/n^3,
E_r=2(n^2-1)/n^5,       E_p+E_k+E_r=0.                     (35)
```

Consequently

```text
Phi_(a_*,n)^raw
 =-2(n^2-1)/(3n^7),                                      (36)
```

which has order `n^(-5)`. Unit-enstrophy normalization multiplies (36) by the same bounded cubic
normalization factor as in B29 and does not change that exponent. The sparse family therefore
gains two powers under this flat-top profile, but it cannot prove a uniform improvement beyond
(10).

## Unsealed annular frontier

The natural candidate for testing sharpness of (10) is a dense packet containing order `q^3`
transition-annulus modes with coefficient size `q^(-7/2)`. Its `H^2` norm is order one, its `H^1`
norm tends to zero, and the order-`q^6` convolution count is formally compatible with flux size
`q^(-7/2)`. Adding an orthogonal low mode would restore unit enstrophy.

That continuum-to-lattice construction, its nonzero polarization integral, all base-packet cross
interactions, and its normalization error are not sealed here. Until an exact finite lattice
reconstruction verifies those points, (10) is a universal upper bound rather than a sharpness
theorem.

Finally, neither (10) nor (29) supplies time persistence, a weakly stable history observable, or
the centered-rate record (31). Those remain separate analytic obligations.
