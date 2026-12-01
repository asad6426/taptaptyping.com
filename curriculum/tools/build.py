"""
Builds the curriculum JSON from the content modules.

    python tools/build.py

Output goes to curriculum/data/. The build is deterministic: the same content
always produces the same files.
"""
import importlib.util
import json
import random
import unicodedata
from pathlib import Path

import content_banks as banks
import content_bn as bn
import content_en as en

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'data'
VERSION = '1.0.0'

# Text units are counted with the site's own server-side splitter.
_spec = importlib.util.spec_from_file_location('tt_scoring', ROOT.parent / 'typingtest' / 'scoring.py')
_scoring = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_scoring)
split_units = _scoring.split_units


def measure(text):
    text = unicodedata.normalize('NFC', text)
    return {
        'code_points': len(text),
        'text_units': len(split_units(text)),
        'words': len(text.split()),
    }


# ---------------------------------------------------------------- policies

HINTS = {
    'guided': 'keyboard_guide_and_finger_hints',
    'mixed': 'finger_hint_after_error',
    'application': 'hint_on_request',
    'mini_check': 'no_hints',
    'review': 'finger_hint_after_error',
    'timed': 'no_hints',
    'assessment': 'no_hints',
    'setup': 'keyboard_guide_and_finger_hints',
}
CORRECTION = {
    'guided': 'learning',
    'mixed': 'learning',
    'application': 'learning',
    'mini_check': 'learning_counted',
    'review': 'learning',
    'timed': 'learning_counted',
    'assessment': 'assessment_strict',
    'setup': 'learning',
}
PASS_STANDARD = {'profile': 'standard', 'min_accuracy': 0.95, 'evaluated_on': ['mini_check'], 'speed_goal': None}
PASS_BEGINNER = {'profile': 'beginner', 'min_accuracy': 0.90, 'evaluated_on': ['mini_check'], 'speed_goal': None,
                 'note': 'Very short beginner checks use a lower bar, because one slip in 20 units is already 5%.'}
PASS_NONE = {'profile': 'participation', 'min_accuracy': None, 'evaluated_on': [], 'speed_goal': None,
             'note': 'Completing the activity is enough. It is not scored as passed or failed.'}
PASS_FINAL = {'profile': 'final', 'min_accuracy': 0.95, 'evaluated_on': ['assessment'], 'speed_goal': None,
              'note': 'The course is passed on accuracy. Speed is reported, not gated.'}
MASTERY_STANDARD = {'min_accuracy': 0.98, 'distinct_exercises': 2, 'must_include_unseen_text': True, 'min_text_units_each': 40}
MASTERY_NONE = None


def exercise(lesson_id, n, kind, text=None, skills=None, seconds=None, bank_ref=None, eligibility=None):
    ex = {
        'id': f'{lesson_id}-X{n}',
        'type': kind,
        'text': unicodedata.normalize('NFC', text) if text is not None else None,
        'bank_ref': bank_ref,
        'skill_targets': skills or [],
        'hint_policy': HINTS[kind],
        'correction_policy': CORRECTION[kind],
        'completion': {'type': 'timed', 'seconds': seconds} if seconds else {'type': 'complete_text'},
        'eligibility': eligibility or {'devices': ['desktop_physical_keyboard', 'laptop_keyboard']},
        'measured': measure(text) if text is not None else None,
    }
    return ex


def lesson(**kw):
    base = {
        'id': None, 'version': VERSION, 'course_id': None, 'module_id': None, 'language': None,
        'interface_language': None, 'input_method': None, 'keyboard_layout': None, 'title': None,
        'title_translation': None, 'level': None, 'kind': 'standard', 'optional': False, 'objectives': [],
        'prerequisites': [], 'prerequisites_any': [], 'estimated_duration_seconds': 300, 'new_skills': [],
        'review_skills': [], 'allowed_characters': None, 'restriction_note': None, 'instructions': {},
        'exercises': [], 'assessment': None, 'pass_rules': PASS_STANDARD, 'mastery_rules': MASTERY_STANDARD,
        'remediation': None, 'next_lesson_ids': [], 'next_by_track': None, 'optional_next_ids': [],
        'tags': [], 'editorial_status': 'drafted_unreviewed', 'mapping_validation_status': None,
    }
    base.update(kw)
    return base


# ---------------------------------------------------------------- English

FINGER = {
    'f': ('left index', 'বাম তর্জনী'), 'j': ('right index', 'ডান তর্জনী'),
    'd': ('left middle', 'বাম মধ্যমা'), 'k': ('right middle', 'ডান মধ্যমা'),
    's': ('left ring', 'বাম অনামিকা'), 'l': ('right ring', 'ডান অনামিকা'),
    'a': ('left little', 'বাম কনিষ্ঠা'), ';': ('right little', 'ডান কনিষ্ঠা'),
    'g': ('left index', 'বাম তর্জনী'), 'h': ('right index', 'ডান তর্জনী'),
    'e': ('left middle', 'বাম মধ্যমা'), 'i': ('right middle', 'ডান মধ্যমা'),
    'r': ('left index', 'বাম তর্জনী'), 'u': ('right index', 'ডান তর্জনী'),
    't': ('left index', 'বাম তর্জনী'), 'y': ('right index', 'ডান তর্জনী'),
    'w': ('left ring', 'বাম অনামিকা'), 'o': ('right ring', 'ডান অনামিকা'),
    'q': ('left little', 'বাম কনিষ্ঠা'), 'p': ('right little', 'ডান কনিষ্ঠা'),
    'v': ('left index', 'বাম তর্জনী'), 'n': ('right index', 'ডান তর্জনী'),
    'c': ('left middle', 'বাম মধ্যমা'), 'm': ('right index', 'ডান তর্জনী'),
    'b': ('left index', 'বাম তর্জনী'), 'x': ('left ring', 'বাম অনামিকা'),
    'z': ('left little', 'বাম কনিষ্ঠা'), ' ': ('either thumb', 'যেকোনো বুড়ো আঙুল'),
    '.': ('right ring', 'ডান অনামিকা'), ',': ('right middle', 'ডান মধ্যমা'),
}
LEFT = set('qwertasdfgzxcvb')
RIGHT = set('yuiophjklnm')
TOP = set('qwertyuiop')
BOTTOM = set('zxcvbnm')

