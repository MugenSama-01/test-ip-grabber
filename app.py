from datetime import datetime, timezone
from pathlib import Path
from flask import Flask, Response, redirect, request

app = Flask(__name__)

REDIRECT_URL = "https://example.com"
LOG_FILE = Path("/tmp/ips.txt")


@app.route("/view-logs")
def view_logs():
    if not LOG_FILE.exists():
        return Response("No logs recorded yet.", mimetype="text/plain")
    return Response(LOG_FILE.read_text(encoding="utf-8"), mimetype="text/plain")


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

    with LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(entry)

    print(entry, end="", flush=True)
    return redirect(REDIRECT_URL, code=302)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080, debug=True)
