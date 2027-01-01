# B124 shear-geometry hostile review

Date: 2026-08-29

## Verdict

**POST-REPAIR GO.** I found no theorem-critical algebraic,
Fourier-normalization, support, or scope defect in the permanent B124 route.
The Piola calculation, launch obstruction, arbitrary scalar-speed no-go,
exact launch/Taylor census, B122 comparison, and infinite-sideband limitation
all survive independent checks.

The hostile pass found two nonblocking wording issues:

1. The reviewed heading said "the only local vector transform," although the
   calculation proves uniqueness only in the displayed one-parameter family
   `p o Psi + kappa alpha p_3 e_1`.
2. The reviewed route called the Taylor computation a "mutation gate," while
   the probe is an exact diagnostic oracle without fail-closed source locks or
   hostile mutations.

Both were repaired before promotion: Section 1 is now titled "The displayed
Piola/kappa vector transform family," and the Taylor computation is now called
an "exact Taylor diagnostic oracle." No equation, result, numerical value,
or truth boundary changed.

## Permanent-byte check

The promoted artifact hashes are:

```text
d8b3ccc608a70fa6c89b702bb929a1e9ed36a28535b278e371e6016404371e75
  research/b124-shear-geometry-route.md
86bc72a9a0e3258f8f897f3dee28faa1505a1e09990ec3418923a1c532366a1e
  research/b124-shear-geometry-probe.py.txt
```

This review is permanently stored at
`research/b124-shear-geometry-review.md`; its self-hash is reported by the
promotion gate rather than embedded recursively in its own bytes.

The permanent probe is byte-identical to the reviewed scratch probe. The
permanent route differs from the reviewed scratch route only by the two
wording repairs and permanent probe path/provenance wording described above.
The pre-repair reviewed route hash was
`8f41b9e9391766a5d1a15f516be4df06b74b428ddb3eeae1dd06b999b33e2020`;
the hostile review source hash was
`2e07b63cbad9f95c8efa2fde14fb7db8142e33bf2a28d2e74c969eaa4276f647`.

The imported permanent sources also matched the hashes recorded in the route:

```text
6d26656463f03295affadde59f2c6bf2495dc45b037beeb2a076868eb532f097
  proofs/b56-attenuated-two-scale-launch.md
18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d
  tests/test_b56_attenuated_two_scale_launch.py
37e42f9c1adbcbec7b33811a4a7759f1dfcebece94e691ce9303550981195f82
  proofs/b122-2d3c-linearized-shear-recenter.md
b5620cef5ebd07807d488aea7865e20cd59cb59be7ffd6bd63c78032dd6b0e2d
  research/b122-2d3c-linearized-shear-recenter-route.md
```

The reviewed source hashes were unchanged after every replay. No mathematical
source was edited during the hostile review.

## Independent geometric derivation

Write

```text
Phi(y)=(y_1+a(z,t),y_2,z),
A=D Phi=I+alpha e_1 tensor e_3,
B=A^(-1)=I-alpha e_1 tensor e_3,
alpha=a_z, beta=a_t.
```

The determinant is one. For `q=A p o Psi`, direct component differentiation
gives

```text
div_x q
 =partial_1(p_1+alpha p_3)+partial_2 p_2
   +(partial_z-alpha partial_1)p_3
 =div_y p.
```

For the narrower family used by the no-go,
`p o Psi+kappa alpha p_3 e_1`, the surviving divergence is exactly
`(kappa-1)alpha partial_1p_3`, confirming route lines 90--94. Moreover

```text
B(c_geo-partial_t Phi)=B(Ap+beta e_1-beta e_1)=p,
```

so the material derivative orientation at route lines 102--108 is correct.
Along that characteristic,

```text
(partial_t+c_geo dot grad)q
 =A(partial_t+p dot grad)p
  +(alpha_t+p_3 alpha')p_3e_1,
(partial_t+c_geo dot grad)(beta e_1)
 =(beta_t+p_3beta')e_1.
```

Thus `alpha_t=beta'` really produces two copies of `p_3 beta'`; no factor is
missing in route equation (7).

The chain rule also gives

```text
grad_x(pi o Psi)=B^T grad_y pi=(pi_1,pi_2,-alpha pi_1),
A grad_y pi=(pi_1,pi_2,0).
```

Their difference is the reported `-alpha pi_1e_3` contribution. Twice
differentiating the three components of
`q=(p_1+alpha p_3,p_2,p_3)o Psi` gives, independently,

```text
C_1=alpha^2p_(1,11)-alpha'p_(1,1)+alpha''p_3
    -3alpha alpha'p_(3,1)+alpha^3p_(3,11),
C_2=alpha^2p_(2,11)-alpha'p_(2,1),
C_3=alpha^2p_(3,11)-alpha'p_(3,1).
```

Substitution into the planar equation reproduces route equation (11) with
the same signs:

```text
R_geo=[beta_t-beta''+2p_3beta'+p_3^2alpha']e_1
      -C_alpha[p]-alpha pi_1e_3.
```

