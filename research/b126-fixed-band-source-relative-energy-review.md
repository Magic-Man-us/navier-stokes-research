# B126 permanent hostile review

Date: 2026-08-29

## Verdict

**GO. No actionable mathematical or provenance defect was found in the frozen
candidate.**

The reviewed candidate was
`research/b126-fixed-band-source-relative-energy.md`, with expected SHA-256
`1f2ba8837ff062f3b92f68f8abba1e7677a5dd8b21cc7c5859080ac62dca2c31`.
The hash matched before review and again after every read-only verification.
This review made no repository edits.

The verdict is deliberately narrow. B126 proves global source estimates and
energy-class relative estimates for the defect of the fixed-band projected
center. It does not close a strong correction, uniqueness, B56 regularity, a
band-uniform limit, arbitrary-data regularity, or the Clay problem.

## 1. Frozen provenance

The candidate locks the following B125 permanent inputs:

| input | candidate lock | independently observed |
| --- | --- | --- |
| `proofs/b125-fixed-vertical-band-global-center.md` | `8c44c9a613dde98afa830843d35e554f5d4211e78ab8c65c01c3cabb11edafcd` | exact match |
| `tests/test_b125_fixed_vertical_band_global_center.py` | `b442b923490d86d28d77dde586dcb8cec252cfebff90fd29bf820f2fb48fb577` | exact match |

The B125 focused executable also verifies its own six source locks. Its full
focused replay passed 18 tests. No B125 review artifact existed at the time of
this review, and the B126 candidate does not claim or lock one.

## 2. Inherited constants

Write

```text
N=2K+1,  M=||c_0||_2,  X=||grad c||_2^2,  Z=||Delta c||_2^2.
```

B125 supplies

```text
int ||c||_4^4 <= G_4=(3/4)C_L N M^4,
sup X <= S=X(0)exp(B),
B=(81/32)C_L^2N^2M^4,
int X <= M^2/2,
X'+Z <= A_0||c||_4^4X,
A_0=(27/8)C_LN.
```

Integrating the last inequality and using `X<=S` gives

```text
int Z <= X(0)+A_0 S G_4=:H.
```

For `K=2`, direct multiplication gives

```text
N=5,
G_4=(15/4)C_LM^4,
B=(2025/32)C_L^2M^4,
A_0=(135/8)C_L,
A_0G_4=B,
H=X(0)+BS.
```

All constants in candidate equations (6)--(9) are therefore correct.

The use of `||c(t)||_2<=M exp(-t)` is legitimate after the stated mean
reduction: on the normalized `2pi` torus, the first nonzero Fourier
eigenvalue is one. For the exact B56 datum the mean is already zero. For a
nonzero common mean, the constant drift is removed by the same Galilean
translation for the center and the full solution, while their difference is
mean zero.

## 3. Homogeneous H^-1 source contraction

The source is

```text
g=-(I-E_K)P_sigma div(c tensor c).
```

For every nonzero Fourier mode `k`, the rowwise symbol of
`|grad|^-1 div` sends a tensor `A` to `A k/|k|`, so

```text
|A k|/|k| <= |A|_F.
```

`I-E_K` and `P_sigma` are orthogonal Fourier projections and hence
contractions. The zero mode causes no homogeneous-space defect because the
Fourier zero mode of `div(c tensor c)` is exactly zero. Finally,
`|c tensor c|_F=|c|^2` pointwise. Thus

```text
||g||_(H^-1) <= ||c tensor c||_2 = ||c||_4^2,
int ||g||_(H^-1)^2 <= G_4.
```

This verifies candidate equations (10)--(13), including the `K=2`
coefficient `(15/4)C_LM^4`. There is no hidden Leray-projection or tensor
component factor.

## 4. Stronger L2 source estimate

Pointwise,

```text
|(c dot grad)c| <= |c||grad c|,
||g||_2^2 <= ||c||_4^2||grad c||_4^2.
```

The fixed-band inequality applies to vector and tensor norms without a
component-count factor. Since `X<=Z` and
`||grad_h grad c||_2^2<=Z`, it gives

