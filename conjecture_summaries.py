#!/usr/bin/env python3
"""Download the title, summary and significance of every Claude Conjecture to a CSV.

Usage:  python3 conjecture_summaries.py [output.csv]
Needs only the Python standard library. Waits 1 second between requests.
"""
import csv
import json
import sys
import time
import urllib.request

BASE = "https://api.anthropic.com/v1/conjectures"
DELAY_SECONDS = 1.0


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "conjecture-summaries/1.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read().decode("utf-8")


def list_numbers(index_text):
    """The index is a header line, then one 'number<TAB>title' line per conjecture."""
    numbers = []
    for line in index_text.splitlines():
        first = line.split("\t", 1)[0].strip()
        if "\t" in line and first.isdigit():
            numbers.append(int(first))
    return numbers


def section(entry, name):
    return "\n\n".join(b.get("markdown", "") for b in entry.get("blocks", []) if b.get("section") == name)


def to_row(entry):
    return {
        "number": entry.get("number"),
        "title": entry.get("title"),
        "url": entry.get("url"),
        "status": entry.get("status"),
        "published": entry.get("published"),
        "summary": section(entry, "Summary"),
        "significance": section(entry, "Significance if true"),
    }


def main():
    out_path = sys.argv[1] if len(sys.argv) > 1 else "conjecture_summaries.csv"
    numbers = list_numbers(fetch(BASE))
    print(f"{len(numbers)} conjectures listed; writing {out_path}")
    fields = ["number", "title", "url", "status", "published", "summary", "significance"]
    failed = []
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for i, n in enumerate(numbers, 1):
            try:
                writer.writerow(to_row(json.loads(fetch(f"{BASE}/{n}"))))
            except Exception as exc:  # keep going; report at the end
                failed.append(n)
                print(f"  conjecture {n} failed: {exc}", file=sys.stderr)
            if i % 25 == 0:
                print(f"  {i}/{len(numbers)}")
            time.sleep(DELAY_SECONDS)
    print(f"Done: {len(numbers) - len(failed)} written" + (f", failed: {failed}" if failed else ""))


if __name__ == "__main__":
    main()
