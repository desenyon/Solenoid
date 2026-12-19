"""Reprice NEAR's published PutnamBench traces. No API requests to models."""
import csv
import hashlib
import io
import sys
from collections import defaultdict
from decimal import Decimal as D
from pathlib import Path
from statistics import median
from urllib.request import urlopen

REV = "bedec8e43507a398d873f42a2d33b1f543cee50a"
URL = f"https://raw.githubusercontent.com/nearai/putnambench-deepseek/{REV}/costs.tsv"
DIGEST = "961c36d3aca9e6f93f51fdf1194864d334889e64e98545c5d205c106d6c33950"
# USD per million cache hits, misses and output tokens. Flash is a proxy.
OFF_PEAK = {
    "deepseek-v4-flash": (D(".003"), D(".15"), D(".60")),
    "deepseek-v4-pro": (D(".022"), D(".66"), D("1.98")),
}


def price(row, lost=D(0)):
    hit, miss, output = OFF_PEAK[row["model"]]
    cached = int(row["cached_tokens"])
    fresh = int(row["input_tokens"])
    generated = int(row["output_tokens"])
    return (cached * (hit + lost * (miss - hit)) + fresh * miss + generated * output) / 10**6


def summarize(rows, label, cost):
    totals = defaultdict(D)
    for row in rows:
        totals[row["problem"]] += cost(row)
    amounts = sorted(totals.values(), reverse=True)
    total = sum(amounts)
    print(f"{label:19} {total:9.2f} {total/len(amounts):8.4f} {median(amounts):8.4f}"
          f" {amounts[0]:8.2f} {sum(amounts[:10])/total:8.2%} {sum(amounts[:34])/total:8.2%}")
    return totals


def main(raw):
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError("Unexpected costs.tsv digest. Check the pinned revision.")
    rows = list(csv.DictReader(io.StringIO(raw.decode()), delimiter="\t"))
    solved = {r["problem"] for r in rows if r["solved"] == "1"}
    print(f"{len(rows)} attempts, {len(solved)} distinct IDs marked solved, "
          f"{sum(p.endswith('_fix') for p in solved)} corrected")
    cached = sum(int(r["cached_tokens"]) for r in rows)
    fresh = sum(int(r["input_tokens"]) for r in rows)
    print(f"Token-weighted cache hit share {cached/(cached+fresh):.4%}")
    print("Scenario                total     mean   median      max   top 10   top 34")
    summarize(rows, "Recorded", lambda r: D(r["cost_usd"]))
    totals = summarize(rows, "Off-peak", price)
    summarize(rows, "Peak", lambda r: 2 * price(r))
    for loss in (".01", ".05", "1"):
        summarize(rows, f"Lost {D(loss):.0%} of hits", lambda r: price(r, D(loss)))
    for model in OFF_PEAK:
        subset = [r for r in rows if r["model"] == model]
        print(f"{model} {len(subset)} runs, ${sum(map(price, subset)):.2f} off-peak")
    print("Off-peak all-attempt totals by ID. Descriptive only.")
    print("Threshold    IDs at or below    sum of clipped costs")
    for limit in map(D, (".10", ".25", ".50", "1", "3", "5", "10")):
        count = sum(v <= limit for v in totals.values())
        clipped = sum(min(limit, v) for v in totals.values())
        print(f"{limit:9.2f} {count:18} {clipped:23.2f}")


if __name__ == "__main__":
    if len(sys.argv) == 2:
        main(Path(sys.argv[1]).read_bytes())
    else:
        with urlopen(URL, timeout=30) as response:
            main(response.read())
