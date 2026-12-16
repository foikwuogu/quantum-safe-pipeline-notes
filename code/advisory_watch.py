"""Advisory Watch: the top five new CISA ICS advisories for pipeline operators, ranked with icsprio.

Run by .github/workflows/publish.yml on release day, right after a locked post is unlocked and
before the site and PDF are built. For each published issue that has no section yet (normally just
today's; also issues 01-04, and any issue whose release-day run could not reach a data source), it:

  1. lists the CISA ICS advisories (CSAF 2.0, github.com/cisagov/CSAF) first released between
     the previous issue's release date and this issue's release date;
  2. keeps those whose "Critical infrastructure sectors" note includes Energy (the sector that
     covers oil and natural gas pipelines); medical advisories (ICSMA) are excluded;
  3. joins and scores every CVE in them with icsprio (KEV, EPSS, CISA Vulnrichment SSVC,
     ATT&CK for ICS), using icsprio's published default weights;
  4. ranks the advisories by their highest-scoring CVE, then by known exploitation, highest
     CVSS, and release date, and writes the top five into the post as an "Advisory Watch"
     section, plus the full ranked list to code/advisory_watch/issue-NN.csv.

Usage:
  python code/advisory_watch.py                      add the section to published issues that lack it
  python code/advisory_watch.py --issue 5 --force    (re)build one issue's section
  python code/advisory_watch.py --preview 2026-12-03 2027-01-03
                                                     print a section for any window; writes nothing

A network failure never blocks a release: the script prints a warning and exits 0, and the
post is released without the section. The next daily run tries again.
"""
import argparse
import csv
import datetime as dt
import json
import os
import re
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from blogkit import ROOT, TODAY, all_posts  # noqa: E402

FIRST_ISSUE = 1
# Issues 01-04 were released before Advisory Watch existed and got the section afterwards.
# 01 and 02 share a publication date, so their windows follow their monthly slots instead.
BACKFILL_WINDOWS = {1: ("2026-08-03", "2026-09-03"), 2: ("2026-09-03", "2026-10-03")}
TOP_N = 5
SECTOR = "Energy"
HEADING = "## Advisory Watch"
OUT_DIR = ROOT / "code" / "advisory_watch"
ICSPRIO_DOI = "10.5281/zenodo.22732040"
ICSPRIO_URL = "https://github.com/foikwuogu/icsprio"
CSAF_RAW = "https://raw.githubusercontent.com/cisagov/CSAF/develop/"
ID_RE = re.compile(r"icsa-(\d{2})-(\d{3})-\d+", re.I)   # ICSA-YY-DDD-NN, DDD = day of year


def long_date(d):
    return f"{d.strftime('%B')} {d.day}, {d.year}"


def window_for(issue, posts, schedule):
    """[previous issue's release date, this issue's release date)."""
    if issue in BACKFILL_WINDOWS:
        return tuple(dt.date.fromisoformat(d) for d in BACKFILL_WINDOWS[issue])
    dates = {m["issue"]: str(m["published"]) for _, m, _ in posts}
    dates.update({e["issue"]: e["release_date"] for e in schedule})
    end = dt.date.fromisoformat(dates[issue])
    prev = dates.get(issue - 1)
    start = dt.date.fromisoformat(prev) if prev else end - dt.timedelta(days=30)
    return start, end


def path_date(path):
    m = ID_RE.search(path)
    if not m:
        return None
    yy, doy = int(m.group(1)), int(m.group(2))
    try:
        return dt.date(2000 + yy, 1, 1) + dt.timedelta(days=doy - 1)
    except ValueError:
        return None


def sectors_of(doc):
    for n in doc.get("document", {}).get("notes", []):
        if (n.get("title") or "").strip().lower() == "critical infrastructure sectors":
            return [s.strip() for s in n.get("text", "").split(",") if s.strip()]
    return []


def csaf_max_cvss(doc):
    best = None
    for v in doc.get("vulnerabilities", []):
        for s in v.get("scores", []):
            for k in ("cvss_v4", "cvss_v3"):
                b = (s.get(k) or {}).get("baseScore")
                if b is not None and (best is None or b > best):
                    best = b
    return best


