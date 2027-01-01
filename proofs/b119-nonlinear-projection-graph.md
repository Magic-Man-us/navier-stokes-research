# B119 Gate A: nonlinear projection cancellation and graph algebra

Date: 2026-08-29

## Verdict

This packet proves four bounded facts needed by a possible nonlinear closure.

1. Every real physical-`L2` orthogonal Fourier projection `R` that commutes
   with Leray has an exact projection-complement energy cancellation.
2. A directed scalar `L2` high--high portal is nevertheless unbounded on the
   B95 lattice.
3. The anisotropic graph spaces below form a bilinear algebra with
   `C_Gamma<8` and nonlinear constant strictly below `32`.
4. A hypothetical global graph radius would own the B95 endpoint Wiener
   corrections, but the direct unsigned majorant around the B56 launch fails
   by an exact lower bound greater than `1.7*10^8`.

The first three statements are unconditional.  Endpoint ownership is an
implication from a graph radius, not a proof that such a radius exists.  The
unsigned-majorant failure only rejects that crude proof route; it is not
evidence against the true signed evolution.

## Frozen inputs

The executable locks this proof and the following permanent inputs.  The
B115 test path corrects the hyphenated filename typo in the scratch report.

| artifact | SHA-256 |
| --- | --- |
| `proofs/b56-attenuated-two-scale-launch.md` | `6d26656463f03295affadde59f2c6bf2495dc45b037beeb2a076868eb532f097` |
| `tests/test_b56_attenuated_two_scale_launch.py` | `18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d` |
| `tests/test_finite_support_clean_edge_obstruction.py` | `a95aacb3357e51a0d394601410bee3224891af18b7b71b346b98878e24530346` |
| `proofs/b95-lattice-shear-wiener-basin.md` | `29f3699eeb3b5ed89a5e3bdf3836c1b9e6fa7ef4c6f74356139728cbf270f66e` |
| `research/b109-reachable-memory-kernel-route.md` | `41ffe533d3ea261796962f23989725f024366e72f441c20fcc5b4dfd56e8024a` |
| `research/b109-route-hostile-review.md` | `1e8a005b724e9bd97fe292dfc527a784e54dd85859cb577d6c73c11da1ccf72b` |
| `research/b111-vertical-boundary-flux-route.md` | `beeab6b8c1a257d012e7a610ae6bb3edc7a814f5836dcdecf8a26c85abb2b4cf` |
| `research/b111-vertical-boundary-flux-review.md` | `9b2bac1c682ca05e15841a1098155edcefee756acefaf75d612f9182ee7df1ab` |
| `proofs/b114-anisotropic-vertical-portal.md` | `d8d4671d6bedb1412ee49966475373f7712feaa2f849c0d8d87ec249e23c76cf` |
| `tests/test_b114_anisotropic_vertical_portal.py` | `2ec7b846f044156bd360847fbdabf97332e0fe6f994b8a2e42ba662a4ababfc6` |
| `proofs/b115-homogeneous-even-cutoff-ladder.md` | `c8a38768bf29cda9506fb1c822ec2c3211720da16a3d8986a764d049062416a2` |
| `tests/test_b115_homogeneous_even_cutoff_ladder.py` | `5a077b26cd6395e4a3ee1762f27c380525bd2663a275ec94404ab18c52369924` |

The B117 relative-form candidate is deliberately not a premise of this
packet.

## 1. Projection-complement energy identity

Let `w` be a real divergence-free trigonometric polynomial on the torus.  Let
`R` be a real physical-`L2` orthogonal Fourier projection which commutes with
the Leray projector `P`, and put

```text
q=Rw,                 p=(I-R)w.                         (1)
```

The hypotheses imply that `p` and `q` are real and divergence free, that
`Rq=q`, and that Leray is self-adjoint and fixes `q`.  Periodicity gives

```text
Re <q,P[(w dot grad)q]>
 =Re <q,(w dot grad)q>
 =(1/2) integral_(T^3) w dot grad |q|^2
 =0.                                                        (2)
```

Expanding only the differentiated factor in
`(w dot grad)(p+q)` therefore proves

```text
Re <q,P[(w dot grad)w]>
 =Re <q,P[(w dot grad)p]>.                                  (3)
```

No bandwidth or horizontal cutoff enters (2).  Thus (3) applies both to the
all-horizontal vertical projection

```text
Q_M={|k_3|>M} over every horizontal Fourier mode            (4)
```

