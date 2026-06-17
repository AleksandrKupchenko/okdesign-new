"""
Контекстные процессоры для приложения main
"""
from django.conf import settings
from datetime import datetime

def global_context(request):
    """
    Глобальный контекст для всех шаблонов
    """
    context = {
        'debug': settings.DEBUG,
        'current_year': datetime.now().year,
        'site_url': settings.SITE_SETTINGS.get('site_url', 'https://okdesign.kz'),
        'support_phone': settings.SITE_SETTINGS.get('support_phone', '+7 (701) 234-56-78'),
        'support_email': settings.SITE_SETTINGS.get('support_email', 'info@okdesign.kz'),
        'site_name': settings.SITE_SETTINGS.get('site_name', 'OKDESIGN'),
        'site_description': settings.SITE_SETTINGS.get('default_meta_description', ''),
        'site_keywords': settings.SITE_SETTINGS.get('default_meta_keywords', ''),
    }
    
    # Добавляем SEO настройки как простые значения
    context.update({
        'seo_settings': {
            'page_title': context['site_name'],
            'meta_description': context['site_description'],
            'meta_keywords': context['site_keywords'],
            'company_name': context['site_name'],
            'phone': context['support_phone'],
            'email': context['support_email'],
            'address': 'Казахстан, г. Караганда'
        },
        'company_phone': context['support_phone'],
        'company_email': context['support_email'],
        'company_address': 'Казахстан, г. Караганда',
        'site_title': context['site_name'],
    })
    
    return context