---
name: detached-worktree-prepush-gate
description: Verify the exact committed tree of a manifest-pinned static site in a clean detached worktree before pushing, so unhashed edits never reach a red CI run or a failed preview build.
---

# Detached-worktree pre-push gate

Some static or generated-site repositories pin every built file, handler and image in a verification script (a content manifest plus a source-tree digest). Any edit pushed without rebuilding and updating those manifests fails the verification in seconds, in both CI and the preview deploy. A dirty working tree is not proof that a commit is pushable; the committed tree is.

## Steps

1. **Pre-flight.**
   - Confirm the verification script exists in the commit: `git ls-tree --name-only <sha> -- verify-publication.js` (use your script's name).
   - Confirm any automated shipper or helper you rely on passes its own self-test, including its negative controls (refuses protected branches, wrong author identity, a missing verifier, unhashed edits).
   - Confirm the CI target for the repository is online before you push.
2. **Author on a feature branch.** Branch from the current default branch, claim or note the paths you will edit, and start from a clean `git status --short`.
3. **Update the pins on purpose.** Review every user-visible claim against the copy registry if there is one. Update the content manifest deliberately. Update the image manifest only after looking at each added or changed image.
4. **Run the full local chain** (your project's equivalents): build, CSS build, the verification script, and the product-truth tests. Commit only after all pass, with your normal author identity. Never use `--no-verify`, and never commit temporary agent summary files.
5. **Validate the committed tree in isolation.** For `sha=$(git rev-parse HEAD)`:
   - Create a private (mode 0700) temporary directory and run `git worktree add --detach "$wt" "$sha"`.
   - Link `node_modules` read-only from the main checkout (the verifier should skip it), and refuse the run if a package-manager config or shrinkwrap file is present.
   - Resolve the `node` binary explicitly; a scheduler's `PATH` is minimal, so check your version manager, `/opt/homebrew/bin` and `/usr/local/bin`.
   - Run the build, CSS build and the verification script inside the worktree.
   - In a `finally` block, remove the symlink and run `git worktree remove --force "$wt"`.
   - Refuse the push on any non-zero exit.
6. **Push, then verify the exact SHA.** After the push, check that CI finished green for that commit SHA, and that the matching preview deployment is `Ready` for the same SHA. Quote the actual output rather than saying "pushed".

## Never

- Push when the verification script failed or was skipped.
- Add an auto-update or blind re-hash option to the verifier. The manifest exists to force a human or tested review of every public byte.
- Stack automated commits onto a failing branch; start fresh from the default branch.
- Let an automated shipper push directly to `main`, `master`, `prod` or `release/*`. Push feature-prefixed branches and open a draft pull request.
- Run automated shippers against repositories that belong to an employer or client.

## When to use

- Editing a static or Vercel-style repository that carries a publication or content-manifest verifier.
- Auditing an automated branch shipper to see whether it validates the committed tree.
- Diagnosing a build that fails within a few seconds with an assertion mismatch.

## How to use

1. Copy this folder to `~/.claude/skills/detached-worktree-prepush-gate/` for personal use, or into `.claude/skills/` inside a project.
2. Ask Claude Code to use the `detached-worktree-prepush-gate` skill by name.

Example prompts:
- "Use detached-worktree-prepush-gate before I push this branch; the verifier is `verify-publication.js`."
- "Use detached-worktree-prepush-gate to audit our auto-ship script and tell me whether it checks the committed tree or the working tree."
