---
name: discover
description: Discover given names that hit a target feng shui name number for the user's surname (and optional middle name), for English, Chinese, Vietnamese, Thai or Indonesian names, using name datasets (vietnamese-namedb, ChineseNames, PyThaiNLP, NSW BDM, US SSA), Behind the Name pages, bundled lists and web search, then rank them against the user's profile (culture, gender, style, popularity, themes, bilingual). Use when the user wants name ideas or suggestions that match a number.
argument-hint: "[--surname Phi] [--middle Ngọc] [--suffix 'binti Ahmad'] [--target 6] [--culture en|zh|vi|th|id] [--gender f|m] [--count 15]"
allowed-tools: Bash(python3:*), Bash(python:*), PowerShell(python3:*), PowerShell(python:*), WebSearch, WebFetch, AskUserQuestion, Write, Read
---
Running the scripts (never calculate a number by hand):
- Claude Code on macOS/Linux: the Bash tool with `python3`.
- Claude Code on Windows: the PowerShell tool with `python`, e.g. `python "<plugin>/scripts/fsname.py" score "Phi Lan"`. Git Bash usually can't start the Microsoft Store Python ("Permission denied").
- claude.ai chat or Cowork: your code-execution sandbox with `python3`. Nothing needs installing. If `${CLAUDE_PLUGIN_ROOT}` is empty, the plugin folder is two levels above this SKILL.md (it holds `scripts/` and `data/`); if you can't tell, run `find / -name fsname.py -path "*scripts*" 2>/dev/null`.
- If you can't run code at all, say the plugin needs code execution (claude.ai: Settings > Capabilities) and stop.
Run one script call per command, with no `;`, `&&`, pipes or `echo`, so no approval prompt is needed.
Questions: use AskUserQuestion when it's available. Where it isn't (claude.ai chat, Cowork), ask the same question in your reply as a short numbered list with the same options, then stop and wait for the answer. Never skip the culture confirmation in step 2.
Request: $ARGUMENTS

ENGINE  = `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/fsname.py"`
SOURCES = `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/sources.py"`
(If CLAUDE_PLUGIN_ROOT is empty, locate the scripts/ folder inside this plugin.)
Never calculate any number by hand. Every score comes from ENGINE.

## 1. Surname / fixed part first (always)
Everything except the given name is "fixed" and drives every score, so settle it first.
Name structure by culture (the score ignores order; order is only for display):
| Culture | Structure | Ask for |
|---|---|---|
| vi Vietnamese | Họ + tên đệm + tên | surname, optional middle (tên đệm) |
| zh Chinese | Surname + given | surname in the SAME spelling system as the given names (pinyin, Hán-Việt, or Hokkien/Cantonese e.g. Tan, Lim, Wong) |
| th Thai | Given + surname | surname in the Latin spelling used on documents; Thai script is romanised automatically |
| id Indonesian | Often given name(s) only; family name optional | surname if the family uses one (Batak/Manado/Chinese-Indonesian etc.); some Muslim families add bin/binti + father's name (pass as --suffix if it counts) |
| en English | Given + surname | surname |
1. Take `--surname` from the arguments; else load `ENGINE profile get`.
2. If still unknown, ask with AskUserQuestion: "What is the baby's family name (họ)?" (free text via Other; offer the saved surname as an option if one exists).
3. Also ask whether a fixed middle name (tên đệm) will be used, e.g. Ngọc / Thị / none. Vietnamese full names are họ + tên đệm + tên, and the middle name changes the score.
4. Run `ENGINE need --surname "<s>" [--middle "<m>"] [--suffix "binti <father>"] --target <n>` once the target is known, and show:
   "Phi = 6 (sum 24). With no middle name, the given name must reduce to 9."

## 2. Guess the culture from the profile, then confirm it (always a separate step)
Skip this step only if `--culture` was passed in the arguments.
1. Save what you learned in step 1 so the guess can use it: `ENGINE profile set --surname .. [--middle ..] [--suffix ..]`. If the user mentioned them in the conversation, also save `--set father=.. --set mother=.. --set user_name=.. --set region=<ISO country, e.g. AU> --set language=<language the user writes in, e.g. vi/en>`. Never invent these.
2. Run `ENGINE profile get` and read `culture_guess`: a ranked list of {culture, label, confidence, reasons}. Do not guess the culture yourself; use this list.
3. Ask ONE AskUserQuestion on its own (no other questions in that call), header "Culture":
   - Question: "This looks like a <label> name because <reasons, joined in plain words>. Is that right?" If the list is empty: "Which culture should the name come from?"
   - Options (max 4): the top guess marked "(Recommended)" when confidence is high or medium; "<top guess> + English (works in both)" when the user lives in an English-speaking country (region AU/US/GB/NZ/CA) and the top guess isn't English; the second guess, if any; the rest via "Other".
   - If confidence is "low", don't mark any option Recommended, and say "I'm not sure".
   - If the profile already has a saved `culture` that differs from the top guess, say so in the question, e.g. "Last time you chose Thai, but the surname Phi looks Vietnamese."
4. Save the answer: `ENGINE profile set --culture <c> --set culture_confirmed=yes [--set also_culture=en]`. For "works in both", use the main culture for name lists and scoring, and rank names that are easy in both languages first (step 6).
5. Only after this confirmation, go on to the other questions and to the search.

