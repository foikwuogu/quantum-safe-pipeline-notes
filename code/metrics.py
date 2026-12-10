"""Monthly readership snapshot: Zenodo views and downloads for every archived issue.

Run daily by .github/workflows/publish.yml, but it records only once per calendar month (the
first run of the month), appending one row per issue to metrics/zenodo-monthly.csv. Numbers
are cumulative as Zenodo reports them, so month-over-month growth is the difference between
rows. Zenodo's public API needs no token.

  python code/metrics.py            record this month's snapshot if not already recorded
  python code/metrics.py --force    record a snapshot now even if this month has one
"""
import csv
import sys
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from blogkit import ROOT, TODAY, all_posts, is_published  # noqa: E402

OUT = ROOT / "metrics" / "zenodo-monthly.csv"
FIELDS = ["date", "month", "issue", "title", "doi", "views", "unique_views", "downloads", "unique_downloads"]


def stats_for(doi):
    rec_id = doi.rsplit(".", 1)[-1]
    r = requests.get(f"https://zenodo.org/api/records/{rec_id}", timeout=60)
    r.raise_for_status()
    s = r.json().get("stats", {})
    return {k: s.get(k) for k in ("views", "unique_views", "downloads", "unique_downloads")}


def main():
    month = TODAY[:7]
    rows = list(csv.DictReader(OUT.open())) if OUT.exists() else []
    if any(r["month"] == month for r in rows) and "--force" not in sys.argv:
        print(f"metrics: {month} already recorded")
        return
    new = []
    for _, m, _ in all_posts():
        if not is_published(m) or not m.get("doi"):
            continue
        try:
            s = stats_for(m["doi"])
        except Exception as e:  # never block the publishing run
            print(f"::warning::metrics: Zenodo stats failed for issue {m['issue']:02d} ({e}); will retry tomorrow")
            return
        new.append({"date": TODAY, "month": month, "issue": m["issue"], "title": m["title"], "doi": m["doi"], **s})
    if not new:
        print("metrics: no archived issues yet")
        return
    OUT.parent.mkdir(exist_ok=True)
    write_header = not OUT.exists()
    with OUT.open("a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if write_header:
            w.writeheader()
        w.writerows(new)
    total_v = sum(int(r["views"] or 0) for r in new)
    total_d = sum(int(r["downloads"] or 0) for r in new)
    print(f"metrics: recorded {month} for {len(new)} issues ({total_v} views, {total_d} downloads in total)")


if __name__ == "__main__":
    main()
