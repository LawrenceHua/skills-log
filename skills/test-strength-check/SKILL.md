---
name: test-strength-check
description: Measure whether tests would fail when changed code is deliberately broken, using mutation testing on changed lines in isolated copies.
---

# Test Strength Check

Green tests say the code passes them, not that wrong code would fail them. Break the changed code on purpose, one break at a time, and run the tests after each break.

## When to use

- Before calling a change tested or ready for review.
- When a review says a test passes no matter what happens.
- When everything is green but a user-visible behavior is still broken.
- When a change touches parsing, pricing, permissions, billing, limits, scheduling, or edge-case handling.

## How to use

1. **Define the change set.** Use everything since the branch left the base revision: committed, uncommitted, and new untracked files.
2. **Run a fast self-test if the mutation helper provides one.** Confirm the harness can detect a known break before trusting results.
3. **Choose a targeted test command.** Prefer the few test files that cover the change so each run takes seconds. Provide slower suites only as a fallback when the fast set stays green.
4. **Create isolated copies.** Apply each break in a copy, not in the live working tree. Link large dependency folders only when they contain nothing being changed, and remember that writes through links or outside the folder are real.
5. **Run mechanical breaks.** Revert each changed piece once, then try small slips in changed lines: change a number, comparison, sign, boolean operator, or condition.
6. **Add domain-specific breaks from the failure viewpoint.** Break one member of every list or table, the first and last edge, the limit itself, zero, empty input, missing settings, each execution mode, order of operations, similar-field confusion, and failure paths such as timeout, partial response, or refusal.
7. **Have a fresh agent write additional breaks.** The author's breaks are limited by what the author already thought of. Give a fresh reviewer the change and the tool without your list, and ask it to assume the tests are weak.
8. **Interpret results precisely.** `noticed` means a test failed. `UNNOTICED` means every test stayed green: either a test is missing, the break changes nothing observable, or the line is unnecessary. `no break` means the code did not load and proves nothing. `twice` means duplicate code shape and is not counted. `no fit` means the replacement target was missing or ambiguous. `not undone` means a new, deleted, or moved file cannot be reverted this way.
9. **Fix or explain every unnoticed break.** Add a failing test, remove unnecessary code, or record that the change is unobservable and why.
10. **Treat baseline red as invalid.** If untouched code is already failing, repair the tests or reduce workers before counting any mutation result. A run where no test loads the changed file or the command swallows exit codes is also invalid.

## Never

- Never trust a mutation run whose untouched baseline is red.
- Never count duplicate breaks or unloadable breaks as noticed.
- Never run mutation testing directly in the live working tree.
- Never assume linked dependency folders are read-only; writes through them are real.
- Never rely only on the author's own list of breaks.
