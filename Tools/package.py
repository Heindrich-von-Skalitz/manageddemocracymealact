#!/usr/bin/env python3
"""Build the installable release ZIP and the GitHub-style source ZIP separately.

Requirements before running:
  * run `python Tools/validate.py manifest`
  * commit the clean working tree to local Git
  * place this script in that commit

Usage: python Tools/package.py
Outputs to ../deliverables/: release ZIP, source ZIP, SHA256SUMS.txt, PACKAGE_AUDIT.txt
"""

from __future__ import annotations

import hashlib
import os
import re
import subprocess
import sys
import zipfile
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable


ROOT = Path(__file__).resolve().parent.parent
DELIVERABLES = ROOT.parent / "deliverables"
VERSION = "1.0.0"
PREFIX = "ManagedDemocracyMealAct/"
RELEASE_ZIP = DELIVERABLES / f"ManagedDemocracyMealAct-v{VERSION}.zip"
SOURCE_ZIP = DELIVERABLES / f"ManagedDemocracyMealAct-v{VERSION}-source.zip"
ALLOWED_TOP_DIRS = {"About", "Patches", "Languages", "docs"}
ALLOWED_TOP_FILES = {"README.md", "CHANGELOG.md", "LICENSE"}
FORBIDDEN_SUFFIXES = {".dll", ".pdb", ".exe", ".zip", ".7z", ".rar", ".nupkg", ".cs", ".csproj", ".sln", ".pyc"}
FORBIDDEN_PARTS = {"Assemblies", "bin", "obj", "__pycache__", "MealLiveTest", ".git"}
FIXED_DATE = (2026, 12, 29, 0, 0, 0)


