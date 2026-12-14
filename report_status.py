import json
import os
import re
import sys
import urllib.error
import urllib.request
from typing import NoReturn

UUID_RE = re.compile(
    r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}"
)


def fail(message) -> NoReturn:
    print(f"::error::{message}")
    sys.exit(1)


def send(body):
    """POST body ({"status": ..., "details": ...}) to /submission/<id>/result."""
    submission_id = os.environ.get("SUBMISSION_ID", "")
    api_url = os.environ.get("API_URL", "").rstrip("/")
    api_secret = os.environ.get("API_SECRET", "")

    if not submission_id or not api_url:
        fail("SUBMISSION_ID and API_URL must be set")
    if not UUID_RE.fullmatch(submission_id):
        fail("SUBMISSION_ID is not a UUID")

    headers = {"User-Agent": "mozilla-grader-runner", "Content-Type": "application/json"}
    if api_secret:
        headers["x-api-secret"] = api_secret

    status = body["status"]
    req = urllib.request.Request(
        f"{api_url}/submission/{submission_id}/result",
        data=json.dumps(body).encode(),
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


if __name__ == "__main__":
    if len(sys.argv) != 2:
        fail("usage: report_status.py <status>")
    send({"status": sys.argv[1]})
