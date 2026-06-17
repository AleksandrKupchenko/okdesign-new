from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView

urlpatterns = [
    # Админ-панель
    path('admin/', admin.site.urls),
    
    # Приложение main
    path('', include('main.urls')),
    
    # Favicon и статические файлы
    path('favicon.ico', RedirectView.as_view(url='/static/images/favicon.ico', permanent=True)),
    path('apple-touch-icon.png', RedirectView.as_view(url='/static/images/apple-touch-icon.png', permanent=True)),
    
    # SEO-friendly редиректы
    path('portfolio/', RedirectView.as_view(pattern_name='index', permanent=True)),
    path('projects/', RedirectView.as_view(pattern_name='index', permanent=True)),
    path('services/', RedirectView.as_view(pattern_name='index', permanent=True)),
]

# Обработчики ошибок
handler404 = 'main.views.page_not_found_view'
handler500 = 'main.views.server_error_view'

# Django Debug Toolbar (только в DEBUG режиме)
if settings.DEBUG:
    try:
        import debug_toolbar
        urlpatterns = [
            path('__debug__/', include(debug_toolbar.urls)),
        ] + urlpatterns
    except ImportError:
        pass

# Статические и медиа файлы в режиме разработки
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)