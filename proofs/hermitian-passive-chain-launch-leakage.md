# Hermitian launch leakage obstructs the one-shell passive chain

## Exact scope

B40 identified a growing-depth causal chain as the first scalar mechanism capable of defeating the
centered parabolic prefactor. This packet tests its most direct Fourier realization: a real
one-shell two-dimensional Euler base transporting one real vertical scalar seed. The intended
same-shell Cayley chains really do have exact word depths three, four, and five. Nevertheless,
reality forces every base mode to bring its Hermitian conjugate. Those conjugate edges create
off-shell scalar sidebands and a strictly positive first stretching derivative.

For the natural sharp observation containing the base while excluding the seed and every
first-generation sideband, the full B30 division-free signal also has a nonzero first jet. Hence
this ansatz cannot realize the depth-`d` vanishing signal jet required by the B40 scalar oracle for
any `d>=2`.

The theorem is an obstruction only for a single real scalar seed over a real one-shell 2D base. It
does not exclude multi-seed cancellations, three-dimensional helical bases, sequence-dependent
profile narrowing, every growing-depth Fourier construction, centered-P1 failure, finite-time
blowup, global regularity, or the Clay problem.

## Exact 2D3C dynamics

At unit viscosity on the periodic three-torus write

```text
u(x,t)=(v_1(x_1,x_2,t),v_2(x_1,x_2,t),b(x_1,x_2,t)).        (1)
```

Let the horizontal stream function be real and supported on one positive shell:

```text
v=grad^perp psi=(-partial_2 psi,partial_1 psi),
supp hat psi subset {|p|=r},                         r>0.   (2)
```

Its scalar vorticity is `Delta psi=-r^2psi`, so `v dot grad(Delta psi)=0`. The horizontal Euler
nonlinearity is a pressure gradient and vanishes after Leray projection. Therefore the actual
Navier--Stokes solution satisfies

```text
v(t)=exp(-r^2t)v(0),
b_t+v dot grad b=Delta b.                                  (3)
```

The vertical component is a passive scalar, but the complete field is an exact global-forward
2D3C Navier--Stokes solution.

At launch take one real Hermitian scalar pair

```text
b_0=a exp(i k dot x)+conjugate(a)exp(-i k dot x),
|k|=R>r.                                                    (4)
```

Let `A(t)=-v(t) dot grad=exp(-r^2t)A_0`, where `A_0=A(0)` is skew-adjoint in `L^2`, and let
`H=-Delta`. The vertical contribution to the stretching is

```text
T_b(t)=(Hb,A(t)b).                                         (5)
```

Because `b_0` lies on one `H` eigenshell, `(Hb_0,A_0b_0)=0`, so `T_b(0)=0`.

## Hermitian backward-edge theorem

Choose one positive representative from every base pair and write

```text
hat v(p)=v_p,       hat v(-p)=conjugate(v_p),       p dot v_p=0.
```

The passive transport coefficient from `k` to `k+p` is

```text
C(p,k)=-i v_p dot k.                                       (6)
```

At launch

```text
b_t(0)=A_0b_0-R^2b_0,             A_t(0)=-r^2A_0.
```

Differentiate (5), use `Hb_0=R^2b_0`, and use skew-adjointness of `A_0`. Every term proportional
to `(Hb_0,A_0b_0)` vanishes, while `(b_0,A_0^2b_0)=-||A_0b_0||_2^2`, leaving

```text
T_b'(0)
 =(A_0b_0,(H-R^2)A_0b_0).                                  (7)
```

Since `R>r`, children from `+k` cannot collide with children from `-k`: such a collision would
require a difference of two base modes to have length `2R>2r`. Within one source, distinct
Hermitian base modes have distinct children. Parseval therefore diagonalizes (7). For one pair
`+-p`, the two shell gaps from `+k` are

```text
Delta_+=|k+p|^2-R^2=r^2+2p dot k,
Delta_-=|k-p|^2-R^2=r^2-2p dot k,                          (8)
```

and both transfers have magnitude `|v_p dot k||a|`. The `-k` seed duplicates their contribution.
Thus

```text
boxed:
T_b'(0)=4r^2|a|^2 sum_(p in P_+)|v_p dot k|^2>0            (9)
```

whenever any base mode actually transports the seed. Base phases disappear into squared moduli,
so they cannot cancel (9).

The intended equal-radius step is especially revealing. If

```text
|k+p|=|k|,
```

then `p dot k=-r^2/2`, and

```text
Delta_+=0,              Delta_-=2r^2.                      (10)
```

The desired forward edge transports without stretching, but the forced conjugate base mode sends
the same seed to `k-p` with the same coupling magnitude and a strictly positive shell defect.
Killing that leakage coupling also kills the intended edge.

