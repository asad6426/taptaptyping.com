"""
Lesson states, adaptive skill tracking, placement and Today's Plan.
Rules follow curriculum/ASSESSMENT_AND_SCORING.md and curriculum/ADAPTIVE_ENGINE.md.
"""
from datetime import timedelta

from django.db.models import Avg, Count, Max
from django.db.models.functions import TruncDate
from django.utils import timezone

from . import catalog
from .models import ExerciseResult, LessonState, SkillStat

SMOOTHING = 0.2
MIN_ATTEMPTS_FOR_LABEL = 20
WEAK_ACCURACY = 0.92
EXIT_WEAK_ACCURACY = 0.96
REVIEW_STEPS_DAYS = [1, 3, 7, 14, 30]
MIN_LESSONS_FOR_ADAPTIVE = 3
MASTERY_PASS_RANK = {LessonState.NOT_STARTED: 0, LessonState.COMPLETED: 1, LessonState.PASSED: 2,
                     LessonState.SKIPPED_BY_TEST: 2, LessonState.MASTERED: 3}


# ---------------------------------------------------------------- lesson states

def required_exercises(lesson):
    return [e for e in lesson['exercises'] if e['type'] != 'review']


def evaluate_lesson(user, lesson):
    """Recomputes the lesson's state from all saved results. Returns the LessonState."""
    results = list(ExerciseResult.objects.filter(user=user, lesson_id=lesson['id']))
    state, _ = LessonState.objects.get_or_create(user=user, lesson_id=lesson['id'])
    state.attempts = len(results)
    state.best_accuracy = max((r.accuracy for r in results), default=0)
    done = {r.exercise_id for r in results}
    now = timezone.now()

    status = LessonState.NOT_STARTED
    if all(e['id'] in done for e in required_exercises(lesson)):
        status = LessonState.COMPLETED
        rules = lesson['pass_rules']
        if rules['min_accuracy'] is not None:
            evaluated = [r for r in results if r.exercise_type in rules['evaluated_on']]
            if evaluated and max(r.accuracy for r in evaluated) >= rules['min_accuracy']:
                status = LessonState.PASSED
        mastery = lesson['mastery_rules']
        if status == LessonState.PASSED and mastery:
            good = [r for r in results if r.accuracy >= mastery['min_accuracy']]
            distinct = {r.exercise_id for r in good}
            units = sum(max((r.text_units for r in good if r.exercise_id == e), default=0) for e in distinct)
            unseen = any(not r.seen_before for r in good)
            enough_units = units >= mastery['min_text_units_each'] * mastery['distinct_exercises']
            if len(distinct) >= mastery['distinct_exercises'] and enough_units and (unseen or not mastery['must_include_unseen_text']):
                status = LessonState.MASTERED

    # A state never goes backwards: mastered stays mastered and is rechecked by review instead.
    if MASTERY_PASS_RANK[status] > MASTERY_PASS_RANK[state.status]:
        state.status = status
        if status in (LessonState.COMPLETED, LessonState.PASSED, LessonState.MASTERED) and not state.completed_at:
            state.completed_at = now
        if status in (LessonState.PASSED, LessonState.MASTERED) and not state.passed_at:
            state.passed_at = now
        if status == LessonState.MASTERED and not state.mastered_at:
            state.mastered_at = now
    state.save()
    return state


def states_for(user, lesson_ids):
    if not user.is_authenticated:
        return {}
    return {s.lesson_id: s for s in LessonState.objects.filter(user=user, lesson_id__in=lesson_ids)}


def is_open(state):
    return state is None or state.status == LessonState.NOT_STARTED


def resume_lesson(user, course_slug):
    """The first lesson on the path that is not yet passed, preferring one already started."""
    sequence = catalog.track(course_slug)
    states = states_for(user, sequence)
    for lesson_id in sequence:
        state = states.get(lesson_id)
        lesson = catalog.lesson(lesson_id)
        if lesson['optional']:
            continue
        needs_pass = lesson['pass_rules']['min_accuracy'] is not None
        status = state.status if state else LessonState.NOT_STARTED
        if status == LessonState.NOT_STARTED or (needs_pass and status == LessonState.COMPLETED):
            return lesson_id
    return None


# ---------------------------------------------------------------- skills

def skill_status(stat):
    if stat.attempts < MIN_ATTEMPTS_FOR_LABEL or stat.smoothed_accuracy is None:
        return 'learning'
    if stat.status == 'weak_accuracy' and stat.smoothed_accuracy < EXIT_WEAK_ACCURACY:
        return 'weak_accuracy'
    if stat.smoothed_accuracy < WEAK_ACCURACY:
        return 'weak_accuracy'
    return 'solid'


