"""Fetch a few sample monitors from Open Icecat and save the raw answers.

Purpose (Phase 0): see which of our 8 fields Icecat actually has.
Uses only Python's built-in tools. Reads the login from .env.
"""

import json
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
OUT_DIR = PROJECT / "data" / "raw" / "icecat"  # gitignored

# Monitors from the toy golden set: (brand, model number)
SAMPLES = [
    ("Dell", "P2425H"),
    ("Dell", "U2520D"),
    ("BenQ", "GW2790Q"),
    ("Samsung", "LS27FG502SWXXL"),
    ("MSI", "MAG 245F X24"),
]


def load_env(path):
    """Read KEY=value lines from .env. Strips surrounding quotes."""
    env = {}
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        env[key.strip()] = value.strip().strip('"').strip("'")
    return env


def fetch(brand, code, username, token):
    """Ask Icecat for one product. Returns (http_status, parsed_json)."""
    params = urllib.parse.urlencode({
        "lang": "EN",
        "shopname": username,
        "Brand": brand,
        "ProductCode": code,
        "content": "generalinfo,featuregroups",
    })
    request = urllib.request.Request(
        "https://live.icecat.biz/api?" + params,
        headers={"api-token": token},  # token goes in a header, never the URL
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.status, json.load(response)
    except urllib.error.HTTPError as error:  # Icecat sends error details as JSON
        body = error.read().decode("utf-8", "replace")
        try:
            return error.code, json.loads(body)
        except json.JSONDecodeError:
            return error.code, {"Message": body[:200]}


def main():
    env = load_env(PROJECT / ".env")
    username, token = env.get("ICECAT_USERNAME"), env.get("ICECAT_API_TOKEN")
    if not username or not token:
        raise SystemExit("ICECAT_USERNAME or ICECAT_API_TOKEN is empty in .env")

    OUT_DIR.mkdir(parents=True, exist_ok=True)

    for brand, code in SAMPLES:
        status, body = fetch(brand, code, username, token)
        filename = f"{brand}_{code}".replace(" ", "-").replace("/", "-") + ".json"
        (OUT_DIR / filename).write_text(json.dumps(body, indent=2))

        if body.get("msg") == "OK":
            data = body["data"]
            n_specs = sum(len(g.get("Features", [])) for g in data.get("FeaturesGroups", []))
            title = data.get("GeneralInfo", {}).get("Title", "")
            print(f"FOUND     {brand} {code}: {title} ({n_specs} specs)")
        else:
            reason = body.get("Message") or body.get("Error") or "unknown"
            print(f"NOT FOUND {brand} {code}: HTTP {status}, "
                  f"StatusCode {body.get('StatusCode', '-')}: {reason}")

    print(f"\nRaw answers saved in {OUT_DIR.relative_to(PROJECT)}/")


if __name__ == "__main__":
    main()
