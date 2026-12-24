---
name: model-written-command-gate
description: Run one verification command that a model wrote, without a shell, behind an allowlist, with least credential and output screening, and never count a refusal as a pass.
---

# Model-written command gate

An agent says "done" and supplies a command that proves it. That command was written by a model, possibly after reading untrusted text, so running it is running untrusted input with your files and sign-ins. This method builds a narrow gate for exactly one check command.

A gate like this reduces risk but is not an operating-system sandbox. If you have a real sandbox, run the gate inside it.

## Method

### 1. Parse to an argument list, never a shell

- Split the string with a shell-style tokenizer (in Python, `shlex.split`) and start the program with `shell=False`.
- Refuse newlines, over-long input, control characters, and tokens containing shell operators, substitutions or redirections.
- If you must support a pipe or a redirect to the null device, parse those few shapes yourself. Allow at most one filter stage.
- Refusing a harmless quoted `|` or parenthesis is an acceptable cost. Document it.
- Screening the raw string with a list of dangerous patterns is at most a second layer. It is not the boundary.

### 2. Allowlist every level

- **Programs:** bare names only, resolved through a short fixed `PATH` of directories the agent cannot write to. Keep out shells, interpreters, `env`, `xargs` and anything else that can start a program or write files, such as `find`, `awk` and `sed`. A version query is the only safe interpreter form.
- **Subcommands:** list the read-only verbs. A list of banned verbs will miss one. Check each verb together with the options and operands you allow. Some verbs print whole file contents by default. Others list when bare but create or delete when given a name.
- **Options:** list the accepted options per program in one exact spelling, including which take a value. Refuse everything else, including bundled short options, abbreviated long options and values attached to a short option.
- **Operands:** decide what each position means for each program, and refuse any operand you have not assigned a meaning.
- **Hosts:** require HTTPS and exact host names. Allow plain HTTP only for loopback, on named ports. Refuse user names in URLs and any method that can change data. Apply this to every program that accepts a URL or host, not only the fetcher.
- **Read paths:** resolve relative paths against the child's working directory and follow symlinks, then deny, then require an allowed root. Apply this to every operand of every program that reads, including existence tests, database files, working-directory options and files named in option values. Pass the resolved path to the program, not the original text. Refuse recursive reads.
- **Secret files:** deny credential directories and secret-looking file names (private keys, environment files, credential stores), with and without a leading dot. Also refuse owner-only files whatever their name. If the check itself errors, refuse.
- **No-ops:** refuse commands that cannot fail, such as `true` or a bare `echo`. This catches only the obvious ones; see step 5.

### 3. Run with as little to steal as possible

- Create an empty temporary directory and use it as both `HOME` and the working directory. Delete it afterwards. This does not hide the rest of the disk, so the path rules still matter.
- Build the child environment from nothing. Add a token only for the one program that needs it, read-only and narrowly scoped. A network fetcher gets none.
- Connect standard input to the null device. Start the command in its own process group and set a timeout that stops the whole group.
- Cap how much output you capture. If the cap is reached, stop the command and withhold the output.

### 4. Screen output before truncating it

Scan the full standard output and standard error of every stage for credential shapes: private-key header blocks, provider key prefixes followed by long random strings, signed web tokens, and words like password or token followed by an assigned value. On a match, or if the scanner raises, withhold all output. Shortening the output for display before the scan can hide a match, and so can a filter stage that cuts off the recognisable part.

This screen is a backstop. Encoded, split or unfamiliar secrets pass it.

### 5. Report passed, failed or not run

- **Passed:** it ran, every stage exited zero, and the output cleared the screen.
- **Failed:** it ran and a stage exited non-zero.
- **Not run or withheld:** a refusal, a timeout, a launch error or a screen match. Never a pass, whatever the exit code.

Log refusals: they may indicate injection.

A pass means the command succeeded, not that the claim is true. Listing a folder that always exists passes too. Check that the command tests the claim, and where you can, run it once in a state where the claim is false and confirm it fails.

## Traps to test

For every program you allow, read its manual, write the concrete form of each trap that applies, and keep it as a test that must be refused or must not pass.

| Trap | Rule that closes it |
|---|---|
| An option value attached to its flag, or a shortened long option | Accept exact spellings only |
| A write option bundled behind a harmless one | Refuse bundles |
| An operand that names an output file | Assign every position a meaning; refuse the rest |
| An option that names a file to read | Send its value through the path check |
| A recursive read of an allowed directory | Refuse it; the files inside were never checked |
| A redirect to another host | Do not follow redirects unless you check every hop |
| URL globbing, where one argument becomes several requests | Pass `--globoff` to `curl` |
| A wildcard suffix for a shared hosting domain | Use exact names; anyone can register one under the suffix |
| Repository configuration that runs a program, such as git's `core.fsmonitor` | Do not run git in a repository the agent could have written |
| SQL shell functions that reach other files despite read-only mode | Require `-safe` as well as `-readonly` for `sqlite3`; if your build lacks it, leave the program out |
| A query language that can read environment variables | Refuse filter expressions on any program that holds a token |
| A last pipe stage that succeeds after the first one failed | Require every stage to exit zero, even if that rejects some harmless uses of `head` |
| An HTTP error or redirect counted as success | `curl --fail` catches status 400 and above but not redirects, so compare the status code too |

## Prove the gate works

- Every refusal test needs a matching allowed case, or a gate that refuses everything passes.
- At test time, generate a fake key-shaped string, plant it in an allowed file and confirm it is withheld, both directly and through a filter stage.
- Force the path check and the output scanner to raise, and confirm both refuse.
- Disable one rule and confirm its test goes red.

## When to use

- A pipeline runs "proof" commands proposed by a model.
- You are about to pass model output to `bash -c`.
- You are reviewing an existing command allowlist or denylist.

## How to use

1. Copy the `model-written-command-gate` folder into `~/.claude/skills/` for personal use, or `.claude/skills/` inside a project.
2. Ask Claude Code to use the skill by name.
3. Example prompts:
   - "Use the model-written-command-gate skill to replace the shell call that runs our agent's verification commands."
   - "Use model-written-command-gate to write refusal and allow tests for this validator, and show me which traps get through."