and to the staggered common projection

```text
R_M={|k_h|<K, |k_3|>M}
    union {|k_h|>=K, |k_3|>M-2}.                            (5)
```

It does not apply unchanged to unequal block weights or a nonconstant
diagonal tail weight.  In that case the commutator with transport is an
additional term, so equal-weight cancellation may not be silently reused.
Nor does finite vertical support bound a horizontal derivative: the
projection complement in (3) can still contain arbitrary horizontal
frequency.  The global graph estimate below, rather than vertical bandwidth,
owns that derivative.

### Exact finite Fourier oracle

The executable instantiates the modes

```text
p=(1,0,0),       r=(0,1,1),       k=p+r=(1,1,1),
```

their Hermitian partners, and exact transverse coefficients

```text
w_p=(0,0,-1),
w_r=(2,0,0),
w_k=i(2,-1,-1).
```

It evaluates the advective convolution and Leray projection using rational
Gaussian integers.  For `Q_0`, the two positive/negative internal output
pairs contribute `-4,+4,+4,-4`: their sum is zero but their absolute sum is
`16`.  The full and complement pairings are both `4`.  Hence omitting an
internal energy pairing is detected.

For the literal staggered projection (5) with `M=2` and `K^2=2`, the retained
field consists of the `+/-k` modes.  Its full and complement pairings are
both `-4`, and its internal pairing is zero.  Both oracle projections have
nonzero external transfer; neither identity is passing vacuously.  Removing
one Hermitian partner makes the field non-real and is also detected.

The finite calculation tests the conventions and mutations.  The universal
claim is carried by the integration-by-parts proof (1)--(3), not by finite
enumeration.

## 2. Exact directed-`L2` counterexample

On the B95 lattice define

```text
b1=(-46,9,0),       b2=(9,46,0),       e3=(0,0,1),
p_n=n b1+n e3=(-46n,9n,n),
r_n=-n b1+b2+n e3=(46n+9,-9n+46,n),
k_n=p_n+r_n=b2+2n e3=(9,46,2n).                         (6)
```

Let

```text
u_n=P_(p_n perpendicular) r_n,
v_n=r_n cross k_n.                                      (7)
```

Direct integer and rational arithmetic gives

```text
|p_n|^2=2198 n^2,
|r_n|^2=2198 n^2+2197,
p_n dot r_n=-2196 n^2,
|u_n|^2=(4394/1099)n^2+2197.                            (8)
```

Moreover

```text
p_n dot u_n=0,
r_n dot v_n=k_n dot v_n=p_n dot v_n=0.                  (9)
```

Thus `u_n` is an admissible polarization at `p_n`, `v_n` is admissible at
`r_n`, Leray fixes the output polarization at `k_n`, and the reverse ordered
term is zero.  Under single-positive-mode normalization, the complex forward
coefficient at `k_n` has magnitude `|u_n|`.  After adding the `-p_n` and
`-r_n` Hermitian partners and normalizing the two complete real fields in
global Fourier `L2`, the output contains the `+/-k_n` pair and the operator
ratio is

```text
|u_n|/sqrt(2),       ratio^2=|u_n|^2/2.                 (10)
```

The Hermitian normalization changes the constant but not its divergence.

The output horizontal square is fixed:

```text
|(k_n)_h|^2=9^2+46^2=2197,                              (11)
```

while both input horizontal frequencies tend to infinity and the output
vertical grade is `2n`.  Since the coefficient in (8) is positive, no finite
directed scalar `L2` high--high-to-low portal constant exists.  This does not
contradict (3): when both inputs lie in `q`, the transfer is internal and
cancels only in the complete `q` energy pairing.

## 3. Anisotropic graph algebra

For `s>=1` and `sigma>=0`, set

```text
Omega(k)=(1+|k_3|)^s exp(sigma |k_3|),
a(k)=1+|k|^2,

||v||_X^2=sum_k Omega(k)^2 a(k)^2 |v_k|_2^2,
||f||_Y^2=sum_k Omega(k)^2 a(k)   |f_k|_2^2.             (12)
```

Both factors of `Omega` are submultiplicative.  For the B95 lattice `Gamma`
define

```text
C_Gamma^2=sum_(k in Gamma) a(k)^(-2).                   (13)
```

