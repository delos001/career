#!/usr/bin/env python3
"""
role_intake_assemble.py - role-intake artifact assembler

Writes what the role-intake skill produces - jd_raw.txt, jd.md, comms.md and
the session log - into the application folder that app_folder.py created, and
for jd-clean a rebuilt jd.md and the JD cleaned date, so
the skill does mechanical file-writing through a deterministic tool instead of
by hand. One subcommand per write point:

  ingest    Phase 6 - save the messages as comms.md, each opened by a line
            naming its source (--comms, once per message; --append adds them
            after the messages already saved), and save the JD text
            unchanged as jd_raw.txt and copy it to jd.md, headed by the
            confirmed title and company, leaving out a job site's page label near the top (config
            job_site_labels) and any line that is only a web address. Layout
            fixes come later, after the user's deletions (ingest/jd_normalize.py).
            Clears the review files a previous jd.md left in scratch and sets
            the session log's JD cleaned date back to pending. Without
            --jd-text-file only comms.md is written (a messages fix). Refuses a
            folder that was never created. Fills the session log's JD file and
            Comms file fields once their files are written. Deletes its input
            files once saved, but only those inside the folder's scratch/
            (role-intake's working copies of the messages).
  init      Phase 1 - write the session log as soon as the folder exists: the
            APP-NNN, month and start date filled in, every other field pending
            unless given, so each fact is entered the moment it is known and
            the log shows what is not done. --replace rewrites it, refused once
            research or a later section exists, and keeps the JD cleaned date.
  set       Phases 2 and 5 - write the JD source, or the messages' sources
            ('none' when there are none), once the file is saved.
  cleaned   End of jd-clean - write the JD cleaned date once the user
            approves moving on; role-research waits for it. Removes a
            rerun's saved copy, which marks a rerun as under way.
  relabel   Phase 4 and corrections - write the confirmed company and title
            in place, keeping the APP-NNN, and rename the folder for the slug
            (from new_APP-NNN_YYYY-MM on a first run). Used by role-intake
            and role-research.

research.md is written by the role-research skill (role_research_assemble.py)
and the pending sections by role-classify (role_classify_assemble.py).

Nothing repo-dependent is hardcoded here. Folder locations, filenames, and naming
patterns come from config.yaml (via _config); the artifact structures come from
the skeletons in the templates folder. ingest and init write whole files; init
--replace is refused once research or a later skill's section exists, so later
work is never dropped.

Author    : Jason Delosh
Created   : 2026-05-14
Project   : career
Usage     : python scripts/role_intake_assemble.py ingest  --folder ... [--jd-text-file ... --title ... --company ...] [--comms FILE SOURCE ...] [--append]
            python scripts/role_intake_assemble.py init     --folder ... --start-date ... [--company ... --role ... --jd-source ... --comms-source ...] [--replace]
            python scripts/role_intake_assemble.py set      --folder ... [--jd-source ...] [--comms-source ...]
            python scripts/role_intake_assemble.py cleaned  --folder ... --date ...
            python scripts/role_intake_assemble.py relabel  --folder ... [--company ... [--slug ...]] [--role ...]
Depends   : pyyaml (via _config)
"""

import argparse
import os
import re
import sys

import _config
import _util
import company_slug

# The marker a field carries until the skill that fills it has run.
PENDING = '_(pending)_'
# The comms fields' value once the user has said there are no messages.
NO_COMMS = 'none'

# ---------------------------------------------------------------------------
# Shared helpers
# Template filling and section replacement live in scripts/_util.py.
# ---------------------------------------------------------------------------

def _existing_folder(folder):
    """Return an application folder's absolute path; raise if it was never created."""
    folder = os.path.abspath(folder)
    if not os.path.isdir(folder):
        raise FileNotFoundError(
            f'application folder not found (run app_folder.py first): {folder}')
    return folder


def _stem_ids(folder, cfg):
    """Return (app_id, ym) read from an application folder's name.

    The name is '<slug>_<APP-NNN>_<YYYY-MM>' (naming.application_stem). The slug
    is everything before the ID, since a slug may itself hold an underscore.
    """
    prefix = re.escape(cfg['naming']['app_id_prefix'])
    m = re.fullmatch(rf'.+?_({prefix}\d+)_(\d{{4}}-\d{{2}})', os.path.basename(folder))
    if not m:
        raise ValueError(f'not an application folder name: {os.path.basename(folder)}')
    return m.group(1), m.group(2)


