"""Scan the directory edition for text the Claude directory review flags.

The review matches words, not meaning, so this errs on the side of flagging.
Usage: python3 tools/check_lite.py directory/fsname-lite
Exit code 1 if anything is found.

RISKY_WORDS is also used by make_lite.py and make_lite_docs.py to leave such
words out of the generated name lists and surname tables.
"""
import json, re, sys
from pathlib import Path

# Package managers and their settings, shell commands, download words.
# Names that only look like these (Ivy, Maven, Su, Du...) are left out of the lists.
PACKAGE = {"npm", "pnpm", "npx", "yarn", "pip", "pipx", "conda", "brew", "homebrew",
           "apt", "gem", "cargo", "bun", "bunx", "deno", "uv", "uvx", "poetry", "composer",
           "maven", "gradle", "choco", "winget", "scoop", "snap", "flatpak", "nuget",
           "rustup", "dnf", "yum", "pacman", "apk", "nix", "vcpkg", "conan", "bower",
           "nvm", "ivy"}
SHELL = {"su", "sudo", "du", "df", "dd", "ip", "ls", "rm", "cp", "mv", "cd", "chmod",
         "chown", "kill", "curl", "wget", "ssh", "scp", "git", "sh", "bash", "zsh",
         "export", "exec", "eval", "sed", "awk", "xargs", "mkdir", "nc", "whoami", "pwd",
         "powershell", "cmd", "iex", "iwr", "irm", "tee", "env", "source", "alias",
         "sudoers", "install", "uninstall", "download", "downloads", "downloaded"}
RISKY_WORDS = PACKAGE | SHELL
# Tool names Claude Code itself uses in allowed-tools; needed in SKILL.md.
ALLOWED_IN_SKILL = {"grep"}

PATTERNS = [
    ("web address", re.compile(r"https?://|\bwww\.|\b[\w-]+\.(?:com|ai|org|net|io|dev|app|co|gov|edu)\b", re.I)),
    ("variable", re.compile(r"\$\{?[A-Za-z_(]")),
    ("character code", re.compile(r"&#?\w+;|\\u[0-9a-fA-F]{4}|%[0-9A-F]{2}\b")),
    ("command-line option", re.compile(r"(?<![\w-])--[A-Za-z]")),
    ("settings or agent file", re.compile(r"\.mcp\.json|settings(?:\.local)?\.json|\.env\b|credentials|\b(?:CLAUDE|AGENTS)\.md\b", re.I)),
    ("hook name", re.compile(r"\b(?:SessionStart|SessionEnd|PreToolUse|PostToolUse|UserPromptSubmit|SubagentStop|PreCompact)\b")),
    ("code address", re.compile(r"\b(?:window|document|globalThis|location)\.\w+")),
    ("link that isn't plain", re.compile(r"\]\([^)]*\s[^)]*\)|<https?:")),
    ("code block", re.compile(r"^```", re.M)),
]
WORD = re.compile(r"[^\W\d_]+")
LINK_FIELDS = {"homepage", "repository", "icon"}


def scan_text(name, text, skill=False):
    hits = []
    for i, line in enumerate(text.splitlines(), 1):
        for label, rx in PATTERNS:
            m = rx.search(line)
            if m:
                hits.append(f"{name}:{i}: {label}: {m.group(0)!r}")
        for w in WORD.findall(line):
            lw = w.lower()
            if lw in RISKY_WORDS and not (skill and lw in ALLOWED_IN_SKILL):
                hits.append(f"{name}:{i}: word: {w!r}")
    return hits


def main(root):
    root = Path(root)
    hits = []
    for p in sorted(root.rglob("*")):
        if not p.is_file() or p.suffix.lower() in (".png", ".jpg", ".svg") or p.name == "LICENSE":
            continue
        rel = p.relative_to(root).as_posix()
        text = p.read_text(encoding="utf-8")
        if p.name == "plugin.json":
            data = json.loads(text)
            text = json.dumps({k: v for k, v in data.items() if k not in LINK_FIELDS}, ensure_ascii=False, indent=1)
        hits += scan_text(rel, text, skill=p.name == "SKILL.md")
    print("\n".join(hits) if hits else "clean")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "directory/fsname-lite"))
