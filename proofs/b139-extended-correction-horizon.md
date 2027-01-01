# B139: extended exact correction horizon

Date: 2026-08-29
Status: theorem and exact arithmetic certificate beyond the B92--B93 endpoint

## 1. The theorem

Let `U0`, `c2`, `W`, `W_-1`, and the projected-center source `g2` be exactly
as in B137--B138. Define

```text
T=27/(25*10^12)=1.08*10^-12.                            (1.1)
```

Then the full periodic three-dimensional incompressible Navier--Stokes mild
equation with exact B56 datum `U0` has a unique solution in
`C([0,T];W)`. More precisely, the projected center obeys

```text
sup_(0<=t<=T)||c2(t)||_W <2230000,                       (1.2)

||g2||_(C([0,T];W_-1)) <15/2,                           (1.3)
```

the complete causal nonautonomous linearized solution operator satisfies

```text
||S||
 <62677227400499224206027
  /514202991054653751296000
 =0.121891993027... <61/500 <1/8,                        (1.4)
```

and the exact correction map is a contraction on

```text
{w in C([0,T];W):w(0)=0, ||w||<=5/4}.                   (1.5)
```

The resulting `u=c2+w` is analytic in space and classically smooth. This is a
strict certified-horizon extension because

```text
T-2003/1920000000000000
 =353/9600000000000000 >0.                              (1.6)
```

The smooth endpoint admits a further local continuation by some unquantified
positive time. No indefinite continuation or global regularity is asserted.

## 2. What is rescaled and what is not

Put

```text
tau0=10^-12,                 s=T/tau0=27/25.             (2.1)
```

B137 defines positive Lagrange coefficients

```text
y_n(t)=(1/n)[u^(n-1)]
       (sum_j a_j exp(2t d_j u))^n.                      (2.2)
```

The extracted coefficient has exact time degree `n-1`; therefore

```text
y_n(T)=s^(n-1)y_n(tau0).                                 (2.3)
```

The same statement holds with the final vertical grade retained:

```text
y_(n,m)(T)=s^(n-1)y_(n,m)(tau0).                         (2.4)
```

Equations (2.3)--(2.4) rescale the positive majorant coefficients. They do
not assert a scaling law for the Navier--Stokes solution itself.

The unresolved geometric remainder must be recomputed rather than multiplied
by `s^20`. At the new endpoint,

```text
x_T=s x_0
 =256170843891/1562500000000,

q_T=(87/32)x_T
 =22286863418517/50000000000000
 =0.44573726837034... <1.                               (2.5)
```

Thus the correct new remainder is

```text
R_21(T)
 =2142564 [21^20/21!] x_T^20/(1-q_T)
 =0.004144322727268504... .                              (2.6)
```

Using the old denominator `1-q_0` would round downward and is explicitly
rejected by the certificate.

## 3. Exact center and grade bounds

The B137 finite-tree proof applies verbatim on `[0,T]`: the positive
coefficient series converges because (2.5) is strict, the M-test and quadratic
double-series argument recover the projected mild equation, the word weight
gives a positive analytic strip, and B125 uniqueness identifies the series
with exact `c2`.

Exact rational evaluation of (2.3) and (2.6) gives

```text
sum_(n=1)^20 y_n(T)+R_21(T)
 =2229492.6309425044... <2230000.                         (3.1)
```

For each retained grade, charge the complete new remainder (2.6) separately:

| grade | exact upper, approximately | strict ceiling |
| ---: | ---: | ---: |
| `-2,2` | `0.742572586781866` | `3713/5000` |
| `-1,1` | `2.1522814051386647` | `2153/1000` |
| `0` | `2229486.8578118081` | `2229487` |

As in B138, ignoring intermediate `E2` kills only enlarges the positive
grade-resolved tree.

## 4. Rescaled exterior source

The exterior vertical-grade pairs remain exactly

```text
(-2,-2), (-2,-1), (-1,-2),
( 1, 2), ( 2, 1), ( 2, 2).                              (4.1)
```

The exact source ledger gives

```text
||g2||_(C_TW_-1)
 <=4 C_1 C_2+2 C_2^2
 =7.4957287752651345... .                                (4.2)
```

The simple strict grade ceilings independently show

```text
4(2153/1000)(3713/5000)+2(3713/5000)^2
 =93727259/12500000
 <15/2.                                                   (4.3)
```

This proves (1.3) without relying on decimal evaluation.

## 5. Rescaled nonautonomous inverse

Repeat B138's ordered weakly singular Volterra construction with
`Cbar=2230000` and endpoint `T`. If

