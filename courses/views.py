import json
from datetime import timedelta

from django.http import Http404, JsonResponse
from django.middleware.csrf import get_token
from django.shortcuts import render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from typingApp.scoring import MAX_PLAUSIBLE_WPM

from . import catalog, rules
from .models import ExerciseResult, LessonState

RESULTS_PER_MINUTE = 60
MAX_UNIT_KEYS = 300
TYPE_LABELS = {
    'en': {'guided': 'Guided', 'mixed': 'Mixed', 'application': 'Apply it', 'mini_check': 'Mini-check', 'review': 'Optional review',
           'timed': 'Timed practice', 'assessment': 'Assessment', 'setup': 'Setup'},
    'bn': {'guided': 'নির্দেশিত', 'mixed': 'মিশ্র', 'application': 'প্রয়োগ', 'mini_check': 'ছোট যাচাই', 'review': 'ঐচ্ছিক পুনরালোচনা',
           'timed': 'সময় ধরে অনুশীলন', 'assessment': 'মূল্যায়ন', 'setup': 'সেটআপ'},
}
STATUS_LABELS = {
    'en': {'not_started': 'Not started', 'completed': 'Completed', 'passed': 'Passed', 'mastered': 'Mastered', 'skipped_by_test': 'Skipped by test'},
    'bn': {'not_started': 'শুরু হয়নি', 'completed': 'সম্পন্ন', 'passed': 'উত্তীর্ণ', 'mastered': 'আয়ত্ত', 'skipped_by_test': 'পরীক্ষায় বাদ'},
}


def get_course(slug):
    course = catalog.COURSES.get(slug)
    if not course:
        raise Http404('Unknown course')
    return course


def noindex(response):
    # Lesson text is drafted and not yet reviewed, so it stays out of search results.
    response['X-Robots-Tag'] = 'noindex'
    return response


def lesson_url(course_slug, lesson_id):
    return reverse('courses:lesson', args=[course_slug, lesson_id]) if lesson_id else None


def home(request):
    get_token(request)
    cards = []
    for slug, course in catalog.COURSES.items():
        language = 'bn' if course['language'] == 'bn' else 'en'
        card = {'slug': slug, 'name': course['name'][language], 'name_other': course['name']['en' if language == 'bn' else 'bn'],
                'summary': course['summary'][language], 'language': language, 'lessons': len(catalog.track(slug))}
        if request.user.is_authenticated:
            resume = rules.resume_lesson(request.user, slug)
            card['dashboard'] = rules.dashboard(request.user, slug)
            card['resume'] = catalog.lesson(resume) if resume else None
            card['resume_url'] = lesson_url(slug, resume)
        cards.append(card)
    return render(request, 'courses/home.html', {'cards': cards})


def course_page(request, course_slug):
    course = get_course(course_slug)
    language = course['language']
    sequence = catalog.track(course_slug)
    states = rules.states_for(request.user, sequence)
    modules = []
    for lesson_id in sequence:
        lesson = catalog.lesson(lesson_id)
        module = lesson['module_id']
        if not modules or modules[-1]['id'] != module:
            modules.append({'id': module, 'lessons': []})
        state = states.get(lesson_id)
        status = state.status if state else 'not_started'
        modules[-1]['lessons'].append({
            'id': lesson_id, 'title': lesson['title'], 'translation': lesson.get('title_translation'),
            'kind': lesson['kind'], 'optional': lesson['optional'], 'status': status,
            'status_label': STATUS_LABELS[language][status], 'url': lesson_url(course_slug, lesson_id),
            'minutes': round(lesson['estimated_duration_seconds'] / 60),
        })
        for optional_id in lesson['optional_next_ids']:
            optional = catalog.lesson(optional_id)
            state = states.get(optional_id)
            status = state.status if state else 'not_started'
            modules[-1]['lessons'].append({
                'id': optional_id, 'title': optional['title'], 'translation': optional.get('title_translation'),
                'kind': optional['kind'], 'optional': True, 'status': status,
                'status_label': STATUS_LABELS[language][status], 'url': lesson_url(course_slug, optional_id),
                'minutes': round(optional['estimated_duration_seconds'] / 60),
            })
    resume = rules.resume_lesson(request.user, course_slug) if request.user.is_authenticated else sequence[0]
    context = {
        'course': course, 'slug': course_slug, 'language': language, 'name': course['name'][language],
        'summary': course['summary'][language],
        'modules': modules, 'resume': catalog.lesson(resume) if resume else None, 'resume_url': lesson_url(course_slug, resume),
        'dashboard': rules.dashboard(request.user, course_slug) if request.user.is_authenticated else None,
        'placement_url': lesson_url(course_slug, 'E0-02' if course_slug == 'english' else 'BN-S03'),
        'plan_url': reverse('courses:plan', args=[course_slug]),
        'course_schema': {
            '@context': 'https://schema.org', '@type': 'Course', 'name': course['name'][language],
            'description': course['summary'][language], 'inLanguage': course['locale'], 'isAccessibleForFree': True,
            'url': 'https://taptaptyping.com' + reverse('courses:course', args=[course_slug]),
            'provider': {'@type': 'Organization', 'name': 'TapTapTyping', 'url': 'https://taptaptyping.com/'},
            'hasCourseInstance': {'@type': 'CourseInstance', 'courseMode': 'online', 'courseWorkload': 'PT5M'},
            'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD', 'category': 'Free'},
        },
    }
    return render(request, 'courses/course.html', context)


