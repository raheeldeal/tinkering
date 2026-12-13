"""Fail if any build folder is missing a required file or README section.
Folders dated before NEW_RULES_FROM follow the old template and are skipped."""
import pathlib, re, sys
NEW_RULES_FROM = "2026-12-14"
REQUIRED_FILES = ["README.md", "run.sh", ".env.example", "questions.md", "tweet.md"]
REQUIRED_SECTIONS = ["## Job to be done", "## What you need to know", "## Three things I could have built",
                     "## What I built", "## Try it", "## What surprised me", "## Verdict and who pays"]
BANNED = ["mock", "understanding version", "needs your key"]
bad = []
for folder in sorted(pathlib.Path("builds").glob("*-*")):
    if not folder.is_dir() or folder.name[:10] < NEW_RULES_FROM:
        continue
    for f in REQUIRED_FILES:
        if not (folder / f).exists():
            bad.append(f"{folder}: missing {f}")
    readme = (folder / "README.md").read_text() if (folder / "README.md").exists() else ""
    for s in REQUIRED_SECTIONS:
        if s not in readme:
            bad.append(f"{folder}: README missing '{s}'")
    head = "\n".join(readme.splitlines()[:4])
    if not re.search(r"\b(keep|watch|drop)\b", head, re.I):
        bad.append(f"{folder}: no keep/watch/drop verdict in the title block")
    if not re.search(r"I picked \d", readme):
        bad.append(f"{folder}: 'Three things I could have built' has no 'I picked N because' line")
    low = readme.lower()
    for w in BANNED:
        if w in low:
            bad.append(f"{folder}: README mentions '{w}'; builds run against the real tool only")
    if (folder / "tweet.md").exists() and len((folder / "tweet.md").read_text().strip()) > 280:
        bad.append(f"{folder}: tweet over 280 characters")
print("\n".join(bad) if bad else "all builds ok")
sys.exit(1 if bad else 0)
