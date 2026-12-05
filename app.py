from datetime import datetime, timezone
from flask import Flask, redirect, request

app = Flask(__name__)

# Change this to whatever URL you want the phone to land on
REDIRECT_URL = "https://example.com"


@app.route("/", defaults={"path": ""})
@app.route("/<path:path>")
def catch_all(path):
    # X-Forwarded-For can contain a comma-separated chain; the first IP is the client
    forwarded = request.headers.get("X-Forwarded-For", "")
    ip = forwarded.split(",")[0].strip() if forwarded else request.remote_addr

    user_agent = request.headers.get("User-Agent", "Unknown")
    city = request.headers.get("X-Vercel-IP-City", "Unknown")
    region = request.headers.get("X-Vercel-IP-Country-Region", "Unknown")
    country = request.headers.get("X-Vercel-IP-Country", "Unknown")
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    print(
        f"[{timestamp}] HIT | IP: {ip} | Location: {city}, {region}, {country} "
        f"| Path: /{path} | UA: {user_agent}",
        flush=True,
    )

    return redirect(REDIRECT_URL, code=302)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080, debug=True)
