# B89: exact NTT/CRT spatial-convolution route audit

Date: 2026-08-29

## Verdict

**GO for a bounded exact-center spatial-kernel prototype; NO-GO as a claimed
B88 trajectory or B87 handoff until the time, quantization, and infinite-tail
enclosures below are implemented and close.**

There is no mathematical obstruction to replacing the floating FFT evaluation
of every finite polynomial center product by mixed-radix integer NTTs, signed
CRT reconstruction, and exact rational Leray projection.  This removes the
compiled DUCC/floating-transform forward-error proof obligation and makes the retained center
convolution an exact algebraic object.

It does **not** make the finite grid an exact Navier--Stokes evolution.  A proof
still needs:

1. a dyadic quantization enclosure at every input and re-quantization;
2. all center/error and error/error nonlinear interactions;
3. exact or rigorously bounded resolved-to-tail production;
4. outward enclosures for heat exponentials, `phi` functions, and local time
   residuals;
5. a slabwise self-map/contraction or an equivalent rigorous set propagator;
6. infinite horizontal and vertical tail propagation; and
7. the physical-norm, direct-`P`-error, and mean-shear corrections identified
   by the B88 hostile review before applying B87.

The proposal is therefore a strong repair of one arithmetic layer, not a
replacement for a posteriori PDE validation.

## Frozen inputs and checks

```text
/tmp/b89_ntt_prime_probe.py
  sha256 6488dea43e810641303c460b7060cdba87d367b556fdde521bc944ee169d629d
/tmp/b88_phase1b_split_bridge_design.md
  sha256 f211b84e4e72755c82a2dd988139447f96a19fe185abc1e4b4d7a314163e78a7
/tmp/b88_phase1b_math_hostile_review.md
  sha256 e5c94b051bc3ae3c1d4defb2b23235f54d06636a078ad103be27b20596375bac
research/b88-transformed-fft-preflight-report.md
  sha256 3859412290e04fa078297bbd3265bdc8d572b260aecebe45f7ffc32bf710aaad
research/b88a-dynamic-mean-gap-audit.md
  sha256 1c8376a9b1d87905897fe755a074c451166cb4adfd1e0f497106a452680a2002
research/b88b-fourier-semigroup-majorant-audit.md
  sha256 a624722887a1919b44eb2332b449ccec92dd2d30df69a319a6c778c927159939
proofs/b87-explicit-heat-shear-h1-basin.md
  sha256 d40b6f8cff6d8384224ed94a4fcd79fab81aceeabddca20c071e332ada3687ac
research/b87-duhamel-normalization-and-lattice-audit.md
  sha256 a8a925758e61ca53fb23895d244a7d6b1919f58fbfba5df40e13fed03a42b439
```

The frozen probe completed in `0.01 s` wall time, used `11,776 KiB` maximum
RSS, and reported zero swaps.  Its output is a prime/root feasibility list,
not an NTT or convolution validation.

## 1. Exact algebraic representation

For one finite mask `K`, represent a center coefficient as

```text
c_hat(k)=2^(-Q)[A_k+i B_k],       A_k,B_k in Z^3.             (1)
```

The exact solution coefficient is `c_hat(k)+e_hat(k)`, with the quantization
and previous validation error placed in a declared infinite-dimensional ball.
The scale `Q` may vary between fields or slabs, but every convolution must first
use a common exact integer scale.  No binary64-to-integer cast is an enclosure
unless the exact input interval is proved to lie in the resulting dyadic center
plus radius.

For nearest rounding of all six real coordinates of a complex three-vector,

```text
|e_hat(k)|_box
 =sum_j(|Re e_j|+|Im e_j|) <= 3*2^(-Q),                      (2)
```

so a fail-safe weighted quantization radius is

```text
r_Q <= 3*2^(-Q) sum_(k in K) omega(k).                       (3)
```

Sharper component or Euclidean balls are allowed, but their square-root
ceilings must be outward and frozen.  Formula (3), not a maximum per-mode ULP,
is the relevant dense-grid Wiener charge.

### Hermitian and divergence policies

