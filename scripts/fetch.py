"""Download every Southwest Land Border Encounters CSV that CBP lists and that archive/ lacks.

CBP posts a new file each month with a new name (for example sbo-encounters-fy24-fy27-nov.csv), so the
links are read from the dataset page. Writes archive/sources.json (one entry per file: name, url, release
month from the URL folder, sha256). Fails loudly on any HTTP error or a file that is not the expected CSV.

    python3 scripts/fetch.py
"""
import hashlib, json, pathlib, re, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
ARCHIVE = ROOT / "archive"
PAGE = "https://www.cbp.gov/document/stats/southwest-land-border-encounters"
BASE = "https://www.cbp.gov"
# CBP's CDN refuses requests without a browser user agent.
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
HEADER = "Fiscal Year,Month Grouping,Month (abbv),Component,Demographic,Citizenship Grouping,Title of Authority,Encounter Type,Encounter Count"
MONTHS = {m: i + 1 for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split())}


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def release_month(path):
    """'/sites/default/files/2026-12/x.csv' -> '2026-12'; '.../assets/documents/2022-Oct/x.csv' -> '2022-10'."""
    m = re.search(r"/(\d{4})-(\d{2})/", path)
    if m:
        return f"{m[1]}-{m[2]}"
    m = re.search(r"/(\d{4})-([A-Z][a-z]{2})/", path)
    return f"{m[1]}-{MONTHS[m[2]]:02d}"


def main():
    html = get(PAGE).decode("utf-8", "replace")
    paths = sorted(set(re.findall(r'href="(/sites/default/files/[^"]*sbo-encounters-[^"]*\.csv)"', html)))
    if len(paths) < 5:
        raise SystemExit(f"expected the dataset page to list at least 5 encounter CSVs, found {len(paths)}")
    sources_file = ARCHIVE / "sources.json"
    sources = {s["name"]: s for s in json.loads(sources_file.read_text())} if sources_file.exists() else {}
    for p in paths:
        name = p.rsplit("/", 1)[1]
        dest = ARCHIVE / name
        if not dest.exists():
            body = get(BASE + p)
            text = body.decode("utf-8-sig")
            if not text.startswith(HEADER) or text.count("\n") < 500:
                raise SystemExit(f"{name}: not the expected encounters CSV")
            dest.write_bytes(body)
            print("fetched", name)
        sources[name] = {
            "name": name,
            "url": BASE + p,
            "release": release_month(p),
            "sha256": hashlib.sha256(dest.read_bytes()).hexdigest(),
        }
    sources_file.write_text(json.dumps(sorted(sources.values(), key=lambda s: (s["release"], s["name"])), indent=2) + "\n")


if __name__ == "__main__":
    main()
