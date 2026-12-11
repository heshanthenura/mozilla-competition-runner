import json
import os
import re
import sys
import urllib.error
import urllib.request
import zipfile

submission_id = os.environ.get("SUBMISSION_ID", "")
api_url = os.environ.get("API_URL", "").rstrip("/")
api_secret = os.environ.get("API_SECRET", "")
MAX_ZIP_BYTES = 50_000_000

UUID_RE = re.compile(
    r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}"
)


def fail(message):
    print(f"::error::{message}")
    sys.exit(1)


if not submission_id or not api_url:
    fail("SUBMISSION_ID and API_URL must be set")
if not UUID_RE.fullmatch(submission_id):
    fail("SUBMISSION_ID is not a UUID")

headers = {"User-Agent": "mozilla-grader-runner"}
if api_secret:
    headers["x-api-secret"] = api_secret

req = urllib.request.Request(
    f"{api_url}/submission/{submission_id}/environment", headers=headers
)
try:
    with urllib.request.urlopen(req, timeout=30) as resp:
        signed_url = json.loads(resp.read())["url"]
except urllib.error.HTTPError as e:
    fail(f"API answered HTTP {e.code} for the environment link")
except urllib.error.URLError as e:
    fail(f"could not reach the API: {e.reason}")
except (ValueError, KeyError, TypeError):
    fail("API reply has no 'url'")

# hide the signed link in the logs before anything else touches it
print(f"::add-mask::{signed_url}")
if not (signed_url.startswith("https://") or signed_url.startswith("http://127.0.0.1")):
    fail("signed URL is not https")

# 2. download it straight away: the link lasts only about 60 seconds.
#    No secret here: this goes to Supabase, a different host.
req = urllib.request.Request(signed_url, headers={"User-Agent": "mozilla-grader-runner"})
total = 0
try:
    with urllib.request.urlopen(req, timeout=60) as resp, open("environment.zip", "wb") as f:
        while chunk := resp.read(65536):
            total += len(chunk)
            if total > MAX_ZIP_BYTES:
                fail(f"environment zip is bigger than {MAX_ZIP_BYTES} bytes")
            f.write(chunk)
except urllib.error.HTTPError as e:
    fail(f"environment download failed: HTTP {e.code} (link expired?)")
except urllib.error.URLError as e:
    fail(f"environment download failed: {e.reason}")

if not zipfile.is_zipfile("environment.zip"):
    fail("environment.zip is not a valid zip file")

print(f"saved environment.zip ({total} bytes)")
