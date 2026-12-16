# Data centre project finance calculator: IRR, debt size and sensitivity tables in one page

2026-12-16, about 60 minutes, verdict: keep as a teaching tool (drop as a decision tool). In the next five minutes you can open `demo/index.html`, change megawatts, build cost, price and utilisation, and watch the return and the loan size move.

Every default number in this build is an example, not a sourced figure. I had no network access and cited nothing. Replace them with real quotes before you read anything into the output.

## Job to be done

An investor, lender or analyst looking at an AI data centre asks one question: if we build this, can it pay back a loan and still give the owners a decent return? Before this, they use a spreadsheet built by a finance team, or they trust the number in a pitch deck. This is a small version of that spreadsheet that a non-finance person can poke. Background reading: the general idea is called project finance (no single site; search "project finance" for the textbook version).

## What you need to know

The calculator turns four inputs into a list of yearly cash amounts, then answers two questions with it. How much can we borrow? What return do the owners earn on what is left?

```mermaid
flowchart LR
  A[MW, build cost, price, utilisation] --> B[Yearly cash after running costs]
  B --> C[Project IRR: return with no debt]
  B --> D[Debt size: cash divided by target cover, as a loan]
  D --> E[Equity cheque and equity IRR]
```

The one concept: **debt sized by cover, not by hope.** Lenders do not ask what you want to borrow. They take the yearly cash, divide by a safety ratio (here 1.40, called DSCR, so cash is 40% bigger than the loan payment) and lend only what that payment can repay. Analogy: a bank deciding a mortgage from your pay slip, with a 40% safety cushion.

## How it works

1. Yearly cash = megawatts x utilisation x 8,760 hours x price per MWh, minus grid power bought (with a 1.3 overhead factor), minus fixed running cost per MW. The same cash arrives every year. Build cost is paid in year 0.
2. **Project IRR**: the yearly rate at which the build cost equals the later cash, found by bisection (repeatedly halve a search range until the answer is pinned down).
3. **Debt**: the affordable yearly payment is cash divided by target DSCR. The loan is the amount that payment repays over the tenor at the interest rate (an annuity, meaning equal yearly payments). If that exceeds the lender's maximum share of build cost (70% in the example), the cap wins.
4. **Equity**: build cost minus debt is the owners' cheque. Their yearly cash is project cash minus the loan payment. **Equity IRR** is the same bisection on that.
5. **Sensitivity grids**: rerun steps 1 to 4 for every cell: utilisation against price, then build cost against utilisation.

Code: `demo/model.py` (the maths, no libraries), `demo/index.html` (same maths in JavaScript, one self-contained page, no network calls).

## Three things I could have built

1. A spreadsheet with formulas: familiar to finance people, but it is hard to share, check or test.
2. An AI chat that explains deals: no model key exists here, and a model guessing numbers is worse than a model that does arithmetic.
3. A tested calculator in Python plus a single web page with fixed maths: slightly more work, but every figure can be checked by hand and reproduced.

I picked 3 because the point is to trust the numbers, and it needs no key, account or server.

## What I built

A model that takes: megawatts, build cost per MW, price customers pay per MWh, utilisation, plus operating life, grid power cost, power overhead, other running cost, target DSCR, loan tenor, interest rate and maximum debt share. It outputs: project IRR, debt capacity, yearly loan payment, equity cheque, equity IRR, and two sensitivity grids. Eighteen Python checks and four JavaScript checks confirm it, including cases worked by hand (pay 100, get 121 in two years is 10%; cash of 140 at 1.40 cover is a payment of 100, which repays 379.08 over 5 years at 10%).

Real output of `./run.sh` (default inputs, all examples, not sourced figures):

