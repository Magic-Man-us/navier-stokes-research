from __future__ import annotations

import os
import sys

NUMERICAL_THREAD_ENVIRONMENT = (
    "OPENBLAS_NUM_THREADS",
    "OMP_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
)
NUMERICAL_THREAD_VALUES_BEFORE_PACKAGE_NUMPY = tuple(
    os.environ.get(variable_name) for variable_name in NUMERICAL_THREAD_ENVIRONMENT
)
NUMPY_IMPORTED_BEFORE_PACKAGE = "numpy" in sys.modules
