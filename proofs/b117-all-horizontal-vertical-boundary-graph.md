# B117: all-horizontal vertical boundary graph

Date: 2026-08-29

## Statement and representation correction

Let `a=H+D1` be the exact B96 first-Picard center on

```text
0<=t<=T,    T=1/2500000,
M=448292,   K=77910.
```

Define `Q_M` to project onto vertical grades `|k_3|>M` over **every**
horizontal Fourier mode, and put `P_M=I-Q_M`.  This all-horizontal vertical
projection is essential.  Splitting the tail again at `|k_h|=K` and asking
for separately directed horizontal `L2 -> L2` portal norms produces infinite
norms, not a valid small-gain interface.

Write the center as

```text
a=a_0+a_x,
vertical_support(a_0)={0},
vertical_support(a_x)={-2,-1,1,2}.                     (1)
```

For the bandwidth-two boundary input

```text
p=B_(M,2)P_M w,    M-2<|k_3|<=M,
q=Q_M w,
```

the exact nonzero-grade boundary graph satisfies the strict relative-form
inequality

```text
mathfrak D(f)=sum_(k in supp f)(|k_h|^2+k_3^2-S_bar)|f_k|^2,

2 |Re <q,L_(a_x)p>|
 <(41/50)[mathfrak D(p)+mathfrak D(q)],                (2)

d_p=(M-1)^2-S_bar,
d_q=(M+1)^2-S_bar.
```

Here `S_bar` is B114's exact whole-slab signed-strain cap.  The proof splits
the input shell orthogonally into low and high horizontal parts and proves

```text
beta_L<4/5,
beta_H<1/50,
beta_total<=beta_L+beta_H<41/50<1.                    (3)
```

Equation (2) is the promoted theorem.  It is a quadratic-form interface, not
yet a block energy or variation-of-constants result.

## Frozen inputs

The executable locks this proof and these eight upstream artifacts:

| artifact | SHA-256 |
| --- | --- |
| `proofs/b96-first-picard-entry-frontier.md` | `c0a6c1efa181a70fa6c168599bdfb730e2a7cff418cb257a9a35339c9a4551d4` |
| `tests/test_b96_first_picard_entry_frontier.py` | `08e9c633b140c68562ee92917704e7bd474fe273b36f8fd630bd8df2b0a8120b` |
| `proofs/b105-validated-strain-grid-lemma.md` | `1f3373bb46247d8fc0a4564eb9e4fd0fb1911a9fb6173eb8872bab6e8b49491e` |
| `tests/test_b105_validated_strain_grid.py` | `94d2056a1b915094c56c0233ae0e4fc9bea731cb2d22e458304203da2171be3d` |
| `proofs/b114-anisotropic-vertical-portal.md` | `d8d4671d6bedb1412ee49966475373f7712feaa2f849c0d8d87ec249e23c76cf` |
| `tests/test_b114_anisotropic_vertical_portal.py` | `2ec7b846f044156bd360847fbdabf97332e0fe6f994b8a2e42ba662a4ababfc6` |
| `proofs/b115-homogeneous-even-cutoff-ladder.md` | `c8a38768bf29cda9506fb1c822ec2c3211720da16a3d8986a764d049062416a2` |
| `tests/test_b115_homogeneous_even_cutoff_ladder.py` | `5a077b26cd6395e4a3ee1762f27c380525bd2663a275ec94404ab18c52369924` |

It reconstructs B96's exact 44-mode launch and complete 630-row D1 rate
ledger before using any support or coefficient cap.

## Grade-zero terms and internal skew

For divergence-free periodic `a,w`, transport inside the complete vertical
tail is exactly skew:

```text
Re <Q_M w,(a dot grad)Q_M w>=0.                        (4)
```

This identity includes all horizontal transitions within `Q_M`; no directed
horizontal norm is needed.  Since multiplication by `a_0` preserves vertical
grade,

```text
Q_M[(a_0 dot grad)P_Mw+(P_Mw dot grad)a_0]=0.          (5)
```

Thus grade-zero center rows never cross the vertical boundary.  Only `a_x`
crosses, and its exact bandwidth two gives

```text
Q_M L_(a_x)P_M=Q_M L_(a_x)B_(M,2)P_M.                 (6)
```

The executable reconstructs 658 center modes.  Their ownership is:

```text
grade-zero nonzero horizontal shifts       494,
nonzero-grade nonzero horizontal shifts     40,
nonzero-grade D1 rate rows                  160,
nonzero-grade heat-shear rows                 4.
```

The D1 rows split as 40 at each grade `-2,-1,1,2`.  The four heat-shear rows
have horizontal shift zero and one row at each of those grades.  Hence every
crossing grade, rate row, and heat-shear row is retained.  The shift digests
are

```text
grade zero
c04707707f2ed7b51b20feba36cd0651b311c4f14cf10f162c7a1b2343c64bd2

nonzero grade
e11c9cd54c9f6caf76f0e32cdacc6d492b93d182263d21654093b85a92ac85f4.
```