Positive/negative representatives must be quantized jointly and the negative
mode set to the exact conjugate.  The zero mode is real.  This makes Hermitian
symmetry exact in the dyadic center and testable after every operation.

Independent component rounding does **not** preserve `k dot c_hat(k)=0`.
There are only two sound choices:

- use an exact integer basis of `ker_Z(k dot)` and quantize its two coordinates;
  or
- permit a non-solenoidal center and put its exact divergence defect into the
  residual/initial ball.

For example, when `(k_x,k_y) != (0,0)`, the integer vectors

```text
(-k_y,k_x,0),
(-k_x k_z,-k_y k_z,k_x^2+k_y^2)
```

span a rationally complete plane perpendicular to `k`; vertical-axis modes use
`e_1,e_2`.  The conditioning and induced quantization radius of this basis must
be charged.  Exact rational Leray projection of a naively rounded center is
also possible, but it introduces mode-dependent denominators and therefore
requires re-quantization before the next integer NTT.

Never silently set the output mean or divergence to zero.  For an exactly
divergence-free Hermitian self-field the nonlinear zero mode cancels, but that
identity must be checked from the actual center policy.  If the center is not
exactly solenoidal, its mean defect belongs in the residual.

## 2. Exact complex/vector cross-curl convolution

Use the physical integer wave vector

```text
k(a,b,m)=a(-46,9,0)+b(9,46,0)+m(0,0,1),                    (4)
```

not `(a,b,m)`.  Let `w_hat=2^(-Q_w)(C+iD)`.  The Fourier curl is

```text
i k cross w_hat
 =2^(-Q_w)[-k cross D+i(k cross C)].                         (5)
```

Thus curl is an exact signed integer operation.  For
`v_hat=2^(-Q_v)(A+iB)`, every real and imaginary component of

```text
Z_k=sum_(p+q=k) v_hat(p) cross [i q cross w_hat(q)]           (6)
```

is a fixed signed sum of ordinary real integer convolutions:

```text
Re[(A+iB)(C+iD)]=A*C-B*D,
Im[(A+iB)(C+iD)]=A*D+B*C.                                   (7)
```

No modular square root of `-1` is needed: transform real and imaginary arrays
separately, perform (7) pointwise modulo each prime, and inverse-transform the
three output pairs.  A direct implementation uses at most 24 scalar real
convolution contributions for the three cross-product components; common
forward transforms and pointwise combinations should be reused without
changing the algebra.

Before projection, `Z_k` is a Gaussian dyadic with denominator
`2^(Q_v+Q_w)`.  For `k != 0`, exact Leray projection is

```text
P_k Z_k = [|k|^2 Z_num-k(k dot Z_num)]
          /[|k|^2 2^(Q_v+Q_w)].                              (8)
```

All numerators and `|k|^2` are integers.  At `k=0`, the Fourier Leray
projector is the identity.  Formula (8) is exact but generally not dyadic;
subsequent ETD/Taylor stages must either retain the rational or re-quantize it
with an exact rational error bound.

## 3. CRT uniqueness is a per-product theorem obligation

For each signed scalar convolution coefficient

```text
s_k=sum_(p+q=k) x_p y_q,
```

compute before the NTT an integer bound

```text
B_k=sum_(p+q=k) X_p Y_q,   |x_p|<=X_p, |y_q|<=Y_q.            (9)
```

The cross-curl output bound is the sum of (9) over the exact Levi-Civita and
real/imaginary terms in (5)--(7).  A coarser overlap bound
`number_of_pairs*max(X)*max(Y)` is valid, but no unproved RMS or cancellation
bound is.  If `M=product_j p_j`, signed CRT reconstruction is unique only after

```text
2 max_(components,k) B_k < M.                               (10)
```

The certificate must store the exact `B`, `M`, and positive margin `M-2B` for
every distinct scale/product.  The residue in `[0,M)` is mapped to the unique
integer in `(-M/2,M/2)`; equality at `M/2` is rejected.

Modular arithmetic also needs an overflow proof.  Near-31-bit primes make one
product smaller than `2^62`, but an unreduced sum can overflow `uint64`.
Montgomery/Barrett arithmetic, a `uint128` intermediate, or exact language
integers are acceptable only with the actual implementation semantics locked.

