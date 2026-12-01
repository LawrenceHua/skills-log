---
name: headless-run-receipt-triage
description: Triage hundreds of unattended agent runs from a few small receipt files to see what returned, parked, timed out, was killed or never started, without reading prompts or transcripts.
---

# Headless run receipt triage

Batch agent runs leave many folders. Reading every prompt or transcript is slow and fills your context. If each run writes a few small files, you can classify the whole batch from those.

## 1. The receipt set

Have each run folder hold:

| File | Answers |
|---|---|
| `model` | Which model was asked for, or why the run was parked |
| `attempts.log` | One timestamped line per start and end |
| `rc` | The worker's exit code |
| `report.md` | The answer, or a first line `BLOCKED: <why>` |
| `receipt.json` | Verdict, returned files with checksums, and a pointer to the runner's own call record with its checksum |

If your runs lack these, add them to the launcher first. Older runs may have only some, so mark the missing evidence as unknown.

## 2. Read exit codes as scheduling facts

Write down your runner's vocabulary and check it against real runs. A common set:

| Exit | Usual meaning | Next step |
|---|---|---|
| 0 | The worker returned. This does not mean reviewed or merged | Verify, then merge or close |
| 124 | The `timeout` command ended it | Re-queue with a smaller ask |
| 143 | Terminated by a signal, often a supervisor or seat cap | Confirm who sent it, then re-queue |
| 75 | A "try later" code your launcher uses to park before work starts | Read the parked reason |
| 1 | The work failed | Read the report, then fix or close |
| no `rc` | Never started, still running, or died without recording | Check `attempts.log` and the process list |

## 3. Summarize without opening prompts

```python
import collections, pathlib, re, sys

root = pathlib.Path(sys.argv[1])
codes, reasons = collections.Counter(), collections.Counter()
for run in sorted(p for p in root.iterdir() if p.is_dir() and not p.is_symlink()):
    rc = run / "rc"
    codes[rc.read_text().strip() if rc.is_file() else "no-rc"] += 1
    report = run / "report.md"
    if report.is_file():
        with report.open(errors="replace") as handle:
            head = handle.read(200).strip()
        if head.startswith("BLOCKED"):
            reasons[re.sub(r"\d+", "N", head.splitlines()[0])[:80]] += 1
print(dict(codes))
print(reasons.most_common(10))
```

Replacing digits with `N` groups identical failures that differ only by a count or id. State the folder scanned and the time of the scan with the totals.

## 4. Check a receipt against the runner's record

A receipt written beside the work is a claim. Compare it with a record the runner wrote elsewhere:

```python
import hashlib, json, pathlib, sys

receipt = json.loads((pathlib.Path(sys.argv[1]) / "receipt.json").read_text())
record = pathlib.Path(receipt["runner_record"])
digest = hashlib.sha256(record.read_bytes()).hexdigest()
print("MATCH" if digest == receipt["runner_record_sha256"] else "MISMATCH")
```

Rename the two fields to whatever your launcher writes. A mismatch or a missing record means the model call is unproven.

## 5. Disposition

- Returned with a report: verify the output, then merge, hand back or archive.
- Parked: re-queue after the stated condition changes, or close it and quote the reason.
- Timed out or terminated: re-queue with the cause addressed.
- Unknown: investigate before touching it.

## Never

- Never read all prompts to triage a batch.
- Never treat exit 0 as landed work.
- Never trust the model name on a parked run, because nothing was built.
- Never rerun inside the same folder. Copy it or create a new attempt folder, so the old evidence survives.

## When to use

- You have a pile of unattended agent runs and need to know their state.
- A batch reports success but little actually landed.
- Before archiving or re-queuing old runs.

## How to use

1. Copy the `headless-run-receipt-triage` folder into `~/.claude/skills/` for personal use, or `.claude/skills/` inside a project.
2. Ask Claude Code to use the skill by name.
3. Example prompts:
   - "Use the headless-run-receipt-triage skill on the run folders in this directory and give me counts, grouped blockers and what to re-queue."
   - "Use headless-run-receipt-triage to add these receipt files to my batch launcher."
