---
name: gui-automation-preflight-gate
description: Before an agent drives a Mac's screen, keyboard or a headless browser, run a read-only preflight that never raises a permission dialog and refuses to start when permissions, the login session or the browser state are wrong.
---

# GUI automation preflight gate

Agents that click, type, screenshot or drive a browser fail in quiet, expensive ways: a permission prompt pops up with nobody to answer it, the screen is locked so every click lands on the lock screen, a scheduled job has no grant because the grant belongs to a different program, or a wedged headless browser from an earlier run holds the profile. This skill is a fail-closed gate that runs first and answers one question without side effects: **can GUI automation safely run right now, in this exact execution context?**

## The rule

Never call a permission API that can prompt (for example the accessibility check with a prompt option, or the call that requests screen-capture access) from an agent, a scheduled job or a background service. A modal dialog nobody can see stalls the window server's approval path and blocks every later job. Use only the *preflight* forms, which report status and never ask.

## Steps

1. **Check the execution context first.** Record who is running: an interactive terminal app, a scheduled background job (parent process 1), or a plain remote shell session. Permission grants on macOS belong to the *responsible executable and its code signature*, not to a shell name. A scheduled job or ad-hoc script does not inherit the grant of the terminal you tested in. Run the preflight under the exact context that will do the work.
2. **Run the non-prompting permission checks.** All of these are read-only:
   - Accessibility trust: the plain status call, no prompt option.
   - Screen-recording access: the *preflight* call, not the *request* call.
   - Input-event or automation grants if the task sends synthetic keystrokes.
3. **Check the login session.** Read the current session dictionary. Fail closed if it is missing, if the screen-locked flag is true, or if the session is not on the console. Never queue clicks or captures behind a lock screen.
4. **Treat remote shells as headless.** A plain SSH session has no window-server session and no GUI grants. Run builds and tests there; never attempt screen or input automation over plain SSH. If GUI work is needed, hand it to a process running inside the logged-in desktop session.
5. **Check for wedged browser leftovers.** List headless-browser processes older than a threshold (30 minutes is a sensible default). A long-lived one usually means a hung automation run still holding a profile or port. Report it; do not kill it from the gate.
6. **Check any local "something is blocking the UI" flag** your setup keeps, such as a guard file that records an unanswered prompt incident. Block while it is not clear.
7. **Emit a verdict.** Exit `0` and print `CLEAR` only when every check passed. Exit non-zero (use `4` for blocked) and print each failing check by name, never a bare "failed". An unreadable check is a failure, not a pass.
8. **Pair with an action policy.** The preflight says the machine *can* automate; a separate allow-list says what it *may* touch. Refuse password managers, key stores, anything destructive and any account or app the owner has not scoped in. Pin the policy file's hash and verify it before the run.

## Minimal reference preflight (Python with PyObjC)

```python
import sys, subprocess, json
from ApplicationServices import AXIsProcessTrusted
from Quartz import CGPreflightScreenCaptureAccess, CGSessionCopyCurrentDictionary

def checks():
    out = {}
    out["accessibility"] = bool(AXIsProcessTrusted())
    out["screen_recording"] = bool(CGPreflightScreenCaptureAccess())
    sess = CGSessionCopyCurrentDictionary()
    out["session_present"] = sess is not None
    out["screen_unlocked"] = bool(sess) and not sess.get("CGSSessionScreenIsLocked", False)
    out["on_console"] = bool(sess) and bool(sess.get("kCGSSessionOnConsoleKey", False))
    ps = subprocess.run(["ps", "-axo", "etimes=,comm="], capture_output=True, text=True).stdout
    stale = [l for l in ps.splitlines() if "headless" in l.lower() and int(l.split()[0]) > 1800]
    out["no_stale_headless_browser"] = not stale
    return out

r = checks()
print(json.dumps(r, indent=2))
sys.exit(0 if all(r.values()) else 4)
```

Adapt the process filter to your browser. Add your own guard-file check for step 6.

## Prove the gate can fail

Write a self-test that simulates each failure and asserts a non-zero exit with no dialog raised: accessibility untrusted, screen recording denied, screen locked, no console session, stale headless browser, missing state file. A gate that has only ever printed `CLEAR` is untested.

## Never

- Never call a permission-requesting API from an unattended context.
- Never report `CLEAR` when any check could not be read.
- Never assume the grant you tested in a terminal applies to a scheduled job.
- Never automate the GUI over plain SSH or behind a lock screen.
- Never kill a browser process from the gate itself; report and let a separate, owner-approved step clean up.

## When to use

- Before any computer-use, screenshot, accessibility or synthetic-input automation on macOS.
- Before scheduling an unattended job that touches the GUI or a headed or headless browser.
- When GUI automation "does nothing", hangs on the first click, or works in your terminal but not as a scheduled job.

## How to use

1. Copy this folder to `~/.claude/skills/gui-automation-preflight-gate/` for personal use, or to `.claude/skills/gui-automation-preflight-gate/` inside a project.
2. Ask Claude Code to use the `gui-automation-preflight-gate` skill by name.
3. Example prompts:
   - "Use gui-automation-preflight-gate to build a preflight script for my nightly screenshot job and a self-test that proves each failure path exits non-zero."
   - "My scheduled automation clicks nothing but works from my terminal. Use gui-automation-preflight-gate to work out which grant or session check is failing."
