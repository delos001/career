#!/usr/bin/env python3
"""
company_slug.py - company-to-slug registry for cross-application slug reuse

Keeps one preferred folder slug per company so a repeat application for the same
company reuses the same slug (e.g. "thermofisher") instead of the user being
asked again and the slug drifting ("tfs" vs "thermofisher"). role-intake runs
lookup in Phase 3 to show the slug for confirmation; role_intake_assemble.py
relabel (Phase 4, and a corrected company) imports lookup(), choose(),
record(), checked() and replace(); app_folder.py's one-call --company form
(scripts and tests) imports choose() and record().

The registry lives at <personal>/<company_slugs_file> (both from
config.yaml), at the root of the private nested personal/ repo, as YAML keyed
by slug:

    thermofisher:
      name: Thermo Fisher Scientific

One subcommand:
  lookup    Print the slug mapped to a company name (case-insensitive, trimmed),
            or nothing if the company is not yet recorded. Never errors on a
            miss - a miss just means "ask the user".

New companies are recorded only through the imported functions, which check
the slug first.

Nothing repo-dependent is hardcoded here: the registry location comes from
config.yaml via _config.

Author    : Jason Delosh
Created   : 2026-06-23
Project   : career
Usage     : python scripts/company_slug.py lookup --company "Thermo Fisher Scientific"
Depends   : pyyaml (via _config); _util
"""

import argparse
import os
import re
import sys

import yaml

import _config
import _util


# ---------------------------------------------------------------------------
# Registry path + load/save
# The file is YAML keyed by slug with a single `name` field per entry. A header
# comment is written on every save (yaml.safe_dump drops comments), so the file
# stays self-describing when opened by hand.
# ---------------------------------------------------------------------------

_HEADER = (
    '# Company -> preferred folder slug registry.\n'
    '#\n'
    '# One entry per company, keyed by the slug used in application folder names\n'
    '# (<slug>_APP-NNN_YYYY-MM). role-intake looks a company up here before\n'
    '# asking for a slug, so a repeat application reuses the same slug. Maintained\n'
    '# by scripts/company_slug.py; edit through the script rather than by hand.\n'
)


def _registry_path(repo_root, cfg):
    return os.path.join(repo_root, cfg['paths']['personal'],
                        cfg['filenames']['company_slugs_file'])


def _load(path):
    """Return the registry as a dict {slug: {'name': ...}}; empty if absent."""
    if not os.path.exists(path):
        return {}
    data = yaml.safe_load(_util.read(path))
    # An empty or comment-only file parses to None.
    return data or {}


def _save(path, data):
    """Write the registry with its header comment, slugs in stable order."""
    body = yaml.safe_dump(data, sort_keys=True, allow_unicode=True,
                          default_flow_style=False)
    _util.write(path, _HEADER + '\n' + body)


def _norm(name):
    """Normalize a company name for comparison: trimmed, case-folded."""
    return (name or '').strip().casefold()


# ---------------------------------------------------------------------------
# Lookup and record, importable
# app_folder.py and role_intake_assemble.py relabel call these directly, so the registry rules have
# one implementation; the subcommands below are thin wrappers.
# ---------------------------------------------------------------------------

def lookup(repo_root, cfg, company):
    """Return the slug recorded for a company, or None if it is new."""
    target = _norm(company)
    for slug, entry in _load(_registry_path(repo_root, cfg)).items():
        if _norm(entry.get('name')) == target:
            return slug
    return None


# Regex: a slug is lowercase letters, digits and hyphens. A space, slash or
# underscore would break the folder name '<slug>_<APP-NNN>_<YYYY-MM>'.
_SLUG_RE = re.compile(r'[a-z0-9]+(?:-[a-z0-9]+)*')


def checked(slug):
    """Return slug trimmed and lower-cased; raise ValueError if it is not a valid slug."""
    slug = slug.strip().lower()
    if not _SLUG_RE.fullmatch(slug):
        raise ValueError(f'"{slug}" is not a valid slug: use lowercase letters, digits and hyphens only')
    return slug


