# Pressure--Riccati strong-H5/2 sharpness

## Result

The exponent ceiling in the below-`H^(5/2)` storage no-go is genuine. The
normalized stretching rate satisfies

```text
|r(u)|<=C_* ||u||_(H^(5/2)),
```

so `Z=r` is a fixed endpoint functional uniformly bounded on every strong
`H^(5/2)` ball. The exact evolution identity is

```text
r'=Qcal_nu-r^2.
```

Therefore, on any classical interval contained in `r>=0`, `Z=r` gives the
positive endpoint orientation for every `theta>=1`; changing `Z` to `-r`
gives the opposite convention. At `theta=1` with no constant subtraction the
statement is equality.

The result is not a regularity estimate. Useful Riccati damping requires
`theta<1`. At `C0=0`, the exact residual is the positive history
`(1-theta) integral r_+^2 dt`; for `C0>=0`, it is the only positive
nonconstant residual. That history is the surviving gate.

## Evidence boundary

The proof uses the exact pressure--Riccati identities already machine-replayed
by the sealed pressure packets and a direct periodic Sobolev interpolation:

```text
|R|<=C ||grad u||_3^3
   <=C ||u||_(Hdot^1)^2 ||u||_(Hdot^(5/2)).
```

No numerical constant, simulation, compact witness, BMO endpoint theorem, or
new machine enclosure is claimed. The Euclidean heat-flow corollary bounds
every critical shape ratio by the corresponding `2C_R3`, including multishell
and multicopy fields.

## Scope

Status: proven analytic sharpness/corrector theorem. Clay door: none. It does
not cover `r<0` portions, `theta<1`, history control, a fixed-horizon
continuation estimate, Tao's negative oracle, global regularity, or blowup.

Falsifier: an error in `E'=R-nu P`, `R'=Qp+nu Qnu`, the quotient derivative,
or the periodic `L3` Sobolev/interpolation bound. Next gate: a pressure-specific
control of the positive history for `theta<1`, tied to a named continuation
criterion and shown to fail for a frozen averaged sibling.