def _check_sources(app_folder, args):
    """Raise when --jd-source or --comms-source names a file inside the application folder.

    A source records where the text came from (URL, original file path, or
    "pasted"). Its copy in the folder is already named by the 'file' field,
    and a folder path goes stale when relabel renames the folder.
    """
    folder_prefix = app_folder + os.sep
    for flag, value in (('--jd-source', args.jd_source), ('--comms-source', args.comms_source)):
        if value and os.path.isabs(value) and os.path.abspath(value).startswith(folder_prefix):
            raise ValueError(f'{flag} records where the text came from (a URL, the original file path, '
                             f'or "pasted"), not its copy in the application folder: {value}')


def _set_fields(log_path, values):
    """Write each {label: value} into its '- <label>: ' line of the session log; raise when a line is absent."""
    text = _util.read(log_path)
    for label, value in values.items():
        # Lambda replacement: the value is inserted literally.
        text, count = re.subn(rf'(?m)^(- {re.escape(label)}:).*$', lambda m: f'{m.group(1)} {value}', text, count=1)
        if not count:
            raise ValueError(f'the session log has no "{label}" line: {log_path}')
    _util.write(log_path, text)


# ---------------------------------------------------------------------------
# Subcommand: ingest  (role-intake Phase 6)
# Writes the JD (and comms if present) into the application folder, after init
# has written the session log; jd-clean also runs it to rebuild jd.md. The
# folder must already exist: a missing one means app_folder.py was skipped.
# ---------------------------------------------------------------------------

# Regex: a line that is only a web address ('www.uniquity.com'); one inside a
# sentence is part of it and stays.
_ADDRESS_LINE_RE = re.compile(r'(?:https?://|www\.)\S+', re.IGNORECASE)


# Config filenames keys of the scratch files that describe one jd.md: the
# restored lines, the deletion check's done record, the leftover list and what
# was shown of it, the layout report, the form flags and their review state.
_REVIEW_FILES = ('jd_restored_file', 'jd_removed_done_file', 'jd_leftover_file', 'jd_leftover_shown_file',
                 'jd_normalize_report_file', 'jd_flags_file',
                 'jd_review_items_file', 'jd_review_verdicts_file', 'jd_review_answered_file')


def _drop_site_labels(text, cfg):
    """Return text without job-site lines: a label (config job_site_labels) among its first lines of text, or a line that is only a web address.

    A label is dropped only as a whole line within the first
    job_site_label_lines lines of text, so the same words inside the posting stay.
    """
    labels = {label.casefold() for label in cfg['job_site_labels']}
    lines = text.split('\n')
    seen, out = 0, []
    for line in lines:
        if line.strip():
            seen += 1
            if seen <= cfg['job_site_label_lines'] and line.strip().casefold() in labels:
                continue
            if _ADDRESS_LINE_RE.fullmatch(line.strip()):
                continue
        out.append(line)
    return '\n'.join(out)


