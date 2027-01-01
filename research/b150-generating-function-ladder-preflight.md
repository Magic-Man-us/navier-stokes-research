# B150 all-degree generating-function ladder preflight

Date: 2026-08-30
Status: core ladder and Fock gates closed; off-ladder residual remains open

## Preflight resolution

The central conjecture survived exact hostile review in a stronger
bidirectional form. The complete `+e` and `-e` shifts both have multiplier
`-i lambda`, so the chain-index generating equation has a purely imaginary
potential and contracts in `L2`. A bivariate Fock series indexed by the two
shift counts is entire and exactly sums every finite normal-form degree.

The closed proof is
[`proofs/b150-fock-ladder-resummation.md`](../proofs/b150-fock-ladder-resummation.md).
The remaining gate is no longer convergence of the ladder. It is the signed
full-state defect `D_xV[F_e]+D_cV[R]` contributed by all off-ladder
interactions and complementary polarizations.

## Why the next degree is probably the wrong object

B147, B148, and B149 expose the same mechanism at consecutive degrees.

```text
degree 1: terminal heat covector,
degree 2: selected pair normal form,
degree 3: infinite one-dimensional cubic normal form,
degree 4: exact adverse ladder residual.
```

Adding one degree at a time risks reproducing an endless homological ladder.
The more promising object is the generating function of the whole chain. Its
phases may preserve cancellation that is destroyed by termwise absolute
values.

## Exact candidate ladder

Let

```text
r_d=k0-d e,
a=k0,
b=(1690,338,0).
```

The B149 calculations suggest the all-index symmetrized recurrence

```text
S_(r_(d-1))(e,a;r_d,b)=-i lambda b.
```

If this identity holds for every integer `d`, then recursive substitution
gives

```text
V_(r_(d-j))=(-i lambda)^j V_(r_d).
```

In particular, a degree-`m` target monomial with `m-1` low factors and one
`r_(m-1)` factor has linear heat rate

```text
A_m=(m-1)|e|^2+|r_(m-1)|^2
   =lambda+m(m-1).
```

The first values are exactly the observed rates

```text
A_1=lambda,
A_2=lambda+2,
A_3=lambda+6,
A_4=lambda+12.
```

Both the recurrence and its complete real-Hermitian normalization must be
replayed before promotion.

## Heat-coefficient hierarchy

Define the zero-initial normal-form coefficients by

```text
h_1(s)=exp(-lambda s),
h_m'+A_m h_m=h_(m-1),
h_m(0)=0,  m>=2.
```

Their Laplace transforms would be

```text
H_m(z)=product_(j=1)^m [z+A_j]^-1.
```

Positivity and repeated convolution give the elementary entire-series bound

```text
0<=h_m(s)<=s^(m-1)/(m-1)!.
```

This factorial is the first evidence that the whole ladder may define a
nonpolynomial functional even though every finite truncation exposes a next
rung. It is not yet a useful energy-ball bound: combining it with absolute
values produces an exponential in the field amplitude, far above the B146
budget.

## Generating PDE

Set

```text
F(z,s)=sum_(m>=1) h_m(s) z^(m-1),
D=z partial_z.
```

Formal coefficient matching gives

```text
partial_s F+lambda F+(D^2+D)F=zF,
F(z,0)=1.
```

After `G=exp(lambda s)F`,

```text
partial_s G=-(D^2+D)G+zG,
G(z,0)=1.
```

On a complex circle `z=rho exp(i theta)`, analyticity turns `D` into
`-i partial_theta`, so the hierarchy becomes a one-dimensional parabolic
equation with complex potential. The physical ladder phase corresponds to an
imaginary argument such as `z=-i lambda x`. A successful theorem must exploit
that phase or another skew structure; the absolute estimate
`|F|<=exp(|z|s)` is numerically useless on the B146 energy ball.

## Conceptual interpretation

