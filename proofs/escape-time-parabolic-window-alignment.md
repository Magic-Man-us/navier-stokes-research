# The essential-frequency cutoff and the heat margin share one parabolic clock

## Exact scope

The B26 absorption theorem needs a high-frequency observation window with `K^2 T` bounded below.
A possible concern is that a cutoff needed near a singular time may grow so quickly that no such
window remains. A frequency-localized regularity theorem of Bradshaw and Grujic supplies a
different conclusion: its upper essential frequency and its subcritical local lifespan have
exactly reciprocal parabolic scales.

The calculation below is exact once the cited theorem's constants are fixed. It removes a scale
mismatch; it does not transfer the B26 scalar history to the theorem's dyadic velocity hypothesis.
That observability bridge remains open. This note proves no continuation or regularity theorem and
does not solve the Clay Millennium problem.

## Primary-source input

Fix `0<epsilon<1` and put

```text
M=||u(t_0)||_(Bdot^(-epsilon)_(infinity,infinity)).
```

Bradshaw--Grujic define the upper essential index by

```text
J_high=log_2(c_1 M^(1/(1-epsilon))),                    (1)
```

and quote a subcritical strong-solution lifespan

```text
T_*=(c_0/M)^(2/(1-epsilon)).                            (2)
```

Their smoothing interval is the second half

```text
[t_0+T_*/2,t_0+T_*],                                   (3)
```

on which frequencies at and above `J_high` are suppressed. Their regularity theorem leaves only
the finite interval from `J_low` to `J_high` to be checked at finitely many later times. The exact
source locations and downloaded TeX hash are recorded in `sources/README.md`.

The cited theorem is on `R^3` with viscosity normalized to one. The algebra below uses the same
normalization. A periodic analogue and the passage to the normalized-shape observables are
separate obligations.

## Exact parabolic alignment

Let the nominal spatial frequency represented by (1) be

```text
K_nom=c_1 M^(1/(1-epsilon)).                            (4)
```

Use the remaining half-lifespan as an observation window:

```text
T_window=T_*/2.                                         (5)
```

Equations (2), (4), and (5) give the exact cancellation

```text
K_nom^2 T_window
 =(c_1^2/2) M^(2/(1-epsilon))
             (c_0/M)^(2/(1-epsilon))
 =(c_1^2/2)c_0^(2/(1-epsilon)).                         (6)
```

The right-hand side is independent of `M`. Hence it neither vanishes nor diverges merely because
the subcritical norm grows at a putative singular time.

The nominal frequency is not yet the spectral lower edge required by B26. The source uses
`phi_j(xi)=phi(2^(-j)xi)` with `supp phi` contained in
`{1/2<=|xi|<=2}`. Put

```text
j_0=ceil(J_high),                 K_spec=2^(j_0-1).
```

Then all blocks with `j>=j_0` are supported above `K_spec`, and dyadic rounding gives

```text
K_nom/2<=K_spec<K_nom,
K_spec^2 T_window
 >=(c_1^2/8)c_0^(2/(1-epsilon)).                        (6a)
```

The factor four in (6a) is essential bookkeeping; the nominal identity (6) cannot itself be used
as the spectral-gap constant.

The B26 finite-window heat factor is strictly absorbable when

```text
K^2 T>(1/2)log(6/5).                                    (7)
```

A convenient rational sufficient condition is `K^2 T>=1/8`: the positive exponential series
gives `exp(1/4)>1+1/4=5/4>6/5`, and therefore
`exp(-2K^2T)<=exp(-1/4)<5/6`. The cutoff constant `c_1` in a high-frequency suppression statement
may be enlarged without weakening that statement. Thus it can simultaneously satisfy its source
condition and the conservative support-edge condition

```text
(c_1^2/8)c_0^(2/(1-epsilon))>=1/8.                      (8)
```

This proves that the known high-frequency cutoff can be placed inside the strict B26 heat margin
on its natural local-existence window. No additional power of the growing norm is lost.

With viscosity restored, the B26 clock is `theta=nu(t-t_0)`. Equivalently rescale velocity by
`u=nu U`; the equation for `U` in `theta` has unit viscosity, so (6)--(6a) give the relevant
nondimensional product.

## What this changes, and what it does not

This alignment suggests a three-band proof architecture:

1. energy controls sufficiently low velocity frequencies;
2. local subcritical smoothing controls frequencies above `J_high` after half a lifespan;
3. only the finite, moving essential window between `J_low` and `J_high` requires new observation.

That is narrower than asking one fixed history Gramian to control the whole tangent Hilbert space,
which is impossible because the single-vector Gramian is trace class. It also avoids assuming a
uniform high Sobolev norm merely to manufacture a tail estimate.

It does **not** yet close the argument. In particular:

- the source controls dyadic velocity blocks in a Besov norm, whereas B26 controls a scalar
  history built from the normalized covector `h` and material velocity `W`;
- a velocity upper-tail estimate does not imply the relative source-to-signal estimate needed to
  perturb the sharp `1/sqrt(6)` heat constant;
- the normalized trajectory must remain on a positive-stretching, constant-rank chart throughout
  the observation window;
- the base time must align with the threshold geometry used by the persistence argument;
- the finite essential window still needs a quantitative Gramian lower bound and protection
  against scalar cancellation between blocks; and
- the cited theorem is stated on `R^3`, so a periodic version must be proved or cited before it is
  used on the present torus.

The exact advance is therefore the scale cancellation in (6), with the conservative spectral
edge in (6a): subcritical local smoothing and the B26 heat absorption mechanism do not compete for
incompatible time scales. The missing theorem is a frequency-resolved observability bridge on the
essential window, not a stronger generic smoothing claim.
