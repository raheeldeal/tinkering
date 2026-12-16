"""Robot financing compared three ways: loan, operating lease, per-hour service.

Every default below is an EXAMPLE, not a sourced figure. Change them in
the browser demo or pass overrides to the functions here.
All money is in dollars, nominal (no discounting), over `years`.
Run `python3 demo/model.py` to print the full report.
"""

DEFAULTS = dict(
    price=50000,          # robot purchase price (example, not a sourced figure)
    years=5,              # horizon; loan term and lease term both equal this
    hours=2000,           # scheduled hours per year the robot should work
    downtime=100,         # hours per year lost to breakdowns
    idle_cost=35,         # $ the customer loses per lost hour (example)
    resale_pct=30,        # % of price the robot sells for at the end
    maint_fixed=1500,     # $ per year, fixed upkeep
    maint_per_hour=1.0,   # $ per productive hour, wear
    down_pct=20,          # loan down payment, % of price
    loan_rate=8,          # loan interest, % per year
    loan_floating=False,  # True: customer carries rate changes on the loan
    lease_residual_pct=30,  # lessor's assumed value at lease end, % of price
    lease_rate=8,         # lessor funding rate, % per year (money factor = rate/24)
    lease_cap=2500,       # productive hours per year allowed before overage
    lease_overage=4.0,    # $ per hour above the cap
    svc_rate=8.5,         # service price, $ per productive hour
    svc_uptime=95,        # guaranteed uptime, % of scheduled hours
    shock=0,              # interest rate shock in points (scenarios set this)
    rate_shock=2,         # size of the shock used by the "rate shock" scenario
)

SCENARIOS = [
    ("Base", {}),
    ("Low use (800 h/yr)", {"hours": 800}),
    ("High use (3500 h/yr)", {"hours": 3500}),
    ("Heavy breakdowns (400 h/yr down)", {"downtime": 400}),
    ("Weak resale (15%)", {"resale_pct": 15}),
    ("Obsolescence (resale 5%)", {"resale_pct": 5}),
    ("Rates up 2 points", {"shock": "rate_shock"}),
]


def loan_payment(principal, annual_rate_pct, months):
    """Standard annuity: P*r / (1 - (1+r)^-n), r = monthly rate."""
    if months <= 0:
        raise ValueError("months must be positive")
    r = annual_rate_pct / 100 / 12
    if r == 0:
        return principal / months
    return principal * r / (1 - (1 + r) ** -months)


def lease_payment(price, residual, months, annual_rate_pct):
    """Operating lease: depreciation part + finance part.
    (price - residual)/months + (price + residual) * money_factor,
    money factor = annual rate / 24."""
    mf = annual_rate_pct / 100 / 24
    return (price - residual) / months + (price + residual) * mf


def _p(**over):
    p = dict(DEFAULTS)
    p.update(over)
    if p["shock"] == "rate_shock":
        p["shock"] = p["rate_shock"]
    return p


def _hours(p):
    s = max(p["hours"], 0)
    d = min(p["downtime"], s)          # cannot lose more hours than scheduled
    return s, d, s - d


def customer_costs(**over):
    """Total cost to the customer over the horizon, for each option."""
    p = _p(**over)
    y, months = p["years"], p["years"] * 12
    s, d, prod = _hours(p)
    maint = y * (p["maint_fixed"] + p["maint_per_hour"] * prod)
    idle = y * d * p["idle_cost"]
    resale = p["price"] * p["resale_pct"] / 100

    down = p["price"] * p["down_pct"] / 100
    rate = p["loan_rate"] + (p["shock"] if p["loan_floating"] else 0)
    pay = loan_payment(p["price"] - down, rate, months)
    loan = down + pay * months + maint + idle - resale

    res = p["price"] * p["lease_residual_pct"] / 100
    lpay = lease_payment(p["price"], res, months, p["lease_rate"])
    overage = y * max(prod - p["lease_cap"], 0) * p["lease_overage"]
    lease = lpay * months + overage + maint + idle

    allowed = (1 - p["svc_uptime"] / 100) * s     # downtime the customer absorbs
    borne = min(d, allowed)
    service = y * (p["svc_rate"] * prod + borne * p["idle_cost"])

    prod_total = y * prod
    out = {}
    for name, tot in (("loan", loan), ("lease", lease), ("service", service)):
        out[name] = tot
        out[name + "_per_hour"] = tot / prod_total if prod_total else float("inf")
    out["loan_payment"] = pay
    out["lease_payment"] = lpay
    return out


def provider_pnl(**over):
    """Profit or loss of whoever carries the robot (lessor or service provider).
    Funds the robot at lease_rate (+shock), expects lease_residual_pct back."""
    p = _p(**over)
    y, months = p["years"], p["years"] * 12
    s, d, prod = _hours(p)
    price = p["price"]
    expected = price * p["lease_residual_pct"] / 100
    resale = price * p["resale_pct"] / 100
    # interest on the average balance (price falls toward expected residual)
    interest = (price + expected) / 2 * (p["lease_rate"] + p["shock"]) / 100 * y
    own_cost = price - resale + interest

    lpay = lease_payment(price, expected, months, p["lease_rate"])
    overage = y * max(prod - p["lease_cap"], 0) * p["lease_overage"]
    lease = lpay * months + overage - own_cost      # customer pays upkeep

    maint = y * (p["maint_fixed"] + p["maint_per_hour"] * prod)
    allowed = (1 - p["svc_uptime"] / 100) * s
    credits = y * max(d - allowed, 0) * p["idle_cost"]
    service = y * p["svc_rate"] * prod - own_cost - maint - credits
    return {"lease": lease, "service": service}