def cmd_ingest(args, repo_root, cfg):
    app_folder = _existing_folder(args.folder)
    if not args.jd_text_file and not args.comms:
        raise ValueError('give --jd-text-file, --comms, or both')
    if args.jd_text_file and not (args.title and args.company):
        raise ValueError('--jd-text-file needs --title and --company for the jd.md header')
    if args.jd_text_file:
        _save_jd(args, app_folder, cfg)

    # Each message is saved opened by a line naming its source, joined here
    # so the model never re-types message text.
    comms_path = None
    if args.append and not args.comms:
        raise ValueError('--append needs --comms')
    if args.comms:
        comms_path = os.path.join(app_folder, cfg['filenames']['comms_file'])
        text = '\n\n'.join(f'Source: {source}\n\n{_util.read(path).strip()}' for path, source in args.comms)
        # --append keeps the messages already saved: their working files were
        # deleted when they were first saved, so a rewrite would lose them.
        if args.append and os.path.isfile(comms_path):
            text = _util.read(comms_path).rstrip() + '\n\n' + text
        _util.write(comms_path, text + '\n')

    # Each file field is filled only now that its file is written, so a
    # filled field always means the file is there.
    log_path = os.path.join(app_folder, cfg['filenames']['session_log_file'])
    if os.path.isfile(log_path):
        written = {}
        if args.jd_text_file:
            written['JD file'] = cfg['filenames']['jd_file']
        if comms_path is not None:
            written['Comms file'] = cfg['filenames']['comms_file']
        _set_fields(log_path, written)

    # The messages are saved by role-intake as working files in the folder's
    # scratch; once in comms.md they have no further use. Only files inside
    # that scratch folder are removed, so a file passed from anywhere else is
    # never deleted. The JD's input is jd_raw.txt itself, which stays.
    scratch_dir = os.path.join(app_folder, cfg['filenames']['scratch_subdir']) + os.sep
    for used in [args.jd_text_file] + [path for path, _ in args.comms or []]:
        if used and os.path.abspath(used).startswith(scratch_dir):
            os.remove(used)

    # Print the written paths for the record; init's sources are where the text
    # came from, not these copies.
    if args.jd_text_file:
        print(os.path.join(app_folder, cfg['filenames']['jd_file']))
    if comms_path is not None:
        print(comms_path)


def _save_jd(args, app_folder, cfg):
    """Write jd_raw.txt and jd.md from the JD text file, and clear the old review files."""
    jd_path = os.path.join(app_folder, cfg['filenames']['jd_file'])
    # Keep the JD as it arrived (Phase 2's extracted plain text) before any
    # change, so jd.md can be rebuilt from it after the posting is gone. Nothing
    # edits it afterwards; a re-ingest may pass this same file as its input.
    raw_text = _util.read(args.jd_text_file)
    _util.write(os.path.join(app_folder, cfg['filenames']['jd_raw_file']), raw_text)
    # jd.md starts as the posting unchanged: the user deletes non-posting text
    # first, and the lines they removed are listed against jd_raw.txt before
    # any layout fix (design_decisions.md jd-form-at-intake-2026-12). The
    # exceptions, left out here, are a job site's page label near the top and
    # a line that is only a web address.
    jd_text = _drop_site_labels(raw_text, cfg)
    # Always prepend the confirmed title and company as an identity header, so
    # every jd.md names its role the same way at the top. A name found somewhere
    # in the JD text does not identify the role, and relabel rewrites these lines.
    jd_text = f'**Role:** {args.title}\n**Company:** {args.company}\n\n---\n\n' + jd_text
    _util.write(jd_path, jd_text)
    # The review files describe the jd.md just replaced. Left in place, a
    # rebuild would skip every flag answered before and never redo its fix.
    scratch = os.path.join(app_folder, cfg['filenames']['scratch_subdir'])
    for key in _REVIEW_FILES:
        stale = os.path.join(scratch, cfg['filenames'][key])
        if os.path.isfile(stale):
            os.remove(stale)
    # A rebuilt jd.md is not a cleaned one: role-research waits until jd-clean
    # dates it again. On a first run the session log already reads pending.
    log_path = os.path.join(app_folder, cfg['filenames']['session_log_file'])
    if os.path.isfile(log_path):
        _set_cleaned(log_path, PENDING)


# ---------------------------------------------------------------------------
# Subcommand: init  (role-intake Phase 1)
# Writes the session log into the application folder as soon as it exists, so
# each fact is entered the moment it is known and a stopped run resumes from
# what the log shows as pending (role-intake-folder-first-2026-12).
# ---------------------------------------------------------------------------

