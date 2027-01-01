# B159 Python findings: exact sparse two-profile contact-defect gate

Status: proven

Scope: two finite-Fourier admissible contact states; reachability from the prescribed datum is
unknown.

## 1. Exact profile results

The base witness has 8 Hermitian modes and 24 nonzero projected nonlinear modes. Its exact
coefficients are

```text
(e,s,d;q4,q3,q2) = (72,8,152;1600,-80,336).
```

For `v=(3/5)W+(4/5)tau_(1,2,3) U_2 W`, the replay finds 16 Hermitian modes and 84 nonzero
projected nonlinear modes, with

```text
(e,s,d;q4,q3,q2)
= (72,728/125,11096/25;5349056/3125,-4528/25,17808/5).
```

Both fields are exactly mean-zero, Hermitian, and transverse.

## 2. Primary amplitude row

At `c=1600`, with `rho=(2*pi)^(-3/2)`, the directed certificate proves

```text
P=rho*(728/125)*1600-11096/25 > 0,
K=gamma*72^3*1600^4/P > 1,
r>1,
Q-(E')^2 > 1600^4*(769573298112/625) > 0.
```

The stored exact rational intervals display approximately as

```text
P       = 147.81909708963105...
K       = 573351774698848.99...
r       = 22152434147323912.18...
log(r)  = 37.636723779148325...
E0      = 8.32053032069464e-9...
defect  = -3.2178080424278443e23... < 0.
```

Exact endpoints, not the decimal displays, are serialized. The two root endpoint residual
intervals have strict opposite signs.

The direct material replay visits 16 initial modes, 105 residual support modes, and 361
linearized support modes. It evaluates 256 and 3,360 ordered pairs respectively. Its complete
`E''` interval contains the independently reconstructed polynomial `E''` interval.

## 3. Base control

At `c=400`, the unmixed base profile also has positive production, `K>1`, a unique `r>1`, and a
strictly negative contact defect. Its root is approximately

```text
r = 220096848430657.4...
```

Thus two-profile mixing is not required to refute the all-state favorable-defect inequality. The
primary row remains the requested B158-style finite two-profile sample, but it is not a boundary
passage theorem.

## 4. Proven statement

The executable proves the finite-state algebraic lemma

```text
E'>0 and K=gamma*E^3/E'>1
    => unique r>1 and E0=E/r satisfying logarithmic contact;
Q>(E')^2
    => strict negative contact defect.
```

Both sealed rows satisfy the hypotheses. Therefore the stronger assertion that every admissible
state has favorable logarithmic-contact defect is false.

## 5. Open boundary

Nothing here places either state on the B56-launched Navier-Stokes trajectory. The packet does not
produce a first contact, invalidate a theorem restricted to reachable contacts, establish a
trajectory tube, or prove an endpoint/lifespan/continuation result. It makes no blowup, global
regularity, arbitrary-data, or Clay claim. The truth boundary records
`reachability_proved=false`; reachability itself remains unknown.

## 6. Frozen evidence

The profile, transcendental, contact, and aggregate mathematical payloads have frozen SHA-256
digests. Source locks cover the mathematical sources and complete fresh-import local Python
dependency closure. The focused test additionally locks the owning module and both research
records. Final verification commands and timing belong in the promotion report, not the
runtime-independent certificate.
