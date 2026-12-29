#!/usr/bin/env python3
"""
dispatch_prompt.py - print a subagent's complete dispatch prompt

The skill sends the printed prompt exactly as printed, so no subagent input is
pasted, summarized, or selected by hand (GitHub #71). Hand-composed prompts drifted
silently: file paths instead of content, a summarized JD, a retyped JD. Agents get
source documents by file path, which cannot drift; each prompt names only files
that exist, and a required file that is missing stops the run. The retrieval
scorers, gap-detector, and qc-profile-update have their own scripts for the same
pattern.

An agent whose output a script consumes is given an 'Output file:' to write
it to, so the orchestrator never copies it.

The three research agents (company-research, industry-research,
position-research) run for whichever skill needs them (GitHub #105, 2026-12-10):
--skill names it, and --topic and --label the topic and its repeat where the
rules section has them. Each gets the rules for that run, written to a scratch
file by research_rules.py, a 'Draft file:', an 'Evidence file:' for the page
quotes research_evidence.py confirms, and, where its research feeds
classification, the entries of the axis registries, printed from the registry
so no model retypes them. qc-research takes --subject with the same flags to
find the draft it checks.

Content the orchestrator itself produces during a run (stakeholder contributions,
QC findings, dispositions) goes in a file passed with --input-file. CV Notes are
copied byte for byte into the scratch folder.

Author    : Jason Delosh
Created   : 2026-11-05
Project   : career
Usage     : python scripts/dispatch_prompt.py <agent> --folder <app_folder>
                [--tier <tier>] [--mode draft|revise] [--input-file <path>] [--continued]
                [--subject <subject>] [--skill <skill>] [--topic <topic>] [--label <label>]
Depends   : pyyaml (via _config)
"""

import argparse
import datetime
import os
import re
import sys

import _config
import _util
import axis_registry
import research_file
import research_rules
import retrieval_payload
import role_classify_qc
from _artifact_parse import _metadata_fields


# ---------------------------------------------------------------------------
# Who gets what
# Each file key resolves in _Sources.path. A key ending in '?' is optional and is
# left out when the file does not exist.
# ---------------------------------------------------------------------------

_AXIS_FOLDERS = {'Orientation': 'orientations', 'Industry': 'industries', 'Specialty': 'specialties',
                 'Level': 'levels', 'Work-state': 'work-states'}

