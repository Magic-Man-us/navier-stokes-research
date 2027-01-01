# B123 near-2D theorem audit: final post-repair hostile review

Date: 2026-08-29

## Verdict

**GO. No actionable findings.**

The repaired audit correctly carries Iftimie's unnormalized two-dimensional
Parseval factor into the B56 gate, correctly locates Ponce et al. Theorem 4 on
journal p. 333, and leaves every previously accepted theorem-scope,
normalization, numerical, and nonclaim statement unchanged.

This is a narrow report-promotion verdict. It is not a Navier--Stokes trajectory
or regularity certificate.

## Frozen byte locks

The reviewed input matched the assigned SHA-256 before review:

```text
/tmp/b123_near_2d_theorem_applicability.md
fd0b00e9567652eea924bf79c343917ed67800926758a3af856eb90461913b34
```

The predecessor hostile review also matched its frozen lock:

```text
/tmp/b123_near_2d_theorem_hostile_review.md
9c45d69dd148fe0f3f63a5af3b78497277f384057728df492ac9ac7b02385da8
```

The exact SHA-256 of this final review is reported after the file is frozen in
the handoff; a file cannot contain its own ordinary SHA-256 without changing
that hash.

## Exact change isolation

The prior reviewed audit had SHA-256

```text
054d7245caedbb6c84349248b6d869ce2af99c706a9a527153cccf5ca0ff6bd4
```

and length 16,384 bytes. I reversed only these three textual changes in memory,
without writing either source version:

1. changed the repaired Iftimie gate
   `exp((2 pi)^2 V0/C(delta))` back to the old `exp(V0/C(delta))`;
2. removed the dependent repaired normalization prose and restored the old
   `C exp(-V0/C)` sentence;
3. changed Ponce journal `p. 333` back to the old `p. 334`.

The reconstructed byte stream was exactly 16,384 bytes and had SHA-256

```text
054d7245caedbb6c84349248b6d869ce2af99c706a9a527153cccf5ca0ff6bd4.
```

Thus the frozen repaired bytes differ from the previously reviewed bytes only
by the requested repairs. Every prior GO item is byte-for-byte unchanged.

## Repair 1: Iftimie normalization

The repaired equation (II) is

```text
|S0| exp((2 pi)^2 V0/C(delta)) < C(delta).
```

This is the correct substitution into Iftimie 1999, Theorem 2.2 at frozen
viscosity one:

- Definition 1.2, journal p. 481, defines the anisotropic perturbation norm by a
  Fourier-coefficient sum.
- On the same page, the proof of Lemma 1.3 explicitly has
  `||Delta_(q,q')u||_L2^2=(2 pi)^3 sum_n ...`, establishing that ordinary
  spatial `L2(T3)` is unnormalized.
- Theorem 2.2, journal p. 497, puts the ordinary `||v0||_L2(T2)^2` in the
  exponent.
- Since the audit's `V0` is the two-dimensional coefficient-square sum,
  `||P0||_L2(T2)^2=(2 pi)^2 V0`.

The dependent sentence is also now correct:

```text
C exp(-(2 pi)^2 V0/C)
```

is unbounded as `C -> infinity`. Therefore the repaired audit retains the exact
truth boundary **UNDECIDABLE**: the correction prevents a false executable
substitution but does not allow uniform rejection of all positive `C(delta)`.

## Repair 2: Ponce theorem location

The repaired audit cites Ponce--Racke--Sideris--Titi Theorem 4 at journal
p. 333. The primary PDF has the theorem statement on p. 333 and begins `Proof
of Theorem 4` on p. 334. Its quoted whole-space, two-component-base, `L1(R2)
intersect H1(R2)`, and `H1(R3)` perturbation hypotheses remain accurate.

## Replayed locks and computations

All five repository evidence locks in the audit match current read-only bytes.
All five primary PDFs and all five deterministic text extractions also retain
the SHA-256 values recorded by the audit and the predecessor hostile review.

The exact launch reconstruction was replayed from the locked B56 generator. It
returned 44 total modes, 40 `k3=0` modes, and four shear modes, with

```text
V0
= 967008584924884214706238798967162171055120200
  /1282667061888222790430743663641849,

||S0||_(coefficient L2)^2 = 170/81,

||S0||_(H^(1/2))^2
= 2 sqrt(2)+(8/81)sqrt(5)
= 3.04927334474616932687835756384964566...,

1/(e V0)
= 4.87965514776799149502982038256346e-13.
```

The four shear coefficient squares were independently recovered as

```text
k3=-2: 4/81,   k3=-1: 1,   k3=1: 1,   k3=2: 4/81.
```

These values reconfirm the anisotropic norm formula, Gallagher's exact
constant-free failure at viscosity one, and the normalization ledger. No
scientific recomputation changed after the report-only repair.

## Prior GO items

The byte-isolation check and unchanged source locks preserve the predecessor
review's accepted conclusions:

- Iftimie 1999, Theorem 2.2 is structurally matched to a 2D3C base but its
  nonexplicit `C(delta)` prevents an executable certificate.
- Gallagher 1997, Theorem 2.1 assumes an existing finite-energy 3D weak
  solution and supplies a stability estimate; it does not upgrade B56 to a
  global strong solution.
- Gallagher 1997, Theorem 2.3 fails its displayed sufficient condition for
  every positive displayed `C` at the frozen viscosity one.
- Ponce et al. Theorem 4 is a whole-space theorem with an embedded
  `(v1,v2,0)` base and does not cover the periodic 2D3C split.
- Zadrzynska--Zajaczkowski Theorem 1.3 requires a strictly two-component base;
  its alternate split has an unevaluated `gamma` condition.
- Chemin--Gallagher Theorems 1 and 4 admit the exact 2D3C decomposition but
  lack a certified interaction Besov norm and numerical `C0` for B56.
- No change of hidden theorem constant, viscosity, or grade-1/grade-2 support
  creates a certificate for the frozen viscosity-one datum.

## Verification record

Read-only verification performed:

1. SHA-256 replay of the repaired audit, prior hostile review, five repository
   artifacts, five primary PDFs, and five text extractions: all matched.
2. In-memory inverse-repair hash reconstruction: recovered the exact prior
   length and SHA-256.
3. Exact B56 field reconstruction and modewise rational square sums: passed.
4. High-precision decimal evaluation of the Gallagher norm and
   `1/(e V0)`: matched the frozen report.
5. Primary-source page/text replay for Iftimie Definition 1.2/Theorem 2.2 and
   Ponce Theorem 4: matched the repaired prose.

The input SHA-256 is replayed again after this report is frozen. No repository
file or reviewed input was edited.

## Promotion truth boundary

The repaired audit may be promoted only as a primary-source applicability
audit. It proves that no theorem in its five-paper set currently supplies a
direct global-strong certificate for the exact B56 split, and it gives a valid
constant-free rejection of Gallagher 1997, Theorem 2.3's sufficient gate at
viscosity one.

It does not prove or disprove global regularity of the B56 solution, validate a
numerical trajectory or nonlinear bridge, establish an arbitrary-data result,
or make a Clay Millennium claim.
