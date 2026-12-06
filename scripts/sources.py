#!/usr/bin/env python3
"""fsname name sources - download once, cache, convert to candidate TSV.

  sources.py fetch <source> [--force]       download + convert (needs internet)
  sources.py convert nsw|ssa <local file>   convert a file you downloaded by hand
  sources.py list                           list known sources and their culture

Sources: nsw, ssa, en-wikidata (English) · vi-namedb (Vietnamese) · zh-names, zh-corpus (Chinese) · id-wikidata (Indonesian)
         th-names (Thai, needs: pip install pythainlp)
Indonesian: id-wikidata (given names of Indonesian people on Wikidata, CC0).
  sources.py status                         list cached sources
  sources.py path <culture>                 print cached TSV paths for a culture

Cache: ~/.fsname/cache (override with FSNAME_HOME).
Output TSV columns: name gender original meaning alt source popularity
  popularity = registrations since 2000 (higher = more popular)

Vietnamese/Chinese/Greek lists come from Behind the Name pages; the discover
skill has Claude read those pages and save them with `save` (see SKILL.md).
"""
import csv, io, json, os, sys, time, urllib.request, zipfile
from collections import defaultdict
from pathlib import Path

SOURCES = {
    "nsw": {
        "culture": "en",
        "url": "https://data.nsw.gov.au/data/dataset/a677cbe2-91e1-4e45-b771-08830d3d9e41/"
               "resource/2adcb228-9101-4c95-a786-b3216539b4a2/download/popular-baby-names-1952-to-2024.csv",
        "label": "NSW BDM popular baby names",
    },
    "ssa": {
        "culture": "en",
        "url": "https://www.ssa.gov/oact/babynames/names.zip",
        "label": "US SSA baby names",
    },
}
GH = "https://raw.githubusercontent.com"
SOURCES.update({
    "vi-namedb": {"culture": "vi", "label": "vietnamese-namedb (GitHub, MIT)",
                  "url": f"{GH}/duyet/vietnamese-namedb/master/"},
    "zh-names": {"culture": "zh", "label": "ChineseNames 1930-2008 (GitHub, GPL-3, non-commercial)",
                 "url": f"{GH}/psychbruce/ChineseNames/master/data-csv/"},
    "th-names": {"culture": "th", "label": "PyThaiNLP name corpus (Apache-2.0)", "url": "pythainlp"},
    "zh-corpus": {"culture": "zh", "label": "Chinese-Names-Corpus 1.2M names (GitHub, Apache-2.0) + Unihan pinyin",
                  "url": "https://raw.githubusercontent.com/wainshine/Chinese-Names-Corpus/master/Chinese_Names_Corpus/"},
    "id-wikidata": {"culture": "id", "label": "Wikidata: given names of Indonesian people (CC0)",
                    "url": "https://qlever.cs.uni-freiburg.de/api/wikidata"},
    "en-wikidata": {"culture": "en", "label": "Wikidata: given names of people from US/UK/AU/CA/NZ/IE born 1960+ (CC0)",
                    "url": "https://qlever.cs.uni-freiburg.de/api/wikidata"},
})
SINCE_YEAR = 2000
SSA_MIN_COUNT = 100   # drop very rare US names (typos, one-offs)
HEADER = ["name", "gender", "original", "meaning", "alt", "source", "popularity"]


def cache_dir() -> Path:
    d = Path(os.environ.get("FSNAME_HOME", Path.home() / ".fsname")) / "cache"
    d.mkdir(parents=True, exist_ok=True)
    return d


def out_path(key: str) -> Path:
    return cache_dir() / f"names_{SOURCES[key]['culture']}_{key}.tsv"


def gender_code(v: str) -> str:
    v = (v or "").strip().lower()
    if v[:1] in ("f", "g"):          # Female / Girls / F
        return "f"
    if v[:1] in ("m", "b"):          # Male / Boys / M
        return "m"
    return ""


def title(name: str) -> str:
    return name.strip().title()


def write_rows(path: Path, rows):
    """rows: dicts with HEADER keys."""
    seen = set()
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=HEADER, delimiter="\t", extrasaction="ignore")
        w.writeheader()
        for r in rows:
            k = (r["name"].lower(), r.get("gender", ""))
            if r["name"] and k not in seen:
                seen.add(k)
                w.writerow({h: r.get(h, "") for h in HEADER})
    return path


