#!/usr/bin/env python3
"""
research_rules.py - print the research rules one research run needs

Research is run by three agents, one per subject (company, industry, position),
for whichever skill needs it (GitHub #105, decided 2026-12-10). What each
skill needs from a subject lives in rules/research/<subject>.md, one '## '
section per skill, headed with the skill's name ('## role-classify'). A
section several skills share names each one ('## preparation-screen,
preparation-interview'). A section with topics has one '### <topic>' each,
and a run covers one topic. rules/research/shared.md holds the rules every
run follows.

A run reads shared.md whole, the subject file's opening, and its section's
opening plus its one topic, never the whole subject file.

The skill names a heading may carry are the folders in .claude/skills/, so a
heading with a mistyped or retired skill fails at the first read instead of
quietly sending rules nowhere.

Author    : Jason Delosh
Created   : 2026-12-10
Project   : career
Usage     : python scripts/research_rules.py --subject company --skill role-classify [--topic <topic>]
Depends   : pyyaml (via _config)
"""

import argparse
import os
import re
import sys

import _config
import _util


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

RULES_DIR = 'research'          # under config paths.rules
SHARED_FILE = 'shared.md'
SUBJECTS = ('company', 'industry', 'position')


# ---------------------------------------------------------------------------
# Parsing
# ---------------------------------------------------------------------------

def skill_names(repo_root):
    """Return the skill names in .claude/skills/, the vocabulary for section headings."""
    folder = os.path.join(repo_root, '.claude', 'skills')
    return {name for name in os.listdir(folder) if os.path.isfile(os.path.join(folder, name, 'SKILL.md'))}


def sections(text):
    """Return (opening, [(skills, section text)]) for a subject file's '## ' sections."""
    opening, *parts = re.split(r'(?m)^(?=## )', text)
    out = []
    for part in parts:
        heading = part.split('\n', 1)[0][3:].strip()
        out.append(([s.strip() for s in heading.split(',') if s.strip()], part))
    return opening, out


def topics(section_text):
    """Return (section opening, {topic: topic text}) for one section."""
    opening, *parts = re.split(r'(?m)^(?=### )', section_text)
    return opening, {part.split('\n', 1)[0][4:].strip(): part for part in parts}


def load_subject(repo_root, cfg, subject):
    """Return a subject file's text, checking every heading names a real skill."""
    if subject not in SUBJECTS:
        raise ValueError(f'unknown subject {subject!r}; subjects are {", ".join(SUBJECTS)}')
    path = os.path.join(repo_root, cfg['paths']['rules'], RULES_DIR, f'{subject}.md')
    text = _util.read(path)
    known = skill_names(repo_root)
    bad = [s for skills, _ in sections(text)[1] for s in skills if s not in known]
    if bad:
        raise ValueError(f'{path} has sections for skills that do not exist: {", ".join(bad)}')
    return text


def slice_rules(repo_root, cfg, subject, skill, topic=None):
    """Return shared.md plus the part of the subject file one run needs; raise on a bad skill or topic."""
    text = load_subject(repo_root, cfg, subject)
    opening, parts = sections(text)
    matches = [part for skills, part in parts if skill in skills]
    if not matches:
        raise ValueError(f'rules/{RULES_DIR}/{subject}.md has no section for {skill}')
    section_opening, section_topics = topics(matches[0])
    if section_topics and not topic:
        raise ValueError(f'{subject} research for {skill} needs a topic: {", ".join(section_topics)}')
    if topic and topic not in section_topics:
        raise ValueError(f'{subject} research for {skill} has no topic {topic!r}'
                         + (f'; its topics are {", ".join(section_topics)}' if section_topics else ''))
    shared = _util.read(os.path.join(repo_root, cfg['paths']['rules'], RULES_DIR, SHARED_FILE))
    body = opening.rstrip() + '\n\n' + section_opening.rstrip() + ('\n\n' + section_topics[topic].rstrip() if topic else '')
    return shared.rstrip() + '\n\n' + body.strip() + '\n'


# ---------------------------------------------------------------------------
# Command-line entry point
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description='print the research rules one research run needs')
    parser.add_argument('--subject', required=True, choices=SUBJECTS)
    parser.add_argument('--skill', required=True, help='the skill running the research')
    parser.add_argument('--topic', default=None, help="one of the section's topics, where it has topics")
    args = parser.parse_args()
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        repo_root, cfg = _config.load()
        sys.stdout.write(slice_rules(repo_root, cfg, args.subject, args.skill, args.topic))
    except Exception as e:
        print(f'Error: {e}', file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
