#!/usr/bin/env python3
"""
jd_split_review.py - write a review file pairing each JD unit with its split

For reading only: lets a person check that the jd-splitter kept each unit's
meaning by reading the unit and its statements together. Nothing downstream
reads the review file.

It writes scratch/jd_split_review.md: the kept units of scratch/jd_sentences.md
in job-description order under their section headings, each unit quoted, with
its block from scratch/jd_split.md copied unchanged beneath it. A kept unit
with no block shows '(no split)'. Units in the appendix were not split and are
left out.

Author  : Jason Delosh
Created : 2026-12-01
Project : career
Usage   : python scripts/jd_split_review.py --folder <app_folder>
Depends : pyyaml (via _config)
"""

import argparse
import os
import re
import sys

import _config
import _util
import jd_sentences


# ---------------------------------------------------------------------------
# Building the review
# ---------------------------------------------------------------------------

# Regex: a unit block's heading in jd_split.md, '## S-001'.
_BLOCK_RE = re.compile(r'(?m)^## (S-\d+[a-z]?)\s*$')


def blocks(split_text):
    """Return {Unit ID: block body} from jd_split.md text, the body trimmed of blank edges."""
    marks = list(_BLOCK_RE.finditer(split_text))
    out = {}
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(split_text)
        out[m.group(1)] = split_text[m.end():end].strip('\n')
    return out


def render(units, split_blocks):
    """Return the review text: each kept unit quoted, its split block beneath."""
    out, heading = ['# JD split review'], None
    for u in units:
        if u['mark']:
            continue
        if u['heading'] != heading:
            heading = u['heading']
            out += ['', f'## {heading or "(no heading)"}']
        out += ['', f'### {u["id"]} (L{u["line"]})', '', f'> {u["text"]}', '',
                split_blocks.get(u['id'], '(no split)')]
    return '\n'.join(out) + '\n'


def build(folder, cfg):
    """Write the review file for one application; return its path."""
    fn = cfg['filenames']
    scratch = os.path.join(folder, fn['scratch_subdir'])
    sentences_path = os.path.join(scratch, fn['jd_sentences_file'])
    split_path = os.path.join(scratch, fn['jd_split_file'])
    for path in (sentences_path, split_path):
        if not os.path.isfile(path):
            raise FileNotFoundError(f'{path} not found')
    units = jd_sentences.read(_util.read(sentences_path))
    dest = os.path.join(scratch, fn['jd_split_review_file'])
    _util.write(dest, render(units, blocks(_util.read(split_path))))
    return dest


# ---------------------------------------------------------------------------
# Command-line entry point
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description='Write the JD split review file.')
    parser.add_argument('--folder', required=True, help='absolute path to the application folder')
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')
    _, cfg = _config.load()
    try:
        print(build(args.folder, cfg))
    except FileNotFoundError as e:
        print(f'Error: {e}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
