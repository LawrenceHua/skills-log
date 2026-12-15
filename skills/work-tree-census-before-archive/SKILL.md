---
name: work-tree-census-before-archive
description: Census a large tree of agent work folders before anything is archived, offloaded or deleted — separate real folders from links and moved-marker files, attribute each folder to the tool that built it, prove live versus dormant with five independent tests, and find where the space really is.
---

# Work-tree census before archive

Use this before you move, compress, upload or delete a directory that holds many working folders (one per task, branch, experiment or agent run). The goal is a short, evidence-backed table, not a cleanup. Cleanup is a separate step with its own gates.

**Not this skill:** the path-reference gate that every single deletion still has to pass, disk-space forensics ("why did free space not change"), or the ledger that records each move. This skill answers one question: *what is in this tree, who owns each piece, and is any of it still alive?*

## Why it exists

A common failure: an agent starts copying a work tree to external storage and then deletes the original while live work is still inside it. Another: a plan to "archive the dormant folders" that frees almost nothing because the space is in two or three giants. Counting first prevents both.

## Method

### 1. Count three kinds of entry separately

At the top level of the tree:

- **Links** (symlinks). They occupy no space of their own and may point at a copy elsewhere.
- **Moved markers**: small files such as `<name>.MOVED-TO.txt` or `MOVED-TO.txt` that say an entry already left. A marker is not a folder that is still here.
- **Real folders**: everything else.

```sh
cd <tree>
find . -maxdepth 1 -type l | wc -l
timeout 60 find . -mindepth 2 -maxdepth 3 -name '*MOVED-TO.txt' | wc -l
find . -maxdepth 1 -type d | wc -l
```

Report the three counts. Never add them together.

### 2. Size real folders with a bound

Size each real folder with a timeout, lowest priority, skipping links, and record the exit code. A timed-out measurement is not zero.

```sh
nice -n 10 timeout 400 du -sk "$folder" 2>/dev/null | cut -f1; echo "rc=$?"
```

An exit code of 124 means the measurement timed out: record `UNMEASURED`, never `0`.

Then rank by size and report the concentration: how much the top two or three folders hold versus the long tail. In a typical tree the space is in a few giants, so archiving the many small dormant folders reclaims almost nothing. Say so before anyone plans around the long tail.

### 3. Attribute each folder to the tool that built it

Use evidence in this order and stop at the first hit:

1. A `model` or `tool` file inside the folder
2. A builder receipt (JSON with the tool and model names)
3. A suffix or prefix convention in the folder name
4. Tokens in the top-level docs (read at most about 40 files, 60 KB each)

Record `unknown` rather than guess. A folder that never ran has no owner yet. Do not map a model to a vendor from its name alone; read the receipt.

### 4. Live or dormant: five tests, one hit keeps it

File age alone is not liveness. Run all five.

1. **Processes** with a working directory or open files inside the tree:
   ```sh
   lsof -w -F pcn 2>/dev/null | awk '/^p/{pid=substr($0,2)} /^n/{n=substr($0,2); if (index(n,"<tree>/")>0) print pid "\t" n}' | sort -u | head
   ps -axo pid,etime,command | grep -F '<tree>' | grep -v grep
   ```
   One long-lived daemon makes its whole subtree live, however old the files are. Terminal multiplexers started with a working directory inside a folder count.
2. **Scheduled jobs** that name the tree. List the job definitions that mention it, then ask the scheduler whether each is loaded and what its last exit code was. A job definition on disk is not a loaded job.
3. **Recent touch**, ignoring future-dated files:
   ```sh
   find "$folder" -newermt '-72 hours' ! -newermt now -print -quit | head -1
   ```
4. **Installed tools and docs** that name the folder: grep your scripts directory, the job definitions and the handoff files for its basename.
5. **Claims and leases**: whatever lock, lease or claim list your setup uses to stop two agents editing the same place.

### 5. Disposition

- **keep**: any hit in step 4, or any folder that belongs to someone else's scope (an employer, client or partner folder is never opened, sized by walking or moved by this skill).
- **return to its tool**: finished, small, and the owning tool's own history already holds the result.
- **archive**: dormant **and** confirmed present in the destination **and** recorded in your data map. Age alone is not a reason.

### 6. If the tree really must shrink

Follow this order:

1. Write the plan with explicit classes (keep, cold, link, no-link for restricted folders, archive-only).
2. Have a fresh reviewer attack the plan.
3. Prove the original equals the copy with two independent tools (for example a file-list comparison and a checksum pass).
4. Record the move intents in your data map before touching anything.
5. List the live tree before removal; remove only with a command that cannot reach the live folders.
6. List it again afterwards and require zero missing live items. New inodes are live builds, not loss.
7. Record the result.

## Never

- Never run an unbounded `find`, `du` or `grep -r` over a large tree. Name the path and bound it with a timeout.
- Never count a link as space or a moved marker as a folder that is still present.
- Never call a folder dormant because its files are old while a process, loaded job or lease names it.
- Never read a timed-out `du` as an empty folder.
- Never copy a tree that contains symlinks with a tool mode that turns links into real folders, without checking the result.
- Never open or plan around folders that belong to another party's scope.

## When to use

- Before archiving, offloading or deleting a directory of many task, branch or agent-run folders
- When someone says "archive the old lanes" and you need to know whether that frees anything
- When you must say which tool or model produced which folder
- When a copy-then-delete migration is half done and you need to know what is still live

## How to use

1. Copy this folder into `~/.claude/skills/` for personal use, or into `.claude/skills/` inside a project.
2. Ask Claude Code to use the `work-tree-census-before-archive` skill by name.

Example prompts:

- "Use the work-tree-census-before-archive skill on `~/work/runs`: count links, markers and real folders, rank by size, and tell me which are live before I archive anything."
- "Before I move this experiments directory to external storage, run the work-tree census and give me a keep / return / archive table with the evidence for each row."
