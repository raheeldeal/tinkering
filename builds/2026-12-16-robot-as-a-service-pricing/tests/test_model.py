"""Hand-checkable tests for the money maths. Run: python3 tests/test_model.py"""
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "demo"))
import model as m

# A plain case: no interest, no upkeep, no downtime, nothing sold at the end.
PLAIN = dict(price=50000, years=5, rate=0, loan_rate=0, lease_rate=0, down_pct=0, resale_pct=0,
             maint_fixed=0, maint_per_hour=0, downtime=0, idle_cost=0, svc_uptime=100,
             lease_residual_pct=0, lease_cap=99999)
PLAIN.pop("rate")


class Maths(unittest.TestCase):
    def test_loan_payment_textbook(self):
        # $10,000 at 12% a year over 12 months is the usual $888.49
        self.assertAlmostEqual(m.loan_payment(10000, 12, 12), 888.4879, places=3)

    def test_loan_payment_zero_rate(self):
        self.assertAlmostEqual(m.loan_payment(60000, 0, 60), 1000.0)

    def test_loan_payment_pays_off_balance(self):
        pay = m.loan_payment(40000, 8, 60)
        bal, r = 40000.0, 0.08 / 12
        for _ in range(60):
            bal = bal * (1 + r) - pay
        self.assertAlmostEqual(bal, 0, places=4)

    def test_lease_payment_by_hand(self):
        # (50000-15000)/60 = 583.33 ; (50000+15000) * 0.08/24 = 216.67 ; total 800
        self.assertAlmostEqual(m.lease_payment(50000, 15000, 60, 8), 800.0, places=6)

    def test_lease_zero_residual_zero_rate(self):
        self.assertAlmostEqual(m.lease_payment(50000, 0, 50, 0), 1000.0)

    def test_breakeven_simple(self):
        # Owning costs $10,000 a year. Service at $20/h crosses at 500 h.
        pts = m.breakeven("service", "loan", **PLAIN, svc_rate=20)
        self.assertEqual(len(pts), 1)
        self.assertAlmostEqual(pts[0], 500, places=2)

    def test_breakeven_with_upkeep(self):
        # Owning: 10000 + 1500 a year + $1/h. Service $11.5/h. 11500 / 10.5 hours.
        p = dict(PLAIN, maint_fixed=1500, maint_per_hour=1.0)
        pts = m.breakeven("service", "loan", **p, svc_rate=11.5)
        self.assertAlmostEqual(pts[0], 11500 / 10.5, places=2)

    def test_service_uptime_credit(self):
        # 2000 h scheduled, 200 down, 95% guarantee allows 100 down.
        # Customer pays 1800 h * 8.5 and absorbs 100 h * 35 per year, 5 years.
        c = m.customer_costs(downtime=200)
        self.assertAlmostEqual(c["service"], 5 * (1800 * 8.5 + 100 * 35))

    def test_lessor_breaks_even_at_assumed_residual(self):
        self.assertAlmostEqual(m.provider_pnl()["lease"], 0, places=6)

    def test_lessor_loses_residual_gap(self):
        # sells for 15% not 30% of 50000: loses 7500
        self.assertAlmostEqual(m.provider_pnl(resale_pct=15)["lease"], -7500, places=6)

    def test_rate_shock_hits_provider_not_fixed_loan(self):
        base = m.provider_pnl()["service"]
        shocked = m.provider_pnl(shock=2)["service"]
        # average balance 32500 * 2% * 5 years = 3250
        self.assertAlmostEqual(base - shocked, 3250, places=6)
        self.assertEqual(m.customer_costs(shock=2)["loan"], m.customer_costs()["loan"])

    def test_floating_loan_costs_more_when_rates_rise(self):
        self.assertGreater(m.customer_costs(shock=2, loan_floating=True)["loan"],
                           m.customer_costs()["loan"])

    def test_resale_only_helps_loan_customer(self):
        a, b = m.customer_costs(resale_pct=30), m.customer_costs(resale_pct=10)
        self.assertAlmostEqual(b["loan"] - a["loan"], 10000)
        self.assertEqual(a["lease"], b["lease"])
        self.assertEqual(a["service"], b["service"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
