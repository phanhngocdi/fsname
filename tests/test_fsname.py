import json, sys, pathlib, subprocess
ROOT = pathlib.Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from fsname import raw_sum, reduce, score, normalise, needed_given_number

ENGINE = [sys.executable, str(ROOT / "scripts" / "fsname.py")]

def run(*args, env=None):
    return subprocess.run(ENGINE + list(args), capture_output=True, text=True, env=env)

def test_letter_table():
    assert raw_sum("abcdefghi") == 45 and raw_sum("jklmnopqr") == 45 and raw_sum("stuvwxyz") == 36

def test_surname_phi():
    assert raw_sum("PHI") == 24 and reduce(24) == 6

def test_vietnamese_accents():
    assert normalise("Phí Ngọc Đan") == "phi ngoc dan"

def test_need_phi_6_needs_9():
    assert needed_given_number("Phi", 6) == [9]

def test_need_property_holds():
    # any given name reducing to the required number must hit the target
    for g in ["Bao Ngoc", "Lan", "Minh Chau", "Ngoc Diep"]:
        hit = reduce(raw_sum("Phi") + raw_sum(g)) == 6
        assert hit == (reduce(raw_sum(g)) in needed_given_number("Phi", 6))

def test_find_seeds_json_all_cultures():
    for c in ["vi", "zh", "en"]:
        r = run("find", "--surname", "Phi", "--target", "6", "--culture", c,
                "--gender", "f", "--seeds", "--only-matches", "--json")
        assert r.returncode == 0, r.stderr
        data = json.loads(r.stdout)
        assert data["checked"] > 10
        assert all(x["number"] == 6 for x in data["results"])
        assert all(x["gender"] in ("f", "") for x in data["results"])

def test_zh_spelling_changes_score():
    a = json.loads(run("find", "--surname", "Phi", "--target", "6", "--culture", "zh",
                       "--seeds", "--json").stdout)
    b = json.loads(run("find", "--surname", "Phi", "--target", "6", "--culture", "zh",
                       "--seeds", "--spelling", "alt", "--json").stdout)
    assert [x["given"] for x in a["results"]] != [x["given"] for x in b["results"]]

def test_dedup_and_txt_file(tmp_path):
    f = tmp_path / "n.txt"; f.write_text("Lan\nLan\nlán\n", encoding="utf-8")
    data = json.loads(run("find", "--surname", "Phi", "--target", "6", "--file", str(f), "--json").stdout)
    assert data["checked"] == 1

def test_profile_roundtrip(tmp_path):
    import os
    env = dict(os.environ, FSNAME_HOME=str(tmp_path))
    run("profile", "set", "--surname", "Phi", "--culture", "vi", "--target", "6", env=env)
    got = json.loads(run("profile", "get", env=env).stdout)
    got.pop("culture_guess")
    assert got == {"surname": "Phi", "culture": "vi", "target": 6}

def test_meanings_cover_1_to_9():
    from fsname import meanings, trait
    m = meanings()
    assert sorted(m) == [str(i) for i in range(1, 10)]
    for v in m.values():
        assert v["uu"] and v["nhuoc"] and v["en"]
    assert "Cân bằng" in trait(6) and trait(6, "en").startswith("Balanced")

def test_meaning_cli_and_score_trait():
    r = run("meaning", "6", "--lang", "en")
    assert r.returncode == 0 and "Balanced" in r.stdout
    out = json.loads(run("score", "Phi Lan", "--json").stdout)[0]
    assert out["number"] == 6 and "Cân bằng" in out["trait"]

def test_find_json_has_target_trait():
    d = json.loads(run("find", "--surname", "Phi", "--target", "6", "--seeds", "--json").stdout)
    assert "Cân bằng" in d["target_trait"]


# ---------- v0.4: sources, middle name, filters ----------
import io, os, zipfile

SRC = [sys.executable, str(ROOT / "scripts" / "sources.py")]


def _env(tmp_path):
    return dict(os.environ, FSNAME_HOME=str(tmp_path))


def test_nsw_convert_and_find(tmp_path):
    csvf = tmp_path / "nsw.csv"
    csvf.write_text("Rank,Name,Number,Gender,Year\n"
                    "1,OLIVIA,500,Female,2023\n2,LAN,40,Female,2023\n3,OLIVER,600,Male,2023\n"
                    "4,LAN,30,Female,2024\n5,MARY,900,Female,1960\n", encoding="utf-8")
    env = _env(tmp_path)
    r = subprocess.run(SRC + ["convert", "nsw", str(csvf)], capture_output=True, text=True, env=env)
    assert r.returncode == 0, r.stderr
    tsv = (tmp_path / "cache" / "names_en_nsw.tsv").read_text(encoding="utf-8")
    assert "Lan\tf\t\t\t\tNSW BDM\t70" in tsv          # summed across years
    assert "Mary" not in tsv                              # before 2000 dropped
    d = json.loads(run("find", "--surname", "Phi", "--target", "6", "--culture", "en",
                       "--gender", "f", "--cache", "--only-matches", "--json", env=env).stdout)
    lan = [x for x in d["results"] if x["given"] == "Lan"]
    assert lan and "NSW BDM" in lan[0]["source"]          # bundled SSA / Wikidata lists may add more


