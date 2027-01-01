# B120: signed low-grade source-entry ladder

Date: 2026-08-29

## Theorem and exact scope

Let `a=H+D1` be the exact B96 first-Picard center on

```text
0<=t<=T,             T=1/2500000.                       (1)
```

Suppose `v` is a sufficiently regular zero-initial solution of the signed
linear equation

```text
v_t=Delta v+DN(a(t))v+f,       v(0)=0,
supp f(t) subset {|k_3|<=4},
G=sup_(0<=t<=T)||f(t)||_2<infinity.                     (2)
```

Use B118's signed-dissipation notation on the even cutoff chain from
`M_0=448292` to `M_N=500000`.  Then the below-base entry `J_0=X_0`, the final
dissipation, and the endpoint tail obey, whenever `G>0`,

```text
J_0       <10^9003 G,
X_N       <10^-15508 G,
||Q_500000 v(T)||_2<10^-15507 G.                        (3)
```

For `G=0`, uniqueness in the energy class gives `v=0`; the universal versions
of (3) are non-strict and read `0<=0`.  No strict assertion `0<0` is made.

B116 proves that the prescribed B96 first-Picard defect has the support in
(2) and vanishes initially.  Therefore (3) applies conditionally to its
linear response once its physical-`L2` source size `G` is supplied.  This
packet does not bound that size or promote a nonlinear response.

## Frozen inputs

| artifact | SHA-256 |
| --- | --- |
| `proofs/b114-anisotropic-vertical-portal.md` | `d8d4671d6bedb1412ee49966475373f7712feaa2f849c0d8d87ec249e23c76cf` |
| `tests/test_b114_anisotropic_vertical_portal.py` | `2ec7b846f044156bd360847fbdabf97332e0fe6f994b8a2e42ba662a4ababfc6` |
| `proofs/b116-first-picard-defect-support.md` | `eac96beaf6cb8adc5c1e5d337240041ba5c3d78ceef5bcfdd9423d9494dbd266` |
| `tests/test_b116_first_picard_defect_support.py` | `983b1d4bb77d29c5493b0e69dd880f835385a98f1a0ca9f381a21a0da13e370d` |
| `proofs/b117-all-horizontal-vertical-boundary-graph.md` | `4637e33e3019e9a7b14f8d22ced3d83498b73d496c8414ed1b704066c963f1e0` |
| `tests/test_b117_all_horizontal_vertical_boundary_graph.py` | `ca81d8f0214dd2a963fd05737b04cd65adf635f81b9af88c8b4aa53d65fc5560` |
| `proofs/b118-all-horizontal-block-energy-ladder.md` | `388fe3da53e0e33bfef9a634f2fab951db1f750a1f99b549f2980d7d8ed73922` |
| `tests/test_b118_all_horizontal_block_energy_ladder.py` | `bef4c38a5faf7765a42b322a12e266054c5ddd3d4dfc0c4c4ef02dc33a2c6503` |
| `proofs/b119-nonlinear-projection-graph.md` | `5d29327264c6e93fded152616c3f8429992402234255e2764b56a87b2bc68f81` |
| `tests/test_b119_nonlinear_projection_graph.py` | `f12e20cc67e25e33f4741e7227930a4bcf4867b05c2d3c2715115862ce4fc8b4` |

The permanent executable locks this proof itself and every row above before
reconstructing the certificate.

## 1. Exact integrated signed-strain envelope

Let `C_105` be B114's exact B105 positive-strain cap.  Split the B114 center
envelope into the frozen planar launch, its planar heat change, the four
vertical shear rows, and all 630 D1 rate groups.  For an exact mode `k`, write
`|k|_1` for its lattice one-norm and `|U_k|_box` for the sum of the Gaussian
rational component boxes.  Define

```text
I_0=2 C_105 T.                                           (4)
```

For the 40 planar launch rows and four shear rows, define

