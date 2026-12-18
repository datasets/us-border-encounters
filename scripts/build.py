"""Build data/*.csv from the CBP files in archive/.

- Monthly encounters (FY2019 on): each fiscal year comes from the newest CBP file that covers it, because CBP
  revises figures until a fiscal year closes ("Final statistics are available at the conclusion of each
  fiscal year").
- Border Patrol by fiscal year since 1960: FY1960-FY2018 from CBP's sector table (PDF, text extracted to
  archive/bp-southwest-border-sector-apps-fy1960-fy2018.txt with `pdftotext -layout`), FY2019 on from the
  monthly data. Only complete fiscal years.

Python 3.9+, standard library only:

    python3 scripts/build.py
"""
import collections, csv, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
ARCHIVE = ROOT / "archive"
DATA = ROOT / "data"
FY_MONTHS = ["OCT", "NOV", "DEC", "JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP"]
COMPONENT = {"U.S. Border Patrol": "Border Patrol", "Office of Field Operations": "Field Operations"}
# CBP renamed "UC / Single Minors" to "UAC" (unaccompanied alien children) in the FY22-FY25 file.
DEMOGRAPHIC = {
    "Single Adults": "Single adults",
    "FMUA": "Individuals in family units",
    "UC / Single Minors": "Unaccompanied children",
    "UAC": "Unaccompanied children",
    "Accompanied Minors": "Accompanied minors",
}
SECTORS = ["big_bend", "del_rio", "el_centro", "el_paso", "laredo", "rio_grande_valley", "san_diego", "tucson", "yuma"]


def month_of(fy, mon):
    m = FY_MONTHS.index(mon)
    cal_month = (m + 9) % 12 + 1
    year = fy - 1 if m < 3 else fy
    return f"{year}-{cal_month:02d}"


def load_monthly():
    sources = json.loads((ARCHIVE / "sources.json").read_text())
    newest = {}  # fiscal year -> source name
    rows_by_file = {}
    for s in sorted(sources, key=lambda s: (s["release"], s["name"])):
        rows = list(csv.DictReader(open(ARCHIVE / s["name"], encoding="utf-8-sig")))
        rows_by_file[s["name"]] = rows
        for r in rows:
            newest[int(r["Fiscal Year"][:4])] = s["name"]
    out = []
    for fy, name in sorted(newest.items()):
        for r in rows_by_file[name]:
            if int(r["Fiscal Year"][:4]) != fy:
                continue
            n = float(r["Encounter Count"] or 0)
            assert n == int(n) and n >= 0, r
            if n == 0:
                continue
            out.append({
                "month": month_of(fy, r["Month (abbv)"]),
                "fiscal_year": fy,
                "component": COMPONENT[r["Component"]],
                "authority": r["Title of Authority"],
                "encounter_type": r["Encounter Type"],
                "demographic": DEMOGRAPHIC[r["Demographic"]],
                "citizenship": r["Citizenship Grouping"],
                "encounters": int(n),
                "source_file": name,
            })
    key = ["month", "component", "authority", "encounter_type", "demographic", "citizenship"]
    agg = collections.OrderedDict()
    for o in out:  # CBP's files have one row per combination, but sum to be safe
        k = tuple(o[f] for f in key)
        if k in agg:
            agg[k]["encounters"] += o["encounters"]
        else:
            agg[k] = dict(o)
    return sorted(agg.values(), key=lambda o: tuple(o[f] for f in key)), newest


def load_sector_table():
    text = (ARCHIVE / "bp-southwest-border-sector-apps-fy1960-fy2018.txt").read_text()
    rows = []
    for line in text.splitlines():
        m = re.match(r"^(19[6-9]\d|20[01]\d)\s+(.*)$", line.strip())
        if not m:
            continue
        nums = [int(x.replace(",", "")) for x in m[2].split()]
        assert len(nums) == 10, line
        assert sum(nums[:9]) == nums[9], f"sectors do not add to the total in {m[1]}"
        rows.append({"fiscal_year": int(m[1]), **dict(zip(SECTORS, nums[:9])), "total": nums[9]})
    assert [r["fiscal_year"] for r in sorted(rows, key=lambda r: r["fiscal_year"])] == list(range(1960, 2019))
    return sorted(rows, key=lambda r: r["fiscal_year"])


def write(name, fields, rows):
    with open(DATA / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main():
    DATA.mkdir(exist_ok=True)
    detail, newest = load_monthly()
    write("encounters.csv", ["month", "fiscal_year", "component", "authority", "encounter_type", "demographic", "citizenship", "encounters", "source_file"], detail)

    months = collections.OrderedDict()
    for o in detail:
        m = months.setdefault(o["month"], {"month": o["month"], "fiscal_year": o["fiscal_year"], "encounters": 0,
                                           "border_patrol": 0, "field_operations": 0, "title_42_expulsions": 0,
                                           "mexico": 0, "single_adults": 0})
        m["encounters"] += o["encounters"]
        m["border_patrol" if o["component"] == "Border Patrol" else "field_operations"] += o["encounters"]
        if o["authority"] == "Title 42":
            m["title_42_expulsions"] += o["encounters"]
        if o["citizenship"] == "Mexico":
            m["mexico"] += o["encounters"]
        if o["demographic"] == "Single adults":
            m["single_adults"] += o["encounters"]
    monthly = sorted(months.values(), key=lambda m: m["month"])
    write("encounters-monthly.csv", list(monthly[0].keys()), monthly)

    # Border Patrol by fiscal year: sector table to FY2018, then complete fiscal years of the monthly data.
    annual = [{"fiscal_year": r["fiscal_year"], "border_patrol": r["total"],
               "basis": "Apprehensions (CBP sector table)"} for r in load_sector_table()]
    per_fy = collections.defaultdict(lambda: [0, set()])
    for m in monthly:
        per_fy[m["fiscal_year"]][0] += m["border_patrol"]
        per_fy[m["fiscal_year"]][1].add(m["month"][5:])
    for fy in sorted(per_fy):
        total, ms = per_fy[fy]
        if len(ms) == 12:
            annual.append({"fiscal_year": fy, "border_patrol": total,
                           "basis": "Title 8 apprehensions plus Title 42 expulsions (monthly dataset)"})
    write("border-patrol-annual.csv", ["fiscal_year", "border_patrol", "basis"], annual)
    write("border-patrol-by-sector-1960-2018.csv", ["fiscal_year"] + SECTORS + ["total"], load_sector_table())
    print(len(detail), "detail rows;", len(monthly), "months", monthly[0]["month"], "to", monthly[-1]["month"],
          "; annual", annual[0]["fiscal_year"], "to", annual[-1]["fiscal_year"], "; newest file per FY:", newest)


if __name__ == "__main__":
    main()
