---
name: signed-tool-pin-rotation
description: Decide when a hash pin on a self-updating signed tool may move forward without a human, and when it must stay blocked.
---

# Signed tool pin rotation

A hash pin stops a swapped executable from running. A tool that updates itself breaks the pin on every release, and people start re-pinning by reflex, which defeats it. This method lets a narrow class of updates through automatically and leaves the rest to a person.

The commands below are for signed macOS executables. On another platform, substitute its signature verification and keep the rules. Whether automatic rotation is allowed at all is the owner's decision.

## Method

### 1. Record a reviewed baseline

For each tool, a person records in reviewed source:

- SHA-256 of every executable part (`shasum -a 256 <path>`): launcher, native binary, helper binaries, and any script or library the tool loads from its own folder.
- The publisher from `codesign -dv --verbose=4 <path>` (it prints to standard error): the `TeamIdentifier=` value and the first `Authority=` line.
- The designated requirement of each signed member, from `codesign -d -r- <path>`. Use the text after `designated =>`. Read it before you trust it: for a Developer ID tool it should contain `anchor apple generic`, the `certificate` marker fields for Developer ID, the publisher's team as `certificate leaf[subject.OU]`, and the tool's `identifier`.
- The version.

A tool with no recorded publisher, or with a requirement that lacks any of those parts, stays manual. So does an app bundle, unless you extend these per-file steps to its nested code and resources.

### 2. Move the pin only if every condition holds

Call `/usr/bin/codesign` by its full path and give it absolute paths. It reads an argument that starts with a digit as a process id, which a file named after its version would trigger.

1. Every signed member passes `/usr/bin/codesign --verify --strict -R '=<recorded requirement>' <path>` with exit status 0. Without `-R`, the command checks only integrity and the code's own requirement, so ad hoc code can pass. Status 3 means a valid signature that failed your requirement.
2. The printed chain is a Developer ID chain: a `Developer ID Application:` leaf, the Developer ID intermediate, then the Apple root. These lines are names taken from certificates, so treat this as a second check and never as a replacement for the first.
3. Team identifier and leaf authority both equal the recorded ones, for every member.
4. Unsigned parts, such as a script launcher, are byte-identical to their pins. No publisher vouches for them.
5. The new version is strictly newer, compared as numbers and not as text. Same version with different bytes is refused.
6. A second hash, taken after all checks, matches the first.

Anything else stays blocked with a specific reason: unsigned, another publisher, unreadable version, missing helper.

### 3. Do not trust what you are checking

- Never run the new executable to ask its version. Read it from the install path or package metadata.
- Parse signature details strictly. Some fields are chosen by the signer, so require exactly one team line and one contiguous authority block, and refuse paths containing control characters.
- Diagnostic and dry-run commands never move a pin.

### 4. Keep rotation auditable and reversible

- Leave the source pins untouched. Write the new pin to an owner-only state file.
- Append an event (old and new version and hashes, publisher) before replacing the state file.
- On load, accept a state pin only if it extends the current source baseline, keeps the publisher and unsigned parts, is newer, and has a matching event. Otherwise fall back to the source pin and say why.
- A manual re-pin in source retires the automatic one.
- Provide an off switch that also ignores earlier automatic pins. Treat any unrecognised value as off.

## Negative controls

Each must end blocked. Feed fake verification output through one wrapper function so these run without real certificates.

- Unsigned build, and ad hoc signed build.
- Valid signature from a different publisher.
- Older version, and same version with a changed hash.
- Changed unsigned launcher beside a good native binary.
- A helper signed by someone else.
- Output with a duplicated team line or two authority blocks.
- File swapped between the first and second hash.
- Edited state file with no matching event.

Fake output does not test the real command. Also sign a scratch copy ad hoc (`codesign --force --sign - <copy>`, no certificate needed) and confirm that the real check in condition 1 rejects it.

Then run one valid newer build and confirm it is accepted, or a rule that blocks everything would pass.

## Honest limits

- A version read from an install layout is **not signed**. The newer-only rule stops accidental rollbacks. Someone who can write the install directory could place an older signed build under a newer label.
- The state file and event log are ordinary user-owned files, not attestations. A process running as the same user can edit both.
- A matching publisher says who signed, not that the release is safe. A compromised or buggy release passes.
- One publisher may sign several products with the same identity. The `identifier` in the recorded requirement narrows this, but the publisher chooses that value.
- Do not assume local signature verification checks certificate revocation.
- A second hash narrows, but does not close, the gap between check and execution.

If any of these is unacceptable for the tool, keep it manual.

## When to use

- A pinned tool keeps failing after automatic updates.
- Someone proposes updating the pin automatically on mismatch.
- You are reviewing an existing re-pin script.

## How to use

1. Copy the `signed-tool-pin-rotation` folder into `~/.claude/skills/` for personal use, or `.claude/skills/` inside a project.
2. Ask Claude Code to use the skill by name.
3. Example prompts:
   - "Use the signed-tool-pin-rotation skill to design re-pinning for the CLI our wrapper verifies by hash."
   - "Use signed-tool-pin-rotation to review this script that updates pins, and list which negative controls it fails."