E1 = [
    ('E1-01', 'F, J and Space', ['f', 'j', ' ']),
    ('E1-02', 'D and K', ['d', 'k']),
    ('E1-03', 'S and L', ['s', 'l']),
    ('E1-04', 'A and semicolon', ['a', ';']),
    ('E1-05', 'Home row review', []),
    ('E1-06', 'G and H', ['g', 'h']),
    ('E1-07', 'E and I', ['e', 'i']),
    ('E1-08', 'R and U', ['r', 'u']),
    ('E1-09', 'Review: home row with E, I, R, U, G, H', []),
    ('E1-10', 'T and Y', ['t', 'y']),
    ('E1-11', 'W and O', ['w', 'o']),
    ('E1-12', 'Keyboard foundation checkpoint', []),
]
E2 = [
    ('E2-01', 'V and N', ['v', 'n']),
    ('E2-02', 'C and M', ['c', 'm']),
    ('E2-03', 'Review: V, N, C, M', []),
    ('E2-04', 'Q and P', ['q', 'p']),
    ('E2-05', 'B', ['b']),
    ('E2-06', 'X and Z', ['x', 'z']),
    ('E2-07', 'Full alphabet review', []),
    ('E2-08', 'Left-hand words', []),
    ('E2-09', 'Right-hand words', []),
    ('E2-10', 'Alternating hands', []),
    ('E2-11', 'Top-row reaches', []),
    ('E2-12', 'Bottom-row reaches', []),
    ('E2-13', 'Capital letters with the right Shift', [c.upper() for c in 'qwertasdfgzxcvb']),
    ('E2-14', 'Capital letters with the left Shift', [c.upper() for c in 'yuiophjklnm']),
    ('E2-15', 'Full stop and comma', ['.', ',']),
    ('E2-16', 'Full alphabet checkpoint', []),
]
E2_AUTHORED = {
    'E2-15': dict(
        guided='. , . , Sit. Run, then rest. We sat, then we ate.',
        application='We pack a map, a hat, and some fruit. Then we walk to the lake.',
        mini_check='The shop is open. Bring milk, rice, and salt.',
    ),
    'E2-16': dict(
        application='Jamal and Sara plant seeds in the garden. The rain helps them grow.',
        mini_check='Five quick zebras jump over the box. Lucy writes a long letter.',
    ),
}


def words_for(allowed, words=None):
    words = words or en.WORDS
    return [w for w in dict.fromkeys(words) if set(w) <= allowed and w.strip()]


def drill_tokens(new, known, rng, count):
    """Short letter patterns for keys that cannot yet form words."""
    letters = [k for k in new if k.strip()] or [k for k in known if k.strip()]
    pool = [k for k in known if k.strip() and k != ';'] or letters
    tokens = [k * 3 for k in letters]
    while len(tokens) < count:
        a = rng.choice(letters)
        b = rng.choice(pool)
        tokens.append(rng.choice([a + b, b + a, a + b + a, a + a + b]))
    return tokens[:count]


def pick(words, rng, count, avoid=()):
    """Draws words without repeats until the pool runs out, preferring words not in `avoid`."""
    words = list(dict.fromkeys(words))
    fresh = [w for w in words if w not in avoid]
    source = fresh + [w for w in words if w in avoid] if len(fresh) < count else fresh
    if not source:
        return []
    out = []
    bag = []
    while len(out) < count:
        if not bag:
            bag = source[:]
            rng.shuffle(bag)
        word = bag.pop()
        if out and out[-1] == word and len(source) > 1:
            bag.insert(0, word)
            continue
        out.append(word)
    return out


def english_instruction(new, kind):
    if kind == 'review':
        return ('Review the keys you know. Keep your fingers on the home row and type at an even pace.',
                'জানা কীগুলো আবার অনুশীলন করুন। আঙুল হোম রো-তে রেখে সমান গতিতে টাইপ করুন।')
    if kind == 'checkpoint':
        return ('Checkpoint. Type each exercise carefully. Aim for accuracy, not speed.',
                'চেকপয়েন্ট। প্রতিটি অনুশীলন সাবধানে টাইপ করুন। গতির চেয়ে নির্ভুলতা জরুরি।')
    parts_en, parts_bn = [], []
    for key in new:
        if key in FINGER:
            name = 'Space' if key == ' ' else key
            parts_en.append(f'{name}: {FINGER[key][0]} finger')
            parts_bn.append(f'{name}: {FINGER[key][1]}')
    if new and new[0].isupper():
        side = 'right' if new[0].lower() in LEFT else 'left'
        side_bn = 'ডান' if side == 'right' else 'বাম'
        return (f'Hold the {side} Shift key with your little finger, then press the letter with the other hand.',
                f'{side_bn} Shift কনিষ্ঠা দিয়ে চেপে ধরুন, তারপর অন্য হাত দিয়ে অক্ষরটি চাপুন।')
    return ('New keys. ' + '; '.join(parts_en) + '. Return to the home row after each key.',
            'নতুন কী। ' + '; '.join(parts_bn) + '। প্রতিটি কী চাপার পর আঙুল হোম রো-তে ফিরিয়ে আনুন।')