Repeated interaction with the low vertical mode is an exponentiated transport
chain. The generating function may therefore be a Fourier representation of
a shear-coordinate pullback, not an unrelated infinite polynomial. This
connects B150 to the B124 shear attempt: the task is to identify which part of
the projected cross-curl dynamics exponentiates unitarily and which residual
is the genuine stretching/projection defect.

This viewpoint offers three possible exits.

1. **Skew resummation.** The `(-i)^m` phase turns exponential absolute growth
   into a bounded oscillatory propagator.
2. **Parabolic angular smoothing.** The `m(m-1)` heat rate controls the
   analytic generating variable strongly enough to own Fréchet derivatives.
3. **Exact conjugacy plus defect.** Sum the transport ladder exactly and
   estimate only the lower-dimensional projection/stretching defect.

Each possibility can also fail. Complex diffusion may move the evaluation
into sectors with positive real potential; the functional may be entire but
astronomically large; or the non-ladder lattice families may destroy the
closed scalar generating equation.

## Carleman--Fock interpretation

This hierarchy can be viewed without treating the original PDE as the main
object. A quadratic dynamical system

```text
u'=L u+B(u,u)
```

becomes a linear system after the Carleman lift

```text
U=(1,u,u tensor u,u tensor u tensor u,...).
```

Finite polynomial storage is a finite-support covector in the dual lifted
space. The B147--B149 ladder is one exact ray of the infinite adjoint
Carleman generator. On that ray, viscosity supplies the diagonal degree cost

```text
m(m-1)
```

after removing the common target heat, while repeated nonlinear interaction
is a shift between neighboring degrees.

The outside-the-PDE question is therefore:

> Is there a factorially weighted dual Fock norm in which the full adjoint
> Carleman generator is dissipative or has an explicit small growth bound,
> while the frozen launch and terminal observable both define continuous
> vectors?

For the scalar ladder, weights with ratios comparable to

```text
w_m/w_(m-1) proportional to m^2/c^2
```

turn a constant shift of size `c` into degree-linear coupling, which can in
principle be absorbed by degree-quadratic damping. The danger is duality: a
weight that makes the generator tame may make coherent evaluation at the
physical energy radius discontinuous. The exact acceptance gate is not just
generator dissipativity but simultaneous finiteness of the lifted state and
terminal covector norms with a product below the B146 budget.

This formulation also exposes why a ladder-only success is insufficient. The
full Navier--Stokes Carleman generator branches over every Fourier split. Its
degree damping, lattice multiplicity, and Leray projection must be controlled
in the same weighted space; otherwise the one-ray Fock estimate is only a
model theorem.

## First exact gates

1. Replay `S_(r_(d-1))(e,a;r_d,b)=-i lambda b` symbolically for arbitrary
   `d`, not just finitely many samples.
2. Derive the precise degree-`m` Hermitian coefficient and determine whether
   combinatorial multiplicities introduce `m!`, cancel it, or change the
   generating convention.
3. Prove the heat hierarchy and generating PDE on a declared Banach space.
4. Determine the maximal complex domain reached by the physical energy ball
   and bound both the functional and its Fréchet derivative there.
5. Compare the generating object with the exact shear pullback and isolate
   the Leray-projection/stretching defect.
6. Test whether every finite-degree truncation plus scalar energy has a
   next-rung obstruction with an explicit all-degree formula.
7. Map the other cubic/full-lattice families into the generating variables or
   prove that they require a genuinely higher-dimensional object.
8. Formulate the full adjoint Carleman generator and solve the simultaneous
   weight problem: nonlinear shift boundedness, viscous coercivity, launch
   continuity, terminal continuity, and a product below the B146 budget.

## Promotion boundary

B150 proves the exact bidirectional ladder equation, homogeneous contraction,
entire Fock resummation, and full energy-space defect identity. It does not
prove a favorable defect sign or B146-budget bound, endpoint improvement,
B106 or B95 entry, strong existence, uniqueness, continuation, global
regularity, arbitrary-data result, or Clay solution.
