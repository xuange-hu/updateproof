"""updateproof - agent-kit update provenance verifier.

Zero dependency. Distinct detector; shared evidence-first report core.
Every finding carries source, line, rule id and a truncated raw evidence line.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from ._core import (SEVERITIES, SEV_ORDER, Finding, Report, Rule, build_report,
                    make, passes, render_json, render_text)

RULES: tuple[Rule, ...] = (
    Rule("UP001", 'signer identity changed', "critical", 'update is signed by a different identity than the prior release'),
    Rule("UP002", 'signature downgraded to unsigned', "critical", 'prior release was signed but update is unsigned'),
    Rule("UP003", 'signature algorithm weakened', "high", 'update uses a weaker signature algorithm'),
    Rule("UP004", 'provenance source changed', "medium", 'build source repository changed between releases'),
)
RULE_BY_ID = {r.id: r for r in RULES}


ALG_RANK = {"ed25519": 4, "ecdsa": 4, "sha256": 3, "sha1": 2, "md5": 1, "none": 0, "": 0}


def _load(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh), None
    except (OSError, ValueError, UnicodeDecodeError) as exc:
        return None, str(exc)


def audit_files(before_path, after_path) -> Report:
    before, e1 = _load(before_path)
    after, e2 = _load(after_path)
    if e1:
        report = build_report([])
        report.errors.append(f"before: {e1}")
        return report
    if e2:
        report = build_report([])
        report.errors.append(f"after: {e2}")
        return report
    if not isinstance(before, dict) or not isinstance(after, dict):
        report = build_report([])
        report.errors.append("both releases must be JSON objects")
        return report
    findings = []
    if before.get("signer") != after.get("signer"):
        findings.append(make(RULE_BY_ID, "after.json", 2, "UP001", f"before={before.get('signer')} after={after.get('signer')}"))
    if before.get("signature") and not after.get("signature"):
        findings.append(make(RULE_BY_ID, "after.json", 2, "UP002", "before signed, after unsigned"))
    ba = ALG_RANK.get(str(before.get("alg", "")).lower(), 3)
    aa = ALG_RANK.get(str(after.get("alg", "")).lower(), 3)
    if aa < ba:
        findings.append(make(RULE_BY_ID, "after.json", 2, "UP003", f"{before.get('alg')} -> {after.get('alg')}"))
    if before.get("source") != after.get("source"):
        findings.append(make(RULE_BY_ID, "after.json", 2, "UP004", f"{before.get('source')} -> {after.get('source')}"))
    return build_report(findings, scanned=1)


def audit_file(path, *extra):
    report = Report()
    report.errors.append("this tool needs two inputs; call audit_files(first, second)")
    return report