def build_english():
    lessons = []
    allowed = set()
    taught_keys = []
    order = []

    def add(l):
        lessons.append(l)
        order.append(l['id'])

    common = dict(course_id='EN-QWERTY', language='en', interface_language='en', input_method='direct_keyboard',
                  keyboard_layout='us_qwerty', mapping_validation_status='not_applicable_standard_qwerty')

    # E0 orientation and placement
    add(lesson(id='E0-01', module_id='E0', title='Welcome: posture and home position', level='beginner', kind='orientation',
               title_translation='স্বাগতম: বসার ভঙ্গি ও হোম পজিশন',
               objectives=['Sit comfortably with relaxed shoulders', 'Find the F and J bumps without looking', 'Rest fingers on the home row'],
               estimated_duration_seconds=180, new_skills=['posture', 'home_position'], allowed_characters=['f', 'j', ' '],
               restriction_note='Orientation only. F, J and Space are practised properly in E1-01.',
               instructions={'en': 'Feel for the small bumps on F and J. Rest your index fingers there and the other fingers beside them. Press F, J and Space gently.',
                             'bn': 'F আর J-এর ছোট উঁচু দাগ খুঁজুন। দুই তর্জনী সেখানে রাখুন, বাকি আঙুল পাশে। আলতো করে F, J আর Space চাপুন।'},
               exercises=[exercise('E0-01', 1, 'setup', 'f j f j f j', ['home_position']),
                          exercise('E0-01', 2, 'setup', 'ff jj ff jj', ['home_position']),
                          exercise('E0-01', 3, 'mini_check', 'fj jf fj jf', ['home_position'])],
               pass_rules=PASS_NONE, mastery_rules=MASTERY_NONE, next_lesson_ids=['E0-02'], tags=['orientation'], **common))
    add(lesson(id='E0-02', module_id='E0', title='Placement check', level='any', kind='placement',
               title_translation='স্তর নির্ধারণী পরীক্ষা',
               objectives=['Measure current accuracy and speed', 'Suggest a starting point'],
               prerequisites=['E0-01'], estimated_duration_seconds=240, new_skills=['placement'],
               instructions={'en': 'Type the two passages. You can stop early if they are too hard. Your result only chooses where to start.',
                             'bn': 'দুটি অনুচ্ছেদ টাইপ করুন। কঠিন লাগলে আগেই থামতে পারেন। ফলাফল শুধু কোথা থেকে শুরু করবেন তা ঠিক করে।'},
               exercises=[exercise('E0-02', 1, 'assessment', bank_ref='EN-AS-01', skills=['placement']),
                          exercise('E0-02', 2, 'assessment', bank_ref='EN-AS-02', skills=['placement'])],
               assessment={'type': 'placement', 'rules_ref': 'paths.json#/english/placement'},
               pass_rules=PASS_NONE, mastery_rules=MASTERY_NONE, next_lesson_ids=['E0-03'], tags=['placement'], **common))
    add(lesson(id='E0-03', module_id='E0', title='Choose your path and check your setup', level='any', kind='setup',
               title_translation='পথ বেছে নিন ও সেটআপ যাচাই করুন',
               objectives=['Confirm the keyboard types the expected characters', 'Choose a learning path'],
               prerequisites=['E0-02'], estimated_duration_seconds=120, new_skills=['path_choice'],
               restriction_note='Setup check. Any learner can type this, so it is not restricted.',
               instructions={'en': 'Type the line below to check your keyboard. Then choose: start from the basics, follow your placement result, or practise for work.',
                             'bn': 'কীবোর্ড ঠিক আছে কি না দেখতে নিচের লাইনটি টাইপ করুন। তারপর বেছে নিন: একদম শুরু থেকে, স্তর পরীক্ষার ফল অনুযায়ী, নাকি কাজের জন্য অনুশীলন।'},
               exercises=[exercise('E0-03', 1, 'setup', 'This is my keyboard check: a b c 1 2 3.', ['setup'])],
               pass_rules=PASS_NONE, mastery_rules=MASTERY_NONE,
               next_by_track={'absolute_beginner': 'E1-01', 'existing_typist': 'placement_result', 'job_preparation': 'E6-01'},
               next_lesson_ids=['E1-01'], tags=['setup', 'paths'], **common))

    # E1 and E2 restricted-key lessons
    prev = 'E0-03'
    for module, specs in (('E1', E1), ('E2', E2)):
        for lesson_id, title, new in specs:
            rng = random.Random(lesson_id)
            allowed |= set(new)
            for k in new:
                if k not in taught_keys:
                    taught_keys.append(k)
            letters_allowed = {c for c in allowed if c.isalpha() or c in ' ;'}
            lower_letters = {c for c in allowed if c.islower()} | {' '}
            kind = 'checkpoint' if 'checkpoint' in title.lower() else ('review' if not new else 'standard')
            words = words_for(lower_letters)
            new_lower = [k for k in new if k.islower()]
            with_new = [w for w in words if any(k in w for k in new_lower)] if new_lower else words

            if lesson_id in ('E2-08', 'E2-09', 'E2-10', 'E2-11', 'E2-12'):
                focus = {
                    'E2-08': lambda w: set(w) <= LEFT,
                    'E2-09': lambda w: set(w) <= RIGHT,
                    'E2-10': lambda w: len(w) > 2 and all((a in LEFT) != (b in LEFT) for a, b in zip(w, w[1:])),
                    'E2-11': lambda w: len(w) > 2 and sum(c in TOP for c in w) / len(w) >= 0.6,
                    'E2-12': lambda w: len(w) > 2 and sum(c in BOTTOM for c in w) / len(w) >= 0.4,
                }[lesson_id]
                with_new = [w for w in words if focus(w)]

            if lesson_id in ('E2-13', 'E2-14'):
                caps = set(c.lower() for c in new)
                starters = [w for w in words if w[0] in caps]
                cap_words = [w[0].upper() + w[1:] for w in starters]
                guided_t = ' '.join([c + c.lower() for c in new][:10])
                mixed_t = ' '.join(pick(cap_words, rng, 10))
                app_words = []
                for _ in range(8):
                    app_words += [rng.choice(cap_words), rng.choice(words)]
                app_t = ' '.join(app_words)
                mini_t = ' '.join(pick(cap_words, rng, 8, avoid=set(mixed_t.split())))
                review_t = ' '.join(pick(words, rng, 8))
            elif lesson_id in E2_AUTHORED:
                a = E2_AUTHORED[lesson_id]
                guided_t = a.get('guided') or ' '.join(pick(words, rng, 12))
                mixed_t = ' '.join(pick(words, rng, 12))
                app_t = a['application']
                mini_t = a['mini_check']
                review_t = ' '.join(pick(words, rng, 8))
            elif len(with_new) >= 6 and lesson_id not in ('E1-01', 'E1-02', 'E1-03'):
                guided_t = ' '.join(drill_tokens(new_lower, sorted(lower_letters - {' '}), rng, 6) + pick(with_new, rng, 6)) if new_lower else ' '.join(pick(with_new, rng, 12))
                mixed_t = ' '.join(pick(words, rng, 12))
                app_t = ' '.join(pick(with_new, rng, 16))
                used = set((guided_t + ' ' + mixed_t + ' ' + app_t).split())
                mini_t = ' '.join(pick(with_new, rng, 10, avoid=used))
                review_t = ' '.join(pick(words, rng, 8, avoid=used))
            else:
                known = sorted(lower_letters - {' '} | ({';'} if ';' in allowed else set()))
                guided_t = ' '.join(drill_tokens(new_lower or known, known, rng, 12))
                mixed_t = ' '.join(drill_tokens(known, known, rng, 14))
                app_t = ' '.join(drill_tokens(new_lower or known, known, rng, 16) + pick(words, rng, 4))
                mini_t = ' '.join(drill_tokens(new_lower or known, known, rng, 10))
                review_t = ' '.join(drill_tokens(known, known, rng, 8))

            instr_en, instr_bn = english_instruction(new, kind)
            exercises = [
                exercise(lesson_id, 1, 'guided', guided_t, ['keys:' + ''.join(new).strip()] if new else ['review']),
                exercise(lesson_id, 2, 'mixed', mixed_t, ['keys:known']),
                exercise(lesson_id, 3, 'application', app_t, ['words']),
                exercise(lesson_id, 4, 'mini_check', mini_t, ['accuracy']),
                exercise(lesson_id, 5, 'review', review_t, ['review']),
            ]
            beginner = module == 'E1'
            add(lesson(
                id=lesson_id, module_id=module, title=title, level='beginner' if module == 'E1' else 'beginner_plus',
                kind=kind, objectives=[f'Type {", ".join(k if k != " " else "Space" for k in new)} accurately' if new else 'Consolidate the keys learned so far',
                                       'Return to the home row after each reach'],
                prerequisites=[prev], estimated_duration_seconds=240 if module == 'E1' else 300,
                new_skills=['key:' + k for k in new], review_skills=['key:' + k for k in taught_keys if k not in new][-10:],
                allowed_characters=sorted(allowed | {' '}),
                restriction_note=None,
                instructions={'en': instr_en, 'bn': instr_bn},
                exercises=exercises,
                assessment={'type': 'checkpoint', 'exercise_ids': [f'{lesson_id}-X3', f'{lesson_id}-X4']} if kind == 'checkpoint' else None,
                pass_rules=PASS_BEGINNER if beginner else PASS_STANDARD,
                remediation={'on_fail': 'repeat_with_new_text', 'review_exercise': f'{lesson_id}-X5', 'fallback_lesson': prev},
                next_lesson_ids=[], tags=['restricted_keys', module], **common))
            prev = lesson_id

    # E3 word fluency
    e3 = [
        ('E3-01', 'Common words 1', en.BANDS[1][:50]),
        ('E3-02', 'Common words 2', en.BANDS[1][50:]),
        ('E3-03', 'Common words 3', en.BANDS[2][:50]),
        ('E3-04', 'Common words 4', en.BANDS[2][50:] + en.BANDS[3][:20]),
        ('E3-05', 'Letter pairs: th, sh, ch, wh', None),
        ('E3-06', 'Letter pairs: in, an, er, re, on', None),
        ('E3-07', 'Word endings: -ing, -ed, -ly', None),
        ('E3-08', 'Double letters', None),
        ('E3-09', 'Longer words', None),
        ('E3-10', 'Alternating-hand words', None),
        ('E3-11', 'Short phrases and rhythm', None),
        ('E3-12', 'Word fluency checkpoint', None),
    ]
    all_words = list(dict.fromkeys(en.WORDS + sum(en.BANDS.values(), [])))
    special = {
        'E3-05': [w for w in all_words if any(p in w for p in ('th', 'sh', 'ch', 'wh'))],
        'E3-06': [w for w in all_words if any(p in w for p in ('in', 'an', 'er', 're', 'on'))],
        'E3-07': 'walking talking reading playing singing helped asked looked opened started finished jumped slowly quickly kindly gently softly quietly'.split(),
        'E3-08': [w for w in all_words if any(a == b for a, b in zip(w, w[1:]))],
        'E3-09': 'beautiful remember together everything important question different afternoon understand everybody neighbour tomorrow yesterday information community'.split(),
        'E3-10': [w for w in all_words if len(w) > 2 and all((a in LEFT) != (b in LEFT) for a, b in zip(w, w[1:]))],
        'E3-11': en.BANDS[1][:40],
        'E3-12': en.BANDS[3] + en.BANDS[4],
    }
    for lesson_id, title, band in e3:
        rng = random.Random(lesson_id)
        pool = band or special[lesson_id]
        app_t, mini_t = en.E3_PHRASES[lesson_id]
        guided_t = ' '.join(pick(pool, rng, 14))
        mixed_t = ' '.join(pick(pool + en.BANDS[1], rng, 14))
        review_t = ' '.join(pick(pool, rng, 8, avoid=set(guided_t.split())))
        kind = 'checkpoint' if lesson_id == 'E3-12' else 'standard'
        add(lesson(id=lesson_id, module_id='E3', title=title, level='intermediate', kind=kind,
                   objectives=['Type common words as whole patterns', 'Keep accuracy at or above 95%'],
                   prerequisites=[prev], new_skills=['words:' + title.lower()], review_skills=['all_letters'],
                   allowed_characters=sorted(set('abcdefghijklmnopqrstuvwxyz ')),
                   instructions={'en': 'Read each word as a whole, then type it smoothly. Lowercase only, no punctuation yet.',
                                 'bn': 'প্রতিটি শব্দ পুরোটা পড়ে তারপর সাবলীলভাবে টাইপ করুন। শুধু ছোট হাতের অক্ষর, এখনো কোনো বিরামচিহ্ন নয়।'},
                   exercises=[exercise(lesson_id, 1, 'guided', guided_t, ['words']),
                              exercise(lesson_id, 2, 'mixed', mixed_t, ['words']),
                              exercise(lesson_id, 3, 'application', app_t, ['phrases']),
                              exercise(lesson_id, 4, 'mini_check', mini_t, ['accuracy']),
                              exercise(lesson_id, 5, 'review', review_t, ['review'])],
                   assessment={'type': 'checkpoint', 'exercise_ids': [f'{lesson_id}-X3', f'{lesson_id}-X4']} if kind == 'checkpoint' else None,
                   remediation={'on_fail': 'repeat_with_new_text', 'review_exercise': f'{lesson_id}-X5', 'fallback_lesson': prev},
                   tags=['words'], **common))
        prev = lesson_id

    # E4 sentences, E5 numbers, E6 real world: authored
    punct_taught = ['.', ',']
    number_guided = {
        'E5-01': ('1 2 3 4 5 11 22 33 44 55 12 34 45 51 23', '15 24 31 42 53 135 241 352'),
        'E5-02': ('6 7 8 9 0 66 77 88 99 00 67 89 90 06', '608 795 860 970 1 2 3 4 5 6 7 8 9 0'),
        'E5-03': ('10 20 30 40 50 60 70 80 90 100', '125 340 465 1,000 2,500 9,999'),
        'E5-04': ('01/02 15/06 31/12 07:30 12:00 18:45', 'Mon 09:00, Wed 14:30, Fri 16:15'),
        'E5-05': ('$5 $20 $150 10% 25% 50% A & B #1 #2', '$3.50 $12.99 15% off #7 & #8'),
        'E5-06': ('name@example.com my_file team@example.org', 'info@example.org user_01 team.lead@example.net'),
        'E5-07': ('( ) [ ] (a) [b] (yes) [no]', '(see page 4) [draft] (two) [three]'),
        'E5-08': ('12/10 08:45 $7.20 15% #3 (A) [B]', 'contact@example.com user_9 2,750'),
    }
    for module, content in (('E4', en.E4), ('E5', en.E5), ('E6', en.E6)):
        for lesson_id, c in content.items():
            if module == 'E4':
                punct_taught += [p for p in c['new'] if p not in ('sentence capital',)]
            kind = 'checkpoint' if 'checkpoint' in c['title'].lower() else 'standard'
            if module == 'E5':
                guided_t, mixed_t = number_guided[lesson_id]
            else:
                guided_t, mixed_t = c['guided'], c['mixed']
            optional = c.get('optional', False)
            instr = {
                'E4': ('Type each sentence exactly, including capitals and punctuation. Read ahead so your hands keep moving.',
                       'বড় হাতের অক্ষর ও বিরামচিহ্নসহ প্রতিটি বাক্য হুবহু টাইপ করুন। সামনের অংশ আগে পড়ে নিন, যাতে হাত না থামে।'),
                'E5': ('Reach up from the home row for each number or symbol, then return. Check every digit.',
                       'প্রতিটি সংখ্যা বা চিহ্নের জন্য হোম রো থেকে আঙুল তুলুন, তারপর ফিরিয়ে আনুন। প্রতিটি অঙ্ক মিলিয়ে নিন।'),
                'E6': ('Type the text as it would appear in real use, with line breaks where shown. Accuracy matters more than speed.',
                       'বাস্তবে যেভাবে লেখা হয় সেভাবে টাইপ করুন; যেখানে লাইন ভাঙা আছে সেখানে Enter চাপুন। গতির চেয়ে নির্ভুলতা জরুরি।'),
            }[module]
            if optional:
                instr = ('Optional specialist lesson. Code-style text needs exact spacing and symbols. Skip it if you do not need it.',
                         'ঐচ্ছিক বিশেষ পাঠ। কোডের মতো লেখায় ফাঁকা জায়গা ও চিহ্ন হুবহু লাগে। দরকার না হলে বাদ দিতে পারেন।')
            new_skills = ['punctuation:' + p for p in c.get('new', []) if p != 'sentence capital'] + (['capital_sentence_start'] if 'sentence capital' in c.get('new', []) else [])
            allowed_chars = None
            if module == 'E4':
                allowed_chars = sorted(set('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ ') | set(punct_taught))
            add(lesson(id=lesson_id, module_id=module, title=c['title'],
                       level={'E4': 'intermediate', 'E5': 'intermediate', 'E6': 'advanced'}[module], kind=kind, optional=optional,
                       objectives=[f'Practise: {c["title"].lower()}', 'Keep accuracy at or above 95%'],
                       prerequisites=[prev], new_skills=new_skills or [module.lower() + ':' + lesson_id.lower()],
                       review_skills=['all_letters', 'capitals'] + (['punctuation'] if module != 'E4' else []),
                       allowed_characters=allowed_chars,
                       restriction_note=None if module == 'E4' else 'Uses the full US QWERTY character set taught so far.',
                       instructions={'en': instr[0], 'bn': instr[1]},
                       exercises=[exercise(lesson_id, 1, 'guided', guided_t, ['focus']),
                                  exercise(lesson_id, 2, 'mixed', mixed_t, ['mixed']),
                                  exercise(lesson_id, 3, 'application', c['application'], ['application']),
                                  exercise(lesson_id, 4, 'mini_check', c['mini_check'], ['accuracy']),
                                  exercise(lesson_id, 5, 'review', c['review'], ['review'])],
                       assessment={'type': 'checkpoint', 'exercise_ids': [f'{lesson_id}-X3', f'{lesson_id}-X4']} if kind == 'checkpoint' else None,
                       mastery_rules=MASTERY_NONE if optional else MASTERY_STANDARD,
                       remediation={'on_fail': 'repeat_with_new_text', 'review_exercise': f'{lesson_id}-X5', 'fallback_lesson': prev},
                       tags=[module.lower()] + (['optional', 'specialist'] if optional else []), **common))
            if not optional:
                prev = lesson_id

    # E7 speed and consistency
    for lesson_id, c in en.E7.items():
        exercises = []
        for i, text in enumerate(c['texts'], start=1):
            exercises.append(exercise(lesson_id, i, 'timed' if c['seconds'] else 'application', text, ['speed', 'consistency'],
                                      seconds=c['seconds']))
        add(lesson(id=lesson_id, module_id='E7', title=c['title'], level='advanced', kind='timed' if c['seconds'] else 'standard',
                   objectives=['Build speed while keeping accuracy at or above 95%', 'Keep an even rhythm'],
                   prerequisites=[prev], new_skills=['speed'], review_skills=['all'],
                   restriction_note='Full character set.',
                   instructions={'en': 'Keep a steady pace. If accuracy drops below 95%, slow down on the next attempt.',
                                 'bn': 'সমান গতিতে টাইপ করুন। নির্ভুলতা ৯৫%-এর নিচে নামলে পরের বার একটু ধীরে লিখুন।'},
                   exercises=exercises,
                   pass_rules=dict(PASS_STANDARD, evaluated_on=['timed', 'application'],
                                   speed_goal={'type': 'personal', 'note': 'Beat your own median for this duration. No fixed WPM gate.'}),
                   mastery_rules=dict(MASTERY_STANDARD, distinct_exercises=2 if len(exercises) > 1 else 1),
                   remediation={'on_fail': 'switch_to_accuracy_practice', 'fallback_lesson': 'E7-03'},
                   tags=['speed'], **common))
        prev = lesson_id

    add(lesson(id='E7-08', module_id='E7', title='Final course assessment', level='advanced', kind='final_assessment',
               objectives=['Show accurate typing on unseen text', 'Record a course result'],
               prerequisites=[prev], new_skills=['final_assessment'],
               instructions={'en': 'Two unseen passages in assessment mode. Corrections are allowed but counted.',
                             'bn': 'মূল্যায়ন মোডে দুটি নতুন অনুচ্ছেদ। সংশোধন করা যাবে, তবে তা হিসাবে ধরা হবে।'},
               exercises=[exercise('E7-08', 1, 'assessment', bank_ref='EN-AS-03', skills=['final']),
                          exercise('E7-08', 2, 'assessment', bank_ref='EN-AS-04', skills=['final'])],
               assessment={'type': 'final', 'rules_ref': 'ASSESSMENT_AND_SCORING.md#final-assessment'},
               pass_rules={'profile': 'final', 'min_accuracy': 0.95, 'evaluated_on': ['assessment'], 'speed_goal': None,
                           'note': 'The course is passed on accuracy. Speed is reported, not gated.'},
               mastery_rules=MASTERY_NONE, remediation={'on_fail': 'targeted_review_then_retest', 'retest_after_hours': 24},
               tags=['final'], **common))

    # Link the main sequence. The optional E6-11 hangs off E6-10.
    required = [l for l in lessons if not l['optional']]
    for a, b in zip(required, required[1:]):
        if not a['next_lesson_ids']:
            a['next_lesson_ids'] = [b['id']]
    by_id = {l['id']: l for l in lessons}
    by_id['E6-10']['optional_next_ids'] = ['E6-11']
    by_id['E6-11']['prerequisites'] = ['E6-10']
    by_id['E6-11']['next_lesson_ids'] = ['E6-12']
    return lessons