### Prime-probe result and defect

The current probe finds twelve near-31-bit primes and exact-order roots for
orders `2304`, `4096`, and `7680`.  Independent trial division and order checks
confirmed those tables.  The order-2304 family supports axis length `24`; the
order-7680 family supports `2560` and `30`; the order-4096 family supports
`4096`.

It does **not** cover the B88 coarse 2D length `3200`.  An independent call to
the same generator found and trial-divided twelve order-3200 primes, so this is
repairable rather than fatal.  Canonical table checks were:

| required order | exact CRT product bits | canonical `p,root;...` SHA-256 |
| ---: | ---: | --- |
| 2304 | 372 | `2ba58e22933d991e2c2a6b5ab0a39c81269c85c7344671aeea8d2b02d807a412` |
| 3200 | 372 | `11898b33ed6c1a7af612a678cb0f17c35b173440993ae4536039dc88cc2e0f5a` |
| 4096 | 372 | `6aa4409d9fe349176cdaa946fec1390a4b021275897abc3c624eeb2af4313668` |
| 7680 | 372 | `a66fad8de1dd3cf7d56af8e27292cebd8a54be2849e60202260a5a59eadbde07` |

The probe's `sum(prime.bit_length())` is not the CRT product bit length and
must not be used as the uniqueness proof, even though both happen to be 372 in
these four samples.  Permanent prime ledgers must also fail if fewer than the
requested number are found, prove primality deterministically, prove exact root
order using all prime divisors of the transform length, store inverse roots and
length inverses, and run direct small-convolution witnesses.  Twelve primes are
not intrinsically sufficient: condition (10), evaluated on the actual state,
decides how many are required.

## 4. Cyclic exactness is not full-convolution exactness

Let the one-axis strict mask be `|j|<N/3`.  Two masked indices have sums in
`(-2N/3,2N/3)`.  No such sum can be congruent modulo `N` to a different target
in `(-N/3,N/3)`.  Applied independently on every axis, this proves:

> an exact length-`N` cyclic NTT of strictly masked inputs equals the ordinary
> linear convolution on the retained strict mask.

This is the exact version of the existing anti-alias gate.  It does not identify
the output outside the retained mask.  The B88 launch already has 80 exact
first-nonlinearity modes omitted by the `2304 x 2304 x 24` retained mask, with
nonzero H1 and Wiener mass.  Exact arithmetic cannot turn those modes into zero.

There are two proof-valid tail routes:

1. **Padded center shell.**  If an input is supported in `[-K_i,K_i]` on each
   axis, use centered cyclic lengths `L_i>4K_i` to recover the entire quadratic
   linear convolution without wrap, then project its out-of-mask part exactly.
   Asymmetric supports may use the corresponding exact sum-width criterion.
2. **Analytic tail bound.**  Compute only the retained center product and bound
   its omitted output, plus all products involving input tails, in a
   submultiplicative weighted algebra.  If smallness is obtained by changing
   radii, the ratio between source and target weights must be explicit; simply
   applying the same-norm Banach algebra inequality supplies no tail-decay
   factor.

Any axis wrap can contaminate a multidimensional shell.  A same-size NTT plus
output masking is enough for retained coefficients, not for a
resolved-to-tail ledger.

## 5. Quantization and analytic-ball interactions

For example, use the vector Wiener weight

```text
omega_(rho,eta,1)(a,b,m)
 =(1+|k_h|+|m|) exp(rho|k_h|+eta|m|).                        (11)
```

Triangle inequalities give

```text
omega(k+l)<=omega(k)omega(l),                                (12)
```

so the corresponding weighted `ell^1` space is a convolution algebra.  With
Euclidean vector coefficients, `|x cross y|_2<=|x|_2|y|_2` and the physical
Leray projector is contractive.  If the rational component-box norm is used
instead, its cross-product and induced projection constants must be included;
the Euclidean constant one cannot be borrowed silently.

The derivative in curl means the nonlinear map is not a same-space bounded
quadratic map in the single-derivative norm.  The mild formulation must use the
heat gain, schematically

