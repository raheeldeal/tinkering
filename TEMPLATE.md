# Build template

Folder: `builds/YYYY-MM-DD-tool-slug/`. A build exists only if it runs against the real tool. No mocks, no "understanding versions". If the tool needs a key and the key is not in the environment, the tool goes on `WAITING.md` instead and the email tells Raheel what to do.

Written for a user, not a reader: Raheel should be able to try the thing within five minutes of opening the README.

## README.md sections, in this order

1. `# <Tool>: <what I built>` then one line: date, time spent, verdict (keep / watch / drop), and one sentence on what Raheel can do with it in the next five minutes.
2. `## Job to be done`: who hires this tool, for what job, what they used before. Three sentences. Link the site.
3. `## What you need to know`: the mechanism in plain English, a small Mermaid diagram (3 to 6 boxes), and the one concept it depends on (an embedding, a tool call, a sandbox, a webhook...) with an everyday analogy. Under 200 words.
4. `## Three things I could have built`: three options, one line each with the trade-off. Then "I picked N because..." in one sentence.
5. `## What I built`: what the demo does, and the real output pasted in (a screenshot in `demo/`, or a code block of what the run printed), so he sees the result without running anything.
6. `## Try it`: both paths, always.
   - Browser: a link, when the demo is a web page (`demo/index.html`, served by GitHub Pages at `https://raheeldeal.github.io/tinkering/builds/<folder>/demo/`). Write "no browser version" if not.
   - Terminal: at most three copy-paste lines (`git clone` once, `cd`, `./run.sh`), the key he needs to have exported if any, and what he should see.
7. `## What surprised me`: two or three specific things found by using it, not from the docs.
8. `## Verdict and who pays`: keep, watch or drop and the one sentence why. Who the buyer is and what it costs.

## Other files

- `run.sh`: one command that runs the demo. Works on a fresh clone with Python 3 or Node. Reads any key from the environment and exits with a plain message naming the variable if it is missing.
- `demo/`: the code. Small. Comments for the non-obvious lines. `demo/index.html` when a browser version makes sense.
- `.env.example`: every variable the demo reads, with a fake value.
- `questions.md`: three questions to ask the tool's maker, written to be sent.
- `tweet.md`: one tweet, under 240 characters, in Raheel's voice: specific, no hype, no hashtags, ends with what he'd use it for. He posts it himself, or not.

## Writing rules

Candid, specific, plain words, active voice. No "delve", "leverage", "foster", "it's worth noting", no em dashes. Mark guesses as guesses. Name the doc or page behind every claim about the tool.