def cmd_init(args, repo_root, cfg):
    app_folder = _existing_folder(args.folder)
    app_id_value, ym = _stem_ids(app_folder, cfg)
    # The session log is a per-application artifact living in the app folder
    # alongside research.md / jd.md, under the fixed filename from config.
    session_log = os.path.join(app_folder, cfg['filenames']['session_log_file'])

    # Fail loudly rather than overwrite: an existing session log means this is
    # really a resume, which the skill's resume check should have caught.
    # --replace rewrites it to correct role-intake's own fields, but only while
    # nothing later has been added: once research has run, or another skill has
    # appended a section, rewriting would drop that work.
    cleaned_date = PENDING
    if os.path.exists(session_log):
        if not args.replace:
            raise FileExistsError(f'session log already exists (pass --replace to correct it): {session_log}')
        if os.path.exists(os.path.join(app_folder, cfg['filenames']['research_file'])):
            raise ValueError('research has run for this application; correct the session log through '
                             'relabel or by hand, not --replace')
        sections = re.findall(r'(?m)^## (.+?)\s*$', _util.read(session_log))
        extra = [s for s in sections if s not in ('Metadata', 'Axis Classification', 'Axis Gaps')]
        if extra:
            raise ValueError(f'the session log has sections from later skills ({", ".join(extra)}); '
                             f'--replace would drop them')
        # A correction to another field does not undo jd-clean: keep its date.
        m = re.search(r'(?m)^- JD Cleaned Date: *(.*?)\s*$', _util.read(session_log))
        if m and m.group(1):
            cleaned_date = m.group(1)

    _check_sources(app_folder, args)

    # Each value is pending until the step that knows it fills it in; a file
    # field is filled only once its file exists, so a filled field always
    # means its file is saved and role-intake's resume check can read the log
    # alone. 'none' says the user was asked and has no messages.
    jd_file_name = cfg['filenames']['jd_file']
    comms_file_name = cfg['filenames']['comms_file']
    jd_file_value = jd_file_name if os.path.isfile(os.path.join(app_folder, jd_file_name)) else PENDING
    if os.path.isfile(os.path.join(app_folder, comms_file_name)):
        comms_file_value = comms_file_name
    elif args.comms_source == NO_COMMS:
        comms_file_value = NO_COMMS
    else:
        comms_file_value = PENDING

    templates_dir = os.path.join(repo_root, cfg['paths']['templates'])
    skeleton = _util.skeleton(templates_dir, cfg['filenames']['session_log_template'])
    body = _util.fill(skeleton, {
        'company': args.company or PENDING,
        'role': args.role or PENDING,
        'ym': ym,
        'app_id': app_id_value,
        # Level and industry are decided by the role-classify skill, which
        # writes them; init leaves them pending.
        'role_level': PENDING,
        'industry': PENDING,
        'start_date': args.start_date,
        'jd_file': jd_file_value,
        'jd_source': args.jd_source or PENDING,
        'comms_file': comms_file_value,
        'comms_source': args.comms_source or PENDING,
        # Not known yet: cleaned fills the JD cleaned date (jd-clean),
        # role-research the research date, role-classify the axes.
        'jd_cleaned_date': cleaned_date,
        'research_completed_date': PENDING,
        'axis_classification': '## Axis Classification\n\n_(pending)_',
        'axis_gaps': '## Axis Gaps\n\n_(pending)_',
    })
    _util.write(session_log, body)
    print(app_folder)
    print(session_log)


# ---------------------------------------------------------------------------
# Subcommand: set  (role-intake Phases 2 and 5)
# Writes a source into the session log as soon as it is known, after its file
# is saved: the JD's once jd_raw.txt is written, the messages' once each is in
# scratch. 'none' for messages also fills the Comms file field, since there
# is no file to wait for.
# ---------------------------------------------------------------------------

def cmd_set(args, repo_root, cfg):
    app_folder = _existing_folder(args.folder)
    if not (args.jd_source or args.comms_source):
        raise ValueError('give --jd-source, --comms-source, or both')
    _check_sources(app_folder, args)
    log_path = os.path.join(app_folder, cfg['filenames']['session_log_file'])
    if not os.path.isfile(log_path):
        raise FileNotFoundError(f'session log not found (run init first): {log_path}')
    values = {}
    if args.jd_source:
        values['JD source'] = args.jd_source
    if args.comms_source:
        values['Comms source'] = args.comms_source
        if args.comms_source == NO_COMMS:
            if os.path.isfile(os.path.join(app_folder, cfg['filenames']['comms_file'])):
                raise ValueError(f'{cfg["filenames"]["comms_file"]} exists; delete it first (ask the user) '
                                 f'before recording that there are no messages')
            values['Comms file'] = NO_COMMS
    _set_fields(log_path, values)
    print(log_path)


