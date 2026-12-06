#!/usr/bin/env python3
"""fsname engine v0.5 - same letter rule as FengShuiName.java:
a-i = 1-9, j-r = 1-9, s-z = 1-8, sum all letters, reduce to one digit.

Culture handling:
  vi  - Vietnamese: accents stripped (Ngọc -> Ngoc, Đ -> D)
  zh  - Chinese: scored on the chosen spelling column (pinyin or Han-Viet)
  en  - English: scored as written
  th  - Thai: Thai script romanised with RTGS via PyThaiNLP (or give the Latin spelling)
  id  - Indonesian: scored as written (spelling on the birth certificate matters)

Candidate files: .txt (one name per line) or .tsv with header
  name  gender  original  meaning  alt  source
"""
import argparse, csv, json, os, sys, unicodedata
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PLUGIN_ROOT / "data"
CULTURES = ["vi", "zh", "th", "id", "en"]
CULTURE_LABEL = {"vi": "Vietnamese", "zh": "Chinese", "th": "Thai", "id": "Indonesian",
                 "en": "English"}
SURNAME_FIRST = {"vi", "zh"}   # display order only; the score ignores order

GREEK = {
    "α": "a", "β": "v", "γ": "g", "δ": "d", "ε": "e", "ζ": "z", "η": "i", "θ": "th",
    "ι": "i", "κ": "k", "λ": "l", "μ": "m", "ν": "n", "ξ": "x", "ο": "o", "π": "p",
    "ρ": "r", "σ": "s", "ς": "s", "τ": "t", "υ": "y", "φ": "f", "χ": "ch", "ψ": "ps",
    "ω": "o",
}


def thai_romanize(text: str) -> str:
    """Best available Thai->Latin: thai2rom_onnx (accurate) else royin (rough)."""
    from pythainlp.transliterate import romanize
    try:
        return romanize(text, engine="thai2rom_onnx")
    except Exception:
        sys.stderr.write("warning: thai2rom_onnx unavailable (pip install onnxruntime); "
                         "using rough RTGS 'royin' engine - check spellings\n")
        return romanize(text, engine="royin")


# ---------- scoring ----------
def has_thai(s: str) -> bool:
    return any("\u0e00" <= c <= "\u0e7f" for c in s)


def has_han(s: str) -> bool:
    return any("\u4e00" <= c <= "\u9fff" for c in s)


def thai_to_latin(s: str) -> str:
    try:
        import pythainlp  # noqa: F401
    except ImportError:
        raise SystemExit("Thai script needs PyThaiNLP (pip install pythainlp) "
                         "- or type the Latin spelling the child will actually use")
    return " ".join(thai_romanize(w) for w in s.split())


def normalise(name: str) -> str:
    if has_thai(name):
        name = thai_to_latin(name)
    if has_han(name):
        raise SystemExit(f"'{name}' is in Chinese characters - give the pinyin or Han-Viet spelling to score")
    name = name.replace("đ", "d").replace("Đ", "D")
    name = unicodedata.normalize("NFD", name)
    name = "".join(c for c in name if unicodedata.category(c) != "Mn").lower()
    return "".join(GREEK.get(c, c) for c in name)


def letter_value(c: str) -> int:
    return (ord(c) - ord("a")) % 9 + 1 if "a" <= c <= "z" else 0


def raw_sum(name: str) -> int:
    return sum(letter_value(c) for c in normalise(name))


def reduce(n: int) -> int:
    while n > 9:
        n = sum(int(d) for d in str(n))
    return n


def score(name: str):
    s = raw_sum(name)
    return s, reduce(s)


def needed_given_number(surname: str, target: int):
    """Which given-name numbers (1-9) make surname + given reduce to target."""
    s = raw_sum(surname)
    return [g for g in range(1, 10) if reduce(s + g) == target]


# ---------- meanings (Huynh Mai "Boi Giai Tinh Cach Qua Ten") ----------
_MEANINGS = None


def meanings():
    global _MEANINGS
    if _MEANINGS is None:
        f = DATA_DIR / "meanings_vi.json"
        _MEANINGS = json.loads(f.read_text(encoding="utf-8"))["numbers"] if f.exists() else {}
    return _MEANINGS


def trait(n: int, lang: str = "vi") -> str:
    m = meanings().get(str(n))
    if not m:
        return ""
    if lang == "en":
        return m["en_label"]
    return m["nhom"] if m["huong"].startswith("Cân bằng") else f"{m['nhom']} ({m['huong']})"


