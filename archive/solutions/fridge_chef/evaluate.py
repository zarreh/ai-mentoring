"""Precision, recall, cost and seconds per photo on your own shelves.

Put photos in eval_photos/ with eval_photos/truth.csv:   photo,items
                                                         shelf1.jpg,egg;milk;carrot
Run:  uv run python evaluate.py            (add --side 512 to compare image sizes)
"""

import argparse
import csv
import re
import time
from pathlib import Path

from fridge_chef.photo import prepare_photo
from fridge_chef.schema import FridgeContents
from fridge_chef.vision import get_model, messages_for

USD_PER_MTOK_IN, USD_PER_MTOK_OUT = 0.75, 4.50  # placeholders: check the price page


def words(name: str) -> set[str]:
    return {
        re.sub(r"(oes|s)$", lambda m: "o" if m.group() == "oes" else "", w)
        for w in re.findall(r"[a-z]+", name.lower())
    }


def match(found: list[str], truth: list[str]) -> int:
    """Each true item can be matched once. 'cherry tomatoes' matches 'tomato'."""
    left = [words(t) for t in truth]
    hits = 0
    for name in found:
        got = words(name)
        for i, want in enumerate(left):
            if got <= want or want <= got:
                hits += 1
                del left[i]
                break
    return hits


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", nargs="?", default="eval_photos")
    parser.add_argument("--side", type=int, default=1024)
    args = parser.parse_args()
    folder = Path(args.folder)

    reader = get_model().with_structured_output(FridgeContents, include_raw=True)
    hits = named = real = 0
    cost = seconds = 0.0
    rows = list(csv.DictReader((folder / "truth.csv").open()))
    for row in rows:
        photo = prepare_photo((folder / row["photo"]).read_bytes(), max_mb=20, max_side=args.side)
        start = time.perf_counter()
        out = reader.invoke(messages_for(photo))
        seconds += time.perf_counter() - start
        usage = out["raw"].usage_metadata
        cost += (usage["input_tokens"] * USD_PER_MTOK_IN + usage["output_tokens"] * USD_PER_MTOK_OUT) / 1e6
        found = [item.name for item in out["parsed"].items]
        truth = [t.strip() for t in row["items"].split(";") if t.strip()]
        h = match(found, truth)
        hits, named, real = hits + h, named + len(found), real + len(truth)
        print(
            f"{row['photo']:<20} found {len(found):>2}  right {h:>2} of {len(truth):>2}  | {', '.join(found)}"
        )
    n = len(rows)
    print(
        f"\nside {args.side}px  precision {hits / max(named, 1):.2f}  recall {hits / max(real, 1):.2f}  "
        f"{seconds / n:.1f}s and ${cost / n:.4f} per photo"
    )


if __name__ == "__main__":
    main()
