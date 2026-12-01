from django.urls import path
from django.views.generic import RedirectView
from .views import *
from . import seo_views
from .seo import CLASSIC_LESSONS, OLD_LESSON_PATHS
from . import views as _views

urlpatterns = [
    *[path(f'typing-lessons/{slug}/', getattr(_views, name), name=name) for name, slug, _, _ in CLASSIC_LESSONS],
    *[path(OLD_LESSON_PATHS[name], RedirectView.as_view(url=f'/typing-lessons/{slug}/', permanent=True, query_string=True))
      for name, slug, _, _ in CLASSIC_LESSONS],
    # ==========================================
    # TYPING TEST & LESSONS
    # ==========================================
    path('s/', RedirectView.as_view(url='/', permanent=True, query_string=True)),
    path('typing-speed-test/', taptap, name='taptap'),
    path('taptap/', RedirectView.as_view(url='/typing-speed-test/', permanent=True, query_string=True)),
    path('typing-test/', seo_views.typing_test_hub, name='typing_test_hub'),
    path('typing-speed-chart/', seo_views.typing_speed_chart, name='typing_speed_chart'),
    path('bangla-typing-test', RedirectView.as_view(url='/bengali-typing-test', permanent=True, query_string=True)),
    path('bangla-typing-test/', RedirectView.as_view(url='/bengali-typing-test', permanent=True, query_string=True)),
    
    # ==========================================
    # TYPING RESULTS & DASHBOARD
    # ==========================================
    path('typing/save/', save_result, name='save_result'),
    path('leaderboard/', leaderboard, name='leaderboard'),
    path('dashboard/', dashboard_view, name='dashboard'),
    
    # ==========================================
    # GENERAL PAGES
    # ==========================================
    path('faq/', seo_views.faq_page, name='FAQ'),
    path('FAQ/', RedirectView.as_view(url='/faq/', permanent=True, query_string=True)),
    path('base/', base, name='base'),
    path('about/', aboutus, name='aboutus'),
    path('aboutus/', RedirectView.as_view(url='/about/', permanent=True, query_string=True)),
    path('terms-and-privacy/', policy, name='policy'),
    path('policy/', RedirectView.as_view(url='/terms-and-privacy/', permanent=True, query_string=True)),
    path('typingGames/', typingGame, name='typingGame'),
    path('typing-lessons/', typingLession, name='typingLession'),
    path('typingLession/', RedirectView.as_view(url='/typing-lessons/', permanent=True, query_string=True)),
    
    # ==========================================
    # JOB POSTS
    # ==========================================
    path('jobs/', jobs, name='jobs'),
    path('job_details/<str:pk>/', job_details, name='job_details'),
    path('reza/', JobpostForm, name='JobpostForm'),
    
    # ==========================================
    # BLOG - SEO CREATOR
    # ==========================================
    path('rezablog/', blogpostForm, name='blogpostForm'),  # Renders SEO creator HTML
    path('submit-ajax/', submit_blog_post, name='submit_blog_ajax'),  # AJAX submission
    
    # ==========================================
    # BLOG - ADMIN MANAGEMENT (by ID)
    # ==========================================
    path('blogs_list/', blog_list, name='blogs_list'),
    path('blogs/<int:pk>/', blog_detail_admin, name='blog_detail_admin'),
    path('blogs/<int:pk>/edit/', blog_update, name='blog_update'),
    path('blogs/<int:pk>/delete/', blog_delete, name='blog_delete'),
    
    # ==========================================
    # BLOG - OLD VIEWS (for compatibility)
    # ==========================================
    path('blogs/', blogs, name='blogs'),
    path('blog_details/<str:pk>/', blog_details, name='blog_details'),
    
    # ==========================================
    # BLOG - CATEGORY
    # ==========================================
    path('category/<slug:slug>/', category_posts, name='category_posts'),
    
    # ==========================================
    # HOME (typing test start page)
    # ==========================================
    path('', start_test, name='start_test'),
    
    # ==========================================
    # CATCH-ALL - MUST BE LAST!
    # ==========================================
    path('<slug:slug>/', blog_detail, name='blog_detail'),  # SEO-friendly blog URLs
]