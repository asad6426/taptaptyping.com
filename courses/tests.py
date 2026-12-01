import json
from datetime import timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from . import catalog, rules
from .models import ExerciseResult, LessonState, SkillStat


def clear_rate_limits():
    # The site-wide middleware counts requests per IP across tests.
    from TapTapTyping import middleware
    for name in ('_request_counts', '_blocked_until'):
        store = getattr(middleware, name, None)
        if hasattr(store, 'clear'):
            store.clear()


def result_payload(course, exercise, accuracy=1.0, **extra):
    units = catalog.exercise_units(exercise)
    data = {
        'course': course, 'exerciseId': exercise['id'], 'correctUnits': units, 'incorrectUnits': 0,
        'attempts': units, 'corrections': 0, 'elapsedSec': max(units / 2, 1.0), 'activeSec': max(units / 2, 1.0),
        'accuracy': accuracy, 'unitStats': {},
    }
    data.update(extra)
    return data


class CatalogTests(TestCase):
    def test_every_track_lesson_and_exercise_resolves(self):
        for slug in catalog.COURSES:
            sequence = catalog.track(slug)
            self.assertTrue(sequence)
            for lesson_id in sequence:
                lesson = catalog.lesson(lesson_id)
                self.assertIsNotNone(lesson, lesson_id)
                for exercise in lesson['exercises']:
                    self.assertTrue(catalog.exercise_text(exercise), exercise['id'])
                    self.assertGreater(catalog.exercise_units(exercise), 0)
                    self.assertEqual(catalog.find_exercise(exercise['id'])[1]['id'], exercise['id'])

    def test_next_lesson_follows_the_chosen_bangla_track(self):
        shared = catalog.lesson('BN-S03')
        self.assertEqual(catalog.next_lesson_id(shared, 'bangla-phonetic'), 'BP-F01')
        self.assertEqual(catalog.next_lesson_id(shared, 'bangla-fluency'), 'BF-W01')


class PageTests(TestCase):
    def setUp(self):
        clear_rate_limits()

    def test_hub_and_course_pages_are_indexable_but_plans_are_not(self):
        indexable = [reverse('courses:home')] + [reverse('courses:course', args=[slug]) for slug in catalog.COURSES]
        for url in indexable:
            response = self.client.get(url)
            self.assertEqual(response.status_code, 200, url)
            self.assertNotIn('X-Robots-Tag', response, url)
            self.assertNotContains(response, 'noindex')
        for slug in catalog.COURSES:
            for url in (reverse('courses:plan', args=[slug]), reverse('courses:plan', args=[slug]) + '?minutes=2'):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200, url)
                self.assertEqual(response['X-Robots-Tag'], 'noindex', url)
                self.assertContains(response, '<meta name="robots" content="noindex, follow">')

    def test_every_lesson_page_renders(self):
        for slug in catalog.COURSES:
            for lesson_id in catalog.track(slug):
                clear_rate_limits()
                response = self.client.get(reverse('courses:lesson', args=[slug, lesson_id]))
                self.assertEqual(response.status_code, 200, lesson_id)
                self.assertEqual(response['X-Robots-Tag'], 'noindex')
                config = json.loads(response.content.decode().split('id="playerConfig" type="application/json">')[1].split('</script>')[0])
                self.assertEqual(config['lessonId'], lesson_id)
                self.assertTrue(config['items'])

    def test_unreviewed_label_is_shown(self):
        response = self.client.get(reverse('courses:lesson', args=['english', 'E1-01']))
        self.assertContains(response, 'has not been reviewed yet')

    def test_lesson_from_another_course_is_not_found(self):
        self.assertEqual(self.client.get(reverse('courses:lesson', args=['english', 'BP-F01'])).status_code, 404)
        self.assertEqual(self.client.get('/lessons/klingon/').status_code, 404)


