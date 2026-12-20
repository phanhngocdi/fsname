---
name: discover
description: Discover given names that hit a target feng shui name number for the user's surname (and optional middle name), for English, Chinese, Vietnamese, Thai or Indonesian names, from pre-scored name lists, then rank them against what the user wants (gender, style, popularity, meaning, works in two languages). Use when the user wants name ideas or suggestions that match a number.
argument-hint: "[surname] [middle name] [target 1-9] [culture en|zh|vi|th|id] [girl|boy] [how many]"
allowed-tools: Read, Grep, Glob
---
Files in this skill's folder:
- `rules.md`: the letter table, the reduce rule, and the table of which given-name number hits each target.
- `surnames.md`: common surnames with their number and the culture they usually belong to.
- `meanings.md`: what each number 1-9 means.
- `names/<culture>/<girl|boy>-<n>.md`: given names already scored. Each file holds only names whose number is n. Cultures: `en` English, `zh` Chinese (pinyin + characters), `vi` Vietnamese, `th` Thai (Latin spelling + Thai script), `id` Indonesian.

Questions: use AskUserQuestion when it's available. Where it isn't (Claude chat on the web, desktop or phone, or Cowork), ask the same question in your reply as a short numbered list with the same options, then stop and wait for the answer. Ask only what you don't already know from the request or the conversation.

## 1. The fixed part first
Everything except the given name is fixed and drives the result, so settle it first.
- Ask for the family name if it's missing. Ask whether a fixed middle name will be used (Vietnamese tên đệm such as Thị or Ngọc; or none). For Indonesian families that add bin/binti + the father's name on documents, ask whether it counts.
- Chinese: the surname must be in the same spelling as the given names (pinyin, Hán-Việt, or Hokkien/Cantonese such as Tan, Lim, Wong).
- Work out the fixed part's number: look the surname up in `surnames.md`, and work out anything else letter by letter with `rules.md`, showing the working.

## 2. Guess the culture, then confirm it (always its own question)
Skip this only if the request already names the culture.
1. Guess from what you know, never from the person's appearance or anything not said: the culture column in `surnames.md`; the script or accents they type (Vietnamese marks such as ơ ư đ ạ ả; Chinese characters; Thai script); a long Thai-style surname (such as -wong, -sakul, -chai, -porn); bin/binti; the language they write in; and the country they mention living in.
2. Ask ONE question on its own, header "Culture": "This looks like a <culture> name because <reasons in plain words>. Is that right?" Options: your best guess (marked Recommended only if the signals clearly agree), "<best guess> + English (works in both)" when they live in an English-speaking country, a second guess if there is one, and Other. If the signals are weak, say "I'm not sure" and recommend nothing.
3. Only after the answer, go on.

## 3. The rest
Ask in one go, only what's missing:
- Gender: girl or boy.
- Target number 1-9: offer four options with their short trait from `meanings.md` (for example 6 Cân bằng / Balanced, 2 Tế nhị / Diplomat, 7 Nội tâm, 1 Lãnh đạo / Leader), and show the chosen number's meaning in two lines so they can confirm it.
- Style and popularity: traditional, modern, popular, uncommon. Optional: meaning themes, short names, works in two languages.
- Chinese: lists use pinyin with the most common characters. Offer other characters with the same sound if the person likes a name.
- Thai: say once that traditional Thai numerology (เลขศาสตร์) uses Thai letter values and the birth weekday, which this plugin doesn't apply; scores here use the Latin spelling.
- Indonesian: the score follows the exact spelling on the birth certificate (old spellings oe/dj/tj vs u/j/c change the number).

## 4. Read the matching list
1. From the table in section 5 of `rules.md`, read the given-name number g for the fixed part's number and the target. Say it in one line: "Phi = 6, so the given name must be 9."
2. Read `names/<culture>/<girl|boy>-<g>.md`. For "works in both", also read the English file for the same g and favour names that are easy in both languages.
3. Every name in that file already hits the target. Don't work out or change their numbers. If you suggest a name that isn't in the file, work it out letter by letter first and include it only if it matches.

## 5. Rank and answer
- Pick the best names (15 unless the request asks for another number) for the person's wishes: style, popularity (lists are ordered most common first where counts exist; the Thai list is ordered shortest first, not by popularity), meaning, how it flows with the surname and middle name, and ease in both languages if asked.
- Don't invent meanings. Use the meaning given in the list; otherwise write "meaning not in the list" or give a well-known meaning and say it's general knowledge.
- Answer with one line ("<fixed part> = X, so the given name must be Y. N names in the list match.") and a table: Full name | Original script | Meaning | Why it fits (8 words or fewer).
- Offer: `/fsname-lite:meaning <n>`, more names, or a different target.
- This is traditional name numerology for reflection, not a prediction.
