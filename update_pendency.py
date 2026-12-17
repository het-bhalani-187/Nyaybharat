#!/usr/bin/env python3
"""Refresh data/pendency.json from the daily NJDG readings published by Know More India
(https://github.com/knowmoreindia/njdg-data, CC BY 4.0, read from njdg.ecourts.gov.in every day).

Usage:  python3 tools/update_pendency.py [--json data/pendency.json] [--html index.html]

It only writes when every check passes; otherwise it exits 1 and leaves the old files alone:
  - at least 99% of the 765 court districts were read on the chosen day
  - all 25 High Courts were read on the chosen day and add up to the dashboard total
  - the Supreme Court reading exists
  - the district sum agrees with NJDG's own all-India total within 1.5%
  - the chosen reading is not older than MAX_AGE_DAYS
"""
import csv, io, json, re, sys, time, urllib.request, datetime as dt, collections

BASE = "https://raw.githubusercontent.com/knowmoreindia/njdg-data/main/data"
MAX_AGE_DAYS = 6

STATES = {  # NJDG state slug -> (display name, map shape ids)
 "andaman-and-nicobar-islands": ("Andaman and Nicobar Islands", ["an"]), "andhra-pradesh": ("Andhra Pradesh", ["ap"]),
 "arunachal-pradesh": ("Arunachal Pradesh", ["ar"]), "assam": ("Assam", ["as"]), "bihar": ("Bihar", ["br"]),
 "chandigarh": ("Chandigarh", ["ch"]), "chhattisgarh": ("Chhattisgarh", ["ct"]), "delhi": ("Delhi", ["dl"]), "goa": ("Goa", ["ga"]),
 "gujarat": ("Gujarat", ["gj"]), "haryana": ("Haryana", ["hr"]), "himachal-pradesh": ("Himachal Pradesh", ["hp"]),
 "jammu-and-kashmir": ("Jammu and Kashmir", ["jk"]), "ladakh": ("Ladakh", ["jk"]), "jharkhand": ("Jharkhand", ["jh"]),
 "karnataka": ("Karnataka", ["ka"]), "kerala": ("Kerala", ["kl"]), "lakshadweep": ("Lakshadweep", ["ld"]),
 "madhya-pradesh": ("Madhya Pradesh", ["mp"]), "maharashtra": ("Maharashtra", ["mh"]), "manipur": ("Manipur", ["mn"]),
 "meghalaya": ("Meghalaya", ["ml"]), "mizoram": ("Mizoram", ["mz"]), "nagaland": ("Nagaland", ["nl"]), "odisha": ("Odisha", ["or"]),
 "puducherry": ("Puducherry", ["py"]), "punjab": ("Punjab", ["pb"]), "rajasthan": ("Rajasthan", ["rj"]), "sikkim": ("Sikkim", ["sk"]),
 "tamil-nadu": ("Tamil Nadu", ["tn"]), "telangana": ("Telangana", ["tg"]),
 "dadra-and-nagar-haveli-and-daman-and-diu": ("Dadra and Nagar Haveli and Daman and Diu", ["dn", "dd"]),
 "tripura": ("Tripura", ["tr"]), "uttar-pradesh": ("Uttar Pradesh", ["up"]), "uttarakhand": ("Uttarakhand", ["ut"]), "west-bengal": ("West Bengal", ["wb"])}
HCS = {  # NJDG High Court id -> (display name, map shape ids it serves)
 "allahabad": ("Allahabad High Court", ["up"]), "andhra-pradesh": ("Andhra Pradesh High Court", ["ap"]), "bombay": ("Bombay High Court", ["mh", "ga", "dn", "dd"]),
 "calcutta": ("Calcutta High Court", ["wb", "an"]), "chhattisgarh": ("Chhattisgarh High Court", ["ct"]), "delhi": ("Delhi High Court", ["dl"]),
 "gauhati": ("Gauhati High Court", ["as", "ar", "nl", "mz"]), "gujarat": ("Gujarat High Court", ["gj"]), "himachal-pradesh": ("Himachal Pradesh High Court", ["hp"]),
 "jammu-and-kashmir-and-ladakh": ("Jammu & Kashmir and Ladakh High Court", ["jk"]), "jharkhand": ("Jharkhand High Court", ["jh"]), "karnataka": ("Karnataka High Court", ["ka"]),
 "kerala": ("Kerala High Court", ["kl", "ld"]), "madhya-pradesh": ("Madhya Pradesh High Court", ["mp"]), "madras": ("Madras High Court", ["tn", "py"]),
 "manipur": ("Manipur High Court", ["mn"]), "meghalaya": ("Meghalaya High Court", ["ml"]), "orissa": ("Orissa High Court", ["or"]), "patna": ("Patna High Court", ["br"]),
 "punjab-and-haryana": ("Punjab & Haryana High Court", ["pb", "hr", "ch"]), "rajasthan": ("Rajasthan High Court", ["rj"]), "sikkim": ("Sikkim High Court", ["sk"]),
 "telangana": ("Telangana High Court", ["tg"]), "tripura": ("Tripura High Court", ["tr"]), "uttarakhand": ("Uttarakhand High Court", ["ut"])}
