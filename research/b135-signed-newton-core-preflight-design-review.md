# Independent exact-byte rereview: B135 signed-Newton core preflight design v6

Date: 2026-08-29

## Verdict: GO

No actionable defect remains at the frozen no-launch design-precursor scope.

## 1. Exact bytes and repair scope

The reviewed v6 input matched the supplied SHA-256 exactly before and after
review:

```text
cc2e47b9e87fe6764e3fb204ae813ea4c81a15e2efee665309466147886e994a
  /tmp/b135_signed_newton_core_preflight_contract_v6.md
```

The comparison inputs also match their frozen hashes:

```text
83ddfc154a3419239d15ccec3896b8e4fe6d657904086718408a2edcfa0653c0
  /tmp/b135_signed_newton_core_preflight_contract_v5.md
823f27886be86460fe80ae458384a5381e2fbbeabd426568afb103d04a1a7fb4
  /tmp/b135_signed_newton_core_preflight_contract_review_v5.md
```

The exact v5-to-v6 diff contains only:

1. title, supersession, and frozen-review provenance updates;
2. mechanical `v5` to `v6` scope references;
3. M11's `-2A` to `+2A` correction and its explicit exact rational;
4. corresponding truth-boundary wording that v6 preserves v5's design-level
   closures.

No equation, norm, set, source lock, nine-block owner, matrix formula,
mutation target other than M11's expected trace, operation order, resource
bound, or nonclaim changed.

## 2. M11 correction

The repaired trace is exact. With

```text
A=30889936520125956292726796700/3979371285238477 > 0,
```

the named canonical polynomial is `F(c2)+g2`. Therefore

```text
baseline F(c2)=-g2: (-A)+A = 0,
mutant   F(c2)=+g2: (+A)+A = +2A.
```

Independent exact rational reduction gives

```text
+2A=61779873040251912585453593400/3979371285238477,
```

exactly the value now frozen in v6. A correct M11 child can therefore match
both baseline and mutant traces; the sole v5 blocker is closed.

## 3. Previously accepted facts remain intact

All 20 permanent repository-relative inputs still independently match their
listed SHA-256 values. The source table remains independent of `/tmp`
provenance, and the future implementation packet must lock the final v6 hash.

Because the remainder of v5 is byte-identical, the facts independently checked
in the v5 hostile review remain unchanged:

- M02 reconstructs support 44 and mutant digest
  `cf7ae9987b6e06d37f21465d2c4bbda7061fcf8000e0cc5f48eccbf0cdb5e9ae`,
  with broken Hermitian and Gamma-lattice invariants;
- M18 is the actual `B_PT=P DN(c2)T` tail-to-core column, with
  `z1=-i*4394/3`, `z2=0`, and no conjugate cancellation because grade `-7`
  would require unavailable center grade `12` to reach output grade `5`;
- M26 executes `owner(i)=i mod 8` on indices `0,...,15`; its baseline/mutant
  assignments, congruence distinction, and all per-worker hashes remain exact;
- child trace outcomes remain evidence evaluated by the parent at fixed P9
  indices, not child scientific terminals or an accidental parent failure;
- every mutation has a fixed executed witness or real typed/digest boundary,
  with no remaining design-level M02/M18 or numerical-detectability deferral;
- the simultaneous `C_t(W)` norms imply the safe all-nine-entry `R0` bound;
- `M=DE`, all nine disjoint block owners, seven principal minors, determinant,
  and adjugate signs remain correct.

Section 12's future exact implementation/schema/fixture/trace/runner/watchdog
packet is an explicit fail-closed no-launch requirement, not authorization or
an unresolved scientific witness. V6 authorizes no implementation, allocation,
benchmark, interval array, scientific run, or `SignedNewtonCorePass`.

The nonclaims remain exact: no finite or positive-time infinite support claim
for `c2`, propagator, later-iterate inverse, unconditional Carleman obstruction,
continuation, singularity, blowup, arbitrary-data theorem, or Clay result is
asserted. A future failure would classify only this bounded sufficient route.

No implementation, scientific run, interval allocation, benchmark, or
repository edit was performed in this rereview.

## 4. Disposition

GO for the frozen B135 v6 no-launch design precursor. Any implementation or
scientific execution remains contingent on the separately frozen and
independently reviewed exact-byte packet mandated by Section 12.