# ---------------------------------------------------------------------------
# Subcommand: cleaned  (end of jd-clean)
# Writes the JD cleaned date once the user approves moving on. role-research
# refuses to start while it is pending: the session log exists from
# role-intake Phase 1, before jd.md is cleaned, so its presence alone does not
# mean jd.md is ready. Rebuilding jd.md (ingest) sets it back to pending.
# ---------------------------------------------------------------------------

def _set_cleaned(log_path, value):
    """Write value as the session log's JD cleaned date.

    A log from before 2026-12-04 has no such line; it is added after the
    Session Start Date line, so a rerun on an older application is gated too.
    """
    line = f'- JD Cleaned Date: {value}'
    text = _util.read(log_path)
    # Lambda replacement: the value is inserted literally.
    new, count = re.subn(r'(?m)^- JD Cleaned Date:.*$', lambda _m: line, text, count=1)
    if not count:
        new, count = re.subn(r'(?m)^(- Session Start Date:.*)$', lambda m: m.group(1) + '\n' + line, text, count=1)
    if not count:
        raise ValueError(f'the session log has no Session Start Date line to place the JD cleaned date after: {log_path}')
    _util.write(log_path, new)


def cmd_cleaned(args, repo_root, cfg):
    folder = _existing_folder(args.folder)
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', args.date):
        raise ValueError(f'--date must be YYYY-MM-DD: {args.date}')
    log_path = os.path.join(folder, cfg['filenames']['session_log_file'])
    if not os.path.isfile(log_path):
        raise FileNotFoundError(f'session log not found: {log_path}')
    _set_cleaned(log_path, args.date)
    # A rerun is under way while its saved copy exists (jd-clean's resume check
    # and its heading question read that); once the date is written it is over.
    # Its state file, kept only to cancel the rerun, goes with it.
    for key in ('jd_before_rerun_file', 'jd_rerun_state_file'):
        done = os.path.join(folder, cfg['filenames']['scratch_subdir'], cfg['filenames'][key])
        if os.path.isfile(done):
            os.remove(done)
    print(log_path)


# ---------------------------------------------------------------------------
# Subcommand: relabel  (correction, role-intake or role-research)
# Corrects the company and/or title after the folder exists, keeping the
# APP-NNN. role-intake Phase 4 uses it to name a new_ folder for the confirmed
# company; going back to Phase 1 would claim a new APP-NNN and make a second
# folder. Rewrites the session
# log's H1 and Company/Role lines, the research H1, and jd.md's identity header,
# then renames the folder when the slug changes. --slug on
# its own changes the company's registry slug, refused while another
# application folder uses the old one. Refuses a folder holding files a later
# skill wrote: those carry the old labels too.
# ---------------------------------------------------------------------------

def _relabel_h1(text, prefix, company, role):
    """Rewrite '# <prefix>: <company> | <role>[ | ...]', keeping any later parts."""
    def fix(m):
        parts = m.group(1).split(' | ')
        if company:
            parts[0] = company
        if role and len(parts) > 1:
            parts[1] = role
        return f'# {prefix}: ' + ' | '.join(parts)
    new, count = re.subn(rf'(?m)^# {re.escape(prefix)}: (.+)$', fix, text, count=1)
    if not count:
        raise ValueError(f'no "# {prefix}:" heading to correct')
    return new


def _relabel_field(text, pattern, value, what):
    """Replace one label line's value; raise when the line is absent."""
    new, count = re.subn(pattern, lambda m: m.group(1) + value, text, count=1)
    if not count:
        raise ValueError(f'no {what} line to correct')
    return new