## 3. The rest of the profile
Inputs: target (1-9), gender (f/m), plus preferences. The culture is already confirmed in step 2.
- If saved values exist, ask one question: "Use saved settings (<summary without culture>)?" Yes / Change.
- Otherwise ask with ONE AskUserQuestion call (max 4 questions, only what's missing):
  - Gender: Girl / Boy.
  - Target number: 4 options with traits from `ENGINE meaning --json` (e.g. 6 Cân bằng, 2 Tế nhị, 7 Nội tâm, 1 Lãnh đạo).
  - Style & popularity (multiSelect): Traditional / Modern / Popular (top 10%) / Uncommon.
- Then one optional follow-up AskUserQuestion (multiSelect): Meaning themes (nature, gems & precious, virtue, light & sky), "Works in both Vietnamese and English", "Max 1 word", "Short (≤5 letters)".
- If Chinese, also ask spelling: Pinyin (main) or Hán-Việt (alt). Datasets carry pinyin and characters; Hán-Việt exists only for bundled seed names, so say so if the user wants Hán-Việt. The Chinese lists keep one set of characters per pinyin spelling (the most common), so if the user likes a name, offer other characters with the same sound and a better meaning.
- If Thai, ask whether to score the formal name or the nickname (chue len); and tell the user once: Thai name numerology (เลขศาสตร์) traditionally uses Thai letter values and the birth weekday (ทักษา), which this tool does not apply — scores here use the Latin spelling.
- If Indonesian, remind once that the score follows the exact spelling on the birth certificate (old spellings oe/dj/tj vs u/j/c change the number).
- Save: `ENGINE profile set --surname .. [--middle ..] --culture .. --gender .. --target .. [--spelling ..] --set style=.. --set themes=.. --set popularity=.. --set bilingual=yes|no`.
- Show the target meaning in 2 lines (`ENGINE meaning <n> --lang vi|en`) so the user confirms the trait they want.

## 4. Get the name lists (cached, download once)
Run `SOURCES status` first. Lists for all five cultures are bundled in the plugin (`bundled: true`): US SSA, NSW and Wikidata (English), ChineseNames and Chinese-Names-Corpus, vietnamese-namedb, PyThaiNLP (Thai) and Wikidata (Indonesian). Don't fetch them unless the user asks for a refresh. If any fetch or web lookup fails (claude.ai and Cowork may block downloads), carry on with the bundled lists and seeds, and say so in one line.
- **English (en):** three lists are bundled: US Social Security baby names 2000-2025 (about 30,000 names with real birth counts), NSW popular baby names since 2000 (real registration counts) and Wikidata given names from English-speaking countries (about 3,800; counts come from notable people, so rank them below SSA and NSW). To refresh the US list, the user downloads https://www.ssa.gov/oact/babynames/names.zip in a browser (ssa.gov refuses scripts), then run `SOURCES convert ssa <file>`.
- **Vietnamese:** `SOURCES fetch vi-namedb` (≈2,600 given names, girl/boy; no popularity counts).
- **Chinese:** `SOURCES fetch zh-names` (top-100 names of 2000-2008 + top-1,000 names 1930-2008 with counts and characters; for current trends also WebSearch the Ministry of Public Security "全国姓名报告" newborn top-10).
- **Thai:** `SOURCES fetch th-names` (≈12,000 Thai names romanised; needs `pip install pythainlp onnxruntime` — if missing, ask the user before installing).
- **Meanings (optional, Indonesian / Vietnamese / Chinese):** the bundled lists have few meanings. If the user cares about meanings and `SOURCES path <culture>` shows no `names_<culture>_btn.tsv`, WebFetch Behind the Name list pages:
  - vi: https://www.behindthename.com/names/gender/<feminine|masculine>/usage/vietnamese (and /2, /3 … while pages exist)
  - zh: https://www.behindthename.com/names/gender/<feminine|masculine>/usage/chinese
  - id: https://www.behindthename.com/names/gender/<feminine|masculine>/usage/indonesian
  Extract every name with gender, original script/characters, short meaning; write `./fsname_btn.tsv` (header: name gender original meaning alt source popularity; source=page URL; leave popularity empty) and run `SOURCES save <culture> btn ./fsname_btn.tsv`.
- **Web search (all cultures, optional):** 1-2 WebSearch queries for current trends (e.g. "tên hay cho bé gái 2026", "popular girl names Australia 2026"); add names to `./fsname_web.tsv` with source=URL.

## 5. Score and hard-filter in one call
`ENGINE find --surname "<s>" [--middle "<m>"] [--suffix "binti <father>"] --target <n> --culture <c> --gender <g> [--spelling alt] --seeds --cache [--file ./fsname_web.tsv] [--popularity top|common|rare] [--max-letters N] [--words N] [--avoid-start k,q] --sort popularity --only-matches --json`

## 6. Rank the matches (your judgment, on the script's matches only)
Score each match against the soft preferences and keep the best `--count` (default 15):
- if the user confirmed two cultures (also_culture), rank names that work in both first.
- style (traditional/modern), meaning themes, bilingual ease (easy to say and spell for English and Vietnamese speakers, no awkward meaning in either language), popularity band, flow with surname + middle name.
- Don't invent meanings: use the meaning from the data; if empty, say "meaning not in source".

## 7. Answer
- One line: "<fixed part> = X → given name must be Y. Checked N names from <sources>, M match."
- Table: Full name | Original | Meaning | Popularity | Why it fits (≤8 words) | Source.
- Offer: save as `fsname_shortlist.csv`, show `/fsname:meaning <n>`, or rerun with different preferences.
- If fewer than 5 matches: relax one filter (popularity or length), say which, and rerun step 5.
