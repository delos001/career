#!/usr/bin/env python3
"""
_util.py - shared I/O and date helpers for the career repo's scripts

UTF-8 text read/write, JSON loading, date formatting, and template filling
helpers used by multiple scripts. Lives alongside _config.py as a sibling helper module; the
leading underscore signals "imported, never invoked directly."

Consolidating these helpers here keeps each script's own file focused on its
concern (registry parsing, QC, apply, document assembly, etc.) and prevents
the duplication that previously had _read / _write defined separately in
each script.

Author    : Jason Delosh
Created   : 2026-05-19
Project   : career
Depends   : none (stdlib only)
"""

import datetime
import json
import os
import re


# ---------------------------------------------------------------------------
# Text file I/O
# UTF-8 throughout. _write creates parent folders if missing so callers do
# not need to scaffold directory structure ahead of time.
# ---------------------------------------------------------------------------

def read(path):
    """Read a UTF-8 text file and return its contents (raises if missing)."""
    with open(path, 'r', encoding='utf-8') as f:
        return f.read()


def write(path, text):
    """Write text to a UTF-8 file, creating parent folders if they do not exist."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)


# ---------------------------------------------------------------------------
# JSON loading
# Thin wrapper so callers don't have to repeat the UTF-8 open/json.load idiom.
# ---------------------------------------------------------------------------

def load_json(path):
    """Load a JSON file and return its parsed content."""
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


# ---------------------------------------------------------------------------
# Date formatting
# YYYY-MM is the canonical granularity for frontmatter last_researched fields;
# YYYY-MM-DD is used for build-issues log entries.
# ---------------------------------------------------------------------------

def today_ym():
    """Return the current year-month as YYYY-MM."""
    return datetime.date.today().strftime('%Y-%m')


def today_iso():
    """Return the current date as YYYY-MM-DD."""
    return datetime.date.today().strftime('%Y-%m-%d')


# ---------------------------------------------------------------------------
# Template filling and section replacement
# Used by the <skill>_assemble.py scripts. Each template documents its artifact
# in prose and carries the skeleton in its first fenced block; skeleton() pulls
# it out, fill() substitutes {{tokens}} strictly, and replace_section() rewrites
# one '## ' section in place so writes stay section-scoped.
# ---------------------------------------------------------------------------

def skeleton(templates_dir, template_name):
    """Return the skeleton block (first fenced block) from a template file."""
    text = read(os.path.join(templates_dir, template_name))
    # Regex: capture everything between the first ``` fence and the next one.
    # re.DOTALL lets '.' span newlines so the whole block is captured.
    m = re.search(r'```\n(.*?)\n```', text, re.DOTALL)
    if not m:
        raise ValueError(f'no fenced skeleton found in template: {template_name}')
    return m.group(1)


def fill(skeleton_text, values):
    """Substitute every {{token}} in a skeleton with its value.

    'values' maps token name -> replacement text. Every token must be in the
    skeleton and no {{...}} may remain afterwards - a mismatch is a bug, so it
    raises rather than writing a half-filled file.
    """
    result = skeleton_text
    for token, value in values.items():
        placeholder = '{{' + token + '}}'
        if placeholder not in result:
            raise ValueError(f'token not found in skeleton: {placeholder}')
        result = result.replace(placeholder, value)
    # Any {{...}} left over means the caller missed a token.
    leftover = re.findall(r'\{\{.*?\}\}', result)
    if leftover:
        raise ValueError(f'unfilled tokens remain: {leftover}')
    return result


def replace_section(text, heading, new_section):
    """Replace one Markdown '## heading' section in text with new_section.

    Replaces from the line '## <heading>' up to (not including) the next '## '
    heading, or end of file. Other sections, including any a downstream skill
    added, are untouched. Raises if the heading is absent.
    """
    # Regex: the '## heading' line and everything after it, lazily, up to the
    # next '## ' line or the end of the string.
    pattern = re.compile(
        r'^##[ ]' + re.escape(heading) + r'[ \t]*\n.*?(?=^##[ ]|\Z)',
        re.DOTALL | re.MULTILINE,
    )
    if not pattern.search(text):
        raise ValueError(f'section not found: ## {heading}')
    # Normalise to one trailing blank line so sections stay visually separated.
    # Replacement via lambda so a section holding a backslash (a Windows path)
    # is not read as a regex replacement template.
    replacement = new_section.rstrip() + '\n\n'
    return pattern.sub(lambda _m: replacement, text)


# ---------------------------------------------------------------------------
# Session-log interview section schema
# templates/session_log.md's '## Interview section' fenced block is the single
# authority for an interview round's field set. The prep QC scripts, the
# lifecycle op, and close-application all read it from there rather than
# carrying their own copy, so adding a field is a template edit.
# ---------------------------------------------------------------------------

_INTERVIEW_BLOCK_RE = re.compile(
    r'^##\s+Interview section\s*$.*?^```\s*$(.*?)^```\s*$',
    re.MULTILINE | re.DOTALL)
_FIELD_LABEL_RE = re.compile(r'^-\s+([^:]+):', re.MULTILINE)


def interview_section_fields(session_log_template_text):
    """Return the required '<Label>:' field labels of an interview section.

    Parsed in template order from the '## Interview section' fenced block of
    templates/session_log.md. Raises ValueError when that block is absent, so a
    template edit that removes it fails loudly rather than silently checking
    nothing.
    """
    m = _INTERVIEW_BLOCK_RE.search(session_log_template_text)
    if not m:
        raise ValueError("session_log template has no '## Interview section' "
                         "fenced block to read the field set from")
    return [f'{label.strip()}:' for label in _FIELD_LABEL_RE.findall(m.group(1))]
