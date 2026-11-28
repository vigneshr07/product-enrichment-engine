"""Shared helpers for talking to Icecat: read the login, download files."""

import gzip
import shutil
import urllib.request
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT / "data" / "raw" / "icecat"  # gitignored


def load_env(path=PROJECT / ".env"):
    """Read KEY=value lines from .env. Strips surrounding quotes."""
    env = {}
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        env[key.strip()] = value.strip().strip('"').strip("'")
    return env


def credentials():
    env = load_env()
    username, token = env.get("ICECAT_USERNAME"), env.get("ICECAT_API_TOKEN")
    if not username or not token:
        raise SystemExit("ICECAT_USERNAME or ICECAT_API_TOKEN is empty in .env")
    return username, token


def download(url, dest, unzip=True):
    """Download url to dest (token in a header). Skips if dest already exists.

    If the file is gzipped and unzip is True, saves the unzipped version.
    """
    dest = Path(dest)
    if dest.exists():
        print(f"already downloaded: {dest.relative_to(PROJECT)}")
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    _, token = credentials()
    request = urllib.request.Request(url, headers={"api-token": token})
    tmp = dest.with_suffix(dest.suffix + ".part")
    with urllib.request.urlopen(request, timeout=120) as response, open(tmp, "wb") as out:
        source = gzip.GzipFile(fileobj=response) if (unzip and url.endswith(".gz")) else response
        shutil.copyfileobj(source, out)
    tmp.rename(dest)  # only a complete download gets the real name
    print(f"downloaded: {dest.relative_to(PROJECT)} ({dest.stat().st_size / 1e6:.1f} MB)")
    return dest
