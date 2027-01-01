# B146: finite linear allowance and projected energy portal

Date: 2026-08-30
Status: theorem and exact arithmetic certificate

## 1. The theorem

Let `U0` be the exact 44-mode B56 datum, let

```text
a=H+D1
```

be the exact 1,128-row B96 first-Picard center, and let `g` be its complete
246,460-row B116 defect. On

```text
T4=1/2500000,
```

write the correction equation as

```text
w=y0+Lw+N(w),
y0=Kg,
Lz=K[Q(a,z)+Q(z,a)],
N(w)=KQ(w,w).                                           (1)
```

B146 proves three positive statements.

1. The complete Volterra series `sum_(n>=0)L^n` converges in operator norm
   from `C([0,T4];W)` to itself. In particular,

   ```text
   ||sum_(n>=3)L^n y0||_CW
    <2(4813321773) exp(9776^2).                         (2)
   ```

   This is a finite upper bound, not a useful small bound.

2. Every real mean-zero Leray--Hopf solution with datum `U0` obeys, at
   `k0=(-338,1690,0)`,

   ```text
   |u_k0(T4)|<76692557/125=613540.456.                  (3)
   ```

3. The exact B145 omitted response

   ```text
   h2=w-y0-y1-y2=L^3w+(I+L+L^2)N(w)                    (4)
   ```

   consequently satisfies, for every such Leray--Hopf solution,

   ```text
   531973.86371040524395068684682528631767339233044199579546057011033376901638283775085761667
    <|h2_k0(T4)|
    <1759054.77571040524395068684682528631767339233044199579546057011033376901638283775085794327.
                                                                    (5)
   ```

Thus a large aggregate response after the B145 depth-two prefix is necessary;
later linear and nonlinear terms cannot both be negligible. Statement (5)
does not separate those terms, determine a full endpoint box, or prove
regularity.

## 2. Exact source replay

The builder accepts `U0`, `g`, and a strict B145 certificate. It reconstructs
the 630 B96 rate groups and the complete symbolic center internally, invokes
the public B144 builder, and revalidates the complete B145 payload and top
digest. The prefix magnitude and signed component intervals are read from
that validated object rather than copied into the builder. The frozen counts
and digests are

```text
launch support             44
launch digest              090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4
rate groups                630
rate-group digest          fac1916d497e2f06fff4f96e337eed13f7652cfb14f1a439551ff4bda184a0ed
center rows                1128
defect rows                246460
B144 payload               51da7457209d732099abf40249ec98e3ca3691161cd505c140197cfb01dc14a8
B145 payload               00e4f238b8921f260888c8ea9399d567559ff18de279b13be4c981e914bed2c1
```

The horizontal Gamma word reconstruction gives center radius at most two and
defect radius at most four. This is checked independently of B116's vertical
grade support.

The critical target has Gamma coordinate `(14,34)` and exact shortest word
distance two. Its unique unordered physical witness is

```text
(6591,2197,0)+(-6929,-507,0)=(-338,1690,0).             (6)
```

Its ordered-witness digest is
`c2ae9f969de73da87ad6f4e4910444344e13fddc78549c4469d2c7c2927b7f51`.
The existing B118--B120 vertical ladders therefore do not control this
zero-vertical-grade, word-two coefficient.

## 3. Half-kernel normalization

Use the coefficient Wiener norms

```text
||v||_W   =sum_k |v_k|,
||f||_W-1=sum_(k!=0)|f_k|/|k|.                          (7)
```

Leray contraction and the rotational or convective Fourier formula give

```text
||Q(x,y)||_W-1<=||x||_W||y||_W.                         (8)
```

The heat multiplier satisfies

```text
sup_(rho>0) rho exp(-rho^2 t)=(2et)^(-1/2),
||exp(t Delta)||_(W-1 to W)<=(2et)^(-1/2).              (9)
```

The exact rowwise center replay uses the `10^12` rational square-root grid
and proves

```text
sup_(0<=t<=T4)||a(t)||_W<C_*=10156910.                  (10)
```

The exact fraction-text digest is
`c531e7845258673b6ad2f6a1454f18c2075afefee728657b9828c01dbe711706`.
All 630 group maximum rates exceed `1/T4`.

The factor two in `Q(a,z)+Q(z,a)` and the ordered half-kernel simplex give

```text
||L^n||<=q_*^n/Gamma(n/2+1),
q_*=C_* sqrt(2 pi T4/e).                                (11)
```

Using `pi<22/7`, `e>19/7`, and the integer cap in (10),

```text
q_*^2<11347910282291/118750<9776^2.                    (12)
```

The strict comparison with the integer ceiling holds for `n>=1`. At `n=0`
both powers equal one; the certificate records equality rather than the false
claim `1<1`.

## 4. Direct source bounds and the complete linear tail

Each exact defect row is

```text
gamma t^d exp(-rt),
```

with `r>0`. There are degree counts

```text
d=0:130824, d=1:108392, d=2:7244,
```

