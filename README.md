# Tinkering

One small build a day with each of the three new AI tools from Raheel's 7am brief, so the tools get understood by using them, not by reading about them.

Each build is one folder under `builds/`, one pull request, 60 minutes, and a README written so a product manager can try it in five minutes. Builds run against the real tool only. Tools that need a key wait on `WAITING.md` until Raheel adds it. The table below is updated by the build routine.

How it runs: the 7am brief suggests three builds. Silence means go; a reply vetoes or swaps. At 9am (Karachi, Pacific from Jan 6) a cloud routine builds all three in parallel, opens a pull request each, merges the ones that pass the checks, and emails a "Built today" summary. Raheel's feedback arrives by email reply or by editing `PLAN.md` and `TEMPLATE.md`; the routine reads both before every run.

## Streak

1 day (2026-12-16)

## Builds

| Date | Tool | What was built | Verdict | Concept learned |
|---|---|---|---|---|
| 2026-12-13 | [Viktor](builds/2026-12-13-viktor/) | No-key mock of a chat AI coworker with an approval gate on risky actions | watch | Tool call: the model proposes, software decides |
| 2026-12-13 | [Glasshand](builds/2026-12-13-glasshand/) | No-key mock of a rented iPhone/Mac API with human takeover lock | watch | Sandboxed device session: state that persists between calls |
| 2026-12-13 | [Bluerails Discovery](builds/2026-12-13-bluerails-discovery/) | Agent-readiness checker plus mock HTTP 402 pay-per-request flow | watch | Machine-readable discovery and HTTP 402 micropayments |
| 2026-12-16 | [Data centre project finance calculator](builds/2026-12-16-datacentre-project-finance/) | Web page: IRR, debt capacity and sensitivity tables for a data centre | keep (teaching) | Project finance: sizing debt from cash cover |
| 2026-12-16 | [Robot-as-a-service pricing](builds/2026-12-16-robot-as-a-service-pricing/) | Loan vs lease vs per-hour service for a $50k robot, with who carries which risk | keep | Lease vs loan vs service economics |