def rank(start, end):
    """Return (ranked advisory dicts, number of Energy advisories, icsprio version, accessed date)."""
    import icsprio
    from icsprio import attack_mapping, config, http, join, scoring
    from icsprio.sources import attack_ics, cisa_ics, epss, kev, vulnrichment

    work = tempfile.mkdtemp(prefix="advisory-watch-")
    os.chdir(work)  # icsprio writes raw payloads and its provenance log relative to the cwd
    raw_dir = os.path.join(work, "raw")
    session = http.get_session()

    # CISA's own release date is encoded in the advisory ID (ICSA-YY-DDD-NN). The CSAF
    # initial_release_date can be the vendor's original date for republished advisories, so the
    # window is applied to the ID date.
    paths = cisa_ics.list_advisory_paths(session, since_year=start.year)
    paths = [p for p in paths if (d := path_date(p)) and start <= d < end]

    def get(p):
        r = session.get(CSAF_RAW + p, timeout=config.REQUEST_TIMEOUT_SECONDS)
        return (p, r.json()) if r.status_code == 200 else (p, None)

    with ThreadPoolExecutor(max_workers=8) as pool:
        docs = [(p, d) for p, d in pool.map(get, paths) if d]

    kept, extra = [], {}
    for path, doc in docs:
        adv = cisa_ics.parse_csaf_advisory(doc)
        if adv["advisory_type"] != "ICSA":
            continue
        released = path_date(path)
        secs = sectors_of(doc)
        if SECTOR not in secs:
            continue
        kept.append(adv)
        extra[adv["advisory_id"]] = {"sectors": secs, "csaf_cvss": csaf_max_cvss(doc), "released": released}

    print(f"advisory watch: {len(paths)} CSAF files in window, {len(docs)} fetched, "
          f"{len(kept)} list the {SECTOR} sector", file=sys.stderr)
    if not kept:
        return [], 0, icsprio.__version__, TODAY

    rows = cisa_ics.advisories_to_rows(kept)
    cves = sorted({r["cve"] for r in rows if r.get("cve")})
    df = join.build_joined_table(
        advisory_rows=rows,
        kev_by_cve=kev.fetch_kev(session=session, raw_dir=raw_dir),
        epss_by_cve=epss.fetch_epss(cves, session=session, raw_dir=raw_dir) if cves else {},
        vulnrichment_by_cve=vulnrichment.fetch_vulnrichment(cves, session=session, raw_dir=raw_dir) if cves else {},
        attack_techniques=attack_ics.fetch_attack_ics(session=session, raw_dir=raw_dir),
        crosswalk=attack_mapping.load_crosswalk(config.CWE_ATTACK_CROSSWALK),
    )
    df = scoring.score_dataframe(df)

    ranked = []
    for aid, g in df.groupby("advisory_id"):
        top = g.sort_values("priority_score", ascending=False).iloc[0]
        cvss_vals = [c for c in g["cvss_base_score"].tolist() if c is not None and c == c]
        cvss = max(cvss_vals) if cvss_vals else extra[aid]["csaf_cvss"]
        ranked.append({
            "advisory_id": aid,
            "title": top["title"],
            "vendors": ", ".join(top["vendors"]) if isinstance(top["vendors"], list) else str(top["vendors"]),
            "released": extra[aid]["released"].isoformat(),
            "url": top["advisory_url"],
            "cves": int(g["cve"].notna().sum()),
            "kev": bool(g["in_kev"].fillna(False).astype(bool).any()),
            "kev_cves": ";".join(sorted(g.loc[g["in_kev"].fillna(False).astype(bool), "cve"].dropna())),
            "max_cvss": cvss,
            "top_cve": top["cve"] or "",
            "score": float(top["priority_score"]),
            "band": top["priority_band"],
            "sectors": "; ".join(extra[aid]["sectors"]),
        })
    ranked.sort(key=lambda a: (-a["score"], not a["kev"], -(a["max_cvss"] or 0), a["released"]))
    for i, a in enumerate(ranked, 1):
        a["rank"] = i
    return ranked, len(kept), icsprio.__version__, TODAY


def section(issue, start, end, ranked, n_energy, version, accessed):
    last_day = end - dt.timedelta(days=1)
    csv_link = f"https://github.com/foikwuogu/quantum-safe-pipeline-notes/blob/main/code/advisory_watch/issue-{issue:02d}.csv"
    lines = [HEADING, ""]
    if not ranked:
        lines += [f"CISA released no new ICS advisories listing the {SECTOR} sector between "
                  f"{long_date(start)} and {long_date(last_day)}.", ""]
        return "\n".join(lines)
    shown = ranked[:TOP_N]
    lines += [
        f"CISA released {n_energy} new ICS {'advisory' if n_energy == 1 else 'advisories'} listing the {SECTOR} sector "
        f"between {long_date(start)} and {long_date(last_day)}. "
        f"{'These are the top five' if len(shown) == 5 else 'Here they are'}, ranked with "
        f"[icsprio]({ICSPRIO_URL}), an open tool that scores each CVE from 0 to 100 using CISA's Known "
        "Exploited Vulnerabilities catalog, FIRST's EPSS exploitation likelihood, and CISA's SSVC "
        "decision points. Each advisory is ranked by its highest-scoring CVE.",
        "",
        "| # | Advisory | Vendor | CVEs | Known exploited | Highest CVSS | icsprio score |",
        "|---|---|---|---|---|---|---|",
    ]
    for a in shown:
        cvss = f"{a['max_cvss']:.1f}" if a["max_cvss"] is not None else "n/a"
        title = a["title"].replace("|", "/")
        lines.append(f"| {a['rank']} | [{a['advisory_id']}]({a['url']}): {title} | {a['vendors'].replace('|', '/')} | "
                     f"{a['cves']} | {'**Yes**' if a['kev'] else 'No'} | {cvss} | {a['score']:.0f} ({a['band']}) |")
    lines += [
        "",
        "Check whether any of these products are in your Critical Cyber Systems, and read each advisory's "
        "mitigations before patching: OT updates need testing and an outage window. A high score means "
        "act first, not act without planning.",
        "",
        f"*Method: CISA ICS advisories (CSAF 2.0) first released in the window whose critical-infrastructure "
        f"sectors include {SECTOR}; scored with icsprio {version} default weights "
        f"([doi:{ICSPRIO_DOI}](https://doi.org/{ICSPRIO_DOI})); data accessed {accessed}."
        + (f" The full ranked list is in [issue-{issue:02d}.csv]({csv_link}).*" if issue else "*"),
        "",
    ]
    return "\n".join(lines)