AGENTS = {
    # The research agents (GitHub #105, 2026-12-10). 'research': the subject.
    # 'classes': per skill, the axis registries whose values the research
    # feeds; their entries are printed into the prompt so no model retypes
    # them (GitHub #103). 'today' dates each evidence row (pages and postings
    # change). The old draft and evidence are deleted when the prompt is
    # printed, so an agent that stops without writing leaves nothing stale.
    'company-research': {'research': 'Company', 'facts': ['company', 'role', 'today'], 'files': ['jd', 'research?'],
                         'classes': {'role-classify': ['industries', 'work-states', 'levels']}},
    'industry-research': {'research': 'Industry', 'facts': ['company', 'role', 'today'], 'files': ['jd', 'research?'],
                          'classes': {'role-classify': ['industries']}},
    'position-research': {'research': 'Position', 'facts': ['company', 'role', 'today'], 'files': ['jd', 'research?'],
                      'classes': {'role-classify': ['work-states', 'levels']}},
    # Checks one draft before it joins research.md; --subject finds it.
    'qc-research': {'research_qc': True, 'files': ['jd', 'research?']},
    # The marker fills the answer file jd_marks.py prefill wrote, so it is a
    # required input, not an Output file: the prompt fails when prefill never ran.
    'jd-marker': {'files': ['jd_sentences', 'jd_marks']},
    # The splitter's output name is a config filenames key, shared with sentence_pieces_validate.py.
    'sentence-pieces': {'files': ['jd_sentences'], 'output': 'sentence_pieces_file'},
    # The labeler reads the units piece_labels.py units wrote, so the prompt fails when that never ran.
    'piece-labels': {'files': ['piece_units'], 'output': 'piece_labels_file'},
    # jd-clean's two agents (Phases 4 and 5) take no facts from the session log.
    'jd-leftover-reviewer': {'files': ['jd'], 'output': 'jd_leftover_file'},
    'jd-form-reviewer': {'files': ['jd_review_items'], 'output': 'jd_review_verdicts_file'},
    'axis-classifier': {'files': ['jd', 'comms?', 'research', 'jd_needs']},
    'qc-role-classify': {'files': ['session_log', 'research', 'jd_needs', 'jd']},
    'qc-gap-analysis': {'files': ['gap_analysis']},
    'qc-preparation-screen': {'folders': True},
    'qc-preparation-interview': {'folders': True},
    'cv-architect': {'facts': ['level', 'tier'], 'folders': True, 'axes': 'all',
                     'files': ['cv_structure', 'cv_sections', 'cv_section_content', 'cv_writing', 'jd_needs', 'research', 'retrieval', 'gap_analysis', 'inventory',
                               'narratives', 'user_info', 'cv_notes']},
    'career-strategist': {'facts': ['level', 'tier'], 'axes': ['Level', 'Orientation'],
                          'files': ['cv_content', 'cv_structure', 'cv_section_content', 'cv_writing', 'cv_best_practices', 'jd_needs', 'research']},
    'hiring-manager': {'facts': ['level'],
                       'files': ['cv_content', 'jd_needs', 'research', 'gap_analysis', 'retrieval', 'jd', 'comms?']},
    'candidate-advocate': {'facts': ['level'],
                           'files': ['cv_content', 'retrieval', 'gap_analysis', 'inventory', 'narratives', 'research']},
    'qc-cv-targeted': {'facts': ['level'],
                       'files': ['cv_content', 'inventory', 'narratives', 'gap_analysis', 'research']},
}

# Agents continued across rounds, which already hold their sources.
_CONTINUABLE = {'cv-architect', 'career-strategist', 'hiring-manager', 'candidate-advocate'}


# ---------------------------------------------------------------------------
# Resolving facts and files for one application
# ---------------------------------------------------------------------------