The exact horizontal radii are

```text
R_0^2=2431226564,
R_x^2=1254970340.                                      (7)
```

## Exact failure of directed horizontal `L2` portals

At `t=0`, the grade-zero launch contains

```text
s=(17576,2197,0),    a_s=(0,0,700).                   (8)
```

For every vertical frequency `N`, use a horizontal polarization perpendicular
to `s_h`.  It is divergence-free at both horizontal modes `4s_h` and `5s_h`.
The transport coefficient is exactly

```text
|a_s dot (4s_h,N)|=700|N|,                            (9)
```

while the stretching coefficient is zero.  Moreover

```text
|4s_h|^2=5019881360
          <77910^2=6069968100
          <7843564625=|5s_h|^2.                       (10)
```

The Hermitian `-s` row supplies the reverse crossing.  Therefore both
separately directed horizontal `L2 -> L2` portal norms are infinite.  This is
an exact no-go result, not a failure of numerical sharpness.

## Euclidean whole-slab caps

For nonzero-grade center rows define

```text
A_h=sum sqrt(|a_(k,1)|^2+|a_(k,2)|^2),
A_3=sum |a_(k,3)|,
G  =sum |k|_2 |a_k|_2.                                (11)
```

Each Gaussian-rational square root is enclosed upward with B96's denominator
`10^12`.  Every one of the 160 D1 crossing rows uses B114's exact whole-slab
factor

```text
min(T,1/output_rate,1/input_rate),
```

and all four heat-shear rows are included without time decay.  The exact
ordered rational-cap digest is

```text
5c7970406ddef336d12dd277875d24cd0befa57f9ca77751f97ad285fea4430e.
```

For orientation only, the outward caps are approximately

```text
A_h < 631.405449413293,
A_3 <   0.486132987454,
G   < 4816168.37538235.
```

No decimal approximation participates in a gate.

## The crude component-box gate fails

At the base cutoff, exact B114 data give positive diagonals

```text
d_p=(M-1)^2-S_bar,
d_q=(M+1)^2-S_bar.
```

Using B114's coarser component-box coefficient

```text
c_box=K A_(h,box)+M A_(3,box)+G_box,
```

the executable proves exactly

```text
d_p d_q-c_box^2<0.                                    (12)
```

Thus crude Young/box absorption fails.  Substituting only the tail-output
diagonal or omitting the input-shell diagonal would not prove (2).

## Low-horizontal relative form

For a boundary input with `|ell_h|<K`, complex Cauchy--Schwarz gives

```text
c_L=K A_h+M A_3+G.                                    (13)
```

The permanent executable proves the strict rational comparison

```text
25 c_L^2<16 d_p d_q.                                  (14)
```

Therefore

```text
beta_L=c_L/sqrt(d_p d_q)<4/5.                         (15)
```

## Infinite high-horizontal ray

Let a boundary input have `r=|ell_h|>=K`.  Every nonzero-grade center shift
has size at most `R_x`, so its output satisfies

```text
|n_h|>=r-R_x.
```

Put `C=M A_3+G`.  Dropping the positive vertical excess from the input
diagonal gives the outward ray estimate

```text
             A_h r+C
------------------------------------------------
sqrt[r^2 ((r-R_x)^2+d_q)]

 <=(A_h+C/K)/sqrt[(K-R_x)^2+d_q].                     (16)
```

The endpoint controls the whole infinite ray because `r>=K>R_x`.  With the
directed rational upper enclosure of `R_x`, the executable proves

```text
50^2 (A_h+C/K)^2<(K-R_x)^2+d_q,                       (17)
```

and hence

```text
beta_H<1/50.                                          (18)
```

This is an analytic infinite-ray bound.  No finite horizontal truncation is
used.

## From the two sectors to the relative form

Write `p=p_L+p_H` with the low and high horizontal boundary pieces
orthogonal.  Applying weighted `2xy<=x^2+y^2` to each sector and then the
triangle inequality gives

```text
2|Re<q,L_(a_x)p>|
 <=beta_L[mathfrak D(p_L)+mathfrak D(q)]
   +beta_H[mathfrak D(p_H)+mathfrak D(q)]

 <=(beta_L+beta_H)[mathfrak D(p)+mathfrak D(q)]

 <(41/50)[mathfrak D(p)+mathfrak D(q)].               (19)
```

This proves (2).

## Truth boundary and next theorem needed

B117-A proves the exact all-horizontal projection ownership and the complete
linear relative-form inequality (2).  It does **not** yet prove the next
block energy/variation-of-constants lemma needed to insert (2) into adjacent
vertical shells without double counting.

It also supplies no nonlinear or global `X_s` radius for `Q(w,w)`, no
boundary-shell energy, no inhomogeneous B115 recursion, no B106 endpoint box,
no B95 entry, no continuation, no trajectory, no arbitrary-data or global
regularity theorem, and no Clay Millennium problem solution.
