"""One-time: get a TikTok refresh token for GitHub secrets. Run this on YOUR computer.

1. developers.tiktok.com → Manage apps → Create app (Web). Add products "Login Kit" and
   "Content Posting API". Scopes: user.info.basic, video.upload (drafts) and video.publish
   (direct posting). Add a Redirect URI you control, e.g. https://<you>.github.io/ — the page
   doesn't need to work; you only copy the address it lands on.
2. Submit the app for review (needed for the scopes) and, for public direct posts, the
   Content Posting API audit. Until the audit passes, direct posts are private-only, so use
   mode "draft" in config/publish.json.
3. python scripts/tiktok_auth.py CLIENT_KEY CLIENT_SECRET REDIRECT_URI
   Open the printed link, approve, then paste the FULL address your browser lands on.
4. Copy the printed values into GitHub → Settings → Secrets and variables → Actions.
"""
import secrets
import sys
import urllib.parse

import requests

SCOPES = "user.info.basic,video.upload,video.publish"


def main(key: str, secret: str, redirect: str) -> None:
    state = secrets.token_urlsafe(16)
    url = "https://www.tiktok.com/v2/auth/authorize/?" + urllib.parse.urlencode({
        "client_key": key, "scope": SCOPES, "response_type": "code",
        "redirect_uri": redirect, "state": state,
    })
    print("Open this link, sign in to the TikTok account you post from, and approve:\n\n" + url + "\n")
    landed = input("Paste the full address your browser landed on: ").strip()
    q = urllib.parse.parse_qs(urllib.parse.urlparse(landed).query)
    if q.get("state", [""])[0] != state or "code" not in q:
        sys.exit(f"Sign-in failed: {q.get('error_description') or q.get('error') or 'state mismatch'}")
    tok = requests.post("https://open.tiktokapis.com/v2/oauth/token/", timeout=30, data={
        "client_key": key, "client_secret": secret, "code": q["code"][0],
        "grant_type": "authorization_code", "redirect_uri": redirect,
    }, headers={"Content-Type": "application/x-www-form-urlencoded"}).json()
    if "refresh_token" not in tok:
        sys.exit(f"No refresh token returned: {tok}")
    print("\nAdd these as GitHub Actions secrets:\n")
    print(f"TIKTOK_CLIENT_KEY     = {key}")
    print(f"TIKTOK_CLIENT_SECRET  = {secret}")
    print(f"TIKTOK_REFRESH_TOKEN  = {tok['refresh_token']}")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