```text
I_ph=sum_(k_3=0) |k|_1 |U_k|_box
     min(T,|k|^2 T^2/2),
I_sh=sum_(k_3!=0) |k|_1 |U_k|_box T.                    (5)
```

For a D1 rate group with output rate `mu=|k|^2`, input rate `lambda`, and
exact vector `G_(k,lambda)`, define

```text
I_1=sum_(630 groups) |k|_1 |G_(k,lambda)|_box
 min(T^2/2,T/mu,T/lambda,1/(mu lambda)).                 (6)
```

Every term in (4)--(6) is a nonnegative rational.  For a planar heat row,
`1-exp(-mu t)<=min(1,mu t)` gives (5).  A D1 coefficient is its exact vector
times the positive Duhamel kernel

```text
K_(mu,lambda)(t)
=integral_0^t exp[-mu(t-s)]exp[-lambda s] ds.            (7)
```

Integrating (7) over `0<=s<=t<=T` gives `T^2/2`.  Integrating one coordinate
first gives `T/mu` and `T/lambda`; enlarging the triangle to the positive
quadrant gives `1/(mu lambda)`.  Thus (6) remains valid for resonant as well
as nonresonant groups, without dividing by `mu-lambda`.

If `s(t)` denotes the resulting nonnegative upper envelope for the signed
strain in the physical energy inequality, then

```text
integral_0^T s(t)dt
 <=I=I_0+I_ph+I_sh+I_1<18000.                           (8)
```

The exact ordered component-fraction digest reconstructed by the executable
is

```text
f0f63607328c2812c16630cd59a8f945fad62aa1aa705e88a80f230d038512b0. (9)
```

No floating-point value participates in (8).

## 2. Signed global entry bound

The transport part of `DN(a)v` is exactly skew in physical `L2`.  With the
same signed-strain convention as B114, the solution in (2) satisfies

```text
1/2 d/dt ||v||_2^2+||grad v||_2^2
 <=s(t)||v||_2^2+G||v||_2.                              (10)
```

For `e(t)=||v(t)||_2`, the upper-Dini form of (10) and Gronwall give, for
`G>0`,

```text
sup_t e(t)/G
 <=T exp[integral_0^T s(t)dt]
 <T exp(18000)<T 3^18000<10^9000.                      (11)
```

Here only the elementary exact comparisons `exp(1)<3` and `3^2<10` are used.
Integrating (10), dropping the nonnegative endpoint energy, and applying
(8)--(11) gives

```text
integral_0^T ||grad v||_2^2/G^2
 <18000*10^18000+T*10^9000<10^18006.                   (12)
```

B118's base quantity is

```text
X_0^2=integral_0^T mathfrak D_S(Q_448292 v(t))dt.       (13)
```

The signed form is positive on this tail and satisfies
`mathfrak D_S(Q_448292 v)<=||grad v||_2^2`.  Hence (12) proves

```text
X_0^2<10^18006 G^2,       J_0=X_0<10^9003 G.           (14)
```

This is a signed estimate: it preserves transport skewness and does not use
an unsigned Neumann norm of the full B96 center.

## 3. Directed cutoff-dependent ladder

At each actual B118 cutoff `M=448294,448296,...,500000`, use B117's exact
caps and abbreviate

```text
c(M)=K A_h+G_x+M A_3,
d_p(M)=(M-1)^2-S_bar,
d_q(M)=(M+1)^2-S_bar,
h=K-R_x^+.                                              (15)
```

The two normalized relative-form factors and the squared-dissipation parent
factor are

```text
ell(M)=c(M)/sqrt[d_p(M)d_q(M)],
hig(M)=c(M)/[K sqrt(h^2+d_q(M))],
r(M)=[ell(M)+hig(M)]/2.                                 (16)
```

The executable uses no floating square root.  For every positive rational
`x`, with `D=10^12`, it constructs

```text
L_x=floor(D sqrt(x))/D,
L_x^2<=x<(L_x+1/D)^2.                                  (17)
```

