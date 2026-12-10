"""Refuse live secrets in the tree. Key Vault secret *names* are allowed."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

from azure_cit.paths import ROOT

SKIP_DIR_NAMES = {
    ".git",
    ".venv",
    "venv",
    ".pytest_cache",
    ".ruff_cache",
    ".terraform",
    "__pycache__",
    "data",
}

PEM_BLOCK = re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")
ASSIGNED_SECRET = re.compile(
    r"(?i)(password|secret|account_key|client_secret|api_key|access_key)\s*[=:]\s*['\"][^'\"]{8,}['\"]"
)
CONN_STRING = re.compile(r"(?i)(AccountKey|SharedAccessSignature|Pwd)=[^;.\s]{8,}")
AZURE_KEY = re.compile(r"(?i)DefaultEndpointsProtocol=https;" r"AccountName=")

SCAN_SUFFIXES = {
    ".py",
    ".tf",
    ".bicep",
    ".yml",
    ".yaml",
    ".json",
    ".md",
    ".toml",
    ".txt",
    ".example",
    ".sql",
    ".ipynb",
}


@dataclass
class ScanFinding:
    path: str
    kind: str
    line: int


@dataclass
class ScanReport:
    findings: list[ScanFinding] = field(default_factory=list)
    files_scanned: int = 0

    @property
    def ok(self) -> bool:
        return not self.findings


def _iter_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        if any(part in SKIP_DIR_NAMES for part in path.parts):
            continue
        if path.name in {".env", "terraform.tfvars"}:
            files.append(path)
            continue
        if path.suffix.lower() in SCAN_SUFFIXES or path.name in {".gitignore", "Makefile"}:
            files.append(path)
    return files


def scan_tree(root: Path | None = None) -> ScanReport:
    base = root or ROOT
    report = ScanReport()
    for path in _iter_files(base):
        report.files_scanned += 1
        rel = str(path.relative_to(base)).replace("\\", "/")
        if path.name == ".env":
            report.findings.append(ScanFinding(rel, "dotenv_present", 0))
            continue
        if path.name == "terraform.tfvars":
            report.findings.append(ScanFinding(rel, "tfvars_present", 0))
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for line_no, line in enumerate(text.splitlines(), start=1):
            if PEM_BLOCK.search(line):
                report.findings.append(ScanFinding(rel, "private_key", line_no))
            if ASSIGNED_SECRET.search(line):
                report.findings.append(ScanFinding(rel, "assigned_secret", line_no))
            if CONN_STRING.search(line):
                report.findings.append(ScanFinding(rel, "connection_string", line_no))
            if AZURE_KEY.search(line):
                report.findings.append(ScanFinding(rel, "storage_connection_string", line_no))
    return report


def format_report(report: ScanReport) -> str:
    if report.ok:
        return f"scan ok: {report.files_scanned} files, no secrets"
    lines = [f"scan failed: {len(report.findings)} finding(s) in {report.files_scanned} files"]
    for item in report.findings:
        lines.append(f"  {item.path}:{item.line} {item.kind}")
    return "\n".join(lines)