def cmd_relabel(args, repo_root, cfg):
    if not (args.company or args.role or args.slug):
        raise ValueError('pass --company, --role, --slug, or a combination')
    fn = cfg['filenames']
    folder = os.path.abspath(args.folder)
    if not os.path.isdir(folder):
        raise FileNotFoundError(f'application folder not found: {folder}')

    # Only role-intake's and role-research's files may be present.
    own = {fn['jd_file'], fn['jd_raw_file'], fn['comms_file'], fn['session_log_file'], fn['research_file'],
           fn['scratch_subdir']}
    later = sorted(set(os.listdir(folder)) - own)
    if later:
        raise ValueError(f'the folder holds files role-intake and role-research do not write '
                         f'({", ".join(later)}); relabel corrects only theirs, so ask the user to move '
                         f'these out (a later skill\'s file keeps the old labels)')

    # Session log: H1 plus the Company / Role metadata lines.
    log_path = os.path.join(folder, fn['session_log_file'])
    log = _relabel_h1(_util.read(log_path), 'Session Log', args.company, args.role)
    if args.company:
        log = _relabel_field(log, r'(?m)^(- Company: ).*$', args.company, 'session log Company')
    if args.role:
        log = _relabel_field(log, r'(?m)^(- Role: ).*$', args.role, 'session log Role')
    m = re.search(r'(?m)^- APP-NNN: (\S+)', log)
    if not m:
        raise ValueError('session log has no APP-NNN line')
    app_id = m.group(1)

    # Research file, if research has run.
    research_path = os.path.join(folder, fn['research_file'])
    research = None
    if os.path.isfile(research_path):
        research = _relabel_h1(_util.read(research_path), 'Research', args.company, args.role)

    # jd.md identity header: the Role and Company lines ingest wrote before its
    # '---' rule. A jd.md written before 2026-11-17 may carry one line or none;
    # a line it lacks is not added. The session log is written before jd.md, so
    # a run stopped between the two has no jd.md; ingest later heads it with
    # the corrected labels.
    jd_path = os.path.join(folder, fn['jd_file'])
    jd = _util.read(jd_path) if os.path.isfile(jd_path) else None
    head, sep, body = (jd or '').partition('\n\n---\n\n')
    if sep and re.fullmatch(r'(\*\*(Role|Company):\*\* .+\n?)+', head + '\n'):
        if args.role:
            head = re.sub(r'(?m)^(\*\*Role:\*\* ).*$', lambda m: m.group(1) + args.role, head)
        if args.company:
            head = re.sub(r'(?m)^(\*\*Company:\*\* ).*$', lambda m: m.group(1) + args.company, head)
        jd = head + sep + body

    # Folder name: same APP-NNN and month, the company's slug.
    name = os.path.basename(folder)
    target = folder
    at = name.find('_' + app_id)
    if (args.company or args.slug) and at < 0:
        raise ValueError(f'folder name {name} does not carry {app_id}')
    registry_write = None
    if args.company or args.slug:
        company = args.company or re.search(r'(?m)^- Company: (.+?)\s*$', log).group(1)
        known = company_slug.lookup(repo_root, cfg, company)
        if known and args.slug and args.slug.strip().lower() != known:
            # Changing a recorded company's slug. Refused while any other
            # application folder carries the old slug, since the company would
            # then live under two slugs.
            apps_dir = os.path.dirname(folder)
            prefix = re.escape(cfg['naming']['app_id_prefix'])
            users = sorted(f for f in os.listdir(apps_dir) if f != name
                           and re.match(rf'{re.escape(known)}_{prefix}\d+_', f))
            if users:
                raise ValueError(f'other applications use the slug "{known}" ({", ".join(users)}); '
                                 f'changing it would split "{company}" across two slugs')
            slug = company_slug.checked(args.slug)
            registry_write = lambda: company_slug.replace(repo_root, cfg, company, slug)
        else:
            # The registry decides the slug; a new company with no --slug stops here.
            slug, is_new = company_slug.choose(repo_root, cfg, company, args.slug)
            if is_new:
                registry_write = lambda: company_slug.record(repo_root, cfg, company, slug)
        target = os.path.join(os.path.dirname(folder), slug + name[at:])
        if target != folder and os.path.exists(target):
            raise FileExistsError(f'a folder already exists at {target}')

    # All checks passed: rename first, then update the registry and write. A
    # rename Windows refuses (a file in the folder is open) then changes
    # nothing, so the log still shows Company and Role pending and the step
    # can simply run again.
    if target != folder:
        try:
            os.rename(folder, target)
        except OSError as e:
            raise OSError(f'could not rename the folder to {os.path.basename(target)}; a file in it may be '
                          f'open (close it and run again). Nothing was changed. ({e})') from e
    if registry_write:
        registry_write()
    _util.write(os.path.join(target, fn['session_log_file']), log)
    if research is not None:
        _util.write(os.path.join(target, fn['research_file']), research)
    if jd is not None:
        _util.write(os.path.join(target, fn['jd_file']), jd)
    print(target)


