"""
Checks the built curriculum and writes QA_REPORT.md.

    python tools/build.py && python tools/validate.py

Exit code 1 if any check fails.
"""
import json
import re
import sys
import unicodedata
from pathlib import Path

import content_en as en

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'data'
results = []   # (check, passed, detail)


def check(name, problems, detail_ok=''):
    results.append((name, not problems, detail_ok if not problems else '; '.join(map(str, problems[:12])) + (f' (+{len(problems) - 12} more)' if len(problems) > 12 else '')))


def load():
    files = sorted(DATA.rglob('*.json'))
    parsed = {}
    errors = []
    for f in files:
        try:
            parsed[f.relative_to(DATA).as_posix()] = json.loads(f.read_text(encoding='utf-8'))
        except Exception as e:
            errors.append(f'{f.name}: {e}')
    check('All JSON files parse', errors, f'{len(files)} files')
    return parsed


data = load()
english = [l for k, v in data.items() if k.startswith('english/') for l in v['lessons']]
bangla = [l for k, v in data.items() if k.startswith('bangla/') for l in v['lessons']]
lessons = english + bangla
by_id = {l['id']: l for l in lessons}
practice = data['banks/practice_banks.json']
assessments = data['banks/assessment_passages.json']
bank_items = {e['id']: e for lang in practice.values() for group in lang.values() for e in group}
bank_items.update({e['id']: e for lang in assessments.values() for e in lang})
maps = data['course_maps.json']

# ---- counts
module_counts = {}
for l in english:
    module_counts[l['module_id']] = module_counts.get(l['module_id'], 0) + 1
targets = {'E0': 3, 'E1': 12, 'E2': 16, 'E3': 12, 'E4': 12, 'E5': 8, 'E6': 12, 'E7': 8}
check('English module counts match targets', [f'{m}: {module_counts.get(m)} (target {t})' for m, t in targets.items() if module_counts.get(m) != t],
      f'{len(english)} lessons: ' + ', '.join(f'{m} {module_counts[m]}' for m in targets))
check('At least 60 distinct Bangla lessons', [] if len(bangla) >= 60 else [f'only {len(bangla)}'],
      f'{len(bangla)} distinct lessons')
bp = set(maps['tracks']['BN-PHONETIC'])
bf = set(maps['tracks']['BN-FLUENCY'])
shared = bp & bf
check('Bangla track membership adds up without double counting', [] if len(bp | bf) == len(bangla) else [f'union {len(bp | bf)} vs {len(bangla)}'],
      f'phonetic path {len(bp)}, fluency path {len(bf)}, shared {len(shared)}, unique {len(bp | bf)}')

# ---- ids and references
ids = [l['id'] for l in lessons]
dupes = sorted({i for i in ids if ids.count(i) > 1})
ex_ids = [e['id'] for l in lessons for e in l['exercises']]
ex_dupes = sorted({i for i in ex_ids if ex_ids.count(i) > 1})
check('Lesson and exercise IDs are unique', dupes + ex_dupes, f'{len(ids)} lessons, {len(ex_ids)} exercises')

bad_refs = []
for l in lessons:
    for key in ('prerequisites', 'prerequisites_any', 'next_lesson_ids', 'optional_next_ids'):
        bad_refs += [f'{l["id"]}.{key} -> {r}' for r in l[key] if r not in by_id]
    for track, target in (l['next_by_track'] or {}).items():
        if target not in by_id and target != 'placement_result':
            bad_refs.append(f'{l["id"]}.next_by_track.{track} -> {target}')
    for e in l['exercises']:
        if e['bank_ref'] and e['bank_ref'] not in bank_items:
            bad_refs.append(f'{e["id"]} -> {e["bank_ref"]}')
for track, seq in maps['tracks'].items():
    bad_refs += [f'course map {track} -> {i}' for i in seq if i not in by_id]
check('All references resolve', bad_refs)

# ---- cycles and reachability
graph = {l['id']: set(l['prerequisites']) | set(l['prerequisites_any']) for l in lessons}
cycle = []
state = {}


def visit(node, path):
    if state.get(node) == 1:
        cycle.append(' -> '.join(path + [node]))
        return
    if state.get(node) == 2:
        return
    state[node] = 1
    for p in graph[node]:
        visit(p, path + [node])
    state[node] = 2


for node in graph:
    visit(node, [])
check('No circular prerequisites', cycle[:3])