# ---------------------------------------------------------------- Bangla

BN_COMMON = dict(language='bn', interface_language='bn', keyboard_layout=None)


def bn_instruction(c, track):
    new = c.get('new') or []
    if c.get('kind') in ('placement', 'final_assessment'):
        return ('লেখাগুলো টাইপ করুন। ফলাফল দিয়ে ঠিক হবে কোথা থেকে শুরু করবেন বা কোর্স শেষ হলো কি না।',
                'Type the passages. The result decides where you start, or whether the course is complete.')
    if c.get('kind') == 'setup':
        return ('আপনার বাংলা ইনপুট পদ্ধতি চালু করে লাইনগুলো টাইপ করুন। সব অক্ষর ঠিকমতো জোড়া লাগলে আপনার সেটআপ ঠিক আছে।',
                'Turn on your Bangla input method and type the lines. If every character joins correctly, your setup works.')
    if c.get('kind') == 'orientation':
        return ('এই কোর্সে স্ক্রিনে কী লেখা হয় তা শেখানো হয়। কোন বোতামে কোন অক্ষর আসে, তা আপনার নিজের ইনপুট পদ্ধতির সহায়িকা থেকে দেখে নিন।',
                'This course teaches what appears on screen. Check your own input method’s guide for which keys produce each character.')
    if new and track == 'phonetic':
        shown = ' '.join(new)
        return (f'নতুন: {shown}। আপনার ইনপুট পদ্ধতিতে এগুলো কীভাবে আসে, তা দেখে নিন। প্রথমে ধীরে, নির্ভুলভাবে লিখুন।',
                f'New: {shown}. Check how your input method produces these. Type slowly and accurately first.')
    return ('লেখাটি মন দিয়ে পড়ুন, তারপর নির্ভুলভাবে টাইপ করুন। ভুল হলে মুছে ঠিক করুন।',
            'Read the text carefully, then type it accurately. Fix mistakes as you go.')


