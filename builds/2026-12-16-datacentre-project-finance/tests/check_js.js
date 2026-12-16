// Run: node tests/check_js.js   Checks the web page maths gives the same answers as model.py.
const fs = require("fs"), path = require("path");
const html = fs.readFileSync(path.join(__dirname, "..", "demo", "index.html"), "utf8");
const src = html.split("// ---- page code ----")[0].split("<script>")[1];
const m = new Function(src + "; return {run, irr};")();
const P = {mw:50,capex_per_mw:9,price:230,utilisation:0.8,life:20,energy_cost:55,pue:1.3,opex_per_mw:0.25,dscr:1.4,tenor:15,rate:0.065,max_gearing:0.7};
const r = m.run(P);
const want = {project_irr:0.072, debt:289.1, equity_irr:0.079};
let bad = 0;
function ck(n, g, w, t) { const ok = Math.abs(g - w) < t; console.log((ok ? "PASS " : "FAIL ") + n + ": " + g); if (!ok) bad++; }
ck("JS IRR [-100,110]", m.irr([-100, 110]), 0.10, 1e-6);
ck("JS project IRR", r.project_irr, want.project_irr, 0.0006);
ck("JS debt", r.debt, want.debt, 0.06);
ck("JS equity IRR", r.equity_irr, want.equity_irr, 0.0006);
process.exit(bad ? 1 : 0);
