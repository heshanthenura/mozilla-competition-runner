import io
import json
import os
import re
import sys
import urllib.error
import urllib.request
import zipfile
from pathlib import Path
from typing import NoReturn

submission_id = os.environ.get("SUBMISSION_ID", "")
api_url = os.environ.get("API_URL", "").rstrip("/")
api_secret = os.environ.get("API_SECRET", "")
MAX_BYTES = 50_000_000

UUID_RE = re.compile(
    r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}"
)


def fail(message) -> NoReturn:
    print(f"::error::{message}")
    sys.exit(1)


def download(url, headers, what):
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            body = resp.read(MAX_BYTES + 1)
    except urllib.error.HTTPError as e:
        fail(f"{what} failed: HTTP {e.code}")
    except urllib.error.URLError as e:
        fail(f"{what} failed: {e.reason}")
    if len(body) > MAX_BYTES:
        fail(f"{what} is bigger than {MAX_BYTES} bytes")
    return body


if not submission_id or not api_url:
    fail("SUBMISSION_ID and API_URL must be set")
if not UUID_RE.fullmatch(submission_id):
    fail("SUBMISSION_ID is not a UUID")

headers = {"User-Agent": "mozilla-grader-runner"}
if api_secret:
    headers["x-api-secret"] = api_secret

body = download(
    f"{api_url}/submission/{submission_id}/evaluation", headers, "evaluation request"
)

try:
    data = json.loads(body)
except ValueError:
    data = None

if isinstance(data, dict) and isinstance(data.get("url"), str):
    signed_url = data["url"]
    print(f"::add-mask::{signed_url}")
    if not (signed_url.startswith("https://") or signed_url.startswith("http://127.0.0.1")):
        fail("signed URL is not https")
    body = download(
        signed_url, {"User-Agent": "mozilla-grader-runner"}, "evaluation download"
    )

name = "evaluation.zip" if zipfile.is_zipfile(io.BytesIO(body)) else "evaluation.json"
Path(name).write_bytes(body)

print(f"saved {name} ({len(body)} bytes)")
