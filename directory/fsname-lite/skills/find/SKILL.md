---
name: find
description: Check which given names, combined with a surname (and optional middle name), reduce to a target name number. Use when the user gives candidate names and a target, e.g. which of Lan, Mai, Anh make 6 with surname Phi.
argument-hint: "--surname Phi [--middle Ngọc] --target 6 [names...]"
allowed-tools: Read, Grep, Glob
---
Request: $ARGUMENTS

1. Read `rules.md` in this skill's folder.
2. Work out the fixed part's number (surname + middle name, if any), writing the letter-by-letter working. Then read the needed given-name number from the table in section 5 of `rules.md`, and say it in one line, e.g. "Phi = 6, so the given name must be 9."
3. If the user gave no names, ask whether to suggest some, and if yes, use the discover skill's lists (`skills/discover/names/` in this plugin) instead of inventing names.
4. For each candidate, find its number: Grep the discover lists for the exact name at the start of a line (the file name gives the number), or work it out letter by letter.
5. List the matches first, then the names that miss with their number, then the hit count. Show the target number's short trait once at the top (from `skills/meaning/meanings.md`).
