import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

submission_id = os.environ.get("SUBMISSION_ID", "")
api_url = os.environ.get("API_URL", "").rstrip("/")
api_secret = os.environ.get("API_SECRET", "")

if not submission_id:
    print("::error::SUBMISSION_ID is not set")
    sys.exit(1)

if not submission_id or not api_url:
    print("::error::SUBMISSION_ID and API_URL must be set")
    sys.exit(1)

url = f"{api_url}/submission/{submission_id}"

headers = {"User-Agent": "mozilla-grader-runner"}
if api_secret:
    headers["x-api-secret"] = api_secret

req = urllib.request.Request(url, headers=headers)

try:
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read())
except urllib.error.HTTPError as e:
    print(f"::error::API answered HTTP {e.code}")
    sys.exit(1)
except urllib.error.URLError as e:
    print(f"::error::could not reach the API: {e.reason}")
    sys.exit(1)

patch = data["answer"].replace("\r\n", "\n").encode("utf-8")  # forms send CRLF

Path("fix.patch").write_bytes(patch)
Path("ticket_id").write_text(data["ticket_id"])

print(f"saved fix.patch ({len(patch)} bytes)")
