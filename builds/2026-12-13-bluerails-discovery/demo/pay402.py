"""No-key mock of a pay-per-request flow using HTTP 402 (Payment Required).
A tiny seller server and an agent run in one process. No real money, no network
beyond localhost. The 'payment' is a fake signed token, NOT the real x402 format."""
import hashlib, json, threading, urllib.request, urllib.error
from http.server import BaseHTTPRequestHandler, HTTPServer

PRICE = "0.001"   # USD per call, the sub-cent figure quoted in listings
SECRET = "demo-only"
LEDGER = []       # the seller's record of settled payments

def sign(nonce): return hashlib.sha256((SECRET + nonce).encode()).hexdigest()[:16]

class Seller(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        pay = self.headers.get("X-Payment")
        if not pay:
            # Step 1: no proof of payment, so answer 402 and say what it costs.
            body = json.dumps({"price_usd": PRICE, "pay_to": "seller-demo", "nonce": "n1"}).encode()
            self.send_response(402)
        elif pay == sign("n1"):
            LEDGER.append(PRICE)
            body = json.dumps({"sku": "house-blend", "in_stock": True, "price_usd": "12.00"}).encode()
            self.send_response(200)
        else:
            body = b'{"error":"bad payment"}'; self.send_response(402)
        self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(body)

def agent(url, budget):
    print(f"AGENT: GET {url}")
    try:
        urllib.request.urlopen(url)
    except urllib.error.HTTPError as e:
        offer = json.load(e)
        print(f"SELLER: {e.code} Payment Required, price {offer['price_usd']} USD")
        if float(offer["price_usd"]) > budget:
            print("AGENT: over budget, walking away"); return
        print(f"AGENT: within budget {budget}, paying and retrying")
        token = sign(offer["nonce"])  # stand-in for a real signed payment
        req = urllib.request.Request(url, headers={"X-Payment": token})
        r = urllib.request.urlopen(req)
        print(f"SELLER: {r.status} OK {r.read().decode()}")

if __name__ == "__main__":
    srv = HTTPServer(("127.0.0.1", 0), Seller)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_port}/api/stock?sku=house-blend"
    print("--- Agent with a 0.01 USD budget ---"); agent(url, 0.01)
    print("\n--- Agent with a 0.0001 USD budget ---"); agent(url, 0.0001)
    print(f"\nSeller ledger: {len(LEDGER)} paid call(s), total {sum(map(float, LEDGER)):.3f} USD")
    srv.shutdown()
