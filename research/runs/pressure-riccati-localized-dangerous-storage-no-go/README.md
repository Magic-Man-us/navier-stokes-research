# Localized dangerous-storage no-go evidence

This directory contains the canonical certificate and hash summary for the
localized positive pressure--Riccati theorem.

The machine-replayed layer authenticates the sealed periodic source, directly
checks its pressure-Poisson zero mode, and verifies every expanding-torus
pullback and Jacobian power. The compact localization, pressure multiplier
limits, and common local interval are analytic theorem components, not
numerically enclosed witnesses.

Build and verify from the repository root:

    PYTHONDONTWRITEBYTECODE=1 UV_CACHE_DIR=/tmp/ns-turnover-uv-cache \
      uv run python -B -m \
      ns_persistence.certification.pressure_riccati_localized_dangerous_storage_no_go \
      build \
      research/runs/pressure-riccati-localized-dangerous-storage-no-go/pressure-riccati-localized-dangerous-storage-no-go.json

    PYTHONDONTWRITEBYTECODE=1 UV_CACHE_DIR=/tmp/ns-turnover-uv-cache \
      uv run python -B -m \
      ns_persistence.certification.pressure_riccati_localized_dangerous_storage_no_go \
      summary . \
      research/runs/pressure-riccati-localized-dangerous-storage-no-go/pressure-riccati-localized-dangerous-storage-no-go-summary.json

    PYTHONDONTWRITEBYTECODE=1 UV_CACHE_DIR=/tmp/ns-turnover-uv-cache \
      uv run python -B -m \
      ns_persistence.certification.pressure_riccati_localized_dangerous_storage_no_go \
      verify . \
      research/runs/pressure-riccati-localized-dangerous-storage-no-go/pressure-riccati-localized-dangerous-storage-no-go-summary.json

Claim: for every theta below 201, no fixed endpoint storage uniformly bounded
on one whole local L2 ball repairs the pressure--Riccati bound along every
true 3D periodic dangerous-region trajectory.

Status: analytic theorem with machine-replayed source and covariance. Clay
door: none. Derivative/frequency-unbounded storage, histories, fixed physical
horizons, continuation, regularity, and blowup remain open.
