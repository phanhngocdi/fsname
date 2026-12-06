---
name: score
description: Score one or more full names with the feng shui / Pythagorean name number. Use when the user asks what number a name gives.
argument-hint: "<full name> [more names...]"
allowed-tools: Bash(python3:*), Bash(python:*), PowerShell(python3:*), PowerShell(python:*)
---
Running the scripts (never calculate a number by hand):
- Claude Code on macOS/Linux: the Bash tool with `python3`.
- Claude Code on Windows: the PowerShell tool with `python`, e.g. `python "<plugin>/scripts/fsname.py" score "Phi Lan"`. Git Bash usually can't start the Microsoft Store Python ("Permission denied").
- claude.ai chat or Cowork: your code-execution sandbox with `python3`. Nothing needs installing. If `${CLAUDE_PLUGIN_ROOT}` is empty, the plugin folder is two levels above this SKILL.md (it holds `scripts/` and `data/`); if you can't tell, run `find / -name fsname.py -path "*scripts*" 2>/dev/null`.
- If you can't run code at all, say the plugin needs code execution (claude.ai: Settings > Capabilities) and stop.
Run one script call per command, with no `;`, `&&`, pipes or `echo`, so no approval prompt is needed.
Score these names: $ARGUMENTS

1. Run: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/fsname.py" score "<name 1>" "<name 2>" ...`
   (quote each full name; if CLAUDE_PLUGIN_ROOT is empty, find scripts/fsname.py in this plugin's folder)
2. Show the script output as a table: Name | Sum | Number | Tính cách (trait).
4. Offer `/fsname:meaning <number>` for the full meaning.
3. Never calculate by hand - always use the script result.
