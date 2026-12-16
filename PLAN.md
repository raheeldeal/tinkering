# Plan (Raheel edits this; the routine reads it every run)

Change anything here and the next run follows it. Plain words; no code needed.

## What I want from the builds
- Teach me one concept a day in plain English. I'm a product manager, not an engineer.
- Prefer tools in AI infrastructure: agents, inference, evals, payments, wallets, developer tools.
- Each build must do one real thing I can run or open, not a hello world.

## Rules for the agents
- 60 minutes per build, then stop and write up what exists.
- Never create accounts, pay, or invent a key. No mocks. If a tool needs a key and it is not in the environment, do not build; put the tool on WAITING.md and give me the exact steps in the email (sign-up link, where the key is, variable name).
- Three paths per tool: no key needed, build today; key needed and present in the environment, build for real; key needed and missing, waiting list plus action items.
- Every README is written for a user: job to be done, three options considered, which was picked and why, and a Try it section I can follow in five minutes.
- No secrets in the repo, ever. `.env.example` only.
- Write for a smart non-engineer. No jargon without a one-line explanation.

## Where builds come from (Dec 16, 2026)
The YC RFS builds tab in Raheel's Pers sheet. Every row is a product with a named buyer and a price, built over up to five build days, three in flight at a time. Day 1 engine on real data, day 2 web app, day 3 deployed with a landing page and price, day 4 proof on a real case, day 5 polish. Every finished product asks Raheel one question: would you pay this?

Raheel, Dec 16: the first list was "not very ambitious, watered down, not fun or useful". Build things someone would pay for, even if that someone is only him. Never shrink a product to dodge a blocker; mark it blocked with click-by-click steps instead.

## Builds so far
- Dec 13, 2026 dry run: three mocks (Viktor, Glasshand, Bluerails). Kept as a record of what we no longer want.

- Dec 16, 2026: Data centre project finance calculator and Robot-as-a-service pricing (rows 17, 18). Other rows blocked on model key and network hosts.

## Feedback log (newest first)
Raheel's replies to "Built today" emails land here as one line each, with the date.
- 2026-12-16: I don't agree with these. In that sheet the ideas are all not v ambitious. They need to be 100x more ambitious. All feels super watered down and not fun or useful at all. Let's think of something that can be conceivably used by someone and they'd be willing to pay for it, even if it's just me. Then in terms of blockers please give me super specific instructions for what's needed of me to build.
