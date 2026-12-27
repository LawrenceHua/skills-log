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
  scripts pushing without a fail-closed gate invocation strictly between pushes

Modes:
  --repo <dir>                  Scan a public skills-log tree (default: .)
  --verify-gate-manifest <file> Verify a SHA-256-pinned gate package under --gate-root
  --selftest                    Run hermetic positive + 10 negative controls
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

SANITIZE_DEF_RE = re.compile(
    r'^SANITIZE_BIN="\$\{SKILLS_LOG_SANITIZE_BIN:-\$HERE/([^"}]+)\}"', re.M
)
GATE_CALL_RE = re.compile(
    r'(?:^|[;&|()]\s*|\bif\s+(?:!\s+)?)(?:["\']?\$\{?SANITIZE_BIN\}?["\']?)\s+'
)
SWALLOWED_GATE_RE = re.compile(r"(?:\|\|\s*(?:true|:)\b|;\s*true\b)")
GIT_PUSH_RE = re.compile(
    r'(?:^|[;&|()]\s*|\bif\s+(?:!\s+)?)(?:["\']?(?:\$\{?GIT_BIN\}?|(?:/[^\s"\']+/)?git)["\']?)\s+(?:[^\s;|&]+\s+)*push\b'
)
LOG_LINE_RE = re.compile(r"^(?:log|echo|printf|slack)\b")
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


def _strip_unquoted_comment(line: str) -> str:
    in_sq = False
    in_dq = False
    esc = False
    for idx, ch in enumerate(line):
        if esc:
            esc = False
            continue
        if ch == "\\" and not in_sq:
            esc = True
            continue
        if ch == "'" and not in_dq:
            in_sq = not in_sq
        elif ch == '"' and not in_sq:
            in_dq = not in_dq
        elif ch == "#" and not in_sq and not in_dq:
            return line[:idx]
    return line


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


def check_runner_gate_precedes_push(
    runner_path: str,
    expected_entrypoint: str = "sanitize-gate.sh",
) -> tuple[bool, str]:
    """Verify SANITIZE_BIN matches expected_entrypoint and a fail-closed gate precedes every git push."""
    raw = read_regular_nofollow(runner_path, max_bytes=MAX_MANIFEST_BYTES)
    text = raw.decode("utf-8", errors="strict")
    m = SANITIZE_DEF_RE.search(text)
    entry_name = m.group(1) if m else ""
    entry_ok = bool(entry_name) and entry_name == expected_entrypoint

    lines = text.splitlines()
    skip_rng = _selftest_early_exit_line_range(lines)
    gate_lines: list[int] = []
    swallowed_gates: list[int] = []
    push_lines: list[int] = []

    for lineno, raw_ln in enumerate(lines, 1):
        if skip_rng is not None and skip_rng[0] <= lineno <= skip_rng[1]:
            continue
        code = _strip_unquoted_comment(raw_ln).strip()
        if not code or LOG_LINE_RE.match(code):
            continue
        if GATE_CALL_RE.search(code):
            if SWALLOWED_GATE_RE.search(code):
                swallowed_gates.append(lineno)
            else:
                gate_lines.append(lineno)
        if GIT_PUSH_RE.search(code):
            push_lines.append(lineno)

    interleave_ok = len(push_lines) >= 1 and any(g < push_lines[0] for g in gate_lines)
    if interleave_ok:
        for k in range(1, len(push_lines)):
            if not any(push_lines[k - 1] < g < push_lines[k] for g in gate_lines):
                interleave_ok = False
                break

    ok = entry_ok and interleave_ok and len(swallowed_gates) == 0
    return ok, (
        f"sanitize_bin={entry_name or 'MISSING'} expected={expected_entrypoint} "
        f"gate_lines={gate_lines} swallowed_gates={swallowed_gates} push_lines={push_lines}"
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
    """Hermetic positive (2) + negative (10) controls in a temporary directory."""
    checks: list[tuple[str, bool, str]] = []
    with tempfile.TemporaryDirectory(prefix="skills-log-gate-st-") as tmp:
        # POS-01: clean public repo tree
        repo = os.path.join(tmp, "repo_clean")
        _write_file(os.path.join(repo, "README.md"), b"# Clean Repo\nNo secrets or paths.\n")
        _write_file(os.path.join(repo, "skills", "demo", "SKILL.md"), b"---\nname: demo\ndescription: ok\n---\n")
        p1 = scan_public_repo(repo)
        checks.append(("POS-01 clean_public_repo", p1["ok"] and p1["files_scanned"] == 2, f"files={p1['files_scanned']}"))

        # POS-02: valid gate manifest + executable gate + runner with interleaved gates before both pushes
        groot = os.path.join(tmp, "gate_valid")
        gate_bytes = b"#!/bin/bash\necho CLEAN\n"
        core_bytes = b"print('ok')\n"
        _write_file(os.path.join(groot, "sanitize-gate.sh"), gate_bytes, mode=0o755)
        _write_file(os.path.join(groot, "gate", "publish_gate.py"), core_bytes, mode=0o755)
        runner_ok = os.path.join(tmp, "runner_ok.sh")
        _write_file(
            runner_ok,
            b'#!/bin/bash\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
            b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
            b'"$SANITIZE_BIN" "$RUN_DIR"\n"$GIT_BIN" -C "$RUN_DIR" push origin HEAD:main\n',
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

        # NC-08: runner push-before-gate + double-gate-then-two-pushes + evil.sh + git push --force + || true
        bad_runners = {
            "push_before_gate": (
                b'#!/bin/bash\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'git push origin HEAD:main\n"$SANITIZE_BIN" "$RUN_DIR"\n'
            ),
            "gate_gate_push_mutate_push": (
                b'#!/bin/bash\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\n"$SANITIZE_BIN" "$RUN_DIR"\n'
                b'git push origin HEAD:main\necho x > y\ngit push origin HEAD:main\n'
            ),
            "wrong_entrypoint": (
                b'#!/bin/bash\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/evil.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\n'
            ),
            "force_push": (
                b'#!/bin/bash\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
                b'"$SANITIZE_BIN" "$RUN_DIR"\ngit push origin HEAD:main\ngit push --force origin HEAD:main\n'
            ),
            "swallowed_gate": (
                b'#!/bin/bash\nSANITIZE_BIN="${SKILLS_LOG_SANITIZE_BIN:-$HERE/sanitize-gate.sh}"\n'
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

    passed = sum(1 for _, ok, _ in checks if ok)
    for name, ok, detail in checks:
        print(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail}")
    print(f"SELFTEST SUMMARY: {passed}/{len(checks)} PASS (2 positive + 10 negative controls)")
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
