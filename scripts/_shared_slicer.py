#!/usr/bin/env python3
"""
_shared_slicer.py - split a keyed rules file into sections and slice it by key

Shared parsing for the rules slicers (profile_rules_slice.py, cv_rules_slice.py,
jd_rules_slice.py).
A keyed rules file is its opening text plus '## ' sections, each headed
'## KEY: name' or a bare '## KEY', with KEY in upper-case letters. This module knows nothing about
what a key means; each slicer passes its own list of valid keys and its own
shared key (the key whose sections every reader gets).

Every '## ' heading must carry a valid key. A heading with no key, or with a
key the slicer does not list, is an error: a forgotten or mistyped key would
otherwise route a section to the wrong readers without anyone noticing.

Author    : Jason Delosh
Created   : 2026-11-16
Project   : career
Usage     : imported by the slicers; not run directly
Depends   : (stdlib only)
"""

import re


# ---------------------------------------------------------------------------
# Section parsing
# ---------------------------------------------------------------------------

# Regex: a keyed section heading line, '## KEY: name' or a bare '## KEY',
# capturing its key.
_KEYED_RE = re.compile(r'^## ([A-Z]+)(?:: .*)?\s*$')


def sections(text):
    """Return (opening, [(key or None, heading line, section text)])."""
    # Splitting before each '## ' line leaves the opening text first, empty
    # when the file starts with a section.
    opening, *body = re.split(r'(?m)^(?=## )', text)
    out = []
    for part in body:
        heading = part.splitlines()[0]
        m = _KEYED_RE.match(heading)
        out.append((m.group(1) if m else None, heading, part))
    return opening, out


def keys(text):
    """Return the keys a rules file has sections for, in file order."""
    return [key for key, _, _ in sections(text)[1] if key]


# ---------------------------------------------------------------------------
# Validation and slicing
# ---------------------------------------------------------------------------

def check_keys(text, valid, shared):
    """Raise ValueError naming every heading with no key or an unknown key."""
    allowed = set(valid) | {shared}
    problems = []
    for key, heading, _ in sections(text)[1]:
        if key is None:
            problems.append(f'no key: {heading}')
        elif key not in allowed:
            problems.append(f'unknown key {key}: {heading}')
    if problems:
        raise ValueError(
            'rules file has headings that cannot be routed; valid keys are '
            f"{', '.join(sorted(allowed))}:\n  " + '\n  '.join(problems))


def slice_keys(text, wanted, valid, shared, require_section=True):
    """Return the opening, the shared sections, and each wanted key's sections.

    The file is checked first, so a slice is never taken from a file whose
    routing is broken. An unknown wanted key is always an error. With
    require_section, a valid key the file has no section for is also an error,
    never a silent fall back to the shared sections alone; a slicer whose
    readers take several files, some holding only shared rules for them,
    passes require_section=False.
    """
    check_keys(text, valid, shared)
    unknown = [k for k in wanted if k not in valid]
    if unknown:
        raise ValueError(f"unknown key {', '.join(unknown)}; valid keys are {', '.join(sorted(valid))}")
    present = list(dict.fromkeys(keys(text)))       # file order, each key once
    missing = [k for k in wanted if k not in present]
    if missing and require_section:
        raise ValueError(
            f"no section for {', '.join(missing)}; this file has sections for "
            f"{', '.join(k for k in present if k != shared) or 'no keys'}")
    opening, parts = sections(text)
    kept = [part for key, _, part in parts if key == shared or key in wanted]
    return (opening + ''.join(kept)).rstrip() + '\n'