# ---------------------------------------------------------------------------
# Command-line entry point
# Parses the subcommand and its arguments, loads config, runs the subcommand,
# and reports any failure to stderr with a non-zero exit so the calling skill
# halts per global-rules.md.
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description='role-intake artifact assembler')
    sub = parser.add_subparsers(dest='command', required=True)

    p_ingest = sub.add_parser('ingest', help='role-intake Phase 6, jd-clean Phase 1: write JD + comms into the application folder')
    p_ingest.add_argument('--folder', required=True, help='the application folder printed by app_folder.py')
    p_ingest.add_argument('--jd-text-file', default=None,
                          help='path to a file holding the extracted JD text; leave out to save messages only')
    p_ingest.add_argument('--comms', nargs=2, action='append', metavar=('FILE', 'SOURCE'),
                          help='a file holding one extracted message, and where it came from; once per message')
    p_ingest.add_argument('--append', action='store_true',
                          help='add the --comms messages after those already in comms.md instead of replacing them')
    p_ingest.add_argument('--title', default=None,
                          help='confirmed title; written as the jd.md Role header line (with --jd-text-file)')
    p_ingest.add_argument('--company', default=None,
                          help='confirmed company; written as the jd.md Company header line (with --jd-text-file)')
    p_ingest.set_defaults(func=cmd_ingest)

    p_init = sub.add_parser('init', help='Phase 1: write the session log as soon as the folder exists; '
                                         'the APP-NNN and month come from the folder name')
    p_init.add_argument('--folder', required=True, help='the application folder')
    # Every value below is written as pending when left out, and filled later
    # by set, relabel or ingest. Level and industry are role-classify's.
    p_init.add_argument('--company', default=None)
    p_init.add_argument('--role', default=None)
    p_init.add_argument('--start-date', required=True, help='YYYY-MM-DD')
    p_init.add_argument('--jd-source', default=None,
                        help='where the JD came from: URL, original file path, or "pasted"')
    p_init.add_argument('--comms-source', default=None,
                        help='where the messages came from: URL, original file path, or "pasted", '
                             'joined by "; "; "none" when there are none')
    p_init.add_argument('--replace', action='store_true',
                        help='rewrite an existing session log, keeping its JD cleaned date; refused once research or a later section exists')
    p_init.set_defaults(func=cmd_init)

    p_set = sub.add_parser('set', help='Phases 2 and 5: write the JD source or the messages\' sources once known')
    p_set.add_argument('--folder', required=True, help='the application folder')
    p_set.add_argument('--jd-source', default=None,
                       help='where the JD came from: URL, original file path, or "pasted"')
    p_set.add_argument('--comms-source', default=None,
                       help='where the messages came from, joined by "; "; "none" when there are none')
    p_set.set_defaults(func=cmd_set)

    p_done = sub.add_parser('cleaned', help='end of jd-clean: write the JD cleaned date once the user approves moving on')
    p_done.add_argument('--folder', required=True, help='the application folder')
    p_done.add_argument('--date', required=True, help='YYYY-MM-DD')
    p_done.set_defaults(func=cmd_cleaned)

    p_rel = sub.add_parser('relabel', help='write or correct company and/or title, keeping the APP-NNN; '
                                           'renames the folder for the slug')
    p_rel.add_argument('--folder', required=True, help='the application folder')
    p_rel.add_argument('--company', default=None)
    p_rel.add_argument('--role', default=None)
    p_rel.add_argument('--slug', default=None,
                       help='a new company\'s slug, or a changed slug for this company; refused while '
                            'another application uses the old one')
    p_rel.set_defaults(func=cmd_relabel)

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