```text
q=Cbar sqrt(2 pi T/e),
```

then `pi<22/7` and `e>19/7` give

```text
q^2
 <(44/19)Cbar^2 T
 =14769513/1187500
 =12.4374846315... <25/2.                                (5.1)
```

The elementary exponential-series estimate

```text
sum_(n=0)^7 1/n!=685/252,
sum_(n=8)^infinity 1/n! <1/35840
```

gives

```text
e<876809/322560<87/32,
sqrt(e)<5/3.                                              (5.2)
```

Consequently

```text
exp(q^2)
 <e^(25/2)
 <(87/32)^12(5/3).                                       (5.3)
```

B138's full causal series identity

```text
||S||<exp(q^2)/Cbar                                      (5.4)
```

now yields the exact rational (1.4). The construction remains

```text
S=sum_(n>=0)(K DN(c2))^n K,
Sf=K[f+DN(c2)Sf],                                        (5.5)
```

so this is the infinite-dimensional mild solution operator, not an autonomous
norm estimate or a finite-core inverse.

## 6. Correction radius at the new endpoint

On the radius `r=5/4` ball in the zero-trace space, define

```text
T_map(w)=S[g2+Q(w,w)].                                   (6.1)
```

The simpler bounds `||S||<1/8` and `||g2||<15/2` already give

```text
||T_map(w)||
 <(1/8)(15/2+25/16)
 =145/128 <5/4,                                          (6.2)

Lip(T_map)<2(1/8)(5/4)=5/16<1.                          (6.3)
```

The associated discriminant has the strict margin

```text
1-4(1/8)^2(15/2)=17/32>1/2.                              (6.4)
```

Banach's theorem gives the correction in (1.5). The all-`C_TW` uniqueness,
mean-zero/Hermitian/transverse closure, source sign, gluing to the full mild
equation, and smaller-weight classical bootstrap are exactly the B138
arguments, with `tau` replaced by `T`.

## 7. Identification across the old endpoint

B92--B93 and B139 start from the identical exact datum. Both solutions are
classical on their common interval, so standard strong uniqueness identifies
them there. B139's construction remains valid through the strictly later
endpoint (1.1). Equation (1.6) therefore records a genuine extension of the
previously certified full solution rather than a disconnected local branch.

At `T`, the fixed horizontal and vertical exponential weights make `u(T)`
spatially analytic. Standard smooth periodic local well-posedness supplies a
solution on `[T,T+delta]` for some `delta>0`, but B139 does not compute a lower
bound for `delta`.

## 8. Exact arithmetic record

The executable is
`src/ns_persistence/certification/extended_correction_horizon.py`, exercised by
`tests/test_b139_extended_correction_horizon.py`. Canonical exact digests are

```text
rescaled unresolved tail
6995e87bd77230a77d5ff53c830926af41f70f37ac9ac066d2d3ab250ccc37da

rescaled ungraded coefficients
097502374ab13070f80f1a328954cc0e3ea2432d0b0b76f1fa935240e270527c

total center upper
0c581cb7fbea1411f02dab56c79438e3d28619f44092ab7cb24f5c65a47935be

rescaled grade coefficients
c2aeb54c385eb4678ba363d9a5fbaa6c13c010ccc18ec4c0070fbc016ebbaf1c

grade ledger
8e616adb13a49a0e4f21de25475722fdbb82d71354205c0594d3e7806f0bf1de

ordered exterior pairs
8295f42bfe80c22b71cc728b8538bad69b9a4b16120f5a74476eb7eea47afcc4

exact exterior source
c9b7ad3ef4761e722d4a4348f93f532ad3b7f0d196569fdf625dbab8c791eb3a

mathematical payload
d10afb67849d4bf99a225dc83f7baccdd441fefafd1d18eb6fd135813d46d4f3
```

An independent replay rebuilt the Laurent tree directly at `T`, without
importing B139, and matched the coefficients obtained by exact homogeneity.
It separately detected four hostile errors: using `s^n`, retaining the old
remainder denominator, assigning the remainder only to grade zero, and
treating ordered exterior pairs as unordered.

## 9. Truth boundary

B139 certifies a full analytic solution for the fixed, genuinely
three-dimensional B56 datum to an explicit time strictly later than the prior
B92--B93 certificate. It is a real certified-horizon extension.

It does not prove B95 entry, a reusable continuation step with uniform
constants, arbitrary-data regularity, global existence, exclusion of every
finite-time singularity, or the Clay Millennium problem. The next target must
turn this one-step extension into a quantitative continuation mechanism or
show exactly why the constants deteriorate.
