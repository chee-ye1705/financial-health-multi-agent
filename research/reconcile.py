"""Aggregate paired match flags, or inspect the published count table (stdlib only)."""
import argparse
import csv
import re
from collections import Counter
from pathlib import Path

SOURCES = {"V1": "numeric", "V2": "published_label", "nhãn từ chỉ số V1": "derived_label"}
FIELDS = ["year", "reference", "matched_before", "matched_after", "cells"]
SNAPSHOT = Path(__file__).with_name("agreement.csv")


def aggregate(rows):
    """Count only estimated observations with an available comparison target."""
    counts = Counter()
    seen = set()
    for row in rows:
        key = (row["ma_nh"], row["ma_ky"], row["ma_bien"])
        if key in seen:
            raise ValueError(f"Duplicate bank-period-variable key: {key}")
        seen.add(key)
        if row["v0_tt"] != "UOC_LUONG":
            continue
        before, after = row["khop_truoc"], row["khop_sau"]
        if not before and not after and not row["nguon_dich"]:
            continue
        if before not in {"True", "False"} or after not in {"True", "False"}:
            raise ValueError(f"Incomplete comparison: {key}")
        period = re.fullmatch(r"FY(\d{4})|(\d{4})Q[1-4]", row["ma_ky"])
        if period is None:
            raise ValueError(f"Invalid reporting period: {key}")
        year = int(period[1] or period[2])
        ref = SOURCES[row["nguon_dich"]]
        counts[year, ref, int(before == "True"), int(after == "True")] += 1
    return counts


def summarize(counts, start_year=2023):
    transitions = Counter()
    for (year, ref, before, after), cells in counts.items():
        if year >= start_year:
            transitions[before, after] += cells
    total = sum(transitions.values())
    if not total:
        raise ValueError("No comparable estimates in this period")
    kept = transitions[1, 1]
    gained, lost = transitions[0, 1], transitions[1, 0]
    return total, kept + lost, kept + gained, gained, lost


def load_snapshot(path=SNAPSHOT):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        counts = Counter()
        reader = csv.reader(stream)
        if next(reader) != FIELDS:
            raise ValueError("Unexpected aggregate columns")
        for year, ref, before, after, n in reader:
            if ref not in SOURCES.values() or {before, after} - {"0", "1"} or int(n) <= 0:
                raise ValueError("Invalid aggregate row")
            counts[int(year), ref, int(before), int(after)] += int(n)
        return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, help="Private evaluation CSV, read only")
    parser.add_argument("--csv", action="store_true", help="Emit only grouped counts to stdout")
    args = parser.parse_args()
    if args.input:
        with args.input.open(encoding="utf-8-sig", newline="") as stream:
            counts = aggregate(csv.DictReader(stream))
    else:
        counts = load_snapshot()
    if args.csv:
        import sys
        writer = csv.writer(sys.stdout, lineterminator="\n")
        writer.writerow(FIELDS)
        for key, n in sorted(counts.items()):
            writer.writerow([*key, n])
        return
    for label, start in (("All periods", 0), ("2023 onward", 2023)):
        total, old, new, gains, losses = summarize(counts, start)
        print(f"{label}: {old:,}/{total:,} ({old/total:.1%}) -> "
              f"{new:,}/{total:,} ({new/total:.1%}) | "
              f"gained {gains:,}, lost {losses:,}, net {gains-losses:+,}")


if __name__ == "__main__":
    main()