def test_ssa_convert(tmp_path):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("yob2020.txt", "Emma,F,15000\nLiam,M,19000\nZyx,F,5\n")
        z.writestr("yob1990.txt", "Jessica,F,46000\n")
    zf = tmp_path / "names.zip"; zf.write_bytes(buf.getvalue())
    r = subprocess.run(SRC + ["convert", "ssa", str(zf)], capture_output=True, text=True, env=_env(tmp_path))
    assert r.returncode == 0, r.stderr
    tsv = (tmp_path / "cache" / "names_en_ssa.tsv").read_text(encoding="utf-8")
    assert "Emma\tf" in tsv and "Liam\tm" in tsv and "Zyx" not in tsv and "Jessica" not in tsv


def test_save_btn_and_status(tmp_path):
    f = tmp_path / "b.tsv"
    f.write_text("name\tgender\toriginal\tmeaning\nLan\tf\t蘭\torchid\n", encoding="utf-8")
    env = _env(tmp_path)
    subprocess.run(SRC + ["save", "vi", "btn", str(f)], check=True, capture_output=True, env=env)
    st = json.loads(subprocess.run(SRC + ["status"], capture_output=True, text=True, env=env).stdout)
    assert st[0]["file"] == "names_vi_btn.tsv" and st[0]["rows"] == 1


def test_middle_name_changes_requirement():
    d = json.loads(run("need", "--surname", "Phi", "--middle", "Ngọc", "--target", "6", "--json").stdout)
    assert d["surname_number"] == 6 and d["fixed_part"] == "Phi Ngọc"
    assert d["given_name_must_be"] == [reduce(6 - reduce(raw_sum("Phi Ngoc")) + 9) or 9]
    r = json.loads(run("find", "--surname", "Phi", "--middle", "Ngọc", "--target", "6",
                       "--seeds", "--words", "1", "--only-matches", "--json").stdout)
    assert all(x["full_name"].startswith("Phi Ngọc ") and x["number"] == 6 for x in r["results"])


def test_hard_filters():
    d = json.loads(run("find", "--surname", "Phi", "--target", "6", "--seeds", "--gender", "f",
                       "--max-letters", "4", "--avoid-start", "h", "--json").stdout)
    assert d["results"]
    for x in d["results"]:
        assert len(normalise(x["given"]).replace(" ", "")) <= 4
        assert not normalise(x["given"]).startswith("h")


def test_profile_extra_prefs(tmp_path):
    env = _env(tmp_path)
    run("profile", "set", "--surname", "Phi", "--middle", "Ngọc", "--set", "style=modern",
        "--set", "bilingual=yes", env=env)
    got = json.loads(run("profile", "get", env=env).stdout)
    assert got["middle"] == "Ngọc" and got["style"] == "modern" and got["bilingual"] == "yes"


# ---------- v0.5: Thai, Indonesian, Malay + GitHub sources ----------
import pytest


def test_seeds_new_cultures():
    for c in ["th", "id"]:
        d = json.loads(run("find", "--surname", "", "--target", "6", "--culture", c,
                           "--seeds", "--json").stdout)
        assert d["checked"] >= 20, c


def test_malay_patronymic_suffix():
    d = json.loads(run("need", "--suffix", "binti Ahmad", "--target", "6", "--json").stdout)
    assert d["fixed_part"] == "binti Ahmad"
    r = json.loads(run("find", "--culture", "id", "--suffix", "binti Ahmad", "--target", "6",
                       "--gender", "f", "--seeds", "--only-matches", "--json").stdout)
    for x in r["results"]:
        assert x["full_name"].endswith(" binti Ahmad") and x["number"] == 6
        assert reduce(raw_sum(x["full_name"])) == 6


def test_given_first_display_for_thai():
    r = json.loads(run("find", "--culture", "th", "--surname", "Srisuk", "--target", "6",
                       "--seeds", "--json").stdout)
    assert all(x["full_name"].endswith(" Srisuk") for x in r["results"])


def test_no_fixed_part_needs_target_itself():
    d = json.loads(run("need", "--target", "4", "--json").stdout)
    assert d["given_name_must_be"] == [4]


def test_han_characters_rejected_with_message():
    r = run("score", "张欣怡")
    assert r.returncode != 0 and "pinyin" in (r.stderr + r.stdout)


def test_thai_script_scored_via_romanisation():
    pytest.importorskip("pythainlp")
    from fsname import normalise
    assert normalise("อุบล") in ("ubon", "upn")   # accurate engine -> ubon; rough fallback -> upn


