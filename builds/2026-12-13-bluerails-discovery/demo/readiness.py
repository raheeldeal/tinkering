"""Scan a local site folder for machine-readable signals an AI agent looks for.
Standard library only. Usage: python3 readiness.py <site_folder>"""
import json, pathlib, re, sys

def check(site):
    s = pathlib.Path(site)
    def read(name):
        p = s / name
        return p.read_text(errors="ignore") if p.exists() else None
    results = []  # (label, points, max_points, note)

    llms = read("llms.txt")
    results.append(("llms.txt present", 20 if llms else 0, 20,
                    "agents read this as a site summary" if llms else "missing: agents get no summary"))

    # JSON-LD is structured data embedded in HTML that says "this is a product, price X".
    ld = []
    for html in s.glob("*.html"):
        for m in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html.read_text(errors="ignore"), re.S):
            try: ld.append(json.loads(m))
            except ValueError: pass
    results.append(("Structured data (JSON-LD)", 20 if ld else 0, 20,
                    f"{len(ld)} block(s) found" if ld else "none: a bot must guess from prose"))

    pricing = read("pricing.md")
    has_price = bool(pricing and re.search(r"\d", pricing))
    results.append(("Machine-readable pricing", 20 if has_price else 0, 20,
                    "prices in plain text" if has_price else "no pricing file"))

    api = read("api-docs.md")
    results.append(("API docs", 20 if api else 0, 20,
                    "agents can learn how to call you" if api else "missing"))

    robots = read("robots.txt") or ""
    # Crude parse: is GPTBot blocked by a Disallow: / right after its User-agent line?
    blocked = re.search(r"User-agent:\s*GPTBot\s*\n\s*Disallow:\s*/\s*$", robots, re.I | re.M)
    if not robots:       pts, note = 5, "no robots.txt: unclear policy"
    elif blocked:        pts, note = 0, "AI crawler GPTBot is blocked"
    else:                pts, note = 20, "AI crawlers allowed"
    results.append(("AI crawler policy", pts, 20, note))
    return results

if __name__ == "__main__":
    site = sys.argv[1]
    res = check(site)
    total = sum(r[1] for r in res)
    print(f"\nAgent-readiness: {pathlib.Path(site).name}")
    for label, pts, mx, note in res:
        print(f"  [{'x' if pts == mx else ' '}] {label:<28} {pts:>2}/{mx}  {note}")
    print(f"  Score: {total}/100\n")
