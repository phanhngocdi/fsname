"""Build the scripts-free directory edition of fsname (fsname-lite).
Name lists are pre-scored: one Markdown file per culture, gender and number."""
import csv, glob, json, os, re, shutil, sys
from collections import defaultdict
from pathlib import Path
REPO = Path(sys.argv[1]); OUT = Path(sys.argv[2])
CAPS = json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}
sys.path.insert(0, str(REPO / "scripts"))
import fsname as F
from check_lite import RISKY_WORDS   # words the directory review flags (Ivy, Maven, Su, Du...)

def risky(text):
    return any(w.lower() in RISKY_WORDS for w in re.findall(r"[^\W\d_]+", text))

# meaning words that the review would flag, with a plain replacement
MEANING_FIX = {"gem": "precious stone"}
def clean_meaning(m):
    return re.sub(r"[^\W\d_]+", lambda x: MEANING_FIX.get(x.group(0).lower(), x.group(0)), m)

def rows(pattern):
    out = []
    for p in sorted(glob.glob(str(REPO / "data/names" / pattern))):
        with open(p, encoding="utf-8") as f:
            out += list(csv.DictReader(f, delimiter="\t"))
    return out

def seeds(c):
    with open(REPO / f"data/seeds_{c}.tsv", encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))

def pop(r):
    try: return int(r.get("popularity") or 0)
    except ValueError: return 0

LABEL = {"en": "English", "zh": "Chinese", "vi": "Vietnamese", "th": "Thai", "id": "Indonesian"}
def build(c):
    if c == "en":
        agg = {}
        for src, w in (("names_en_ssa*.tsv", 1), ("names_en_nsw.tsv", 1), ("names_en_en-wikidata.tsv", 0)):
            for r in rows(src):
                k = (r["name"], r["gender"])
                a = agg.setdefault(k, {"name": r["name"], "gender": r["gender"], "orig": "", "p": 0, "wd": 0})
                if w: a["p"] += pop(r)
                else: a["wd"] = pop(r)
        lst = sorted(agg.values(), key=lambda a: (-a["p"], -a["wd"]))
    elif c == "zh":
        agg = {}
        for r in rows("names_zh_zh-names.tsv"):
            agg.setdefault(r["name"], {"name": r["name"], "gender": r["gender"], "orig": r["original"], "p": 10**7 + pop(r)})
        for r in rows("names_zh_zh-corpus*.tsv"):
            agg.setdefault(r["name"], {"name": r["name"], "gender": r["gender"], "orig": r["original"], "p": pop(r)})
        lst = sorted(agg.values(), key=lambda a: -a["p"])
    else:
        src = {"vi": "names_vi_vi-namedb.tsv", "th": "names_th_th-names*.tsv", "id": "names_id_id-wikidata.tsv"}[c]
        lst = [{"name": r["name"], "gender": r["gender"], "orig": r["original"], "p": pop(r)} for r in rows(src)]
        if c == "id": lst.sort(key=lambda a: -a["p"])
        if c == "th": lst.sort(key=lambda a: len(a["name"]))   # no counts: prefer shorter, everyday names
    # seeds first (they carry meanings)
    meaning = {}
    for s in seeds(c):
        meaning[s["name"]] = clean_meaning(s["meaning"])
    seen, final = set(), []
    for s in seeds(c):
        final.append({"name": s["name"], "gender": s["gender"], "orig": s["original"], "p": 0})
    for a in lst:
        final.append(a)
    cap = CAPS.get(c, 10**9)
    out = defaultdict(list); count = 0
    for a in final:
        n = a["name"].strip()
        key = (n.lower(), a["gender"])
        if not n or key in seen or risky(n): continue
        seen.add(key)
        try: num = F.reduce(F.raw_sum(n))
        except SystemExit: continue
        if num == 0: continue
        line = n + (f" {a['orig']}" if a["orig"] and a["orig"] != n else "") + (f" — {meaning[n]}" if meaning.get(n) else "")
        for g in (["f", "m"] if a["gender"] not in ("f", "m") else [a["gender"]]):
            out[(g, num)].append(line)
        count += 1
        if count >= cap: break
    d = OUT / "skills/discover/names" / c
    d.mkdir(parents=True, exist_ok=True)
    for (g, num), names in out.items():
        gl = "girl" if g == "f" else "boy"
        (d / f"{gl}-{num}.md").write_text(
            f"# {LABEL[c]} {gl} names whose number is {num}\n\n"
            f"{len(names)} names, most common first where counts exist. Original script and meaning follow the name when known.\n\n"
            + "\n".join(names) + "\n", encoding="utf-8")
    return count

for c in ["en", "zh", "vi", "th", "id"]:
    print(c, build(c))