def bn_lesson(lesson_id, c, track, module):
    course = {'shared': 'BN-SHARED', 'phonetic': 'BN-PHONETIC', 'fluency': 'BN-FLUENCY'}[track]
    # Text fluency does not depend on finger technique, so phones may use it,
    # with results kept apart from desktop results.
    devices = ['desktop_physical_keyboard', 'laptop_keyboard'] + (['touch_text_practice'] if track != 'phonetic' else [])

    def exercise(*args, **kwargs):
        return globals()['exercise'](*args, eligibility={'devices': devices, 'results_grouped_by_device': True}, **kwargs)

    exercises = []
    if c.get('bank_refs'):
        for i, ref in enumerate(c['bank_refs'], start=1):
            exercises.append(exercise(lesson_id, i, 'assessment', bank_ref=ref, skills=['assessment']))
    elif c.get('texts'):
        for i, text in enumerate(c['texts'], start=1):
            exercises.append(exercise(lesson_id, i, 'timed' if c.get('seconds') else 'application', text,
                                      ['speed', 'consistency'], seconds=c.get('seconds')))
    else:
        kinds = ['guided', 'mixed', 'application', 'mini_check', 'review']
        if c.get('kind') in ('setup', 'orientation'):
            kinds = ['setup', 'setup', 'setup', 'mini_check', 'review']
        for i, (field, kind) in enumerate(zip(['guided', 'mixed', 'application', 'mini_check', 'review'], kinds), start=1):
            exercises.append(exercise(lesson_id, i, kind, c[field], [field]))
    kind = c.get('kind') or ('checkpoint' if c.get('checkpoint') else ('timed' if c.get('seconds') else 'standard'))
    instr_bn, instr_en = bn_instruction(c, track)
    is_letter_lesson = lesson_id.startswith(('BP-F', 'BP-V')) or lesson_id == 'BP-K01'
    beginner = lesson_id.startswith(('BP-F', 'BN-S0'))
    participation = kind in ('orientation', 'setup', 'placement')
    return lesson(
        id=lesson_id, course_id=course, module_id=module, title=c['title'], title_translation=c.get('title_en'),
        level='beginner' if lesson_id.startswith(('BP-F', 'BP-V', 'BN-S0')) else 'intermediate', kind=kind,
        objectives=[c.get('concept') or f'অনুশীলন: {c["title"]}', 'নির্ভুলতা ৯৫% বা তার বেশি রাখা'],
        new_skills=['output:' + n for n in (c.get('new') or [])],
        review_skills=['previous_lessons'],
        instructions={'bn': instr_bn, 'en': instr_en},
        exercises=exercises,
        assessment={'type': kind, 'exercise_ids': [e['id'] for e in exercises]} if kind in ('checkpoint', 'placement', 'final_assessment') else None,
        pass_rules=PASS_NONE if participation else (PASS_FINAL if kind == 'final_assessment' else PASS_BEGINNER if beginner else (
            dict(PASS_STANDARD, evaluated_on=['timed', 'application']) if c.get('texts') else PASS_STANDARD)),
        mastery_rules=MASTERY_NONE if participation or kind == 'final_assessment' else MASTERY_STANDARD,
        remediation={'on_fail': 'repeat_with_new_text', 'review_exercise': f'{lesson_id}-X5' if len(exercises) >= 5 else None},
        input_method={'phonetic': 'bangla_phonetic_unspecified', 'fluency': 'learner_selected', 'shared': 'learner_selected'}[track],
        mapping_validation_status='output_focused_no_keystroke_claims',
        allowed_characters='checked_by_validator' if is_letter_lesson else None,
        restriction_note=('Only characters taught so far are used. Checked by tools/validate.py.' if is_letter_lesson else
                          ('Only conjuncts taught so far are used. Checked by tools/validate.py.' if lesson_id.startswith('BP-') else None)),
        tags=[track] + ([c.get('kind')] if c.get('kind') else []),
        **BN_COMMON,
    )


