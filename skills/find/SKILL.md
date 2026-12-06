---
name: find
description: Find given names that, combined with a surname, reduce to a target name number. Use when the user wants names that hit a number, e.g. girl names with surname Phi that make 6.
argument-hint: "--surname Phi --target 6 [names... | --file names.txt]"
allowed-tools: Bash(python3:*), Bash(python:*), PowerShell(python3:*), PowerShell(python:*)
---
Running the scripts (never calculate a number by hand):
- Claude Code on macOS/Linux: the Bash tool with `python3`.
- Claude Code on Windows: the PowerShell tool with `python`, e.g. `python "<plugin>/scripts/fsname.py" score "Phi Lan"`. Git Bash usually can't start the Microsoft Store Python ("Permission denied").
- claude.ai chat or Cowork: your code-execution sandbox with `python3`. Nothing needs installing. If `${CLAUDE_PLUGIN_ROOT}` is empty, the plugin folder is two levels above this SKILL.md (it holds `scripts/` and `data/`); if you can't tell, run `find / -name fsname.py -path "*scripts*" 2>/dev/null`.
- If you can't run code at all, say the plugin needs code execution (claude.ai: Settings > Capabilities) and stop.
Run one script call per command, with no `;`, `&&`, pipes or `echo`, so no approval prompt is needed.
Request: $ARGUMENTS

1. Work out surname, target and candidate given names. If no names are given, suggest 20 suitable names that fit what the user asked for (e.g. Vietnamese girl names) and use those.
2. Run: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/fsname.py" find --surname "<surname>" --target <n> "<name 1>" "<name 2>" ...`
   (or `--file <path>` for a list file; if CLAUDE_PLUGIN_ROOT is empty, find scripts/fsname.py in this plugin's folder)
3. List only the MATCH rows first, then the hit count. Show the target number's trait once at the top (from the output). Never calculate by hand.
