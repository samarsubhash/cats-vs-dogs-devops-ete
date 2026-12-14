import json
import os
import socket
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

APP_VERSION = os.environ.get("APP_VERSION", "v3.0")
APP_ENV = os.environ.get("APP_ENV", "production")
VOTES = {"cats": 12, "dogs": 15}
LOCK = threading.Lock()

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Cats vs Dogs — Kubernetes Voting App</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: __BG__;
      color: #1e293b;
      min-height: 100vh;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 24px;
    }
    .card {
      background: #ffffff;
      border-radius: 16px;
      box-shadow: 0 12px 32px rgba(15, 23, 42, 0.12);
      max-width: 680px;
      width: 100%;
      padding: 36px;
      border: 1px solid #e2e8f0;
    }
    .header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 24px;
      padding-bottom: 16px;
      border-bottom: 1px solid #e2e8f0;
    }
    h1 { font-size: 26px; font-weight: 700; color: #0f172a; }
    .badge {
      background: __BADGE_BG__;
      color: __BADGE_FG__;
      padding: 6px 14px;
      border-radius: 999px;
      font-size: 13px;
      font-weight: 700;
      letter-spacing: 0.4px;
    }
    .subtitle {
      color: #475569;
      font-size: 15px;
      margin-bottom: 28px;
    }
    .grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 20px;
      margin-bottom: 28px;
    }
    .vote-box {
      border: 2px solid #cbd5e1;
      border-radius: 12px;
      padding: 24px;
      text-align: center;
      background: #f8fafc;
    }
    .emoji { font-size: 48px; margin-bottom: 10px; }
    .label { font-size: 20px; font-weight: 700; margin-bottom: 6px; }
    .count { font-size: 28px; font-weight: 800; color: #0f172a; margin-bottom: 14px; }
    button {
      width: 100%;
      padding: 12px 16px;
      border: none;
      border-radius: 8px;
      font-size: 15px;
      font-weight: 600;
      cursor: pointer;
      color: #fff;
    }
    .btn-cats { background: #2563eb; }
    .btn-dogs { background: #059669; }
    .bar-wrap {
      background: #e2e8f0;
      border-radius: 999px;
      height: 14px;
      overflow: hidden;
      display: flex;
      margin-bottom: 24px;
    }
    .bar-cats { background: #2563eb; height: 100%; }
    .bar-dogs { background: #059669; height: 100%; }
    .meta {
      background: #f1f5f9;
      border-radius: 10px;
      padding: 14px 18px;
      font-size: 13px;
      color: #334155;
      display: flex;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 8px;
    }
    .meta strong { color: #0f172a; }
    .status-pill {
      display: inline-block;
      background: #dcfce7;
      color: #166534;
      padding: 2px 8px;
      border-radius: 6px;
      font-weight: 600;
    }
  </style>
</head>
<body>
  <div class="card">
    <div class="header">
      <h1>Cats vs Dogs</h1>
      <span class="badge">Version __VERSION__</span>
    </div>
    <p class="subtitle">__SUBTITLE__</p>
    <div class="grid">
      <div class="vote-box cats">
        <div class="emoji">&#128049;</div>
        <div class="label">Cats</div>
        <div class="count" id="cats-count">__CATS__</div>
        <button class="btn-cats" onclick="vote('cats')">Vote Cats</button>
      </div>
      <div class="vote-box dogs">
        <div class="emoji">&#128054;</div>
        <div class="label">Dogs</div>
        <div class="count" id="dogs-count">__DOGS__</div>
        <button class="btn-dogs" onclick="vote('dogs')">Vote Dogs</button>
      </div>
    </div>
    <div class="bar-wrap">
      <div class="bar-cats" id="bar-cats" style="width: __CAT_PCT__%"></div>
      <div class="bar-dogs" id="bar-dogs" style="width: __DOG_PCT__%"></div>
    </div>
    <div class="meta">
      <div>Serving Pod: <strong>__HOSTNAME__</strong></div>
      <div>Env: <strong>__ENV__</strong></div>
      <div>Status: <span class="status-pill">CI/CD Verified &amp; Accessible</span></div>
      <div>Release: <strong>__VERSION__</strong></div>
    </div>
  </div>
  <script>
    async function vote(choice) {
      const res = await fetch('/vote?choice=' + choice, { method: 'POST' });
      const data = await res.json();
      document.getElementById('cats-count').textContent = data.cats;
      document.getElementById('dogs-count').textContent = data.dogs;
      const total = data.cats + data.dogs || 1;
      document.getElementById('bar-cats').style.width = ((data.cats / total) * 100).toFixed(1) + '%';
      document.getElementById('bar-dogs').style.width = ((data.dogs / total) * 100).toFixed(1) + '%';
    }
  </script>
</body>
</html>
"""


class AppHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        return

    def do_GET(self):
        if self.path == "/healthz":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "ok", "version": APP_VERSION, "env": APP_ENV}).encode())
            return

        with LOCK:
            cats = VOTES["cats"]
            dogs = VOTES["dogs"]

        total = cats + dogs or 1
        cat_pct = round((cats / total) * 100, 1)
        dog_pct = round(100 - cat_pct, 1)
        is_v3 = APP_VERSION.startswith("v3") or APP_VERSION.startswith("3")
        is_v2 = APP_VERSION.startswith("v2") or APP_VERSION.startswith("2")

        if is_v3:
            bg = "linear-gradient(135deg, #f0fdf4 0%, #eff6ff 100%)"
            badge_bg = "#dcfce7"
            badge_fg = "#15803d"
            subtitle = "CI/CD Automated Release (v3.0) — Deployed via GitHub Actions to Kubernetes."
        elif is_v2:
            bg = "linear-gradient(135deg, #ecfeff 0%, #eff6ff 100%)"
            badge_bg = "#dbeafe"
            badge_fg = "#1d4ed8"
            subtitle = "Updated Release (v2.0) — High-Availability Kubernetes Deployment (Rolling Update Verified)."
        else:
            bg = "#f1f5f9"
            badge_bg = "#e2e8f0"
            badge_fg = "#334155"
            subtitle = "Cast your vote! Deployed on Kubernetes Cluster (v1.0)."

        html = (
            HTML_TEMPLATE
            .replace("__VERSION__", APP_VERSION)
            .replace("__ENV__", APP_ENV)
            .replace("__HOSTNAME__", socket.gethostname())
            .replace("__CATS__", str(cats))
            .replace("__DOGS__", str(dogs))
            .replace("__CAT_PCT__", str(cat_pct))
            .replace("__DOG_PCT__", str(dog_pct))
            .replace("__BG__", bg)
            .replace("__BADGE_BG__", badge_bg)
            .replace("__BADGE_FG__", badge_fg)
            .replace("__SUBTITLE__", subtitle)
        )

        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(html.encode("utf-8"))

    def do_POST(self):
        if self.path.startswith("/vote"):
            choice = "cats" if "choice=cats" in self.path else "dogs"
            with LOCK:
                VOTES[choice] += 1
                payload = {"cats": VOTES["cats"], "dogs": VOTES["dogs"], "version": APP_VERSION}
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(payload).encode())
            return
        self.send_response(404)
        self.end_headers()


def create_server(host="0.0.0.0", port=8080):
    return HTTPServer((host, port), AppHandler)


if __name__ == "__main__":
    server = create_server()
    print(f"Cats vs Dogs ({APP_VERSION}) listening on :8080")
    server.serve_forever()