# ---------- candidates ----------
def load_candidates(path: Path):
    rows = []
    with open(path, encoding="utf-8") as f:
        if path.suffix.lower() == ".tsv":
            for r in csv.DictReader(f, delimiter="\t"):
                if r.get("name", "").strip():
                    rows.append({k: (v or "").strip() for k, v in r.items()})
        else:
            rows = [{"name": l.strip()} for l in f if l.strip() and not l.startswith("#")]
    return rows


def seed_file(culture: str) -> Path:
    return DATA_DIR / f"seeds_{culture}.tsv"


# ---------- profile ----------
def profile_path() -> Path:
    home = Path(os.environ.get("FSNAME_HOME", Path.home() / ".fsname"))
    return home / "profile.json"


def profile_get():
    p = profile_path()
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def profile_set(values: dict):
    p = profile_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    data = profile_get()
    data.update({k: v for k, v in values.items() if v is not None})
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return data


# ---------- culture guess (from the saved profile; always confirmed by the user) ----------
VI_SURNAMES = {"nguyen", "tran", "le", "pham", "hoang", "huynh", "phan", "vu", "vo", "dang",
               "bui", "do", "ho", "ngo", "duong", "ly", "phi", "dinh", "doan", "trinh", "truong",
               "mai", "cao", "luu", "ha", "ta", "chau", "quach", "thai", "la", "kieu", "trieu",
               "tong", "luong", "lam", "tang", "vuong", "giang", "nghiem", "khuc", "lai", "ton"}
ZH_SURNAMES = {"wang", "li", "zhang", "liu", "chen", "yang", "huang", "zhao", "wu", "zhou",
               "xu", "sun", "ma", "zhu", "hu", "guo", "he", "lin", "luo", "gao", "zheng", "liang",
               "xie", "song", "tang", "han", "feng", "deng", "cao", "peng", "zeng", "xiao", "tian",
               "dong", "pan", "yuan", "cai", "jiang", "yu", "du", "ye", "cheng", "wei", "su", "lu",
               "ding", "shen", "zhong", "jin", "qian", "fu", "yao",
               # Cantonese / Hokkien / Teochew spellings (HK, Singapore, Malaysia, Indonesia)
               "wong", "cheung", "chan", "leung", "lau", "ng", "chow", "ho", "tse", "yeung", "lee",
               "tan", "lim", "teo", "goh", "ong", "koh", "chua", "tay", "khoo", "yap", "lam", "kwok",
               "chong", "chin", "foo", "low", "loh", "seah", "sim", "toh"}
TH_SUFFIXES = ("wong", "sakul", "chai", "phan", "porn", "suk", "siri", "rat", "wat", "sombat",
               "thong", "kul", "phong", "wichai", "srisuk", "pradit")
ID_SURNAMES = {"siregar", "nasution", "simanjuntak", "sitompul", "hutapea", "lubis", "harahap",
               "sinaga", "pangaribuan", "manurung", "situmorang", "tambunan", "wijaya", "gunawan",
               "halim", "santoso", "susanto", "kusuma", "pratama", "saputra", "hidayat", "setiawan",
               "wibowo", "sutanto", "tanoto", "lumban", "pardede", "simatupang", "rumondor", "sumual"}
REGION_HINT = {"VN": "vi", "CN": "zh", "TW": "zh", "HK": "zh", "SG": "zh", "TH": "th",
               "ID": "id", "AU": "en", "US": "en",
               "GB": "en", "NZ": "en", "CA": "en"}
LANG_HINT = {"vi": "vi", "zh": "zh", "th": "th", "id": "id", "en": "en"}
_VI_ONLY = set("ăâđêôơưĂÂĐÊÔƠƯ")


def _vi_marks(s: str) -> bool:
    """Vietnamese-only letters, or a tone mark Vietnamese uses (dot below, hook above)."""
    if any(c in _VI_ONLY for c in s):
        return True
    return any(c in "̣̉" for c in unicodedata.normalize("NFD", s))


def _plain(s: str) -> str:
    s = unicodedata.normalize("NFD", s.replace("đ", "d").replace("Đ", "D"))
    return "".join(c for c in s if unicodedata.category(c) != "Mn").lower().strip()


