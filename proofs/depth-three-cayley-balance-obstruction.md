# The depth-three Cayley shell has no balanced launch

## Exact scope

B43 reduces a favorable second-jet launch to finding high-shell scalar data with `Q=0` and
`C!=0`. This note applies that reduction to the exact depth-three Cayley geometry from B41. The
result is an obstruction stronger than a failed rational search: for arbitrary nonzero complex
base coefficients on the three Cayley generators, the signed first-jet form is strictly positive
definite on the entire 52-mode shell. Thus this geometry contains no nonzero balanced scalar at
all.

The same-shell graph still has exact simple-path depth three, and the cubic-return form is not
identically zero. What fails is the balance equation before base-strength amplification can be
used. This is not a centered-P1 theorem or counterexample, a result for other shells or base
supports, a global regularity theorem, or a solution of the Clay problem.

## Depth-three geometry and phase conventions

Identify planar lattice points with Gaussian integers. The four high-shell vertices are

```text
k_0=(15625,    0),
k_1=(15000, 4375),
k_2=(13175, 8400),
k_3=(10296,11753),                                         (1)
```

and the three base generators are

```text
p_1=(- 625,4375),
p_2=(-1825,4025),
p_3=(-2879,3353).                                         (2)
```

They obey

```text
|k_j|^2=R^2=25^6=244140625,
|p_l|^2=r^2=2*25^5=19531250.                              (3)
```

Let `p^perp=(-p_2,p_1)`. Every real divergence-free base supported on these three Hermitian pairs
has unique coefficients `a_1,a_2,a_3 in C` such that

```text
hat v(p_l)=a_l p_l^perp,
hat v(-p_l)=conjugate(a_l) p_l^perp.                       (4)
```

The second line deliberately retains `p_l^perp`, rather than writing `(-p_l)^perp`; it is the
Hermitian conjugate of the first velocity coefficient. Assume all three `a_l` are nonzero, as is
required to retain every edge of the depth-three path. Because every base mode lies on one shell,
the horizontal Euler nonlinearity vanishes after Leray projection.

For a scalar coefficient `z_j=hat b(k_j)`, reality requires

```text
hat b(-k_j)=conjugate(z_j).                                (5)
```

The complete Hermitian same-shell graph component containing the path is therefore

```text
S_chain={+-k_0,+-k_1,+-k_2,+-k_3}.                        (6)
```

## Complete shell and collision census

Exact sum-of-two-squares enumeration finds 52 lattice modes on `|k|^2=R^2`. Under the six signed
base generators, their same-shell graph has exactly

```text
k_0 <-> k_1 <-> k_2 <-> k_3,
-k_0 <-> -k_1 <-> -k_2 <-> -k_3,                         (7)
```

plus 44 isolated vertices. Thus (6) is the complete Hermitian closure of the depth-three
component, not a truncation of a larger same-shell component.

All base couplings on the radius shell are nonzero. The `52*6` convolution pairs therefore give
312 active source edges. Exact integer addition gives 304 distinct outputs: 296 unique outputs
and eight double collisions. Four double collisions have zero radial gap,

```text
k_1=k_0+p_1=k_2-p_2,
k_2=k_1+p_2=k_3-p_3,                                      (8)
```

together with their negatives. The remaining four are the Hermitian pairs of

```text
m_02=k_0+p_2=k_2-p_1=(13800,4025),
m_13=k_1+p_3=k_3-p_2=(12121,7728),                        (9)

|m_02|^2-R^2=|m_13|^2-R^2=Delta=-37500000.
```

There are no other collisions. In particular, every mode outside (6) contributes only diagonal
terms to the first-jet quadratic form.

This census also closes the off-shell shortcut question. The complete shortest positive-word
diagram from `k_0` to `k_3` is

```text
depth 0:  k_0
depth 1:  k_1,  m_02,  n_0=k_0+p_3=(12746,3353)
depth 2:  k_2,  m_13,  n_1=k_0+p_2+p_3=(10921,7378)
depth 3:  k_3.                                             (10)
```

The six shortest terminal words are the six positive permutations of `p_1,p_2,p_3`. Only the
ordered word `(p_1,p_2,p_3)` remains on the high shell at both intermediate steps. The other five
use (9) or the two modes `n_0,n_1`, whose gap is `-70437500`. No word of length one or two reaches
`k_3`, so the off-shell routes do not shorten the exact depth.

The actual time jet retains that word depth. Launch the scalar only at `+-k_0`, with
`hat b(k_0)=z_0`. Then the terminal coefficient and its first two actual Navier--Stokes time jets
vanish:

```text
hat b(k_3,0)=partial_t hat b(k_3,0)
             =partial_t^2 hat b(k_3,0)=0.                 (11)
```

Diffusion and the time derivatives of the decaying base contain fewer than three transport
steps, so they cannot reach `k_3`. The third jet is the exact nonzero sum of all six shortest
transport words. In the velocity convention (4), it is

```text
partial_t^3 hat b(k_3,0)
 =-i*1399087414360046386718750*a_1a_2a_3 z_0.             (12)
```

For the natural stream normalization `hat v(p_l)=i beta_l p_l^perp`, so that `a_l=i beta_l`, the
same identity becomes

```text
partial_t^3 hat b(k_3,0)
 =-1399087414360046386718750*beta_1beta_2beta_3 z_0.       (13)
```

