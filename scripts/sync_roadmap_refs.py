#!/usr/bin/env python3
"""Validate and synchronize numbered architecture and roadmap contracts."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HEADING = re.compile(r"^#{2,6} (\d+(?:\.\d+)+) (.+)$")
ITEM = re.compile(r"^(\s*- \[([ xX])\] (\d+(?:\.\d+)+) (.+?))(?: — \[Architecture L\d+[–-]L\d+\]\(ARCHITECTURE\.md#L\d+-L\d+\))?$")
PREAMBLE = re.compile(r"\[the shared architecture preamble\]\(ARCHITECTURE\.md#L1-L\d+\)")
ISSUE = re.compile(r"\[#(\d+)\]\(https://github\.com/YoungLionOrganization/JSON-API-Forge/issues/\d+\)")
ISSUE_ROW = re.compile(r"^\| \[#(\d+)\]\(https://github\.com/YoungLionOrganization/JSON-API-Forge/issues/(\d+)\) \| (\d+(?:\.\d+)+) \|$")


def synchronize(architecture: str, roadmap: str) -> tuple[str, int]:
    lines = architecture.splitlines()
    headings = [(i, match.group(1), match.group(2)) for i, line in enumerate(lines, 1) if (match := HEADING.fullmatch(line))]
    if not headings:
        raise ValueError("no numbered architecture requirements")
    ranges = {}
    titles = {}
    issue_ids = {}
    evidence = {}
    for index, (start, req, title) in enumerate(headings):
        if req in ranges:
            raise ValueError(f"duplicate architecture ID: {req}")
        end = headings[index + 1][0] - 1 if index + 1 < len(headings) else len(lines)
        while end > start and not lines[end - 1].strip():
            end -= 1
        ranges[req] = start, end
        titles[req] = title
        block = "\n".join(lines[start - 1 : end])
        evidence[req] = "**Baseline evidence only:**" in block or "**Verification evidence:**" in block
        for number in re.findall(r"^\*\*Reported issue:\*\* \[#(\d+)\]", block, re.MULTILINE):
            if number in issue_ids:
                raise ValueError(f"duplicate architecture issue: {number}")
            issue_ids[number] = req

    states = {}
    mapped = {}
    table = {}
    output = []
    for line in roadmap.splitlines():
        match = ITEM.fullmatch(line)
        if match:
            prefix, state, req, label = match.groups()
            if req not in ranges or req in states:
                raise ValueError(f"unknown or duplicate roadmap ID: {req}")
            if label != titles[req] and not label.startswith(titles[req] + " — "):
                raise ValueError(f"roadmap title mismatch: {req}")
            if "ARCHITECTURE.md#L" in label:
                raise ValueError(f"malformed architecture reference: {req}")
            states[req] = state.lower() == "x"
            for number in ISSUE.findall(label):
                if number in mapped:
                    raise ValueError(f"duplicate roadmap issue: {number}")
                mapped[number] = req
            start, end = ranges[req]
            line = f"{prefix} — [Architecture L{start}–L{end}](ARCHITECTURE.md#L{start}-L{end})"
        if row := ISSUE_ROW.fullmatch(line):
            number, target, req = row.groups()
            if number != target or number in table:
                raise ValueError(f"invalid or duplicate issue table entry: {number}")
            table[number] = req
        output.append(line)
    if states.keys() != ranges.keys():
        raise ValueError(f"missing roadmap IDs: {sorted(ranges.keys() - states.keys())}")
    if issue_ids != mapped or mapped != table:
        raise ValueError("architecture, roadmap and issue table mappings disagree")

    children = {key: [] for key in states}
    for req, checked in states.items():
        parts = req.split(".")
        if len(parts) == 2 and parts[1] == "0":
            continue
        parent = parts[0] + ".0" if len(parts) == 2 else ".".join(parts[:-1])
        if parent not in states:
            raise ValueError(f"missing parent for {req}: {parent}")
        children[parent].append(checked)
    for req, flags in children.items():
        if flags and states[req] != all(flags):
            raise ValueError(f"parent checkbox disagrees with children: {req}")
        if not flags and states[req] and not evidence[req]:
            raise ValueError(f"checked leaf lacks explicit evidence: {req}")

    result = "\n".join(output) + "\n"
    result, count = PREAMBLE.subn(f"[the shared architecture preamble](ARCHITECTURE.md#L1-L{headings[0][0] - 1})", result)
    if count != 1:
        raise ValueError("expected exactly one shared architecture preamble link")
    return result, len(states)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    path = ROOT / "ROADMAP.md"
    try:
        old = path.read_text(encoding="utf-8")
        new, count = synchronize((ROOT / "ARCHITECTURE.md").read_text(encoding="utf-8"), old)
        if args.check and old != new:
            raise ValueError("stale roadmap references; rerun the synchronizer without --check")
        if not args.check and old != new:
            path.write_text(new, encoding="utf-8", newline="\n")
        print(f"Verified {count} architecture references and issue mappings.")
        return 0
    except (OSError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
