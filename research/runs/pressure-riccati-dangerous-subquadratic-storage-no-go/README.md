# Dangerous-region subquadratic storage no-go evidence

This directory contains the canonical certificate and hash summary for the
positive-branch joint amplitude--frequency theorem.

The finite layer authenticates and transitively verifies the sealed
kinetic-storage source packet, reconstructs the positive Fourier values,
checks the strict eta threshold and every scaling power, and fail-closes the
quadratic and Clay boundaries. The local interval is existential rather than
numerically certified.

Build and verify from the repository root:

    PYTHONDONTWRITEBYTECODE=1 UV_CACHE_DIR=/tmp/ns-turnover-uv-cache \
      uv run python -B -m \
      ns_persistence.certification.pressure_riccati_dangerous_subquadratic_storage_no_go \
      build \
      research/runs/pressure-riccati-dangerous-subquadratic-storage-no-go/pressure-riccati-dangerous-subquadratic-storage-no-go.json

    PYTHONDONTWRITEBYTECODE=1 UV_CACHE_DIR=/tmp/ns-turnover-uv-cache \
      uv run python -B -m \
      ns_persistence.certification.pressure_riccati_dangerous_subquadratic_storage_no_go \
      summary . \
      research/runs/pressure-riccati-dangerous-subquadratic-storage-no-go/pressure-riccati-dangerous-subquadratic-storage-no-go-summary.json

    PYTHONDONTWRITEBYTECODE=1 UV_CACHE_DIR=/tmp/ns-turnover-uv-cache \
      uv run python -B -m \
      ns_persistence.certification.pressure_riccati_dangerous_subquadratic_storage_no_go \
      verify . \
      research/runs/pressure-riccati-dangerous-subquadratic-storage-no-go/pressure-riccati-dangerous-subquadratic-storage-no-go-summary.json

Claim: for every theta below 201, fixed endpoint storage with subquadratic
L2-ball envelope cannot repair the pressure--Riccati bound on this family of
true 3D periodic dangerous-region trajectories.

Status: proven route elimination. Clay door: none. Arbitrary quadratic,
derivative-sensitive, frequency-dependent, and history storage remain open.