def guess_culture(profile: dict, top: int = 3):
    """Rank cultures from everything the profile holds. Returns a list of
    {culture, label, points, confidence, reasons}. Never a final answer: the
    skill must ask the user to confirm."""
    pts = {c: 0.0 for c in CULTURES}
    why = {c: [] for c in CULTURES}

    def add(c, n, reason):
        pts[c] += n
        why[c].append(reason)

    names = {k: str(profile.get(k) or "") for k in
             ("surname", "middle", "suffix", "father", "mother", "parent_names", "user_name")}
    for field, text in names.items():
        if not text.strip():
            continue
        label = {"surname": "surname", "middle": "middle name", "suffix": "patronymic",
                 "father": "father's name", "mother": "mother's name",
                 "parent_names": "parents' names", "user_name": "your name"}[field]
        w = 3 if field == "surname" else 2
        if has_thai(text):
            add("th", 4, f"{label} '{text}' is in Thai script")
        if has_han(text):
            add("zh", 4, f"{label} '{text}' is in Chinese characters")
        if _vi_marks(text):
            add("vi", 3, f"{label} '{text}' uses Vietnamese accents")
        words = _plain(text).split()
        if any(wd in ("bin", "binti", "bte", "bt") for wd in words):
            add("id", 2, f"{label} uses bin/binti")
        first = words[0] if words else ""
        last = words[-1] if words else ""
        for wd in {first, last}:
            if not wd:
                continue
            if wd in VI_SURNAMES:
                add("vi", w, f"{label} '{text}' is a common Vietnamese family name")
            if wd in ZH_SURNAMES:
                add("zh", w - 0.5, f"{label} '{text}' is a common Chinese family name")
            if wd in ID_SURNAMES:
                add("id", w, f"{label} '{text}' is a common Indonesian family name")
            if len(wd) >= 7 and wd.endswith(TH_SUFFIXES):
                add("th", w, f"{label} '{text}' looks like a Thai family name")

    region = str(profile.get("region") or "").upper()
    if region in REGION_HINT:
        c = REGION_HINT[region]
        add(c, 1, f"you live in {region}")
    lang = str(profile.get("language") or "").lower()[:2]
    if lang in LANG_HINT:
        add(LANG_HINT[lang], 1.5, f"you write in {CULTURE_LABEL[LANG_HINT[lang]]}")
    prev = profile.get("culture")
    if prev in pts and str(profile.get("culture_confirmed", "")).lower() in ("yes", "true", "1"):
        add(prev, 1, f"you chose {CULTURE_LABEL[prev]} before")

    ranked = sorted((c for c in CULTURES if pts[c] > 0), key=lambda c: -pts[c])
    if not ranked:
        return []
    best = pts[ranked[0]]
    second = pts[ranked[1]] if len(ranked) > 1 else 0
    out = []
    for i, c in enumerate(ranked[:top]):
        if i == 0:
            conf = "high" if best >= 4 and best - second >= 2 else "medium" if best - second >= 1 else "low"
        else:
            conf = "low"
        out.append({"culture": c, "label": CULTURE_LABEL[c], "points": pts[c],
                    "confidence": conf, "reasons": why[c]})
    return out


# ---------- commands ----------
def cmd_score(a):
    out = []
    for n in a.names:
        s, r = score(n)
        out.append({"name": n, "sum": s, "number": r, "trait": trait(r, a.lang)})
    emit(a, out, lambda o: f"{o['name']} = {o['number']}  (sum {o['sum']})  {o['trait']}")


def fixed_part(a) -> str:
    """Everything except the given name (order doesn't change the score)."""
    return " ".join(x for x in [a.surname, getattr(a, "middle", None), getattr(a, "suffix", None)] if x)


def display_name(a, given: str) -> str:
    culture = getattr(a, "culture", "vi")
    sur, mid, suf = a.surname or "", getattr(a, "middle", None) or "", getattr(a, "suffix", None) or ""
    if culture in SURNAME_FIRST:
        parts = [sur, mid, given, suf]
    else:  # given-name first: Thai, Indonesian, English
        parts = [given, mid, suf, sur]
    return " ".join(p for p in parts if p)


def cmd_need(a):
    fixed = fixed_part(a)
    s, r = score(fixed)
    ss, sr = score(a.surname)
    res = {"surname": a.surname, "surname_sum": ss, "surname_number": sr,
           "middle": a.middle or "", "suffix": a.suffix or "", "fixed_part": fixed, "fixed_sum": s, "fixed_number": r,
           "target": a.target, "given_name_must_be": needed_given_number(fixed, a.target)}
    if a.json:
        print(json.dumps(res, ensure_ascii=False))
    else:
        print(f"{fixed or '(given name only)'} = {r} (sum {s}); given name must reduce to "
              f"{res['given_name_must_be']} to hit {a.target}")


