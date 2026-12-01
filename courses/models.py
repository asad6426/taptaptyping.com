from django.conf import settings
from django.db import models


class LessonState(models.Model):
    """A learner's standing in one curriculum lesson. Completed, passed and mastered are separate."""
    NOT_STARTED = 'not_started'
    COMPLETED = 'completed'
    PASSED = 'passed'
    MASTERED = 'mastered'
    SKIPPED_BY_TEST = 'skipped_by_test'
    STATUSES = ((NOT_STARTED, 'Not started'), (COMPLETED, 'Completed'), (PASSED, 'Passed'),
                (MASTERED, 'Mastered'), (SKIPPED_BY_TEST, 'Skipped by test'))

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='course_lesson_states')
    lesson_id = models.CharField(max_length=20)
    status = models.CharField(max_length=20, choices=STATUSES, default=NOT_STARTED)
    best_accuracy = models.FloatField(default=0)
    attempts = models.IntegerField(default=0)
    completed_at = models.DateTimeField(null=True, blank=True)
    passed_at = models.DateTimeField(null=True, blank=True)
    mastered_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=['user', 'lesson_id'], name='unique_course_lesson_state')]

    def __str__(self):
        return f'{self.user} {self.lesson_id} {self.status}'


class ExerciseResult(models.Model):
    """One finished exercise. Typed text is never stored."""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='course_exercise_results')
    course = models.CharField(max_length=30)
    lesson_id = models.CharField(max_length=20)
    exercise_id = models.CharField(max_length=30)
    exercise_type = models.CharField(max_length=20)
    accuracy = models.FloatField()
    attempts = models.IntegerField()
    correct_units = models.IntegerField()
    incorrect_units = models.IntegerField()
    corrections = models.IntegerField()
    elapsed_sec = models.FloatField()
    active_sec = models.FloatField()
    net_wpm = models.FloatField()
    cpm = models.FloatField()
    text_units = models.IntegerField()
    seen_before = models.BooleanField(default=False)
    from_plan = models.BooleanField(default=False)
    device_class = models.CharField(max_length=30, default='desktop_physical_keyboard')
    scoring_version = models.CharField(max_length=10, default='L1')
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ['-created_at', '-id']
        indexes = [models.Index(fields=['user', 'lesson_id'], name='course_result_lesson')]


class SkillStat(models.Model):
    """Per-unit skill evidence for adaptive practice, as in ADAPTIVE_ENGINE.md."""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='course_skill_stats')
    course = models.CharField(max_length=30)
    skill_id = models.CharField(max_length=40)
    attempts = models.IntegerField(default=0)
    smoothed_accuracy = models.FloatField(null=True, blank=True)
    status = models.CharField(max_length=20, default='learning')
    last_practiced_at = models.DateTimeField(null=True, blank=True)
    next_review_at = models.DateTimeField(null=True, blank=True)
    review_step = models.IntegerField(default=0)

    class Meta:
        constraints = [models.UniqueConstraint(fields=['user', 'course', 'skill_id'], name='unique_course_skill')]
