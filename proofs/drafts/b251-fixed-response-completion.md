# B251 draft: fixed-response completion and exact source cross

## Status

B251 removes the 153 by 153 inverse from the B247 promotion gate.  For any
frozen 153 by 8 response matrix, completing the square gives a rigorous lower
matrix involving only eight response columns.  The response need not solve a
linear system, and the trial map need not be injective for this inequality.

For the exact-dyadic B249 trial, B251 also constructs the complete binary-head
source cross exactly as Gaussian rationals.  An independently reproduced
canonical encoding fixes those 153 by 8 values.

The accompanying 80-bit action calculation is an engineering pilot.  It
shows that a fully directed eight-column replay should fit easily inside the
available error budget, but it is not used as proof evidence here.  B251 does
not certify the analytic action, the final 8 by 8 lower matrix, an adjoint
kernel statement, a trajectory, Navier--Stokes regularity, or the Clay
problem.

## 1. Completion removes the inverse

Use the B247 normalized high space.  Let

\[
 H=\beta^2I+T^*T\succ0
\]

and let (f:\mathbb C^8\to H_Q) be the normalized low-to-high source.
For every bounded map (g:\mathbb C^8\to H_Q),

\[
 \begin{aligned}
 &f^*H^{-1}f-f^*g-g^*f+g^*Hg\\
 &\qquad=(H^{-1/2}f-H^{1/2}g)^*
              (H^{-1/2}f-H^{1/2}g)\succeq0.
 \end{aligned}
 \tag{1}
\]

Consequently

\[
 \boxed{f^*H^{-1}f\succeq f^*g+g^*f-g^*Hg.}
 \tag{2}
\]

This is an unconditional variational lower bound.  Solving the normal
equation only makes the right side sharper; it is not part of the theorem's
hypotheses.

Let (U:\mathbb C^{153}\to QL^2) be the B249 unnormalized trial, freeze any
(X\in\mathbb C^{153\times8}), put

\[
 Y=UX,\qquad V=D_Q^{1/2}U,\qquad g=VX=D_Q^{1/2}Y,
\]

and use

\[
 T=D_Q^{-1/2}A_qD_Q^{-1/2},\qquad C=U^*K=V^*f.
\]

Then

\[
 g^*f=X^*C,
 \tag{3}
\]

and the square roots cancel from the normal energy:

\[
 g^*Hg
 =\beta^2Y^*D_QY+(A_qY)^*D_Q^{-1}(A_qY).
 \tag{4}
\]

Combining B247's identity

\[
 \operatorname{Herm}(\mathcal F)
 =\beta[D_P+f^*H^{-1}f]
\]

with (2)--(4) gives the eight-column lower matrix

\[
 \boxed{
 L_X=\beta\left[
 D_P+C^*X+X^*C
 -\beta^2Y^*D_QY
 -(A_qY)^*D_Q^{-1}(A_qY)
 \right]
 \preceq\operatorname{Herm}(\mathcal F).
 }
 \tag{5}
\]

Thus a directed proof that (L_X\succ0) proves the current-profile adjoint
invertible through B247 and B233.  It requires no 153 by 153 directed inverse,
condition number, or solve residual.  B250's exact injectivity remains a true
independent result but is not required for (5).

## 2. Frozen response witness

The stored response is a 153 by 8 little-endian complex128 NPY array.  Its
entries are interpreted as exact Gaussian dyadics.  It was selected by the
single-thread B249 binary-head solve; the solve is discovery provenance only.
The file and raw C-order hashes are

```text
0896af337bd5b1251b9f9f6b7394673414a95fccf21a097f7237345dd5d82118
af7efa26648f357edce8ccbac96d2962fd9ef971d1807b1d0b9322b1eff20abc.
```

Its nondirected spectral norm is `13.799369631565202`.  Replacing the sampled
inverse correction by the completion expression changes the final matrix by
`7.0816182530810039e-22` in spectral norm and changes the displayed minimum
from `1.3245012774003493e-10` to `1.3245012774018703e-10`.  These values only
show that the frozen witness retains the discovered margin; equation (5), not
the floating solve, supplies validity.

## 3. Exact binary-head source cross

Let (b_{p,j}) be the sealed B234 binary64 profile coefficient interpreted
as an exact complex dyadic.  For a B233 low mode
(k_a=(n_a,m_a)), a high output (h=(r,s)), and
(ell=r-n_a\in\{\pm1,\pm2,\pm3\}), the binary-head source is

\[
 (K_J)_{h,a}
 =i\left[m_a-\frac{n_a}{\ell}(s-m_a)\right]
 b_{|\ell|,s-m_a}.
 \tag{6}
\]

Only (|s-m_a|\le513) occurs on the support of (U).  The exact cross is

\[
 (C_J)_{c,a}=\sum_h\overline{U_{h,c}}(K_J)_{h,a}.
 \tag{7}
\]

All needed profile real and imaginary components share the exact scale
(2^{-141}).  For trial column (c), let (e_c) be the minimum archive
scale exponent in that column; the 153 values range from `-62` through `-22`.
Because every (ell) divides six, (7) has the representation

\[
 (C_J)_{c,a}=\frac{2^{e_c-141}}6
   (R_{c,a}+iI_{c,a}),
 \qquad R_{c,a},I_{c,a}\in\mathbb Z.
 \tag{8}
\]

