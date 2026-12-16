"""The browser page has its own copy of the maths. Check it matches model.py.
Needs Node. Skips with a message if Node is missing. Run: python3 tests/test_parity.py"""
import json, os, re, shutil, subprocess, sys, tempfile
here = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(here, "..", "demo"))
import model as m

if not shutil.which("node"):
    print("node not found, skipping parity check")
    sys.exit(0)
html = open(os.path.join(here, "..", "demo", "index.html")).read()
js = re.search(r"// MODEL-START.*?// MODEL-END", html, re.S).group(0)
js += """
const out={scen:SCENARIOS.map(([n,o])=>[n,customerCosts(DEFAULTS,o),providerPnl(DEFAULTS,o)]),
be:breakeven(DEFAULTS,"service","loan")};
console.log(JSON.stringify(out));"""
with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as f:
    f.write(js)
res = json.loads(subprocess.check_output(["node", f.name]))
os.unlink(f.name)
for (n, c, p), (n2, c2, p2) in zip(res["scen"], m.scenario_table()):
    assert n == n2
    for k in ("loan", "lease", "service"):
        assert abs(c[k] - c2[k]) < 1e-6, (n, k, c[k], c2[k])
    for k in ("lease", "service"):
        assert abs(p[k] - p2[k]) < 1e-6, (n, k)
be = m.breakeven("service", "loan")
assert len(be) == len(res["be"]) and all(abs(a - b) < 1e-6 for a, b in zip(be, res["be"]))
print("parity ok: browser maths matches model.py on all 7 scenarios and the break-even")