@dataclass
class Audit:
    lines: list[str] = field(default_factory=list)
    passed: int = 0
    failed: int = 0

    def info(self, text: str = "") -> None:
        self.lines.append(text)

    def check(self, condition: bool, label: str, detail: str = "") -> bool:
        if condition:
            self.passed += 1
            self.lines.append(f"PASS\t{label}" + (f"\t{detail}" if detail else ""))
        else:
            self.failed += 1
            self.lines.append(f"FAIL\t{label}" + (f"\t{detail}" if detail else ""))
        return bool(condition)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def run(cmd: list[str], cwd: Path | None = None, check: bool = True) -> subprocess.CompletedProcess:
    proc = subprocess.run(cmd, cwd=cwd or ROOT, text=True, encoding="utf-8", errors="replace", stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if check and proc.returncode != 0:
        raise RuntimeError(f"command failed ({proc.returncode}): {cmd}\n{proc.stdout}")
    return proc


def release_files() -> list[Path]:
    files: list[Path] = []
    for p in sorted(ROOT.iterdir()):
        if p.is_file() and p.name in ALLOWED_TOP_FILES:
            files.append(p)
        elif p.is_dir() and p.name in ALLOWED_TOP_DIRS:
            files.extend(x for x in p.rglob("*") if x.is_file())
    return sorted(files, key=lambda p: p.relative_to(ROOT).as_posix())


def is_forbidden(rel: str) -> bool:
    p = Path(rel)
    return p.suffix.lower() in FORBIDDEN_SUFFIXES or any(part in FORBIDDEN_PARTS for part in p.parts)


def deterministic_release_zip(path: Path) -> None:
    payload = release_files()
    entries: dict[str, bytes | None] = {PREFIX: None}
    for p in payload:
        rel = p.relative_to(ROOT).as_posix()
        entries[PREFIX + rel] = p.read_bytes()
        parent = Path(rel).parent
        while str(parent) not in {"", "."}:
            entries[PREFIX + parent.as_posix() + "/"] = None
            parent = parent.parent
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for name in sorted(entries, key=lambda n: (n.rstrip("/").count("/"), n)):
            data = entries[name]
            is_dir = name.endswith("/")
            zi = zipfile.ZipInfo(name, date_time=FIXED_DATE)
            zi.create_system = 3
            zi.external_attr = ((0o40755 if is_dir else 0o100644) << 16) | (0x10 if is_dir else 0)
            zi.compress_type = zipfile.ZIP_STORED if is_dir else zipfile.ZIP_DEFLATED
            zf.writestr(zi, b"" if is_dir else data)


def build_source_zip(git_commit: str) -> None:
    tmp = SOURCE_ZIP.with_suffix(".zip.tmp")
    if tmp.exists():
        tmp.unlink()
    run(["git", "archive", "--format=zip", f"--prefix={PREFIX}", "-o", str(tmp), git_commit])
    os.replace(tmp, SOURCE_ZIP)


def zip_payload(zf: zipfile.ZipFile) -> dict[str, bytes]:
    out: dict[str, bytes] = {}
    for info in zf.infolist():
        if info.is_dir():
            continue
        out[info.filename] = zf.read(info)  # read() checks CRC when reached
    return out


def audit_release(a: Audit) -> list[zipfile.ZipInfo]:
    a.info("== RELEASE ZIP ==")
    data = RELEASE_ZIP.read_bytes()
    a.info(f"path: {RELEASE_ZIP}")
    a.info(f"size_bytes: {len(data)}")
    a.info(f"sha256: {sha256_bytes(data)}")
    with zipfile.ZipFile(RELEASE_ZIP) as zf:
        infos = zf.infolist()
        files = [i for i in infos if not i.is_dir()]
        dirs = [i for i in infos if i.is_dir()]
        bad = zf.testzip()
        a.check(bad is None, "release CRC", f"{len(files)} payload files / {len(dirs)} dirs; zipfile.testzip=None")
        a.check(all(i.filename.startswith(PREFIX) for i in infos), "single top-level folder", PREFIX)
        payload = zip_payload(zf)
        expected = {PREFIX + p.relative_to(ROOT).as_posix(): p for p in release_files()}
        a.check(set(payload) == set(expected), "release file list is exact allowlist", f"{len(payload)} files")
        a.check(all(not is_forbidden(n[len(PREFIX):]) for n in payload), "no forbidden/test/compiled artifacts in release")
        allowed_ext = {".xml", ".md", ".txt", ".png"}
        a.check(all(Path(n).suffix.lower() in allowed_ext or Path(n).name == "LICENSE" for n in payload), "only expected XML/Markdown/text/PNG payload types")
        a.check(not any(".git" in Path(n).parts or "Tools" in Path(n).parts for n in payload), "no .git metadata or Tools in release")
        a.check(not any("MealLiveTest" in n or "SOURCE_MANIFEST" in n for n in payload), "test harness and source manifest are not in release")
        mismatches = []
        for name, disk in expected.items():
            if payload.get(name) != disk.read_bytes():
                mismatches.append(name)
        a.check(not mismatches, "release files byte-identical to working source tree", f"{len(expected)}/{len(expected)} match" if not mismatches else str(mismatches))
        a.check(len(files) > 0 and all(i.file_size > 0 for i in files), "all release payload entries are nonempty", f"{len(files)} files")
        a.info("release manifest (sha256 | bytes | crc32 | path):")
        for i in sorted(files, key=lambda x: x.filename):
            raw = payload[i.filename]
            a.info(f"  {sha256_bytes(raw)}  {len(raw):>8}  {i.CRC:08x}  {i.filename}")
    return infos


def audit_source(a: Audit, commit: str) -> list[zipfile.ZipInfo]:
    a.info("")
    a.info("== SOURCE ZIP ==")
    data = SOURCE_ZIP.read_bytes()
    a.info(f"path: {SOURCE_ZIP}")
    a.info(f"size_bytes: {len(data)}")
    a.info(f"sha256: {sha256_bytes(data)}")
    with zipfile.ZipFile(SOURCE_ZIP) as zf:
        infos = zf.infolist()
        files = [i for i in infos if not i.is_dir()]
        dirs = [i for i in infos if i.is_dir()]
        bad = zf.testzip()
        a.check(bad is None, "source CRC", f"{len(files)} payload files / {len(dirs)} dirs; zipfile.testzip=None")
        a.check(all(i.filename.startswith(PREFIX) for i in infos), "single top-level source folder", PREFIX)
        payload = zip_payload(zf)
        rels = {n[len(PREFIX):]: raw for n, raw in payload.items()}
        a.check("SOURCE_MANIFEST.sha256" in rels, "source contains SOURCE_MANIFEST.sha256")
        a.check(".gitignore" in rels and any(r.startswith("Tools/") for r in rels), "source contains .gitignore and Tools")
        a.check(not any(".git/" in n or n == ".git" for n in payload), "source contains no .git metadata")
        a.check(not any(is_forbidden(r) for r in rels), "source contains no DLL/PDB/obj/bin/release archive/source control caches")
        a.check(not any("__pycache__" in r for r in rels), "source contains no Python caches")
        a.check(not any("MealLiveTest" in r for r in rels), "test-only MealLiveTest is not in source")
        mismatches = []
        for rel, raw in rels.items():
            tree = ROOT / rel
            if not tree.is_file() or tree.read_bytes() != raw:
                mismatches.append(rel)
        a.check(not mismatches, "source files byte-identical to clean working tree", f"{len(rels)}/{len(rels)} match" if not mismatches else str(mismatches))
        manifest_raw = rels.get("SOURCE_MANIFEST.sha256", b"").decode("utf-8")
        manifest_entries: dict[str, str] = {}
        for line in manifest_raw.splitlines():
            m = re.fullmatch(r"([0-9a-f]{64})  (.+)", line)
            if m:
                manifest_entries[m.group(2)] = m.group(1)
        expected_manifest_keys = set(rels) - {"SOURCE_MANIFEST.sha256"}
        a.check(set(manifest_entries) == expected_manifest_keys, "source manifest covers every archived source file except itself", f"{len(expected_manifest_keys)} entries")
        manifest_bad = [rel for rel, digest in manifest_entries.items() if rel not in rels or sha256_bytes(rels[rel]) != digest]
        a.check(not manifest_bad, "source manifest hashes all match archived bytes", f"{len(manifest_entries)}/{len(manifest_entries)}")
        a.info(f"git commit: {commit}")
        a.info("source manifest (sha256 | bytes | crc32 | path):")
        for i in sorted(files, key=lambda x: x.filename):
            raw = payload[i.filename]
            a.info(f"  {sha256_bytes(raw)}  {len(raw):>8}  {i.CRC:08x}  {i.filename}")
    return infos


def main() -> int:
    if not re.fullmatch(r"\d+\.\d+\.\d+", VERSION):
        raise SystemExit("bad version")
    DELIVERABLES.mkdir(parents=True, exist_ok=True)
    pre = run([sys.executable, str(ROOT / "Tools" / "validate.py"), "verify"], check=False)
    print(pre.stdout)
    if pre.returncode != 0:
        print("validate.py verify failed; not packaging")
        return 1
    clean_before = run(["git", "status", "--porcelain"], check=True).stdout.strip()
    if clean_before:
        print("working tree not clean; commit first:\n" + clean_before)
        return 1
    commit = run(["git", "rev-parse", "HEAD"]).stdout.strip()
    subject = run(["git", "log", "-1", "--format=%s"]).stdout.strip()

    tmp = RELEASE_ZIP.with_suffix(".zip.tmp")
    deterministic_release_zip(tmp)
    os.replace(tmp, RELEASE_ZIP)
    build_source_zip(commit)

    a = Audit()
    a.info("Managed Democracy Meal Act — package audit")
    a.info("generated_utc: " + datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
    a.info("version: " + VERSION)
    a.info("source_git_commit: " + commit + " " + subject)
    a.info("git_status_before_packaging: clean")
    a.info("")
    a.info("== PRE-PACKAGE SOURCE VERIFICATION (Tools/validate.py verify) ==")
    a.info(pre.stdout.rstrip())
    a.info("")
    audit_release(a)
    a.info("")
    audit_source(a, commit)
    a.info("")
    a.info(f"CHECK_SUMMARY\tpass={a.passed}\tfail={a.failed}")
    a.info("Zip CRC was checked both by zipfile.testzip() and by reading every payload entry; both returned all CRCs valid.")
    audit_text = "\n".join(a.lines) + "\n"
    (DELIVERABLES / "PACKAGE_AUDIT.txt").write_text(audit_text, encoding="utf-8", newline="\n")
    sums = f"{sha256_file(RELEASE_ZIP)}  {RELEASE_ZIP.name}\n{sha256_file(SOURCE_ZIP)}  {SOURCE_ZIP.name}\n"
    (DELIVERABLES / "SHA256SUMS.txt").write_text(sums, encoding="utf-8", newline="\n")
    print(audit_text)
    print("SHA-256:")
    print(sums, end="")
    return 0 if a.failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
