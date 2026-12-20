---
name: score
description: Score one or more full names with the feng shui / Pythagorean name number (1-9). Use when the user asks what number a name gives.
argument-hint: "<full name> [more names...]"
allowed-tools: Read, Grep, Glob
---
Score the names in the request.

1. Read `rules.md` in this skill's folder. It has the letter table and the reduce rule.
2. For each name, split it into parts (surname, middle, given):
   - A surname may be in `surnames.md` (this folder): take its number from there.
   - A given name may already be scored in the discover skill's lists (`skills/discover/names/<culture>/<girl|boy>-<n>.md` in this plugin): Grep for the exact name at the start of a line; the file name gives its number.
   - Work out any other part by hand with the letter table, writing every letter's value.
3. Add the part numbers and reduce to one digit.
4. Show a table: Name | Working | Number | Trait (the short label from `skills/meaning/meanings.md`). Show the letter-by-letter working for any part you worked out by hand, so the person can check it.
5. Offer `/fsname-lite:meaning <number>` for the full meaning.