def confidence(stat):
    if stat.attempts < MIN_ATTEMPTS_FOR_LABEL:
        return 'low'
    return 'medium' if stat.attempts < 80 else 'high'


def update_skills(user, course_slug, unit_stats):
    """unit_stats maps a target text unit to [attempts, errors] for one exercise."""
    now = timezone.now()
    for unit, (attempts, errors) in unit_stats.items():
        if not unit.strip():
            continue
        stat, _ = SkillStat.objects.get_or_create(user=user, course=course_slug, skill_id=unit[:40])
        accuracy = (attempts - errors) / attempts
        # Apply the smoothing once per attempt so one exercise cannot swing a skill.
        value = stat.smoothed_accuracy if stat.smoothed_accuracy is not None else accuracy
        for _ in range(attempts):
            value = (1 - SMOOTHING) * value + SMOOTHING * accuracy
        stat.smoothed_accuracy = round(value, 4)
        stat.attempts += attempts
        previous = stat.status
        stat.status = skill_status(stat)
        stat.last_practiced_at = now
        if stat.status == 'solid':
            if previous == 'solid' and stat.next_review_at and stat.next_review_at <= now:
                stat.review_step = min(stat.review_step + 1, len(REVIEW_STEPS_DAYS) - 1)
            stat.next_review_at = now + timedelta(days=REVIEW_STEPS_DAYS[stat.review_step])
        else:
            stat.review_step = 0
            stat.next_review_at = now + timedelta(days=1)
        stat.save()


def weak_skills(user, course_slug, limit=3):
    return list(SkillStat.objects.filter(user=user, course=course_slug, status='weak_accuracy',
                                         attempts__gte=MIN_ATTEMPTS_FOR_LABEL).order_by('smoothed_accuracy')[:limit])


def due_skills(user, course_slug, limit=5):
    return list(SkillStat.objects.filter(user=user, course=course_slug, status='solid',
                                         next_review_at__lte=timezone.now()).order_by('next_review_at')[:limit])


# ---------------------------------------------------------------- placement

def placement_start(course_slug, accuracy, speed, conjunct_error_share=0.0):
    """Suggested start from data/paths.json. speed is net WPM for English and CPM for Bangla."""
    if course_slug == 'english':
        if accuracy < 0.85:
            return 'E1-01'
        if speed < 15:
            return 'E1-01'
        if accuracy >= 0.95 and speed >= 40:
            return 'E5-01'
        if accuracy >= 0.92 and speed >= 25:
            return 'E3-01'
        if accuracy >= 0.90:
            return 'E2-07'
        return 'E1-01'
    if accuracy < 0.80:
        return 'BP-F01'
    if accuracy >= 0.95 and speed >= 100:
        return 'BF-S01'
    if accuracy >= 0.92 and speed >= 60:
        return 'BF-W01'
    if conjunct_error_share > 0.5:
        return 'BP-C01'
    if accuracy >= 0.90:
        return 'BP-W01'
    return 'BP-C01'


# ---------------------------------------------------------------- Today's Plan

def _eligible_exercises(user, course_slug):
    """Practice exercises from lessons the learner has completed on this path. Never assessments."""
    sequence = catalog.track(course_slug)
    states = states_for(user, sequence)
    out = []
    for lesson_id in sequence:
        state = states.get(lesson_id)
        if not state or state.status == LessonState.NOT_STARTED:
            continue
        for e in catalog.lesson(lesson_id)['exercises']:
            if e['text'] and e['type'] in ('guided', 'mixed', 'application', 'review'):
                out.append((catalog.lesson(lesson_id), e))
    return out


def _richest(items, units, seen_recently, exclude):
    best = None
    best_score = -1
    for lesson, e in items:
        if e['id'] in exclude:
            continue
        text = e['text']
        score = sum(text.count(u) for u in units) / max(len(text), 1)
        if e['id'] in seen_recently:
            score *= 0.5
        if score > best_score:
            best, best_score = (lesson, e), score
    return best