Restriction to `Gamma` can only lower the full `Z^3` sum.  The max-norm shell
`|k|_infinity=n` contains exactly `24n^2+2` points.  Using
`(1+|k|^2)^2>n^4`, `sum n^-2<2`, and `sum n^-4<2` gives

```text
C_Gamma^2
 <=1+sum_(n>=1)(24n^2+2)/(1+n^2)^2
 <1+24(2)+2(2)=53.
```

Therefore

```text
C_Gamma<sqrt(53)<8.                                     (14)
```

The exact inequalities

```text
a(l+r)<=2[a(l)+a(r)],
sqrt(a(l+r)) |r|<=2[a(l)+a(r)]                          (15)
```

together with submultiplicativity, convolution, and Cauchy--Schwarz yield

```text
||vw||_X<=4 C_Gamma ||v||_X ||w||_X,
||P[(v dot grad)w]||_Y
 <=4 C_Gamma ||v||_X ||w||_X
 <32 ||v||_X ||w||_X.                                  (16)
```

There is no coordinate-count factor: `|v_l dot r|<=|v_l|_2|r|_2`, Leray is
a Euclidean contraction, and the coefficient vectors are measured in their
Euclidean norm.

For an integer cutoff `M>=2`, every output in the common projection (5) has
either integer grade `|m|>=M+1` in the low-horizontal sector or
`|m|>=M-1` in the high-horizontal sector.  Hence both sectors obey

```text
1+|m|>=M.                                               (17)
```

Combining (3), (12), (16), and (17) gives the common-tail source estimate

```text
||R_M P[(w dot grad)(I-R_M)w]||_2
 <32 M^(-s) exp[-sigma(M-1)] ||w||_X^2.                 (18)
```

The factor in (18) is the promoted common bound.  Replacing `M` by `M+2`
would be false for the high-horizontal boundary grade `|m|=M-1`.

## 4. Conditional B95 endpoint ownership

For `s>=1`, Cauchy--Schwarz and (13) give

```text
sum_k |w_k|_2<=C_Gamma||w||_X,
sum_k |k_3||w_k|_2<=C_Gamma||w||_X.                    (19)
```

The second estimate uses
`|k_3|/[(1+|k_3|)^s exp(sigma|k_3|)]<=1`.  Therefore a separately proved
radius `sup_t||w(t)||_X<=R` would imply the simultaneous outward budgets

```text
Delta A<=C_Gamma R,
Delta D<=C_Gamma R,
Delta R_Wiener<=C_Gamma R.                             (20)
```

These are exactly the three correction quantities required by the B95
endpoint gate.  Equation (20) proves ownership conditional on `R`; this
packet does not produce `R`, fit a B106 box, or prove B95 entry.

## 5. Exact no-go for the unsigned center majorant

The executable reconstructs the B56 44-mode launch at amplitude `1/9` and
computes

```text
||a(0)||_(X_0)^2
=1281249902059531405485675370309044361595764960446417536158664
 /427555687296074263476914554547283.                    (21)
```

Here `X_0` is (12) with `s=sigma=0`.  The sum is formed directly as

```text
sum_k (1+|k|^2)^2 sum_j[(Re a_(k,j))^2+(Im a_(k,j))^2].
```

For the crude unsigned heat/Neumann majorant, `C_Gamma>=1`, the heat factor
is at least `T`, and `T=1/2500000`.  The exact squared comparison is

```text
(8T)^2 ||a(0)||_(X_0)^2-(170000000)^2
=9321772878821476778448305243507514193611245055802192019833
 /5219185635938406536583429620938513183593750
>0.                                                     (22)
```

Consequently

```text
8T||a(0)||_(X_0)>170000000.                             (23)
```

The certificate returns the named status
`UniformCenterMajorantFailure`.  Equations (21)--(23) reject only the crude
unsigned sufficient condition.  A signed, time-resolved nonautonomous graph
evolution remains unproved and is not ruled out.

## Truth boundary

This Gate-A packet proves (3), the exact directed-`L2` no-go (6)--(11), the
graph algebra and common-tail estimate (12)--(18), the conditional endpoint
ownership (19)--(20), and the exact unsigned-majorant failure (21)--(23).

It does not certify B117, construct a global `X_(s,sigma)` correction radius,
prove a signed nonautonomous evolution or inhomogeneous B115 ladder, fit a
B106 endpoint box, enter the B95 basin, construct a Navier--Stokes
trajectory, prove continuation or global regularity, or solve the Clay
problem.
