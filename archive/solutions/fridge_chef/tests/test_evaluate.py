import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))

from evaluate import match  # noqa: E402


def test_matching_counts_each_true_item_once():
    assert match(["cherry tomatoes", "tomato", "eggs"], ["tomato", "egg", "milk"]) == 2
