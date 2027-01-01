# G2 post-horizon preregistration audit

Date: 2026-09-05.

## Result

```text
Claim: the fixed-field post-horizon peak/refinement experiment has an exact,
       executable, falsifiable preregistration.
Status: protocol frozen; implementation and post-horizon output absent.
Evidence: E1 documentation/protocol evidence only.
Clay door: none.
Classification: calibration reconnaissance.
```

The frozen documents are:

| Document | Lines | SHA-256 |
| --- | ---: | --- |
| `research/g2-post-horizon-peak-refinement-plan.md` | 883 | `08c1f95bc7f3ddddc25896340d5e50f0cd149c301a3156744ee9df79d43e1056` |
| `research/g2-post-horizon-python-design.md` | 145 | `f5b97bd3d5ea7ef1c8d03f51abe467dc3296c3886a23c755587d9c61fd1914ad` |
| `research/g2-post-horizon-python-findings.md` | 85 | `d2179832c43972e8f0c8418cc499e8b83f655593c46280b7646d674ced04830f` |

No post-horizon trajectory was run and no post-horizon scientific value was
inspected while choosing any literal in these documents.

## Independent review

Three independent read-only reviews were used before implementation:

- the mathematical protocol review froze the full `N={48,96}` by
  `dt={0.00025,0.000125,0.0000625}` hierarchy, `T=0.12`, first-sign-change
  event, Hermite estimate, empirical refinement uncertainty, tail gates, and
  exact claim ceiling;
- the implementation review mapped the existing transfer, projection,
  integrator, and hard-coded sealed diagnostic boundaries;
- the hostile scope review searched for post-selection, underresolved
  dissipation, ambiguous events, incomplete replay, and Clay overclaim.

The first two review rounds returned NO-GO. The final hostile and
implementation reviews both returned GO on the exact hashes above. Neither
reviewer ran a post-horizon trajectory or edited the reviewed files.

## False-pass paths removed

The review loop added or repaired:

1. native-endpoint palinstrophy tails in addition to enstrophy tails;
2. common physical-band comparisons instead of comparing grid-relative tails;
3. exact derivative-persistence indices and numerically separated stable
   Hermite-root arithmetic;
4. a fixed N96/h2 reference anchor and postpeak decay time;
5. an exhaustive eligibility matrix for order, refinement, sign, and wording;
6. full-horizon spatial and temporal vorticity-state comparisons;
7. separate `scientific_failed`, `resolution_inconclusive`, and
   `infrastructure_invalid` meanings;
8. complete versus failed-prefix execution envelopes;
9. full public reintegration rather than overstating state-only replay;
10. exact artifact encoding, atomic publication, disk/RSS/worker/wall gates;
11. an E2 ceiling stated for IFRK4 approximations, not an exact Galerkin or
    continuum trajectory;
12. explicit failure when a chi average contains an undefined denominator.

## Authorization boundary

This commit authorizes implementation and behavioral tests only. The first
post-horizon numerical step remains unauthorized until the implementation,
configuration, source closure, tests, resource preflight, and attempt marker
are complete and committed. Any change to the plan after inspecting new
trajectory output creates a new checkpoint.