```text
||c||_4^2 <= [C_LN ||c||_2^2(||c||_2^2+X)]^(1/2),
||grad c||_4^2 <= [2C_LN XZ]^(1/2).
```

After taking `X<=S` and `M^2+X<=M^2+S`, the remaining factor is

```text
sqrt(2) C_LN sqrt(S(M^2+S)) int ||c||_2 sqrt(Z).
```

Cauchy--Schwarz, `int ||c||_2^2<=M^2/2`, and `int Z<=H` cancel the
`sqrt(2)` exactly and yield

```text
int ||g||_2^2
 <=C_L N M sqrt(S(M^2+S)H).
```

Candidate equations (14)--(17) are correct.

## 5. Grade orthogonality and effective forcing

Because `c` has grades in `[-K,K]`, its quadratic nonlinearity has grades in
`[-2K,2K]`; applying `I-E_K` leaves the enclosure

```text
K<|n|<=2K.
```

Vertical-diagonal multipliers preserve grade, so `g` is exactly orthogonal to
every retained-band field, including `c`, `c_t`, `Delta c`, and `E_Kw`.
For `w_>=(I-E_K)w`, Parseval and vertical Poincare give

```text
|<g,w>|=|pair(g,w_>)|
 <=||g||_2||w_>||_2
 <=||g||_2||partial_3w_>||_2/(K+1)
 <=||g||_2||grad w||_2/(K+1).
```

Together with the homogeneous `H^-1` pairing, this proves the pointwise
choice

```text
G_eff=min{||g||_(H^-1), ||g||_2/(K+1)}.
```

Since the integral of a pointwise minimum is bounded by each separate
integral,

```text
int G_eff^2 <= min{
  G_4,
  C_L N M sqrt(S(M^2+S)H)/(K+1)^2
}=Gamma_K^2.
```

At `K=2`, `N/(K+1)^2=5/9`, confirming candidate equations (18)--(24).
The packet correctly limits the `1/3` gain to source pairing; it does not use
it as permanent correction damping.

## 6. Weak relative energy, sign, and all-time legitimacy

Let `u` be any Leray--Hopf solution with the same datum and `w=u-c`. The
projected center satisfies

```text
c_t=Delta c+Q(c,c)-g.
```

Formally subtracting gives

```text
w_t=Delta w+Q(c,w)+Q(w,c)+Q(w,w)+g.
```

Testing against `w` cancels `Q(c,w)` and `Q(w,w)` and leaves

```text
(1/2)Y'+D=-int (w dot grad)c dot w+<g,w>.
```

The same inequality is rigorous for arbitrary Leray--Hopf `u`: combine the
Leray energy inequality, the exact center energy identity, and the weak
equation tested by the smooth center. The cross terms reduce to the displayed
strain term; `<g,c>=0` turns `<g,u>` into `<g,w>`. On every finite interval,
`c` is smooth and `g in L2H^-1`, while `w in L2H1`, so all pairings are
integrable and the usual time-cutoff approximation is admissible. This
establishes candidate equation (26) for almost every terminal time. The
standard weakly continuous Leray representative and lower semicontinuity
extend the resulting norm bound to every time if `sup` rather than essential
supremum is desired.

The source sign is therefore **plus**, exactly as stated in equations
(26)--(27).

## 7. Three-dimensional GN, Young, Gronwall, and dissipation

With `Y=||w||_2^2`, `D=||grad w||_2^2`, and `X=||grad c||_2^2`, the
mean-zero three-dimensional Gagliardo--Nirenberg estimate gives

```text
|int (w dot grad)c dot w|
 <=C_3 X^(1/2)Y^(1/4)D^(3/4).
```

The exact scalar Young inequality

```text
aD^(3/4)<=D/4+(27/4)a^4
```

has equality at `D^(1/4)=3a`; hence the strain coefficient is exactly
`(27/4)C_3^4X^2Y`. Likewise,

```text
G_eff sqrt(D)<=D/4+G_eff^2.
```

Substitution in the half-energy inequality and multiplication by two yields

```text
Y'+D<=(27/2)C_3^4X^2Y+2G_eff^2.
```

Because `X<=S` and `int X<=M^2/2`,

