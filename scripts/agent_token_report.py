#!/usr/bin/env python3
"""
agent_token_report.py - where a subagent's tokens went, from its run transcript

Reads one or more Claude Code subagent transcripts (`agent-<id>.jsonl`, with the
`agent-<id>.meta.json` beside it naming the agent type) and reports, per agent:

  - Billed input: the sum over every model call of fresh input, cache writes
    and cache reads. The whole context is re-sent on each call, so this is the
    cost driver, not the final context size.
  - Final context: the input size of the last call (what the agent was holding
    at the end).
  - Output: the sum of output tokens (the agent's text, thinking and tool calls).
  - Context added, by source: the start (instructions and prompt, the first
    call's input), and each tool's results (WebSearch, WebFetch, Read, ...),
    estimated from their character counts at 4 characters a token and scaled
    so the parts add up to the final context. Estimates, not counts.

Built for GitHub #103 (measure where role-research's tokens go before cutting).
Transcripts live in ~/.claude/projects/<project>/<session>/subagents/.

Author    : Jason Delosh
Created   : 2026-12-09
Project   : career
Usage     : python scripts/agent_token_report.py <transcript.jsonl> [<transcript.jsonl> ...]
Depends   : standard library only
"""

import argparse
import json
import os
import sys
from collections import OrderedDict


# ---------------------------------------------------------------------------
# Reading one transcript
# ---------------------------------------------------------------------------

def _text_length(content):
    """Return the character count of a tool result's content (string or blocks)."""
    if isinstance(content, str):
        return len(content)
    if isinstance(content, list):
        return sum(len(b.get('text', '')) if isinstance(b, dict) else len(str(b)) for b in content)
    return 0


def _agent_type(path):
    """Return the agent type from the meta file beside a transcript, or its file name."""
    meta = path[:-len('.jsonl')] + '.meta.json' if path.endswith('.jsonl') else None
    if meta and os.path.isfile(meta):
        with open(meta, encoding='utf-8') as f:
            return json.load(f).get('agentType') or os.path.basename(path)
    return os.path.basename(path)


def measure(path):
    """Return a dict of token figures for one transcript."""
    calls = OrderedDict()      # message id -> usage; a message spans several records
    tool_names = {}            # tool_use id -> tool name
    result_chars = {}          # tool name -> characters returned
    result_count = {}          # tool name -> number of calls
    with open(path, encoding='utf-8') as f:
        for line in f:
            rec = json.loads(line)
            msg = rec.get('message') or {}
            if rec.get('type') == 'assistant' and msg.get('usage'):
                calls[msg.get('id') or len(calls)] = msg['usage']
                for block in msg.get('content') or []:
                    if isinstance(block, dict) and block.get('type') == 'tool_use':
                        tool_names[block.get('id')] = block.get('name')
            elif rec.get('type') == 'user' and isinstance(msg.get('content'), list):
                for block in msg['content']:
                    if isinstance(block, dict) and block.get('type') == 'tool_result':
                        name = tool_names.get(block.get('tool_use_id'), 'unknown')
                        result_chars[name] = result_chars.get(name, 0) + _text_length(block.get('content'))
                        result_count[name] = result_count.get(name, 0) + 1
    if not calls:
        raise ValueError(f'no model calls with usage in {path}')

    def call_input(u):
        return u.get('input_tokens', 0) + u.get('cache_creation_input_tokens', 0) + u.get('cache_read_input_tokens', 0)

    usages = list(calls.values())
    billed = sum(call_input(u) for u in usages)
    cache_read = sum(u.get('cache_read_input_tokens', 0) for u in usages)
    output = sum(u.get('output_tokens', 0) for u in usages)
    start = call_input(usages[0])
    final = call_input(usages[-1])

    # Split what was added after the start by source, scaled to the measured growth.
    estimates = {name: chars / 4 for name, chars in result_chars.items()}
    estimates['agent output'] = output
    growth = max(final - start, 0)
    scale = growth / sum(estimates.values()) if sum(estimates.values()) else 0
    added = {name: round(est * scale) for name, est in estimates.items()}
    return {'agent': _agent_type(path), 'calls': len(usages), 'billed': billed, 'cache_read': cache_read,
            'output': output, 'start': start, 'final': final, 'added': added, 'tool_calls': result_count}


# ---------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------

def _k(n):
    return f'{n / 1000:.1f}k'


def report(results):
    """Return the Markdown report for a list of measure() results."""
    lines = ['| Agent | Model calls | Billed input | of which cache reads | Output | Final context |',
             '|---|---|---|---|---|---|']
    for r in results:
        lines.append(f"| {r['agent']} | {r['calls']} | {_k(r['billed'])} | {_k(r['cache_read'])} "
                     f"| {_k(r['output'])} | {_k(r['final'])} |")
    lines += ['', 'Final context by source (tool results estimated from characters, scaled to the measured growth):', '']
    sources = sorted({name for r in results for name in r['added']})
    lines.append('| Agent | start | ' + ' | '.join(sources) + ' |')
    lines.append('|---|---|' + '---|' * len(sources))
    for r in results:
        cells = []
        for name in sources:
            calls = r['tool_calls'].get(name)
            cells.append(_k(r['added'].get(name, 0)) + (f' ({calls})' if calls else ''))
        lines.append(f"| {r['agent']} | {_k(r['start'])} | " + ' | '.join(cells) + ' |')
    lines += ['', '(n) = number of tool calls.']
    return '\n'.join(lines)


# ---------------------------------------------------------------------------
# Command-line entry point
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="report where a subagent's tokens went")
    parser.add_argument('transcripts', nargs='+', help='agent-<id>.jsonl transcript files')
    args = parser.parse_args()
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        print(report([measure(p) for p in args.transcripts]))
    except Exception as e:
        print(f'Error: {e}', file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