```text
||exp(tau Delta) B(a,b)||_X1
 <= K(tau)||a||_X1||b||_X1,   K(tau)=O(1+tau^(-1/2)),         (13)
```

with the exact physical lattice and analytic-radius change used to compute an
integrable upward bound for `K`.  This is precisely one of the constants left
open by the B88 design.

If `u=c+e`, `||e||<=r`, a bilinear bound from (13) gives

```text
||B(u,u)-B(c,c)||
 <= K[2||c||r+r^2],                                          (14)
```

and for two different inputs,

```text
||B(c+e,d+f)-B(c,d)||
 <= K[||c|| ||f||+||d|| ||e||+||e|| ||f||].                 (15)
```

Every `P`, `S`, and `R` term in the split equation needs its own instance of
(15).  In particular, the heat shear has transcendental coefficients at
positive time; either evaluate its sparse cross terms with outward intervals or
dyadically quantize it and charge (15).  Calling the unquantized heat shear
"exact" does not make `exp(-m^2 t)` an integer NTT input.

For an output projection `Q_K`, a typical rigorous decomposition is

```text
Q_K B(u,u)
 =Q_K B(c,c)
  +Q_K[B(c,e)+B(e,c)+B(e,e)].                                (16)
```

The first term is obtained from a padded exact center convolution or an
explicit weighted bound; the remaining terms use (14)--(15).  A discarded
cyclic-grid output is not a bound for the left side.

## 6. What remains for validated time evolution

Exact NTT products certify the polynomial spatial value of the chosen dyadic
center at one time.  They do not certify any of the following:

- `exp(-|k|^2 h)`, `phi_1`, or `phi_2`; these are transcendental and need
  directed MPFR/rational Taylor enclosures;
- the local ETD2/Taylor time residual between nodes;
- the propagation of the incoming set rather than just its center;
- re-quantization after rational Leray projection and semigroup evaluation;
- a strict slab self-map and contraction;
- the horizontal/vertical infinite tails; or
- existence through the proposed handoff time.

A proof-valid slab may retain the B88 structure.  For center `c`, incoming
radius `r_n`, outward local residual `d`, exact tail source `t_K`, and the
integrated version of (13), it must verify a strict inequality of the form

```text
R > E(h)r_n+d+t_K+K_h(2M_cR+R^2),
q=K_h(2M_c+2R)<1.                                           (17)
```

All inputs to (17), including quantization, must be upward intervals.  An exact
center product can materially reduce `d`, but cannot delete another term.

## 7. What remains for B87

At a validated handoff `delta`, reconstruct

```text
h=M_xy U(delta),       w=(I-M_xy)U(delta).                   (18)
```

The NTT route must preserve the full Reynolds-stress mean drift rather than
reset it to the original four-mode shear.  It must enclose the vertical mean
tail strongly enough to bound both `||h'||_infinity` and
`||h''||_infinity`, then outwardly integrate the B87 `I_h` functional.

B87 uses the usual unnormalized physical norm on the `2pi` cube.  If the bridge
radius is assembled in coefficient H1,

```text
G_phys^4=(2pi)^6 G_coeff^4.                                 (19)
```

The terminal ledger must also charge the direct validated error in `P(delta)`,
not only the error it induces in `R`.  Exact NTT arithmetic changes neither
requirement.  Only after (18)--(19), the complete terminal radii, and the shear
functional are enclosed may the strict B87 gate be evaluated.

## 8. Relation to the primary literature

Jean-Philippe Lessard, *Computing discrete convolutions with verified accuracy
via Banach algebras and the FFT* (2018), proves a complementary architecture:
rigorous finite convolution enclosures from interval FFTs, admissible weighted
`ell^1` Banach-algebra bounds, and their intersection.  The paper explicitly
notes the multidimensional extension and uses the finite method primarily on
the finite part and Banach bounds on the tail.  Exact NTT/CRT can replace its
interval-FFT finite-center enclosure, but not its Banach-tail logic:

`https://www.math.mcgill.ca/jplessard/Publications_files/rig_FFT.pdf`