```text
J=int X^2<=SM^2/2.
```

Gronwall with `Y(0)=0` gives

```text
sup Y<=2Gamma_K^2 exp(A_3J),
A_3=(27/2)C_3^4.
```

Integrating the differential inequality, dropping `-Y(T)`, and inserting the
supremum gives

```text
int D<=2Gamma_K^2[1+A_3J exp(A_3J)].
```

Candidate equations (28)--(34) and every factor of two are correct.

## 8. Elementary comparison

The Leray energy inequality and center energy identity separately give

```text
ess sup ||u||_2<=M,          sup ||c||_2<=M,
int ||grad u||_2^2<=M^2/2,  int ||grad c||_2^2<=M^2/2.
```

The norm and gradient triangle inequalities therefore imply

```text
ess sup ||u-c||_2^2<=4M^2,
int ||grad(u-c)||_2^2<=2M^2.
```

The packet correctly admits that these elementary estimates can be much
better numerically than its source-sensitive Gronwall bounds.

## 9. Exact one-step grade return and no-go scope

Grade arithmetic alone permits `3+(-2)=1`, `3+(-1)=2`, and
`4+(-2)=2`. I additionally checked that the obstruction is not a merely
formal possibility for the exact B56 center at launch. For the Hermitian,
divergence-free direction supported at modes `+-(1,0,3)` with polarization
`e_2`, exact rational evaluation of `DN(U_0)w` produced four retained modes:

```text
grade counts: ((-2,1),(-1,1),(1,1),(2,1))
retained squared norm: 170/81
retained field SHA-256:
327b58e84a07dfc2d74a3ae20a3ddc9b7cdde5e988d7d8906f967ac0dac4e4c1
```

Thus the exterior correction subspace is genuinely not invariant even under
the exact launch linearization. Opposite exterior grades can also sum to
grade zero in `Q(w,w)`; energy cancellation controls only the unweighted full
pairing, not individual grade transfers.

The modulated-functional conclusion is stated with the correct epistemic
scope: it is a route-level no-go for the positive/diagonal or elementary
cross-term functionals audited here, not a classification theorem excluding
all nonlocal normal forms. No overclaim requiring revision was found.

## 10. Truth boundary

The evidence supports exactly these claims:

- `g in L2_tH^-1_x` globally with the clean explicit bound;
- `g in L2_tL2_x` globally with the larger explicit bound;
- exact retained/exterior orthogonality and the source-pairing factor
  `1/(K+1)`;
- a valid relative-energy inequality and finite energy-class distance for
  every Leray--Hopf solution with the same datum;
- non-invariance of the exterior-grade correction space.

It supports none of the following, and the candidate explicitly disclaims
all of them: small source or correction, a global strong correction,
uniqueness of the correction or Leray solutions, B56 full-trajectory
regularity, a band-uniform estimate, B106/B95 closure, arbitrary-data
three-dimensional regularity, or a Clay solution.

## 11. Verification commands

All commands ran from
`.`.

1. `sha256sum research/b126-fixed-band-source-relative-energy.md proofs/b125-fixed-vertical-band-global-center.md tests/test_b125_fixed_vertical_band_global_center.py`
   - Exit `0` for the three existing paths; all hashes matched the locks.
2. `/usr/bin/time -v .venv/bin/python -m pytest tests/test_b125_fixed_vertical_band_global_center.py -q`
   - Exit `0`; `18 passed in 1.22s`; wall time `1.42s`; peak RSS `97,700 KiB`;
     zero swap.
3. Exact rational `DN(U_0)w` grade-return probe using the frozen B56 and exact
   Fourier helpers.
   - Exit `0`; four retained modes; norm squared `170/81`; digest recorded
     above.
   - This was an independent review diagnostic run from the existing frozen
     helpers. It is not a permanent executable dependency of B126.
4. Final `sha256sum` of the candidate and both B125 inputs.
   - All three hashes remained unchanged.

## Final disposition

**GO for permanent promotion at candidate SHA-256
`1f2ba8837ff062f3b92f68f8abba1e7677a5dd8b21cc7c5859080ac62dca2c31`.**
