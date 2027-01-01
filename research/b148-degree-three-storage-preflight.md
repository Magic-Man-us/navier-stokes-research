# B148 degree-three interaction-graph storage preflight

Date: 2026-08-30
Status: selected-pair no-go and infinite cubic boundary certified; finite/tail
extension remains open

## Why B147 points here

B147 rejects the fixed target covector plus scalar total-energy universal
full-state Rayleigh comparison. The obstruction is a quadratic monomial on the
physical quartet

```text
e=(0,0,1),
r1=k0-e.
```

Another linear covector cannot cancel this monomial: Fourier convolution fixes
its output at `k0`, so only the terminal target covector sees it. A diagonal or
general quadratic Fourier weight can cancel it through a normal-form term, but
the nonlinear derivative of that storage creates a cubic remainder. Scalar
energy alone cannot absorb the resulting amplitude growth.

The smallest structurally new ansatz is therefore a finite Fourier-cylinder
polynomial through degree three.

## Legally available weak-solution identity

For a finite Fourier-cylinder polynomial `P(s,u)`, every coefficient entering
`P` is absolutely continuous along a Leray--Hopf solution. Its finite-
dimensional chain rule is exact. With `s=T4-t`,

```text
F(t)=<Phi(t),u(t)>+P(T4-t,u(t))+beta(T4-t)E(t)
```

obeys

```text
F'
 <=q b_Psi(u,u)
   -partial_s P
   +DP[-Lambda u+Q(u,u)]
   -beta' E-2 beta D.
```

This uses only coefficientwise weak NSE and the global Leray energy
inequality. B148 may not assume a modewise energy inequality, enstrophy
equality, finite support invariance, or a non-scalar infinite-dimensional
quadratic inequality.

## Degree-two cancellation layer

Let `B2(u)` be the complete real-Hermitian contribution of the unordered pair
`{e,r1}` to `b_Psi(u,u)`. Its heat rate is

```text
A2=|e|^2+|r1|^2=lambda+2.
```

Choose

```text
P2(s,u)=g(s)B2(u),
g'+A2 g=q,
g(0)=0,
g(s)=[exp(-lambda s)-exp(-(lambda+2)s)]/2.
```

Then the target quadratic monomial cancels exactly:

```text
q B2-partial_s P2+DP2[-Lambda u]=0.
```

The launch has no `r1` coefficient, so this storage also vanishes at the
initial endpoint.

## The degree-two-only stop gate

The nonlinear derivative creates

```text
g(s)R3(u),
R3(u)=DB2(u)[Q(u,u)].
```

Use

```text
r2=k0-2e,
a=k0,
b=(1690,338,0),
u_+/-e=x a,
u_r2=i z b,
u_-r2=-i z b.
```

The proposed exact replay target is

```text
Q_r1(u_e,u_r2)+Q_r1(u_r2,u_e)=lambda b,
R3(u)=1690 lambda^2 x^2 z.
```

At `x=z=251`, the proposed ledger is

```text
E=4 lambda 251^2=748538569376<868276^2,
R3/E=314997555340,
2D/E=lambda+5=2970349.
```

Independent exact replay confirmed these identities. Every scalar multiplier
accompanying `P2` and enforcing a universal full-state comparison must obey

```text
beta'+2970349 beta>=314997555340 g(s).
```

The exact rational comparison yields

```text
beta(T4)
>128988243601809970616644036467024669
 /115613194740999100820425029313374500000,
beta(T4)868276^2>841120699.0879885....
```

This is far above the B146 cap and rejects this selected-pair quadratic normal
form plus scalar energy. It does not reject other quadratic storages or finite
degree-three repairs below.

## Why one cubic layer does not yet close

For the displayed `(e,e,r2)` monomial alone, let `C3,witness` denote its
Hermitian cubic polynomial and set

```text
A3=2|e|^2+|r2|^2=lambda+6,
P3,witness(s,u)=h(s)C3,witness(u),
h'+A3 h=g,
h(0)=0,
h(s)=[2exp(-lambda s)-3exp(-(lambda+2)s)+exp(-(lambda+6)s)]/24.
```

This cancels the displayed cubic orbit. The family below has the symmetry
`A_n=A_(-n-1)`, so the same coefficient `h` also solves the normal-form ODE
for the distinct `n=-2` member if that orbit is added to the storage. The
actual `P3,witness` does not contain that orbit. It vanishes on the frozen
launch because `r2` is absent, but it does not cancel the complete `R3`.

Indeed,

```text
R3=DB2[Q]
```

contains terms such as `B2(Q_e,u_r1)` and `B2(u_e,Q_r1)`, while each
`Q_j` sums over every lattice split `(m,j-m)`. Their cubic heat sums vary with
`m`, so no single coefficient `h` solves the normal-form equation for all of
them. Treating `R3` as one finite cylinder or one heat eigenspace would be a
false closure.

More precisely, the two infinite cubic families have heat rates

```text
A_m^(e)=|m|^2+|e-m|^2+|r1|^2,
A_m^(r1)=|e|^2+|m|^2+|r1-m|^2.
```

The selected `(e,e,r2)` monomial is only the second-family case `m=e`.

The witness storage also generates a quartic term

```text
h(s) DC3,witness(u)[Q(u,u)],
```

but the uncancelled infinite cubic remainder comes first. B148 must own that
remainder before any quartic claim.

## Certified packet and next executable gate

The B148 certificate completes the first four items:

1. it reconstructs the full-fiber `B2` cancellation and the `g` identity;
2. it replays the cubic witness with physical Hermitian normalization;
3. it proves the selected-pair-plus-scalar-energy no-go with exact rational
   exponential bounds; and
4. it reconstructs the selected `h` identity, the `n=1,-2` heat block, the
   incompatible `n=2` rate, and an infinite nonzero cubic subfamily.

The next extension must:

5. enumerate the exact cubic monomials in `DB2[Q]`, indexed by their lattice
   split and heat sum. Prove a finite/tail decomposition before introducing
   any full cubic storage.
6. For a finite Hermitian/permutation-closed set `J`, solve a separate
   `h_j'+A_j h_j=g` for every retained cubic monomial and construct the legal
   finite cylinder `P3^J=sum_j h_j C_j`.
7. Evaluate the complete residual

   ```text
   G_J=q(b_Psi-B2)
       +g(R3-R3^J)
       +sum_(j in J) h_j DC_j[Q].
   ```

   A witness test must include every surviving quadratic, cubic, and quartic
   term; it may not isolate only the newest degree.
8. Only after the infinite cubic remainder is owned, enumerate and bound the
   quartic convolution tail generated by the finite-core cubic storage.
9. Emit exactly one fail-closed outcome:

   - `DegreeThreeResidualWitnessObstruction` if one rational physical field
     forces the complete `G_J` cost above the threshold;
   - `InfiniteCubicTailObstruction` if no exact finite/tail normal-form bound
     can own `R3-R3^J` below the threshold;
   - `QuarticWitnessObstruction` if the cubic tail closes but one rational
     physical field forces the remaining full residual above the threshold;
   - `FiniteTailBoundFailure` if the declared outward finite/tail bound misses
     the threshold; or
   - `DegreeThreeStorageImprovement` only after exact rational comparison gives
     strict cost below the threshold.

Floating optimization may scout coefficients but cannot promote an outcome.
No B148 result may imply B106 entry, strong existence, uniqueness,
continuation, arbitrary-data or global regularity, or a Clay solution.