def player_items(course_slug, items):
    out = []
    for lesson, exercise in items:
        language = lesson['interface_language']
        out.append({
            'lessonId': lesson['id'],
            'exerciseId': exercise['id'],
            'type': exercise['type'],
            'label': TYPE_LABELS[language][exercise['type']],
            'text': catalog.exercise_text(exercise),
            'seconds': exercise['completion'].get('seconds'),
            'units': catalog.exercise_units(exercise),
            'optional': exercise['type'] == 'review',
            'strict': exercise['correction_policy'] == 'assessment_strict',
            'hints': exercise['hint_policy'] != 'no_hints',
        })
    return out


def lesson_page(request, course_slug, lesson_id):
    course = get_course(course_slug)
    if lesson_id not in catalog.track(course_slug):
        raise Http404('Lesson is not on this course')
    get_token(request)
    lesson = catalog.lesson(lesson_id)
    language = lesson['interface_language']
    other = 'bn' if language == 'en' else 'en'
    state = rules.states_for(request.user, [lesson_id]).get(lesson_id)
    next_id = catalog.next_lesson_id(lesson, course_slug)
    missing = [p for p in lesson['prerequisites'] if p in catalog.track(course_slug)]
    states = rules.states_for(request.user, missing)
    not_done = [catalog.lesson(p)['title'] for p in missing if p not in states or states[p].status == 'not_started']
    config = {
        'course': course_slug, 'lessonId': lesson_id, 'locale': course['locale'], 'language': language,
        'signedIn': request.user.is_authenticated, 'kind': lesson['kind'],
        'passRules': lesson['pass_rules'], 'masteryRules': lesson['mastery_rules'],
        'items': player_items(course_slug, [(lesson, e) for e in lesson['exercises']]),
        'nextUrl': lesson_url(course_slug, next_id),
        'nextTitle': catalog.lesson(next_id)['title'] if next_id else None,
        'courseUrl': reverse('courses:course', args=[course_slug]),
        'resultUrl': reverse('courses:result'), 'placementUrl': reverse('courses:placement'),
        'copy': {key: catalog.load()['copy'][key][language] for key in (
            'result_passed', 'result_not_yet', 'result_mastered', 'result_achievement', 'results_screen_reader_summary', 'break_reminder')},
    }
    context = {
        'course': course, 'slug': course_slug, 'lesson': lesson, 'minutes_estimate': round(lesson['estimated_duration_seconds'] / 60), 'language': language,
        'instruction': lesson['instructions'].get(language), 'instruction_other': lesson['instructions'].get(other),
        'status': STATUS_LABELS[language][state.status if state else 'not_started'],
        'not_done': not_done, 'config': config, 'reviewed': lesson['editorial_status'] == 'approved',
        'direction': course['direction'],
    }
    return noindex(render(request, 'courses/player.html', context))


def plan_page(request, course_slug):
    course = get_course(course_slug)
    get_token(request)
    minutes = 2 if request.GET.get('minutes') == '2' else 5
    plan, reasons = rules.build_plan(request.user, course_slug, minutes)
    language = course['language']
    config = {
        'course': course_slug, 'lessonId': None, 'locale': course['locale'], 'language': language,
        'signedIn': request.user.is_authenticated, 'kind': 'plan', 'fromPlan': True,
        'passRules': None, 'masteryRules': None,
        'items': player_items(course_slug, [(p['lesson'], p['exercise']) for p in plan]),
        'parts': [p['part'] for p in plan],
        'nextUrl': reverse('courses:course', args=[course_slug]), 'nextTitle': None,
        'courseUrl': reverse('courses:course', args=[course_slug]), 'resultUrl': reverse('courses:result'),
        'placementUrl': reverse('courses:placement'),
        'copy': {key: catalog.load()['copy'][key][language] for key in (
            'result_passed', 'result_not_yet', 'result_mastered', 'result_achievement', 'results_screen_reader_summary', 'break_reminder')},
    }
    intro = catalog.copy('daily_plan_intro', language, minutes=minutes)
    context = {'course': course, 'slug': course_slug, 'language': language, 'config': config, 'intro': intro, 'lesson': None, 'reviewed': False,
               'cold_start': 'cold_start' in reasons, 'minutes': minutes, 'direction': course['direction'],
               'short_url': reverse('courses:plan', args=[course_slug]) + '?minutes=2',
               'short_copy': catalog.copy('daily_plan_short', language)}
    return noindex(render(request, 'courses/player.html', context))


def number(data, key, low, high, integer=False):
    value = data.get(key)
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value != value or not low <= value <= high:
        raise ValueError(key)
    if integer and not isinstance(value, int):
        raise ValueError(key)
    return value