def http_get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "fsname-plugin/0.5"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def write_tsv(path: Path, totals: dict, source: str):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(HEADER)
        for (name, g), n in sorted(totals.items(), key=lambda x: -x[1]):
            w.writerow([name, g, "", "", "", source, n])
    return path


# ---------- converters ----------
def convert_nsw(raw: bytes) -> Path:
    text = raw.decode("utf-8-sig", errors="replace")
    reader = csv.DictReader(io.StringIO(text))
    cols = {c.lower().strip(): c for c in reader.fieldnames or []}
    need = ["name", "number", "gender", "year"]
    missing = [c for c in need if c not in cols]
    if missing:
        raise SystemExit(f"NSW file columns changed, missing {missing}; got {reader.fieldnames}")
    totals = defaultdict(int)
    for r in reader:
        try:
            year, n = int(r[cols["year"]]), int(str(r[cols["number"]]).replace(",", ""))
        except ValueError:
            continue
        if year >= SINCE_YEAR and r[cols["name"]].strip():
            totals[(title(r[cols["name"]]), gender_code(r[cols["gender"]]))] += n
    return write_tsv(out_path("nsw"), totals, "NSW BDM")


def convert_ssa(raw: bytes) -> Path:
    totals = defaultdict(int)
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        for fn in z.namelist():
            base = Path(fn).name
            if not (base.startswith("yob") and base.endswith(".txt")):
                continue
            if int(base[3:7]) < SINCE_YEAR:
                continue
            for line in z.read(fn).decode("utf-8").splitlines():
                parts = line.split(",")
                if len(parts) == 3:
                    totals[(parts[0], gender_code(parts[1]))] += int(parts[2])
    totals = {k: v for k, v in totals.items() if v >= SSA_MIN_COUNT}
    return write_tsv(out_path("ssa"), totals, "US SSA")


def build_vi_namedb(files: dict) -> Path:
    """files: {'girl.txt': bytes, 'boy.txt': bytes, ...one_word variants optional}"""
    rows = []
    for fn, g in [("girl.txt", "f"), ("girl_one_word.txt", "f"), ("boy.txt", "m"), ("boy_one_word.txt", "m")]:
        if fn in files:
            for line in files[fn].decode("utf-8-sig").splitlines():
                if line.strip():
                    rows.append({"name": line.strip(), "gender": g, "source": "vietnamese-namedb"})
    return write_rows(out_path("vi-namedb"), rows)


def pinyin_table(givenname_csv: bytes) -> dict:
    t = {}
    for r in csv.DictReader(io.StringIO(givenname_csv.decode("utf-8-sig"))):
        py = "".join(c for c in r["pinyin"] if c.isalpha())
        if py:
            t[r["character"]] = py
    return t


def build_zh_names(top1000_csv: bytes, top100_csv: bytes, givenname_csv: bytes) -> Path:
    py = pinyin_table(givenname_csv)

    def to_pinyin(hanzi):
        parts = [py.get(ch) for ch in hanzi]
        return "".join(parts).capitalize() if all(parts) else ""

    rows = []
    # 2000s top-100 first (most modern), then the all-years top-1000
    for r in csv.DictReader(io.StringIO(top100_csv.decode("utf-8-sig"))):
        for g in ("f", "m"):
            h = (r.get(f"name.{g}.2000") or "").strip()
            n = (r.get(f"n.{g}.2000") or "0").strip()
            if h and to_pinyin(h):
                rows.append({"name": to_pinyin(h), "original": h, "gender": g,
                             "source": "ChineseNames top100 2000-2008", "popularity": n})
    for r in csv.DictReader(io.StringIO(top1000_csv.decode("utf-8-sig"))):
        h = r["name"].strip()
        m, f = int(r.get("n.male") or 0), int(r.get("n.female") or 0)
        if h and to_pinyin(h):
            rows.append({"name": to_pinyin(h), "original": h, "gender": "f" if f >= m else "m",
                         "source": "ChineseNames top1000 1930-2008", "popularity": m + f})
    return write_rows(out_path("zh-names"), rows)