BP_ORDER = (['BP-F%02d' % i for i in range(1, 13)] + ['BP-K01', 'BP-V01', 'BP-V02', 'BP-V03']
            + ['BP-C%02d' % i for i in range(1, 9)] + ['BP-K02'] + ['BP-W%02d' % i for i in range(1, 5)])
BP_AFTER = ['BP-T01', 'BP-T02', 'BP-T03', 'BP-T04', 'BP-P01', 'BP-P02', 'BP-K03']
BF_BEFORE = ['BF-W01', 'BF-W02', 'BF-W03', 'BF-W04', 'BF-C01', 'BF-C02']
BF_AFTER = ['BF-S01', 'BF-S02', 'BF-S03', 'BF-S04', 'BF-K01', 'BF-P01', 'BF-P02', 'BF-P03',
            'BF-R01', 'BF-R02', 'BF-R03', 'BF-R04', 'BF-R05', 'BF-R06', 'BF-A01', 'BF-A02',
            'BF-T01', 'BF-T02', 'BF-T03', 'BF-K02']
SHARED_START = ['BN-S01', 'BN-S02', 'BN-S03']
SHARED_PUNCT = ['BN-S04', 'BN-S05', 'BN-S06', 'BN-S07']


def bn_module(lesson_id):
    prefix = lesson_id[:4]
    return {
        'BN-S': 'BS', 'BP-F': 'BP1-letters', 'BP-K': 'BP-checkpoints', 'BP-V': 'BP2-vowel-signs', 'BP-C': 'BP3-conjuncts',
        'BP-W': 'BP4-words', 'BP-T': 'BP5-sentences', 'BP-P': 'BP6-paragraphs', 'BF-W': 'BF1-words', 'BF-C': 'BF1-words',
        'BF-S': 'BF2-sentences', 'BF-K': 'BF-checkpoints', 'BF-P': 'BF3-paragraphs', 'BF-R': 'BF4-real-world',
        'BF-A': 'BF5-accuracy', 'BF-T': 'BF6-timed',
    }[prefix]