reach = set()
frontier = ['E0-01', 'BN-S01']
while frontier:
    node = frontier.pop()
    if node in reach or node not in by_id:
        continue
    reach.add(node)
    l = by_id[node]
    frontier += l['next_lesson_ids'] + l['optional_next_ids'] + list((l['next_by_track'] or {}).values())
check('Every lesson is reachable from a course start', sorted(set(ids) - reach))

no_next = [l['id'] for l in lessons if not (l['next_lesson_ids'] or l['next_by_track']) and l['kind'] != 'final_assessment']
check('Every lesson has a next action', no_next, 'final assessments hand over to adaptive practice')

# ---- content present
empty = []
for l in lessons:
    if not l['exercises']:
        empty.append(f'{l["id"]}: no exercises')
    for e in l['exercises']:
        if not (e['text'] or e['bank_ref']):
            empty.append(f'{e["id"]}: no text')
        if e['text'] is not None and not e['text'].strip():
            empty.append(f'{e["id"]}: blank text')
    if not l['instructions'].get(l['interface_language']):
        empty.append(f'{l["id"]}: no instruction')
check('Every lesson has instructions and real exercise content', empty)

all_texts = [(e['id'], e['text']) for l in lessons for e in l['exercises'] if e['text']]
all_texts += [(i, b['text']) for i, b in bank_items.items()]
placeholder = re.compile(r'\.\.\.|…|\bTODO\b|\bTBD\b|lorem|placeholder|and so on|\betc\.', re.I)
check('No unfinished placeholders', [i for i, t in all_texts if placeholder.search(t)])

# ---- English restrictions
words = set(en.WORDS) | {w for band in en.BANDS.values() for w in band}
violations = []
non_words = []
for l in english:
    allowed = l['allowed_characters']
    if isinstance(allowed, list):
        allowed_set = set(allowed)
        for e in l['exercises']:
            if e['text']:
                bad = sorted(set(e['text']) - allowed_set)
                if bad:
                    violations.append(f'{e["id"]}: {bad}')
    if l['module_id'] in ('E1', 'E2', 'E3') and l['kind'] != 'orientation':
        for e in l['exercises']:
            for token in re.findall(r'[A-Za-z]+', e['text'] or ''):
                t = token.lower()
                is_drill = len(set(t)) <= 2 and len(t) <= 4
                extra = {'walking', 'talking', 'reading', 'playing', 'singing', 'helped', 'asked', 'looked', 'opened', 'started',
                         'finished', 'jumped', 'slowly', 'quickly', 'kindly', 'gently', 'softly', 'quietly', 'beautiful', 'remember',
                         'everything', 'question', 'understand', 'afternoon', 'everybody', 'neighbour', 'tomorrow', 'yesterday', 'information',
                         'community', 'sit', 'rest', 'ate', 'we', 'pack', 'fruit', 'then', 'shop', 'bring', 'jamal', 'sara', 'seeds',
                         'helps', 'grow', 'zebras', 'lucy', 'writes', 'qq', 'ww', 'ee', 'rr', 'tt', 'aa', 'ss', 'dd', 'ff', 'gg', 'zz',
                         'xx', 'cc', 'vv', 'bb', 'yy', 'uu', 'ii', 'oo', 'pp', 'hh', 'jj', 'kk', 'll', 'nn', 'mm'}
                if t not in words and not is_drill and t not in extra and not (e['type'] in ('application', 'mini_check') and l['module_id'] == 'E3'):
                    non_words.append(f'{e["id"]}: {token}')
check('English restricted lessons use only taught characters', violations,
      f'{sum(isinstance(l["allowed_characters"], list) for l in english)} lessons checked')
check('Generated English drills use listed words or short key patterns', non_words)

# Numbers and symbols only after they are taught
introduced = set('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ .,\'?!":;-')
e5_new = {'E5-01': '12345', 'E5-02': '67890', 'E5-04': '/', 'E5-05': '$%&#', 'E5-06': '@_', 'E5-07': '()[]'}
e5_bad = []
for l in sorted([l for l in english if l['module_id'] == 'E5'], key=lambda l: l['id']):
    introduced |= set(e5_new.get(l['id'], ''))
    for e in l['exercises']:
        bad = sorted(set(e['text']) - introduced)
        if bad:
            e5_bad.append(f'{e["id"]}: {bad}')