class _Sources:
    """Resolve the paths and facts of one application folder."""

    def __init__(self, folder, repo_root, cfg, tier):
        self.folder, self.root, self.cfg, self.tier = folder, repo_root, cfg, tier
        if not os.path.isdir(folder):
            raise FileNotFoundError(f'application folder missing: {folder}')
        self._log = None

    @property
    def log(self):
        """The session log, read when first needed: jd-clean's agents do not need it."""
        if self._log is None:
            log_path = self.path('session_log')
            if not os.path.isfile(log_path):
                raise FileNotFoundError(f'session log missing: {log_path}')
            self._log = _util.read(log_path)
        return self._log

    @property
    def meta(self):
        return _metadata_fields(self.log) or {}

    def path(self, key):
        """Return the absolute path for a file key."""
        fn, paths = self.cfg['filenames'], self.cfg['paths']
        profile = os.path.join(self.root, paths['profile'])
        cv_rules = os.path.join(self.root, paths['cv_rules'])
        table = {
            'jd': os.path.join(self.folder, fn['jd_file']),
            'comms': os.path.join(self.folder, fn['comms_file']),
            'research': os.path.join(self.folder, fn['research_file']),
            'jd_needs': os.path.join(self.folder, fn['jd_needs_file']),
            'jd_sentences': os.path.join(self.folder, fn['scratch_subdir'], fn['jd_sentences_file']),
            'jd_marks': os.path.join(self.folder, fn['scratch_subdir'], fn['jd_marks_file']),
            'piece_units': os.path.join(self.folder, fn['scratch_subdir'], fn['piece_units_file']),
            'jd_review_items': os.path.join(self.folder, fn['scratch_subdir'], fn['jd_review_items_file']),
            'session_log': os.path.join(self.folder, fn['session_log_file']),
            'retrieval': os.path.join(self.folder, fn['retrieval_manifest']),
            'gap_analysis': os.path.join(self.folder, fn['gap_analysis_file']),
            'cv_content': os.path.join(self.folder, fn['cv_content_file']),
            'drafting_plan': os.path.join(self.folder, fn['drafting_plan_file']),
            'cv_notes': os.path.join(self.folder, fn['scratch_subdir'], 'cv_notes.md'),
            'inventory': os.path.join(profile, fn['inventory_file']),
            'narratives': os.path.join(profile, fn['narratives_file']),
            'user_info': os.path.join(profile, fn['user_info_file']),
            'cv_structure': os.path.join(cv_rules, fn['cv_structure_file']),
            'cv_writing': os.path.join(cv_rules, fn['cv_writing_file']),
            'cv_sections': os.path.join(cv_rules, fn['cv_sections_file']),
            'cv_section_content': os.path.join(cv_rules, fn['cv_section_content_file']),
            'cv_best_practices': os.path.join(cv_rules, 'cv-best-practices.md'),
        }
        return table[key]

    def fact(self, key):
        """Return a fact's value, or None when it does not apply to this role."""
        if key == 'today':
            return datetime.date.today().isoformat()
        if key in ('company', 'role'):
            value = self.meta.get(key.capitalize())
            if not value:
                raise ValueError(f'session log metadata has no {key.capitalize()}')
            return value
        level = self.axis_values('Level')[0]
        if key == 'level':
            return level
        if level != 'leadership':
            return None
        m = re.search(r'(?m)^- Tier:[ \t]*(\S+)', self.log)
        tier = self.tier or (m.group(1) if m else None)
        if not tier:
            raise ValueError('this leadership role has no Tier line; ask the user which tier fits, '
                             'then pass --tier')
        return tier

    def axis_values(self, axis):
        """Return an axis's classified values from the session log, primary first."""
        raw = (role_classify_qc._axis_values(self.log) or {}).get(axis)
        if not raw:
            raise ValueError(f'session log has no {axis} classification')
        return [re.sub(r'\s*\([^)]*\)', '', v).strip() for v in raw.split(',') if v.strip()]

    def axis_files(self, axes):
        """Return (existing rule files, values with no file) for the named axes."""
        found, missing = [], []
        for axis in (_AXIS_FOLDERS if axes == 'all' else axes):
            for value in self.axis_values(axis):
                path = os.path.join(self.root, self.cfg['paths']['rules'], _AXIS_FOLDERS[axis], f'{value}.md')
                if os.path.isfile(path):
                    found.append(path)
                else:
                    missing.append(f'{axis}: {value}')
        return found, missing

    def write_cv_notes(self):
        """Copy the gap analysis's CV Notes section, byte for byte, to scratch."""
        gap_path = self.path('gap_analysis')
        if not os.path.isfile(gap_path):
            raise FileNotFoundError(f'required file missing: {gap_path}')
        notes = retrieval_payload.extract_section(_util.read(gap_path), '## CV Notes')
        if notes is None:
            raise ValueError(f'{gap_path} has no "## CV Notes" section')
        path = self.path('cv_notes')
        os.makedirs(os.path.dirname(path), exist_ok=True)
        _util.write(path, notes)


# ---------------------------------------------------------------------------
# Prompt
# ---------------------------------------------------------------------------

def class_entries(root, cfg, axis_folder):
    """Return an axis registry's value entries as prompt lines, without their file pointers."""
    path = os.path.join(root, cfg['paths']['rules'], axis_folder, cfg['filenames']['axis_registry'])
    if not os.path.isfile(path):
        raise FileNotFoundError(f'required file missing: {path}')
    lines = []
    for m in axis_registry.BULLET_RE.finditer(_util.read(path)):
        rest = re.split(r'\s+(?:File:|Registry-only)', m.group('rest'), maxsplit=1)[0].strip()
        lines.append(f"- {m.group('value').strip()}{' ' + rest if rest else ''}")
    if not lines:
        raise ValueError(f'no value entries in {path}')
    return lines


