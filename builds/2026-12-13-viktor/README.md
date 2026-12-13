# Viktor: a no-key mock of a chat-based AI coworker

2026-12-13, about 40 minutes, Verdict: watch

## What it is
Viktor is an AI "employee" that you install into Slack or Microsoft Teams and talk to like a teammate. It is made by Zeta AI Inc. (Warsaw and Munich), and it does workplace jobs by connecting to your other tools, for teams that want chores done from chat. Site: https://www.viktor.com/ (I could not open it from my sandbox, so facts below come from press coverage: [Dealroom](https://dealroom.co/news/129071-viktor-raises-75m-series-a-to-put-ai-coworkers-in-slack-and-teams/), [SiliconANGLE](https://siliconangle.com/2026/12/07/ai-employee-startup-viktor-bags-100m-in-fresh-funding/)).

## What I built
A small Python program that imitates the shape of such a coworker. It does not call Viktor or any network. Run `./run.sh`. You see five chat messages go in. For each, the mock picks tools from a list, runs harmless ones at once, pauses risky ones for a human yes or no, and writes a log (`demo/audit_log.jsonl`). `./run.sh ask` lets you type a message and approve by hand.

Everything about Viktor's internals here is my guess. The press pieces I found do not describe its approval flow. They only say admins can restrict which people use which integrations, and that it only sees channels it is invited to (SiliconANGLE).

## How it works
```mermaid
flowchart LR
  A[Chat message] --> B[Planner picks tool calls]
  B --> C[Registry of integrations]
  C --> D{Risky?}
  D -- read --> E[Run]
  D -- write or spend --> F[Human approves]
  F --> E
  E --> G[Audit log]
```
The registry is a list of tools, each with a plain description and a risk label (read, write, spend). The planner is the language model in a real product; here it is keyword rules in `demo/viktor_mock.py`. Reads run on their own. Writes and spending stop and wait. Every step, run or held, goes in the log.

## What surprised me
- My keyword planner treated "Email the summary" as also needing a Notion page, because the word "summary" matched. It ran a write nobody asked for. In a real system the model plays this role and can make the same kind of over-reach, which is why the gate sits on the action, not on the request.
- The log turned out to be the most useful output. Seeing "who approved what, and why" in one list answers most trust questions faster than the chat did.
- Unknown requests ("book a flight") are the safest path: no tool, nothing happens. A short registry is itself a safety feature. Press cites 3,000+ integrations; I guess trimming that list per workspace matters a lot.

## Explain it to a PM
A tool call is the model filling in a form instead of writing prose. You say "email the investor"; the model does not email anyone. It outputs a structured request: tool name `email.send`, recipient, body. Ordinary software then decides whether to run it. That split is the whole safety story: the model proposes, the software disposes. Think of a junior assistant who can only hand you pre-printed forms. Small forms they can file themselves; forms that spend money or go outside need your signature. The approval gate is where that signature happens.

## Verdict
Watch. The product idea (an agent in the chat tool people already use) is clear and well funded, but I could not test the real approval and permission controls, and that is what I would pay for. Buyers: ops-heavy teams in Slack or Teams that want chores done without new software.

## Needs your key
Not tested against the real thing. A real build needs a Viktor account and a Slack or Teams workspace you admin. Put credentials in `.env` (see `.env.example`, fake values only). I would then install it in a test channel and check which actions it asks approval for. I did not create accounts or enter keys.