def _not_pending(cfg, slug):
    """Raise when slug is the pending slug (config naming.pending_slug).

    That slug names an application folder created but not yet named for its
    company (app_folder.py start), so no company may own it.
    """
    if slug == cfg['naming']['pending_slug']:
        raise ValueError(f'"{slug}" marks an application folder not yet named; choose another slug')


def record(repo_root, cfg, company, slug):
    """Add or update a company -> slug mapping; return the stored slug.

    Collisions (same slug pointing at a different company, or the company already
    under a different slug) are warned to stderr but not fatal - the latest record
    wins, and the warning surfaces drift for a human to reconcile.
    """
    path = _registry_path(repo_root, cfg)
    data = _load(path)
    slug = checked(slug)
    company = company.strip()

    existing = data.get(slug)
    if existing and _norm(existing.get('name')) != _norm(company):
        print(f'WARNING: slug "{slug}" already maps to "{existing.get("name")}"; '
              f'overwriting with "{company}".', file=sys.stderr)
    for other_slug, entry in data.items():
        if other_slug != slug and _norm(entry.get('name')) == _norm(company):
            print(f'WARNING: company "{company}" already maps to slug '
                  f'"{other_slug}"; now also recording slug "{slug}".',
                  file=sys.stderr)

    data[slug] = {'name': company}
    _save(path, data)
    return slug


def replace(repo_root, cfg, company, slug):
    """Make slug the company's only recorded slug; return it.

    Drops every entry naming the company, then records the new one. Used when
    the user changes an application's slug; the caller checks first that no
    other application folder still uses the old slug.
    """
    _not_pending(cfg, checked(slug))
    path = _registry_path(repo_root, cfg)
    data = {s: e for s, e in _load(path).items() if _norm(e.get('name')) != _norm(company)}
    _save(path, data)
    return record(repo_root, cfg, company, slug)


def choose(repo_root, cfg, company, slug=None):
    """Return (slug, is_new) for a company; write nothing.

    A recorded company reuses its slug; passing a different one is refused so a
    second slug never appears by accident. A new company needs a slug; without
    one this raises. The caller records a new slug with record() once its own
    checks pass, so a refused run leaves the registry untouched.
    """
    known = lookup(repo_root, cfg, company)
    if known:
        if slug and slug.strip().lower() != known:
            raise ValueError(f'"{company}" already uses the slug "{known}"; '
                             f'drop --slug to reuse it')
        return known, False
    if not slug:
        raise ValueError(f'"{company}" has no recorded slug; ask the user for a short '
                         f'lowercase slug and re-run with --slug')
    slug = checked(slug)
    _not_pending(cfg, slug)
    return slug, True


# ---------------------------------------------------------------------------
# Subcommand: lookup
# Print the slug mapped to a company name, or nothing on a miss. A miss is a
# normal outcome (the company is new), not a failure, so exit stays 0.
# ---------------------------------------------------------------------------

def cmd_lookup(args, repo_root, cfg):
    slug = lookup(repo_root, cfg, args.company)
    if slug:
        print(slug)


# ---------------------------------------------------------------------------
# Command-line entry point
# Parses the subcommand, loads config, runs it, and reports any failure to
# stderr with a non-zero exit so the calling skill halts per global-rules.md.
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description='company-to-slug registry')
    sub = parser.add_subparsers(dest='command', required=True)

    p_lookup = sub.add_parser('lookup', help='print the slug for a company, or nothing on a miss')
    p_lookup.add_argument('--company', required=True)
    p_lookup.set_defaults(func=cmd_lookup)

    args = parser.parse_args()
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        repo_root, cfg = _config.load()
        args.func(args, repo_root, cfg)
    except Exception as e:
        print(f'Error: {e}', file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