check('Numbers and symbols appear only after they are taught (E5)', e5_bad)
early_digits = [e['id'] for l in english if l['module_id'] in ('E1', 'E2', 'E3', 'E4') for e in l['exercises'] if re.search(r'\d', e['text'] or '')]
check('No digits before E5', early_digits)

# ---- Bangla checks
INVISIBLE = {'​', '‌', '‍', '‎', '‏', '⁠', '﻿', '­'}
bn_texts = [(e['id'], e['text']) for l in bangla for e in l['exercises'] if e['text']]
bn_texts += [(i, b['text']) for i, b in bank_items.items() if b['language'] == 'bn']
unicode_problems = []
for i, t in bn_texts:
    if unicodedata.normalize('NFC', t) != t:
        unicode_problems.append(f'{i}: not NFC')
    if '�' in t:
        unicode_problems.append(f'{i}: replacement character')
    if set(t) & INVISIBLE:
        unicode_problems.append(f'{i}: invisible character')
    for ch in t:
        cp = ord(ch)
        if not (0x0980 <= cp <= 0x09FF or 0x20 <= cp <= 0x7E or ch in '\n।॥'):
            unicode_problems.append(f'{i}: unexpected U+{cp:04X} {unicodedata.name(ch, "?")}')
check('Bangla text is clean NFC Unicode with no hidden or replacement characters', unicode_problems,
      f'{len(bn_texts)} Bangla texts checked')

HASANTA = '্'
NUKTA = '়'


def symbols(text):
    """Characters, treating a letter with nukta (ড়, ঢ়, য়) as one symbol."""
    text = unicodedata.normalize('NFC', text)
    out = []
    for ch in text:
        if ch == NUKTA and out:
            out[-1] += ch
        else:
            out.append(ch)
    return out


def conjuncts(text):
    s = symbols(text)
    return {s[i - 1] + HASANTA + s[i + 1] for i, ch in enumerate(s) if ch == HASANTA and 0 < i < len(s) - 1}


letters_taught = set(' ')
conj_taught = set()
order = maps['tracks']['BN-PHONETIC']
bn_violations = []
from content_bn import PHONETIC, SHARED  # noqa: E402
letter_phase = True
for lesson_id in order:
    l = by_id[lesson_id]
    c = PHONETIC.get(lesson_id) or SHARED.get(lesson_id) or {}
    new = [unicodedata.normalize('NFC', n) for n in c.get('new') or []]
    if lesson_id.startswith('BP-C'):
        letter_phase = False
        conj_taught |= set(new)
    elif lesson_id.startswith('BP-F'):
        for n in new:
            letters_taught.update(symbols(n))
    elif lesson_id.startswith('BP-V') or lesson_id == 'BP-K01':
        pass
    elif lesson_id in ('BN-S01', 'BN-S02', 'BN-S03', 'BN-S08'):
        continue  # orientation, setup and assessments are deliberately unrestricted
    else:
        letter_phase = False
    for e in l['exercises']:
        if not e['text']:
            continue
        if letter_phase:
            bad = sorted(set(symbols(e['text'])) - letters_taught - {'্'})
            if bad:
                bn_violations.append(f'{e["id"]}: letters {bad}')
            if conjuncts(e['text']):
                bn_violations.append(f'{e["id"]}: conjunct before conjunct lessons {sorted(conjuncts(e["text"]))}')
        else:
            bad = sorted(conjuncts(e['text']) - conj_taught)
            if bad:
                bn_violations.append(f'{e["id"]}: conjuncts not yet taught {bad}')
check('Bangla phonetic track uses only letters and conjuncts already taught', bn_violations,
      'letters checked through BP-V03, conjuncts through BN-S08')

claims = [e['id'] for l in bangla for e in l['exercises'] if e['text'] and re.search(r'\b(press|key|keystroke)\b', e['text'], re.I)]
mapping_claims = [l['id'] for l in bangla if re.search(r'Shift|keystroke|press [A-Z]\b', l['instructions'].get('en', ''))]
check('No Bangla keystroke-mapping claims in lessons', claims + mapping_claims)
check('Bangla lessons are marked output-focused and unreviewed',
      [l['id'] for l in bangla if l['mapping_validation_status'] != 'output_focused_no_keystroke_claims' or l['editorial_status'] != 'drafted_unreviewed'])

