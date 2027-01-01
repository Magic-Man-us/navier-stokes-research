# B188 evidence packet

`b188-pilot.json` is the deterministic 12-candidate two-shell smoke replay. Its negative result
has no broad-search meaning. The report evaluates the strict portal cap `rho<(67/48)U`, derived
from `rho/rho_0=exp(sigma)`, `sigma<1/3`, and `exp(1/3)<=67/48`; it does not use the invalid
linear `4U/3` cap.

Refinements carry their complete deterministic N26/N32 candidate records. Their baseline links,
grids, diagnostics, and contribution to the reported extrema are revalidated on JSON load.

Build:

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -B -m \
  ns_persistence.experiments.portal_shell_deficit_scout \
  --output research/runs/b188-portal-shell-deficit-scout/b188-pilot.json
```

The JSON is a numerical reconnaissance record. It proves no finite-shell bound, tail estimate,
portal contradiction, trajectory statement, regularity result, or Clay result.

Frozen SHA-256 values:

```text
source    266a347884bea66a74f05bfac7ee6bf1345ccc1edd2f80d8d57bf1dba7e3c28f
test      157512d3d1c51cc6c679ccd7a4bf5c449379cf0ae22d2ee7257ef182b34879d7
research  91054872fbeec03dc244de24511d00ba140eed6c5731f873ba86dd87a82d0b5a
pilot     a1607d428d605b162ff70f8e3bf85adc4dff8c7bef219e71dcdcddfa7b1a7819
```
