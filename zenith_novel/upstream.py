"""Pinned six upstream skill references; no third-party code is executed."""
import hashlib,json,re
from pathlib import Path
RECIPES = {'creative-project': 'Inspect existing project assets, identity and audience. '
                     'Establish one original creative direction, generate '
                     'named distinct candidates and compare composition, '
                     'typography, palette and subject relevance. Perform only '
                     'authorized generation or file edits; use rights-cleared '
                     'visuals, preserve originals and inspect delivered '
                     'result. For Japanese and English creative work use '
                     'appropriate language rhythm and culturally natural '
                     'details.',
 'deep-research': 'Scope timeframe, deliverable, evidence requirements and '
                  'uncertainty. Partition broad work into disjoint source '
                  'tracks; parallelize only when approved by the host/user and '
                  'supported, otherwise execute bounded sequential tracks. '
                  'Prefer primary sources; validate dates, units, definitions '
                  'and counterevidence. Assign stable source IDs, distinguish '
                  'retrieved excerpts from full-page verification; never '
                  'invent citations or quotes. Stop at diminishing returns or '
                  'configured budget, target consequential gaps once, and '
                  'record unresolved contradictions. Synthesize in requested '
                  'language with claim-linked citations and calibrated '
                  'confidence; no fake subagents or verification. Read '
                  'original workflow for expanded source-track orchestration.',
 'define-goal': "Turn the user's intent into one measurable outcome with "
                'baseline, target, verification method, constraints and stop '
                'condition. Ask the smallest number of consequential '
                'questions; separate success criteria from implementation '
                'strategy and do not invent missing metrics. Use durable '
                'tracking only if a separate goal manager is available. Mark '
                'unresolved prerequisites rather than claiming a goal can be '
                'guaranteed.',
 'doc-coauthoring': 'Keep the upstream three-stage coauthoring process: '
                    'establish audience, purpose, constraints, evidence and '
                    'decision; agree a structure and refine sections; then '
                    'test with a reader unfamiliar with the context. Ask only '
                    'for missing decisions that change the draft. Preserve '
                    'source facts, mark unresolved claims and revise concrete '
                    'sections rather than reprinting the whole document each '
                    'turn. In Japanese use natural register, precise particles '
                    'and consistent terminology; in English prefer idiomatic '
                    'concrete prose. For major proposals use the full '
                    'reader-testing and refinement stages in the original. Do '
                    'not imply independent reader testing if only self-review '
                    'occurred.',
 'gemini-api-dev': 'Start with current official API surface and model '
                   'availability; distinguish stateful interactions, '
                   'streaming, managed agents, decisions and deep research. '
                   'Use original SDK syntax/examples for the chosen transport, '
                   'preserve server identifiers and response parsing, test a '
                   'minimal request and handle errors. Require separate '
                   'approval before uploads, persistent agents or paid calls.',
 'humanizer': 'Preserve source meaning, viewpoint, voice, facts, named '
              'entities and intentional rhetorical patterns. Detect language '
              'and genre first. Japanese fiction: vary sentence endings and '
              'paragraph lengths organically; eliminate rote contrasts, '
              'repeated reactions and short-sentence/line-break inflation; '
              'maintain viewpoint knowledge, character-specific dialogue, '
              'sensory cause and effect, subtext, and scene progression. '
              'English fiction: favor idiomatic diction, concrete verbs, '
              'natural dialogue, viewpoint, sentence rhythm and selective '
              'detail; avoid generic intensifiers and translated-sounding '
              'syntax. For both, retain deliberate stylistic effects, do not '
              'invent opinions, experiences or facts in factual writing, and '
              'do not claim AI-authorship detection. For novel edits preserve '
              'canon, chapter boundary, character agency and requested '
              'density. Use a real user-owned sample when available. Edit only '
              'problematic passages, compare factual/continuity deltas, then '
              're-read once. Read the original 34-pattern catalog when a full '
              'audit or detailed pattern diagnosis is requested.'}
CATALOG = [{'path': 'skills/doc-coauthoring/SKILL.md',
  'ref': 'c82f95bc9d46711013adb11f692bcd915f559ce0',
  'repo': 'anthropics/skills',
  'sha': 'a5a69839ef4a161131d80b6daef10037a9686f4a'},
 {'path': 'skills/deep-research/SKILL.md',
  'ref': '482f4ef68d6faf4daca4443aca7a63d073f8f21d',
  'repo': 'google-gemini/demolab',
  'sha': '840a26b78cb9c270529560fe009b686b91e48b4c'},
 {'path': 'skills/creative/humanizer/SKILL.md',
  'ref': '050b618bfbc732d0c5c8ad3994a3bd121758d752',
  'repo': 'NousResearch/hermes-agent',
  'sha': '74510278b1606a7b59214f42c358f0c5822b286b'},
 {'path': 'skills/.curated/define-goal/SKILL.md',
  'ref': '49f948faa9258a0c61caceaf225e179651397431',
  'repo': 'openai/skills',
  'sha': '87f111bd700e0d993465f7ac741847b5daee57d6'},
 {'path': 'skills/creative-project/SKILL.md',
  'ref': '780a73a176d218c1420311693e9e8f4def8c571a',
  'repo': 'openclaw/openclaw',
  'sha': '6e1f05da340b8609663ab19afe9a35fa3e68a927'},
 {'path': 'skills/gemini-api-dev/SKILL.md',
  'ref': 'f4f25e3c8b55af599231b0a00f97dfd56d031cb2',
  'repo': 'google-gemini/gemini-skills',
  'sha': '168054d51637c2463a7ef558bff27cf76a9b77b8'}]
SOURCE_RECIPES = {'google-gemini/gemini-skills/gemini-api-dev': 'Start with current official '
                                               'API surface and model '
                                               'availability; distinguish '
                                               'stateful interactions, '
                                               'streaming, managed agents, '
                                               'decisions and deep research. '
                                               'Use original SDK '
                                               'syntax/examples for the chosen '
                                               'transport, preserve server '
                                               'identifiers and response '
                                               'parsing, test a minimal '
                                               'request and handle errors. '
                                               'Require separate approval '
                                               'before uploads, persistent '
                                               'agents or paid calls.'}

def blob_sha(data):
    return hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()

def catalog():
    return [{**entry,"name":Path(entry["path"]).parent.name,
             "distribution":"reviewed local adaptation; preserve upstream licenses and attribution"}
            for entry in CATALOG]

def transform(entry, original):
    if blob_sha(original)!=entry["sha"]:
        raise ValueError("Upstream changed; review and pin the new source before applying")
    source=original.decode("utf-8")
    match=re.match(r"\A(---\r?\n.*?\r?\n---\r?\n)",source,re.S)
    if not match:raise ValueError("Unsupported upstream frontmatter")
    name=Path(entry["path"]).parent.name
    header=match.group(1)
    body=f"""
# {name} — ZENITH Novel reviewed upstream adaptation

Modified from {entry['repo']} at {entry['ref']}, path `{entry['path']}`.
Original author, metadata and license are retained; this is not a vendor release.

## Task route (load first)

{SOURCE_RECIPES.get(entry["repo"]+"/"+name,RECIPES[name])}

## Progressive disclosure

The complete original is preserved in `UPSTREAM-SKILL.md` (Git blob `{entry['sha']}`).
Read the relevant original sections and existing references/scripts before running its
specialized workflows. The compact route does not replace tool-specific instructions,
precedence rules, license conditions, or required checks. If the task is complex or
the abbreviated route is insufficient, load the corresponding original sections.
Never invent unavailable tools or run unreviewed scripts. Report unavailable checks.
"""
    return (header+body).encode("utf-8")

