# mozilla-competition-runner

Grades a submission: downloads its `fix.patch`, applies it to the ticket's environment, runs the ticket's evaluation, and sends the result to the API.

## How a run works

1. **prepare:** marks the submission `running`, unzips `environment.zip` into `work/`, applies `fix.patch`, then unzips `evaluation.zip` into `work/`.
2. **execute:** runs `bash work/execute.sh`.
3. **report:** sends `work/result.json` to `POST /submission/<id>/result`.

## Rules for evaluations

`evaluation.zip` must:

- have `execute.sh` at the top level of the zip, not inside a folder
- not contain files with the same names as the app's files

`execute.sh` gets `ENV_DIR`, the folder with the patched app, and must write `result.json` next to itself:

```json
{
  "status": "accepted",
  "details": { "passed": 4, "failed": 0, "log": "4 passed in 0.02s" }
}
```

| `status` | Meaning |
|---|---|
| `accepted` | tests ran and passed |
| `rejected` | tests ran and failed |
| `error` | grading itself broke |

`details` is optional, can be any JSON, and is only logged.

`result.json` decides the result, not the exit code. If it is missing or invalid, or the patch does not apply, the runner sends `error`.
