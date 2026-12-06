---
name: meaning
description: Explain the personality type of a name number 1-9, or of a person's name, in Vietnamese or English, using traditional Vietnamese name numerology (summaries inspired by Huỳnh Mai's class notes). Use when the user asks what a number or name means.
argument-hint: "<number 1-9 | full name> [--lang vi|en]"
allowed-tools: Bash(python3:*), Bash(python:*), PowerShell(python3:*), PowerShell(python:*)
---
Running the scripts (never calculate a number by hand):
- Claude Code on macOS/Linux: the Bash tool with `python3`.
- Claude Code on Windows: the PowerShell tool with `python`, e.g. `python "<plugin>/scripts/fsname.py" score "Phi Lan"`. Git Bash usually can't start the Microsoft Store Python ("Permission denied").
- claude.ai chat or Cowork: your code-execution sandbox with `python3`. Nothing needs installing. If `${CLAUDE_PLUGIN_ROOT}` is empty, the plugin folder is two levels above this SKILL.md (it holds `scripts/` and `data/`); if you can't tell, run `find / -name fsname.py -path "*scripts*" 2>/dev/null`.
- If you can't run code at all, say the plugin needs code execution (claude.ai: Settings > Capabilities) and stop.
Run one script call per command, with no `;`, `&&`, pipes or `echo`, so no approval prompt is needed.
Request: $ARGUMENTS

ENGINE = `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/fsname.py"` (if empty, locate scripts/fsname.py in this plugin).

1. If the request is a name, first run `ENGINE score "<name>" --json` to get its number. Never calculate by hand.
2. Run `ENGINE meaning <number> --lang <vi|en>` (reply language: vi if the user writes Vietnamese, else en; show both if asked).
3. Present: Number · nhóm (âm/dương, hướng nội/ngoại) · Ưu điểm · Cần lưu ý. Keep the source wording; words marked [?] were unclear in the original handwriting – say so if they matter.
4. One line reminding: this is traditional name numerology for reflection, not a prediction.
