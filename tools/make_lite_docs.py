import json, sys
from pathlib import Path
REPO = Path(sys.argv[1]); OUT = Path(sys.argv[2])
sys.path.insert(0, str(REPO / "scripts"))
import fsname as F
from check_lite import RISKY_WORDS   # Su, Du etc. read as shell commands to the directory review

# letter table
cols = []
for v in range(1, 10):
    letters = [chr(ord('a') + i) for i in range(26) if (i % 9) + 1 == v]
    cols.append((v, " ".join(l.upper() for l in letters)))
letter_tbl = "| Number | Letters |\n|---|---|\n" + "\n".join(f"| {v} | {l} |" for v, l in cols)
need = "| Fixed part number ↓ / Target → | " + " | ".join(str(t) for t in range(1, 10)) + " |\n|" + "---|" * 10 + "\n"
for fx in range(1, 10):
    need += f"| **{fx}** | " + " | ".join(str(((t - fx - 1) % 9) + 1) for t in range(1, 10)) + " |\n"

RULES = f"""# How a name number is worked out

This is the same rule the full fsname plugin uses (Pythagorean letter values, as used in Vietnamese name numerology).

## 1. Clean the spelling
- Remove every accent and tone mark: Ngọc → NGOC, Hương → HUONG, Đức → DUC (Đ/đ becomes D).
- Thai or Chinese characters: use the Latin spelling the person will actually use on documents (pinyin, Hán-Việt or RTGS). The spelling changes the number.
- Ignore spaces, hyphens and apostrophes. Every letter counts, including the surname and any middle name.

## 2. Letter values
{letter_tbl}

## 3. Add and reduce
Add the values of all letters. If the total is 10 or more, add its digits together, and repeat until one digit (1–9) is left.

Worked example, PHI LAN: P7 + H8 + I9 + L3 + A1 + N5 = 33 → 3 + 3 = **6**.

Always write the working letter by letter, like the example, so the person can check it. If you have a code tool, you may use it to double-check the sum.

## 4. Fast path for given names
Every name in the discover skill's lists is already scored: the file a name sits in (`names/<culture>/<girl|boy>-<n>.md`) gives its number. The number of a full name is the number of its parts added and reduced, so you only need to work out the parts that aren't in a list.

## 5. Which given-name number hits the target
Work out the number of the fixed part (surname + middle name + any suffix), then read the given-name number from this table.

{need}
Example: surname Phi = 6 (P7 + H8 + I9 = 24 → 6). For target 6, the given name must be **9**.
"""
for s in ["score", "find", "discover"]:
    d = OUT / "skills" / s; d.mkdir(parents=True, exist_ok=True)
    (d / "rules.md").write_text(RULES, encoding="utf-8")

# surnames
EN = "smith johnson williams brown jones garcia miller davis wilson anderson taylor thomas moore martin jackson thompson white harris clark lewis robinson walker young allen king wright scott hill green adams baker nelson carter mitchell roberts turner phillips campbell parker evans edwards collins stewart morris murphy cook rogers morgan cooper peterson reed bailey bell kelly howard ward cox richardson wood watson brooks bennett gray hughes price sanders myers long ross foster".split()
cult = {}
for s in F.VI_SURNAMES: cult.setdefault(s, []).append("Vietnamese")
for s in F.ZH_SURNAMES: cult.setdefault(s, []).append("Chinese")
for s in F.ID_SURNAMES: cult.setdefault(s, []).append("Indonesian")
for s in EN: cult.setdefault(s, []).append("English")
VI_DISPLAY = {"nguyen":"Nguyễn","tran":"Trần","le":"Lê","pham":"Phạm","hoang":"Hoàng","huynh":"Huỳnh","phan":"Phan","vu":"Vũ","vo":"Võ","dang":"Đặng","bui":"Bùi","do":"Đỗ","ho":"Hồ","ngo":"Ngô","duong":"Dương","ly":"Lý","phi":"Phi","dinh":"Đinh","doan":"Đoàn","trinh":"Trịnh","truong":"Trương","mai":"Mai","cao":"Cao","luu":"Lưu","ha":"Hà","ta":"Tạ","chau":"Châu","quach":"Quách","thai":"Thái","la":"La","kieu":"Kiều","trieu":"Triệu","tong":"Tống","luong":"Lương","lam":"Lâm","tang":"Tăng","vuong":"Vương","giang":"Giang","nghiem":"Nghiêm","khuc":"Khúc","lai":"Lại","ton":"Tôn"}
lines = ["# Common surnames and their numbers", "",
 "Use this before working a surname out by hand. The culture column is a hint for guessing the family's culture: always confirm it with the person. Some short surnames are left out on purpose; work any surname that isn't here out letter by letter with `rules.md`.", "",
 "| Surname | Number | Usually |", "|---|---|---|"]
for s in sorted(c for c in cult if c not in RISKY_WORDS):
    disp = VI_DISPLAY.get(s, s.capitalize())
    lines.append(f"| {disp} | {F.reduce(F.raw_sum(s))} | {', '.join(cult[s])} |")
# The directory review flagged these tables twice ("shell command, variable, or
# character code") without naming a word, so the lite edition ships without them:
# Claude works any surname out letter by letter with rules.md instead.
WRITE_SURNAMES = False
if WRITE_SURNAMES:
    (OUT / "skills/discover/surnames.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (OUT / "skills/score/surnames.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

# meanings
m = json.loads((REPO / "data/meanings_vi.json").read_text(encoding="utf-8"))
L = ["# What each name number means", "", m["source"], "",
     "This is traditional name numerology for reflection, not a prediction.", ""]
for n in map(str, range(1, 10)):
    x = m["numbers"][n]
    L += [f"## {n} · {x['nhom']} · {x['en_label']}", "",
          f"- **Âm dương:** {x['am_duong']} ({x['huong']})",
          f"- **Ưu điểm:** {x['uu']}",
          f"- **Cần lưu ý:** {x['nhuoc']}",
          f"- **English:** {x['en']}", ""]
for s in ["meaning", "discover"]:
    (OUT / "skills" / s / "meanings.md").parent.mkdir(parents=True, exist_ok=True)
    (OUT / "skills" / s / "meanings.md").write_text("\n".join(L), encoding="utf-8")
print("ok")
