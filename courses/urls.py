from django.urls import path

from . import views

app_name = 'courses'

urlpatterns = [
    path('lessons/', views.home, name='home'),
    path('lessons/api/result', views.save_result, name='result'),
    path('lessons/api/placement', views.guest_placement, name='placement'),
    path('lessons/<slug:course_slug>/', views.course_page, name='course'),
    path('lessons/<slug:course_slug>/plan', views.plan_page, name='plan'),
    path('lessons/<slug:course_slug>/<str:lesson_id>', views.lesson_page, name='lesson'),
]
