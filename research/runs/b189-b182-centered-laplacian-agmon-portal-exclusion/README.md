# B189 evidence packet

This directory stores B189's exact certificate and summary. The packet is
conditional on Lu Lu--Doering's scalar Agmon estimate, Appendix A (A.7),
(A.14), DOI `10.1512/iumj.2008.57.3716`; that external primary source is not
vendored or byte-locked here. The no-`sqrt(3)` vector step is the packet's
local fixed-direction component extension, not a claim about the source's
published scope.

Build and verify:

```bash
.venv/bin/python -B -m \
  ns_persistence.certification.b182_centered_laplacian_agmon_portal_exclusion \
  build . research/runs/b189-b182-centered-laplacian-agmon-portal-exclusion/b189-certificate.json

.venv/bin/python -B -m \
  ns_persistence.certification.b182_centered_laplacian_agmon_portal_exclusion \
  summary . \
  proofs/b189-b182-centered-laplacian-agmon-portal-exclusion.md \
  research/b189-b182-centered-laplacian-agmon-portal-exclusion.md \
  research/runs/b189-b182-centered-laplacian-agmon-portal-exclusion/README.md \
  research/runs/b189-b182-centered-laplacian-agmon-portal-exclusion/b189-certificate.json \
  research/runs/b189-b182-centered-laplacian-agmon-portal-exclusion/b189-summary.json
```

B189 excludes the specific assumed smooth B182 preimage, conditional on the
stated Agmon lemma. It does not prove an arbitrary continuation, regularity,
blowup, or Clay result.
