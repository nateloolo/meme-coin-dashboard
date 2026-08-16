"""
MemScope Local Server
=====================
Runs a tiny local proxy server so the dashboard can fetch
CoinGecko and Binance data without CORS issues.

Usage:
    pip install requests
    python server.py --cgkey CG-xxxxxxxxxxxxxxxxxxxx

Then open: http://localhost:8765
"""
import argparse, json, urllib.request, urllib.parse, os
from http.server import HTTPServer, BaseHTTPRequestHandler

CG_BASE = "https://api.coingecko.com/api/v3"
BN_BASE = "https://api.binance.com/api/v3"

parser = argparse.ArgumentParser()
parser.add_argument("--cgkey", default=os.environ.get("COINGECKO_API_KEY",""), help="CoinGecko Demo API key")
parser.add_argument("--port",  type=int, default=8765)
args, _ = parser.parse_known_args()

DASHBOARD_HTML = open(os.path.join(os.path.dirname(__file__), "meme_coin_dashboard.html")).read()

class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *a): pass  # silence default logs

    def send_json(self, data, status=200):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", len(body))
        self.end_headers()
        self.wfile.write(body)

    def send_html(self, html):
        body = html.encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", len(body))
        self.end_headers()
        self.wfile.write(body)

    def proxy_url(self, url):
        req = urllib.request.Request(url, headers={"User-Agent": "MemScope/1.0"})
        with urllib.request.urlopen(req, timeout=15) as r:
            return json.loads(r.read())

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET")
        self.end_headers()

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path   = parsed.path
        params = dict(urllib.parse.parse_qsl(parsed.query))

        # Serve dashboard
        if path == "/" or path == "/index.html":
            self.send_html(DASHBOARD_HTML)
            return

        # Proxy: CoinGecko
        if path.startswith("/cg/"):
            cg_path = path[4:]  # strip /cg
            key = args.cgkey
            if not key:
                self.send_json({"error": "No CoinGecko API key. Restart server with --cgkey CG-xxx"}, 400)
                return
            params["x_cg_demo_api_key"] = key
            qs  = urllib.parse.urlencode(params)
            url = f"{CG_BASE}{cg_path}?{qs}"
            try:
                data = self.proxy_url(url)
                self.send_json(data)
            except Exception as e:
                self.send_json({"error": str(e)}, 502)
            return

        # Proxy: Binance
        if path.startswith("/bn/"):
            bn_path = path[4:]  # strip /bn
            qs  = urllib.parse.urlencode(params)
            url = f"{BN_BASE}{bn_path}?{qs}"
            try:
                data = self.proxy_url(url)
                self.send_json(data)
            except Exception as e:
                self.send_json({"error": str(e)}, 502)
            return

        # API key check endpoint
        if path == "/status":
            self.send_json({"ok": True, "cgkey": bool(args.cgkey), "port": args.port})
            return

        self.send_json({"error": "Not found"}, 404)

if __name__ == "__main__":
    print(f"\n  🚀 MemScope server starting...")
    if args.cgkey:
        print(f"  ✓ CoinGecko key: {args.cgkey[:8]}...")
    else:
        print(f"  ⚠  No CoinGecko key! Restart with: python server.py --cgkey CG-xxxx")
    print(f"\n  ➜  Open in browser: http://localhost:{args.port}")
    print(f"  (Press Ctrl+C to stop)\n")
    HTTPServer(("localhost", args.port), Handler).serve_forever()