The forcing rates range from `15223014` through `3686196908`; the kernel
maximum rates `max(|k|^2,r)` range from `15223014` through `7179321452`.

Two independent positive-kernel estimates are replayed. Heat contraction and
integration to infinity give

```text
sup_t||K[gamma t^d exp(-rt)]||_W
 <=|gamma| d!/r^(d+1).                                  (13)
```

The exact sum has digest
`955af804fb37163e43d041f2a699e63c28330ea83e5ebf00d2e6a292fbbd52a9`
and is strictly below `5578565277`.

The sharper B143 kernel bound gives

```text
sup_t||K[gamma t^d exp(-rt)]||_W
 <=|gamma| T4^d min(T4,1/max(|k|^2,r)).                 (14)
```

Every row selects the second branch. The exact sum has digest
`cf118efd8c1750075a3b2c589a39160f0bc0a5dc9b304a4e2aeb851532830650`
and is strictly below

```text
D0=4813321773.                                          (15)
```

Splitting even and odd indices in (11), enlarging the tail to a complete
positive series, and using `Gamma(m+1)=m!` gives

```text
sum_(n>=3) q_*^n/Gamma(n/2+1)
 <2 exp(9776^2).                                        (16)
```

Equations (15)--(16) prove (2). No condition `q_*<1` is needed: Volterra
factorial decay, not a geometric Neumann bound, supplies convergence.

## 5. Static coefficient energy portal

The exact launch coefficient square sum is

```text
S=||U0||_2^2
 =967008584927576231996621488774239040472640130
  /1282667061888222790430743663641849.                  (17)
```

Its digest is
`32802ac9ce4d7172f8bf9ef6a11c941e300b1fe18f6f5f6be09d7e747f4c6f96`,
and `868276^2<S<868277^2`.

The exact center has no row at either sign of `k0`; hence

```text
w_k0=u_k0.                                              (18)
```

Reality gives `u_-k0=conj(u_k0)`. The pair and Leray energy inequality imply

```text
2|u_k0(t)|^2<=||u(t)||_2^2<=S.                          (19)
```

The independently bracketed static rational cap is

```text
|u_k0(t)|<76745551053475001/125000000000
           =613964.408427800008.                        (20)
```

Its digest is
`ecc2534650740e74055c33b2fa9a54e689745b1a84e8bfd09d31bf2c4e3441df`.

## 6. Fixed-mode dynamics sharpen the portal

Let

```text
r(t)=|u_k0(t)|,
E(t)=sum_k|u_k(t)|^2,
lambda=|k0|^2=2970344.                                  (21)
```

For a fixed Fourier coefficient, the quadratic convolution is absolutely
summable under the energy bound. Mean zero removes the terms `p=0` and
`p=k0`. On the remaining index set, both Cauchy--Schwarz sequences have
squared norm `E-r^2`, so

```text
|Q(u,u)_k0|<=sqrt(lambda)(E-r^2).                       (22)
```

The weak coefficient equation has an absolutely continuous representative.
For almost every time,

```text
r'<=-lambda r+sqrt(lambda)(E-r^2)
   <=sqrt(lambda)(S-r^2).                               (23)
```

The unit mean-zero spectral gap and the Leray energy inequality also imply

```text
exp(2T)E(T)
 +2 integral_0^T exp(2t)(||grad u||_2^2-E(t))dt
 <=S.                                                   (24)
```

The Hermitian target pair contributes
`2(lambda-1)r^2` to the integrand in (24). Thus, with `R=r(T)`,

```text
2 exp(2T)R^2
 +4(lambda-1) integral_0^T exp(2t)r(t)^2dt
 <=S.                                                   (25)
```

Choose the exact upper square-root grid point

```text
K_+=4308671489/2500000>sqrt(lambda).                    (26)
```

Backward scalar comparison in (23) gives

```text
integral_0^T r(t)^2dt
 >=sum_(n>=1) R^(2n+1)/[(2n+1)K_+ S^n].                (27)
```

Indeed, the fastest admissible scalar ramp solves
`rho'=K_+(S-rho^2)`. Integrating that ramp backward from `rho(T)=R` to zero
gives

```text
(1/K_+)[sqrt(S) artanh(R/sqrt(S))-R]
=sum_(n>=1) R^(2n+1)/[(2n+1)K_+ S^n].
```

The comparison window is noncircular. The Hermitian pair-energy inequality
gives `R/sqrt(S)<=1/sqrt(2)`, where `artanh(x)<2x`; hence its duration is less than
`2R/(sqrt(lambda)S)`. The executable verifies the stronger exact rational
inequality

```text
2(76745551053475001/125000000000)/(1723 S)<T4,
```

using `1723<sqrt(lambda)`. Therefore the whole ramp lies inside `[0,T4]`.

Retain the first twenty positive terms in (27) and use
`exp(2T4)>1+2T4`. Every admissible `R>0` then obeys

```text
F20(R)=2(1+2T4)R^2
 +4(lambda-1)sum_(n=1)^20
   R^(2n+1)/[(2n+1)K_+S^n]
 <S.                                                     (28)
```