## The full division-free signal inherits the first jet

Let a fixed sharp cutoff contain the horizontal base and exclude the scalar seed and all its first
children:

```text
r<=q<min{|k|,|k+p|,|k-p|:p in supp hat v}.                 (11)
```

The horizontal flux vanishes identically. For the vertical component, orthogonality of the sharp
projection gives

```text
F_q(t)=(P_qb(t),P_qA(t)b(t)).                              (12)
```

Condition (11) gives `P_qb_0=P_qA_0b_0=0`; it also gives `P_qHb_0=0`. The product rule therefore
gives

```text
E_q(0)=||v||_2^2/2>0,
F_q(0)=0,             F_q'(0)=0.                           (13)
```

The horizontal base has zero stretching. For

```text
B_q=2TE_q/X-F_q,
J_q=P^(1/4)X^(-5/4)B_q,                                   (14)
```

equations (9) and (13) give

```text
B_q'(0)=2E_q(0)T_b'(0)/X(0)>0,

boxed:
J_q'(0)
 =2E_q(0)P(0)^(1/4)X(0)^(-9/4)T_b'(0)>0.                 (14a)
```

Hence `J_q(t)=J_q'(0)t+O(t^2)`. The observed signal has first jet order one regardless of the word
distance to an intended terminal scalar mode. Equation (14a) invalidates the B40 depth-`d` causal
oracle for this ansatz; it is not a cutoff-uniform P1 theorem. The coefficient in (14a) may depend
on the packet, and later off-shell scalar modes can enter the observation.

## Exact same-shell word-depth certificate

The obstruction is not a hidden additive shortcut. Let

```text
rho=(24+7i)/25,
k_j=25^(d-j)(24+7i)^j,
p_j=k_j-k_(j-1),                 1<=j<=d.                  (15)
```

Identify Gaussian integers with lattice points in the first two coordinates. Then

```text
|k_j|^2=25^(2d),
|p_j|^2=2*25^(2d-1).                                      (16)
```

The rotation satisfies

```text
25rho^2-48rho+25=0,
25p_(j+2)-48p_(j+1)+25p_j=0.                              (17)
```

Any integer relation among the `p_j` is a multiple over `Z[x]` of the primitive quadratic in
(17): divide out the common nonzero factor `25^d(rho-1)` and apply Gauss's lemma to the minimal
polynomial of `rho`. The first nonzero coefficient of such a relation has magnitude at least
`25`. Therefore two signed words of length at most five cannot have the same displacement unless
they have the same net signed multiplicity of every generator: their difference would otherwise
be a nonzero relation with coefficient `l1` norm at most ten. Backtracking words can of course
have different literal letter counts while retaining the same net signed multiplicities.

Complete breadth-first enumeration gives

| depth `d` | distances to `k_0,...,k_d` | shortest terminal words | signed sphere sizes |
| --- | --- | --- | --- |
| 3 | `0,1,2,3` | `6=3!` | `6,18,38` |
| 4 | `0,1,2,3,4` | `24=4!` | `8,32,88,192` |
| 5 | `0,1,2,3,4,5` | `120=5!` | `10,50,170,450,1002` |

Every shortest terminal word is a positive permutation of `p_1,...,p_d`; exactly one permutation
stays on the prescribed ordered shell path. Thus the terminal coefficient can begin at order `d`,
but the full stretching and the clean low-cutoff signal begin at order one by (9) and (14a).

For reference, the depth-five integer vertices are

```text
k_0=(9765625,0),          k_1=(9375000,2734375),
k_2=(8234375,5250000),    k_3=(6435000,7345625),
k_4=(4120825,8853600),    k_5=(1476984,9653287).           (18)
```

A radial cutoff creates a second observation problem: all intended `k_j` have the same radius, so
it cannot isolate the terminal from its predecessors. A clean launch cutoff satisfying (11)
inherits the positive first jet through (14a), while a cutoff reaching the high shell admits every
intended vertex together.

## Truth boundary

- Exact Cayley distance survives through depths three, four, and five; spatial shortcuts do not
  kill this candidate.
- Hermitian backward edges force off-shell leakage and a positive order-one stretching jet for
  every transported single scalar seed over a real one-shell 2D base.
- Under the clean launch cutoff (11), the complete division-free signal also has a positive first
  jet, so the depth-`d` scalar oracle is not embedded.
- This does not rule out carefully designed multi-seed cancellation, a 3D helical/Beltrami base,
  a non-passive construction, or a different observation geometry compatible with B30.
- No universal centered-P1 estimate, centered counterexample, critical Morrey theorem, terminal
  continuation, global regularity theorem, or Clay solution follows.
