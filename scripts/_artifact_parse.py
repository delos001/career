#!/usr/bin/env python3
"""
_artifact_parse.py - shared parsing for an application's markdown files

Reads the pieces several scripts need from an application's files: a '## ' or
'### ' section's body, the session log's Metadata fields, and the pending
markers left for later steps. Moved out of role_research_qc.py when the
role-research skill was retired (2026-12-10, GitHub #105); the role-classify,
role-intake, research and dispatch scripts import it.

Author  : Jason Delosh
Created : 2026-12-10
Project : career
Usage   : imported; not run directly
Depends : (stdlib only, plus _util)
"""

import os
import re

import _util


# ---------------------------------------------------------------------------
# Pending markers
# A field or section a later step fills holds '_(pending)_' until then.
# ---------------------------------------------------------------------------

PENDING = '_(pending)_'

# Pending markers and unfilled template tokens.
_PENDING_RE = re.compile(r'_\(pending\)_|\{\{[a-z_]+\}\}')

# What role-classify fills: whole session log sections, and metadata lines.
# Their pending markers are not an earlier step's to clear.
CLASSIFY_SECTIONS = ['Axis Classification', 'Axis Gaps']
_CLASSIFY_META_RE = re.compile(r'(?m)^- (?:Role Level|Industry):.*$')


# ---------------------------------------------------------------------------
# Parsing helpers
# ---------------------------------------------------------------------------

def _section_body(text, heading, depth=2):
    """Return the body of a `## `/`### ` section, or None if absent."""
    marker = '#' * depth + ' ' + heading
    lines = text.split('\n')
    start = None
    for i, line in enumerate(lines):
        if line.strip() == marker:
            start = i + 1
            break
    if start is None:
        return None
    end = len(lines)
    for j in range(start, len(lines)):
        m = re.match(r'^(#+)\s', lines[j])
        if m and len(m.group(1)) <= depth:
            end = j
            break
    return '\n'.join(lines[start:end]).strip()


def _metadata_fields(log_text):
    """Return {label: value} from the session log's ## Metadata section."""
    body = _section_body(log_text, 'Metadata')
    if body is None:
        return None
    fields = {}
    for line in body.split('\n'):
        m = re.match(r'^- (.+?):\s*(.*)$', line)
        if m:
            fields[m.group(1).strip()] = m.group(2).strip()
    return fields


def _outside_classify(text):
    """Return text with role-classify's sections and metadata lines removed.

    Used only for pending-marker scans: those parts are legitimately pending
    until role-classify runs.
    """
    for heading in CLASSIFY_SECTIONS:
        text = re.sub(rf'(?ms)^## {re.escape(heading)}[ \t]*\n.*?(?=^## |\Z)', '', text)
    return _CLASSIFY_META_RE.sub('', text)


def _read(path):
    """Read a file, or return None if it does not exist."""
    if not os.path.isfile(path):
        return None
    return _util.read(path)
