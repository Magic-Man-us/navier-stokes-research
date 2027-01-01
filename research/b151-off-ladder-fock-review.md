# B151 independent mathematical review

Date: 2026-08-30
Status: three independent exact audits returned GO for the narrow theorem

## Review sequence

The first sparse witness used

```text
p=(1,0,0),
q=(-339,1690,0).
```

Its algebra and adverse sign were correct, but independent review found that
`p` lies outside the frozen B56 horizontal Gamma lattice. That witness rejects
a full-space universal comparison but would leave a symmetry-restricted
loophole.

The final witness replaces it with

```text
p=2e,
q=k0-2e.
```

This change is material. Both modes, every generated nonzero output, and both
target fiber residual rows lie in Gamma.

## Independent replays

Three separate calculations reconstructed:

- transversality and Hermitian normalization;
- both ordered cross-curl interactions;
- the complete sixteen-pair output census;
- `x=0`, `c_2=1`, `F_e=0`, and `R_0=R_4=-i lambda`;
- exact vanishing of every positive Fock degree;
- energy `11881376` and dissipation `17645934482176`;
- the comparison rate `2970352` and defect ratio `845/2`;
- every rational window, heat, retention, cost, and gap constant; and
- the distinction between an invariant-lattice universal comparison and a
  frozen-datum reachable comparison.

One review also derived the smaller actual-history dual formulation. It
removes `D_xV[F_e]` by putting the complete low history inside the propagator,
not by dropping or bounding the forcing. The launch identities
`x(0)=-1/8788` and `c(0)=0` were replayed from the frozen field.

Hostile implementation review then rejected an initial proof that used only
`l2` contraction while leaving `R in L1_t l2_d` unproved. The repaired theorem
adds the weighted-`l1` Dyson bound with `2I<849`, combines it with B150's
coefficientwise residual estimate, and proves absolute pairing integrability
and vanishing finite-cylinder boundary rows. The narrower residual norm claim
remains false.

## Scope audit

The theorem is a no-go result for the B150 storage plus nonnegative scalar
total energy under a universal comparison, including a comparison restricted
to Gamma. It is not a no-go theorem for a certified reachable set because the
quartet has not been shown reachable from B56.

No support-integral estimate, target endpoint, B106/B95 entry, strong
existence, uniqueness, continuation, global regularity, arbitrary-data
regularity, or Clay solution was promoted.
