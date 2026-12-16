"""Run: python3 tests/test_model.py   Checks the maths against cases solvable by hand."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "demo"))
import model as m

fails = 0
def check(name, got, want, tol=1e-6):
    global fails
    ok = got is not None and abs(got - want) <= tol
    print(("PASS " if ok else "FAIL ") + f"{name}: got {got}, want {want}")
    fails += not ok

# 1. Pay 100, get 110 a year later: IRR is exactly 10%.
check("IRR one period", m.irr([-100, 110]), 0.10)
# 2. Pay 100, get 121 two years later: IRR is exactly 10%.
check("IRR two periods", m.irr([-100, 0, 121]), 0.10)
# 3. Pay 100, get 60 for two years: 60/(1+r)+60/(1+r)^2=100 gives r = 13.0662%.
check("IRR annuity", m.irr([-100, 60, 60]), 0.130662, 1e-6)
# 4. NPV at the IRR is zero.
flows = [-450, 43, 43, 43, 43, 43, 43, 43, 43, 43, 43]
check("NPV at IRR is zero", m.npv(m.irr(flows), flows), 0.0, 1e-6)
# 5. No sign change means no IRR.
check("IRR none when all positive", 0.0 if m.irr([10, 20]) is None else 1.0, 0.0)
# 6. $1 a year for 5 years at 10% is worth 3.790787 today.
check("annuity factor", m.annuity_factor(0.10, 5), 3.790787, 1e-6)
# 7. DSCR sizing: cash 140 a year, cover 1.40 means payment 100.
#    A 5 year loan at 10% paying 100 a year is 379.0787.
d = m.size_debt([140] * 5, 1.40, 0.10, 5, capex=1000, max_gearing=0.7)
check("DSCR payment", d["payment"], 100.0)
check("DSCR debt", d["debt"], 379.0787, 1e-3)
# 8. The loan repays to zero: balance after 5 payments of 100.
bal = d["debt"]
for _ in range(5):
    bal = bal * 1.10 - 100
check("loan balance after tenor", bal, 0.0, 1e-6)
# 9. Gearing cap binds when capex is small.
d2 = m.size_debt([140] * 5, 1.40, 0.10, 5, capex=400, max_gearing=0.5)
check("gearing cap debt", d2["debt"], 200.0)
check("gearing cap payment", d2["payment"], 200 / m.annuity_factor(0.10, 5), 1e-9)
# 10. Equity IRR: capex 1000, cash 140 for 5 years, 10% loan, cover 1.40.
#     Debt 379.0787 so equity 620.9213 and equity gets 40 a year for 5 years.
r = m.run({"mw": 1, "capex_per_mw": 1000, "life": 5, "tenor": 5, "rate": 0.10,
           "dscr": 1.40, "max_gearing": 0.9, "opex_per_mw": 0, "pue": 0,
           "utilisation": 1.0, "price": 140e6 / m.HOURS})
check("cash a year", r["cfads"], 140.0, 1e-6)
check("debt", r["debt"], 379.0787, 1e-3)
check("equity", r["equity"], 620.9213, 1e-3)
check("min DSCR is target", r["min_dscr"], 1.40, 1e-9)
check("equity IRR", r["equity_irr"], m.irr([-620.9213] + [40] * 5), 1e-6)
# 11. Less debt cover ratio target means more debt.
a = m.run({"dscr": 1.2})["debt"]; b = m.run({"dscr": 1.6})["debt"]
check("lower DSCR gives more debt", 1.0 if a > b else 0.0, 1.0)
# 12. Higher utilisation raises equity IRR.
g = m.grid(m.DEFAULTS, "price", [230], "utilisation", [0.6, 0.9])
check("utilisation raises IRR", 1.0 if g[1][0] > g[0][0] else 0.0, 1.0)

print("\nALL PASS" if not fails else f"\n{fails} FAILED")
sys.exit(1 if fails else 0)
