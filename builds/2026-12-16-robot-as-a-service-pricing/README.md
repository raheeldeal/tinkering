# Robot-as-a-service pricing: a loan, a lease and a per-hour contract side by side

2026-12-16, about 55 minutes, verdict: keep. In the next five minutes you can open `demo/index.html`, type in a real quote, and see which option is cheapest at your hours and who pays when the robot breaks.

## Job to be done

A buyer (a warehouse operator, or an investor looking at robot-backed finance) has to decide how to pay for a $50k robot. They used to compare a bank loan to a lease in a spreadsheet and ignore the third option, a contract that charges per hour of work. The idea comes from the YC request for startups "Wall Street for the physical buildout" (ycombinator.com/rfs). This build is my own model, not a tool from a vendor.

**Every default number here is an example, not a sourced figure.** I had no network access and did not look anything up. Nothing below is market data.

## What you need to know

You can pay for a robot three ways. In a loan you own it, so you carry every risk and keep any resale value. In an operating lease you rent it for a fixed term and hand it back, so the lessor carries resale value. In a per-hour contract you pay only for working hours and the provider carries almost everything. Each risk has to sit with someone, and whoever carries it charges for it.

```mermaid
flowchart LR
  A[Robot price] --> B[Loan: you own it]
  A --> C[Lease: lessor owns it]
  A --> D[Per-hour: provider owns it]
  B --> E[Total cost to you]
  C --> E
  D --> E
```

The concept: **a fixed cost versus a variable cost**. A loan and a lease are like renting a whole car for a year. A per-hour contract is like a taxi. The taxi costs more per hour of ride but nothing when you stay home. Below some number of hours the taxi wins. That number is the break-even.

## How it works

- Loan payment is the standard annuity: payment = P x r / (1 - (1 + r)^-n), where r is the monthly rate and n the number of months. You also pay a down payment, and you sell the robot at the end.
- Lease payment = (price - residual) / months + (price + residual) x money factor. The money factor is the annual rate divided by 24. The residual is the lessor's guess of the robot's value at the end.
- Service cost = price per hour x working hours, plus the downtime the uptime guarantee does not cover. If uptime falls below the guarantee, the provider pays the customer for the extra lost hours.
- Everything runs over a stated horizon (5 years here, same as loan and lease terms), in plain dollars with no discounting. Scenarios change one thing at a time: hours per year, breakdown hours, resale value, or interest rates (+2 points).
- Break-even hours come from trying every hours-per-year value and finding where two cost lines cross.
- "Provider's implied cost of carrying a risk" is how much the lessor's or service provider's profit falls when that risk goes wrong. A fair price has to cover that on average.

## Three things I could have built

1. A static explainer of the three options: quick, but no maths you can change.
2. A spreadsheet: familiar, but I could not run or test it here.
3. A small model in code plus a browser page, with tests on the maths: more work, and you can change every input.

I picked 3 because the point is to see where the options cross, and that needs live numbers and checks I can verify by hand.

## What I built

- `demo/model.py`: the maths and a printed report. No packages needed.
- `demo/index.html`: one page, no network calls. Inputs, scenario table, a cost-versus-hours chart with break-evens, and the risk table.
- `tests/test_model.py`: 13 checks you can verify by hand (loan annuity, lease payment, break-even hours). `tests/test_parity.py` checks the browser maths equals the Python maths.

Real output from `python3 demo/model.py` (all inputs are examples, not sourced figures):