def build_th_names() -> Path:
    try:
        from pythainlp.corpus.common import thai_female_names, thai_male_names
    except ImportError:
        raise SystemExit("Thai needs PyThaiNLP: pip install pythainlp onnxruntime")
    sys.path.insert(0, str(Path(__file__).parent))
    from fsname import thai_romanize
    rows = []
    for names, g in [(thai_female_names(), "f"), (thai_male_names(), "m")]:
        for t in sorted(names):
            rows.append({"name": thai_romanize(t).capitalize(), "original": t, "gender": g,
                         "source": "PyThaiNLP (romanised)"})
    return write_rows(out_path("th-names"), rows)


def fetch_github(key: str) -> Path:
    base = SOURCES[key]["url"]
    if key == "vi-namedb":
        files = {}
        for fn in ("girl.txt", "girl_one_word.txt", "boy.txt", "boy_one_word.txt"):
            files[fn] = http_get(base + fn)
        return build_vi_namedb(files)
    if key == "zh-names":
        return build_zh_names(http_get(base + "top1000name.prov.csv"),
                              http_get(base + "top100name.year.csv"),
                              http_get(base + "givenname.csv"))
    raise SystemExit(f"unknown github source {key}")


CONVERTERS = {"nsw": convert_nsw, "ssa": convert_ssa}


# ---------- commands ----------
ZH_CORPUS_MIN_USES = 10   # keep given names that appear in at least this many full names


def build_zh_corpus() -> Path:
    """Given names (1-2 characters) from the 1.2M-name Chinese-Names-Corpus, counted by how many
    full names use them, with gender by majority label and toneless pinyin from Unihan kMandarin."""
    import urllib.parse
    corpus = http_get(SOURCES["zh-corpus"]["url"] + urllib.parse.quote("Chinese_Names_Corpus_Gender（120W）.txt"))
    fam = http_get(SOURCES["zh-names"]["url"] + "familyname.csv").decode("utf-8-sig")
    unihan = http_get("https://www.unicode.org/Public/UCD/latest/ucd/Unihan.zip")
    rows = list(csv.DictReader(io.StringIO(fam)))
    compound = {r["surname"] for r in rows if r["compound"] == "1"}
    single = {r["surname"] for r in rows if r["compound"] == "0"}
    mandarin = {}
    with zipfile.ZipFile(io.BytesIO(unihan)) as z:
        for line in z.read("Unihan_Readings.txt").decode("utf-8").splitlines():
            if line.startswith("U+") and "\tkMandarin\t" in line:
                cp, _, val = line.split("\t", 2)
                mandarin[chr(int(cp[2:], 16))] = val.split()[0]

    def plain(s):
        import unicodedata
        s = unicodedata.normalize("NFD", s.replace("ü", "v"))
        return "".join(c for c in s if unicodedata.category(c) != "Mn").replace("v", "ü")

    uses, sexes = defaultdict(int), defaultdict(lambda: defaultdict(int))
    lines = corpus.decode("utf-8-sig").splitlines()
    for line in lines[lines.index("dict,sex") + 1:]:
        if "," not in line:
            continue
        full, s = line.rsplit(",", 1)
        if len(full) >= 3 and full[:2] in compound:
            given = full[2:]
        elif len(full) >= 2 and full[:1] in single:
            given = full[1:]
        else:
            continue
        if 1 <= len(given) <= 2:
            uses[given] += 1
            sexes[given][{"男": "m", "女": "f"}.get(s, "")] += 1
    out = []
    for given, n in uses.items():
        if n < ZH_CORPUS_MIN_USES or not all(c in mandarin for c in given):
            continue
        sx = sexes[given]
        f, m = sx.get("f", 0), sx.get("m", 0)
        g = "f" if f >= 2 * max(m, 1) else "m" if m >= 2 * max(f, 1) else ""
        py = "".join(plain(mandarin[c]) for c in given)
        out.append({"name": py[:1].upper() + py[1:], "gender": g, "original": given,
                    "source": "Chinese-Names-Corpus", "popularity": str(n)})
    out.sort(key=lambda r: -int(r["popularity"]))
    return write_rows(out_path("zh-corpus"), out)


WIKIDATA_SPECS = {
    # key: (citizenship countries, born on/after, keep names carried by at least N people)
    "id-wikidata": (["Q252"], None, 1),                                   # Indonesia
    "en-wikidata": (["Q30", "Q145", "Q408", "Q16", "Q664", "Q27"], 1960, 5),  # US UK AU CA NZ IE
}


