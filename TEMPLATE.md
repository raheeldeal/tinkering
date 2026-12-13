# Build template

Folder: `builds/YYYY-MM-DD-tool-slug/`. Every build has these files. The CI check fails the pull request if a README section is missing.

## README.md sections, in this order

1. `# <Tool>: <what I built>` with one line: date, time spent, verdict (keep / watch / drop).
2. `## What it is`: the tool in three sentences. Who makes it, what job it does, who it is for. Link the site.
3. `## What I built`: what the demo does, how to run it (`./run.sh`), what you see.
4. `## How it works`: the mechanism in plain English, with a small Mermaid diagram (3 to 6 boxes).
5. `## What surprised me`: two or three specific things found by using it, not from the docs.
6. `## Explain it to a PM`: the one concept this tool depends on (an embedding, a tool call, a sandbox, a webhook...) in under 120 words, with an everyday analogy.
7. `## Verdict`: keep, watch or drop, and the one sentence why. Who would pay for this.
8. `## Needs your key`: only if the tool needs an account or key. What to get, where to put it (`.env`), what the build would do with it.

## Other files

- `run.sh`: one command that runs the demo. Must work on a fresh clone with Python 3 or Node and no key, even in the understanding version.
- `demo/`: the code. Small. Comments for the non-obvious lines.
- `.env.example`: every variable the demo reads, with a fake value.
- `questions.md`: three questions to ask the tool's maker, written to be sent.
- `tweet.md`: one tweet, under 240 characters, in Raheel's voice: specific, no hype, no hashtags, ends with what he'd use it for. He posts it himself, or not.

## Writing rules

Candid, specific, plain words, active voice. No "delve", "leverage", "foster", "it's worth noting", no em dashes. Mark guesses as guesses. Name the doc or page behind every claim about the tool.