```
ALL INPUTS ARE EXAMPLES, NOT SOURCED FIGURES. Money is nominal, over 5 years.

Monthly payments (example inputs)
  Loan on $40,000 at 8% over 60 months: 811.06
  Lease, residual 30%: 800.00

Total cost to the customer over the horizon, by scenario
  Scenario                                Loan     Lease   Service  Cheapest
  Base                                 $78,163   $82,500   $98,250  loan
  Low use (800 h/yr)                   $72,163   $76,500   $36,750  service
  High use (3500 h/yr)                 $85,663  $108,000  $162,000  loan
  Heavy breakdowns (400 h/yr down)    $129,163  $133,500   $85,500  service
  Weak resale (15%)                    $85,663   $82,500   $98,250  lease
  Obsolescence (resale 5%)             $90,663   $82,500   $98,250  lease
  Rates up 2 points                    $78,163   $82,500   $98,250  loan

Cost per productive hour (total cost / hours the robot actually worked)
  Scenario                                Loan     Lease   Service
  Base                                   $8.23     $8.68    $10.34
  Low use (800 h/yr)                    $20.62    $21.86    $10.50
  High use (3500 h/yr)                   $5.04     $6.35     $9.53
  Heavy breakdowns (400 h/yr down)      $16.15    $16.69    $10.69
  Weak resale (15%)                      $9.02     $8.68    $10.34
  Obsolescence (resale 5%)               $9.54     $8.68    $10.34
  Rates up 2 points                      $8.23     $8.68    $10.34

Break-even scheduled hours per year (where two options cost the same)
  service vs loan: 1,566 h
  service vs lease: 1,659 h
  lease vs loan: no crossing from 0 to 8000 h

Provider profit over the horizon (base case)
  Lessor: $0 (priced to break even on its own residual guess)
  Service provider: $15,750

Who carries which risk, and what it costs the provider if it goes wrong
  (change in profit vs base; negative means the provider loses that much)
  Utilisation (hours drop) [Low use (800 h/yr)]
     carried by: loan=Customer; lease=Customer (cap overage if high); service=Provider
     customer cost change: loan -$6,000, lease -$6,000, service -$61,500
     provider profit change: lease +$0, service -$55,500
  Breakdown (downtime) [Heavy breakdowns (400 h/yr down)]
     carried by: loan=Customer; lease=Customer; service=Provider beyond uptime guarantee
     customer cost change: loan +$51,000, lease +$51,000, service -$12,750
     provider profit change: lease +$0, service -$63,750
  Resale value [Weak resale (15%)]
     carried by: loan=Customer; lease=Lessor; service=Provider
     customer cost change: loan +$7,500, lease +$0, service +$0
     provider profit change: lease -$7,500, service -$7,500
  Obsolescence [Obsolescence (resale 5%)]
     carried by: loan=Customer; lease=Lessor; service=Provider
     customer cost change: loan +$12,500, lease +$0, service +$0
     provider profit change: lease -$12,500, service -$12,500
  Interest rate [Rates up 2 points]
     carried by: loan=Customer only if loan is variable; lease=Lessor (funding); service=Provider (funding)
     customer cost change: loan +$0, lease +$0, service +$0
     provider profit change: lease -$3,250, service -$3,250
```

Test run:

```
----------------------------------------------------------------------
Ran 13 tests in 0.013s

OK
parity ok: browser maths matches model.py on all 7 scenarios and the break-even
```

## Try it

- Browser: https://raheeldeal.github.io/tinkering/builds/2026-12-16-robot-as-a-service-pricing/demo/ (or open `demo/index.html` from a clone). Change any box and every table and the chart update.
- Terminal: three lines, no key needed.

```
git clone https://github.com/raheeldeal/tinkering && cd tinkering/builds/2026-12-16-robot-as-a-service-pricing
./run.sh
```

You should see the report above, then `OK` for 13 tests and a "parity ok" line.

Hand check you can do in a minute: a lease on a $50,000 robot with a $15,000 residual over 60 months at 8% is 35,000 / 60 = 583.33 plus 65,000 x (0.08 / 24) = 216.67, so $800.00 a month. The report prints 800.00.

## What surprised me

- Breakdowns, not interest, drive the result. Heavy downtime adds about $51,000 to the loan and lease cost (400 lost hours a year at my example $35 an hour), while a 2 point rate rise added nothing to the customer on a fixed loan. The per-hour contract looks expensive until downtime shows up.
- The lessor is priced to break even only if its residual guess is right. With a 30% guess and a 15% real sale it loses $7,500, and the customer never sees that. Resale risk is the one a lease sells most cleanly.
- The per-hour provider's profit in the base case is $15,750 on my example price. If hours stay at 800 a year for the whole horizon, the provider's profit falls by $55,500, so that margin is gone and then some, so the premium is not pure margin. It pays for risk.

## What I learned

- A per-hour price is a bundle: financing, upkeep, resale risk, downtime risk and idle-robot risk. Pricing it means pricing each piece.
- At example inputs, per-hour beats the loan below about 1,566 hours a year and beats the lease below about 1,659. Above that, owning wins.
- The cost per working hour is almost flat for the service (about $9.50 to $10.70) and swings from $5 to $21 for the loan. The customer buys price certainty.
- Lease versus loan never cross in my examples. The lease only costs more because the lessor expects the robot back at a residual and the customer still pays upkeep.
- The uptime guarantee only matters if the credit is worth something. In this model the provider repays the customer's full lost-hour cost beyond the guarantee, which is generous. A weaker credit would shift risk back to the customer.

## What is missing and what it would take

- Real inputs. Needs actual quotes from a lender, a lessor and a service provider, plus resale data for a specific robot.
- Discounting (money today versus later) and taxes. A finance person should add these, since lease and loan treatment differ by tax rules I did not model.
- Utilisation and resale are linked in real life (a robot run 3,500 hours a year sells for less). I treated them as separate.
- The provider model assumes it borrows at one rate and has no spare units, no insurance and no sales cost.
- Uncertainty ranges. Each scenario is a single point, not a probability.

## Verdict and who pays

Keep. It makes the trade clear in two minutes and the maths is tested. The buyer is a company deciding how to finance robots, or an investor valuing a robot-as-a-service business. As built it is free and runs offline. A real version would be worth paying for only with live quotes and resale data behind it, and I have no price for that.