def build_plan(user, course_slug, minutes=5):
    """Warm-up, review, new learning and mini-check, as in curriculum/DAILY_PLAN.md."""
    sequence = catalog.track(course_slug)
    next_id = resume_lesson(user, course_slug) if user.is_authenticated else sequence[0]
    plan = []
    reasons = []
    if not user.is_authenticated:
        return [{'lesson': catalog.lesson(next_id), 'exercise': e, 'part': 'new'}
                for e in required_exercises(catalog.lesson(next_id))], ['cold_start']

    completed = LessonState.objects.filter(user=user, lesson_id__in=sequence).exclude(status=LessonState.NOT_STARTED).count()
    if completed < MIN_LESSONS_FOR_ADAPTIVE or next_id is None and completed == 0:
        lesson = catalog.lesson(next_id or sequence[0])
        return [{'lesson': lesson, 'exercise': e, 'part': 'new'} for e in required_exercises(lesson)], ['cold_start']

    last = ExerciseResult.objects.filter(user=user, course=course_slug).aggregate(last=Max('created_at'))['last']
    days_away = (timezone.now() - last).days if last else 0
    recent = set(ExerciseResult.objects.filter(user=user, course=course_slug,
                                               created_at__gte=timezone.now() - timedelta(days=3)).values_list('exercise_id', flat=True))
    eligible = _eligible_exercises(user, course_slug)
    used = set()

    def add(part, item, reason):
        if item:
            plan.append({'lesson': item[0], 'exercise': item[1], 'part': part})
            used.add(item[1]['id'])
            reasons.append(reason)

    # Warm-up: easy text from passed material
    warm = [(l, e) for l, e in eligible if e['type'] == 'guided']
    if warm:
        add('warm_up', warm[-1] if days_away < 2 else warm[0], 'warm_up')

    weak = weak_skills(user, course_slug)
    due = due_skills(user, course_slug)
    review_units = [s.skill_id for s in weak] or [s.skill_id for s in due]
    if review_units:
        add('review', _richest(eligible, review_units, recent, used), 'weak_skill' if weak else 'due_review')
    elif eligible:
        add('review', _richest(eligible, [], recent, used), 'review')

    if days_away > 7:
        checkpoints = [l for l in (catalog.lesson(i) for i in sequence) if l['kind'] == 'checkpoint']
        passed = states_for(user, [c['id'] for c in checkpoints])
        last_checkpoint = next((c for c in reversed(checkpoints) if c['id'] in passed and not is_open(passed[c['id']])), None)
        if last_checkpoint:
            mini = next((e for e in last_checkpoint['exercises'] if e['type'] in ('mini_check', 'assessment')), None)
            if mini:
                add('review', (last_checkpoint, mini), 'return_check')

    if next_id:
        lesson = catalog.lesson(next_id)
        for e in lesson['exercises']:
            if e['type'] in ('guided', 'application', 'timed'):
                add('new', (lesson, e), 'new')
                break
        mini = next((e for e in lesson['exercises'] if e['type'] in ('mini_check', 'assessment')), None)
        if mini:
            add('mini_check', (lesson, mini), 'mini_check')
    if minutes <= 2:
        plan = [p for p in plan if p['part'] in ('review', 'mini_check')][:2]
    return plan, reasons


# ---------------------------------------------------------------- dashboard

def dashboard(user, course_slug):
    sequence = catalog.track(course_slug)
    states = states_for(user, sequence)
    counts = {key: sum(1 for s in states.values() if s.status in group) for key, group in (
        ('completed', (LessonState.COMPLETED, LessonState.PASSED, LessonState.MASTERED)),
        ('passed', (LessonState.PASSED, LessonState.MASTERED)),
        ('mastered', (LessonState.MASTERED,)),
        ('skipped', (LessonState.SKIPPED_BY_TEST,)),
    )}
    week_ago = timezone.now() - timedelta(days=7)
    week = ExerciseResult.objects.filter(user=user, course=course_slug, created_at__gte=week_ago)
    days = week.annotate(day=TruncDate('created_at')).values('day').distinct().count()
    active_minutes = round(sum(week.values_list('active_sec', flat=True)) / 60)
    results = list(ExerciseResult.objects.filter(user=user, course=course_slug).order_by('-created_at')[:20])
    recent, older = results[:10], results[10:20]
    trend = None
    if len(recent) >= 5 and len(older) >= 5:
        trend = {
            'accuracy_before': round(sum(r.accuracy for r in older) / len(older) * 100, 1),
            'accuracy_after': round(sum(r.accuracy for r in recent) / len(recent) * 100, 1),
        }
    return {
        'total': len(sequence),
        'counts': counts,
        'days_this_week': days,
        'active_minutes_this_week': active_minutes,
        'weak_skills': weak_skills(user, course_slug),
        'trend': trend,
        'last_practice': results[0].created_at if results else None,
        'per_mode': list(ExerciseResult.objects.filter(user=user, course=course_slug, exercise_type='timed')
                         .values('exercise_id').annotate(avg_wpm=Avg('net_wpm'), n=Count('id')).order_by('-n')[:3]),
    }