def build_bangla():
    lessons = {}
    for lesson_id, c in bn.SHARED.items():
        lessons[lesson_id] = bn_lesson(lesson_id, c, 'shared', 'BS')
    for lesson_id, c in bn.PHONETIC.items():
        lessons[lesson_id] = bn_lesson(lesson_id, c, 'phonetic', bn_module(lesson_id))
    for lesson_id, c in bn.FLUENCY.items():
        lessons[lesson_id] = bn_lesson(lesson_id, c, 'fluency', bn_module(lesson_id))

    def chain(ids):
        for a, b in zip(ids, ids[1:]):
            lessons[b]['prerequisites'] = [a]
            lessons[a]['next_lesson_ids'] = [b]

    chain(SHARED_START)
    chain(BP_ORDER)
    chain(BP_AFTER)
    chain(BF_BEFORE)
    chain(BF_AFTER)
    chain(SHARED_PUNCT)
    lessons['BN-S03']['next_by_track'] = {'bangla_phonetic': 'BP-F01', 'bangla_fluency': 'BF-W01'}
    lessons['BN-S03']['next_lesson_ids'] = ['BP-F01', 'BF-W01']
    lessons['BP-F01']['prerequisites'] = ['BN-S03']
    lessons['BF-W01']['prerequisites'] = ['BN-S03']
    lessons['BP-W04']['next_lesson_ids'] = ['BN-S04']
    lessons['BF-C02']['next_lesson_ids'] = ['BN-S04']
    lessons['BN-S04']['prerequisites_any'] = ['BP-W04', 'BF-C02']
    lessons['BN-S07']['next_by_track'] = {'bangla_phonetic': 'BP-T01', 'bangla_fluency': 'BF-S01'}
    lessons['BN-S07']['next_lesson_ids'] = ['BP-T01', 'BF-S01']
    lessons['BP-T01']['prerequisites'] = ['BN-S07']
    lessons['BF-S01']['prerequisites'] = ['BN-S07']
    lessons['BP-K03']['next_lesson_ids'] = ['BN-S08']
    lessons['BF-K02']['next_lesson_ids'] = ['BN-S08']
    lessons['BN-S08']['prerequisites_any'] = ['BP-K03', 'BF-K02']
    lessons['BN-S08']['next_lesson_ids'] = []
    return list(lessons.values())


