# B122: exact 2D3C-linearized shear recenter

Date: 2026-08-29

## Theorem and scope

Let `U0` be the exact B56 datum and let `E_n` be projection onto vertical
Fourier grade `k_3=n`.  Define

```text
P0=E_0 U0,             S0=(I-E_0)U0,             U0=P0+S0.       (1)
```

Let `p` be the 2D3C solution launched by `P0`, and let `b` be the linearized
shear response:

```text
p_t=Delta p+Q(p,p),       p(0)=P0,
b_t=Delta b+DN(p)b,       b(0)=S0.                              (2)
```

The standard global periodic 2D Navier--Stokes theorem, followed by the
passive-scalar energy theory, supplies the global smooth 2D3C field `p` for
this smooth datum.  On every finite interval, standard linear parabolic
theory with the resulting smooth coefficients supplies a unique smooth `b`.
These are analytic premises.  No numerical evolution of `p` or `b` is
validated here.

The linearized operator preserves vertical grade.  Consequently

```text
supp_3 b(t) subset {-2,-1,1,2}.                              (3)
```

For the triangular center `c=p+b`, its conventional PDE defect and the
zero-initial correction `w=u-c` are

```text
c_t-Delta c-Q(c,c)=-Q(b,b),
w_t=Delta w+DN(c)w+Q(b,b)+Q(w,w),       w(0)=0.             (4)
```

Thus the prescribed correction source has vertical support at most four and
vanishes initially.  This is an exact algebraic recentering theorem, not a
bound on that source or on either evolution.

## Frozen inputs

| artifact | SHA-256 |
| --- | --- |
| [proofs/b56-attenuated-two-scale-launch.md](b56-attenuated-two-scale-launch.md) | `6d26656463f03295affadde59f2c6bf2495dc45b037beeb2a076868eb532f097` |
| [tests/test_b56_attenuated_two_scale_launch.py](../tests/test_b56_attenuated_two_scale_launch.py) | `18cb6a487320955c73d16ecd0ba9608d283339e149360638afd768b6f01a0c3d` |
| [proofs/b120-low-grade-source-entry-ladder.md](b120-low-grade-source-entry-ladder.md) | `46ba8bff1612f1b09a53bef73ee4375188509ba8388d4caf37bb8a15373a3bab` |
| [tests/test_b120_low_grade_source_entry_ladder.py](../tests/test_b120_low_grade_source_entry_ladder.py) | `06ea8da277ac7ff1e45ab95bdc9049e59cb4d597e7cc6506080df8d175611750` |
| [research/b122-2d3c-linearized-shear-recenter-route.md](../research/b122-2d3c-linearized-shear-recenter-route.md) | `b5620cef5ebd07807d488aea7865e20cd59cb59be7ffd6bd63c78032dd6b0e2d` |
| [tests/test_finite_support_clean_edge_obstruction.py](../tests/test_finite_support_clean_edge_obstruction.py) | `a95aacb3357e51a0d394601410bee3224891af18b7b71b346b98878e24530346` |
| [tests/test_b46_fixed_center_h2_commutator.py](../tests/test_b46_fixed_center_h2_commutator.py) | `b120cc9bea962d0721af6034e3781eb1528599c2f60212fcaa7774d591a8b133` |
| [tests/test_b46_genuinely_3d_sign_reversal_neighborhood.py](../tests/test_b46_genuinely_3d_sign_reversal_neighborhood.py) | `d768eb6ba76e45791ab87e9717a8108e7b324162f32c627fbec44f2fc1ce0d57` |
| [tests/test_dilated_phase_balanced_depth_three_launch.py](../tests/test_dilated_phase_balanced_depth_three_launch.py) | `f53441007a8da9d70661044e1552e9b4bd9d7981e0c60f7664440143d89d3e29` |
| [tests/test_b55_periodic_dilation_recurrence_obstruction.py](../tests/test_b55_periodic_dilation_recurrence_obstruction.py) | `d76a84cedc28b2d86506e2e421ddca298844d3152e4ff159a0fc6ec0f0bcbfbb` |
| [tests/test_moving_normal_residual_sign_obstruction.py](../tests/test_moving_normal_residual_sign_obstruction.py) | `c446f4c81e1606368e12cbc6986fe23148d1938e7373693e786d69c7361b671a` |

The executable locks this proof itself and every input above before building
its certificate.

## 1. Exact B56 split

Direct reconstruction of the B56 field gives

```text
|supp U0|=44,             |supp P0|=40,             |supp S0|=4. (5)
```

The two positive shear coefficients, with their Hermitian partners understood,
are

```text
(S0)_(0,0,1)=(1,0,0),             (S0)_(0,0,2)=(2/9,0,0). (6)
```