Replacing each denominator square root in (16) by `L_x` gives an exact
rational upper bound.  Both neighboring square inequalities in (17) are
checked exactly at all 25,854 cutoffs.

The complete directed census is

```text
r(M)<1/2   at 25854 cutoffs, first M=448294,
r(M)<1/10  at 25729 cutoffs, first M=448544,
r(M)<1/100 at 23256 cutoffs, first M=453490.             (18)
```

The executable freezes a digest of every cutoff, both directed square-root
brackets, the rational upper factor, and all three threshold decisions.  This
is a complete scan, not endpoint sampling.

B117's form and B118's factor-of-two audit give, with
`q=Q_Mv`, `p=B_(M,2)v`,

```text
1/2 d/dt||q||_2^2+mathfrak D_S(q)
 <=r(M)[mathfrak D_S(p)+mathfrak D_S(q)].               (19)
```

Because the adjacent shell and tail are disjoint and the signed form is
diagonal,

```text
X_(j-1)^2=X_j^2+Y_j^2.                                 (20)
```

B116 gives `Q_M f=0` for every ladder cutoff, and (2) gives zero tail initial
data.  Integrating (19), retaining the endpoint energy, and using (20) yields

```text
1/2||Q_(M_j)v(T)||_2^2+X_j^2
 <=r(M_j)X_(j-1)^2.                                    (21)
```

Thus every step is homogeneous even though the response below the base is
inhomogeneous.  Equations (19) and (21) are non-strict universally; when the
state vanishes they correctly read `0<=0`.  The strict statements below are
strict coefficient comparisons or final gain bounds under `G>0`.

## 4. Exact product and endpoint

The three census counts in (18) have the disjoint partition

```text
125+2473+23256=25854.                                  (22)
```

Consequently

```text
product_(j=1)^N r(M_j)
 <2^-125 10^-2473 10^(-2*23256)
 =2^-125 10^-48985<10^-49022,                          (23)
```

where the last comparison is the exact integer inequality
`2^125>10^37`.  This is a squared-dissipation product, not a norm product.

Dropping the endpoint term in (21), iterating, and using (14) gives

```text
X_N^2<=10^-49022 X_0^2<10^-31016 G^2,
X_N<10^-15508 G.                                       (24)
```

At the last step, retain the endpoint term in (21) and use the preceding
homogeneous steps.  Then

```text
1/2||Q_500000 v(T)||_2^2
 <=[product_(j=1)^N r(M_j)]X_0^2<10^-31016 G^2.         (25)
```

Since `2<10^2`, equation (25) implies

```text
||Q_500000 v(T)||_2<10^-15507 G.                        (26)
```

The endpoint factor two is therefore explicit and is not silently absorbed
into the ladder product.

## 5. Source ownership and zero boundary

B116's exact symbolic support ledger proves for the prescribed first-Picard
defect `g`

```text
g(0)=0,       Q_4 g=0,       Q_448292 g=0.              (27)
```

Statement (27) owns only vertical support and the initial value.  It does not
bound `sup_t||g(t)||_2`, prove that `g` is a state-dependent nonlinear source,
or close any high-horizontal portal.

When `G=0`, (10) with zero initial data gives `v=0`.  The universal boundary
is therefore

```text
J_0<=10^9003 G,
X_N<=10^-15508 G,
||Q_500000 v(T)||_2<=10^-15507 G,                       (28)
```

with equality throughout.  The strict versions require `G>0`.

## Truth boundary

B120 proves the exact integrated center envelope (8), the complete directed
cutoff census (18), the squared product (23), and the conditional signed
linear low-grade source-entry bounds (3).  It proves no bound for the physical
`L2` size `G` of the prescribed defect and no bound for the low-vertical
response.

There is no state-dependent nonlinear source estimate, global B119 graph
radius, 2D3C-recentered evolution theorem, B109 horizontal memory/return
closure, B106 endpoint box, B95 entry, trajectory-identification theorem,
continuation theorem, arbitrary-data or global-regularity theorem, blowup
statement, or Clay Millennium problem solution.