# ---------------------------------------------------------------- banks

def build_banks():
    def entries(prefix, language, items, purpose, tags_key=1):
        out = []
        for i, item in enumerate(items, start=1):
            difficulty, tag, text = item
            if isinstance(text, list):
                text = '\n'.join(text)
            text = unicodedata.normalize('NFC', text)
            out.append({
                'id': f'{prefix}-{i:02d}', 'language': language, 'difficulty': difficulty, 'purpose': purpose,
                'text': text, 'skill_tags': [tag], 'suitable_for': {
                    'en': ['EN-QWERTY:E4+'] if purpose != 'assessment' else ['EN-QWERTY:placement_or_final'],
                    'bn': ['BN-PHONETIC:BP-T01+', 'BN-FLUENCY:BF-S01+'] if purpose != 'assessment' else ['BN:placement_or_final'],
                }[language],
                'prerequisites': 'Sentence punctuation and digits taught' if purpose == 'punctuation_numbers' else 'All letters taught',
                'measured': measure(text),
                'editorial_status': 'drafted_unreviewed',
            })
        return out

    practice = {
        'english': {
            'sentence_sets': entries('EN-SS', 'en', banks.EN_SENTENCE_SETS, 'sentence_practice'),
            'paragraphs': entries('EN-PA', 'en', [(d, 'paragraph', t) for d, t in banks.EN_PARAGRAPHS], 'paragraph_practice'),
            'punctuation_numbers': entries('EN-PN', 'en', banks.EN_PUNCT_NUMBER_SETS, 'punctuation_numbers'),
        },
        'bangla': {
            'sentence_sets': entries('BN-SS', 'bn', banks.BN_SENTENCE_SETS, 'sentence_practice'),
            'paragraphs': entries('BN-PA', 'bn', [(d, 'paragraph', t) for d, t in banks.BN_PARAGRAPHS], 'paragraph_practice'),
            'punctuation_numbers': entries('BN-PN', 'bn', banks.BN_PUNCT_NUMBER_SETS, 'punctuation_numbers'),
        },
    }
    assessments = {
        'english': entries('EN-AS', 'en', [(f'{use}:{variant}', use, t) for use, variant, t in banks.EN_ASSESSMENTS], 'assessment'),
        'bangla': entries('BN-AS', 'bn', [(f'{use}:{variant}', use, t) for use, variant, t in banks.BN_ASSESSMENTS], 'assessment'),
    }
    return practice, assessments


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def main():
    english = build_english()
    bangla = build_bangla()
    for module in sorted({l['module_id'] for l in english}):
        write(DATA / 'english' / f'{module}.json', {'course_id': 'EN-QWERTY', 'module_id': module,
                                                     'lessons': [l for l in english if l['module_id'] == module]})
    for group in ('BN-SHARED', 'BN-PHONETIC', 'BN-FLUENCY'):
        write(DATA / 'bangla' / f'{group}.json', {'course_id': group, 'lessons': [l for l in bangla if l['course_id'] == group]})
    practice, assessments = build_banks()
    write(DATA / 'banks' / 'practice_banks.json', practice)
    write(DATA / 'banks' / 'assessment_passages.json', assessments)

    tracks = {
        'EN-QWERTY': [l['id'] for l in english],
        'BN-PHONETIC': SHARED_START + BP_ORDER + SHARED_PUNCT + BP_AFTER + ['BN-S08'],
        'BN-FLUENCY': SHARED_START + BF_BEFORE + SHARED_PUNCT + BF_AFTER + ['BN-S08'],
    }
    write(DATA / 'course_maps.json', {'version': VERSION, 'tracks': tracks,
                                      'unique_lessons': {'english': len(english), 'bangla': len(bangla)}})
    print('english lessons', len(english), '| bangla lessons', len(bangla))


if __name__ == '__main__':
    main()
