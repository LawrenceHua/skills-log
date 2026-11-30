---
name: hermetic-test-isolation
description: Keep tests, self-tests and copies of a tool away from live data and real side effects by putting the guard inside the code that writes and sends, then proving the refusal paths with controls that can fail.
---

# Hermetic test isolation

A test that reaches live state can do more damage than the bug it was meant to catch: it can send real messages, create real approval requests or overwrite real records. Common ways this happens:

- A test file runs outside the shared fixtures, so the mocks that block sending are never applied.
- A feature copy of a tool still has the live state directory hard-coded as its default.
- A debugging switch added for tests is reachable by any caller of the production service.

## 1. Map what can be touched

Before running a suite or a self-test, list every write and every outbound call the code can make: files, databases, queues, chat, email, payments, repository APIs. For each, note where the target is decided (flag, environment variable, config or hard-coded default).

## 2. Put the guard inside the writer

A fixture only protects tests that load it. Put the protection in the module that writes or sends.

- Take the state location as an explicit parameter, such as `--state-dir`.
- Prefer a design where live access must be switched on by the real service launcher. A run with no explicit target should refuse or use a temporary directory. Never default to live.
- Use test-runner markers as a second tripwire. pytest sets `PYTEST_CURRENT_TEST` while a test is running. It is not set during collection and imports, or when a test file is run as a plain script, so do not rely on it alone.
- When a test run is detected without an explicit temporary target, fail closed.
- Block outbound calls in the shared client layer, not at each call site.

## 3. Isolate every self-test

- Create a fresh temporary directory, accessible only to the current user.
- Point every store, config path and tool home at it. Check child processes too: they need the same settings.
- Give the test process fake or empty credentials, so a missed block fails to authenticate instead of succeeding.
- Where file permissions matter, assert them.
- Use the real database schema, including unique and check constraints. A stripped-down mock skips the rules production enforces.

## 4. Keep fault injection out of production

Inject faults through dependency injection or a test-only harness inside the test process. Do not add an unauthenticated query parameter, header or route to a live service that triggers failure behaviour.

## 5. Test the refusals

A suite that only checks success can pass over a guard that allows everything. Include at least:

| Control | Expected |
|---|---|
| Config or key file deleted or missing | refused |
| Config present but corrupt | refused |
| Bad or expired credential | refused |
| Path traversal in a user-supplied path | refused |
| Write attempted with no explicit test target | refused, nothing written |

The missing-file case is easy to skip: testing a wrong token proves nothing about what happens when there is no expected token to compare with.

Every stand-in must refuse wherever the real dependency would refuse.

Prove the guard can fail: in a scratch copy with fake credentials and no network, remove the guard and confirm the control turns red.

## 6. Prove nothing leaked

- For a store that only the test could write, compare it before and after: it must be unchanged.
- For a live directory that background jobs also write, do not compare the whole directory; it will change for good reasons. Tag test records with a unique run marker and require zero of them in live logs and queues.
- Check outbound services through their own records where you can.

State which stores you checked. An unchecked store is unknown, not clean.

## Never

- Never run a test, self-test or feature copy against a hard-coded live store.
- Never rely only on test fixtures to stop live writes or messages.
- Never add an open test hook to a production entry point.
- Never ship a fail-closed claim without a missing-config control.

## When to use

- Writing or running tests, self-tests or evals for code that sends messages or changes shared state.
- Running a branch or copy of an automation on the machine where the live one runs.
- A test run produced a real notification or record.

## How to use

1. Copy the `hermetic-test-isolation` folder into `~/.claude/skills/` for personal use, or `.claude/skills/` inside a project.
2. Ask Claude Code to use the skill by name.
3. Example prompts:
   - "Use the hermetic-test-isolation skill before running this test suite. List every live store and outbound call it could reach."
   - "A test just posted a real notification. Use hermetic-test-isolation to move the guard into the sender and add the refusal controls."
