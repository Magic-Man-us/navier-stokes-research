# B181: exact kinetic exclusion of canonical contacts on the B175 amplitude orbit

## Result

Let `w` be the exact stationary shape certified by B175 and bounded in B180. Fix
any viscosity `nu>0`, amplitude `c>0`, and translation `y` on the side-`2*pi`
torus. Put `u=c*tau_y*w` and `x=c/c_theta>0`.

No smooth mean-zero periodic trajectory of the unforced projected equation
`u_t+P(u dot grad u)=nu Delta u` can be at `u` at a forward candidate time
`t>=0` when both

```text
z=log(E/E0)>=0,             F=Acal-C0*(1+z)>=0,
```

where `E0=E(0)>0`, `Acal=L*nu*E'/E^2`, and
`C0=gamma*L*E0/nu^2`. In fact, every such reachable ray point with `z>=0`
satisfies `F<0`. This excludes equality as well as an adverse `F>0` state, so no
first-crossing hypothesis is required.

For the particular artificial state/reference pair constructed in B180, the
result is stronger: no smooth trajectory launched with `E0=E_ref` can reach a
translation of `u_star=c_theta*w`.

The result is only about the certified B175 positive-amplitude/translation
orbit. It is not an all-state barrier proof.

## 1. Exact conventions and the kinetic reachability inequality

For a mean-zero divergence-free Fourier field on the side-`2*pi` torus, use

```text
H = (1/2) sum_k |u_k|^2,
E = (1/2) sum_k |k|^2 |u_k|^2,
D =         sum_k |k|^4 |u_k|^2.
```

Thus `D=(u,Lambda u)_E` in the B175/B180 notation. Parseval and Fourier
Cauchy--Schwarz give, with no hidden square-root convention,

```text
(2E)^2 <= (2H)D.                                      (1)
```

The energy identity and the mean-zero Poincare inequality give

```text
H(t)<=H(0)<=E(0)=E0.                                  (2)
```

Consequently, at every smooth time with `E>0`,

```text
r := E/E0 <= E/H <= D/(2E).                           (3)
```

This is a necessary forward-reachability condition. It is not a sufficient
range characterization for the Navier--Stokes semigroup.

## 2. Exact canonical-gap identity

On `L=2*pi`, set

```text
theta = nu^3 E'/(gamma E^3),
Acal  = L nu E'/E^2,
C0    = gamma L E0/nu^2 > 0,
z     = log r,
F     = Acal-C0(1+z).
```

Direct cancellation gives

```text
F/C0 = theta*r-(1+z).                                 (4)
```

Here `C0>0` because `gamma=27/(8*pi^4)>0`, `L>0`, `nu>0`, and `E0>0`.
If `z>=0` and `F>=0`, then `Acal>=C0(1+z)>=C0>0`.
Therefore `E'>0` and `theta>0`; positivity is a consequence, not an added
assumption. Combining (3) and (4) yields

```text
1+z <= theta*r <= theta*E/H <= theta*D/(2E).          (5)
```

In particular, any `F>=0` state on this side of the reference must have a large
enough instantaneous saturation. A first contact is unnecessary: (5) applies
to equality and to every adverse state.

## 3. Exact B175 shape ratio

B180 locks the following B175/B170 data:

```text
D(v12) < 1666467/500000 < 4,
||w-v12||_X < R = 1917/10^12 < 1/10^8,
e(w) > 597/500 > 1,
Theta(w) < 1/51200.
```

Here `||q||_X=sqrt(D(q))`. Hence `sqrt(D(v12))<2`, and the triangle inequality
gives

```text
sqrt(D(w)) < 2+10^-8,
D(w) < (2+10^-8)^2
     = 40000000400000001/10000000000000000 < 5.       (6)
```

No decimal square root or floating-point comparison is used. From (6) and
`e(w)>1`,

```text
D(w)/(2e(w)) < 5/2.                                   (7)
```

Amplitude and translation scale `D` and `E` by the same factor `c^2`, so for
all `c>0` and all translations `y`,

```text
D(c*tau_y*w)/(2E(c*tau_y*w)) = D(w)/(2e(w)) < 5/2.    (8)
```

## 4. Entire positive-amplitude orbit exclusion

B180 reconstructs the exact ray factorization for every `x>0`,

```text
theta(c*tau_y*w)=Theta(w)*psi(x),
psi(x)=(4x-3)/x^4,
x>0.
```

If `0<x<=3/4`, then `theta<=0`. Since `r>0`, `z>=0`, and `C0>0`, identity
(4) directly gives

```text
F/C0=theta*r-(1+z)<0.                                 (9)
```

If `x>3/4`, then `0<psi(x)<=1`, so every positive-production orbit point
satisfies

```text
0<theta<1/51200.                                      (10)
```

If such a point were reached with `z>=0` and `F>=0`, (5), (8), and (10) would
give the exact contradiction

```text
1 <= 1+z <= theta*D/(2E) < (1/51200)(5/2)
                         = 1/20480 < 1.               (11)
```

Equivalently, (3) first gives `r<5/2`, while contact requires
`theta*r>=1+z>=1`, hence `theta>2/5`, directly contradicting (10).

The two cases cover every `x>0`. Thus `z>=0` implies `F<0` at every reachable
B175 positive-amplitude/translation orbit point.

No additional cubic estimate is used in the B181 contact chain: the new
inequalities use only the kinetic energy identity, Poincare, Fourier
Cauchy--Schwarz, and the sealed root/ray bounds. The imported B180 bound
`Theta(w)<1/51200` depends on the earlier periodic cubic estimate.

## 5. The B180 state/reference pair has no forward preimage

B180 defines the unique `z_star>0` by

```text
(1+z_star)exp(-z_star)=Theta(w),
E_ref=E_star exp(-z_star).
```

Any trajectory launched with `E0=E_ref` and reaching `u_star` would have

```text
r=E_star/E_ref=exp(z_star)
 =(1+z_star)/Theta(w)>1/Theta(w)>51200.                (12)
```

But (3) and (8) require `r<5/2`. Therefore that exact B180 pair is not in the
forward reachability relation of a smooth periodic NSE trajectory. This closes
the state/reference mismatch for that pair; it does not characterize other
preimages or other shapes.

## 6. Quantifiers and strict truth boundary

The theorem quantifies over every `nu>0`, every amplitude `c>0`, every torus
translation `y`, and every smooth mean-zero periodic trajectory of the
unforced projected NSE up to a candidate time `t>=0`. Its orbit conclusion
assumes `x=c/c_theta>0` and `E>=E0`.

It does not address zero amplitude, other shapes, other states, reachability
elsewhere, a universal logarithmic barrier, global continuation, blowup,
unrestricted regularity, or the Clay problem.

Verdict:

```text
EXACT_KINETIC_BUDGET_EXCLUSION_OF_CANONICAL_CONTACTS_ON_THE_B175_POSITIVE_AMPLITUDE_TRANSLATION_ORBIT_ONLY
```
