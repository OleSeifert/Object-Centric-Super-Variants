"""Contains flags to configure whether optimized versions of functions should be used or not.

To get the original behavior, set all flags to `False`.

To use a memoized version of the longest common subsequence (LCS) computation, set
`USE_MEMOIZED_LCS = True`.

To use a memoized version of the Levenshtein distance, set
`USE_MEMOIZED_LEVENSHTEIN = True`.

To use the indexed (near-linear) version of `__determine_subsets`, which replaces the
original quadratic full-scan of the universe per (key, variant) pair with a single
key-to-element lookup table, set `USE_FAST_DETERMINE_SUBSETS = True`.

To avoid the original O(n^2) linear scan of `all_unique_summarizations_set` performed on
every duplicate summarization, set `USE_FAST_UNIQUE_SUMMARIZATION_SET = True`. The set is
then reconstructed once from the (already maintained) unique-summarizations dictionary
after the main loop, in identical order.
"""

USE_MEMOIZED_LCS = False
USE_MEMOIZED_LEVENSHTEIN = False
# disregarded
USE_FAST_DETERMINE_SUBSETS = False
USE_FAST_UNIQUE_SUMMARIZATION_SET = False
