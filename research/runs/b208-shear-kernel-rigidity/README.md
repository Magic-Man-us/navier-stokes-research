# B208 evidence packet

This directory freezes the exact kernel calculation and the quadratic and
cubic Taylor obstructions for \(v_0=(\cos z+\cos2z)e_1\).  Pi0 is the full
horizontal \(x,y\) average. The certificate and summary are deterministic.
The production summary validator independently anchors the proof, research
record, this README, and certificate digests; the focused test independently
anchors those files plus the Python source. The test cannot anchor its own
digest without a circular byte dependency, so its digest remains in the
summary and is frozen separately by the reported final hash. The summary does
not hash itself.

Fresh-copy replay includes the exact eager `ns_persistence` package closure,
including both package initializers, and asserts that the package and B208
module paths resolve inside the copied root. This prevents an editable checkout
from silently supplying the code under test.

From the research repository root, build the certificate with
PYTHONPATH=src .venv/bin/python -B -m ns_persistence.certification.shear_kernel_rigidity
build research/runs/b208-shear-kernel-rigidity/b208-certificate.json.  Then
replace build by summary, pass the root dot, and write
research/runs/b208-shear-kernel-rigidity/b208-summary.json.

This is a necessary finite-order obstruction for the named shear.  It does
not prove or exclude a branch, continuation, all-data regularity, a Clay
result, or literature novelty.
