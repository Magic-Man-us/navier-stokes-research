# B148 Python findings

Date: 2026-08-30
Status: implementation evidence for the selected-pair obstruction and cubic
boundary

## Red test

The first focused run failed during collection with

```text
ModuleNotFoundError:
No module named 'ns_persistence.certification.degree_three_storage'
```

This fixed the TDD boundary before the implementation existed.

## Exact physical replay

For

```text
e=(0,0,1),
r2=(-338,1690,-2),
a=(-338,1690,0),
i b=i(1690,338,0),
```

the exact B144 bilinear map returns

```text
inner=((5019881360,0),(1003976272,0),(0,0)),
outer=((0,-14910774478387840),(0,-2982154895677568),(0,0)).
```

At physical Hermitian amplitude `251`, the certificate reconstructs

```text
E=748538569376,
D=1111710395503716112,
R3=235787819431140989267840,
R3/E=314997555340,
2D/E=2970349.
```

The exact comparison result is

```text
beta(T4)
>128988243601809970616644036467024669
 /115613194740999100820425029313374500000,

beta(T4)868276^2
>6077790699021557295964507161354023778783323109
 /7225824671312443801276564332085906250.
```

The cost is approximately `841120699.0879885`, more than three orders of
magnitude above the B146 signed cap.

## Review-driven corrections

The initial plan made two claims that did not survive hostile replay.

First, it described `R3=DB2[Q]` as though the selected cubic witness were the
whole remainder. The corrected preflight and certificate expose an infinite
lattice family before any quartic claim.

Second, it said the selected `h` cancels only one monomial. The exact heat
polynomial has the symmetry

```text
A_n=A_(-n-1),
```

so `n=1` and `n=-2` share the selected rate. The certificate now replays both
members, stores the complete selected heat block, and uses `n=2` for the
incompatible rate.

A further sign/scope repair distinguishes two different residual statements.
If the same `h` is hypothetically attached to the `n=2` block, its residual is
`-8h`. If the actual finite storage contains only the selected orbit, the
omitted `n=2` block remains with coefficient `g`. The model stores both facts
separately.

The public outcome was also narrowed from an overbroad degree-two obstruction
to the exact selected-pair quadratic normal form plus scalar-energy ansatz.
Other quadratic storages and reachable-set estimates remain open.

## Certificate hardening

The final implementation

- strictly revalidates B147 and the complete launch coefficient digest;
- reconstructs `q`, `g`, and `h` from exact heat atoms;
- evaluates both bilinear layers instead of trusting stored coefficients;
- owns the scaled physical `E`, `D`, and `R3` values;
- derives the beta bound entirely from exact fractions;
- directly replays family members at `n=-2,1,2`;
- reconstructs the all-index transversality identities; and
- freezes every promoted and unproved statement in a truth ledger.

The canonical mathematical digest is

```text
8011956bdada857d597f809eee39a94c3887ae7413faf23547123944bbe7fc7e.
```

## Verification boundary

The permanent focused gate consumes the full B147/B146 predecessor chain and
is therefore intentionally expensive. Independent review passed the current
seven-test file in 456.46 seconds and independently reconstructed the digest.
The final root mathematical and mutation gate passed six tests with the
source-lock test deselected in 436.15 seconds. Source locks are run separately
after all evidence bytes are frozen.
Repository-wide lint, typing, scanners, and diff checks are recorded in the
hostile review rather than inferred from the focused test.
