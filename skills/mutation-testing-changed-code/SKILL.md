---
name: mutation-testing-changed-code
description: Determine whether a test suite would fail if changed code were wrong by introducing deliberate breaks in copies and running the tests after each break.
---

# Mutation Testing for Changed Code

Green tests prove the code passes them, not that wrong code would fail them. For each changed line or behavior, create a deliberate fault in an isolated copy, run the relevant tests, and record whether the suite notices.

## When to use

- Before calling a change tested when tests are green.
- When a review says a test passes regardless of behavior.
- After fixing a bug; prove the new test catches the old fault.
- When coverage is high but defects still escape.

## How to use

1. Identify the change set: committed, uncommitted, and untracked files relative to the base commit.
2. Select a fast, targeted test command whose exit code is the verdict. Add slower suites only if the fast suite stays green.
3. Work in isolated copies; link dependency directories only if they contain no changed files. Never mutate the original tree.
4. Generate breaks:
   - Revert each changed hunk individually.
   - Flip small operators: numbers, comparisons, signs, boolean operators, and conditions.
   - Hand-write ten domain breaks from the perspective of a user losing something: every list item, boundary, mode, ordering, neighbor field, and failure path.
5. Run tests after each break. Classify:
   - noticed: at least one test failed; record the first failing tests.
   - unnoticed: all tests stayed green. Decide whether a test is missing, the break is unobservable, or the code is unnecessary.
   - no break: code did not load; try a different break and do not count it.
   - duplicate: same resulting code; deduplicate.
   - untouched suite red: fix the baseline before counting anything.
6. For any unnoticed behavior change, add or strengthen a test, then rerun. If the break is unobservable, document why and keep or remove the code deliberately.
7. Ask a fresh reviewer or another agent to write ten additional breaks without seeing your list.
8. Report counts: breaks attempted, noticed, unnoticed, and what changed. Do not claim test strength from coverage alone.

## Traps

- A pipe or wrapper can swallow the test exit code; run the test command so its status is preserved.
- Tests may load an installed copy instead of the working copy; verify the test imports the code under change.
- Tests sharing a port, database, or file outside the copy need serial execution.
- Background processes may outlive the test run; clean them up.
- A break that prevents loading proves nothing; distinguish setup errors from test detection.

## Verification

- Baseline tests pass before any break.
- Every unnoticed break is either fixed with a stronger test or documented as unobservable.
- Report exact commands, counts, and residual gaps.