```
Data centre project finance (every input is an example, not a sourced figure)
Build cost            $450.0m  (50 MW x $9.0m)
Yearly cash to debt+equity  $43.0m for 20 years
Project IRR (no debt) 7.2%
Debt capacity         $289.1m  (64% of cost, set by DSCR)
Yearly debt payment   $30.7m for 15 years at 6.5%
Equity cheque         $160.9m
Equity IRR            7.9%

Equity IRR: utilisation (down) vs power price $/MWh (across)
   utilisation \ price
                    $170    $190    $210    $230    $250    $270
           50%     -9.8%   -7.0%   -4.8%   -2.7%   -0.7%    1.3%
           60%     -7.1%   -4.4%   -1.9%    0.5%    3.0%    5.8%
           70%     -4.8%   -2.0%    0.8%    3.8%    7.4%   11.8%
           80%     -2.8%    0.4%    3.8%    7.9%   13.0%   18.0%
           90%     -0.8%    2.9%    7.3%   13.0%   18.6%   24.2%
          100%      1.2%    5.7%   11.7%   17.9%   24.2%   30.5%

Equity IRR: capex per MW $m (down) vs utilisation (across)
      capex/MW \ utilisation
                     50%     60%     70%     80%     90%    100%
           $7m      0.2%    4.6%   10.4%   16.8%   23.1%   29.6%
           $8m     -1.4%    2.2%    6.4%   11.9%   17.4%   23.0%
           $9m     -2.7%    0.5%    3.8%    7.9%   13.0%   17.9%
          $10m     -3.7%   -0.9%    2.0%    5.3%    9.3%   13.8%
          $11m     -4.6%   -1.9%    0.6%    3.4%    6.5%   10.5%
          $12m     -5.3%   -2.9%   -0.5%    1.9%    4.6%    7.7%
```

All 18 Python checks passed and the 4 JavaScript checks passed on this run (see `tests/`).

## Try it

- Browser: https://raheeldeal.github.io/tinkering/builds/2026-12-16-datacentre-project-finance/demo/ (works once the folder is pushed to GitHub Pages; until then open `demo/index.html` from the folder). Change any box and every result and both tables update.
- Terminal:

```
git clone https://github.com/raheeldeal/tinkering && cd tinkering/builds/2026-12-16-datacentre-project-finance
./run.sh
```

No key needed. You should see the passing checks, then the output above. Needs Python 3; Node is optional.

## What surprised me

- Debt barely helped. With these examples, the project earns 7.2% and the loan costs 6.5%, so the owners get 7.9%. Leverage only lifts returns when the project earns well above the interest rate.
- The returns are fragile. Utilisation at 70% gives 3.8% equity IRR, at 90% gives 13.0%. At a 70 price, equity IRR is negative in most of the grid.
- DSCR set the loan size (64% of cost), not the 70% cap. Lenders here trust the cash flow, not the share of cost, so the same build cost can carry different loans depending on the cash.

## What I learned

- IRR is a rate, not a profit. Two projects with the same IRR can make very different money, and IRR assumes cash can be reinvested at that same rate.
- Debt capacity comes from yearly cash divided by DSCR, turned into a loan with the annuity formula. A longer tenor or a lower rate raises the loan without raising cash.
- Leverage multiplies both the good and the bad. Equity IRR moves a lot more than project IRR when price or utilisation shifts.
- A sensitivity grid is a faster way to argue about a deal than one "base case" number.
- Writing the hand-checkable test first (cash 140, cover 1.40, payment 100) caught nothing here, but is the reason I trust the loan maths.

## What is missing and what it would take

- Tax and depreciation: add a tax rate and straight-line depreciation (small change to the cash line).
- Ramp-up: a new site does not fill on day one. Needs a yearly utilisation schedule; debt sizing would then use the weakest year or a sculpted loan (payments shaped to cash).
- Build timing and cost overruns, inflation or contract price escalators, power price pass-through clauses, reserve accounts, loan fees, resale value at the end: each a day or less of modelling, but each needs real contract terms.
- Real data: every default here is an example. Using it for a real deal needs quotes for build cost, leases and loan terms, from a broker, lender or the company itself.
- A professional model has audit trails and review. This has neither.

## Verdict and who pays

Verdict: keep as a teaching and sanity-check tool, drop it as anything a deal depends on. Who would pay: the maths is free and commoditised. My guess, not checked: paid versions are finance modelling tools or consultant time bought by infrastructure funds, lenders and advisers. I did not research prices (no network), so I won't quote one. A product manager might use this to question a pitch ("what utilisation does that return assume?").
