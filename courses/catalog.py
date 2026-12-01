"""
Reads the lesson curriculum from curriculum/data. The JSON is built by
curriculum/tools/build.py and is the only source of lesson content.
"""
import json
from functools import lru_cache
from pathlib import Path

from django.conf import settings

DATA = Path(settings.BASE_DIR) / 'curriculum' / 'data'

COURSES = {
    'english': {
        'id': 'EN-QWERTY', 'track': None, 'language': 'en', 'locale': 'en', 'direction': 'ltr',
        'name': {'en': 'English typing course', 'bn': 'ইংরেজি টাইপিং কোর্স'},
        'summary': {'en': '83 lessons, from the home row to work-ready typing.',
                    'bn': '৮৩টি পাঠ: হোম রো থেকে কাজের উপযোগী টাইপিং।'},
    },
    'bangla-phonetic': {
        'id': 'BN-PHONETIC', 'track': 'bangla_phonetic', 'language': 'bn', 'locale': 'bn', 'direction': 'ltr',
        'name': {'en': 'Bangla: learn to write', 'bn': 'বাংলা: লিখতে শিখুন'},
        'summary': {'en': 'Letters, vowel signs and conjuncts, step by step, with any phonetic input method.',
                    'bn': 'যেকোনো ফোনেটিক ইনপুট পদ্ধতিতে ধাপে ধাপে অক্ষর, কার আর যুক্তবর্ণ।'},
    },
    'bangla-fluency': {
        'id': 'BN-FLUENCY', 'track': 'bangla_fluency', 'language': 'bn', 'locale': 'bn', 'direction': 'ltr',
        'name': {'en': 'Bangla: type faster and more accurately', 'bn': 'বাংলা: আরও দ্রুত ও নির্ভুল টাইপ'},
        'summary': {'en': 'For people who already type Bangla: words, sentences and real-world writing.',
                    'bn': 'যাঁরা আগে থেকেই বাংলা টাইপ করেন: শব্দ, বাক্য আর বাস্তব লেখা।'},
    },
}
ASSESSMENT_PREFIXES = ('EN-AS', 'BN-AS')


def _read(path):
    return json.loads((DATA / path).read_text(encoding='utf-8'))


@lru_cache(maxsize=1)
def load():
    lessons = {}
    for folder in ('english', 'bangla'):
        for f in sorted((DATA / folder).glob('*.json')):
            for lesson in json.loads(f.read_text(encoding='utf-8'))['lessons']:
                lessons[lesson['id']] = lesson
    practice = _read('banks/practice_banks.json')
    assessments = _read('banks/assessment_passages.json')
    banks = {e['id']: e for lang in practice.values() for group in lang.values() for e in group}
    banks.update({e['id']: e for lang in assessments.values() for e in lang})
    maps = _read('course_maps.json')['tracks']
    return {
        'lessons': lessons,
        'banks': banks,
        'tracks': {slug: maps[c['id']] for slug, c in COURSES.items()},
        'copy': _read('ui_copy.json')['strings'],
        'paths': _read('paths.json'),
    }


def lesson(lesson_id):
    return load()['lessons'].get(lesson_id)


def track(course_slug):
    return load()['tracks'][course_slug]


def courses_for_lesson(lesson_id):
    return [slug for slug in COURSES if lesson_id in track(slug)]


def exercise_text(exercise):
    """The text to type. Assessment passages are only ever served through assessment exercises."""
    if exercise['text'] is not None:
        return exercise['text']
    item = load()['banks'][exercise['bank_ref']]
    return item['text']


def exercise_units(exercise):
    if exercise['measured']:
        return exercise['measured']['text_units']
    return load()['banks'][exercise['bank_ref']]['measured']['text_units']


def find_exercise(exercise_id):
    lesson_id = exercise_id.rsplit('-X', 1)[0]
    item = lesson(lesson_id)
    if not item:
        return None, None
    for exercise in item['exercises']:
        if exercise['id'] == exercise_id:
            return item, exercise
    return item, None


def copy(key, language, **values):
    text = load()['copy'][key][language]
    for name, value in values.items():
        text = text.replace('{' + name + '}', str(value))
    return text


def next_lesson_id(item, course_slug):
    """The lesson that follows on this course's path."""
    course = COURSES[course_slug]
    by_track = item.get('next_by_track') or {}
    if course['track'] and course['track'] in by_track:
        return by_track[course['track']]
    sequence = track(course_slug)
    if item['id'] in sequence:
        index = sequence.index(item['id'])
        if index + 1 < len(sequence):
            return sequence[index + 1]
    return None