class ResultApiTests(TestCase):
    def setUp(self):
        clear_rate_limits()
        self.user = User.objects.create_user('learner', password='pass-12345')
        self.lesson = catalog.lesson('E1-01')

    def post(self, data, url=None):
        return self.client.post(url or reverse('courses:result'), json.dumps(data), content_type='application/json')

    def test_guest_cannot_save(self):
        response = self.post(result_payload('english', self.lesson['exercises'][0]))
        self.assertEqual(response.status_code, 401)
        self.assertFalse(ExerciseResult.objects.exists())

    def test_invalid_results_are_rejected(self):
        self.client.force_login(self.user)
        exercise = self.lesson['exercises'][0]
        bad = [
            result_payload('english', exercise, accuracy=1.5),
            result_payload('english', exercise, correctUnits=10 ** 6),
            result_payload('english', exercise, exerciseId='E1-01-X99'),
            result_payload('bangla-fluency', exercise),
            result_payload('english', exercise, elapsedSec=0.6),  # far above the WPM ceiling
            result_payload('english', exercise, unitStats='nope'),
            result_payload('english', exercise, attempts=True),
        ]
        for data in bad:
            self.assertEqual(self.post(data).status_code, 400, data)
        self.assertFalse(ExerciseResult.objects.exists())

    def complete(self, lesson, accuracy):
        for exercise in rules.required_exercises(lesson):
            response = self.post(result_payload('english', exercise, accuracy=accuracy))
            self.assertEqual(response.status_code, 200, response.content)
        return response.json()['status']

    def test_low_accuracy_completes_without_passing(self):
        self.client.force_login(self.user)
        self.assertEqual(self.complete(self.lesson, 0.80), 'completed')

    def test_pass_then_master_and_never_go_back(self):
        self.client.force_login(self.user)
        lesson = next(catalog.lesson(i) for i in catalog.track('english')
                      if catalog.lesson(i)['mastery_rules'] and catalog.lesson(i)['pass_rules']['min_accuracy'])
        self.assertIn(self.complete(lesson, 0.99), ('passed', 'mastered'))
        status = self.complete(lesson, 0.99)
        self.assertEqual(status, 'mastered')
        self.complete(lesson, 0.50)
        self.assertEqual(LessonState.objects.get(user=self.user, lesson_id=lesson['id']).status, 'mastered')
        self.assertTrue(ExerciseResult.objects.filter(user=self.user, seen_before=True).exists())

    def test_unit_stats_update_skills(self):
        self.client.force_login(self.user)
        exercise = next(e for e in self.lesson['exercises'] if e['type'] == 'guided')
        letter = next(ch for ch in catalog.exercise_text(exercise) if ch.isalpha())
        stats = {letter: [30, 6], 'not-in-text': [5, 1]}
        self.post(result_payload('english', exercise, unitStats=stats))
        stat = SkillStat.objects.get(user=self.user, course='english', skill_id=letter)
        self.assertEqual(stat.attempts, 30)
        self.assertFalse(SkillStat.objects.filter(skill_id='not-in-text').exists())

    def test_placement_suggests_a_start(self):
        self.client.force_login(self.user)
        placement = catalog.lesson('E0-02')
        exercise = rules.required_exercises(placement)[-1]
        units = catalog.exercise_units(exercise)
        seconds = units / 5 / 50 * 60
        data = result_payload('english', exercise, accuracy=0.97, elapsedSec=seconds, activeSec=seconds)
        for e in rules.required_exercises(placement)[:-1]:
            self.post(result_payload('english', e, accuracy=0.97))
        body = self.post(data).json()
        self.assertIn('placement', body)
        self.assertIn(body['placement']['start'], catalog.track('english'))

    def test_guest_placement(self):
        response = self.post({'course': 'english', 'accuracy': 0.97, 'speed': 45}, reverse('courses:placement'))
        self.assertEqual(response.json()['placement']['start'], 'E5-01')
        response = self.post({'course': 'bangla-phonetic', 'accuracy': 0.96, 'speed': 120}, reverse('courses:placement'))
        self.assertEqual(response.json()['placement']['url'], reverse('courses:lesson', args=['bangla-fluency', 'BF-S01']))
        self.assertEqual(self.post({'course': 'english', 'accuracy': 3, 'speed': 1}, reverse('courses:placement')).status_code, 400)


class AdaptiveTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('adaptive', password='pass-12345')

    def test_skill_needs_twenty_attempts_before_a_label(self):
        rules.update_skills(self.user, 'english', {'q': [10, 5]})
        self.assertNotEqual(SkillStat.objects.get(skill_id='q').status, 'weak_accuracy')
        rules.update_skills(self.user, 'english', {'q': [15, 6]})
        self.assertEqual(SkillStat.objects.get(skill_id='q').status, 'weak_accuracy')
        self.assertEqual([s.skill_id for s in rules.weak_skills(self.user, 'english')], ['q'])

    def test_cold_start_then_adaptive_plan(self):
        plan, reasons = rules.build_plan(self.user, 'english')
        self.assertIn('cold_start', reasons)
        self.assertEqual({p['part'] for p in plan}, {'new'})

        sequence = catalog.track('english')
        for lesson_id in sequence[:4]:
            LessonState.objects.create(user=self.user, lesson_id=lesson_id, status='passed')
        rules.update_skills(self.user, 'english', {'f': [40, 10]})
        plan, reasons = rules.build_plan(self.user, 'english')
        self.assertNotIn('cold_start', reasons)
        self.assertIn('weak_skill', reasons)
        self.assertIn('new', {p['part'] for p in plan})
        short, _ = rules.build_plan(self.user, 'english', minutes=2)
        self.assertLessEqual(len(short), 2)

    def test_plan_after_a_long_break_includes_a_return_check(self):
        for lesson_id in catalog.track('english')[:20]:
            LessonState.objects.create(user=self.user, lesson_id=lesson_id, status='passed')
        exercise = catalog.lesson('E1-01')['exercises'][0]
        result = ExerciseResult.objects.create(
            user=self.user, course='english', lesson_id='E1-01', exercise_id=exercise['id'], exercise_type='guided',
            accuracy=0.95, attempts=10, correct_units=10, incorrect_units=0, corrections=0, elapsed_sec=10, active_sec=10,
            net_wpm=12, cpm=60, text_units=10)
        ExerciseResult.objects.filter(pk=result.pk).update(created_at=timezone.now() - timedelta(days=10))
        plan, reasons = rules.build_plan(self.user, 'english')
        self.assertTrue(plan)

    def test_placement_thresholds(self):
        self.assertEqual(rules.placement_start('english', 0.80, 60), 'E1-01')
        self.assertEqual(rules.placement_start('english', 0.93, 30), 'E3-01')
        self.assertEqual(rules.placement_start('bangla-phonetic', 0.70, 10), 'BP-F01')
        self.assertEqual(rules.placement_start('bangla-phonetic', 0.91, 30, conjunct_error_share=0.6), 'BP-C01')

    def test_dashboard_counts(self):
        LessonState.objects.create(user=self.user, lesson_id='E1-01', status='mastered')
        LessonState.objects.create(user=self.user, lesson_id='E1-02', status='completed')
        counts = rules.dashboard(self.user, 'english')['counts']
        self.assertEqual((counts['completed'], counts['passed'], counts['mastered']), (2, 1, 1))


def tearDownModule():
    clear_rate_limits()