def _label(key):
    """Return a file key as a readable prompt label."""
    words = key.rstrip('?').replace('_', ' ').capitalize()
    return words.replace('Jd', 'JD').replace('Cv ', 'CV ')


def _research_without_own_entry(spec, src, run):
    """Return the path of a research.md copy without the run's own entry, or None.

    A rerun replaces its entry; its agent and QC read the file without it, so
    the new draft covers the section in full and is not checked against the
    text it replaces. Other entries stay, so facts from other skills are not
    repeated. Returns None (and removes a stale copy) when there is no entry.
    """
    subject = spec.get('research') or run.get('subject')
    if not (spec.get('research') or spec.get('research_qc')) or not subject or not run.get('skill'):
        return None
    paths = research_file.draft_paths(src.folder, src.cfg, subject, run['skill'], run.get('topic'), run.get('label'))
    research = src.path('research')
    text = _util.read(research) if os.path.isfile(research) else ''
    heading = research_file.entry_heading(run['skill'], run.get('topic'), run.get('label'))
    copy = research_file.without_entry(text, subject, heading) if text else None
    if copy is None:
        if os.path.isfile(paths['context']):
            os.remove(paths['context'])
        return None
    os.makedirs(os.path.dirname(paths['context']), exist_ok=True)
    _util.write(paths['context'], copy)
    return paths['context']


def _research_lines(agent, spec, src, run):
    """Return the research-specific prompt lines: rules, values, citation letter, draft and evidence.

    `run` holds the subject (qc-research only), skill, topic and label. A
    research agent's rules are written to scratch for it to read; its old draft
    and evidence are deleted. qc-research gets the draft, its rules and the
    evidence report, all of which must exist.
    """
    if not run.get('skill'):
        raise ValueError(f'{agent} needs --skill')
    subject = spec.get('research') or run.get('subject')
    if not subject:
        raise ValueError(f'{agent} needs --subject')
    subject = research_file.subject_of(subject)
    paths = research_file.draft_paths(src.folder, src.cfg, subject, run['skill'], run.get('topic'), run.get('label'))
    if spec.get('research_qc'):
        missing = [paths[k] for k in ('draft', 'rules', 'report') if not os.path.isfile(paths[k])]
        if missing:
            raise FileNotFoundError(f'required file missing: {missing[0]}')
        return [f'Draft file: {paths["draft"]}', f'Rules file: {paths["rules"]}',
                f'Evidence report: {paths["report"]}']
    os.makedirs(os.path.dirname(paths['rules']), exist_ok=True)
    _util.write(paths['rules'], research_rules.slice_rules(src.root, src.cfg, subject.lower(), run['skill'],
                                                           run.get('topic')))
    for key in ('draft', 'evidence', 'report'):
        if os.path.isfile(paths[key]):
            os.remove(paths[key])
    lines = [f'Rules file: {paths["rules"]}']
    for axis_folder in spec.get('classes', {}).get(run['skill'], []):
        axis = next(name for name, folder in _AXIS_FOLDERS.items() if folder == axis_folder)
        lines.append(f'{axis} values:')
        lines += class_entries(src.root, src.cfg, axis_folder)
    lines += [f'Citation letter: {research_file.SUBJECTS[subject]}',
              f'Draft file: {paths["draft"]}', f'Evidence file: {paths["evidence"]}']
    return lines