Thus the obstruction below does not arise from losing the terminal depth or its first nonzero
jet.

## Arbitrary-phase first-jet form

Let

```text
d_(jl)=det(p_l,k_j).
```

The exact determinant table, with rows `k_0,...,k_3` and columns `p_1,p_2,p_3`, is

```text
[-68359375, -62890625, -52390625]
[-68359375, -68359375, -62890625]
[-62890625, -68359375, -68359375]
[-52390625, -62890625, -68359375].                        (14)
```

Put `A=-v dot grad`, `g=(H-R^2)Ab`, and

```text
Q=(Ab,g).
```

For one Hermitian scalar pair, pairing the `+p_l` and `-p_l` children gives the B41 positive
diagonal coefficient

```text
q_j=4r^2 sum_(l=1)^3 |a_l|^2 d_(jl)^2.                    (15)
```

Only the two inward collisions (9) produce cross terms. With

```text
h_02=2 Delta d_(02)d_(21)a_1a_2,
h_13=2 Delta d_(13)d_(32)a_2a_3,                          (16)
```

the complete form on (6) is

```text
Q_chain
 =sum_(j=0)^3 q_j|z_j|^2
  +2 Re(h_02 z_0 conjugate(z_2)+h_13 z_1 conjugate(z_3)). (17)
```

Equations (15)--(17) retain every complex phase. The absence of conjugation on `a_1a_2` and
`a_2a_3` follows from the Hermitian convention (4): the two colliding coefficients use `+p_l`
and `-p_j`, respectively.

The variables split into two Hermitian blocks, `(z_0,z_2)` and `(z_1,z_3)`. Select from `q_0`
the `a_2` summand and from `q_2` the `a_1` summand. Then

```text
q_0q_2-|h_02|^2
 >=4[4(r^2)^2-Delta^2]
     |a_1a_2 d_(02)d_(21)|^2.                             (18)
```

Exactly the same argument, selecting the `a_3` and `a_2` summands, gives

```text
q_1q_3-|h_13|^2
 >=4[4(r^2)^2-Delta^2]
     |a_2a_3 d_(13)d_(32)|^2.                             (19)
```

The common radial constant is strictly positive:

```text
4(r^2)^2-Delta^2=119628906250000>0.                       (20)
```

All `q_j` are positive, and all selected base coefficients and determinants are nonzero. Hence
both `2 by 2` blocks are strictly positive definite for arbitrary nonzero complex base
coefficients.

Every one of the other 44 shell modes has globally unique children. Its contribution is therefore
exactly its positive single-seed diagonal (15), with no cross term to any other scalar mode.
Combining this observation with (18)--(20) proves

```text
boxed:
Q(b)>0 for every nonzero real scalar b supported on |k|^2=25^6.  (21)
```

This is a statement about the entire 52-mode shell, not only the eight-mode chain support.

## Canonical exact `Q,N,C` forms

For an independently replayable ledger, take the canonical real base `a_1=a_2=a_3=1` and write
`z_j=x_j+i y_j`. Define

```text
N=||g||_2^2,                  C=3(g,A^2b).                (22)
```

Exact Fourier convolution reduces the three forms to

```text
Q/F_Q
 =316897(|z_0|^2+|z_3|^2)
  +370625(|z_1|^2+|z_2|^2)
  -211600 Re(z_0 conjugate(z_2)+z_1 conjugate(z_3)),

F_Q=2803802490234375000,                                  (23)

N/F_N
 =587815588801(|z_0|^2+|z_3|^2)
  +306781640625(|z_1|^2+|z_2|^2)
  +79350000000 Re(z_0 conjugate(z_2)+z_1 conjugate(z_3)),

F_N=280380249023437500000,                                (24)

C/F_C
 =2[Im(conjugate(z_0)z_1)-Im(conjugate(z_2)z_3)],

F_C=3319694353866577148437500000000.                      (25)
```

The two canonical `Q/F_Q` blocks have positive diagonal entries and determinant

```text
316897*370625-105800^2=106256310625>0,                    (26)
```

which is the fixed-base specialization of (18)--(20). The cubic return is genuinely nonzero: for
`(z_0,z_1,z_2,z_3)=(1,i,1,1)`, all four scalar pairs are active and

```text
Q=3262067184448242187500000,
N=523902960684288024902343750000000,
C=6639388707733154296875000000000.                        (27)
```

Thus `C!=0` is available on this transport graph, but never on the balanced cone because (21)
makes that cone contain only the zero scalar.

## Truth boundary

- The exact depth-three same-shell path survives, and five additional shortest routes use
  off-shell intermediate modes without reducing the terminal word distance.
- For all three active Cayley base pairs and arbitrary nonzero complex base coefficients, `Q` is
  strictly positive definite on the entire radius shell.
- Consequently there is no rational or Gaussian-rational `Q=0,C!=0` packet here; in fact there is
  no nonzero complex-amplitude balanced packet.
- The obstruction does not cover another base shell, another set of base directions, scalar data
  on multiple radii, a three-dimensional helical base, or a time-dependent preparation.
- It supplies no centered window estimate, persistence time, or critical Morrey control and is
  not a centered-P1 theorem or counterexample.
- No finite-time blowup, terminal continuation, global regularity theorem, or Clay problem
  solution follows.
