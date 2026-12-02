#!/usr/bin/env python3
"""
jd_rules_slice.py - print the part of the JD processing rules a step needs

The rules for each step that works on a job description live in one file,
rules/jd-processing.md (config filenames.jd_rules_file). Each '## ' section is
headed '## <KEY>' or '## <KEY>: <name>', where KEY names the step that reads
it, and ALL marks a section every step reads. A step reads only its own
sections.

Keys are the steps listed in STEPS below. A heading with no key or an unknown
key is an error (see _shared_slicer.py), so a forgotten key fails at the first
read instead of quietly sending a section to the wrong step. A known key with
no section in the file is also an error.

Without --key the whole file prints.

Author    : Jason Delosh
Created   : 2026-11-18
Project   : career
Usage     : python scripts/jd_rules_slice.py --key SENTENCES
Depends   : pyyaml (via _config)
"""

import argparse
import os
import sys

import _config
import _shared_slicer
import _util


# ---------------------------------------------------------------------------
# Key vocabulary
# The steps a rules section can belong to. Add a step here when one gains a
# section in the rules file; a key not listed here fails the check.
# ---------------------------------------------------------------------------

SHARED_KEY = 'ALL'      # sections every step reads
STEPS = {
    'SENTENCES': 'the unit definition (jd_sentences.py, role-extract Phase 1)',
    'SLOTS': 'the slot definitions (no step reads them yet)',
}


# ---------------------------------------------------------------------------
# Loading and slicing
# ---------------------------------------------------------------------------

def load(repo_root, cfg):
    """Return the text of the JD processing rules file."""
    path = os.path.join(repo_root, cfg['paths']['rules'], cfg['filenames']['jd_rules_file'])
    if not os.path.exists(path):
        raise ValueError(f'no rules file at {path}')
    return _util.read(path)


def slice_steps(text, wanted):
    """Return the opening, the ALL sections, and each wanted step's sections."""
    return _shared_slicer.slice_keys(text, wanted, STEPS, SHARED_KEY)


# ---------------------------------------------------------------------------
# Command-line entry point
# ---------------------------------------------------------------------------

def main():
    """Parse argv, load config, print the requested slice."""
    parser = argparse.ArgumentParser(description='print the part of the JD processing rules a step needs')
    parser.add_argument('--key', dest='keys', action='append',
                        help=f"step key ({', '.join(STEPS)}); repeatable; omit to print the whole file")
    args = parser.parse_args()

    try:
        sys.stdout.reconfigure(encoding='utf-8')
        repo_root, cfg = _config.load()
        text = load(repo_root, cfg)
        sys.stdout.write(text if not args.keys else slice_steps(text, args.keys))
    except Exception as e:
        print(f'Error: {e}', file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
