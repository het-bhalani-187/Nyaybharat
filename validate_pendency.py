#!/usr/bin/env python3
"""Validate data/pendency.json before it is published.

Checks: schema, every figure has a source, civil + criminal = total per row,
rows add up to the printed national total, every map shape is covered, source
URLs are https, and the data is not stale.

Usage:  python3 tools/validate_pendency.py [path] [--max-age-days N]
Exit code 1 on any error, 2 if only the freshness check fails.
"""
import json, sys, datetime as dt

MAP_IDS = set("an ap ar as br ch ct dn dd dl ga gj hr hp jk jh ka kl ld mp mh mn ml mz nl or py pb rj sk tn tg tr up ut wb".split())
errs, warns = [], []


def err(m): errs.append(m)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    path = args[0] if args else "data/pendency.json"
    d = json.load(open(path, encoding="utf-8"))
    max_age = d.get("stale_after_days", 60)
    if "--max-age-days" in sys.argv:
        max_age = int(sys.argv[sys.argv.index("--max-age-days") + 1])
    src = d.get("sources", {})
    for k, s in src.items():
        for f in ("title", "short", "publisher", "url", "kind", "data_source"):
            if not s.get(f): err(f"source {k}: missing {f}")
        if not str(s.get("url", "")).startswith("https://"): err(f"source {k}: url must be https")
        if s.get("kind") not in ("official", "secondary", "reference"): err(f"source {k}: bad kind")

    tables = list(d["state_tables"].items()) + [("snapshot-" + k, v) for k, v in d.get("official_snapshots", {}).items()]
    for name, t in tables:
        if t["source"] not in src: err(f"{name}: unknown source {t['source']}")
        dt.date.fromisoformat(t["as_of"])
        covered, total = set(), 0
        for r in t["rows"]:
            total += r["total"]
            if r["criminal"] is not None and r["civil"] + r["criminal"] != r["total"]:
                err(f"{name}/{r['name']}: civil+criminal != total")
            for i in r["ids"]:
                if i not in MAP_IDS: err(f"{name}/{r['name']}: unknown map id {i}")
                covered.add(i)
        if total != t["printed_total"]: err(f"{name}: rows sum {total} != printed total {t['printed_total']}")
        if covered != MAP_IDS: err(f"{name}: map shapes not covered: {sorted(MAP_IDS - covered)}")
        # High Court mapping: each shape served by exactly one court
        if name in ("high_court", "snapshot-high_court"):
            seen = {}
            for r in t["rows"]:
                for i in r["ids"]:
                    if i in seen: err(f"high_court: {i} assigned to both {seen[i]} and {r['name']}")
                    seen[i] = r["name"]

    for tier, pts in d["national_series"].items():
        last = None
        for p in pts:
            if p["source"] not in src: err(f"series {tier} {p['as_of']}: unknown source")
            a = dt.date.fromisoformat(p["as_of"])
            if last and a <= last: err(f"series {tier}: dates must increase ({p['as_of']})")
            last = a
            if "civil" in p and "criminal" in p and p["civil"] + p["criminal"] != p["pending"]:
                err(f"series {tier} {p['as_of']}: civil+criminal != pending")

    today = dt.date.today()
    newest_state = min(dt.date.fromisoformat(t["as_of"]) for t in d["state_tables"].values())
    age = (today - newest_state).days
    stale = age > max_age
    print(f"oldest state-wise table as on {newest_state} ({age} days old; limit {max_age})")
    for e in errs: print("ERROR:", e)
    if errs: sys.exit(1)
    print("OK: schema, arithmetic, sources and map coverage all pass")
    if stale:
        print(f"STALE: state-wise tables are {age} days old. Look for a newer Parliament reply or NJDG export.")
        sys.exit(2)


main()
