# Super Variants

[![uv](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/uv/main/assets/badge/v0.json)](https://github.com/astral-sh/uv)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

This repository contains a fork of the original code used in the paper "Super Variants" by Jan Niklas Adams, Emilie Hastrup-Kiil, Gyunam Park, and Wil M. P. van der Aalst, published in the Proceedings of the International Conference on Business Process Management (BPM 2024), Lecture Notes in Computer Science, vol. 14940, pp. 111–128, Springer, 2024.

It was forked for the purpose of the seminar "Object-Centric Process Mining" offered by the PADS chair at RWTH Aachen, under supervision of Lukas Liß in the summer semester 2026.
The task was to revisit the paper, in a term paper, which could provide (optional) extensions.

This code contains a restructuring of the original code, with some "minor" code improvements and the additional feature of **explicit object multiplicity**.
Below steps to set up the code and explaining the structure of the code are explained.

## Installation

### Python Dependencies

We recommend installing the needed dependencies via [uv](https://docs.astral.sh/uv/).
Simply install uv on your machine and run the `uv sync` from the root directory and all dependencies should get installed automatically.

### Gurobi Solver

The implementation uses the [Gurobi](https://www.gurobi.com/) solver to solve the linear programs, needed in the super variant process.
To run the code, a Gurobi license is needed.
If you are an academic, you can obtain an academic license [here](https://www.gurobi.com/academics).

## Code Structure and Architecture

The architecture was given by the original authors of the paper.
We simply moved files into directories according to the domain, and included the handling of explicit object multiplicities.
The following is merely a description of an already existing architecture.

### Module Layout

The implementation lives under `src/`, split into four packages by responsibility, plus a handful of top-level scripts that drive and evaluate the pipeline.

```text
src/
├── model/                          # Core data structures
│   ├── input_extraction_definition.py   # OCEL extraction: lanes, interaction points
│   └── super_variant_definition.py      # SuperVariant, SuperLane, ObjectMultiplicity, constructs
├── summarization/                  # The merging algorithms
│   ├── intra_variant_summarization.py   # Merge lanes within one variant
│   ├── inter_variant_summarization.py   # Generalize two super variants
│   ├── inter_lane_summarization.py      # Merge lanes via longest-common-subsequence
│   ├── inter_lane_alignment.py          # Align interaction points across merged lanes
│   └── summarization_selection.py       # Hitting-set selection of representatives
├── generation/                     # Orchestration
│   ├── intra_variant_generation.py      # Drive summarization over a whole log
│   └── inter_variant_generation.py      # Build the super variant hierarchy
└── visualization/                  # Output
    ├── super_variant_visualization.py   # Chevron-based SVG rendering
    └── super_variant_hierarchy.py       # Interactive hierarchy navigation
```

The top-level scripts (`src/case_study.py`, `src/benchmark.py`, `src/performance_evaluation.py`) wire these packages together for concrete runs, and `src/config.py` holds optimization flags.

At a glance, the packages depend on one another as follows: `model` defines the vocabulary, `summarization` operates on it, `generation` orchestrates the summarization steps, and `visualization` renders the result.

```mermaid
flowchart LR
    model[model<br/>data structures]
    summ[summarization<br/>merging algorithms]
    gen[generation<br/>orchestration]
    vis[visualization<br/>SVG / navigation]

    model --> summ
    summ --> gen
    gen --> vis
    model --> vis
```

### The Super Variant Process

A Super Variant is built by progressively abstracting an Object-Centric Event Log (OCEL) into ever more general process structures. The pipeline runs in five stages:

```mermaid
flowchart TD
    A[OCEL event log] --> B[1. Input extraction<br/>per-object lanes + interaction points]
    B --> C[2. Intra-variant summarization<br/>merge same-type lanes within a variant]
    C --> D[3. Selection<br/>minimal representative set via hitting set]
    D --> E[4. Inter-variant summarization<br/>pairwise generalize via lane alignment + LCS]
    E --> F[5. Hierarchy generation<br/>recursively merge up to a root super variant]
    F --> G[Visualization<br/>SVG + interactive hierarchy]
```

1. **Input extraction.** Each process execution in the OCEL is decomposed into *lanes* — one activity sequence per object instance — together with the *interaction points* where multiple objects participate in the same event. This is handled by `extract_lanes` in `src/model/input_extraction_definition.py`.

2. **Intra-variant summarization.** Within a single variant, lanes of the same object type that share the same interactions are merged into a single `SuperLane`. How many object instances a lane represents is captured as an **object multiplicity** (see below). The result is one or more `SummarizedVariant` candidates per variant.

3. **Selection.** Across the whole log there are many possible summarizations. A hitting-set optimization (`intra_variant_summarization_selection`) picks a minimal set of summarizations that still covers every variant, yielding the initial set of `SuperVariant` objects.

4. **Inter-variant summarization.** Two super variants are generalized into one by aligning their lanes (a cost-minimizing matching) and merging each aligned pair using a longest-common-subsequence algorithm. Diverging behavior becomes choice/optional constructs; multiplicities are unioned.

5. **Hierarchy generation.** Step 4 is applied recursively — merging pairs or groups level by level — until the chosen number of top-level super variants (potentially a single root) is reached. The output is a hierarchy that can be explored top-down or bottom-up.

### Two Deliberately Open Design Choices

The paper leaves two ingredients **abstract on purpose**: the *intra-variant summarization function* (which lanes inside a variant get merged) and the *distance function* used to align lanes during inter-variant summarization. They are presented as plug-in points so that different concretizations can be substituted. This section documents the concrete choices made by **this** implementation, so the behavior is not a black box.

#### The intra-variant summarization function

*Question the paper leaves open:* within a single variant, which lanes of the same object type should be folded into one `SuperLane`?

*What this implementation does* (`get_candidates` in `src/summarization/intra_variant_summarization.py`): two lanes are considered **merge candidates if and only if** they have the **same object type** *and* participate in **exactly the same set of interaction points** (i.e. they interact with the identical set of other lanes). Lanes that share an object type but differ in their interactions are kept separate, because merging them would distort the interaction structure.

Rather than committing to a single merge of each candidate group, the implementation enumerates **all set-partitions** of every candidate group (`get_partitions` / `__partition`). Each part of a partition is summarized into one `SuperLane` by aligning its lanes with the longest-common-subsequence routine (`__inter_lane_summarization(..., intra=True)`), turning differences into choice constructs and recording the object multiplicity as an exact count. Partitions that produce redundant or subsumed lanes are pruned. The result is the set of **all unique valid summarizations** of the variant — the later hitting-set *selection* stage is what ultimately commits to one representative per variant.

*How the generation is driven* (`complete_intra_variant_summarization_from_process` in `src/generation/intra_variant_generation.py`): the approach is **exhaustive generate-then-deduplicate**. Each variant is summarized independently into *all* of its valid summarizations (above), and equal results are collapsed using each summarization's canonical **lexicographic encoding** (`encode_lexicographically`), while remembering which variants every unique summarization can represent. To keep the combinatorics tractable, generation applies a **complexity guard**: a variant is only summarized if its largest interaction point involves **at most six lanes** — variants exceeding this bound are skipped rather than enumerated. The unique summarizations are then organized (`__determine_subsets`) into a universe of candidates plus per-variant coverage subsets — exactly the set-cover instance consumed by the hitting-set selection in the next stage. (Note the current driver also caps the run to the first ten variants of the log.)

#### The inter-variant distance function

*Question the paper leaves open:* when generalizing two super variants, how costly is it to align a given pair of lanes, and which alignment is "best"?

*What this implementation does* (`decide_matching` and `levenshtein_distance` in `src/summarization/inter_variant_summarization.py`): lanes are matched **only within the same object type**, and the cost of matching two lanes is the **Levenshtein (edit) distance** between their activity sequences. Concretely, the distance is computed over the lanes' *realizations* (the concrete underlying activity sequences); by default (`MINIMUM = True`) the cost of a lane pair is the **minimum edit distance over all pairs of realizations**, where an edit is an insertion, deletion or substitution and two activities match only if their construct type and activity name are equal.

Around this core metric the matcher adds a few rules:

- A lane with **no matching partner** in the other super variant is made optional, at a cost equal to its number of elements.
- Matching an already-optional lane against a non-optional one adds that partner's element count to the cost.
- A match decision is **propagated along interaction points**, so that interacting lanes are aligned consistently rather than independently.
- Both join orderings (1→2 and 2→1) are evaluated and the cheaper one is kept (`join_super_variants`), since the greedy matching is not symmetric.

An alternative global matching via integer programming (`find_best_matching`, Gurobi) exists for the `MINIMUM = False` case, but the default behavior is the minimum-over-realizations edit distance described above.

### Explicit Object Multiplicity

The main extension in this fork is making **object multiplicity explicit**. Every `SuperLane` carries an `ObjectMultiplicity` — an interval `[lower..upper]` describing how many coexisting object instances follow that lane's behavior. The multiplicity is *exact* (`[k, k]`) right after intra-variant summarization, and is `union`-ed (and, for folded structures, widened) as super variants are merged inter-variant.

This interval is surfaced directly in the visualization: it is rendered to the left of each lane's name, so a lane labeled `items_1: 1..3` indicates that between one and three `items` objects share that path. Rendered examples for the running example are stored under `visualizations/`.

### Usage Example

The runnable entry points live in `src/case_study.py`. A minimal run loads an OCEL log and walks the five stages above:

```python
from ocpa.objects.log.importer.ocel import factory as ocel_import_factory
from src.generation import (
    intra_variant_generation as IAVG,
    inter_variant_generation as IEVG,
)
from src.summarization import summarization_selection as SS
from src.visualization import super_variant_hierarchy as SVH

# 1. Load an Object-Centric Event Log (see the data/ directory for examples)
ocel = ocel_import_factory.apply(file_path="data/p2p.jsonocel")

# 2. + 3. Intra-variant summarization and selection
all_summarizations, per_variant_dict, per_encoding_dict = (
    IAVG.complete_intra_variant_summarization_from_process(ocel)
)
initial_super_variants = SS.intra_variant_summarization_selection(
    all_summarizations, per_variant_dict, per_encoding_dict
)

# 4. + 5. Build the super variant hierarchy by inter-variant merging
hierarchies, final_super_variants = IEVG.generate_super_variant_hierarchy(
    initial_super_variants,
    number_of_super_variants=3,
    frequency_distribution_type=IEVG.Distribution.UNIFORM,
)

# Explore / visualize the result
for final_super_variant in final_super_variants[0]:
    SVH.explore_hierarchy_top_down(final_super_variant)
```

Example logs (`p2p.jsonocel`, `running-example.jsonocel`, `order_process.jsonocel`, …) are provided in the `data/` directory.
