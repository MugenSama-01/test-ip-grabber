import os
from datetime import datetime, timezone
import requests
from flask import Flask, redirect, request

app = Flask(__name__)

REDIRECT_URL = "https://example.com"
GIST_ID = os.environ.get("GIST_ID")
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN")
FILENAME = "ips.txt"


def append_to_gist(entry: str):
    if not GIST_ID or not GITHUB_TOKEN:
        print("Missing GIST_ID or GITHUB_TOKEN", flush=True)
        return

    url = f"https://api.github.com/gists/{GIST_ID}"
    headers = {
        "Authorization": f"Bearer {GITHUB_TOKEN}",
        "Accept": "application/vnd.github+json",
    }

    # 1. Read the current file content
    res = requests.get(url, headers=headers, timeout=5)
    if res.status_code != 200:
        print(f"Failed to read gist: {res.status_code}", flush=True)
        return

    files = res.json().get("files", {})
    existing_content = files.get(FILENAME, {}).get("content", "")

    # 2. Append the new line to the end and save
    updated_content = existing_content + entry
    requests.patch(
        url,
        headers=headers,
        json={"files": {FILENAME: {"content": updated_content}}},
        timeout=5,
    )


@app.route("/", defaults={"path": ""})
@app.route("/<path:path>")
def catch_all(path):
    forwarded = request.headers.get("X-Forwarded-For", "")
    ip = forwarded.split(",")[0].strip() if forwarded else request.remote_addr

    user_agent = request.headers.get("User-Agent", "Unknown")
    city = request.headers.get("X-Vercel-IP-City", "Unknown")
    region = request.headers.get("X-Vercel-IP-Country-Region", "Unknown")
    country = request.headers.get("X-Vercel-IP-Country", "Unknown")
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    entry = (
        f"[{timestamp}] IP: {ip} | Location: {city}, {region}, {country} "
        f"| Path: /{path} | UA: {user_agent}\n"
    )

    append_to_gist(entry)
    return redirect(REDIRECT_URL, code=302)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080, debug=True)