def wikidata_query(countries, born_after, min_people) -> str:
    born = (f'?p wdt:P569 ?born . FILTER(?born >= "{born_after}-01-01T00:00:00Z"^^xsd:dateTime)'
            if born_after else "")
    return f"""PREFIX wd: <http://www.wikidata.org/entity/>
PREFIX wdt: <http://www.wikidata.org/prop/direct/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
SELECT ?label ?type (COUNT(DISTINCT ?p) AS ?n) WHERE {{
  VALUES ?country {{ {" ".join("wd:" + c for c in countries)} }}
  ?p wdt:P27 ?country . ?p wdt:P31 wd:Q5 . ?p wdt:P735 ?gn . {born}
  ?gn wdt:P31 ?type .
  VALUES ?type {{ wd:Q11879590 wd:Q12308941 wd:Q3409032 }}
  ?gn rdfs:label ?label . FILTER(LANG(?label) = "mul" || LANG(?label) = "en")
}}
GROUP BY ?label ?type
HAVING (COUNT(DISTINCT ?p) >= {min_people})"""


def build_wikidata(key: str) -> Path:
    """Given names of people on Wikidata (CC0) with the chosen citizenship, and how many carry each.
    Uses the QLever public Wikidata endpoint (query.wikidata.org is often rate-limited)."""
    import urllib.parse
    url = SOURCES[key]["url"] + "?" + urllib.parse.urlencode({"query": wikidata_query(*WIKIDATA_SPECS[key])})
    req = urllib.request.Request(url, headers={"User-Agent": "fsname-name-list-builder",
                                               "Accept": "application/sparql-results+json"})
    data = json.load(urllib.request.urlopen(req, timeout=170))
    sex = {"Q11879590": "f", "Q12308941": "m", "Q3409032": ""}
    best = {}
    for r in data["results"]["bindings"]:
        name = r["label"]["value"].strip()
        if not name or not all(c.isascii() and (c.isalpha() or c in " -'") for c in name):
            continue                                   # Latin-alphabet names only
        g = sex[r["type"]["value"].rsplit("/", 1)[1]]
        best[(name, g)] = max(best.get((name, g), 0), int(r["n"]["value"]))
    rows = [{"name": n, "gender": g, "source": "Wikidata", "popularity": str(c)}
            for (n, g), c in sorted(best.items(), key=lambda kv: -kv[1])]
    return write_rows(out_path(key), rows)


def fetch(key: str, force=False):
    p = out_path(key)
    if p.exists() and not force and time.time() - p.stat().st_mtime < 300 * 86400:
        print(json.dumps({"source": key, "path": str(p), "cached": True}))
        return 0
    try:
        if key == "th-names":
            p = build_th_names()
            print(json.dumps({"source": key, "path": str(p), "rows": sum(1 for _ in open(p, encoding="utf-8")) - 1}))
            return 0
        if key == "zh-corpus":
            p = build_zh_corpus()
            print(json.dumps({"source": key, "path": str(p), "rows": sum(1 for _ in open(p, encoding="utf-8")) - 1}))
            return 0
        if key in WIKIDATA_SPECS:
            p = build_wikidata(key)
            print(json.dumps({"source": key, "path": str(p), "rows": sum(1 for _ in open(p, encoding="utf-8")) - 1}))
            return 0
        if key in ("vi-namedb", "zh-names"):
            p = fetch_github(key)
            print(json.dumps({"source": key, "path": str(p), "rows": sum(1 for _ in open(p, encoding="utf-8")) - 1}))
            return 0
        raw = http_get(SOURCES[key]["url"])
    except SystemExit:
        raise
    except Exception as e:
        print(json.dumps({"source": key, "error": str(e),
                          "fix": f"download {SOURCES[key]['url']} in a browser, then run: "
                                 f"sources.py convert {key} <file>"}))
        return 1
    p = CONVERTERS[key](raw)
    print(json.dumps({"source": key, "path": str(p), "rows": sum(1 for _ in open(p)) - 1}))
    return 0


def convert(key: str, file: str):
    p = CONVERTERS[key](Path(file).read_bytes())
    print(json.dumps({"source": key, "path": str(p), "rows": sum(1 for _ in open(p)) - 1}))
    return 0