def cache_files(culture: str):
    """Downloaded lists, plus the lists bundled in data/names/ for any source not downloaded."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from sources import all_list_files
    return all_list_files(culture)


def word_count(name: str) -> int:
    return len(name.split())


def popularity_bands(rows):
    """top = top 10% by popularity count, common = next 40%, rare = rest."""
    nums = sorted((int(r["popularity"]) for r in rows if str(r.get("popularity", "")).isdigit()), reverse=True)
    if not nums:
        return lambda r: "unknown"
    top_cut = nums[max(0, len(nums) // 10 - 1)]
    common_cut = nums[max(0, len(nums) // 2 - 1)]

    def band(r):
        v = str(r.get("popularity", ""))
        if not v.isdigit():
            return "unknown"
        v = int(v)
        return "top" if v >= top_cut else "common" if v >= common_cut else "rare"
    return band


def cmd_find(a):
    cands = [{"name": n} for n in a.names]
    if a.seeds:
        sf = seed_file(a.culture)
        if sf.exists():
            cands += [dict(r, source=r.get("source") or "seed") for r in load_candidates(sf)]
    if a.cache:
        for cf in cache_files(a.culture):
            cands += load_candidates(cf)
    for f in a.file or []:
        cands += load_candidates(Path(f))
    if not cands:
        print("No candidate names (try --seeds, --cache or --file)", file=sys.stderr)
        return 1

    # hard filters
    if a.gender:
        cands = [c for c in cands if not c.get("gender") or c["gender"].lower() in (a.gender, "u")]
    if a.max_letters:
        cands = [c for c in cands if len(normalise(c["name"]).replace(" ", "")) <= a.max_letters]
    if a.words:
        cands = [c for c in cands if word_count(c["name"]) == a.words]
    if a.avoid_start:
        bad = tuple(x.strip().lower() for x in a.avoid_start.split(",") if x.strip())
        cands = [c for c in cands if not normalise(c["name"]).startswith(bad)]
    band = popularity_bands(cands)
    if a.popularity != "any":
        cands = [c for c in cands if band(c) in (a.popularity, "unknown")]

    fixed = fixed_part(a)
    merged = {}
    for c in cands:
        spelled = c.get("alt") if a.spelling == "alt" and c.get("alt") else c["name"]
        key = normalise(spelled)
        pop = int(c["popularity"]) if str(c.get("popularity", "")).isdigit() else 0
        if key in merged:  # same name from several sources: keep best info, add popularity
            m = merged[key]
            m["popularity"] += pop
            m["sources"].add(c.get("source", ""))
            for k in ("original", "meaning", "gender"):
                m[k] = m[k] or c.get(k, "")
            continue
        orig = c.get("original", "")
        if orig and orig.strip().lower() == spelled.strip().lower():   # e.g. Vietnamese seeds: original == name
            orig = ""
        merged[key] = {"given": spelled, "original": orig, "gender": c.get("gender", ""),
                       "meaning": c.get("meaning", ""), "sources": {c.get("source", "")},
                       "popularity": pop, "band": band(c)}

    results = []
    for m in merged.values():
        full = display_name(a, m["given"])
        s, r = score(full)
        results.append({"full_name": full, "given": m["given"], "original": m["original"],
                        "gender": m["gender"], "meaning": m["meaning"],
                        "source": ", ".join(sorted(x for x in m["sources"] if x)),
                        "popularity": m["popularity"], "popularity_band": m["band"],
                        "sum": s, "number": r, "match": r == a.target, "trait": trait(r, a.lang)})
    if a.sort == "popularity":
        results.sort(key=lambda r: -r["popularity"])
    elif a.sort == "name":
        results.sort(key=lambda r: normalise(r["given"]))

    shown = [r for r in results if r["match"]] if a.only_matches else results
    if a.limit:
        shown = shown[:a.limit]
    if a.json:
        print(json.dumps({"fixed_part": fixed, "target": a.target, "target_trait": trait(a.target, a.lang),
                          "culture": a.culture, "checked": len(results),
                          "matches": sum(r["match"] for r in results), "results": shown},
                         ensure_ascii=False))
        return 0
    for r in shown:
        mark = "MATCH" if r["match"] else "     "
        extra = f"  {r['original']}" if r["original"] else ""
        pop = f"  [{r['popularity_band']}]" if r["popularity_band"] != "unknown" else ""
        print(f"{mark} {r['full_name']} = {r['number']}  (sum {r['sum']}){extra}{pop}")
    print(f"\n{sum(r['match'] for r in results)}/{len(results)} hit target {a.target}")
    return 0


def cmd_meaning(a):
    nums = a.numbers or list(range(1, 10))
    out = []
    for n in nums:
        m = meanings().get(str(n))
        if not m:
            print(f"No meaning for {n}", file=sys.stderr); return 1
        out.append(dict(number=n, **m))
    if a.json:
        print(json.dumps(out, ensure_ascii=False)); return 0
    for m in out:
        if a.lang == "en":
            print(f"{m['number']}. {m['en_label']}: {m['en']}\n")
        else:
            print(f"{m['number']}. {m['nhom']} ({m['am_duong']}, {m['huong']})\n  + {m['uu']}\n  + {m['nhuoc']}\n")
    return 0


def cmd_profile(a):
    if a.action == "get":
        prof = profile_get()
        # culture_guess is computed, never saved; the skill confirms it with the user.
        print(json.dumps({**prof, "culture_guess": guess_culture(prof)}, ensure_ascii=False))
    else:
        extra = {}
        for kv in a.set or []:
            k, _, v = kv.partition("=")
            extra[k.strip()] = v.strip()
        print(json.dumps(profile_set({"surname": a.surname, "middle": a.middle, "suffix": a.suffix,
                                      "culture": a.culture,
                                      "gender": a.gender, "target": a.target,
                                      "spelling": a.spelling, **extra}), ensure_ascii=False))


def emit(a, out, fmt):
    if getattr(a, "json", False):
        print(json.dumps(out, ensure_ascii=False))
    else:
        for o in out:
            print(fmt(o))


def main(argv=None):
    p = argparse.ArgumentParser(prog="fsname")
    sub = p.add_subparsers(dest="cmd", required=True)

    sc = sub.add_parser("score", help="score full names")
    sc.add_argument("names", nargs="+")
    sc.add_argument("--json", action="store_true")
    sc.add_argument("--lang", choices=["vi", "en"], default="vi")

    mn = sub.add_parser("meaning", help="personality meaning of numbers 1-9")
    mn.add_argument("numbers", nargs="*", type=int)
    mn.add_argument("--lang", choices=["vi", "en"], default="vi")
    mn.add_argument("--json", action="store_true")

    nd = sub.add_parser("need", help="which given-name number hits the target")
    nd.add_argument("--surname", default="")
    nd.add_argument("--suffix", help="patronymic after the given name, e.g. 'binti Ahmad'")
    nd.add_argument("--middle", help="fixed middle name (tên đệm), e.g. Ngọc")
    nd.add_argument("--target", type=int, required=True, choices=range(1, 10))
    nd.add_argument("--json", action="store_true")

    fd = sub.add_parser("find", help="score candidate given names with a surname")
    fd.add_argument("--surname", default="", help="family name (may be empty for many Indonesian names)")
    fd.add_argument("--suffix", help="patronymic after the given name, e.g. 'binti Ahmad'")
    fd.add_argument("--target", type=int, required=True, choices=range(1, 10))
    fd.add_argument("--culture", choices=CULTURES, default="vi")
    fd.add_argument("--gender", choices=["f", "m"])
    fd.add_argument("--spelling", choices=["main", "alt"], default="main",
                    help="zh: main=pinyin, alt=Han-Viet")
    fd.add_argument("--seeds", action="store_true", help="include bundled seed list")
    fd.add_argument("--file", action="append", help=".txt or .tsv candidate file (repeatable)")
    fd.add_argument("--only-matches", action="store_true")
    fd.add_argument("--json", action="store_true")
    fd.add_argument("--lang", choices=["vi", "en"], default="vi")
    fd.add_argument("--middle", help="fixed middle name (tên đệm) added between surname and given name")
    fd.add_argument("--cache", action="store_true", help="include downloaded source lists for this culture")
    fd.add_argument("--max-letters", type=int)
    fd.add_argument("--words", type=int, help="number of words/syllables in the given name")
    fd.add_argument("--avoid-start", help="comma list of starting letters to avoid, e.g. k,q")
    fd.add_argument("--popularity", choices=["any", "top", "common", "rare"], default="any")
    fd.add_argument("--sort", choices=["input", "popularity", "name"], default="input")
    fd.add_argument("--limit", type=int)
    fd.add_argument("names", nargs="*")

    pr = sub.add_parser("profile", help="get/set saved preferences")
    pr.add_argument("action", choices=["get", "set"])
    pr.add_argument("--surname"); pr.add_argument("--culture", choices=CULTURES)
    pr.add_argument("--gender", choices=["f", "m"])
    pr.add_argument("--target", type=int, choices=range(1, 10))
    pr.add_argument("--spelling", choices=["main", "alt"])
    pr.add_argument("--middle")
    pr.add_argument("--suffix")
    pr.add_argument("--set", action="append", help="extra preference key=value (style, themes, popularity, bilingual, max_letters, avoid_start)")

    a = p.parse_args(argv)
    return {"score": cmd_score, "need": cmd_need, "find": cmd_find,
            "profile": cmd_profile, "meaning": cmd_meaning}[a.cmd](a) or 0


if __name__ == "__main__":
    sys.exit(main())
