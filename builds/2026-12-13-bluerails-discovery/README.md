# Bluerails Discovery: an agent-readiness checker and a mock 402 payment

Date: 2026-12-13. Time spent: about 30 minutes. Verdict: watch

## What it is
Bluerails Discovery helps a business get found by AI agents and paid by them. Its free report scores how ready a site is for agents, and its marketing says it also handles sub-cent per-request payments. It is for small businesses and developers who sell things online. Site: [Product Hunt page](https://www.producthunt.com/products/bluerails-discovery).

I could not open the Product Hunt page or Bluerails' own site from this sandbox (the hosts were blocked). What I know comes from search result summaries of the Product Hunt page, Bluerails' llms.txt (discovery.bluerails.com/llms.txt), [everydev.ai](https://www.everydev.ai/tools/bluerails) and a UIComet launch listing. Those say the report covers AI-crawler rules in robots.txt, structured data and llms.txt, and that payments use the x402 and MPP protocols at about $0.001 per call. The listings, not Bluerails' own docs, are my source for the payment claims, and one launch listing suggests payments roll out after the free report. Treat the payment side as unconfirmed.

## What I built
Two things, both stdlib Python, no key. Run `./run.sh`.
1. `demo/readiness.py` scans a local site folder for five signals (llms.txt, JSON-LD structured data, pricing, API docs, AI-crawler policy), 20 points each. It scores two sample sites: a ready cafe (100/100) and a plain shop (0/100).
2. `demo/pay402.py` starts a tiny seller on localhost and an agent. The agent asks for a price, gets "402 Payment Required", pays if it is under budget, and retries. A second agent with a smaller budget walks away.

The five checks and the scoring are my guess at what such a report measures. This is not Bluerails' scoring and not their API.

## How it works
```mermaid
flowchart LR
  A[Agent asks for data] --> B[Seller replies 402 + price]
  B --> C{Under budget?}
  C -- yes --> D[Agent pays, retries with proof]
  C -- no --> E[Agent leaves]
  D --> F[Seller replies 200 + data]
```
Discovery: before an agent can pay you, it has to find you and understand what you sell. Files like llms.txt (a short summary for AI), JSON-LD (labels in the page saying "this is a product, price 12 USD") and a pricing file let it do that without guessing. Payment: HTTP has had a 402 "Payment Required" code since the 1990s that nobody used. Protocols like x402 (an open protocol, per the agentsready.io glossary) use it so the server states a price and the client pays inside the same request. My mock uses a fake hashed token instead of real money.

## What surprised me
- The robots.txt check is the fiddly one. Blocking AI crawlers is one line, and my plain-shop sample blocks GPTBot, so a site can look "off" to agents by accident.
- Scoring is easy to build and easy to argue with. Is a missing API doc worth the same as a blocked crawler? I picked equal weights, and that choice is the product.
- The 402 exchange takes two requests every time. An agent cannot know the price up front unless the discovery files state it, which is why the two halves of Bluerails belong together (my reading, a guess).

## Explain it to a PM
HTTP 402 is a vending machine for the web. Today an agent that wants data hits a login wall or a checkout form built for humans. With 402, the server says "this costs 0.1 cent", the agent decides if that fits its budget, pays, and gets the answer in one short back and forth. No account, no card form, no invoice. For this to work at sub-cent prices, the payment must settle cheaply, which is the hard part and where companies like Bluerails say they help. Discovery files are the shop sign: they tell the agent the machine exists and what it sells.

## Verdict
Watch. The free readiness report is easy to try, but the payment layer is unconfirmed from public pages and I saw no docs. Who would pay: small API sellers and online shops who want agent traffic, if payments become real.

## Needs your key
The demo needs none. The real product would likely need a Bluerails account (guess: an API key) and a site to scan. I did not sign up. Put it in `.env` as `BLUERAILS_API_KEY` (see `.env.example`; the name is a guess). With it, I would run their report on a real site and compare its checks with my five.
