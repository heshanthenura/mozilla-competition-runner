import json
import os
import re
import sys
import urllib.error
import urllib.request
from typing import NoReturn

submission_id = os.environ.get("SUBMISSION_ID", "")
api_url = os.environ.get("API_URL", "").rstrip("/")
api_secret = os.environ.get("API_SECRET", "")

UUID_RE = re.compile(
    r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}"
)


def fail(message) -> NoReturn:
    print(f"::error::{message}")
    sys.exit(1)


if len(sys.argv) != 2:
    fail("usage: report_status.py <status>")
status = sys.argv[1]

if not submission_id or not api_url:
    fail("SUBMISSION_ID and API_URL must be set")
if not UUID_RE.fullmatch(submission_id):
    fail("SUBMISSION_ID is not a UUID")

headers = {"User-Agent": "mozilla-grader-runner", "Content-Type": "application/json"}
if api_secret:
    headers["x-api-secret"] = api_secret

req = urllib.request.Request(
    f"{api_url}/submission/{submission_id}/result",
    data=json.dumps({"status": status}).encode(),
    headers=headers,
    method="POST",
)
try:
    with urllib.request.urlopen(req, timeout=30) as resp:
        print(f"reported status '{status}' (HTTP {resp.status})")
except urllib.error.HTTPError as e:
    fail(f"API answered HTTP {e.code} when reporting status '{status}'")
except urllib.error.URLError as e:
    fail(f"could not reach the API: {e.reason}")