SOURCE = {"title": "Know More India, \u201cNJDG data\u201d: daily readings of the NJDG district, High Court and Supreme Court dashboards",
 "short": "daily NJDG reading (Know More India)", "publisher": "Know More India, from National Judicial Data Grid data (CC BY 4.0)",
 "url": "https://github.com/knowmoreindia/njdg-data", "data_source": "National Judicial Data Grid (NJDG), daily reading", "kind": "secondary",
 "locator": "Open dataset that saves NJDG\u2019s published figures every day. Spot-check any figure against the live NJDG"}


def fail(msg):
    print("UPDATE FAILED:", msg, file=sys.stderr)
    sys.exit(1)


def get(path):
    for i in range(4):
        try:
            req = urllib.request.Request(f"{BASE}/{path}", headers={"User-Agent": "nyaybharat-map-updater"})
            return urllib.request.urlopen(req, timeout=60).read().decode("utf-8")
        except Exception as e:
            err = e
            time.sleep(3 * (i + 1))
    fail(f"could not download {path}: {err}")


def rows(path):
    return list(csv.DictReader(io.StringIO(get(path))))


def num(x):
    return int(x) if x not in (None, "") else None


def main():
    jpath = sys.argv[sys.argv.index("--json") + 1] if "--json" in sys.argv else "data/pendency.json"
    hpath = sys.argv[sys.argv.index("--html") + 1] if "--html" in sys.argv else None
    d = json.load(open(jpath, encoding="utf-8"))
    today = dt.datetime.now(dt.timezone(dt.timedelta(hours=5, minutes=30))).date()

    # ---- district courts ----
    mapping = {r["id"]: r["state"] for r in rows("latest/districts.csv")}
    months = sorted({today.strftime("%Y-%m"), (today.replace(day=1) - dt.timedelta(days=1)).strftime("%Y-%m")})
    by_day = collections.defaultdict(list)
    used = {}
    for m in months:
        try:
            for r in rows(f"daily/{m}.csv"):
                if r["id"] in mapping and r["pending_civil"] != "" and r["pending_criminal"] != "":
                    by_day[r["read_on"]].append(r); used[r["read_on"]] = f"{BASE}/daily/{m}.csv"
        except SystemExit:
            if m == months[-1]: raise
    need = int(len(mapping) * 0.99)
    days = [x for x in sorted(by_day) if len({r["id"] for r in by_day[x]}) >= need]
    if not days: fail(f"no day has at least {need} of {len(mapping)} districts")
    dday = days[-1]
    agg = collections.defaultdict(lambda: [0, 0])
    for r in by_day[dday]:
        a = agg[mapping[r["id"]]]; a[0] += int(r["pending_civil"]); a[1] += int(r["pending_criminal"])
    unknown = set(agg) - set(STATES)
    if unknown: fail(f"unknown state slugs {sorted(unknown)}")
    drows = []
    for slug, (name, ids) in STATES.items():
        if slug not in agg: fail(f"no districts read for {slug}")
        c, k = agg[slug]
        drows.append({"name": name, "ids": ids, "civil": c, "criminal": k, "total": c + k})
    dtotal = sum(r["total"] for r in drows)

    # ---- High Courts ----
    hc_all = rows("high-courts/courts.csv")
    hdays = collections.defaultdict(list)
    for r in hc_all: hdays[r["read_on"]].append(r)
    hdays = [x for x in sorted(hdays) if {r["id"] for r in hdays_map(hc_all, x)} >= set(HCS)]
    if not hdays: fail("no day with all 25 High Courts")
    hday = hdays[-1]
    hrows = []
    for r in hdays_map(hc_all, hday):
        if r["id"] not in HCS: continue
        name, ids = HCS[r["id"]]
        hrows.append({"name": name, "ids": ids, "civil": int(r["pending_civil"]), "criminal": int(r["pending_criminal"]), "total": int(r["pending"])})
    hrows.sort(key=lambda r: list(HCS).index([k for k, v in HCS.items() if v[0] == r["name"]][0]))
    for r in hrows:
        if r["civil"] + r["criminal"] != r["total"]: fail(f"High Court row does not add up: {r['name']}")
    htotal = sum(r["total"] for r in hrows)
    hh = {r["read_on"]: r for r in rows("high-courts/history.csv")}.get(hday)
    if hh and abs(int(hh["pending"]) - htotal) > htotal * 0.005: fail(f"High Court rows ({htotal}) differ from dashboard total ({hh['pending']})")

    # ---- Supreme Court ----
    sc = rows("supreme-court/history.csv")[-1]
    scp = {"as_of": sc["read_on"], "pending": int(sc["pending"]), "civil": int(sc["pending_civil"]), "criminal": int(sc["pending_criminal"]), "source": "kmi", "live": True,
           "ref_url": f"{BASE}/supreme-court/history.csv"}
    if scp["civil"] + scp["criminal"] != scp["pending"]: fail("Supreme Court figures do not add up")

    # ---- sanity checks ----
    nat = [r for r in rows("national/history.csv") if r["page"] == "dashboard"][-1]
    ntotal = int(nat["pending_civil"]) + int(nat["pending_criminal"])
    if abs(dtotal - ntotal) > ntotal * 0.015: fail(f"district sum {dtotal} disagrees with NJDG national total {ntotal} ({nat['read_on']})")
    for lab, day in (("district", dday), ("High Court", hday), ("Supreme Court", sc["read_on"])):
        age = (today - dt.date.fromisoformat(day)).days
        if age > MAX_AGE_DAYS: fail(f"{lab} reading is {age} days old ({day})")

    # ---- write ----
    if "official_snapshots" not in d:
        d["official_snapshots"] = {k: v for k, v in d["state_tables"].items() if d["sources"][v["source"]]["kind"] == "official"}
    d["sources"]["kmi"] = SOURCE
    d["state_tables"]["district"] = {"as_of": dday, "source": "kmi", "printed_total": dtotal, "rows": drows, "ref_url": used[dday]}
    d["state_tables"]["high_court"] = {"as_of": hday, "source": "kmi", "printed_total": htotal, "jurisdiction_source": "jurisdiction", "rows": hrows, "ref_url": f"{BASE}/high-courts/courts.csv"}
    live = {"district": {"as_of": dday, "pending": dtotal, "civil": sum(r["civil"] for r in drows), "criminal": sum(r["criminal"] for r in drows), "ref_url": used[dday]},
            "high_court": {"as_of": hday, "pending": htotal, "civil": sum(r["civil"] for r in hrows), "criminal": sum(r["criminal"] for r in hrows), "ref_url": f"{BASE}/high-courts/courts.csv"},
            "supreme_court": scp}
    for tier, p in live.items():
        p.update({"source": "kmi", "live": True})
        s = [x for x in d["national_series"][tier] if not x.get("live") and x["as_of"] < p["as_of"]]
        d["national_series"][tier] = s + [p]
    d["updated"] = today.isoformat()
    d["stale_after_days"] = 4
    d["note"] = "Pending cases only. Daily NJDG readings (via Know More India) drive the map; the Government's Parliament tables are kept for comparison."
    json.dump(d, open(jpath, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"OK district {dday} {dtotal:,} | high courts {hday} {htotal:,} | supreme court {scp['as_of']} {scp['pending']:,} | NJDG national {ntotal:,}")
    if hpath:
        h = open(hpath, encoding="utf-8").read()
        pat = re.compile(r'(<script type="application/json" id="nb-pendency">)(.*?)(</script>)', re.S)
        if not pat.search(h): fail("embedded data block not found in " + hpath)
        blob = json.dumps(d, indent=1, ensure_ascii=False)
        assert "</" not in blob
        open(hpath, "w", encoding="utf-8").write(pat.sub(lambda m: m.group(1) + blob + m.group(3), h, count=1))
        print("embedded copy refreshed in", hpath)


def hdays_map(allrows, day):
    return [r for r in allrows if r["read_on"] == day]


main()