def scenario_table():
    rows = []
    for name, over in SCENARIOS:
        c, pr = customer_costs(**over), provider_pnl(**over)
        rows.append((name, c, pr))
    return rows


OPTIONS = ("loan", "lease", "service")


def breakeven(a, b, max_hours=8000, **over):
    """Scheduled hours per year at which option a and b cost the same.
    Scans in 5 h steps then bisects each sign change. Returns a list."""
    def f(h):
        c = customer_costs(**{**over, "hours": h})
        return c[a] - c[b]
    out, step, h = [], 5, 0
    prev = f(0)
    while h < max_hours:
        nxt = f(h + step)
        if prev == 0:
            out.append(float(h))
        elif prev * nxt < 0:
            lo, hi = h, h + step
            for _ in range(60):
                mid = (lo + hi) / 2
                if f(lo) * f(mid) <= 0:
                    hi = mid
                else:
                    lo = mid
            out.append((lo + hi) / 2)
        h, prev = h + step, nxt
    return out


# Who carries each risk, and which scenario measures it.
RISKS = [
    ("Utilisation (hours drop)", "Low use (800 h/yr)",
     "Customer", "Customer (cap overage if high)", "Provider"),
    ("Breakdown (downtime)", "Heavy breakdowns (400 h/yr down)",
     "Customer", "Customer", "Provider beyond uptime guarantee"),
    ("Resale value", "Weak resale (15%)",
     "Customer", "Lessor", "Provider"),
    ("Obsolescence", "Obsolescence (resale 5%)",
     "Customer", "Lessor", "Provider"),
    ("Interest rate", "Rates up 2 points",
     "Customer only if loan is variable", "Lessor (funding)", "Provider (funding)"),
]


def risk_table():
    base_c, base_p = customer_costs(), provider_pnl()
    sc = {n: (customer_costs(**o), provider_pnl(**o)) for n, o in SCENARIOS}
    rows = []
    for risk, scen, wl, wls, wsv in RISKS:
        c, pr = sc[scen]
        rows.append(dict(
            risk=risk, scenario=scen, who=(wl, wls, wsv),
            cust={k: c[k] - base_c[k] for k in OPTIONS},
            prov={k: pr[k] - base_p[k] for k in ("lease", "service")}))
    return rows


def money(x):
    return f"{'-' if x < 0 else ''}${abs(x):,.0f}"


def signed(x):
    return f"{'+' if x >= 0 else '-'}${abs(x):,.0f}"


def report():
    L = []
    c = customer_costs()
    L.append("ALL INPUTS ARE EXAMPLES, NOT SOURCED FIGURES. Money is nominal, over "
             f"{DEFAULTS['years']} years.\n")
    L.append("Monthly payments (example inputs)")
    L.append(f"  Loan on ${DEFAULTS['price'] * (1 - DEFAULTS['down_pct'] / 100):,.0f} at "
             f"{DEFAULTS['loan_rate']}% over 60 months: {c['loan_payment']:,.2f}")
    L.append(f"  Lease, residual {DEFAULTS['lease_residual_pct']}%: {c['lease_payment']:,.2f}\n")
    L.append("Total cost to the customer over the horizon, by scenario")
    L.append(f"  {'Scenario':<34}{'Loan':>10}{'Lease':>10}{'Service':>10}  Cheapest")
    for name, cc, _ in scenario_table():
        best = min(OPTIONS, key=lambda k: cc[k])
        L.append(f"  {name:<34}{money(cc['loan']):>10}{money(cc['lease']):>10}"
                 f"{money(cc['service']):>10}  {best}")
    L.append("\nCost per productive hour (total cost / hours the robot actually worked)")
    L.append(f"  {'Scenario':<34}{'Loan':>10}{'Lease':>10}{'Service':>10}")
    for name, cc, _ in scenario_table():
        L.append(f"  {name:<34}" + "".join(f"{'$%.2f' % cc[k + '_per_hour']:>10}" for k in OPTIONS))
    L.append("\nBreak-even scheduled hours per year (where two options cost the same)")
    for a, b in (("service", "loan"), ("service", "lease"), ("lease", "loan")):
        pts = breakeven(a, b)
        txt = ", ".join(f"{x:,.0f} h" for x in pts) if pts else "no crossing from 0 to 8000 h"
        L.append(f"  {a} vs {b}: {txt}")
    L.append("\nProvider profit over the horizon (base case)")
    pp = provider_pnl()
    L.append(f"  Lessor: {money(pp['lease'])} (priced to break even on its own residual guess)")
    L.append(f"  Service provider: {money(pp['service'])}")
    L.append("\nWho carries which risk, and what it costs the provider if it goes wrong")
    L.append("  (change in profit vs base; negative means the provider loses that much)")
    for r in risk_table():
        L.append(f"  {r['risk']} [{r['scenario']}]")
        L.append(f"     carried by: loan={r['who'][0]}; lease={r['who'][1]}; service={r['who'][2]}")
        L.append("     customer cost change: " + ", ".join(
            f"{k} {signed(v)}" for k, v in r['cust'].items()))
        L.append("     provider profit change: " + ", ".join(
            f"{k} {signed(v)}" for k, v in r['prov'].items()))
    return "\n".join(L)


if __name__ == "__main__":
    print(report())