def test_vi_namedb_builder(tmp_path, monkeypatch):
    monkeypatch.setenv("FSNAME_HOME", str(tmp_path))
    import importlib, sources
    importlib.reload(sources)
    p = sources.build_vi_namedb({"girl.txt": "Phương Chi\nAn Bình\n".encode(),
                                 "boy.txt": "Minh Khôi\n".encode()})
    rows = p.read_text(encoding="utf-8").splitlines()
    assert rows[1].startswith("Phương Chi\tf") and any(r.startswith("Minh Khôi\tm") for r in rows)


def test_zh_names_builder(tmp_path, monkeypatch):
    monkeypatch.setenv("FSNAME_HOME", str(tmp_path))
    import importlib, sources
    importlib.reload(sources)
    given = "character,pinyin\n欣,xin1\n怡,yi2\n伟,wei3\n婷,ting2\n".encode()
    top1000 = "name,n.male,n.female\n伟,2825007,454481\n欣怡,100,9000\n".encode()
    top100 = ("top100,name.m.2000,n.m.2000,name.f.2000,n.f.2000\n1,伟,500,婷,700\n").encode()
    p = sources.build_zh_names(top1000, top100, given)
    txt = p.read_text(encoding="utf-8")
    assert "Xinyi\tf\t欣怡" in txt and "Wei\tm\t伟" in txt and "Ting\tf\t婷" in txt


# ---------- v0.6: culture guess from the profile ----------
from fsname import guess_culture

def _top(profile):
    g = guess_culture(profile)
    return (g[0]["culture"], g[0]["confidence"]) if g else (None, None)

def test_guess_vietnamese_from_surname_and_middle():
    c, conf = _top({"surname": "Phi", "middle": "Ngọc"})
    assert c == "vi" and conf == "high"

def test_guess_uses_script_and_patronymic():
    assert _top({"surname": "ศรีสุข"})[0] == "th"
    assert _top({"surname": "张"})[0] == "zh"
    assert _top({"suffix": "binti Ahmad"})[0] == "id"
    assert _top({"surname": "Siregar"})[0] == "id"
    assert _top({"surname": "Suksawat", "region": "TH"})[0] == "th"

def test_ambiguous_surname_is_not_confident():
    # Tan: Hokkien Chinese (SG/MY) or Vietnamese Tan (Tân) -> must not be 'high'
    assert _top({"surname": "Ho"})[1] != "high"
    assert _top({"surname": "Lam"})[1] != "high"

def test_saved_culture_does_not_override_name_evidence():
    # old saved choice 'th' for Phi: the guess must still say Vietnamese
    g = guess_culture({"surname": "Phi", "culture": "th"})
    assert g[0]["culture"] == "vi"

def test_empty_profile_gives_no_guess():
    assert guess_culture({}) == []

def test_profile_get_includes_guess(tmp_path):
    import os
    env = {**os.environ, "FSNAME_HOME": str(tmp_path)}
    assert run("profile", "set", "--surname", "Phi", "--middle", "Ngọc", env=env).returncode == 0
    data = json.loads(run("profile", "get", env=env).stdout)
    assert data["culture_guess"][0]["culture"] == "vi"
    saved = json.loads((tmp_path / "profile.json").read_text(encoding="utf-8"))
    assert "culture_guess" not in saved   # computed, never stored


# ---------- v0.6: bundled name lists (no download, no install) ----------
def test_bundled_lists_used_with_empty_cache(tmp_path):
    import os
    env = {**os.environ, "FSNAME_HOME": str(tmp_path)}      # brand-new user: nothing downloaded
    for culture, at_least in [("vi", 3000), ("zh", 14000), ("th", 9000), ("id", 2900), ("en", 30000)]:
        r = run("find", "--surname", "Phi", "--target", "6", "--culture", culture,
                "--gender", "f", "--cache", "--json", env=env)
        assert r.returncode == 0, r.stderr
        assert json.loads(r.stdout)["checked"] > at_least / 3, culture   # girls only

def test_bundled_files_stay_under_directory_limit():
    files = list((ROOT / "data" / "names").glob("*.tsv"))
    assert len(files) >= 9
    assert all(f.stat().st_size < 256 * 1024 for f in files)

def test_downloaded_copy_replaces_bundled(tmp_path):
    import os
    sys.path.insert(0, str(ROOT / "scripts"))
    import importlib, sources
    os.environ["FSNAME_HOME"] = str(tmp_path)
    try:
        importlib.reload(sources)
        (tmp_path / "cache").mkdir()
        (tmp_path / "cache" / "names_vi_vi-namedb.tsv").write_text("name\tgender\nLan\tf\n", encoding="utf-8")
        files = sources.all_list_files("vi")
        assert [f.name for f in files] == ["names_vi_vi-namedb.tsv"] and files[0].parent == tmp_path / "cache"
    finally:
        del os.environ["FSNAME_HOME"]
