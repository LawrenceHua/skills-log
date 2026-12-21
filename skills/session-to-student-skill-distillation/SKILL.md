---
name: session-to-student-skill-distillation
description: Turn one good agent session into a skill that a weaker or cheaper model can follow to reproduce the task, by looping write-skill, run-student, compare-to-reference, fix-skill until the user accepts the result.
---

# Session to student skill distillation

You are the **teacher**. A session just went well and is the **reference**. A **student** is a named agent harness plus a named model (often cheaper, smaller or open-weight). The goal is a skill that lets the student do the same task from the same starting state, with the same prompt, and get a result that is as good. You do not stop at a draft: you test the skill on the student, look at what it actually did, fix the skill where the student went wrong, and test again. The **user** makes the final pass/fail call.

## 0. Settle the inputs

Get these from the conversation; ask only for what is missing.

| Input | Default |
|---|---|
| Student harness + model | Must be named by the user |
| Reference session | The current session's transcript |
| Task prompt | The first user message of the reference, **verbatim**. Do not improve it: the student gets the same prompt |
| Starting state | The commit the reference started from, or an empty directory |
| Where the reference result lives | The reference's working directory |

If the reference began from uncommitted changes, commit them to a throwaway branch so the start can be reproduced. If the task depends on things outside the repo (a service, a dataset, a GPU box), write down how every trial gets a clean copy. A trial that starts dirty cannot be judged.

## 1. Check the student works at all

Run a one-minute smoke task through the student harness first ("create a file containing hi, then reply DONE"). A wrong model id, missing key or dead server will otherwise look like a skill failure.

## 2. Build the run folder

Keep everything for the run in one private folder: the prompt, the reference transcript and a readable summary of it, the acceptance list, the check script, the skill under test, and a ledger of every trial. Treat raw transcripts as private; never publish or commit them.

Read the whole reference summary **and** the reference result itself. Open it, run it, read the important files. The summary is a map, not the result.

## 3. Write down what "as good" means

Write an acceptance list of 4-10 observable things that made the reference good, each checkable in a trial, e.g. "starts with no console errors", "README says how to run it", "throughput within 5% of the reference". Prefer outcomes over method, and say how each is checked.

Then write a check script that verifies as much of the list as code can (screenshots and logs go to an output folder; exit 0 only when every scripted check passes). **Run it on the reference first. The checks must pass on the reference.** If they do not, the checks are wrong; fix them before judging any trial.

## 4. Write the first student skill

The student is weaker than you, often has less usable context, and follows text literally. Write for that reader:

- **Order matters.** Number the steps in the order the reference did the work that mattered; skip its dead ends. Each step gives the action, the exact command or file, and what success looks like. Add "if you see X instead, do Y" where the reference hit trouble.
- **Pass on decisions with reasons.** Structure, libraries and versions, layout, the numbers that matter, each with a one-clause reason so the student can adapt.
- **List the traps.** Every dead end the reference hit, and every one a student hits later, becomes "don't do X, because Y".
- **Put verification inside the skill.** End with the exact checks to run before declaring done, and what passing looks like. Weaker models stop early or claim success unchecked.
- **Add harness notes.** Blocking foreground servers (start in background, kill after), tools the model misuses, output it truncates.
- **Scripts beat prose.** If the student keeps fumbling a mechanical step, give it a script.
- **Do not hand over the answer.** No finished output and no script that writes it. Short snippets (about 40 lines max) only for parts the student cannot otherwise get right. The goal is a skill that makes the student able, not an installer.
- **Keep it short:** about 250 lines. Move long reference material to separate files linked from the step that needs them.

## 5. Run the student, three trials at a time

Give each trial a fresh copy of the starting state, a frozen copy of the skill, the original prompt, and one line pointing at the skill. Nothing else. Use 3 trials per iteration: models are noisy and one lucky run proves nothing. Run them in separate terminal sessions so you can watch; do other prep while they run. Do not stop a trial early unless the same error has repeated for 10+ minutes, and say so in the verdict.

## 6. Judge each trial

Read the trial's action trace, check log and screenshots, and open the result yourself. Compare item by item with the acceptance list and the reference. Then find the **first divergence**: the earliest point where the student's path went wrong in a way that explains the gap. Fixing a later symptom usually fails. Record per trial: verdict (`match`, `close`, `miss`, `broken`), a 0-10 score, the first divergence, what you will change.

Judging rules learned the hard way:

- **Judge craft at full resolution, side by side.** Feature parity is not "as good". Capture both at 2x and compare the same region before scoring.
- **Give the student a number for every visual property you care about** (e.g. share of the screen with visible detail), because it often cannot see.
- **The student's final message is not evidence.** Run the result yourself and drive it like a user.
- **Probe state, not just the first screen:** start, middle, end of the core loop. Inject saved state before page scripts run rather than reloading.
- **When a check fails, suspect the check first.** Re-run it on the reference.
- **Compare like with like:** whatever you do to a trial, do to the reference too.
- Be strict with `match`: if you would hesitate, it is `close`.

## 7. Fix the skill, then run again

| What happened | Fix |
|---|---|
| Skipped or never read a step | Move it earlier, shorten it, add a "stop and check" gate |
| Misread a step | Rewrite concretely; add an example of the expected result |
| Harness or tool misuse | Harness note at the top with the exact command to use |
| Could not do a hard part even when told | Short snippet or a script |
| Declared done without checking | Make the verification step mandatory with exact command and expected output |
| Lost the thread in a long run | Cut prose; split into reference files read only when needed |
| The trial environment was broken | Fix setup or checks, not the skill; do not count the trial |

Make all changes for the failures you saw in one edit and note what each targets. If the next iteration scores worse, revert the change that caused it rather than piling on.

**Stop looping when** all 3 trials of an iteration are `match`, or after 8 iterations, or after 3 in a row with no improvement in the best score. Then report honestly what the student still cannot do and what you tried. That is a useful result too.

## 8. The user decides

Produce a side-by-side report (reference vs trials, ledger, current skill) and point the user at the best trial's workspace so they can run it. Ask: is this as good as the reference? On `fail`, the user's own words are your best evidence: add them to the acceptance list and go back to step 7. On `pass`, freeze the skill.

## 9. Deliver

Append a short "Tested with" line (harness, model, iterations, how many of the last trials matched). Check the skill contains no secrets, private hostnames or personal data copied from the reference. Install it where the student harness looks for skills if the user wants. Report the skill path, pass rate per iteration, what changed between versions, and what the student still does worse than the reference.

## When to use

- A strong model just completed a task well and you want a cheaper or local model to repeat that class of task.
- You need evidence a skill works on a specific model, not just that it reads well.
- Not for writing a general-purpose skill with no reference session, and not for fine-tuning.

## How to use

1. Copy this folder into `~/.claude/skills/` (personal) or `.claude/skills/` inside a project.
2. Ask Claude Code to use the `session-to-student-skill-distillation` skill by name.

Example prompts:

- "Use session-to-student-skill-distillation on this session. The student is a small open-weight model in a terminal agent harness; reproduce the landing-page build."
- "Distill what we just did into a skill, test it three times on the student, and show me a side-by-side report before I decide."