SOURCES_ADD = [
    f"- Ikwuogu, F. O., *icsprio: ICS vulnerability prioritization* (software). [https://doi.org/{ICSPRIO_DOI}](https://doi.org/{ICSPRIO_DOI})",
    "- CISA, [ICS Advisories](https://www.cisa.gov/news-events/ics-advisories) (CSAF 2.0, [github.com/cisagov/CSAF](https://github.com/cisagov/CSAF)), and [Known Exploited Vulnerabilities catalog](https://www.cisa.gov/known-exploited-vulnerabilities-catalog).",
]


def insert(path, sec):
    text = path.read_text()
    if HEADING in text:
        text = re.sub(rf"{re.escape(HEADING)}\n.*?(?=\n---\n)", sec.rstrip("\n") + "\n", text, count=1, flags=re.S)
    else:
        i = text.rfind("\n---\n")          # the rule above the footer and Sources
        if i < 0:
            raise SystemExit(f"{path.name}: no footer rule found")
        text = text[:i] + "\n\n" + sec.rstrip("\n") + "\n" + text[i:]
    if "zenodo.22732040" not in text.split("**Sources**")[-1]:
        text = text.rstrip("\n") + "\n" + "\n".join(SOURCES_ADD) + "\n"
    path.write_text(text)


def write_csv(issue, ranked):
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    fields = ["rank", "advisory_id", "title", "vendors", "released", "cves", "kev", "kev_cves",
              "max_cvss", "top_cve", "score", "band", "sectors", "url"]
    with open(OUT_DIR / f"issue-{issue:02d}.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for a in ranked:
            w.writerow({k: a[k] for k in fields})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--issue", type=int)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--preview", nargs=2, metavar=("START", "END"))
    args = ap.parse_args()

    if args.preview:
        s, e = (dt.date.fromisoformat(x) for x in args.preview)
        ranked, n, ver, acc = rank(s, e)
        print(section(0, s, e, ranked, n, ver, acc))
        return

    posts = all_posts()
    sched_path = ROOT / "scheduled" / "schedule.json"
    schedule = json.loads(sched_path.read_text()) if sched_path.exists() else []
    targets = []
    for p, m, body in posts:
        if m["issue"] < FIRST_ISSUE or m.get("status") != "published":
            continue
        if args.issue is not None:
            if m["issue"] == args.issue:
                targets.append((p, m, body))
        elif str(m["published"]) <= TODAY and HEADING not in body:  # today's issue, or one still missing it
            targets.append((p, m, body))
    if not targets:
        print("advisory watch: every published issue has a section")
        return
    for p, m, body in targets:
        if HEADING in body and not args.force:
            print(f"issue {m['issue']:02d}: already has an Advisory Watch section (use --force to rebuild)")
            continue
        start, end = window_for(m["issue"], posts, schedule)
        cwd = os.getcwd()
        try:
            ranked, n, ver, acc = rank(start, end)
        except Exception as e:  # never block a release on a data source outage
            print(f"::warning::issue {m['issue']:02d}: Advisory Watch skipped ({type(e).__name__}: {e})")
            continue
        finally:
            os.chdir(cwd)
        sec = section(m["issue"], start, end, ranked, n, ver, acc)
        if str(m["published"]) != TODAY:
            note = (f"*Added {long_date(dt.date.fromisoformat(TODAY))}, after this issue was released. The issue's PDF and "
                    "Zenodo archive hold the original text without this section. Scores use data from the access date "
                    "given below, not from the release date.*")
            sec = sec.replace(HEADING + "\n", f"{HEADING}\n\n{note}\n", 1)
        insert(p, sec)
        write_csv(m["issue"], ranked)
        print(f"issue {m['issue']:02d}: Advisory Watch added ({n} Energy-sector advisories, top {min(n, TOP_N)} shown)")


if __name__ == "__main__":
    main()
