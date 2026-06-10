"""Profiling driver for the super-variants pipeline.

Run from the project root:

    uv run python profile_run.py

It profiles a full run of the pipeline (which executes on `import src`),
writes the raw stats to `profile.out`, and prints the most expensive
functions plus a focused breakdown of where `deepcopy` time comes from.
"""

import cProfile
import io
import os
import pstats
import sys

# Run headless. The pipeline's last step visualizes a result, which (a) blocks on
# an interactive window and (b) calls GUI-backend-only methods that don't exist on
# macOS. Neither is part of the compute we want to profile. Forcing the non-GUI
# "Agg" backend and stubbing the window/show calls makes the run headless. This
# patches matplotlib (an external lib), so all of `src` stays untouched.
os.environ.setdefault("MPLBACKEND", "Agg")
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


class _NoWindow:
    """Swallows GUI-only manager.window calls (e.g. showMaximized)."""

    def __getattr__(self, _name):
        return lambda *a, **k: None


_orig_get_manager = plt.get_current_fig_manager


def _safe_get_manager(*args, **kwargs):
    manager = _orig_get_manager(*args, **kwargs)
    if not hasattr(manager, "window"):
        manager.window = _NoWindow()
    return manager


plt.get_current_fig_manager = _safe_get_manager
plt.show = lambda *a, **k: None  # non-blocking no-op

# Skip actually rendering/saving figures: it's I/O we don't want to profile, and
# Agg's SVG renderer is stricter than the interactive backend (it rejects some
# drawing details the pipeline emits). No-op savefig keeps the run headless.
matplotlib.figure.Figure.savefig = lambda self, *a, **k: None

# Read the flag directly from the environment here. We must NOT import anything
# from `src` yet: importing any `src` submodule runs `src/__init__.py` (the whole
# pipeline) eagerly, which would execute it unprofiled and defeat the point.
_memo_enabled = os.getenv("SV_USE_MEMO", "0") == "1"
print(
    "Profiling with memoization "
    + ("ENABLED (SV_USE_MEMO=1)" if _memo_enabled else "DISABLED (reference path)")
)

# The pipeline prints a lot (and Gurobi is chatty). I/O would both skew the
# numbers and bury the report, so silence stdout only while the code runs.
_real_stdout = sys.stdout

profiler = cProfile.Profile()
with open(os.devnull, "w") as devnull:
    sys.stdout = devnull
    profiler.enable()
    import src  # noqa: F401  -- importing runs the whole pipeline
    profiler.disable()
    sys.stdout = _real_stdout

profiler.dump_stats("profile.out")

stats = pstats.Stats(profiler, stream=sys.stdout)

print("\n" + "=" * 70)
print("TOP 30 BY CUMULATIVE TIME (where the wall-clock goes)")
print("=" * 70)
stats.sort_stats("cumulative").print_stats(30)

print("\n" + "=" * 70)
print("TOP 30 BY TOTAL (SELF) TIME (the actual hot loops)")
print("=" * 70)
stats.sort_stats("tottime").print_stats(30)

print("\n" + "=" * 70)
print("DEEPCOPY: total cost and which call sites trigger it")
print("=" * 70)
stats.print_stats("deepcopy")
stats.print_callers("deepcopy")

print("\n" + "=" * 70)
print("LCS: cost of the multi-sequence alignment recursion")
print("=" * 70)
stats.print_stats("longest_common_subsequence")