@require_POST
def save_result(request):
    if not request.user.is_authenticated:
        return JsonResponse({'success': False, 'error': 'Sign in to save progress.'}, status=401)
    minute_ago = timezone.now() - timedelta(minutes=1)
    if ExerciseResult.objects.filter(user=request.user, created_at__gte=minute_ago).count() >= RESULTS_PER_MINUTE:
        return JsonResponse({'success': False, 'error': 'Too many results. Wait a minute.'}, status=429)
    try:
        data = json.loads(request.body)
        course_slug = data['course']
        get_course(course_slug)
        lesson, exercise = catalog.find_exercise(str(data['exerciseId']))
        if not exercise or lesson['id'] not in catalog.track(course_slug):
            raise ValueError('exercise')
        units = catalog.exercise_units(exercise)
        correct = number(data, 'correctUnits', 0, units, integer=True)
        incorrect = number(data, 'incorrectUnits', 0, units * 2 + 20, integer=True)
        attempts = number(data, 'attempts', correct, 100000, integer=True)
        corrections = number(data, 'corrections', 0, 100000, integer=True)
        elapsed = number(data, 'elapsedSec', 0.5, 7200)
        active = number(data, 'activeSec', 0, elapsed + 1)
        accuracy = number(data, 'accuracy', 0, 1)
        unit_stats = data.get('unitStats') or {}
        if not isinstance(unit_stats, dict) or len(unit_stats) > MAX_UNIT_KEYS:
            raise ValueError('unitStats')
        text = catalog.exercise_text(exercise)
        clean_stats = {}
        for unit, pair in unit_stats.items():
            if (not isinstance(unit, str) or unit not in text or not isinstance(pair, list) or len(pair) != 2
                    or not all(isinstance(v, int) and not isinstance(v, bool) and v >= 0 for v in pair) or pair[1] > pair[0] or pair[0] == 0):
                continue
            clean_stats[unit] = pair
    except (ValueError, KeyError, TypeError, AttributeError, Http404):
        return JsonResponse({'success': False, 'error': 'This result could not be accepted.'}, status=400)

    minutes = elapsed / 60
    cpm = correct / minutes
    net_wpm = cpm / 5
    if net_wpm > MAX_PLAUSIBLE_WPM:
        return JsonResponse({'success': False, 'error': 'This result could not be accepted.'}, status=400)

    seen_before = ExerciseResult.objects.filter(user=request.user, exercise_id=exercise['id']).exists()
    ExerciseResult.objects.create(
        user=request.user, course=course_slug, lesson_id=lesson['id'], exercise_id=exercise['id'], exercise_type=exercise['type'],
        accuracy=round(accuracy, 4), attempts=attempts, correct_units=correct, incorrect_units=incorrect, corrections=corrections,
        elapsed_sec=round(elapsed, 2), active_sec=round(active, 2), net_wpm=round(net_wpm, 2), cpm=round(cpm, 2), text_units=units,
        seen_before=seen_before, from_plan=bool(data.get('fromPlan')),
        device_class='touch' if data.get('deviceClass') == 'touch' else 'desktop_physical_keyboard',
    )
    if exercise['type'] not in ('assessment', 'setup'):
        rules.update_skills(request.user, course_slug, clean_stats)
    state = rules.evaluate_lesson(request.user, lesson)

    response = {'success': True, 'status': state.status, 'seenBefore': seen_before,
                'netWpm': round(net_wpm, 1), 'cpm': round(cpm, 1)}
    if lesson['kind'] == 'placement' and state.status != LessonState.NOT_STARTED:
        results = ExerciseResult.objects.filter(user=request.user, lesson_id=lesson['id'])
        acc = sum(r.accuracy for r in results) / len(results)
        speed = sum(r.net_wpm if course_slug == 'english' else r.cpm for r in results) / len(results)
        start = rules.placement_start(course_slug, acc, speed)
        if start not in catalog.track(course_slug):
            for slug in catalog.COURSES:
                if start in catalog.track(slug):
                    course_slug = slug
                    break
        response['placement'] = {'start': start, 'title': catalog.lesson(start)['title'], 'url': lesson_url(course_slug, start),
                                 'accuracy': round(acc * 100, 1), 'speed': round(speed, 1)}
    return JsonResponse(response)


@require_POST
def guest_placement(request):
    """Suggests a starting lesson from placement results, for learners without an account. Nothing is stored."""
    try:
        data = json.loads(request.body)
        course_slug = data['course']
        get_course(course_slug)
        accuracy = number(data, 'accuracy', 0, 1)
        speed = number(data, 'speed', 0, 2000)
    except (ValueError, KeyError, TypeError, AttributeError, Http404):
        return JsonResponse({'success': False}, status=400)
    start = rules.placement_start(course_slug, accuracy, speed)
    target_course = next(slug for slug in catalog.COURSES if start in catalog.track(slug))
    return JsonResponse({'success': True, 'placement': {
        'start': start, 'title': catalog.lesson(start)['title'], 'url': lesson_url(target_course, start),
        'accuracy': round(accuracy * 100, 1), 'speed': round(speed, 1)}})