def save(culture: str, key: str, file: str):
    """Store a TSV Claude built from web pages (e.g. Behind the Name) in the cache."""
    rows = list(csv.DictReader(open(file, encoding="utf-8"), delimiter="\t"))
    p = cache_dir() / f"names_{culture}_{key}.tsv"
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=HEADER, delimiter="\t", extrasaction="ignore")
        w.writeheader()
        for r in rows:
            if (r.get("name") or "").strip():
                w.writerow({k: (r.get(k) or "").strip() for k in HEADER})
    print(json.dumps({"saved": str(p), "rows": len(rows)}))
    return 0


# ---------- bundled lists (ship inside the plugin, so no download is needed) ----------
BUNDLED_DIR = Path(__file__).resolve().parent.parent / "data" / "names"
BUNDLE_KEYS = ["vi-namedb", "zh-names", "zh-corpus", "th-names", "id-wikidata", "en-wikidata", "nsw", "ssa"]
PART_BYTES = 240 * 1024   # the plugin directory holds any file over 256 KiB for review


def source_key(p: Path) -> str:
    """names_th_th-names.part2.tsv -> th-names"""
    return p.stem.split("_", 2)[2].split(".part")[0]


def all_list_files(culture: str = "*"):
    """Downloaded lists first; bundled lists only for sources not downloaded."""
    cached = sorted(cache_dir().glob(f"names_{culture}_*.tsv"))
    have = {source_key(p) for p in cached}
    bundled = sorted(BUNDLED_DIR.glob(f"names_{culture}_*.tsv")) if BUNDLED_DIR.exists() else []
    return cached + [p for p in bundled if source_key(p) not in have]


def bundle():
    """Maintainer step: copy downloaded lists into data/names/, compact and split under 240 KiB."""
    BUNDLED_DIR.mkdir(parents=True, exist_ok=True)
    out = []
    for key in BUNDLE_KEYS:
        src = out_path(key)
        if not src.exists():
            out.append({"source": key, "skipped": "not downloaded - run fetch first"}); continue
        for old in BUNDLED_DIR.glob(f"names_{SOURCES[key]['culture']}_{key}*.tsv"):
            old.unlink()
        rows = list(csv.DictReader(open(src, encoding="utf-8"), delimiter="\t"))
        part, buf, size, parts = 1, [], 0, []

        def flush():
            name = f"names_{SOURCES[key]['culture']}_{key}" + ("" if part == 1 else f".part{part}") + ".tsv"
            write_rows(BUNDLED_DIR / name, buf); parts.append(name)

        for r in rows:
            r["source"] = key                       # short tag; full credit is in data/names/SOURCES.md
            line = len("\t".join(r.get(h, "") or "" for h in HEADER).encode("utf-8")) + 1
            if buf and size + line > PART_BYTES:
                flush(); part += 1; buf, size = [], 0
            buf.append(r); size += line
        if buf:
            flush()
        out.append({"source": key, "rows": len(rows), "files": parts})
    print(json.dumps(out))
    return 0


def status():
    out = []
    for p in all_list_files():
        out.append({"file": p.name, "rows": sum(1 for _ in open(p, encoding="utf-8")) - 1,
                    "bundled": p.parent == BUNDLED_DIR,
                    "age_days": int((time.time() - p.stat().st_mtime) / 86400)})
    print(json.dumps(out))
    return 0


def paths(culture: str):
    print("\n".join(str(p) for p in all_list_files(culture)))
    return 0


def main(a):
    if not a:
        print(__doc__); return 1
    cmd = a[0]
    if cmd == "fetch" and len(a) >= 2 and a[1] in SOURCES:
        return fetch(a[1], "--force" in a)
    if cmd == "convert" and len(a) == 3 and a[1] in SOURCES:
        return convert(a[1], a[2])
    if cmd == "save" and len(a) == 4:
        return save(a[1], a[2], a[3])
    if cmd == "list":
        print(json.dumps({k: {"culture": v["culture"], "label": v.get("label", "")} for k, v in SOURCES.items()}))
        return 0
    if cmd == "status":
        return status()
    if cmd == "bundle":
        return bundle()
    if cmd == "path" and len(a) == 2:
        return paths(a[1])
    print(__doc__); return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
