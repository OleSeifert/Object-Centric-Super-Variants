from ocpa.objects.log.importer.ocel import factory as ocel_import_factory

from src.summarization import (
    summarization_selection as SS,
)
from src.generation import (
    inter_variant_generation as IEVG,
    intra_variant_generation as IAVG,
)
import src.config as config

import csv
import copy
import math
import random

NUMBER_REPETITIONS = 5
SIZES = [16, 32]

filename = "./data/P2P.jsonocel"
ocel = ocel_import_factory.apply(file_path=filename)

config.USE_MEMOIZED_LCS = False
config.USE_MEMOIZED_LEVENSHTEIN = False
config.USE_FAST_DETERMINE_SUBSETS = False
config.USE_FAST_UNIQUE_SUMMARIZATION_SET = False

all_summarizations, per_variant_dict, per_encoding_dict = (
    IAVG.complete_intra_variant_summarization_from_process(ocel)
)
selected_summarizations = SS.intra_variant_summarization_selection(
    all_summarizations, per_variant_dict, per_encoding_dict
)

super_variants = [
    s for s in selected_summarizations if len(s.get_lanes_of_type("offer")) < 8
]

# Pre-draw all random samples so both runs use the exact same input
predrawn_samples = {}
for size in SIZES:
    predrawn_samples[size] = []
    for iteration in range(NUMBER_REPETITIONS):
        sample = random.sample(super_variants, size)
        predrawn_samples[size].append(sample)

header = [
    "Level",
    "Total Time",
    "Mapping Time",
    "Clustering Time",
    "Summarization Time",
    "Size",
    "Number of Summarizations",
    "Average Number of Offers",
]


def run_hierarchy(label, use_memo):
    config.USE_MEMOIZED_LCS = use_memo
    config.USE_MEMOIZED_LEVENSHTEIN = use_memo

    for size in SIZES:
        print(f"\n{'=' * 50}")
        print(f"[{label}] Input size: {size}")
        print(f"{'=' * 50}")

        data = []
        for iteration in range(NUMBER_REPETITIONS):
            sample = copy.deepcopy(predrawn_samples[size][iteration])

            IEVG.NESTED_STRUCTURES = False

            try:
                hierarchies, times = IEVG.generate_super_variant_hierarchy_by_cost(
                    [(sv, None, None) for sv in sample],
                    math.inf,
                    0,
                    2,
                    meassure_times=True,
                    times=dict(),
                )

                for level in times.keys():
                    print(
                        f"  Iteration {iteration}, level {level}: {times[level][0]:.3f}s"
                    )
                    data.append([level] + times[level])

            except Exception as e:
                print(f"  Iteration {iteration} failed: {e}")

        suffix = "memo_compare_long" if use_memo else "non_memo_compare_long"
        out_path = f"performance_results/P2P_Random_{size}_hierarchy_f_{suffix}.csv"
        with open(out_path, "w", encoding="UTF8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(header)
            writer.writerows(data)
        print(f"  -> Wrote {out_path}")


run_hierarchy("NON-MEMO", use_memo=False)
run_hierarchy("MEMO", use_memo=True)
