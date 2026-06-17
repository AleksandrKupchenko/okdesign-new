from django.urls import path
from main import views

urlpatterns = [
    # Главная страница (одностраничник)
    path('', views.index, name='index'),
    
    # API для проектов
    path('api/projects/', views.get_all_projects, name='api_projects'),
    path('api/projects/load-more/', views.load_more_projects, name='api_load_more_projects'),
    path('api/projects/<slug:slug>/', views.get_project_details, name='api_project_detail'),
    
    # Заявки - ВАЖНО: разные URL для разных форм!
    path('send-application/', views.send_application, name='send_application'),  # Многошаговая форма
    path('api/send-application/', views.send_application_email, name='api_send_application'),  # Простая форма
    path('api/projects/<slug:slug>/apply/', views.send_project_application, name='api_project_apply'),
    
    # Тестовые и служебные
    path('test-email/', views.test_email_send, name='test_email'),
    path('health-check/', views.health_check, name='health_check'),
    
    # Обработчики ошибок
    path('404/', views.page_not_found_view, name='404'),
    path('500/', views.server_error_view, name='500'),
]