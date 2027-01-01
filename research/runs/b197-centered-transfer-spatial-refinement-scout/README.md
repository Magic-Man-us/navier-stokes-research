# B197 numerical evidence

`b197-pilot.json` is a deterministic N48/N64 finite-time ETDRK2 evidence
report. It validates every cumulative trapezoidal excess integral and its
endpoint log-`x` residual, strict Fourier audits, N64 CFL safety, N64 temporal
refinement, matched-timestep and refined spatial comparisons, and the declared
edge-tail gate. Its N48-fine reference is pinned to the validated B196 pilot
SHA-256 `20ef47f26d1774cdd692646f5216418739abfd859f43e378b564cfd7187c63b8`.

The N64 timestep and edge-tail gates pass, but both N48-to-N64 spatial
comparisons fail the declared 5-percent gate. This is a finite-resolution
underresolution finding for the derivative-weighted diagnostics, not a
continuum or trajectory conclusion. It remains numerical reconnaissance only.