At `a=0`, allowing coordinate speed `gamma=a_t` while retaining the physical
heat shear `s e_1` gives

```text
P_L R(0)=P_L[(s-gamma)partial_1p+(s'+gamma')p_3e_1].
```

This independently confirms route equation (13), including both signs.

## Scalar-speed obstruction

An exact census of the frozen planar datum found 40 modes split into 20
horizontal-velocity modes and 20 disjoint passive-scalar modes. Every
horizontal-velocity mode has `p_3=0`, `k_1!=0`, and horizontal polarization
orthogonal to `k_h`. Therefore it remains orthogonal to `(k_h,n)` and Leray
does not alter it. For each vertical grade, these outputs force
`gamma_hat(n)=s_hat(n)`; grades absent from `s` force the corresponding
`gamma` coefficient to zero.

On each passive-scalar mode, the forced choice leaves

```text
2 i n s_hat(n) theta_hat(k_h) P_(k_h,n)e_1.
```

It is nonzero because `k_h` is nonzero and `(k_h,n)` is not parallel to
`e_1`. The horizontal and passive supports are disjoint, so this conclusion
cannot be defeated by a hidden same-output cancellation. The arbitrary
scalar-speed no-go at route lines 175--206 is sound, including complex Fourier
coefficients constrained by Hermitian reality.

## Exact-oracle replay and independent cross-check

Running the permanent probe reproduced:

```text
P support 40; S support 4
phase support 160; tilt support 80
original support 160; shifted support 80

original norm       8.856690265310022e9
tilt norm            8.180730413471758e2
shifted norm         1.6361460826943517e3
phase-reduction      5.413141503065e6

F_geo'(0) support    3036
F_geo'(0) norm       1.3012828175226128e15
F_geo' norm2 digest  eb7ea4186d929a3adc841a1a50b8826200a379efd4cd8b6bdfefdfd271962935

d_t Q(b,b)(0) support    360
d_t Q(b,b)(0) norm       1.3219821164445486e14
B122 norm2 digest        4bd6b5d9d8d326a7e3f7ec873b2aefdd6513cfda7f63603911b58105685be1c5
derivative-norm ratio    9.8434222470603
```

The exact shifted squared norm was

```text
496038999514995186210391634960000
---------------------------------
185298399905771708149391271,
```

and the reported witness at `(-35152,-4394,-2)` matched all three Gaussian
rational components exactly.

I did not use the probe's differentiated-center formula as sole evidence. I
separately differentiated route equation (11), reconstructed the planar
pressure gradient from

```text
grad pi=Delta p-p_t-(p dot grad)p,
```

verified that gradient was exactly longitudinal, and projected the resulting
raw derivative. At fixed physical `x`, this calculation must include the
pullback contribution

```text
-s partial_1 R_geo(0)=-2ss'partial_1p_3 e_1.
```

With that term included, the alternative construction was coefficientwise
identical to the probe: 3,036 modes and digest `eb7e...2935`.

The permanent probe completed in 2.09 seconds wall time, used 106,040 KiB maximum
RSS, and reported zero swap. The focused permanent B122 certificate replay
also passed: 21 tests in 0.16 seconds. The probe compiled successfully.

## B122 normalization and derivative factor

The comparison at route lines 274--286 uses consistent conventions. The
permanent B122 certificate defines the symmetric bilinear form by

```text
Q(p,b)=(1/2) * repository_linearized_nonlinear(p,b)
```

and verifies

```text
DN(p)b=repository_linearized_nonlinear(p,b)=2Q(p,b).
```

Because `Q` is symmetric,

```text
d_t Q(b,b)=Q(b_t,b)+Q(b,b_t)=2Q(b,b_t)=DN(b)b_t.
```

Thus probe lines 263--266 correctly use the full linearized operator, with no
missing or extra factor of two. Both B124 and B122 figures use the repository's
stored Fourier-coefficient `L2` normalization. Route lines 59--68 also state
the positive-mode versus literal-cosine factor explicitly, so the comparison
does not mix normalized and unnormalized shear amplitudes.

## Sidebands and truth boundary

For any occupied horizontal mode with `k_1!=0`, the physical pullback contains

```text
exp(i k_1x_1) exp(-i k_1a(z,t)).
```

When `a(z,t)` is a nonconstant trigonometric polynomial, the second factor is
not a finite Laurent polynomial: exponentiating a nonconstant Laurent
polynomial produces infinitely many vertical Fourier coefficients. This is a
physical-coordinate statement for nonconstant `a` (not a claim at the launch
instant `a=0`). Conversely, the displayed residual in `y` coordinates contains
at most three factors of `alpha`; with shear grades 1 and 2 its largest
possible vertical grade is six. Both statements at route lines 350--364 are
correct.

Finally, route lines 374--387 correctly limit the result to the fixed B56
datum and scalar periodic shear-coordinate recenterings through the stated
standard transforms. They expressly exclude finite-time enclosure,
trajectory, propagator, nonlinear-radius, B106/B95 handoff, arbitrary-data,
global-regularity, and Clay claims. The exact Taylor comparison is only a
local route-ranking diagnostic, as stated.
