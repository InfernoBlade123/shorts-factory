"""One-time: get a YouTube refresh token for GitHub secrets. Run this on YOUR computer.

1. Google Cloud console → new project → enable "YouTube Data API v3".
2. OAuth consent screen → External → add yourself as a test user → then PUBLISH the app
   ("In production"). In "Testing" mode Google expires refresh tokens after 7 days.
3. Credentials → Create OAuth client ID → "Desktop app" → download the JSON.
4. python scripts/youtube_auth.py path/to/client_secret.json
   A browser opens; sign in with the Google account that owns the channel and allow access.
5. Copy the three printed values into GitHub → Settings → Secrets and variables → Actions.
"""
import http.server
import json
import secrets
import sys
import urllib.parse
import webbrowser

import requests

SCOPE = "https://www.googleapis.com/auth/youtube.upload"
PORT = 8765


def main(path: str) -> None:
    cfg = json.load(open(path))
    cfg = cfg.get("installed") or cfg.get("web")
    redirect = f"http://127.0.0.1:{PORT}"
    state = secrets.token_urlsafe(16)
    url = "https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode({
        "client_id": cfg["client_id"], "redirect_uri": redirect, "response_type": "code",
        "scope": SCOPE, "access_type": "offline", "prompt": "consent", "state": state,
    })
    got = {}

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            got.update({k: v[0] for k, v in q.items()})
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"Done - you can close this tab and go back to the terminal.")

        def log_message(self, *a):
            pass

    print("Opening your browser. If it doesn't open, visit:\n" + url)
    webbrowser.open(url)
    server = http.server.HTTPServer(("127.0.0.1", PORT), Handler)
    while "code" not in got and "error" not in got:
        server.handle_request()
    if got.get("state") != state or "code" not in got:
        sys.exit(f"Sign-in failed: {got.get('error', 'state mismatch')}")
    tok = requests.post("https://oauth2.googleapis.com/token", data={
        "code": got["code"], "client_id": cfg["client_id"], "client_secret": cfg["client_secret"],
        "redirect_uri": redirect, "grant_type": "authorization_code",
    }, timeout=30).json()
    if "refresh_token" not in tok:
        sys.exit(f"No refresh token returned: {tok}")
    print("\nAdd these as GitHub Actions secrets:\n")
    print(f"YT_CLIENT_ID      = {cfg['client_id']}")
    print(f"YT_CLIENT_SECRET  = {cfg['client_secret']}")
    print(f"YT_REFRESH_TOKEN  = {tok['refresh_token']}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
