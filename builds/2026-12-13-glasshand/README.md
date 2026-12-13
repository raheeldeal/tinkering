# Glasshand: a no-key mock of a rented-device API

Date: 2026-12-13. Time spent: about 30 minutes. Verdict: watch

## What it is
Glasshand is made by Codapt Inc. It rents an AI agent a dedicated real iPhone or Mac in a data center, driven through an API, with human takeover and an eSIM phone number. It is for people building agents that must use apps with no API, such as phone-only apps and SMS verification. Site: https://www.producthunt.com/products/glasshand (the launch page; my fetch tool could not open it, so details below come from search summaries of the launch page and third-party listings such as everydev.ai and usecarly.com, not from Glasshand's own docs).

## What I built
A mock device session in Python with `screenshot`, `tap`, `type_text`, `read_sms` and a human `takeover` switch, plus a scripted agent that signs up for a fake app by reading a texted code. Run `./run.sh`. You see three runs: the agent alone, a human grabbing the device mid-task and handing it back, and the agent being refused while a human holds the wheel. It ends with an audit log of who did what. The method names are my guess at the API shape, not Glasshand's.

## How it works
An agent loop is look, decide, act. The device is the thing it acts on, and it keeps state between calls (which screen, what was typed, which texts arrived). That is the big difference from a normal API call, which forgets you after each request.

```mermaid
flowchart LR
  A[Agent loop] -->|screenshot| D[Device session]
  D -->|screen + SMS| A
  A -->|tap / type| D
  H[Human] -->|takeover| D
  D --> L[Audit log]
```

In the mock, a lock decides who may act: agent or human. In the real product, per search summaries of the launch page, a human can step in too. How Glasshand does it is not documented anywhere I could reach (guess: a live view plus a control lock like mine).

## What surprised me
- The device state is the product. Writing the mock, almost everything lived in the session (screen, typed fields, inbox), and the agent loop was tiny. Sessions need lifetimes, and someone has to pay for idle time (guess).
- The SMS is what makes it useful and risky. The agent reads a one-time code from the phone's own inbox, which is exactly what a verification step is meant to stop bots from doing.
- Takeover needs a lock, not just a button. Without it, the human and agent type over each other, and the audit log is the only way to tell who did what.

## Explain it to a PM
A sandboxed device session is a private, disposable computer an agent gets to use, instead of a menu of API calls. An API call is like ordering from a counter: one request, one answer, no memory. A device session is like lending someone your desk for the afternoon. They can open apps, wait for a text, and leave things half done. That power is why it works on apps with no API, and why you need rules: one driver at a time, a record of every action, and a way for a person to take the wheel.

## Verdict
Verdict: watch. It solves a real gap (apps with no API, SMS codes), but I could not read the docs, and the hard questions are policy ones: app terms of service, abuse, and price per hour of use. Who would pay: teams building agents that test or operate consumer mobile apps. Reported pricing is $60 a month per iPhone and $90 a month per Mac (third-party listings; unverified).

## Needs your key
The real service needs a Glasshand account and access, which I did not create. Per a listing, access is granted by email (unverified). A real build would put `GLASSHAND_API_KEY` in `.env` (see `.env.example`), open a session on a rented device, and replace `device.py` with HTTP calls using the same loop.
