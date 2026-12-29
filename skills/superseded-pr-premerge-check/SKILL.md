---
name: superseded-pr-premerge-check
description: Audit the full open pull-request queue before merging any branch by proving supersession mechanically with git merge-tree, preserving unique hunks and commit ancestry, checking sibling conflicts and near-term expiries, pinning the verified head SHA, and confirming live deployed bytes match git.
---

# Superseded PR pre-merge check

In fast-moving repositories — especially when multiple AI agents or contributors keep branches open simultaneously — merging a single green pull request without inspecting the rest of the open queue causes predictable failures: merging an obsolete branch that overwrites newer work, closing a "superseded" PR that actually held one unique bugfix, breaking commit-ancestry checks with `--squash`, or leaving sibling PRs deadlocked in conflicts. Run this mechanical pre-merge audit before every merge.

## 1. Enumerate the entire open PR queue first

Before merging PR `#N`, list **all** open pull requests (draft and ready) on the repository so you see the complete queue, not just the PR in front of you:

```sh
gh pr list --state open --limit 200 \
  --json number,title,isDraft,baseRefName,headRefName,headRefOid,files
```

Identify every other open PR that touches overlapping files, targets the same base branch, or claims to fix a related issue.

## 2. Prove supersession mechanically, never from titles

Never close or skip PR `#X` as "superseded by `#Y`" based on PR titles, descriptions, or agent summaries. Fetch both refs and prove tree equivalence mechanically using `git merge-tree --write-tree` (read-only, touches no working tree):

```sh
git fetch origin pull/<X>/head:refs/tmp/pr-<X> pull/<Y>/head:refs/tmp/pr-<Y>

# Check whether merging X into Y changes Y's tree at all:
TREE_Y=$(git rev-parse refs/tmp/pr-<Y>^{tree})
MERGED_TREE=$(git merge-tree --write-tree refs/tmp/pr-<Y> refs/tmp/pr-<X>)
```

- If `git merge-tree` exits `0` AND `MERGED_TREE == TREE_Y`, then `#Y` mechanically contains every file change in `#X` (true content supersession).
- If `MERGED_TREE != TREE_Y` or `merge-tree` reports conflicts, inspect the exact diff (`git diff refs/tmp/pr-<Y>..refs/tmp/pr-<X>`): `#X` contains at least one unique hunk, partial, config tweak, or migration not present in `#Y`. **Hold `#X`** or port its unique changes explicitly before closing it.

Clean up temporary refs (`git update-ref -d`) when done.

## 3. Check sibling conflicts, merge strategy, and timebombs

Before executing the merge on the winning PR `#Y`:

1. **Prospective sibling compatibility:** For each remaining active open PR `#S` that will stay open after `#Y` lands, run `git merge-tree --write-tree refs/tmp/pr-<Y> refs/tmp/pr-<S>` to see immediately which sibling PRs will need a rebase or conflict resolution right after `#Y` merges.
2. **Choose `--merge` vs `--squash` deliberately:** Check whether downstream tooling, release provenance, or commit-read checks depend on preserving parent commit ancestry. Use `--merge` when commit ancestry is load-bearing; use `--squash` only when linear single-commit history is required and no consumer checks intermediate commit ancestry.
3. **Scan for near-term expiries:** Verify the candidate branch carries no committed expiry dates, pinned certificates, or fixture timestamps expiring within the next 30 days that would immediately turn `main` red.
4. **Re-verify exact head SHA and CI right before merge:** Confirm `headRefOid` still matches the exact SHA that passed review and CI (no late push invalidated the review).

## 4. Merge with head-SHA pinning

Always pin the merge command to the exact verified commit SHA so a concurrent push cannot slip unreviewed code into the merge:

```sh
gh pr merge <Y> --merge --match-head-commit <VERIFIED_HEAD_SHA>
```

(Replace `--merge` with `--squash` only when step 3 confirmed squash is safe.)

## 5. Verify live deployed bytes against git

A green merge button is not proof that production serves the merged code. After deployment completes:

1. Query the live service's deployed commit SHA (for example via `/health`, version header, or deployment API) and confirm it matches the merged SHA.
2. For critical served assets, templates, or config files, compare the live bytes returned by the deployed URL directly against git's exact blob:

```sh
git rev-parse <DEPLOYED_SHA>:<relative/path>
git show <DEPLOYED_SHA>:<relative/path> | sha256sum
curl -fsS <live-asset-url> | sha256sum
```

If the served hash diverges from `git show <DEPLOYED_SHA>:<path>`, report deployed drift (`BLOCKED` / `INCONCLUSIVE`), not `VERIFIED`.

## Never

- Never merge a PR in an active repo without first listing all open PRs for overlapping or superseding branches.
- Never close a PR as "superseded" from its title or summary without proving tree containment with `git merge-tree --write-tree` or auditing every unique hunk.
- Never run `gh pr merge` without `--match-head-commit <VERIFIED_HEAD_SHA>`.
- Never squash-merge a branch when downstream verification or provenance checks depend on commit ancestry.
- Never declare a merge live without verifying the deployed SHA and confirming live served bytes match `git show <DEPLOYED_SHA>:<path>`.

## When to use

- Merging pull requests in a repository with multiple open branches from parallel agents or contributors.
- Cleaning up a backlog of overlapping PRs where some branches claim to supersede older ones.
- Auditing why a merged fix disappeared on production or broke a sibling PR unexpectedly.

## How to use

1. Copy the `superseded-pr-premerge-check` folder into `~/.claude/skills/` for personal use, or `.claude/skills/` inside a project.
2. Ask Claude Code to use the `superseded-pr-premerge-check` skill by name.
3. Example prompts:
   - "Use the superseded-pr-premerge-check skill on this repo before we merge PR #104: check all open PRs with git merge-tree, identify any unique hunks we would lose, and check sibling conflict impact."
   - "Verify with superseded-pr-premerge-check that our production site is serving the exact bytes from git for the commit we just merged."