Jacek Cyranka, *Efficient and Generic Algorithm for Rigorous Integration
Forward in Time of dPDEs: Part I* (2014), defines rigorous integration as
propagation of sets guaranteed to contain the solution, using Taylor
coefficients, derivative enclosures, and a Lohner-type method to control
wrapping.  The paper stresses that the Fourier system is infinite-dimensional
and requires special tail techniques.  Its reported implementation is for
one-dimensional periodic dPDE tests; higher-dimensional Navier--Stokes is
presented as prospective work, not as a supplied validator.  Therefore it
supports the need for (17), but cannot be cited as closing B88 automatically:

`https://ruj.uj.edu.pl/bitstreams/5e6a266b-b33c-406a-ab3b-747a4c5b1b2d/download`

The NTT proposal improves the finite arithmetic relative to both papers by
removing floating transform roundoff for the dyadic center.  It does not remove
set wrapping or norm inflation from the surrounding balls; those must be
controlled by the chosen self-map, Lohner representation, or another proved
set-propagation mechanism.

## 9. Minimum theorem-grade certificate

A permanent executable should expose frozen, mutually linked records:

1. **Grid ledger:** transformed/physical basis, axis lengths, strict masks,
   canonical index maps, and retained no-alias proof.
2. **Prime ledger:** deterministic primality certificates, exact-order roots,
   inverse roots, length inverses, exact CRT product, and table digest.
3. **Quantization ledger:** dyadic scale, exact integer center digest,
   conjugate pairing, mean/divergence policy, and weighted radius.
4. **Convolution ledger:** term identity, input digests/scales, modular residue
   digests, exact coefficient bound, CRT margin, signed reconstruction digest,
   and direct small witness.
5. **Projection ledger:** physical wave-vector digest, zero-mode convention,
   exact numerator/denominator digest, divergence result, and transformed-vector
   forgery rejection.
6. **Tail ledger:** padded-shell result or analytic source/target radii, every
   resolved/tail interaction, and strict propagated inequality.
7. **Time-slab ledger:** semigroup intervals, center residual, quantization
   charge, incoming/outgoing balls, self-map margin, contraction margin, and
   common-space coarse/fine nesting.
8. **Terminal B87 ledger:** actual mean shear, physical H1 conversion, direct
   `P` and `R` radii, shear-tail derivatives, `I_h`, and strict basin margin.

Each malformed or forged branch must fail before a theorem outcome.  In
particular, a CRT wrap, omitted prime, inclusive mask, transformed-coordinate
Leray vector, independent conjugate rounding, silently zeroed mean, or absent
tail source must be rejected.

## 10. Bounded next experiment

The smallest informative experiment is an exact nonlinear-kernel preflight,
not a time integration:

1. add and freeze the missing order-3200 family;
2. implement a small mixed-radix NTT with exact direct-convolution witnesses for
   every factor pattern `2`, `3`, and `5`;
3. reconstruct the exact B56 launch, dyadically quantize it on the
   `2304 x 2304 x 24` branch, and prove the exact launch lies in the declared
   quantization ball;
4. compute the raw complex cross-curl of that dyadic center modulo only as many
   primes as (10) proves necessary;
5. CRT-reconstruct, apply (8), and compare all 542 retained modes with a direct
   sparse exact evaluation of the **same quantized center**; separately verify
   that the center/error enclosure contains the sealed exact-launch nonlinear
   reference;
6. separately recover or bound the 80 omitted modes rather than masking them;
7. report quantization-radius sensitivity for several predeclared `Q` values;
   and
8. record wall/RSS/swap before attempting any repeated time slab.

Success would prove an exact retained spatial center evaluation plus an honest
first resolved-to-tail row.  It would not prove a validated trajectory, basin
entry, global regularity, or a Clay result.

## Final decision

The route is mathematically viable and directly removes the hardest floating
FFT source-audit obligation in B88.  Its main risk is not CRT arithmetic but
whether dense quantization balls and analytic tail estimates remain small
enough for (17) across the interaction layer.  That is a falsifiable numerical
question.  Promotion should stop after the exact-kernel preflight unless a
separate exact slab certificate closes every time/tail/B87 obligation above.
