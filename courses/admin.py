from django.contrib import admin

from .models import ExerciseResult, LessonState, SkillStat


@admin.register(LessonState)
class LessonStateAdmin(admin.ModelAdmin):
    list_display = ('user', 'lesson_id', 'status', 'best_accuracy', 'attempts', 'updated_at')
    list_filter = ('status',)
    search_fields = ('user__username', 'lesson_id')


@admin.register(ExerciseResult)
class ExerciseResultAdmin(admin.ModelAdmin):
    list_display = ('user', 'course', 'exercise_id', 'accuracy', 'net_wpm', 'seen_before', 'created_at')
    list_filter = ('course', 'exercise_type')
    search_fields = ('user__username', 'exercise_id')


@admin.register(SkillStat)
class SkillStatAdmin(admin.ModelAdmin):
    list_display = ('user', 'course', 'skill_id', 'attempts', 'smoothed_accuracy', 'status', 'next_review_at')
    list_filter = ('course', 'status')