def build_prompt(agent, src, mode=None, input_file=None, continued=False, run=None):
    """Return the complete prompt for one dispatch; raise on any missing input."""
    spec = AGENTS[agent]
    if input_file and not os.path.isfile(input_file):
        raise FileNotFoundError(f'input file missing: {input_file}')
    if continued:
        if agent not in _CONTINUABLE:
            raise ValueError(f'{agent} is not continued across rounds')
        if not input_file:
            raise ValueError('--continued needs --input-file')
        action = ('Apply this input to the existing cv_content.md and drafting_plan.md.' if agent == 'cv-architect'
                  else 'Read these dispositions, re-read the revised cv_content.md, and re-assess. '
                       'Do not re-read your other sources.')
        return f'Input file: {input_file}\nCV content: {src.path("cv_content")}\n{action}'
    if agent == 'cv-architect':
        mode = mode or 'draft'
        if mode == 'revise' and not input_file:
            raise ValueError('cv-architect in revise mode needs --input-file')
        src.write_cv_notes()

    lines = []
    if agent == 'cv-architect':
        lines.append(f'Mode: {mode}')
    for key in spec.get('facts', []):
        value = src.fact(key)
        if value:
            lines.append(f'{key.capitalize()}: {value}')
    if spec.get('folders'):
        lines.append(f'Application folder: {src.folder}')
        if agent != 'cv-architect':
            lines.append(f'Profile folder: {os.path.join(src.root, src.cfg["paths"]["profile"])}')
    if spec.get('axes'):
        found, missing = src.axis_files(spec['axes'])
        lines += [f'Axis file: {path}' for path in found]
        lines += [f'No rule file for: {value}' for value in missing]
    research_copy = _research_without_own_entry(spec, src, run or {})
    for key in spec.get('files', []):
        optional = key.endswith('?')
        path = src.path(key.rstrip('?'))
        if key.rstrip('?') == 'research' and research_copy:
            path = research_copy
        if os.path.isfile(path):
            lines.append(f'{_label(key)}: {path}')
        elif not optional:
            raise FileNotFoundError(f'required file missing: {path}')
    if input_file:
        lines.append(f'Input file: {input_file}')
    if spec.get('research') or spec.get('research_qc'):
        lines += _research_lines(agent, spec, src, run or {})
    elif run and any(run.values()):
        raise ValueError(f'{agent} takes no --subject, --skill, --topic or --label')
    # The agent writes its own output, so its text reaches the next script
    # without the orchestrator copying it. An output named by a config
    # filenames key resolves through config.
    if spec.get('output'):
        out = os.path.join(src.folder, src.cfg['filenames']['scratch_subdir'],
                           src.cfg['filenames'].get(spec['output'], spec['output']))
        os.makedirs(os.path.dirname(out), exist_ok=True)
        lines.append(f'Output file: {out}')
    return '\n'.join(lines)


# ---------------------------------------------------------------------------
# Command-line entry point
# Reports failure to stderr with exit 1 so the calling skill halts per
# global-rules.md.
# ---------------------------------------------------------------------------

def main():
    """Parse argv and print the prompt between markers."""
    parser = argparse.ArgumentParser(description="print a subagent's complete dispatch prompt")
    parser.add_argument('agent', choices=sorted(AGENTS))
    parser.add_argument('--folder', required=True, help='absolute path to the application folder')
    parser.add_argument('--tier', default=None, help='leadership tier, when the session log has none')
    parser.add_argument('--mode', choices=['draft', 'revise'], default=None, help='cv-architect only')
    parser.add_argument('--input-file', default=None,
                        help='file holding contributions, findings, or dispositions from this run')
    parser.add_argument('--continued', action='store_true',
                        help='for an agent continued across rounds: send only the new input')
    parser.add_argument('--subject', default=None, help='qc-research only: company, industry or position')
    parser.add_argument('--skill', default=None, help='research agents and qc-research: the skill the research is for')
    parser.add_argument('--topic', default=None, help="research agents and qc-research: the rules section's topic")
    parser.add_argument('--label', default=None, help='research agents and qc-research: tells repeated runs of a topic apart')
    args = parser.parse_args()
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        repo_root, cfg = _config.load()
        src = _Sources(os.path.abspath(args.folder), repo_root, cfg, args.tier)
        run = {'subject': args.subject, 'skill': args.skill, 'topic': args.topic, 'label': args.label}
        prompt = build_prompt(args.agent, src, args.mode, args.input_file, args.continued, run)
        print('=== PROMPT ===')
        print(prompt)
        print('=== END ===')
    except Exception as e:
        print(f'Error: {e}', file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
