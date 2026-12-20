"""Leak scan for the public repository: fails on anything that must stay private.

Run:  python -B -I dossier/tools/leak_scan.py <dir>        exit 1 and list every hit
      python -B -I dossier/tools/leak_scan.py --control    known-answer and nonsense controls; exit 1 if either misbehaves

What counts as a leak (CLAUDE.md "Protected material" and "Secrets"): email addresses; local Windows paths; the private
origin conversation; the private proposal/ folder and outreach correspondence, including the correspondents' names and
the KBR- point codes; a sibling project's path; credential-shaped strings. Stdlib only, so it runs in CI before the build.
"""
import re
import sys
import tempfile
from pathlib import Path

PATTERNS = {
    "email address": re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z]{2,}"),
    "local Windows path": re.compile(r"[A-Za-z]:[\\/]+Users[\\/]", re.I),
    "origin conversation": re.compile(r"origin_conversation|chatgpt_share", re.I),
    "private proposal folder": re.compile(r"(?<![\w/])proposal/"),
    "outreach correspondence": re.compile(r"outreach_(log|replies)|김바로|ddokbaro|\bKBR-\d"),
    "sibling project path": re.compile(r"kr-real-estate"),
    "credential-shaped string": re.compile(r"AIza[0-9A-Za-z_-]{30,}|AQ\.[0-9A-Za-z_-]{30,}|sk-ant-[0-9A-Za-z_-]{10,}|gh[pousr]_[0-9A-Za-z]{30,}"
                                           r"|(?i:(?:api_?key|token|secret|password)\s*=\s*['\"]?[0-9A-Za-z_\-.]{16,})"),
}
# Addresses that are public on purpose; nothing else may match the email pattern.
ALLOWED = [re.compile(r"41898282\+github-actions\[bot\]@users\.noreply\.github\.com")]
SKIP_DIRS = {".git", "__pycache__", "_site"}
TEXT_SUFFIXES = {".py", ".md", ".json", ".yml", ".yaml", ".txt", ".html", ".xml", ".cff", ".csv", ".jsonl", ""}


def scan(root):
    hits = []
    for p in sorted(Path(root).rglob("*")):
        if not p.is_file() or set(p.parts) & SKIP_DIRS or p.suffix.lower() not in TEXT_SUFFIXES:
            continue
        if p.name == "leak_scan.py":          # this file names the patterns it looks for
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        for n, line in enumerate(text.splitlines(), 1):
            for what, rx in PATTERNS.items():
                for m in rx.finditer(line):
                    if not any(a.fullmatch(m.group(0)) for a in ALLOWED):
                        hits.append(f"{p.relative_to(root).as_posix()}:{n}: {what}: {m.group(0)[:40]}")
    return hits


def control():
    with tempfile.TemporaryDirectory() as d:
        Path(d, "planted.md").write_text("contact: someone@example.org\nsee proposal/outreach_log_2026-12.md\nC:\\Users\\x\\key.png\n"
                                         + "AI" + "za" + "SyA1234567890abcdefghijklmnopqrstuv\n",  # assembled: no literal key shape stored
                                         encoding="utf-8")
        found = {h.split(": ")[1] for h in scan(d)}
        want = {"email address", "private proposal folder", "local Windows path", "credential-shaped string", "outreach correspondence"}
        known_ok = want <= found
    with tempfile.TemporaryDirectory() as d:
        Path(d, "clean.md").write_text("조선왕조실록 wva_11902113_001 唱山呼, 上拱手加額曰千歲\nCC0 1.0; DOI 10.5281/zenodo.24916323\n", encoding="utf-8")
        nonsense_ok = scan(d) == []
    print(f"leak scan controls: planted file caught {sorted(found & want)} ({'ok' if known_ok else 'MISSED ' + str(sorted(want - found))}); "
          f"clean file {'passes' if nonsense_ok else 'FLAGGED'}")
    return known_ok and nonsense_ok


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if sys.argv[1:] == ["--control"]:
        sys.exit(0 if control() else 1)
    hits = scan(sys.argv[1])
    for h in hits:
        print("LEAK", h)
    print(f"leak scan: {len(hits)} hit(s) in {sys.argv[1]}")
    sys.exit(1 if hits else 0)
