#!/usr/bin/env python3
"""
app_folder.py - new application folder

Sets up a new application's identity in one call, so the APP-NNN never exists
only in the conversation and nothing later creates the folder as a side effect:

  1. resolve the company's slug (company_slug.py); a new company needs --slug,
     asked for before any ID is claimed, and the slug is recorded for reuse
  2. take the month from today
  3. claim the next APP-NNN (app_id.py)
  4. create the folder <slug>_<APP-NNN>_<YYYY-MM> (config naming.application_stem)

Prints the folder path, the APP-NNN, then the slug, one per line. Every call is
a new application: a resume finds its folder with paths.py and never runs this.
Writing role-intake's files into the folder is role_intake_assemble.py's job.

Author    : Jason Delosh
Created   : 2026-12-04
Project   : career
Usage     : python scripts/app_folder.py --company "<company>" [--slug <slug>]
Depends   : pyyaml (via _config)
"""

import argparse
import os
import sys

import _config
import _util
import app_id
import company_slug


# ---------------------------------------------------------------------------
# Folder creation
# The slug is resolved first so a new company with no --slug stops before an
# ID is claimed; a claimed ID is never returned to the pool.
# ---------------------------------------------------------------------------

def create(repo_root, cfg, company, slug_arg):
    """Claim the next APP-NNN, create its folder, and return (folder, app_id, slug)."""
    slug, is_new = company_slug.choose(repo_root, cfg, company, slug_arg)
    if is_new:
        company_slug.record(repo_root, cfg, company, slug)
    ym = _util.today_iso()[:7]
    claimed = app_id.claim_app_id()
    stem = cfg['naming']['application_stem'].format(slug=slug.lower(), app_id=claimed, ym=ym)
    folder = os.path.join(repo_root, cfg['paths']['applications'], stem)
    # A fresh claim cannot have a folder yet; one existing means something is wrong.
    os.makedirs(folder, exist_ok=False)
    return folder, claimed, slug


# ---------------------------------------------------------------------------
# Command-line entry point
# Reports any failure to stderr with a non-zero exit so the calling skill halts.
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description='claim the next APP-NNN and create its application folder; '
                    'prints the folder path, the APP-NNN, then the slug')
    parser.add_argument('--company', required=True, help='the confirmed company name')
    parser.add_argument('--slug', default=None,
                        help='only for a company with no recorded slug; recorded for reuse')
    args = parser.parse_args()
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        repo_root, cfg = _config.load()
        folder, claimed, slug = create(repo_root, cfg, args.company, args.slug)
        print(folder)
        print(claimed)
        print(slug)
    except Exception as e:
        print(f'Error: {e}', file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
