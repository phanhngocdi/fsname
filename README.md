# Feng Shui Name Finder (fsname)

Find baby names whose name number matches the number you want. fsname scores a full name with the Pythagorean letter table (A J S = 1 … I R = 9), reduces it to one digit from 1 to 9, and explains the personality type of that number. It then searches real name lists in five cultures for given names that make the whole name (surname, optional middle name and given name) land on your target number.

Supported cultures: **English, Chinese, Vietnamese, Thai and Indonesian.**

## Install

**Claude Code** (v2.1.275 or later)

```
/plugin install fsname --marketplace phanhngocdi/fsname
```

Or in two steps: `/plugin marketplace add phanhngocdi/fsname`, then `/plugin install fsname@fengshui-names`.

Claude Code needs Python 3 on your computer. On Windows, the plugin runs Python through PowerShell, because Git Bash can't start the Microsoft Store Python.

**No Python? Use the lite edition.** `directory/fsname-lite` has the same commands (`/fsname-lite:discover` and so on) with pre-scored name lists and no scripts. It's the edition submitted to the Claude directory:

```
/plugin install fsname-lite --marketplace phanhngocdi/fsname
```

Rebuild it after changing the full lists with `python3 tools/make_lite.py . directory/fsname-lite '{"en":12000,"zh":7000,"vi":4000,"th":4500,"id":4000}'` and `python3 tools/make_lite_docs.py . directory/fsname-lite`. Then run `python3 tools/check_lite.py directory/fsname-lite` before pushing: it looks for the text the directory review flags (install commands, web addresses, variables, options, and names that read as shell commands or package managers) and must print `clean`.

**claude.ai and Cowork**

Download the release zip and add it under **Customize → Plugins → Add → Upload plugin**. Nothing needs installing: Claude runs the scripts in its own sandbox, and all name lists are bundled. Code execution must be turned on.

## Commands

| Command | What it does |
|---|---|
| `/fsname:discover` | Asks for the surname (and middle name), guesses the culture and asks you to confirm it, asks gender, target number and style, then searches and ranks matching names |
| `/fsname:score Phi Ngọc Lan` | Scores one or more full names |
| `/fsname:meaning 6` | Explains a number (or a name's number) in Vietnamese or English |
| `/fsname:find` | Scores a list of given names you supply against your surname |

`/fsname:discover` accepts `--surname`, `--middle`, `--suffix "binti Ahmad"`, `--target 1-9`, `--culture en|zh|vi|th|id`, `--gender f|m` and `--count`.

## How it works

- Every number comes from `scripts/fsname.py`. Claude never adds up letters itself.
- Vietnamese accents are removed before scoring (Ngọc → Ngoc). Thai script is romanised. Chinese names are scored in pinyin; Hán-Việt spelling is available for the built-in seed names.
- The culture guess uses only what you type or save (surname, middle name, script, accents, country, language). It always asks you to confirm.
- Your answers are saved on your own computer in `~/.fsname/profile.json` (in claude.ai, in the session sandbox).

## Name lists (bundled)

| Culture | Lists | Names |
|---|---|---|
| English | US Social Security 2000–2025, NSW Births Deaths & Marriages since 2000, Wikidata | about 34,000 |
| Chinese | ChineseNames 1930–2008, Chinese-Names-Corpus | about 14,900 |
| Vietnamese | vietnamese-namedb | 3,141 |
| Thai | PyThaiNLP name corpus (romanised) | 9,913 |
| Indonesian | Wikidata | 2,981 |

Sources, authors and licences are listed in `data/names/SOURCES.md`.

The personality types for numbers 1 to 9 (`data/meanings_vi.json`) are original summaries of traditional Vietnamese name numerology, inspired by class notes from Huỳnh Mai's group.

## What the plugin downloads or sends

- **Nothing, by default.** The scripts read the bundled files and your local profile.
- **Only if you ask for a refresh**, `scripts/sources.py fetch <source>` downloads from: raw.githubusercontent.com (vietnamese-namedb, ChineseNames, Chinese-Names-Corpus), www.unicode.org (Unihan), data.nsw.gov.au, www.ssa.gov and qlever.cs.uni-freiburg.de (Wikidata queries). The Thai refresh needs `pip install pythainlp onnxruntime`, and the plugin asks before installing anything.
- **During `/fsname:discover`**, Claude may use its own web search and read Behind the Name list pages (behindthename.com) for name meanings and current trends. The scripts never send your surname anywhere.

## Limits

- Name numerology is a tradition, not science. Use the results as inspiration.
- Thai numerology traditionally uses Thai letter values and the weekday of birth; this tool scores the Latin spelling only.
- The Indonesian list and part of the English list come from notable people on Wikidata, so they lean toward older names.
- Meanings from web pages vary in quality; check them before choosing a name.

## Development

```
python3 -m pytest tests
claude plugin validate --strict .
python3 scripts/sources.py bundle   # rebuild data/names from downloaded lists
```

## Licence

GPL-3.0-or-later (see `LICENSE`). The bundled ChineseNames data is GPL-3.0; the other lists are MIT, Apache-2.0, CC0, CC BY or public domain, all compatible.
