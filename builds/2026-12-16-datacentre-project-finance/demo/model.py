"""Data centre project finance model. Plain Python, no libraries.

Every default below is an EXAMPLE, not a sourced figure.
Money is in $ million. Time is in whole years. Year 0 is the build year.
"""

HOURS = 8760  # hours in a year

# EXAMPLE inputs, not sourced figures.
DEFAULTS = {
    "mw": 50.0,             # IT load (the power the customers' servers can draw), megawatts
    "capex_per_mw": 9.0,    # $m to build one MW
    "price": 230.0,         # $ per MWh of IT load used, all-in (space, power, cooling)
    "utilisation": 0.80,    # share of capacity that is leased and used
    "life": 20,             # years of operation
    "energy_cost": 55.0,    # $ per MWh the owner pays the grid
    "pue": 1.3,             # power usage effectiveness: grid MWh per MWh of IT load
    "opex_per_mw": 0.25,    # $m per MW per year, staff, maintenance, insurance
    "dscr": 1.40,           # target debt service cover ratio
    "tenor": 15,            # years the debt lasts
    "rate": 0.065,          # interest rate on the debt
    "max_gearing": 0.70,    # lenders never lend more than this share of capex
}


def cfads_per_year(p):
    """Cash flow available for debt service: revenue minus operating costs.
    Flat each year. No tax, no ramp-up, no inflation (see README)."""
    mwh = p["mw"] * p["utilisation"] * HOURS
    revenue = mwh * p["price"] / 1e6
    energy = mwh * p["pue"] * p["energy_cost"] / 1e6
    fixed = p["mw"] * p["opex_per_mw"]
    return revenue - energy - fixed


def project_cash_flows(p):
    """Year 0 is the build cost, years 1..life are operating cash."""
    capex = p["mw"] * p["capex_per_mw"]
    return [-capex] + [cfads_per_year(p)] * int(p["life"])


def npv(rate, flows):
    return sum(cf / (1 + rate) ** t for t, cf in enumerate(flows))


def irr(flows, lo=-0.99, hi=10.0, tol=1e-10):
    """Bisection. Returns None when no rate makes NPV zero in [lo, hi]."""
    f_lo, f_hi = npv(lo, flows), npv(hi, flows)
    if f_lo * f_hi > 0:
        return None
    for _ in range(300):
        mid = (lo + hi) / 2
        f_mid = npv(mid, flows)
        if abs(f_mid) < tol or (hi - lo) < tol:
            return mid
        if f_lo * f_mid < 0:
            hi = mid
        else:
            lo, f_lo = mid, f_mid
    return (lo + hi) / 2


def annuity_factor(rate, years):
    """Today's value of $1 paid at the end of each of `years` years."""
    if rate == 0:
        return float(years)
    return (1 - (1 + rate) ** -years) / rate


def size_debt(cfads, dscr, rate, tenor, capex, max_gearing):
    """Debt = the loan whose level yearly payment is cfads / dscr.
    `cfads` is a list for the tenor years; the weakest year sets the payment."""
    payment = min(cfads) / dscr
    by_dscr = payment * annuity_factor(rate, tenor)
    cap = capex * max_gearing
    debt = max(0.0, min(by_dscr, cap))
    # if the gearing cap binds, the payment is smaller than the DSCR limit
    pay = debt / annuity_factor(rate, tenor) if debt else 0.0
    return {"debt": debt, "by_dscr": by_dscr, "cap": cap, "payment": pay,
            "binding": "gearing cap" if by_dscr > cap else "DSCR"}


def run(p):
    q = dict(DEFAULTS); q.update(p)
    flows = project_cash_flows(q)
    capex = -flows[0]
    cf = cfads_per_year(q)
    tenor = min(int(q["tenor"]), int(q["life"]))
    d = size_debt(flows[1:tenor + 1], q["dscr"], q["rate"], tenor, capex, q["max_gearing"])
    equity = capex - d["debt"]
    eq_flows = [-equity] + [flows[t] - (d["payment"] if t <= tenor else 0.0)
                            for t in range(1, int(q["life"]) + 1)]
    return {
        "capex": capex, "cfads": cf, "project_irr": irr(flows),
        "debt": d["debt"], "binding": d["binding"], "payment": d["payment"],
        "gearing": d["debt"] / capex if capex else 0.0,
        "equity": equity, "equity_irr": irr(eq_flows) if equity > 0 else None,
        "min_dscr": (cf / d["payment"]) if d["payment"] else None,
        "equity_flows": eq_flows,
    }


def grid(p, xkey, xvals, ykey, yvals, out="equity_irr"):
    """Rows are ykey values, columns are xkey values."""
    rows = []
    for y in yvals:
        row = []
        for x in xvals:
            q = dict(p); q[xkey] = x; q[ykey] = y
            row.append(run(q)[out])
        rows.append(row)
    return rows


def pct(x):
    return "  n/a " if x is None else f"{x * 100:5.1f}%"


def print_grid(title, xname, xvals, yname, yvals, rows, xfmt, yfmt):
    print(f"\n{title}")
    print(f"{yname:>14} \\ {xname}")
    print(" " * 16 + "".join(f"{xfmt(x):>8}" for x in xvals))
    for y, row in zip(yvals, rows):
        print(f"{yfmt(y):>14}  " + "".join(f"{pct(v):>8}" for v in row))


def main():
    p = dict(DEFAULTS)
    r = run(p)
    print("Data centre project finance (every input is an example, not a sourced figure)")
    print(f"Build cost            ${r['capex']:.1f}m  ({p['mw']:.0f} MW x ${p['capex_per_mw']}m)")
    print(f"Yearly cash to debt+equity  ${r['cfads']:.1f}m for {p['life']} years")
    print(f"Project IRR (no debt) {pct(r['project_irr']).strip()}")
    print(f"Debt capacity         ${r['debt']:.1f}m  ({r['gearing']*100:.0f}% of cost, set by {r['binding']})")
    print(f"Yearly debt payment   ${r['payment']:.1f}m for {p['tenor']} years at {p['rate']*100:.1f}%")
    print(f"Equity cheque         ${r['equity']:.1f}m")
    print(f"Equity IRR            {pct(r['equity_irr']).strip()}")
    us = [0.5, 0.6, 0.7, 0.8, 0.9, 1.0]
    ps = [170, 190, 210, 230, 250, 270]
    print_grid("Equity IRR: utilisation (down) vs power price $/MWh (across)",
               "price", ps, "utilisation", us, grid(p, "price", ps, "utilisation", us),
               lambda x: f"${x:.0f}", lambda y: f"{y*100:.0f}%")
    cs = [7.0, 8.0, 9.0, 10.0, 11.0, 12.0]
    print_grid("Equity IRR: capex per MW $m (down) vs utilisation (across)",
               "utilisation", us, "capex/MW", cs, grid(p, "utilisation", us, "capex_per_mw", cs),
               lambda x: f"{x*100:.0f}%", lambda y: f"${y:.0f}m")


if __name__ == "__main__":
    main()
