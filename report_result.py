import json
import os
import sys

from report_status import fail, send

FINAL_STATUSES = ("accepted", "rejected", "error")
MAX_DETAILS = 10_000


def error(reason):
    return {"status": "error", "details": {"reason": reason}}


def read_result(path):
    """Return the body to send, built from the evaluation's result.json."""
    try:
        with open(path) as f:
            result = json.load(f)
    except OSError:
        return error("the evaluation did not write result.json")
    except ValueError:
        return error("result.json is not valid JSON")

    if not isinstance(result, dict) or result.get("status") not in FINAL_STATUSES:
        return error("result.json has no valid status")

    body = {"status": result["status"]}
    if "details" in result:
        if len(json.dumps(result["details"])) > MAX_DETAILS:
            body["details"] = {"reason": "details were too large to send"}
        else:
            body["details"] = result["details"]
    return body


if len(sys.argv) != 2:
    fail("usage: report_result.py <result.json>")

if os.environ.get("PATCH_OUTCOME") == "failure":
    body = error("patch does not apply")
elif os.environ.get("PREPARE_RESULT", "success") != "success":
    body = error("runner error")
elif os.environ.get("EXECUTE_RESULT", "success") != "success":
    body = error("runner error")
else:
    body = read_result(sys.argv[1])

send(body)
