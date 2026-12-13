"""Fail if any build folder is missing a required file or README section."""
import pathlib, re, sys
REQUIRED_FILES = ["README.md", "run.sh", ".env.example", "questions.md", "tweet.md"]
REQUIRED_SECTIONS = ["## What it is", "## What I built", "## How it works", "## What surprised me", "## Explain it to a PM", "## Verdict"]
bad = []
for folder in sorted(pathlib.Path("builds").glob("*-*")):
    if not folder.is_dir():
        continue
    for f in REQUIRED_FILES:
        if not (folder / f).exists():
            bad.append(f"{folder}: missing {f}")
    readme = (folder / "README.md").read_text() if (folder / "README.md").exists() else ""
    for s in REQUIRED_SECTIONS:
        if s not in readme:
            bad.append(f"{folder}: README missing '{s}'")
    if not re.search(r"verdict[:\s]+(keep|watch|drop)", readme, re.I):
        bad.append(f"{folder}: README has no verdict keep/watch/drop")
    if (folder / "tweet.md").exists() and len((folder / "tweet.md").read_text().strip()) > 280:
        bad.append(f"{folder}: tweet over 280 characters")
print("\n".join(bad) if bad else "all builds ok")
sys.exit(1 if bad else 0)