`F20` is strictly increasing for positive `R`. Exact fraction arithmetic
proves

```text
F20(76692557/125)-S>0.                                  (29)
```

The cap fraction digest is
`76a6cc5c758826e61917f2fc9b8ec9022dc18fb5581c6d4b3c044ba324a11223`;
the positive gap fraction digest is
`c11c6ec7860f37384f145f0858265dcc36303c83219b443808f394ffb8ad323c`.
Monotonicity of `F20` proves (3).

## 7. Identification of the omitted response

For fixed `k`, equation (22) makes the nonlinear Fourier forcing time
integrable. Testing the weak equation against that Fourier mode gives its
coefficientwise variation-of-constants formula. The center `a` has finite
Fourier support, so every coefficient involved in two finite substitutions
of (1) is well-defined in the energy class. Algebraically,

```text
w=y0+Lw+N(w)
 =y0+Ly0+L^2y0+L^3w+(I+L+L^2)N(w).                     (30)
```

Thus (4) is an identity for the actual Leray--Hopf coefficient. It is not an
existence argument and does not assume the linear Neumann series represents
the nonlinear solution.

B145 proves

```text
|p_k0(T4)|=|(y0+y1+y2)_k0(T4)|
 in [1145514.31971040524395068684682528631767339233044199579546057011033376901638283775085761667,
     1145514.31971040524395068684682528631767339233044199579546057011033376901638283775085794327].
                                                                    (31)
```

Since `h2=w-p`, the reverse and ordinary triangle inequalities, (3), and
(31) prove (5). The canonical annulus digest is
`2e6fb1289e1c66183409cf7c1b9f1b0770bae008eece0b37a25dd0e4b62a5909`.

## 8. Signed transverse corollary

Transversality at `k0` gives exactly

```text
p_y=p_x/5,  w_y=w_x/5,  h2_y=h2_x/5.                   (32)
```

The B145 prefix has

```text
Im p_x
 in [-1121393.30020012704065309696634812655826647425824929164941708672473044362841490628614041809,
     -1121393.30020012704065309696634812655826647425824929164941708672473044362841490628614009121].
                                                                    (33)
```

Combining (3) and (32), the minimal strict `10^-9`-grid cap is

```text
|w_x(T4)|<150406478727049/250000000
          =601625.914908196.                            (34)
```

Its digest is
`af15b33982c7e9f89dc81f2a526544a2f22ff745177301840ba3702e7be9bf2b`.
Equations (33)--(34) prove the directional requirements

```text
Im h2_x(T4)
 >519767.38529193104065309696634812655826647425824929164941708672473044362841490628614009121,

Im h2_y(T4)
 >103953.477058386208130619393269625311653294851649858329883417344946088725682981257228018242.
                                                                    (35)
```

This is genuine signed information, but it is not a contradiction. With only
transversality and endpoint energy, the radial annulus is support-optimal:
parallel and antiparallel transverse coefficients approach its two extrema.
A sharper result needs a time-resolved signed adjoint functional.

## 9. Dense rectangular resource boundary

The simple global diagonal-tail condition for the B133 rectangle is

```text
min(sqrt(2197/200)(R_h+1),M+1)>2(10156910).             (36)
```

The exact smallest cutoffs are

```text
R_h=6129027,  M=20313820.                               (37)
```

The implied full horizontal diamond and vertical interval contain at least

```text
30523503984177468333 scalar sites,
244188031873419746664 binary64 bytes.                   (38)
```

This is about `1.7767` billion 128-GiB memory blocks. It rules out
materializing this literal positive rectangle, not sparse, matrix-free,
signed, adjoint, or nonrectangular methods.

The separate raw nonlinear coefficient estimate remains too large:

```text
|KQ(w,w)_k0(T4)|<24433140254121/1723.                   (39)
```

The stored radius thresholds `44426.54` and `44432.58` are sufficient only;
neither has been proved for the correction.

## 10. Truth boundary

B146 proves a finite complete linear tail, a fixed-mode dynamical cap, a
large aggregate omitted-response annulus, and the signed corollary (35) for
the frozen B56 datum. It does not prove any of the following:

- a separate useful bound for `L^3w` or `(I+L+L^2)N(w)`;
- the B106 endpoint box or B106 path membership through `T4`;
- a strong or mild solution, or uniqueness, through `T4`;
- B95 entry or continuation;
- global smoothness of this datum;
- arbitrary-data regularity or the Clay Millennium problem.

Global Leray--Hopf weak existence is standard and is used only at its proper
energy-class scope.

## 11. Reproduction

The executable is
`src/ns_persistence/certification/tail_allowance.py`, exercised by
`tests/test_b146_tail_allowance.py`. The final mathematical and source-lock
digests are recorded by that test. The replay reconstructs the large direct
fractions rather than embedding them, uses exact cross multiplication for all
gates, and rejects promoted truth flags.

The pre-existing workspace `uv.lock` is not tracked. The project manifest is
pinned and source-locked, so the replay is fail-closed but not hermetic.