For coefficient Wiener amplitude `A`, derivative Wiener amplitude `D`, and
coefficient `L2` normalization, this gives

```text
A(S0)=22/9,             D(S0)=26/9,
||S0||_(coeff,L2)^2=170/81.                                  (7)
```

The raw rotational convolution does not vanish:

```text
S0 cross curl(S0) !=0,       |supp[S0 cross curl(S0)]|=8,
P_L[S0 cross curl(S0)]=Q(S0,S0)=0.                            (8)
```

Every raw row in (8) is longitudinal: its output mode is `(0,0,j)` and its
vector is parallel to that mode.  Leray projection removes it.  The
executable freezes both the nonempty raw digest and the empty projected
digest, so replacing projected cancellation by raw cancellation fails.

The exact field digests are

```text
U0: 090b36e0739f3199f1a57ffa8c8602b69c1e5f82fbbab7a5bb1b729df7bcf7e4
P0: adb959aa53bd637e94a316e6ebd6859989cf5871fb22dc1d5a3bac6c55bcb1ab
S0: 1626639e018e721fb189ab59a5da85e44753cad37937b47f70722b37d8386690. (9)
```

## 2. Grade-preserving linearization

For Fourier fields `p,b`, the repository convention and the paired vector
identity give

```text
DN(p)b=P_L[p cross curl(b)+b cross curl(p)]
       =-P_L[(p dot grad)b+(b dot grad)p]
       =2Q(p,b).                                             (10)
```

The sign and factor in (10) are both load-bearing.  The executable compares
the rotational, negative convective, and twice-symmetric forms mode by mode.

If `p=E_0p` and `b=E_mb`, each convolution in (10) has grade `m`, while Leray
is diagonal in Fourier space.  Hence

```text
E_n DN(p)E_m=0                    for n!=m.                  (11)
```

The exact oracle uses the reconstructed `P0` and each of the four one-mode
fields `E_mS0`.  Every input produces 40 nonzero output modes, all in its
original grade:

| `m` | output digest |
| ---: | --- |
| -2 | `2b049f3aa215b4800ca48760a0fa976e8ceff206d17b72adc38ccb6b9859f27d` |
| -1 | `7bf9900173728124450535985648b192f02e0dc8ea8fa9e1127b90cb03ce14fe` |
| 1 | `ddcd744d739f50ae3df073c508a3648750af9e274765019533b788c3c2119c26` |
| 2 | `1d9e516553030b79e9bb06910639ed658367272f8df6972262fbf2a067aa9b29` |

The negative-grade outputs are the Hermitian reflections of the positive-grade
outputs.  Thus reality recovers `b_-1,b_-2` from `b_1,b_2`, and

```text
b=b_-2+b_-1+b_1+b_2.                                      (12)
```

Writing the grade-zero 2D3C field as `p=(v,theta)`, the two stored positive
grades solve

```text
partial_t b_n=Delta_h b_n-n^2 b_n
 -P_n[(v dot grad_h+i n theta)b_n+(b_(n,h) dot grad_h)p],
div_h b_(n,h)+i n b_(n,3)=0,                   n=1,2.      (13)
```

Equation (13) is the convective form of the exact rotational equation (2),
not a new approximation.

## 3. Residual and correction signs

Symmetry of `Q` and (10) give

```text
c_t-Delta c-Q(c,c)
 =[Q(p,p)+2Q(p,b)]-[Q(p,p)+2Q(p,b)+Q(b,b)]
 =-Q(b,b).                                                (14)
```

Substitution of `u=c+w` therefore moves the defect to the right-hand side
with the opposite sign, exactly as in (4).  Since the four grades of `b` are
`{-2,-1,1,2}`,

```text
supp_3 Q(b,b) subset {-4,-3,-2,-1,0,1,2,3,4},
Q(b(0),b(0))=Q(S0,S0)=0.                                  (15)
```

This support statement is valid for every time for which the standard
solutions in (2) exist.  It does not estimate the size of `Q(b,b)`.

## Truth boundary

B122 certifies the exact datum split, shear scalars, Leray-only self-cancellation,
grade preservation, rotational/convective sign and factor, Hermitian two-grade
reduction, residual sign, correction-source sign, source support, and initial
source zero.  Global 2D3C existence and finite-interval linear-parabolic
existence are standard analytic premises, not numerical validation.

There is no numerical validation of `p` or `b`, no trajectory bound for `p`
or `b`, no bound for `Q(b,b)`, no signed gain estimate, no endpoint estimate,
no global nonlinear graph radius, no B95 or B106 antecedent, no arbitrary-data
regularity theorem, and no Clay Millennium problem solution.
