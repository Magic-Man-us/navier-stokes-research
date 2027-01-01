# B110 vertical-grade Lieb--Robinson theorem design: label/source-lock rereview

Date: 2026-08-29

## Verdict

**ACCEPT. No actionable findings.**

The reviewed design is:

```text
1de304de1ffa8bb7a1acbaa5e910ec8607c4147bc190bcf5c1b5fb024e62b080
research/b110-vertical-grade-lieb-robinson-route.md
```

The hash matched before and after the rereview.  No B110 application was run.

## Defect closure

The final design requires nonnegative integer grade cutoffs `M>=m0`, so the
input and output projections are disjoint and

```text
N=ceil((M-m0+1)/b)>=1.
```

The equations are uniquely labeled `(1)` through `(15)`.  Every earlier
proof-critical finding was also rechecked:

1. the base evolution, measurability, perturbed evolution, and convergent
   nonautonomous Dyson series are explicit hypotheses;
2. the bounded Dyson term has the correct `M0` factors and factorial;
3. the relative interaction has orientation `B_r(t)V(t,s)` and exact factor
   `Gamma(delta)^j/Gamma(j delta+1)`;
4. the forced bound has denominator `Gamma(j delta+2)`;
5. the one-sided `beta_mu,kappa_mu` constants are not reused for the symmetric
   `exp(mu|m|)` space, which has `beta_abs,kappa_abs`;
6. exact B96 reconstruction gives 160 nonzero-grade `D1` rows, of which 80
   have nonzero vertical component, so the complete center is never assigned
   a bounded same-space `beta`;
7. finite-support forcing is not applied to the unknown `Q(w,w)`; and
8. all application constants, the nonlinear closure, endpoint trace, and
   uniqueness identification remain explicit open obligations.

The accepted result is a theorem design and exact support audit.  It is not a
computed propagation constant, trajectory enclosure, B95 entry, continuation
theorem, arbitrary-data theorem, or Clay result.
