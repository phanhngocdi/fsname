---
name: meaning
description: Explain the personality type of a name number 1-9, or of a person's name, in Vietnamese or English, using traditional Vietnamese name numerology (summaries inspired by Huỳnh Mai's class notes). Use when the user asks what a number or name means.
argument-hint: "<number 1-9 | full name> [--lang vi|en]"
allowed-tools: Read, Grep, Glob
---
Request: $ARGUMENTS

1. If the request is a name, work out its number first with `skills/score/rules.md` in this plugin, showing the letter-by-letter working.
2. Read the number's section in `meanings.md` (this folder). Reply in Vietnamese if the user writes Vietnamese, otherwise in English; give both if asked.
3. Present: number · group (âm/dương, introvert/extrovert) · strengths · things to watch.
4. End with one line: this is traditional name numerology for reflection, not a prediction.