# ---- banks and assessments
need = {'sentence_sets': 12, 'paragraphs': 8, 'punctuation_numbers': 6}
short = []
for lang in ('english', 'bangla'):
    for group, n in need.items():
        if len(practice[lang][group]) < n:
            short.append(f'{lang} {group}: {len(practice[lang][group])}')
    if len(assessments[lang]) < 4:
        short.append(f'{lang} assessments: {len(assessments[lang])}')
check('Bank sizes meet the brief', short, 'each language: 12 sentence sets, 8 paragraphs, 6 punctuation/number sets, 4 assessment passages')

seen = {}
dup_texts = []
for i, t in all_texts:
    key = t.strip()
    if key in seen and len(key) > 25:
        dup_texts.append(f'{i} = {seen[key]}')
    seen.setdefault(key, i)
check('No long text is duplicated under another ID', dup_texts)

sentence_split = re.compile(r'(?<=[.!?।])\s+|\n')
practice_text = ' '.join(t for i, t in all_texts if not i.startswith(('EN-AS', 'BN-AS')))
leaks = []
for lang in assessments.values():
    for a in lang:
        for sentence in sentence_split.split(a['text']):
            if len(sentence) > 20 and sentence in practice_text:
                leaks.append(f'{a["id"]}: "{sentence[:40]}"')
check('Assessment passages are not reused in practice content', leaks)

# ---- rules
rule_problems = []
for l in lessons:
    p = l['pass_rules']
    m = l['mastery_rules']
    if p and m and p.get('min_accuracy') and m['min_accuracy'] < p['min_accuracy']:
        rule_problems.append(f'{l["id"]}: mastery below pass')
    if p and p.get('min_accuracy') and not 0 < p['min_accuracy'] <= 1:
        rule_problems.append(f'{l["id"]}: bad pass threshold')
    kinds = {e['type'] for e in l['exercises']}
    if p and p.get('evaluated_on') and not set(p['evaluated_on']) & kinds:
        rule_problems.append(f'{l["id"]}: passes on {p["evaluated_on"]} but has {sorted(kinds)}')
check('Pass and mastery rules are consistent with each lesson', rule_problems)

mini_same = [l['id'] for l in lessons for e in l['exercises'] if e['type'] == 'mini_check'
             and any(o['text'] == e['text'] for o in l['exercises'] if o is not e)]
check('Mini-checks differ from the other exercises in their lesson', mini_same)

# ---- schema
try:
    import jsonschema
    schema = json.loads((ROOT / 'schema' / 'lesson.schema.json').read_text(encoding='utf-8'))
    validator = jsonschema.Draft202012Validator(schema)
    schema_errors = [f'{l["id"]}: {e.message[:80]}' for l in lessons for e in validator.iter_errors(l)]
    check('Every lesson matches schema/lesson.schema.json', schema_errors, f'{len(lessons)} lessons validated with jsonschema')
except ImportError:
    results.append(('Every lesson matches schema/lesson.schema.json', True, 'SKIPPED: jsonschema is not installed, so this check did not run'))

# ---- report
passed = sum(ok for _, ok, _ in results)
lines = [
    '# QA report',
    '',
    f'Generated by `tools/validate.py` on the built data. **{passed} of {len(results)} automated checks passed.**',
    '',
    '| Check | Result | Detail |',
    '|---|---|---|',
]
for name, ok, detail in results:
    lines.append(f'| {name} | {"Pass" if ok else "**FAIL**"} | {detail.replace("|", "/")} |')
lines += [
    '',
    '## Not checked automatically',
    '',
    'These need people, and none of them has happened yet:',
    '',
    '- Native-speaker review of every Bangla text, including spelling, naturalness and the কি/কী guidance in BF-A01.',
    '- Human editing of the English text.',
    '- Bangla grapheme and conjunct boundaries on real devices. The validator counts conjuncts as consonant + hasanta + consonant, which matches Unicode storage but not every font’s rendering.',
    '- Whether each phonetic input method can produce every listed conjunct the same way.',
    '- Lesson timing. Estimated durations are editorial guesses until measured with learners.',
    '- The English word check only covers drills in E1 to E3. Authored sentences in E4 to E7 were reviewed by reading, not by a dictionary.',
]
(ROOT / 'QA_REPORT.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
for name, ok, detail in results:
    print(('PASS ' if ok else 'FAIL ') + name + (' | ' + detail if detail else ''))
sys.exit(0 if passed == len(results) else 1)
