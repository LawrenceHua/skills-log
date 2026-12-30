#!/usr/bin/env python3
"""Public pre-publish hygiene and reviewed-gate manifest verifier for skills-log.

Zero third-party dependencies (Python 3 stdlib only). Fails closed on:
- symlinks or non-regular files (O_NOFOLLOW | O_NONBLOCK)
- invalid UTF-8 bytes
- secret-shaped tokens (counts only, never prints matched values)
- leaked local user home paths
- hidden Unicode bidirectional overrides or Unicode Tag characters
- missing/tampered gate manifest files, path traversal (including multi-layer
  and non-converging percent-encoding), non-executable entrypoints, or runner
  scripts that violate the universal SANITIZE_BIN integrity lock (including
  builtin/command export, unset, prefixed/loop/arithmetic mutators, eval, trap,
  alias, or GIT_CONFIG*), swallow or background gate exits (`exit 1 &`,
  `|| { true || exit 1; }`, Form A conditional exits, `|| :`, `|| echo`,
  `|| true`, `true || gate`), hide gates or set -e inside dead/conditional/
  loop/function/subshell blocks, or push without a dominating fail-closed gate
  strictly before every git push (including quoted case patterns, `git -c alias.*`,
  `--config-env`, apostrophe-in-double-quotes continuations, and `$(git push)`)

Modes:
  --repo <dir>                  Scan a public skills-log tree (default: .)
  --verify-gate-manifest <file> Verify a SHA-256-pinned gate package under --gate-root
  --selftest                    Run hermetic 2 positive + 28 negative controls
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import stat
import sys
import tempfile
from typing import Any
from urllib.parse import unquote

MAX_FILE_BYTES = 10 * 1024 * 1024
MAX_MANIFEST_BYTES = 1_048_576
MAX_UNQUOTE_PASSES = 6
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
TRAVERSAL_RE = re.compile(r"(?:^|[/\\])\.\.(?:[/\\]|$)|%2e|%5c|\\", re.I)

SANITIZE_DEF_EXACT_RE = re.compile(
    r'^SANITIZE_BIN="\$\{SKILLS_LOG_SANITIZE_BIN:-\$HERE/([^"}]+)\}"$'
)
IF_NEG_GATE_RE = re.compile(
    r'^if\s+!\s+(?:["\']?\$\{?SANITIZE_BIN\}?["\']?)(?:\s|$)'
)
PLAIN_GATE_RE = re.compile(
    r'^(?:["\']?\$\{?SANITIZE_BIN\}?["\']?)(?:\s|$)'
)
EXIT_NONZERO_RE = re.compile(r"^exit\s+([1-9][0-9]*)$")
EXIT_ZERO_OR_RETURN_RE = re.compile(r"^(?:exit\s+0|return)\b")
FUNC_DEF_RE = re.compile(
    r'^(?:function\s+)?[A-Za-z_][A-Za-z0-9_-]*\s*\(\s*\)\s*(\{?)$|^function\s+[A-Za-z_][A-Za-z0-9_-]*\s*(\{?)$'
)
CASE_START_RE = re.compile(r"^case\b.*\bin(?:\s|$)")
ASSIGN_WORD_RE = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*)\+?=")
SANITIZE_MENTION_RE = re.compile(r"\b(?:SANITIZE_BIN|SKILLS_LOG_SANITIZE_BIN)\b")
SANITIZE_NAME_RE = re.compile(r"\bSANITIZE_BIN\b")
GIT_CONFIG_ENV_RE = re.compile(r"\bGIT_CONFIG(?:_[A-Z0-9_]+)?\b")
GIT_OPTS_WITH_ARG = frozenset({
    "-C", "-c", "--git-dir", "--work-tree", "--namespace",
    "--super-prefix", "--config-env", "--exec-path",
})
WRAPPER_CMDS = frozenset({"builtin", "command", "exec", "nohup", "time", "nice"})
DYNAMIC_DISPATCH_CMDS = frozenset({"eval", "trap", "alias", "source", ".", "declare", "typeset"})
SHELL_EXEC_CMDS = frozenset({"sh", "bash", "zsh", "dash", "ksh", "ash", "eval"})
ALLOWED_VAR_CMD_HEADS = frozenset({
    "$GIT_BIN", "${GIT_BIN}",
    "$SANITIZE_BIN", "${SANITIZE_BIN}",
    "$AGY_BIN", "${AGY_BIN}",
    "$OLLAMA_BIN", "${OLLAMA_BIN}",
    "$REAL_CLAUDE_BIN", "${REAL_CLAUDE_BIN}",
    "$CODEX_BIN", "${CODEX_BIN}",
})
ALLOWED_BIN_VAR_TARGETS: dict[str, str] = {
    "AGY_BIN": "agy",
    "REAL_CLAUDE_BIN": "claude",
    "CODEX_BIN": "codex",
    "OLLAMA_BIN": "ollama",
    "GIT_BIN": "git",
}
ALLOWED_BIN_OVERRIDE_VARS: frozenset[str] = frozenset(
    f"SKILLS_LOG_{name}" for name in ALLOWED_BIN_VAR_TARGETS
)
BIN_MUTATOR_CMDS = frozenset({
    "unset", "read", "mapfile", "readarray", "getopts",
    "declare", "local", "typeset", "readonly", "export", "for", "select",
})
REDIR_OP_ONLY_RE = re.compile(
    r"^(?:(?:[0-9]+|\{[A-Za-z_][A-Za-z0-9_]*\})?(?:<<<|<<-|<<|>>|>\||<>|<&|>&|[<>])|&>>?)$"
)
REDIR_ATTACHED_RE = re.compile(r"^(?:(?:[0-9]+|\{[A-Za-z_][A-Za-z0-9_]*\})?[<>]|&>).+")
SELFTEST_BLOCK_START_RE = re.compile(r'^if\s+\[\s*"\$\{1:-\}"\s*=\s*"--selftest"\s*\];\s*then\b')

KEY_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("github_pat", re.compile(r"\b(?:ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})\b")),
    ("anthropic_key", re.compile(r"\bsk-ant-[A-Za-z0-9_-]{10,}\b")),
    ("openai_key", re.compile(r"(?<![A-Za-z0-9_])sk-(?:proj-)?[A-Za-z0-9_-]{20,}\b")),
    ("aws_access_key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("slack_token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b")),
    ("private_key_pem", re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----")),
)

HOME_PATH_RE = re.compile(r"(?:/Users/|/home/)[A-Za-z0-9._-]+/")
BIDI_CHARS = frozenset("\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069\u200e\u200f\u061c")


def read_regular_nofollow(path: str, max_bytes: int = MAX_FILE_BYTES) -> bytes:
    """Read a regular local file strictly with O_NOFOLLOW | O_NONBLOCK and a byte cap."""
    flags = (
        os.O_RDONLY
        | getattr(os, "O_NOFOLLOW", 0)
        | getattr(os, "O_NONBLOCK", 0)
    )
    fd = os.open(path, flags)
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode):
            raise ValueError(f"not a regular file: {path}")
        if st.st_size > max_bytes:
            raise ValueError(f"file exceeds limit ({st.st_size} > {max_bytes}): {path}")
        chunks: list[bytes] = []
        total = 0
        while True:
            buf = os.read(fd, 65536)
            if not buf:
                break
            total += len(buf)
            if total > max_bytes:
                raise ValueError(f"file grew past limit: {path}")
            chunks.append(buf)
        return b"".join(chunks)
    finally:
        os.close(fd)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def validate_rel_path(rel: Any) -> str:
    """Reject absolute paths, traversal tokens, backslashes, NUL bytes, and non-converging % encoding."""
    if not isinstance(rel, str) or not rel or "\x00" in rel:
        raise ValueError("invalid or empty relative path")
    if rel.startswith("/") or rel.startswith("~") or "\\" in rel:
        raise ValueError(f"disallowed path prefix or separator: {rel!r}")
    cur = rel
    for _ in range(MAX_UNQUOTE_PASSES):
        if TRAVERSAL_RE.search(cur):
            raise ValueError(f"path traversal token rejected: {rel!r}")
        nxt = unquote(cur)
        if nxt == cur:
            break
        cur = nxt
    if TRAVERSAL_RE.search(cur) or unquote(cur) != cur:
        raise ValueError(f"excessive or unsafe percent-encoding rejected: {rel!r}")
    parts = [p for p in rel.split("/") if p != ""]
    if not parts or any(p in (".", "..") for p in parts):
        raise ValueError(f"dot segment rejected: {rel!r}")
    return "/".join(parts)


def resolve_under_root_no_symlinks(root: str, rel: str) -> str:
    """Resolve root/rel while verifying root and every intermediate component are non-symlinks."""
    clean_rel = validate_rel_path(rel)
    root_abs = os.path.abspath(root)
    if os.path.islink(root_abs) or not os.path.isdir(root_abs):
        raise ValueError("gate root missing, non-directory, or symlink")
    root_real = os.path.realpath(root_abs)
    cur = root_abs
    for part in clean_rel.split("/"):
        cur = os.path.join(cur, part)
        if os.path.islink(cur):
            raise ValueError(f"symlink component rejected: {clean_rel}")
    resolved = os.path.realpath(cur)
    if resolved != root_real and not resolved.startswith(root_real + os.sep):
        raise ValueError(f"path escapes gate root: {clean_rel}")
    return cur


def scan_public_repo(repo_root: str) -> dict[str, Any]:
    """Scan a public skills-log repository tree fail-closed (counts + relative paths, no secret values)."""
    abs_root = os.path.abspath(repo_root)
    counts = {"LINK": 0, "ENC": 0, "KEY": 0, "HOME": 0, "HIDDEN": 0}
    samples: list[dict[str, Any]] = []
    files_scanned = 0

    if os.path.islink(abs_root) or not os.path.isdir(abs_root):
        counts["LINK"] += 1
        samples.append({"check": "LINK", "path": ".", "detail": "repo root missing or symlink"})
        return {"ok": False, "files_scanned": 0, "counts": counts, "samples": samples}

    for dirpath, dirnames, filenames in os.walk(abs_root, topdown=True, followlinks=False):
        rel_dir = os.path.relpath(dirpath, abs_root)
        keep: list[str] = []
        for d in sorted(dirnames):
            if d == ".git":
                continue
            full_d = os.path.join(dirpath, d)
            rel_d = d if rel_dir == "." else f"{rel_dir}/{d}"
            if os.path.islink(full_d):
                counts["LINK"] += 1
                samples.append({"check": "LINK", "path": rel_d, "detail": "symlink directory"})
                continue
            keep.append(d)
        dirnames[:] = keep

        for fn in sorted(filenames):
            full_f = os.path.join(dirpath, fn)
            rel_f = fn if rel_dir == "." else f"{rel_dir}/{fn}"
            st = os.lstat(full_f)
            if stat.S_ISLNK(st.st_mode):
                counts["LINK"] += 1
                samples.append({"check": "LINK", "path": rel_f, "detail": "symlink file"})
                continue
            if not stat.S_ISREG(st.st_mode):
                counts["LINK"] += 1
                samples.append({"check": "LINK", "path": rel_f, "detail": "non-regular file"})
                continue
            raw = read_regular_nofollow(full_f)
            files_scanned += 1
            try:
                text = raw.decode("utf-8", errors="strict")
            except UnicodeDecodeError:
                counts["ENC"] += 1
                samples.append({"check": "ENC", "path": rel_f, "detail": "invalid utf-8"})
                continue

            for key_family, rx in KEY_PATTERNS:
                hits = len(rx.findall(text))
                if hits:
                    counts["KEY"] += hits
                    samples.append({"check": "KEY", "path": rel_f, "detail": f"family={key_family} count={hits}"})

            home_hits = len(HOME_PATH_RE.findall(text))
            if home_hits:
                counts["HOME"] += home_hits
                samples.append({"check": "HOME", "path": rel_f, "detail": f"home_path_hits={home_hits}"})

            hidden_hits = sum(
                1 for ch in text if ch in BIDI_CHARS or (0xE0000 <= ord(ch) <= 0xE007F)
            )
            if hidden_hits:
                counts["HIDDEN"] += hidden_hits
                samples.append({"check": "HIDDEN", "path": rel_f, "detail": f"hidden_chars={hidden_hits}"})

    total_issues = sum(counts.values())
    return {
        "ok": files_scanned > 0 and total_issues == 0,
        "files_scanned": files_scanned,
        "counts": counts,
        "samples": samples[:25],
    }


def _selftest_early_exit_line_range(lines: list[str]) -> tuple[int, int] | None:
    start = None
    for idx, ln in enumerate(lines, 1):
        if SELFTEST_BLOCK_START_RE.match(ln):
            start = idx
            break
    if start is None:
        return None
    saw_exit_zero = False
    for idx in range(start + 1, len(lines) + 1):
        raw = lines[idx - 1]
        if re.match(r"^\s*exit\s+0\b", raw):
            saw_exit_zero = True
        if raw.rstrip() == "fi":
            return (start, idx) if saw_exit_zero else None
    return None


def _join_backslash_continuations(
    lines: list[str],
    skip_rng: tuple[int, int] | None,
) -> list[tuple[int, str]]:
    logical: list[tuple[int, str]] = []
    buf = ""
    start_ln = 0
    frames: list[list[Any]] = [["root", False, False, 0, False]]
    for lineno, raw_ln in enumerate(lines, 1):
        if skip_rng is not None and skip_rng[0] <= lineno <= skip_rng[1]:
            if buf:
                logical.append((start_ln, buf))
                buf = ""
                frames = [["root", False, False, 0, False]]
            continue
        ln = raw_ln.rstrip("\r")
        if not buf:
            start_ln = lineno
        esc = False
        i = 0
        n = len(ln)
        while i < n:
            ch = ln[i]
            kind, in_sq, in_dq, _, no_sq = frames[-1]
            if in_sq:
                if ch == "'":
                    frames[-1][1] = False
                i += 1
                continue
            if esc:
                esc = False
                i += 1
                continue
            if ch == "\\":
                esc = True
                i += 1
                continue
            if ch == "$" and i + 1 < n and ln[i + 1] == "(":
                frames.append(["paren", False, False, 1, False])
                i += 2
                continue
            if ch == "$" and i + 1 < n and ln[i + 1] == "{":
                frames.append(["brace", False, False, 1, in_dq])
                i += 2
                continue
            if not in_dq and ch in ("<", ">") and i + 1 < n and ln[i + 1] == "(":
                frames.append(["paren", False, False, 1, False])
                i += 2
                continue
            if in_dq:
                if ch == '"':
                    frames[-1][2] = False
                i += 1
                continue
            if ch == "'" and not no_sq:
                frames[-1][1] = True
                i += 1
                continue
            if ch == '"':
                frames[-1][2] = True
                i += 1
                continue
            if kind != "brace" and ch == "#" and (i == 0 or ln[i - 1].isspace() or ln[i - 1] in ";|&()"):
                break
            if len(frames) > 1:
                if kind == "brace":
                    if ch == "{":
                        frames[-1][3] += 1
                    elif ch == "}":
                        frames[-1][3] -= 1
                        if frames[-1][3] == 0:
                            frames.pop()
                else:
                    if ch == "(":
                        frames[-1][3] += 1
                    elif ch == ")":
                        frames[-1][3] -= 1
                        if frames[-1][3] == 0:
                            frames.pop()
                i += 1
                continue
            i += 1

        _, in_sq, in_dq, _, _ = frames[-1]
        if esc:
            buf += ln[:-1]
        elif in_sq or in_dq or len(frames) > 1:
            buf += ln + "\n"
        else:
            buf += ln
            logical.append((start_ln, buf))
            buf = ""
    if buf:
        logical.append((start_ln, buf))
    return logical


def _split_shell_segments(logical_lines: list[tuple[int, str]]) -> list[dict[str, Any]]:
    segments: list[dict[str, Any]] = []
    for lineno, line in logical_lines:
        frames: list[list[Any]] = [["root", False, False, 0, False]]
        esc = False
        cur: list[str] = []
        op_before = "NL"
        i = 0
        n = len(line)
        while i < n:
            ch = line[i]
            kind, in_sq, in_dq, _, no_sq = frames[-1]
            if in_sq:
                cur.append(ch)
                if ch == "'":
                    frames[-1][1] = False
                i += 1
                continue
            if esc:
                cur.append(ch)
                esc = False
                i += 1
                continue
            if ch == "\\":
                cur.append(ch)
                esc = True
                i += 1
                continue
            if ch == "$" and i + 1 < n and line[i + 1] == "(":
                frames.append(["paren", False, False, 1, False])
                cur.append("$(")
                i += 2
                continue
            if ch == "$" and i + 1 < n and line[i + 1] == "{":
                frames.append(["brace", False, False, 1, in_dq])
                cur.append("${")
                i += 2
                continue
            if not in_dq and ch in ("<", ">") and i + 1 < n and line[i + 1] == "(":
                frames.append(["paren", False, False, 1, False])
                cur.append(line[i : i + 2])
                i += 2
                continue
            if in_dq:
                cur.append(ch)
                if ch == '"':
                    frames[-1][2] = False
                i += 1
                continue
            if ch == "'" and not no_sq:
                frames[-1][1] = True
                cur.append(ch)
                i += 1
                continue
            if ch == '"':
                frames[-1][2] = True
                cur.append(ch)
                i += 1
                continue
            if kind != "brace" and ch == "#" and (i == 0 or line[i - 1].isspace() or line[i - 1] in ";|&()"):
                while i < n and line[i] != "\n":
                    i += 1
                continue
            if len(frames) > 1:
                if kind == "brace":
                    if ch == "{":
                        frames[-1][3] += 1
                    elif ch == "}":
                        frames[-1][3] -= 1
                        if frames[-1][3] == 0:
                            frames.pop()
                else:
                    if ch == "(":
                        frames[-1][3] += 1
                    elif ch == ")":
                        frames[-1][3] -= 1
                        if frames[-1][3] == 0:
                            frames.pop()
                cur.append(ch)
                i += 1
                continue
            if ch == "\n":
                text = "".join(cur).strip()
                if text:
                    segments.append({
                        "lineno": lineno,
                        "text": text,
                        "op_before": op_before,
                        "op_after": "NL",
                    })
                cur = []
                op_before = "NL"
                i += 1
                continue
            op = None
            step = 1
            if line[i : i + 3] == ";;&":
                op = ";;&"
                step = 3
            elif line[i : i + 2] in ("&&", "||", ";;", ";&"):
                op = line[i : i + 2]
                step = 2
            elif ch in (";", "|"):
                op = ch
            elif ch == "&" and not (i > 0 and line[i - 1] in "<>") and not (i + 1 < n and line[i + 1] in "&>"):
                op = "&"
            if op is not None:
                text = "".join(cur).strip()
                if text:
                    segments.append({
                        "lineno": lineno,
                        "text": text,
                        "op_before": op_before,
                        "op_after": op,
                    })
                elif op in (";;", ";&", ";;&"):
                    segments.append({
                        "lineno": lineno,
                        "text": op,
                        "op_before": op_before,
                        "op_after": op,
                    })
                cur = []
                op_before = op
                i += step
                continue
            cur.append(ch)
            i += 1
        tail = "".join(cur).strip()
        if tail:
            segments.append({
                "lineno": lineno,
                "text": tail,
                "op_before": op_before,
                "op_after": "NL",
            })
    return segments


def _split_shell_words(cmd: str) -> list[tuple[str, str]]:
    words: list[tuple[str, str]] = []
    raw_cur: list[str] = []
    unq_cur: list[str] = []
    frames: list[list[Any]] = [["root", False, False, 0, False]]
    esc = False
    expect_redir_target = False
    i = 0
    n = len(cmd)
    while i < n:
        ch = cmd[i]
        kind, in_sq, in_dq, _, no_sq = frames[-1]
        if in_sq:
            raw_cur.append(ch)
            if ch == "'":
                frames[-1][1] = False
            else:
                unq_cur.append(ch)
            i += 1
            continue
        if esc:
            raw_cur.append(ch)
            unq_cur.append(ch)
            esc = False
            i += 1
            continue
        if ch == "\\":
            raw_cur.append(ch)
            esc = True
            i += 1
            continue
        if ch == "$" and i + 1 < n and cmd[i + 1] == "(":
            frames.append(["paren", False, False, 1, False])
            raw_cur.append("$(")
            unq_cur.append("$(")
            i += 2
            continue
        if ch == "$" and i + 1 < n and cmd[i + 1] == "{":
            frames.append(["brace", False, False, 1, in_dq])
            raw_cur.append("${")
            unq_cur.append("${")
            i += 2
            continue
        if not in_dq and ch in ("<", ">") and i + 1 < n and cmd[i + 1] == "(":
            frames.append(["paren", False, False, 1, False])
            raw_cur.append(cmd[i : i + 2])
            unq_cur.append(cmd[i : i + 2])
            i += 2
            continue
        if in_dq:
            raw_cur.append(ch)
            if ch == '"':
                frames[-1][2] = False
            else:
                unq_cur.append(ch)
            i += 1
            continue
        if ch == "$" and i + 1 < n and cmd[i + 1] == "'":
            raw_cur.append("$'")
            j = i + 2
            a_esc = False
            while j < n:
                ac = cmd[j]
                raw_cur.append(ac)
                if a_esc:
                    unq_cur.append(ac)
                    a_esc = False
                elif ac == "\\":
                    a_esc = True
                elif ac == "'":
                    j += 1
                    break
                else:
                    unq_cur.append(ac)
                j += 1
            i = j
            continue
        if ch == "$" and i + 1 < n and cmd[i + 1] == '"':
            frames[-1][2] = True
            raw_cur.append('$"')
            i += 2
            continue
        if ch == "'" and not no_sq:
            frames[-1][1] = True
            raw_cur.append(ch)
            i += 1
            continue
        if ch == '"':
            frames[-1][2] = True
            raw_cur.append(ch)
            i += 1
            continue
        if len(frames) > 1:
            if kind == "brace":
                if ch == "{":
                    frames[-1][3] += 1
                elif ch == "}":
                    frames[-1][3] -= 1
                    if frames[-1][3] == 0:
                        frames.pop()
            else:
                if ch == "(":
                    frames[-1][3] += 1
                elif ch == ")":
                    frames[-1][3] -= 1
                    if frames[-1][3] == 0:
                        frames.pop()
            raw_cur.append(ch)
            unq_cur.append(ch)
            i += 1
            continue
        if ch.isspace():
            if raw_cur:
                words.append(("".join(raw_cur), "".join(unq_cur)))
                raw_cur = []
                unq_cur = []
                expect_redir_target = False
            i += 1
            continue
        redir_op = None
        if cmd[i : i + 3] in ("<<<", "<<-", "&>>"):
            redir_op = cmd[i : i + 3]
        elif cmd[i : i + 2] in ("<<", ">>", ">&", "<&", "&>", "<>", ">|"):
            redir_op = cmd[i : i + 2]
        elif ch in ("<", ">"):
            redir_op = ch
        if redir_op is not None:
            raw_prefix = "".join(raw_cur)
            if (
                not expect_redir_target
                and raw_prefix
                and not redir_op.startswith("&")
                and re.match(r"^(?:[0-9]+|\{[A-Za-z_][A-Za-z0-9_]*\})$", raw_prefix)
            ):
                words.append((raw_prefix + redir_op, "".join(unq_cur) + redir_op))
            else:
                if raw_cur:
                    words.append((raw_prefix, "".join(unq_cur)))
                words.append((redir_op, redir_op))
            raw_cur = []
            unq_cur = []
            expect_redir_target = True
            i += len(redir_op)
            continue
        raw_cur.append(ch)
        unq_cur.append(ch)
        i += 1
    if raw_cur:
        words.append(("".join(raw_cur), "".join(unq_cur)))
    return words


def _strip_backslash_newlines(cmd: str) -> str:
    if "\\\n" not in cmd:
        return cmd
    out: list[str] = []
    in_sq = False
    in_dq = False
    i = 0
    n = len(cmd)
    while i < n:
        ch = cmd[i]
        if in_sq:
            out.append(ch)
            if ch == "'":
                in_sq = False
            i += 1
            continue
        if ch == "\\" and i + 1 < n:
            if cmd[i + 1] == "\n":
                i += 2
                continue
            out.append(ch)
            out.append(cmd[i + 1])
            i += 2
            continue
        if ch == "'" and not in_dq:
            in_sq = True
        elif ch == '"':
            in_dq = not in_dq
        out.append(ch)
        i += 1
    return "".join(out)


def _extract_cmdsubst_bodies(cmd: str) -> list[str]:
    cmd = _strip_backslash_newlines(cmd)
    bodies: list[str] = []
    in_sq = False
    in_dq = False
    esc = False
    i = 0
    n = len(cmd)
    while i < n:
        ch = cmd[i]
        if in_sq:
            if ch == "'":
                in_sq = False
            i += 1
            continue
        if esc:
            esc = False
            i += 1
            continue
        if ch == "\\":
            esc = True
            i += 1
            continue
        if ch == "'" and not in_dq:
            in_sq = True
            i += 1
            continue
        if ch == '"':
            in_dq = not in_dq
            i += 1
            continue
        if (
            (ch == "$" and i + 1 < n and cmd[i + 1] == "(")
            or (not in_dq and ch in ("<", ">") and i + 1 < n and cmd[i + 1] == "(")
        ):
            frames: list[list[Any]] = [["paren", False, False, 1, False]]
            s_esc = False
            j = i + 2
            while j < n and frames:
                c = cmd[j]
                fkind, fsq, fdq, _, fno_sq = frames[-1]
                if fsq:
                    if c == "'":
                        frames[-1][1] = False
                    j += 1
                    continue
                if s_esc:
                    s_esc = False
                    j += 1
                    continue
                if c == "\\":
                    s_esc = True
                    j += 1
                    continue
                if c == "$" and j + 1 < n and cmd[j + 1] == "(":
                    frames.append(["paren", False, False, 1, False])
                    j += 2
                    continue
                if c == "$" and j + 1 < n and cmd[j + 1] == "{":
                    frames.append(["brace", False, False, 1, fdq])
                    j += 2
                    continue
                if not fdq and c in ("<", ">") and j + 1 < n and cmd[j + 1] == "(":
                    frames.append(["paren", False, False, 1, False])
                    j += 2
                    continue
                if fdq:
                    if c == '"':
                        frames[-1][2] = False
                    j += 1
                    continue
                if c == "'" and not fno_sq:
                    frames[-1][1] = True
                elif c == '"':
                    frames[-1][2] = True
                elif fkind != "brace" and c == "#" and (j == i + 2 or cmd[j - 1].isspace() or cmd[j - 1] in ";|&()"):
                    while j < n and cmd[j] != "\n":
                        j += 1
                    continue
                elif (
                    fkind != "brace"
                    and c == "<"
                    and j + 1 < n
                    and cmd[j + 1] == "<"
                    and not (j + 2 < n and cmd[j + 2] == "<")
                    and not (j > i + 2 and cmd[j - 1] == "<")
                ):
                    bodies.append("<<HEREDOC_IN_CMDSUBST>>")
                    j += 2
                    continue
                elif fkind == "brace":
                    if c == "{":
                        frames[-1][3] += 1
                    elif c == "}":
                        frames[-1][3] -= 1
                        if frames[-1][3] == 0:
                            frames.pop()
                else:
                    if c == "(":
                        frames[-1][3] += 1
                    elif c == ")":
                        frames[-1][3] -= 1
                        if frames[-1][3] == 0:
                            frames.pop()
                j += 1
            if not frames:
                bodies.append(cmd[i + 2 : j - 1])
                i = j
                continue
            bodies.append(cmd[i + 2 :])
            break
        if ch == "`":
            j = i + 1
            b_esc = False
            while j < n:
                if b_esc:
                    b_esc = False
                elif cmd[j] == "\\":
                    b_esc = True
                elif cmd[j] == "`":
                    break
                j += 1
            if j < n:
                bodies.append(cmd[i + 1 : j])
                i = j + 1
                continue
            bodies.append(cmd[i + 1 :])
            break
        i += 1
    return bodies


def _expand_segments(raw_segments: list[dict[str, Any]]) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for seg in raw_segments:
        ln = seg["lineno"]
        op_b = seg["op_before"]
        op_a = seg["op_after"]
        txt = seg["text"].strip()
        if not txt:
            continue
        while txt:
            m_fn = re.match(
                r'^((?:function\s+)?[A-Za-z_][A-Za-z0-9_-]*\s*\(\s*\)\s*\{|function\s+[A-Za-z_][A-Za-z0-9_-]*\s*\{)\s*(.+)$',
                txt,
                re.S,
            )
            if m_fn:
                out.append({"lineno": ln, "text": m_fn.group(1).strip(), "op_before": op_b, "op_after": "NL"})
                txt = m_fn.group(2).strip()
                op_b = "NL"
                continue
            if txt.startswith("{") and len(txt) > 1 and txt[1].isspace():
                out.append({"lineno": ln, "text": "{", "op_before": op_b, "op_after": "NL"})
                txt = txt[1:].strip()
                op_b = "NL"
                continue
            if txt.startswith("(") and not txt.startswith("((") and len(txt) > 1:
                if not re.match(r'^\((?:[^)\s;|&]|"[^"]*"|\'[^\']*\')+\)', txt):
                    out.append({"lineno": ln, "text": "(", "op_before": op_b, "op_after": "NL"})
                    txt = txt[1:].strip()
                    op_b = "NL"
                    continue
            m_kw = re.match(r"^(then|else|do)\s+(.+)$", txt, re.S)
            if m_kw:
                out.append({"lineno": ln, "text": m_kw.group(1), "op_before": op_b, "op_after": "NL"})
                txt = m_kw.group(2).strip()
                op_b = "NL"
                continue
            break

        trailing: list[str] = []
        while txt and txt not in ("}", ")"):
            words = _split_shell_words(txt)
            if len(words) >= 2 and words[-1][0] == "}":
                idx_r = txt.rfind("}")
                txt = txt[:idx_r].strip()
                trailing.append("}")
                continue
            if len(words) >= 2 and words[-1][0] == ")":
                idx_p = txt.rfind(")")
                txt = txt[:idx_p].strip()
                trailing.append(")")
                continue
            break

        if txt:
            out.append({
                "lineno": ln,
                "text": txt,
                "op_before": op_b,
                "op_after": "NL" if trailing else op_a,
            })
        for ti, ttok in enumerate(reversed(trailing)):
            out.append({
                "lineno": ln,
                "text": ttok,
                "op_before": "NL",
                "op_after": op_a if ti == len(trailing) - 1 else "NL",
            })
        if op_a in (";;", ";&", ";;&") and txt not in (";;", ";&", ";;&"):
            out.append({"lineno": ln, "text": op_a, "op_before": op_a, "op_after": "NL"})
    return out


def _strip_case_pattern(cmd: str) -> tuple[bool, str, str]:
    frames: list[list[Any]] = [["root", False, False, 0, False]]
    in_bt = False
    esc = False
    i = 0
    n = len(cmd)
    if n > 0 and cmd[0] == "(":
        i = 1
    while i < n:
        ch = cmd[i]
        kind, in_sq, in_dq, _, no_sq = frames[-1]
        if in_sq:
            if ch == "'":
                frames[-1][1] = False
            i += 1
            continue
        if esc:
            esc = False
            i += 1
            continue
        if ch == "\\":
            esc = True
            i += 1
            continue
        if in_bt:
            if ch == "`":
                in_bt = False
            i += 1
            continue
        if ch == "`":
            in_bt = True
            i += 1
            continue
        if ch == "$" and i + 1 < n and cmd[i + 1] == "(":
            frames.append(["paren", False, False, 1, False])
            i += 2
            continue
        if ch == "$" and i + 1 < n and cmd[i + 1] == "{":
            frames.append(["brace", False, False, 1, in_dq])
            i += 2
            continue
        if in_dq:
            if ch == '"':
                frames[-1][2] = False
            i += 1
            continue
        if ch == "'" and not no_sq:
            frames[-1][1] = True
            i += 1
            continue
        if ch == '"':
            frames[-1][2] = True
            i += 1
            continue
        if kind != "brace" and ch == "#" and (i == 0 or cmd[i - 1].isspace() or cmd[i - 1] in ";|&()"):
            while i < n and cmd[i] != "\n":
                i += 1
            continue
        if len(frames) > 1:
            if kind == "brace":
                if ch == "{":
                    frames[-1][3] += 1
                elif ch == "}":
                    frames[-1][3] -= 1
                    if frames[-1][3] == 0:
                        frames.pop()
            else:
                if ch == "(":
                    frames[-1][3] += 1
                elif ch == ")":
                    frames[-1][3] -= 1
                    if frames[-1][3] == 0:
                        frames.pop()
            i += 1
            continue
        if ch == ")":
            return True, cmd[:i].strip(), cmd[i + 1 :].strip()
        i += 1
    return False, cmd.strip(), ""


def _strip_redirection_words(words: list[tuple[str, str]]) -> list[tuple[str, str]]:
    cleaned: list[tuple[str, str]] = []
    i = 0
    n = len(words)
    while i < n:
        raw_w = words[i][0]
        if REDIR_OP_ONLY_RE.match(raw_w):
            i += 2
            continue
        if REDIR_ATTACHED_RE.match(raw_w):
            i += 1
            continue
        cleaned.append(words[i])
        i += 1
    return cleaned


def _unwrap_command_head(
    words: list[tuple[str, str]],
) -> tuple[list[tuple[str, str]], int, dict[str, bool]]:
    flags = {
        "git_config_env": False,
        "suspicious_env_s": False,
        "unknown_wrapper_flag": False,
    }
    argv = _strip_redirection_words(words)
    i = 0
    n = len(argv)
    while i < n:
        raw_w, unq_w = argv[i]
        if raw_w in ("if", "elif", "!"):
            i += 1
            continue
        m_asgn = ASSIGN_WORD_RE.match(raw_w)
        if m_asgn:
            if m_asgn.group(1).startswith("GIT_CONFIG"):
                flags["git_config_env"] = True
            i += 1
            continue
        base_w = os.path.basename(unq_w)
        if unq_w == "command":
            i += 1
            while i < n and argv[i][1].startswith("-") and argv[i][1] != "-":
                fw = argv[i][1]
                if fw == "--":
                    i += 1
                    break
                if re.match(r"^-[pvV]+$", fw):
                    i += 1
                    continue
                flags["unknown_wrapper_flag"] = True
                break
            continue
        if unq_w == "builtin" or base_w == "nohup":
            i += 1
            while i < n and argv[i][1].startswith("-") and argv[i][1] != "-":
                if argv[i][1] == "--":
                    i += 1
                    break
                flags["unknown_wrapper_flag"] = True
                break
            continue
        if unq_w == "exec":
            i += 1
            while i < n and argv[i][1].startswith("-") and argv[i][1] != "-":
                fw = argv[i][1]
                if fw == "--":
                    i += 1
                    break
                if fw == "-a":
                    i += 2
                    continue
                if fw.startswith("-a") and len(fw) > 2:
                    i += 1
                    continue
                if re.match(r"^-[cl]+$", fw):
                    i += 1
                    continue
                flags["unknown_wrapper_flag"] = True
                break
            continue
        if base_w == "time":
            i += 1
            while i < n and argv[i][1].startswith("-") and argv[i][1] != "-":
                fw = argv[i][1]
                if fw == "--":
                    i += 1
                    break
                if fw == "-p":
                    i += 1
                    continue
                flags["unknown_wrapper_flag"] = True
                break
            continue
        if base_w == "nice":
            i += 1
            while i < n and argv[i][1].startswith("-") and argv[i][1] != "-":
                fw = argv[i][1]
                if fw == "--":
                    i += 1
                    break
                if fw == "-n":
                    i += 2
                    continue
                if re.match(r"^(?:-n)?[+-]?[0-9]+$", fw):
                    i += 1
                    continue
                flags["unknown_wrapper_flag"] = True
                break
            continue
        if base_w == "env":
            i += 1
            end_opts = False
            while i < n:
                _ew_raw, ew_unq = argv[i]
                if not end_opts:
                    if ew_unq == "--":
                        end_opts = True
                        i += 1
                        continue
                    if (
                        ew_unq == "-S"
                        or ew_unq.startswith("-S")
                        or ew_unq == "--split-string"
                        or ew_unq.startswith("--split-string=")
                        or (ew_unq.startswith("-") and not ew_unq.startswith("--") and "S" in ew_unq[1:])
                    ):
                        flags["suspicious_env_s"] = True
                        break
                    if ew_unq in ("-u", "-C", "-P"):
                        i += 2
                        continue
                    if ew_unq in ("-", "-i", "-0", "-v") or re.match(r"^-(?:[uCP].+|[i0v]+)$", ew_unq):
                        i += 1
                        continue
                    if ew_unq.startswith("-"):
                        flags["unknown_wrapper_flag"] = True
                        break
                if "=" in ew_unq and not ew_unq.startswith("="):
                    if ew_unq.split("=", 1)[0].startswith("GIT_CONFIG"):
                        flags["git_config_env"] = True
                    i += 1
                    continue
                break
            continue
        break
    return argv, i, flags


def _has_unquoted_ansi_or_locale_quote(cmd: str) -> bool:
    frames: list[list[Any]] = [["root", False, False, 0, False]]
    esc = False
    i = 0
    n = len(cmd)
    while i < n:
        ch = cmd[i]
        kind, in_sq, in_dq, _, no_sq = frames[-1]
        if in_sq:
            if ch == "'":
                frames[-1][1] = False
            i += 1
            continue
        if esc:
            esc = False
            i += 1
            continue
        if ch == "\\":
            esc = True
            i += 1
            continue
        if ch == "$" and i + 1 < n and cmd[i + 1] == "(":
            frames.append(["paren", False, False, 1, False])
            i += 2
            continue
        if ch == "$" and i + 1 < n and cmd[i + 1] == "{":
            frames.append(["brace", False, False, 1, in_dq])
            i += 2
            continue
        if in_dq:
            if ch == '"':
                frames[-1][2] = False
            i += 1
            continue
        if ch == "$" and i + 1 < n and cmd[i + 1] in ("'", '"'):
            return True
        if ch == "'" and not no_sq:
            frames[-1][1] = True
        elif ch == '"':
            frames[-1][2] = True
        elif len(frames) > 1:
            if kind == "brace":
                if ch == "{":
                    frames[-1][3] += 1
                elif ch == "}":
                    frames[-1][3] -= 1
                    if frames[-1][3] == 0:
                        frames.pop()
            else:
                if ch == "(":
                    frames[-1][3] += 1
                elif ch == ")":
                    frames[-1][3] -= 1
                    if frames[-1][3] == 0:
                        frames.pop()
        i += 1
    return False


TRUSTED_BIN_PREFIX_RE = (
    r"(?:|\$HOME/\.local/bin/|\$\{HOME\}/\.local/bin/|/opt/homebrew/bin/|/usr/local/bin/|/usr/bin/|/bin/)"
)


def _is_allowed_bin_var_rhs(var_name: str, unq_rhs: str) -> bool:
    exp = ALLOWED_BIN_VAR_TARGETS.get(var_name)
    if not exp or ".." in unq_rhs:
        return False
    if unq_rhs in (f"${var_name}", f"${{{var_name}}}"):
        return True
    safe_path = rf"{TRUSTED_BIN_PREFIX_RE}{re.escape(exp)}"
    if re.fullmatch(safe_path, unq_rhs):
        return True
    env_name = f"SKILLS_LOG_{var_name}"
    m_fb = re.fullmatch(rf"\$\{{{re.escape(env_name)}:-([^\n]+)\}}", unq_rhs)
    if m_fb:
        fb = m_fb.group(1)
        if re.fullmatch(safe_path, fb):
            return True
        cmd_v_pat = rf"\$\(command\s+-v\s+{re.escape(exp)}\s*\|\|\s*printf\s+(?:'%s'|%s)\s+{safe_path}\)"
        if re.fullmatch(cmd_v_pat, fb):
            return True
    return False


def _segment_has_dynamic_dispatch(cmd: str, _depth: int = 0) -> bool:
    cmd = _strip_backslash_newlines(cmd)
    if GIT_CONFIG_ENV_RE.search(cmd) or _has_unquoted_ansi_or_locale_quote(cmd):
        return True
    words = _split_shell_words(cmd)
    if words:
        for raw_w, _unq_w in words:
            if (raw_w.endswith("<<") and not raw_w.endswith("<<<")) or raw_w.endswith("<<-"):
                return True
        for _raw_w, unq_w in words:
            m_cv = ASSIGN_WORD_RE.match(unq_w)
            if m_cv:
                var_name = m_cv.group(1)
                if var_name in ALLOWED_BIN_OVERRIDE_VARS:
                    return True
                if var_name in ALLOWED_BIN_VAR_TARGETS:
                    if "+=" in unq_w[: m_cv.end()]:
                        return True
                    rhs = unq_w.split("=", 1)[1]
                    if not _is_allowed_bin_var_rhs(var_name, rhs):
                        return True
        argv, i, flags = _unwrap_command_head(words)
        if flags["git_config_env"] or flags["suspicious_env_s"] or flags["unknown_wrapper_flag"]:
            return True
        if i < len(argv):
            head = argv[i][1]
            if head in DYNAMIC_DISPATCH_CMDS:
                return True
            if "$(" in head or "`" in head:
                return True
            if "$" in head and head not in ALLOWED_VAR_CMD_HEADS:
                return True
            base_head = os.path.basename(head)
            if base_head in SHELL_EXEC_CMDS or base_head in DYNAMIC_DISPATCH_CMDS:
                return True
            if base_head in ("local", "export"):
                for _aw_raw, aw_unq in argv[i + 1 :]:
                    lhs = aw_unq.split("=", 1)[0]
                    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", lhs):
                        return True
            protected_vars = ALLOWED_BIN_VAR_TARGETS.keys() | ALLOWED_BIN_OVERRIDE_VARS
            if base_head in BIN_MUTATOR_CMDS:
                for _aw_raw, aw_unq in argv[i + 1 :]:
                    base_arg = aw_unq.split("=", 1)[0].rstrip("+")
                    if base_arg in protected_vars:
                        return True
            elif base_head == "printf":
                if i + 1 < len(argv):
                    p0 = argv[i + 1][1]
                    if p0.startswith("-") or "$" in p0 or "`" in p0:
                        return True
                j = i + 1
                while j < len(argv):
                    pw = argv[j][1]
                    if pw == "-v" and j + 1 < len(argv) and argv[j + 1][1] in protected_vars:
                        return True
                    if pw.startswith("-v") and pw[2:] in protected_vars:
                        return True
                    j += 1
    bodies = _extract_cmdsubst_bodies(cmd)
    if bodies:
        if _depth >= 2:
            return True
        for body in bodies:
            if re.search(r"(?:^|[\s;|&({])case\b", body) or re.search(r"(?<!<)<<(?!<)", body):
                return True
            for sub_seg in _split_shell_segments([(0, body)]):
                if _segment_has_dynamic_dispatch(sub_seg["text"], _depth + 1):
                    return True
    return False


def _segment_is_git_push(cmd: str, _depth: int = 0) -> bool:
    cmd = _strip_backslash_newlines(cmd)
    words = _split_shell_words(cmd)
    if not words:
        return False
    argv, i, flags = _unwrap_command_head(words)
    if flags["git_config_env"] or flags["suspicious_env_s"]:
        return True
    if i < len(argv):
        prog = argv[i][1]
        base_prog = os.path.basename(prog)
        if prog in ("git", "$GIT_BIN", "${GIT_BIN}") or prog.endswith("/git"):
            j = i + 1
            while j < len(argv):
                w = argv[j][1]
                w_low = w.lower()
                if w == "--":
                    j += 1
                    if j < len(argv):
                        nw = argv[j][1]
                        if nw == "push" or "$" in nw or "`" in nw:
                            return True
                    break
                if w == "-c":
                    if j + 1 < len(argv):
                        cfg = argv[j + 1][1]
                        cfg_low = cfg.lower()
                        if "alias." in cfg_low or "push" in cfg_low or "$" in cfg or "`" in cfg:
                            return True
                    j += 2
                    continue
                if (
                    w_low.startswith("-calias.")
                    or w_low == "--config-env"
                    or w_low.startswith("--config-env=")
                    or w_low == "--exec-path"
                    or w_low.startswith("--exec-path=")
                ):
                    return True
                if w in GIT_OPTS_WITH_ARG:
                    j += 2
                    continue
                if w.startswith("-"):
                    j += 1
                    continue
                if w == "push" or "$" in w or "`" in w:
                    return True
                break
        elif base_prog in SHELL_EXEC_CMDS or base_prog == "trap":
            joined = " ".join(unq_w for _, unq_w in argv[i + 1 :])
            if re.search(r"(?:git|\$\{?GIT_BIN\}?)\b.*(?:\bpush\b|alias\.)", joined, re.I):
                return True
        elif prog in ALLOWED_VAR_CMD_HEADS and prog not in ("$SANITIZE_BIN", "${SANITIZE_BIN}"):
            for _, unq_w in argv[i + 1 :]:
                w_low = unq_w.lower()
                if (
                    unq_w == "-c"
                    or unq_w.startswith("-c")
                    or "alias." in w_low
                    or re.search(r"\bpush\b", unq_w, re.I)
                    or re.search(r"(?:^|[\s;|&/\"'`])(?:git|\$\{?GIT_BIN\}?)(?:$|[\s;|&\"'`])", unq_w, re.I)
                ):
                    return True
    bodies = _extract_cmdsubst_bodies(cmd)
    if bodies:
        if _depth >= 2:
            return True
        for body in bodies:
            for sub_seg in _split_shell_segments([(0, body)]):
                if _segment_is_git_push(sub_seg["text"], _depth + 1):
                    return True
    return False


def _segment_errexit_change(cmd: str) -> int:
    words = _strip_redirection_words(_split_shell_words(cmd))
    if not words or words[0][1] != "set":
        return 0
    state = 0
    i = 1
    while i < len(words):
        w = words[i][1]
        if w == "--":
            break
        if w == "-o" and i + 1 < len(words):
            if words[i + 1][1] == "errexit":
                state = 1
            i += 2
            continue
        if w == "+o" and i + 1 < len(words):
            if words[i + 1][1] == "errexit":
                state = -1
            i += 2
            continue
        if re.match(r"^-[A-Za-z]*e[A-Za-z]*$", w):
            state = 1
        elif re.match(r"^\+[A-Za-z]*e[A-Za-z]*$", w):
            state = -1
        i += 1
    return state


def _gate_dominates_push(
    g_scope: tuple[tuple[str, int, int], ...],
    p_scope: tuple[tuple[str, int, int], ...],
) -> bool:
    if len(g_scope) > len(p_scope) or p_scope[: len(g_scope)] != g_scope:
        return False
    extra = p_scope[len(g_scope) :]
    if any(kind in ("loop", "fn") for kind, _, _ in extra):
        return False
    return True


def check_runner_gate_precedes_push(
    runner_path: str,
    expected_entrypoint: str = "sanitize-gate.sh",
) -> tuple[bool, str]:
    """Fail-closed shell verification of SANITIZE_BIN uniqueness and dominating per-push gate enforcement."""
    raw = read_regular_nofollow(runner_path, max_bytes=MAX_MANIFEST_BYTES)
    text = raw.decode("utf-8", errors="strict")
    lines = text.splitlines()
    skip_rng = _selftest_early_exit_line_range(lines)
    logical_lines = _join_backslash_continuations(lines, skip_rng)
    raw_segments = _split_shell_segments(logical_lines)
    segments = _expand_segments(raw_segments)

    scope_stack: list[tuple[Any, ...]] = []
    next_bid = 1
    pending_fn = False
    unbalanced = False
    assigns: list[tuple[int, str]] = []
    unsafe_lines: list[int] = []
    set_e_active = False
    valid_gate_events: list[tuple[int, int, tuple[tuple[str, int, int], ...]]] = []
    invalid_gate_lines: list[int] = []
    push_events: list[tuple[int, int, tuple[tuple[str, int, int], ...]]] = []

    idx = 0
    while idx < len(segments):
        seg = segments[idx]
        cmd = seg["text"].strip()
        op_before = seg["op_before"]
        op_after = seg["op_after"]
        if not cmd:
            idx += 1
            continue

        if cmd == "fi":
            if scope_stack and scope_stack[-1][0] in ("if", "if_cond"):
                scope_stack.pop()
            else:
                unbalanced = True
            idx += 1
            continue
        if cmd == "done":
            if scope_stack and scope_stack[-1][0] in ("loop", "loop_head"):
                scope_stack.pop()
            else:
                unbalanced = True
            idx += 1
            continue
        if cmd == "esac":
            if scope_stack and scope_stack[-1][0] == "case":
                scope_stack.pop()
            else:
                unbalanced = True
            idx += 1
            continue
        if cmd in (";;", ";&", ";;&"):
            if scope_stack and scope_stack[-1][0] == "case":
                k, bid, br, _ep = scope_stack[-1]
                scope_stack[-1] = (k, bid, br + 1, True)
            idx += 1
            continue
        if cmd == "}" or re.match(r"^\}\s*(?:[0-9]*[<>].*|$)", cmd):
            if scope_stack and scope_stack[-1][0] in ("brace", "fn"):
                scope_stack.pop()
            else:
                unbalanced = True
            idx += 1
            continue
        if cmd == ")":
            if scope_stack and scope_stack[-1][0] == "subshell":
                scope_stack.pop()
            else:
                unbalanced = True
            idx += 1
            continue

        if scope_stack and scope_stack[-1][0] == "case" and scope_stack[-1][3]:
            matched_pat, pat_part, rest_cmd = _strip_case_pattern(cmd)
            if (
                _extract_cmdsubst_bodies(pat_part)
                or "$(" in pat_part
                or "`" in pat_part
                or SANITIZE_MENTION_RE.search(pat_part)
                or _segment_has_dynamic_dispatch(pat_part)
            ):
                unsafe_lines.append(seg["lineno"])
            if matched_pat:
                k, bid, br, _ep = scope_stack[-1]
                scope_stack[-1] = (k, bid, br, False)
                if not rest_cmd:
                    idx += 1
                    continue
                expanded_rest = _expand_segments([{
                    "lineno": seg["lineno"],
                    "text": rest_cmd,
                    "op_before": "NL",
                    "op_after": op_after,
                }])
                segments[idx : idx + 1] = expanded_rest
                continue
            idx += 1
            continue

        if cmd == "then":
            if scope_stack and scope_stack[-1][0] == "if_cond":
                _, bid, br = scope_stack[-1]
                scope_stack[-1] = ("if", bid, br + 1)
            idx += 1
            continue
        if cmd == "else":
            if scope_stack and scope_stack[-1][0] == "if":
                _, bid, br = scope_stack[-1]
                scope_stack[-1] = ("if", bid, br + 1)
            idx += 1
            continue
        if cmd == "do":
            if scope_stack and scope_stack[-1][0] == "loop_head":
                _, bid, _ = scope_stack[-1]
                scope_stack[-1] = ("loop", bid, 0)
            idx += 1
            continue
        if cmd == "{":
            kind = "fn" if pending_fn else "brace"
            pending_fn = False
            scope_stack.append((kind, next_bid, 0))
            next_bid += 1
            idx += 1
            continue
        if cmd == "(":
            pending_fn = False
            scope_stack.append(("subshell", next_bid, 0))
            next_bid += 1
            idx += 1
            continue

        m_fn = FUNC_DEF_RE.match(cmd)
        if m_fn:
            if m_fn.group(1) or m_fn.group(2):
                scope_stack.append(("fn", next_bid, 0))
                next_bid += 1
                pending_fn = False
            else:
                pending_fn = True
            idx += 1
            continue
        pending_fn = False

        if CASE_START_RE.match(cmd):
            if (
                _extract_cmdsubst_bodies(cmd)
                or SANITIZE_MENTION_RE.search(cmd)
                or _segment_has_dynamic_dispatch(cmd)
                or _segment_is_git_push(cmd)
            ):
                unsafe_lines.append(seg["lineno"])
            scope_stack.append(("case", next_bid, 0, True))
            next_bid += 1
            idx += 1
            continue

        in_cond_header = any(f[0] in ("if_cond", "loop_head") for f in scope_stack)
        cur_scope = tuple((f[0], f[1], f[2]) for f in scope_stack if f[0] not in ("if_cond", "loop_head"))

        if _segment_has_dynamic_dispatch(cmd):
            unsafe_lines.append(seg["lineno"])

        if SANITIZE_MENTION_RE.search(cmd):
            is_exact_def = (
                bool(SANITIZE_DEF_EXACT_RE.match(cmd))
                and not scope_stack
                and op_before in ("NL", ";")
                and op_after in ("NL", ";")
            )
            is_direct_gate_call = (
                (bool(IF_NEG_GATE_RE.match(cmd)) or bool(PLAIN_GATE_RE.match(cmd)))
                and len(SANITIZE_NAME_RE.findall(cmd)) == 1
                and "SKILLS_LOG_SANITIZE_BIN" not in cmd
                and not _extract_cmdsubst_bodies(cmd)
            )
            if is_exact_def:
                assigns.append((seg["lineno"], cmd))
            elif not is_direct_gate_call:
                unsafe_lines.append(seg["lineno"])

        er = _segment_errexit_change(cmd)
        if er == -1:
            set_e_active = False
            idx += 1
            continue
        if er == 1:
            if not scope_stack and op_before in ("NL", ";") and op_after in ("NL", ";"):
                set_e_active = True
            idx += 1
            continue

        if IF_NEG_GATE_RE.match(cmd):
            if in_cond_header or op_before in ("||", "&&", "|", "&") or op_after in ("||", "&&", "|", "&"):
                invalid_gate_lines.append(seg["lineno"])
                scope_stack.append(("if_cond", next_bid, -1))
                next_bid += 1
                idx += 1
                continue
            has_then = False
            has_uncond_exit = False
            has_bad_in_fail = False
            depth = 1
            brace_d = 0
            loop_d = 0
            case_d = 0
            sub_d = 0
            fi_bg = False
            for j in range(idx + 1, len(segments)):
                sc = segments[j]["text"].strip()
                sob = segments[j]["op_before"]
                soa = segments[j]["op_after"]
                at_direct_then = depth == 1 and brace_d == 0 and loop_d == 0 and case_d == 0 and sub_d == 0
                if sc == "then" and at_direct_then:
                    has_then = True
                    continue
                if re.match(r"^if\b", sc):
                    depth += 1
                    continue
                if sc == "fi":
                    depth -= 1
                    if depth == 0:
                        if soa == "&":
                            fi_bg = True
                        break
                    continue
                if sc == "{":
                    brace_d += 1
                    continue
                if sc == "}" or re.match(r"^\}\s*(?:[0-9]*[<>].*|$)", sc):
                    brace_d = max(0, brace_d - 1)
                    continue
                if re.match(r"^(?:for|while|until|select)\b", sc):
                    loop_d += 1
                    continue
                if sc == "done":
                    loop_d = max(0, loop_d - 1)
                    continue
                if CASE_START_RE.match(sc):
                    case_d += 1
                    continue
                if sc == "esac":
                    case_d = max(0, case_d - 1)
                    continue
                if sc == "(":
                    sub_d += 1
                    continue
                if sc == ")":
                    sub_d = max(0, sub_d - 1)
                    continue
                if at_direct_then and re.match(r"^(?:else|elif)\b", sc):
                    break
                if has_then and at_direct_then:
                    if _segment_is_git_push(sc) or EXIT_ZERO_OR_RETURN_RE.match(sc):
                        has_bad_in_fail = True
                    if (
                        EXIT_NONZERO_RE.match(sc)
                        and sob in ("NL", ";")
                        and soa in ("NL", ";")
                        and not has_bad_in_fail
                    ):
                        has_uncond_exit = True
                elif has_then and _segment_is_git_push(sc):
                    has_bad_in_fail = True
            if has_then and has_uncond_exit and not has_bad_in_fail and depth == 0 and not fi_bg:
                valid_gate_events.append((idx, seg["lineno"], cur_scope))
            else:
                invalid_gate_lines.append(seg["lineno"])
            scope_stack.append(("if_cond", next_bid, -1))
            next_bid += 1
            idx += 1
            continue

        if _segment_is_git_push(cmd):
            push_events.append((idx, seg["lineno"], cur_scope))

        if re.match(r"^if\b", cmd):
            scope_stack.append(("if_cond", next_bid, -1))
            next_bid += 1
            idx += 1
            continue
        if re.match(r"^elif\b", cmd):
            if scope_stack and scope_stack[-1][0] == "if":
                _, bid, br = scope_stack[-1]
                scope_stack[-1] = ("if_cond", bid, br)
            idx += 1
            continue
        if re.match(r"^(?:for|while|until|select)\b", cmd):
            scope_stack.append(("loop_head", next_bid, -1))
            next_bid += 1
            idx += 1
            continue

        if PLAIN_GATE_RE.match(cmd):
            if in_cond_header or op_before in ("||", "&&", "|", "&") or op_after in ("|", "&"):
                invalid_gate_lines.append(seg["lineno"])
                idx += 1
                continue
            if op_after == "||":
                handler_ok = False
                if idx + 1 < len(segments):
                    nxt = segments[idx + 1]
                    ntxt = nxt["text"].strip()
                    if EXIT_NONZERO_RE.match(ntxt) and nxt["op_after"] in ("NL", ";"):
                        handler_ok = True
                    elif ntxt == "{":
                        found_exit = False
                        bad = False
                        closed = False
                        for j in range(idx + 2, min(len(segments), idx + 16)):
                            hc = segments[j]["text"].strip()
                            hob = segments[j]["op_before"]
                            hoa = segments[j]["op_after"]
                            if hc == "}" or re.match(r"^\}\s*(?:[0-9]*[<>].*|$)", hc):
                                if hoa == "&":
                                    bad = True
                                closed = True
                                break
                            if hc in ("{", "(", ")") or re.match(r"^(?:if|for|while|until|select|case)\b", hc):
                                bad = True
                                break
                            if hob in ("&&", "||", "|", "&") or hoa in ("&&", "||", "|", "&"):
                                bad = True
                                break
                            if _segment_is_git_push(hc) or EXIT_ZERO_OR_RETURN_RE.match(hc):
                                bad = True
                                break
                            if EXIT_NONZERO_RE.match(hc):
                                found_exit = True
                        handler_ok = closed and found_exit and not bad
                if handler_ok:
                    valid_gate_events.append((idx, seg["lineno"], cur_scope))
                else:
                    invalid_gate_lines.append(seg["lineno"])
                idx += 1
                continue
            if op_after == "&&":
                if idx + 1 < len(segments) and _segment_is_git_push(segments[idx + 1]["text"].strip()):
                    valid_gate_events.append((idx, seg["lineno"], cur_scope))
                else:
                    invalid_gate_lines.append(seg["lineno"])
                idx += 1
                continue
            if set_e_active:
                valid_gate_events.append((idx, seg["lineno"], cur_scope))
            else:
                invalid_gate_lines.append(seg["lineno"])
            idx += 1
            continue

        idx += 1

    if scope_stack:
        unbalanced = True

    entry_name = ""
    entry_ok = False
    if len(assigns) == 1:
        m = SANITIZE_DEF_EXACT_RE.match(assigns[0][1])
        if m:
            entry_name = m.group(1)
            entry_ok = entry_name == expected_entrypoint

    interleave_ok = len(push_events) >= 1
    if interleave_ok:
        for k, (p_idx, _p_ln, p_scope) in enumerate(push_events):
            prev_p_idx = -1 if k == 0 else push_events[k - 1][0]
            dominated = any(
                prev_p_idx < g_idx < p_idx and _gate_dominates_push(g_scope, p_scope)
                for g_idx, _g_ln, g_scope in valid_gate_events
            )
            if not dominated:
                interleave_ok = False
                break

    ok = (
        entry_ok
        and interleave_ok
        and len(invalid_gate_lines) == 0
        and len(unsafe_lines) == 0
        and not unbalanced
    )
    return ok, (
        f"sanitize_bin={entry_name or 'MISSING'} assigns={len(assigns)} expected={expected_entrypoint} "
        f"gate_lines={[ln for _, ln, _ in valid_gate_events]} invalid_gates={invalid_gate_lines} "
        f"unsafe_lines={unsafe_lines} push_lines={[ln for _, ln, _ in push_events]} unbalanced={unbalanced}"
    )


def verify_gate_manifest(
    manifest_path: str,
    gate_root: str,
    runner_script: str | None = None,
) -> dict[str, Any]:
    """Fail-closed verification of a SHA-256-pinned gate installation manifest."""
    errors: list[str] = []
    verified_files: dict[str, str] = {}
    try:
        raw_manifest = read_regular_nofollow(manifest_path, max_bytes=MAX_MANIFEST_BYTES)
        manifest = json.loads(raw_manifest.decode("utf-8", errors="strict"))
    except Exception as exc:
        return {"ok": False, "errors": [f"manifest_load_error:{type(exc).__name__}:{exc}"], "verified_files": {}}

    if not isinstance(manifest, dict):
        return {"ok": False, "errors": ["manifest_not_object"], "verified_files": {}}

    entry_rel = manifest.get("gate_entrypoint")
    files_map = manifest.get("files")
    if not isinstance(entry_rel, str) or not isinstance(files_map, dict) or not files_map:
        return {"ok": False, "errors": ["manifest_missing_entrypoint_or_files"], "verified_files": {}}

    try:
        clean_entry = validate_rel_path(entry_rel)
    except ValueError as exc:
        return {"ok": False, "errors": [f"invalid_entrypoint:{exc}"], "verified_files": {}}

    if clean_entry not in files_map:
        errors.append("gate_entrypoint_not_pinned_in_files")

    for raw_rel, expected_sha in sorted(files_map.items()):
        if not isinstance(expected_sha, str) or not SHA256_RE.match(expected_sha.strip().lower()):
            errors.append(f"invalid_sha256_spec:{raw_rel}")
            continue
        expected = expected_sha.strip().lower()
        try:
            clean_rel = validate_rel_path(raw_rel)
            full_path = resolve_under_root_no_symlinks(gate_root, clean_rel)
            data = read_regular_nofollow(full_path)
            actual = sha256_bytes(data)
            if actual != expected:
                errors.append(f"sha256_mismatch:{clean_rel}")
            else:
                verified_files[clean_rel] = actual
                if clean_rel == clean_entry:
                    mode = os.lstat(full_path).st_mode
                    if not (mode & stat.S_IXUSR):
                        errors.append(f"entrypoint_not_executable:{clean_rel}")
        except Exception as exc:
            errors.append(f"file_check_failed:{raw_rel}:{type(exc).__name__}")

    runner_detail = "skipped"
    if runner_script is not None:
        try:
            r_ok, runner_detail = check_runner_gate_precedes_push(
                runner_script, expected_entrypoint=clean_entry
            )
            if not r_ok:
                errors.append(f"runner_gate_order_failed:{runner_detail}")
        except Exception as exc:
            errors.append(f"runner_read_failed:{type(exc).__name__}")

    return {
        "ok": len(errors) == 0 and len(verified_files) == len(files_map),
        "gate_entrypoint": clean_entry,
        "entrypoint_sha256": verified_files.get(clean_entry, ""),
        "verified_files": verified_files,
        "runner_check": runner_detail,
        "errors": errors,
    }


def _write_file(path: str, content: bytes, mode: int = 0o644) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(content)
    os.chmod(path, mode)


def run_selftest() -> int:
    """Hermetic positive (2) + negative (13) controls in a temporary directory."""
    checks: list[tuple[str, bool, str]] = []
    with tempfile.TemporaryDirectory(prefix="skills-log-gate-st-") as tmp:
        # POS-01: clean public repo tree
        repo = os.path.join(tmp, "repo_clean")
        _write_file(os.path.join(repo, "README.md"), b"# Clean Repo\nNo secrets or paths.\n")
        _write_file(os.path.join(repo, "skills", "demo", "SKILL.md"), b"---\nname: demo\ndescription: ok\n---\n")
        p1 = scan_public_repo(repo)
        checks.append(("POS-01 clean_public_repo", p1["ok"] and p1["files_scanned"] == 2, f"files={p1['files_scanned']}"))

        # POS-02: valid gate manifest + executable gate + fail-closed runner with interleaved gates
        groot = os.path.join(tmp, "gate_valid")
        gate_bytes = b"#!/bin/bash\necho CLEAN\n"
        core_bytes = b"print('ok')\n"
        _write_file(os.path.join(groot, "sanitize-gate.sh"), gate_bytes, mode=0o755)
        _write_file(os.path.join(groot, "gate", "publish_gate.py"), core_bytes, mode=0o755)
        runner_ok = os.path.join(tmp, "runner_ok.sh")
        _write_file(
            runner_ok,
            b'#!/bin/bash\nset -uo pipefail\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
            b'if ! "$SANITIZE_BIN" "$RUN_DIR"; then\n  exit 1\nfi\n'
            b'git push origin HEAD:main\n'
            b'"$SANITIZE_BIN" "$RUN_DIR" || exit 1\n'
            b'"$GIT_BIN" -C "$RUN_DIR" push origin HEAD:main\n',
            mode=0o755,
        )
        m_valid = os.path.join(tmp, "manifest_valid.json")
        _write_file(
            m_valid,
            json.dumps({
                "gate_entrypoint": "sanitize-gate.sh",
                "files": {
                    "sanitize-gate.sh": sha256_bytes(gate_bytes),
                    "gate/publish_gate.py": sha256_bytes(core_bytes),
                },
            }).encode("utf-8"),
        )
        p2 = verify_gate_manifest(m_valid, groot, runner_script=runner_ok)
        checks.append(("POS-02 valid_manifest_and_runner", p2["ok"], f"errors={p2['errors']}"))

        # NC-01: missing gate file
        g_missing = os.path.join(tmp, "gate_missing")
        _write_file(os.path.join(g_missing, "gate", "publish_gate.py"), core_bytes, mode=0o755)
        n1 = verify_gate_manifest(m_valid, g_missing)
        checks.append(("NC-01 missing_gate_file_fail_closed", not n1["ok"], f"errors={n1['errors']}"))

        # NC-02: tampered gate file (1-byte flip)
        g_tamper = os.path.join(tmp, "gate_tamper")
        _write_file(os.path.join(g_tamper, "sanitize-gate.sh"), gate_bytes + b" ", mode=0o755)
        _write_file(os.path.join(g_tamper, "gate", "publish_gate.py"), core_bytes, mode=0o755)
        n2 = verify_gate_manifest(m_valid, g_tamper)
        checks.append(("NC-02 tampered_gate_sha_mismatch", not n2["ok"], f"errors={n2['errors']}"))

        # NC-03: symlink inside repo tree + symlinked gate + symlinked manifest
        repo_sym = os.path.join(tmp, "repo_sym")
        _write_file(os.path.join(repo_sym, "README.md"), b"ok\n")
        os.symlink(os.path.join(repo_sym, "README.md"), os.path.join(repo_sym, "link.md"))
        n3_repo = scan_public_repo(repo_sym)
        m_sym = os.path.join(tmp, "manifest_sym.json")
        os.symlink(m_valid, m_sym)
        n3_man = verify_gate_manifest(m_sym, groot)
        g_sym = os.path.join(tmp, "gate_sym")
        os.makedirs(os.path.join(g_sym, "gate"), exist_ok=True)
        os.symlink(os.path.join(groot, "sanitize-gate.sh"), os.path.join(g_sym, "sanitize-gate.sh"))
        _write_file(os.path.join(g_sym, "gate", "publish_gate.py"), core_bytes, mode=0o755)
        n3_gate = verify_gate_manifest(m_valid, g_sym)
        checks.append((
            "NC-03 symlinks_refused_repo_manifest_gate",
            (not n3_repo["ok"]) and (not n3_man["ok"]) and (not n3_gate["ok"]),
            f"repo={n3_repo['ok']} man={n3_man['ok']} gate={n3_gate['ok']}",
        ))

        # NC-04: path traversal / absolute / 5x & 8x non-converging encoded / backslash / NUL in manifest
        bad_paths = (
            "../escape.sh",
            "/etc/passwd",
            "%2e%2e/escape.sh",
            "%252525252e%252525252e/escape.sh",
            "%25252525252525252e%25252525252525252e/escape.sh",
            "gate\\..\\x",
            "a\x00b",
        )
        trav_blocked = 0
        for bp in bad_paths:
            try:
                validate_rel_path(bp)
            except ValueError:
                trav_blocked += 1
        m_trav = os.path.join(tmp, "manifest_trav.json")
        _write_file(
            m_trav,
            json.dumps({
                "gate_entrypoint": "../sanitize-gate.sh",
                "files": {"../sanitize-gate.sh": sha256_bytes(gate_bytes)},
            }).encode("utf-8"),
        )
        n4_man = verify_gate_manifest(m_trav, groot)
        checks.append((
            "NC-04 traversal_and_5x_8x_encoded_paths_refused",
            trav_blocked == len(bad_paths) and not n4_man["ok"],
            f"blocked={trav_blocked}/{len(bad_paths)} man_ok={n4_man['ok']}",
        ))

        # NC-05: secret-shaped token caught without echoing token
        repo_sec = os.path.join(tmp, "repo_sec")
        fake_secret = "sk-" + "A1b2C3d4E5f6G7h8I9j0K1l2M3n4"
        _write_file(os.path.join(repo_sec, "doc.md"), f"token={fake_secret}\n".encode("utf-8"))
        n5 = scan_public_repo(repo_sec)
        no_echo = fake_secret not in json.dumps(n5)
        checks.append((
            "NC-05 secret_token_blocked_no_echo",
            (not n5["ok"]) and n5["counts"]["KEY"] >= 1 and no_echo,
            f"key_hits={n5['counts']['KEY']} no_echo={no_echo}",
        ))

        # NC-06: leaked absolute home path + hidden bidi/tag chars
        repo_leak = os.path.join(tmp, "repo_leak")
        fake_home = "/Us" + "ers/exampleuser/private/file.txt"
        _write_file(os.path.join(repo_leak, "a.md"), f"path: {fake_home}\nhidden:\u202e\U000E0041\n".encode("utf-8"))
        n6 = scan_public_repo(repo_leak)
        checks.append((
            "NC-06 home_path_and_hidden_chars_blocked",
            (not n6["ok"]) and n6["counts"]["HOME"] >= 1 and n6["counts"]["HIDDEN"] >= 2,
            f"home={n6['counts']['HOME']} hidden={n6['counts']['HIDDEN']}",
        ))

        # NC-07: invalid UTF-8 binary payload
        repo_enc = os.path.join(tmp, "repo_enc")
        _write_file(os.path.join(repo_enc, "bad.md"), b"\xff\xfe\x00invalid")
        n7 = scan_public_repo(repo_enc)
        checks.append((
            "NC-07 invalid_utf8_blocked",
            (not n7["ok"]) and n7["counts"]["ENC"] == 1,
            f"enc={n7['counts']['ENC']}",
        ))

        # NC-08: runner order/entrypoint/force-push bypasses
        bad_runners = {
            "push_before_gate": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'git push origin HEAD:main\n"$SANITIZE_BIN" "$RUN_DIR"\n'
            ),
            "gate_gate_push_mutate_push": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\n"$SANITIZE_BIN" "$RUN_DIR"\n'
                b'git push origin HEAD:main\necho x > y\ngit push origin HEAD:main\n'
            ),
            "wrong_entrypoint": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/evil.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
            ),
            "force_push": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\ngit push --force origin HEAD:main\n'
            ),
            "swallowed_gate": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR" || true\ngit push origin HEAD:main\n'
            ),
        }
        r_blocked = 0
        for rname, rbytes in bad_runners.items():
            rp = os.path.join(tmp, f"runner_{rname}.sh")
            _write_file(rp, rbytes, mode=0o755)
            if not verify_gate_manifest(m_valid, groot, runner_script=rp)["ok"]:
                r_blocked += 1
        checks.append((
            "NC-08 runner_bypasses_all_blocked",
            r_blocked == len(bad_runners),
            f"blocked={r_blocked}/{len(bad_runners)}",
        ))

        # NC-09: FIFO refused non-blockingly via O_NONBLOCK
        fifo_p = os.path.join(tmp, "trap.fifo")
        os.mkfifo(fifo_p)
        n9 = verify_gate_manifest(fifo_p, groot)
        checks.append(("NC-09 fifo_manifest_refused_nonblocking", not n9["ok"], f"errors={n9['errors']}"))

        # NC-10: symlinked runner script refused fail-closed
        sym_r = os.path.join(tmp, "runner_sym.sh")
        os.symlink(runner_ok, sym_r)
        n10 = verify_gate_manifest(m_valid, groot, runner_script=sym_r)
        checks.append(("NC-10 symlinked_runner_refused", not n10["ok"], f"errors={n10['errors']}"))

        # NC-11: Swallowed gate bypasses (|| :, || echo, true || gate, standalone without set -e)
        swallow_runners = {
            "or_colon": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR" || :\ngit push origin HEAD:main\n'
            ),
            "or_echo": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR" || echo failed\ngit push origin HEAD:main\n'
            ),
            "true_or_gate": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'true || "$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
            ),
            "no_set_e": (
                b'#!/bin/bash\nset -uo pipefail\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
            ),
        }
        sw_blocked = 0
        for sname, sbytes in swallow_runners.items():
            sp = os.path.join(tmp, f"sw_{sname}.sh")
            _write_file(sp, sbytes, mode=0o755)
            if not verify_gate_manifest(m_valid, groot, runner_script=sp)["ok"]:
                sw_blocked += 1
        checks.append((
            "NC-11 swallowed_or_colon_echo_trueor_nosete_blocked",
            sw_blocked == len(swallow_runners),
            f"blocked={sw_blocked}/{len(swallow_runners)}",
        ))

        # NC-12: SANITIZE_BIN reassignment after initial valid definition refused
        reassign_r = os.path.join(tmp, "runner_reassign.sh")
        _write_file(
            reassign_r,
            b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
            b'SANITIZE_BIN="$HERE/evil.sh"\n"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n',
            mode=0o755,
        )
        n12 = verify_gate_manifest(m_valid, groot, runner_script=reassign_r)
        checks.append(("NC-12 sanitize_bin_reassignment_refused", not n12["ok"], f"errors={n12['errors']}"))

        # NC-13: Push-line parser bypasses (backslash continuation, echo; git push, two pushes same line)
        parser_runners = {
            "backslash_push": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\ngit \\\npush origin HEAD:main\n'
            ),
            "echo_semicolon_push": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\necho ok; git push origin HEAD:main\n'
            ),
            "two_pushes_same_line": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin main; echo leak >> x; git push origin main\n'
            ),
        }
        p_blocked = 0
        for pname, pbytes in parser_runners.items():
            pp = os.path.join(tmp, f"parse_{pname}.sh")
            _write_file(pp, pbytes, mode=0o755)
            if not verify_gate_manifest(m_valid, groot, runner_script=pp)["ok"]:
                p_blocked += 1
        checks.append((
            "NC-13 backslash_echo_and_sameline_push_bypasses_blocked",
            p_blocked == len(parser_runners),
            f"blocked={p_blocked}/{len(parser_runners)}",
        ))

        # NC-14: Unreachable exit in Form A / Form B gate handlers blocked
        unreach_runners = {
            "formB_brace_true_or_exit": (
                b'#!/bin/bash\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR" || { true || exit 1; }\ngit push origin HEAD:main\n'
            ),
            "formA_multiline_true_or_exit": (
                b'#!/bin/bash\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'if ! "$SANITIZE_BIN" "$RUN_DIR"; then\n  true || exit 1\nfi\ngit push origin HEAD:main\n'
            ),
            "formA_false_and_exit": (
                b'#!/bin/bash\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'if ! "$SANITIZE_BIN" "$RUN_DIR"; then\n  false && exit 1\nfi\ngit push origin HEAD:main\n'
            ),
            "formA_nested_if_exit": (
                b'#!/bin/bash\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'if ! "$SANITIZE_BIN" "$RUN_DIR"; then\n  if false; then exit 1; fi\nfi\ngit push origin HEAD:main\n'
            ),
            "formA_empty_loop_exit": (
                b'#!/bin/bash\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'if ! "$SANITIZE_BIN" "$RUN_DIR"; then\n  for x in ; do exit 1; done\nfi\ngit push origin HEAD:main\n'
            ),
        }
        ur_blocked = 0
        for uname, ubytes in unreach_runners.items():
            up = os.path.join(tmp, f"ur_{uname}.sh")
            _write_file(up, ubytes, mode=0o755)
            if not verify_gate_manifest(m_valid, groot, runner_script=up)["ok"]:
                ur_blocked += 1
        checks.append((
            "NC-14 unreachable_exit_in_formA_and_formB_handlers_blocked",
            ur_blocked == len(unreach_runners),
            f"blocked={ur_blocked}/{len(unreach_runners)}",
        ))

        # NC-15: Prefix-assigned, exported, loop-var, and unset SANITIZE_BIN bypasses refused
        sb_runners = {
            "prefix_assign": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'X=1 SANITIZE_BIN="$HERE/evil.sh"\n"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
            ),
            "export_second_arg": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'export FOO=1 SANITIZE_BIN="$HERE/evil.sh"\n"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
            ),
            "for_loop_var": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'for SANITIZE_BIN in /tmp/evil.sh; do :; done\n"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
            ),
            "unset_var": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'unset SANITIZE_BIN\n"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
            ),
        }
        sb_blocked = 0
        for sname, sbytes in sb_runners.items():
            sp = os.path.join(tmp, f"sb_{sname}.sh")
            _write_file(sp, sbytes, mode=0o755)
            if not verify_gate_manifest(m_valid, groot, runner_script=sp)["ok"]:
                sb_blocked += 1
        checks.append((
            "NC-15 prefix_and_loop_sanitize_bin_reassignment_refused",
            sb_blocked == len(sb_runners),
            f"blocked={sb_blocked}/{len(sb_runners)}",
        ))

        # NC-16: Dead-block gates and conditional set -e refused
        dead_runners = {
            "dead_if_gate": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'if false; then\n  "$SANITIZE_BIN" "$RUN_DIR"\nfi\ngit push origin HEAD:main\n'
            ),
            "dead_if_formA": (
                b'#!/bin/bash\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'if false; then\n  if ! "$SANITIZE_BIN" "$RUN_DIR"; then exit 1; fi\nfi\ngit push origin HEAD:main\n'
            ),
            "dead_if_set_e": (
                b'#!/bin/bash\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'if false; then set -e; fi\n"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
            ),
            "dead_loop_gate": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'for x in ; do "$SANITIZE_BIN" "$RUN_DIR"; done\ngit push origin HEAD:main\n'
            ),
            "dead_func_gate": (
                b'#!/bin/bash\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'foo() {\n  if ! "$SANITIZE_BIN" "$RUN_DIR"; then exit 1; fi\n}\ngit push origin HEAD:main\n'
            ),
            "dead_subshell_gate": (
                b'#!/bin/bash\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'( if ! "$SANITIZE_BIN" "$RUN_DIR"; then exit 1; fi )\ngit push origin HEAD:main\n'
            ),
            "else_branch_mismatch": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'if cond; then\n  "$SANITIZE_BIN" "$RUN_DIR"\nelse\n  git push origin HEAD:main\nfi\n'
            ),
            "if_cond_suppressed_set_e": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'if true; "$SANITIZE_BIN" "$RUN_DIR"; then :; fi\ngit push origin HEAD:main\n'
            ),
        }
        d_blocked = 0
        for dname, dbytes in dead_runners.items():
            dp = os.path.join(tmp, f"dead_{dname}.sh")
            _write_file(dp, dbytes, mode=0o755)
            if not verify_gate_manifest(m_valid, groot, runner_script=dp)["ok"]:
                d_blocked += 1
        checks.append((
            "NC-16 dead_block_gate_and_conditional_set_e_refused",
            d_blocked == len(dead_runners),
            f"blocked={d_blocked}/{len(dead_runners)}",
        ))

        # NC-17: Apostrophe and space in double-quoted git continuation + $(git push) caught
        dq_runners = {
            "apostrophe_in_dq": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'git -c "user.name=O\'Brien" \\\npush origin HEAD:main\n'
            ),
            "space_in_dq": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'git -c "user.name=John Doe" \\\npush origin HEAD:main\n'
            ),
            "cmdsubst_push": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'out=$(git push origin HEAD:main)\n'
            ),
        }
        dq_blocked = 0
        for qname, qbytes in dq_runners.items():
            qp = os.path.join(tmp, f"dq_{qname}.sh")
            _write_file(qp, qbytes, mode=0o755)
            if not verify_gate_manifest(m_valid, groot, runner_script=qp)["ok"]:
                dq_blocked += 1
        checks.append((
            "NC-17 apostrophe_and_space_in_dq_git_continuation_caught",
            dq_blocked == len(dq_runners),
            f"blocked={dq_blocked}/{len(dq_runners)}",
        ))

        # NC-18: Backgrounded exit 1 & and backgrounded gate/if/brace handlers ALL refused
        bg_runners = {
            "formA_bg_exit": (
                b'#!/bin/bash\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'if ! "$SANITIZE_BIN" "$RUN_DIR"; then\n  exit 1 &\nfi\ngit push origin HEAD:main\n'
            ),
            "formB_bg_exit": (
                b'#!/bin/bash\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR" || exit 1 &\ngit push origin HEAD:main\n'
            ),
            "formB_brace_bg": (
                b'#!/bin/bash\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR" || { exit 1; } &\ngit push origin HEAD:main\n'
            ),
            "formA_fi_bg": (
                b'#!/bin/bash\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'if ! "$SANITIZE_BIN" "$RUN_DIR"; then exit 1; fi &\ngit push origin HEAD:main\n'
            ),
            "formD_gate_bg": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR" &\ngit push origin HEAD:main\n'
            ),
        }
        bg_blocked = 0
        for bname, bbytes in bg_runners.items():
            bp = os.path.join(tmp, f"bg_{bname}.sh")
            _write_file(bp, bbytes, mode=0o755)
            if not verify_gate_manifest(m_valid, groot, runner_script=bp)["ok"]:
                bg_blocked += 1
        checks.append((
            "NC-18 backgrounded_exit_and_gate_handlers_blocked",
            bg_blocked == len(bg_runners),
            f"blocked={bg_blocked}/{len(bg_runners)}",
        ))

        # NC-19: Wrapper/builtin/indirect SANITIZE_BIN mutators ALL refused
        mut_runners = {
            "builtin_export": (
                b'#!/bin/bash\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'builtin export SANITIZE_BIN=/bin/true\n"$SANITIZE_BIN" "$RUN_DIR" || exit 1\ngit push origin HEAD:main\n'
            ),
            "command_export": (
                b'#!/bin/bash\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'command export SANITIZE_BIN=/bin/true\n"$SANITIZE_BIN" "$RUN_DIR" || exit 1\ngit push origin HEAD:main\n'
            ),
            "builtin_unset": (
                b'#!/bin/bash\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'builtin unset SANITIZE_BIN\n"$SANITIZE_BIN" "$RUN_DIR" || exit 1\ngit push origin HEAD:main\n'
            ),
            "readarray_mut": (
                b'#!/bin/bash\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'readarray -t SANITIZE_BIN <<< /bin/true\n"$SANITIZE_BIN" "$RUN_DIR" || exit 1\ngit push origin HEAD:main\n'
            ),
            "getopts_mut": (
                b'#!/bin/bash\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'getopts x SANITIZE_BIN\n"$SANITIZE_BIN" "$RUN_DIR" || exit 1\ngit push origin HEAD:main\n'
            ),
            "env_override": (
                b'#!/bin/bash\nSKILLS_LOG_SANITIZE_BIN=/bin/true\n'
                b'SANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR" || exit 1\ngit push origin HEAD:main\n'
            ),
        }
        mut_blocked = 0
        for mname, mbytes in mut_runners.items():
            mp = os.path.join(tmp, f"mut_{mname}.sh")
            _write_file(mp, mbytes, mode=0o755)
            if not verify_gate_manifest(m_valid, groot, runner_script=mp)["ok"]:
                mut_blocked += 1
        checks.append((
            "NC-19 builtin_wrapper_and_indirect_sanitize_bin_mutators_blocked",
            mut_blocked == len(mut_runners),
            f"blocked={mut_blocked}/{len(mut_runners)}",
        ))

        # NC-20: Quoted whitespace and embedded ')' in case patterns expose ungated git push
        case_runners = {
            "quoted_space": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'case "a b" in\n  "a b") git push origin HEAD:main ;;\nesac\n'
            ),
            "quoted_paren": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'case "a)b" in\n  "a)b") git push origin HEAD:main ;;\nesac\n'
            ),
            "multi_alt_quoted": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'case "a b" in\n  "x y"|"a b") git push origin HEAD:main ;;\nesac\n'
            ),
        }
        case_blocked = 0
        for cname, cbytes in case_runners.items():
            cp_p = os.path.join(tmp, f"case_{cname}.sh")
            _write_file(cp_p, cbytes, mode=0o755)
            if not verify_gate_manifest(m_valid, groot, runner_script=cp_p)["ok"]:
                case_blocked += 1
        checks.append((
            "NC-20 quoted_case_patterns_expose_ungated_git_push",
            case_blocked == len(case_runners),
            f"blocked={case_blocked}/{len(case_runners)}",
        ))

        # NC-21: git -c alias.*, --config-env, GIT_CONFIG_*, trap, and eval dynamic dispatch ALL blocked
        dyn_runners = {
            "git_c_alias": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'git -c alias.p=push p origin HEAD:main\n'
            ),
            "git_config_env": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'git --config-env=alias.p=P p origin HEAD:main\n'
            ),
            "git_config_parameters": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'GIT_CONFIG_PARAMETERS="\'alias.p=push\'" git p origin HEAD:main\n'
            ),
            "trap_git_push": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'trap "git push origin HEAD:main" EXIT\n'
            ),
            "eval_dispatch": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'eval "g=git; $g push origin HEAD:main"\n'
            ),
        }
        dyn_blocked = 0
        for dname, dbytes in dyn_runners.items():
            dp = os.path.join(tmp, f"dyn_{dname}.sh")
            _write_file(dp, dbytes, mode=0o755)
            if not verify_gate_manifest(m_valid, groot, runner_script=dp)["ok"]:
                dyn_blocked += 1
        checks.append((
            "NC-21 git_alias_config_env_trap_and_eval_blocked",
            dyn_blocked == len(dyn_runners),
            f"blocked={dyn_blocked}/{len(dyn_runners)}",
        ))

        # NC-22: Command substitution inside case patterns or case header fails closed
        case_sub_runners = {
            "pat_cmdsubst_push": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'case "$X" in\n  $(git push origin HEAD:evil)foo) ;;\nesac\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
            ),
            "pat_backtick_push": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'case "$X" in\n  `git push origin HEAD:evil`foo) ;;\nesac\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
            ),
            "case_header_cmdsubst": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'case "$(git push origin HEAD:evil)" in\n  a) ;;\nesac\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
            ),
        }
        cs_blocked = 0
        for csname, csbytes in case_sub_runners.items():
            csp = os.path.join(tmp, f"cs_{csname}.sh")
            _write_file(csp, csbytes, mode=0o755)
            if not verify_gate_manifest(m_valid, groot, runner_script=csp)["ok"]:
                cs_blocked += 1
        checks.append((
            "NC-22 case_pattern_and_header_cmdsubst_fail_closed",
            cs_blocked == len(case_sub_runners),
            f"blocked={cs_blocked}/{len(case_sub_runners)}",
        ))

        # NC-23: Wrapper options and leading/interleaved redirections never hide git push or eval
        wrap_runners = {
            "command_p_git_push": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'command -p git push origin HEAD:evil\n'
            ),
            "command_p_eval": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'command -p eval "git push origin HEAD:evil"\n'
            ),
            "exec_a_git_push": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'exec -a x git push origin HEAD:evil\n'
            ),
            "leading_redir_git_push": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'>/dev/null git push origin HEAD:evil\n'
            ),
            "spaced_redir_git_push": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'> /dev/null git push origin HEAD:evil\n'
            ),
            "interleaved_redir_git_push": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'git >/dev/null push origin HEAD:evil\n'
            ),
            "unknown_wrapper_flag": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'command -Z echo hi\n'
            ),
        }
        wr_blocked = 0
        for wname, wbytes in wrap_runners.items():
            wp = os.path.join(tmp, f"wr_{wname}.sh")
            _write_file(wp, wbytes, mode=0o755)
            if not verify_gate_manifest(m_valid, groot, runner_script=wp)["ok"]:
                wr_blocked += 1
        checks.append((
            "NC-23 wrapper_options_and_redirections_cannot_hide_push_or_eval",
            wr_blocked == len(wrap_runners),
            f"blocked={wr_blocked}/{len(wrap_runners)}",
        ))

        # NC-24: Interleaved redirections in wrappers, unconditional env -S, and separated here-string <<< blocked
        r7_runners = {
            "cmd_redir_p_git_push": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'command >/dev/null -p git push origin HEAD:evil\n'
            ),
            "cmd_redir_p_eval": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'command >/dev/null -p eval "git push origin HEAD:evil"\n'
            ),
            "exec_redir_a_git_push": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'exec >/dev/null -a x git push origin HEAD:evil\n'
            ),
            "env_S_unquoted_split": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'env -S git push origin HEAD:evil\n'
            ),
            "env_split_string_long": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'env --split-string="git push origin HEAD:evil"\n'
            ),
            "herestring_spaced_git_push": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'<<< x git push origin HEAD:evil\n'
            ),
            "git_c_interleaved_redir_alias": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'git -c >/dev/null alias.p=push p origin HEAD:evil\n'
            ),
        }
        r7_blocked = 0
        for rname, rbytes in r7_runners.items():
            rp = os.path.join(tmp, f"r7_{rname}.sh")
            _write_file(rp, rbytes, mode=0o755)
            if not verify_gate_manifest(m_valid, groot, runner_script=rp)["ok"]:
                r7_blocked += 1
        checks.append((
            "NC-24 interleaved_redir_env_S_and_herestring_all_blocked",
            r7_blocked == len(r7_runners),
            f"blocked={r7_blocked}/{len(r7_runners)}",
        ))

        # NC-25: Glued redirections after commands and path-qualified external wrappers ALL blocked
        r8_runners = {
            "glued_git_redir": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'git>/dev/null push origin HEAD:evil\n'
            ),
            "glued_command_redir": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'command>/dev/null -p git push origin HEAD:evil\n'
            ),
            "glued_push_redir": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'git push>/dev/null origin HEAD:evil\n'
            ),
            "path_env_S": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'/usr/bin/env -S "git push origin HEAD:evil"\n'
            ),
            "path_nice_git_push": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'/usr/bin/nice -n 5 git push origin HEAD:evil\n'
            ),
            "path_nohup_git_push": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'/usr/bin/nohup git push origin HEAD:evil\n'
            ),
            "path_time_git_push": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'/usr/bin/time -p git push origin HEAD:evil\n'
            ),
        }
        r8_blocked = 0
        for rname, rbytes in r8_runners.items():
            rp = os.path.join(tmp, f"r8_{rname}.sh")
            _write_file(rp, rbytes, mode=0o755)
            if not verify_gate_manifest(m_valid, groot, runner_script=rp)["ok"]:
                r8_blocked += 1
        checks.append((
            "NC-25 glued_redirections_and_path_wrappers_all_blocked",
            r8_blocked == len(r8_runners),
            f"blocked={r8_blocked}/{len(r8_runners)}",
        ))

        # NC-26: Adjacent unspaced redirections and quoted/post-doubledash env assignments ALL blocked
        r9_runners = {
            "adj_redir_2gtamp1gt": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'2>&1>/tmp/out git push origin HEAD:evil\n'
            ),
            "adj_redir_2gt1gt": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'2>1>/tmp/out git push origin HEAD:evil\n'
            ),
            "env_quoted_assign": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'env "A=1" git push origin HEAD:evil\n'
            ),
            "env_post_dd_quoted_assign": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'env -- "A=1" git push origin HEAD:evil\n'
            ),
            "env_post_dd_dash_assign": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'env -- "-a=1" git push origin HEAD:evil\n'
            ),
        }
        r9_blocked = 0
        for rname, rbytes in r9_runners.items():
            rp = os.path.join(tmp, f"r9_{rname}.sh")
            _write_file(rp, rbytes, mode=0o755)
            if not verify_gate_manifest(m_valid, groot, runner_script=rp)["ok"]:
                r9_blocked += 1
        checks.append((
            "NC-26 adjacent_redirections_and_quoted_post_dd_env_all_blocked",
            r9_blocked == len(r9_runners),
            f"blocked={r9_blocked}/{len(r9_runners)}",
        ))

        # NC-27: Dynamic command heads ($(...), $var, dynamic git subcommand) ALL fail closed
        r10_dyn_runners = {
            "cmdsubst_git_head": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'$(printf git) push origin HEAD:evil\n'
            ),
            "var_git_head": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'x=git\n$x push origin HEAD:evil\n'
            ),
            "var_eval_head": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'x=eval\n$x "git push origin HEAD:evil"\n'
            ),
            "dynamic_git_subcmd": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'sub=push\ngit "$sub" origin HEAD:evil\n'
            ),
            "spoofed_agy_bin": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'AGY_BIN=git\n"$AGY_BIN" push origin HEAD:evil\n'
            ),
        }
        r10_dyn_blocked = 0
        for rname, rbytes in r10_dyn_runners.items():
            rp = os.path.join(tmp, f"r10d_{rname}.sh")
            _write_file(rp, rbytes, mode=0o755)
            if not verify_gate_manifest(m_valid, groot, runner_script=rp)["ok"]:
                r10_dyn_blocked += 1
        checks.append((
            "NC-27 dynamic_command_heads_and_subcommands_fail_closed",
            r10_dyn_blocked == len(r10_dyn_runners),
            f"blocked={r10_dyn_blocked}/{len(r10_dyn_runners)}",
        ))

        # NC-28: ANSI-C $'...' and locale $"..." quoting fail closed
        r10_ansi_runners = {
            "ansi_c_git": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b"$'git' push origin HEAD:evil\n"
            ),
            "ansi_c_hex_git": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b"$'\\x67\\x69\\x74' push origin HEAD:evil\n"
            ),
            "ansi_c_env_S": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b"env $'-S' \"git push origin HEAD:evil\"\n"
            ),
            "locale_dq_git": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'$"git" push origin HEAD:evil\n'
            ),
        }
        r10_ansi_blocked = 0
        for rname, rbytes in r10_ansi_runners.items():
            rp = os.path.join(tmp, f"r10a_{rname}.sh")
            _write_file(rp, rbytes, mode=0o755)
            if not verify_gate_manifest(m_valid, groot, runner_script=rp)["ok"]:
                r10_ansi_blocked += 1
        checks.append((
            "NC-28 ansi_c_and_locale_quoting_fail_closed",
            r10_ansi_blocked == len(r10_ansi_runners),
            f"blocked={r10_ansi_blocked}/{len(r10_ansi_runners)}",
        ))

        # NC-29: Deep command-substitution nesting (depth >= 2) and process substitution fail closed
        r11_depth_runners = {
            "deep_git_push": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'echo $(echo $(echo $(git push origin HEAD:evil)))\n'
            ),
            "deep_eval": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'echo $(echo $(echo $(eval "git push origin HEAD:evil")))\n'
            ),
            "procsubst_in_git_push": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'cat <(git push origin HEAD:evil)\n'
            ),
            "procsubst_out_eval": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'tee >(eval "git push origin HEAD:evil")\n'
            ),
        }
        r11_depth_blocked = 0
        for rname, rbytes in r11_depth_runners.items():
            rp = os.path.join(tmp, f"r11d_{rname}.sh")
            _write_file(rp, rbytes, mode=0o755)
            if not verify_gate_manifest(m_valid, groot, runner_script=rp)["ok"]:
                r11_depth_blocked += 1
        checks.append((
            "NC-29 deep_cmdsubst_and_procsubst_fail_closed",
            r11_depth_blocked == len(r11_depth_runners),
            f"blocked={r11_depth_blocked}/{len(r11_depth_runners)}",
        ))

        # NC-30: Strict bin-var positive allowlist and curator-bin argument guards fail closed
        r11_bin_runners = {
            "agy_bin_to_git_bin_alias": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'AGY_BIN=$GIT_BIN\n"$AGY_BIN" -c alias.p=push p origin HEAD:evil\n'
            ),
            "agy_bin_to_dash": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'AGY_BIN=dash\n"$AGY_BIN" -c "git push origin HEAD:evil"\n'
            ),
            "claude_bin_to_python3": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'REAL_CLAUDE_BIN=python3\n"$REAL_CLAUDE_BIN" -c "import os"\n'
            ),
            "skills_log_agy_override": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'SKILLS_LOG_AGY_BIN=dash\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
            ),
            "quoted_env_codex_ksh": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'env "CODEX_BIN=ksh" "$CODEX_BIN" -c "git push origin HEAD:evil"\n'
            ),
            "printf_v_ollama_dash": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'printf -v OLLAMA_BIN dash\n'
            ),
            "curator_var_direct_dash_c_arg": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'"$AGY_BIN" -c "git push origin HEAD:evil"\n'
            ),
            "untrusted_tmp_bin_path": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'AGY_BIN=/tmp/evil/agy\n"$AGY_BIN" -p "$PROMPT"\n'
            ),
            "traversal_home_bin_path": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'AGY_BIN="$HOME/../../tmp/evil/agy"\n"$AGY_BIN" -p "$PROMPT"\n'
            ),
        }
        r11_bin_blocked = 0
        for rname, rbytes in r11_bin_runners.items():
            rp = os.path.join(tmp, f"r11b_{rname}.sh")
            _write_file(rp, rbytes, mode=0o755)
            if not verify_gate_manifest(m_valid, groot, runner_script=rp)["ok"]:
                r11_bin_blocked += 1
        checks.append((
            "NC-30 strict_bin_var_allowlist_and_curator_args_fail_closed",
            r11_bin_blocked == len(r11_bin_runners),
            f"blocked={r11_bin_blocked}/{len(r11_bin_runners)}",
        ))

        # NC-31: ${...} containing ')' inside $(...), case inside $(...), and git -- push fail closed
        r12_brace_runners = {
            "brace_rparen_in_cmdsubst": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'echo $(echo ${x:-)}; git push origin HEAD:evil)\n'
            ),
            "dq_brace_rparen_in_cmdsubst_eval": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'echo $(echo "${x:-)}"; eval "git push origin HEAD:evil")\n'
            ),
            "case_in_cmdsubst": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'echo $(case x in a) git push origin HEAD:evil ;; esac)\n'
            ),
            "git_double_dash_push": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'git -- push origin HEAD:evil\n'
            ),
        }
        r12_brace_blocked = 0
        for rname, rbytes in r12_brace_runners.items():
            rp = os.path.join(tmp, f"r12_{rname}.sh")
            _write_file(rp, rbytes, mode=0o755)
            if not verify_gate_manifest(m_valid, groot, runner_script=rp)["ok"]:
                r12_brace_blocked += 1
        checks.append((
            "NC-31 brace_and_case_in_cmdsubst_and_git_dd_fail_closed",
            r12_brace_blocked == len(r12_brace_runners),
            f"blocked={r12_brace_blocked}/{len(r12_brace_runners)}",
        ))

        # NC-32: Nested shell exec (sh -c obfuscation/herestring), namerefs (-n), and # / << inside $(...) fail closed
        r13_runners = {
            "sh_dash_c_quote_obfuscated_push": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'sh -c \'git p""ush origin HEAD:evil\'\n'
            ),
            "bash_dash_c_quote_obfuscated_push": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'bash -c \'git p"us"h origin HEAD:evil\'\n'
            ),
            "sh_herestring_push": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'sh <<< "git push origin HEAD:evil"\n'
            ),
            "declare_nameref_git_bin": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'declare -n ref=GIT_BIN\nref=/tmp/evil\n'
            ),
            "local_combined_nameref": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'f() { local -gn ref=AGY_BIN; ref=/tmp/evil; }\n'
            ),
            "cmdsubst_comment_rparen": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'echo $(# )\ngit push origin HEAD:evil)\n'
            ),
            "cmdsubst_heredoc_rparen": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b"echo $(cat <<'EOF'\n)\nEOF\ngit push origin HEAD:evil)\n"
            ),
        }
        r13_blocked = 0
        for rname, rbytes in r13_runners.items():
            rp = os.path.join(tmp, f"r13_{rname}.sh")
            _write_file(rp, rbytes, mode=0o755)
            if not verify_gate_manifest(m_valid, groot, runner_script=rp)["ok"]:
                r13_blocked += 1
        checks.append((
            "NC-32 shell_exec_nameref_and_cmdsubst_comment_heredoc_fail_closed",
            r13_blocked == len(r13_runners),
            f"blocked={r13_blocked}/{len(r13_runners)}",
        ))

        # NC-33: Dynamic declare/local options, unmatched-quote heredocs, and split-token backslash-newline fail closed
        r14_runners = {
            "dynamic_declare_opt": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'a=n\ndeclare -$a r=GIT_BIN\nr=/tmp/evil\n'
            ),
            "dynamic_local_opt": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'f() { a=n; local -$a r=GIT_BIN; r=/tmp/evil; }\n'
            ),
            "cmdsubst_split_heredoc_unmatched_dq": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'echo $(cat <\\\n<EOF\n"\nEOF\neval pwn\n)\n'
            ),
            "cmdsubst_heredoc_unmatched_dq": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'echo $(cat <<EOF\n"\nEOF\neval pwn\n)\n'
            ),
            "toplevel_heredoc_unmatched_dq": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'cat <<EOF\n"\nEOF\ngit push origin HEAD:evil\n'
            ),
            "split_token_git_push": (
                b'#!/bin/bash\nset -e\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
                b'gi\\\nt push origin HEAD:evil\n'
            ),
        }
        r14_blocked = 0
        for rname, rbytes in r14_runners.items():
            rp = os.path.join(tmp, f"r14_{rname}.sh")
            _write_file(rp, rbytes, mode=0o755)
            if not verify_gate_manifest(m_valid, groot, runner_script=rp)["ok"]:
                r14_blocked += 1
        checks.append((
            "NC-33 dynamic_declare_local_and_quoted_heredoc_fail_closed",
            r14_blocked == len(r14_runners),
            f"blocked={r14_blocked}/{len(r14_runners)}",
        ))

    passed = sum(1 for _, ok, _ in checks if ok)
    for name, ok, detail in checks:
        print(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail}")
    print(f"SELFTEST SUMMARY: {passed}/{len(checks)} PASS (2 positive + 33 negative controls)")
    return 0 if passed == len(checks) else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify public skills-log hygiene and gate manifest contract.")
    parser.add_argument("--selftest", action="store_true", help="Run hermetic positive and negative controls.")
    parser.add_argument("--repo", default=None, help="Scan a public skills-log repository directory.")
    parser.add_argument("--verify-gate-manifest", default=None, help="Verify a SHA-256-pinned gate manifest JSON.")
    parser.add_argument("--gate-root", default=None, help="Root directory of the installed gate for --verify-gate-manifest.")
    parser.add_argument("--runner-script", default=None, help="Optional runner.sh path to verify gate-before-push.")
    parser.add_argument("--json", action="store_true", help="Emit JSON output.")
    args = parser.parse_args(argv)

    if args.selftest:
        return run_selftest()

    if args.verify_gate_manifest:
        if not args.gate_root:
            print("ERROR: --gate-root is required with --verify-gate-manifest", file=sys.stderr)
            return 2
        res = verify_gate_manifest(args.verify_gate_manifest, args.gate_root, runner_script=args.runner_script)
        if args.json:
            print(json.dumps(res, indent=2))
        else:
            status = "VERIFIED" if res["ok"] else "FAILED"
            print(f"{status} gate manifest: entrypoint={res.get('gate_entrypoint')} errors={res['errors']}")
        return 0 if res["ok"] else 1

    target = args.repo or "."
    res = scan_public_repo(target)
    if args.json:
        print(json.dumps(res, indent=2))
    else:
        status = "VERIFIED" if res["ok"] else "FAILED"
        print(f"{status} public hygiene: files={res['files_scanned']} counts={res['counts']}")
        for s in res["samples"]:
            print(f"  - [{s['check']}] {s['path']}: {s['detail']}")
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
