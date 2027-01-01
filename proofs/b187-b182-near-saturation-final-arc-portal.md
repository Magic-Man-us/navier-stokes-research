# B187: a B182 preimage must cross a near-saturation portal

## Result and exact boundary

Assume a smooth mean-zero solution of the unforced periodic three-dimensional
Navier--Stokes equations on `[0,T]` satisfies

```text
E(0)=E0=E_ref>0,
E(T)=E0 exp(z_*),
z_*>32,
F(T)=0,
```

where `E_ref` and the target are the B182 algebraic pair. Then there is a time
`tau<T` such that

```text
F(tau)=0,
0<=sigma(tau)<1/3,
theta(tau)>19/20,
sigma=log(E/E0).
```

This is a necessary portal conditional on the assumed smooth preimage. It does not prove that a
preimage or portal trajectory exists, and it does not exclude one. It proves no continuation,
regularity, blowup, or Clay result.

## 1. Last return to the reference enstrophy

The set `{t in [0,T]: E(t)=E0}` is nonempty because it contains zero, and it
is closed by continuity. Let

```text
t0=max{t in [0,T]: E(t)=E0}.
```

Since `E(T)=E0 exp(z_*)>E0`, one has `t0<T`. There can be no sign change of
`E-E0` after `t0` without another zero, so

```text
sigma(t)>0 for t0<t<=T.                                  (1)
```

At `t0`, `sigma=0`. The periodic cubic barrier gives `theta(t0)<=1`; the
canonical identity

```text
F/C0=theta exp(sigma)-(1+sigma)                          (2)
```

therefore gives `F(t0)<=0`.

## 2. Final-arc fuel lemma

The following lemma is local to one arc and makes no global first-contact
assumption.

**Final-arc lemma.** Suppose `E(t0)=E0`, `sigma>=0`, and `F<=0` throughout
`[t0,t1]`. Then

```text
log(1+sigma(t1))
 <=gamma E0[H(t0)-H(t1)]/(2nu^4)
 <=gamma(E0/nu^2)^2/2.                                  (3)
```

Indeed, define

```text
kappa=gamma E0[H(t0)-H(t)]/(2nu^4),
Y=log(1+sigma),
b=nu^3 E'/[gamma E0 E^2(1+sigma)].
```

The unforced kinetic-energy identity `H'=-2nu E` gives

```text
kappa'=gamma E0 E/nu^3>0.
```

Direct differentiation gives, without division by `E'`,

```text
dY/dkappa=b.                                             (4)
```

Equation (2) is equivalently `F/C0=(1+sigma)(b-1)`. Thus
`F<=0` and `sigma>=0` imply `b<=1` on the arc. Integrating (4) proves the
first inequality in (3). The second follows from `H(t1)>=0`, kinetic-energy
decay, and Poincare:

```text
H(t0)<=H(0)<=E0.
```

Negative enstrophy-production intervals are allowed; they merely have `b<0`.
This is the B184 fuel calculation restated with exactly the hypotheses used on
the final arc, rather than B184's global first-contact wording.

## 3. First zero after the last return

If `F(t0)=0`, then (2) at `sigma=0` gives `theta(t0)=1`. Taking `tau=t0`
already gives the portal.

Suppose instead that `F(t0)<0`. Since `F(T)=0`, continuity gives a first zero

```text
tau=min{t in [t0,T]: F(t)=0}>t0.
```

On `[t0,tau]`, equations (1) and the first-zero definition give `sigma>=0`
and `F<=0`, so the final-arc lemma applies. It remains to prove both that
`tau<T` and that its zero is near saturation.

## 4. Exact inherited fuel cap

B187 does not copy an unverified decimal for `E_ref/nu^2`. Its builder first
invokes B184's standalone summary verifier, reparses the verified B184
certificate, and reads the exact rational

```text
U=6141946279742773657600000000000
  /1531093146204250943738539293717.
```

Exact arithmetic gives

```text
E_ref/nu^2<U<q=1003/250.                                (5)
```

The existing exact `machin_pi_bounds()` enclosure gives a lower endpoint
strictly above

```text
p=157/50.
```

Since `gamma=27/(8pi^4)`, (5) yields

```text
a:=gamma(E_ref/nu^2)^2/2
 <27q^2/(16p^4)
 =679056075/2430292804
 <9/32.                                                  (6)
```

If `tau=T`, then (3) and (6) give `log(1+z_*)<9/32`. The
exponential bound proved below gives `exp(9/32)<4/3`, while `z_*>32` gives
`1+z_*>33`. This is impossible. Hence

```text
tau<T.                                                   (7)
```

## 5. Rational exponential bounds

For every integer `n>=2`,

```text
n!>=2*3^(n-2).                                           (8)
```

The base case is equality, and multiplication by `n+1>=3` proves the
induction step. Consequently, for `0<=x<3`, the exponential series and a
geometric sum give

```text
exp(x)
 <=1+x+(x^2/2) sum_{j>=0}(x/3)^j
 =1+x+(x^2/2)/(1-x/3).                                  (9)
```

At `x=9/32`,

```text
exp(9/32)<=2459/1856<4/3.                               (10)
```

Applying (3), (6), and (10) at `tau` gives

```text
1+sigma(tau)<4/3,
sigma(tau)<1/3.                                         (11)
```

At a zero of `F`, (2) gives

```text
theta=(1+sigma)exp(-sigma).                              (12)
```

The right side decreases for `sigma>=0`. At `x=1/3`, (9) gives

```text
exp(1/3)<=67/48<80/57.
```

Together with (11) and (12),

```text
theta(tau)>64/67>19/20.                                 (13)
```

When `F(t0)<0`, (1) also gives `sigma(tau)>0`. Combining this strict case
with the launch-portal case proves the stated unified portal.

## 6. Truth boundary

The exact verdict is

```text
EXACT_B182_NEAR_SATURATION_FINAL_ARC_PORTAL_NECESSITY_ONLY
```

The theorem is conditional on an assumed smooth B182 preimage. It neither
constructs nor excludes that preimage, and it does not construct the portal
trajectory. The 3D Navier--Stokes Clay problem remains unsolved.
