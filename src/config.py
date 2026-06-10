import os

# Feature flag controlling whether the memoized implementations (LCS, Levenshtein
# distance) are used instead of the original reference implementations.
#
# Toggled via the SV_USE_MEMO environment variable when running the pipeline:
#     SV_USE_MEMO=1 uv run python profile_run.py   # memoized
#     uv run python profile_run.py                  # original (default)
#
# Off by default, so the reference implementations run unchanged.
USE_MEMOIZATION = os.getenv("SV_USE_MEMO", "0") == "1"
