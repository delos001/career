#!/usr/bin/env python3
"""
app_folder.py - new application folder

Sets up a new application's identity, so the APP-NNN never exists only in the
conversation and nothing later creates the folder as a side effect:

  start   claim the next APP-NNN (app_id.py) and create the folder
          <pending slug>_<APP-NNN>_<YYYY-MM> (config naming.application_stem,
          naming.pending_slug), the month taken from today. Prints the folder
          path, then the APP-NNN. role-intake starts the session log in it at
          once and names it for the company later with
          role_intake_assemble.py relabel, which renames the folder.

With no subcommand, --company [--slug] creates the folder already named for
the company (for scripts and tests): the slug is resolved first via
company_slug.py, so a new company with no --slug stops before an ID is
claimed, and a new slug is recorded for reuse. Prints the folder path, the
APP-NNN, then the slug.

Every call is a new application: a claimed ID is never returned, so an intake
abandoned after start keeps its number and its pending folder. A resume finds
the folder with paths.py and never runs this. Writing role-intake's files into
the folder is role_intake_assemble.py's job.

Author    : Jason Delosh
Created   : 2026-12-04
Project   : career
Usage     : python scripts/app_folder.py start
            python scripts/app_folder.py --company "<company>" [--slug <slug>]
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
# role-intake creates the folder before the company is confirmed, under the
# pending slug, so every file and session-log entry is saved as soon as it is
# known and any stop can be resumed by APP-NNN (role-intake-folder-first-2026-12).
# ---------------------------------------------------------------------------

def create(repo_root, cfg, slug):
    """Claim the next APP-NNN, create its folder under slug, and return (folder, app_id)."""
    claimed = app_id.claim_app_id()
    stem = cfg['naming']['application_stem'].format(slug=slug.lower(), app_id=claimed,
                                                     ym=_util.today_iso()[:7])
    folder = os.path.join(repo_root, cfg['paths']['applications'], stem)
    # A fresh claim cannot have a folder yet; one existing means something is wrong.
    os.makedirs(folder, exist_ok=False)
    return folder, claimed


# ---------------------------------------------------------------------------
# Command-line entry point
# Reports any failure to stderr with a non-zero exit so the calling skill halts.
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description='claim the next APP-NNN and create its application folder')
    sub = parser.add_subparsers(dest='cmd')
    sub.add_parser('start', help='create the folder under the pending slug; prints the folder path, then the APP-NNN')
    parser.add_argument('--company', help='without a subcommand: the company, to create the folder already named')
    parser.add_argument('--slug', default=None,
                        help='only for a company with no recorded slug; recorded for reuse')
    args = parser.parse_args()
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        repo_root, cfg = _config.load()
        if args.cmd == 'start':
            folder, claimed = create(repo_root, cfg, cfg['naming']['pending_slug'])
            print(folder)
            print(claimed)
            return
        if not args.company:
            parser.error('give start, or --company to create a folder already named')
        # The slug is resolved before an ID is claimed: a claimed ID is never returned.
        slug, is_new = company_slug.choose(repo_root, cfg, args.company, args.slug)
        if is_new:
            company_slug.record(repo_root, cfg, args.company, slug)
        folder, claimed = create(repo_root, cfg, slug)
        print(folder)
        print(claimed)
        print(slug)
    except Exception as e:
        print(f'Error: {e}', file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