The largest real and imaginary numerators use 201 and 203 bits.  The source
census contains 49,152 low/output incidences, of which 49,128 have a nonzero
transport/profile product, and 9,216 distinct archived high rows.  The
coefficient census is the complete

```text
3 profiles x 1,027 shifts = 3,081 coefficients,
j = -513,...,513.
```

The canonical exact-cross SHA-256 is

```text
398c6229079a697809788985421c78d79bc97dde33185499b0c4264fb2723fe1.
```

The canonical fixed-profile integer SHA-256 is

```text
b5a21311355095064261d7d7d7beb61870456d25d7c7c45d89efb25d931f08bd.
```

The report directly binds the B233 low-mode order, the B234 binary-profile
constructor, the B242 exact interval source and certificate, the B245 shift
convention, the B247 theorem, the B249 trial source and archive, and the B250
source and report.  Its runtime reconstruction checks the profile window,
profile count, total and nonzero source incidences, unique rows, trial exponent
range, numerator widths, and both canonical hashes.

An independent implementation enumerated archive rows rather than the
low-mode/output loop and reproduced the exponent ranges, numerator widths,
censuses, and hash exactly.  Converting (8) once to binary64 gives source-cross
norm `13.804608751439313`; its maximum entry difference from B249's
square-root/BLAS replay is `3.8243920066937856e-14`.

## 4. Eight-column directed-action preflight

The full B249 action has 106,185,366 complex entries.  Equation (5) reduces
the active action to 5,552,176 entries, a factor of 19.125.  An 80-bit
long-double radix-two pilot used the B242 rational root enclosures, exact
linear-convolution indexing, and square-root-free output weights.  It reported

```text
maximum trial-response radius       1.965798e-11
maximum raw-action radius           1.046762e-09
action-Gram maximum entry radius    1.407605e-09
action-Gram maximum radius row sum  8.350910e-09
diffusion-Gram maximum row radius   2.173702e+01
final center minimum                1.3245012774007055e-10
wall time                           113.10 seconds
peak resident memory                9,107,148 KiB
process swaps                       0
```

After the factors in (5), the displayed action and diffusion radii contribute
about `8.36e-17` and `2.18e-23` to the final matrix.  The pilot used bounded
long-double BLAS reductions for two small reductions and has not received the
endpoint-by-endpoint hostile audit required for a certificate.  Its values are
therefore feasibility evidence only.

## 5. B249 analytic-preflight correction

The B251 audit found a defect in B249's explicitly nondirected analytic
preflight.  If (E_{p,1}) is the first coefficient-error moment for horizontal
shift magnitude (p), the transport multiplier requires

\[
 E_{1,1}+\frac{E_{2,1}}2+\frac{E_{3,1}}3.
 \tag{9}
\]

B249's recorded value instead used `E_(3,1)/30`.  Direct reconstruction from
the B242 rational intervals on `j=-768,...,768` gives

```text
E_(1,1) = 2.906759737854785e-15
E_(2,1) = 1.470203284620000e-19
E_(3,1) = 2.902274994273088e-15
sum E_(p,1)/p = 3.874258246110045e-15.
```

The corrected old B249-style nondirected estimates are

```text
action error              8.4980912135e-8
metric error              1.7191862569e-7
fixed-X analytic allowance 3.4701763555e-13.
```

They replace the B249 preflight's `6.6121018373e-8`, `1.3376456214e-7`,
and the resulting smaller final allowance.  This correction does not affect
B249's exact archive theorem, B250's exact coercivity theorem, or B251's exact
source cross.  It also does not consume the observed positive margin.  The
preferred B252 calculation will use direct directed norms of the eight-column
(Y=UX), for which the current nondirected locator is about `8.18e-14`, and
will recompute every coefficient, heat, alias, and omitted-tail moment as an
exact rational.

## Scope boundary and next gate

B251 proves (5), freezes one exact-dyadic response witness, and certifies the
binary-head source cross (8).  It does not promote the pilot to interval
proof, enclose the intended analytic profile, prove (L_X\succ0), decide the
adjoint kernel, decide external source compatibility, construct a stationary
root, control a Navier--Stokes trajectory, prove global regularity, or solve
the Clay problem.

The next gate is a fail-closed endpoint replay of the eight response columns:
explicit real long-double interval operations, B242 root containment, a direct
convolution sentinel, directed accumulation of both quadratic Grams, exact
analytic-profile error moments on the `513` and `768` windows, and a frozen
8 by 8 dyadic congruence/Gershgorin positivity test.

B252 will require the quantitative acceptance condition

\[
 \lambda_{\min}(L_X)\ge g_B/u_P\ge10^{-10},
\]

not merely a positive floating eigenvalue.  Here (g_B) is the exact interval
Gershgorin floor of the preconditioned lower matrix and (u_P) is a proved upper
bound for (\lambda_{\max}(P^*P)).  Against the current center locator, the
fail-early final-scale allocations are `1e-12` for finite action enclosure,
`1e-15` for diffusion, `5e-13` for the complete corrected analytic bridge,
zero for the exact source, and `1e-12` for final interval/congruence widening.
These allocations are engineering stop gates only; they cannot replace the
direct proof of (g_B/u_P\ge10^{-10}).
