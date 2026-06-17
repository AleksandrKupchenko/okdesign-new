from django.shortcuts import render, get_object_or_404
from django.core.mail import send_mail
from django.conf import settings
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from django.db.models import Q, Prefetch
import json
import logging
from datetime import datetime
import traceback

# Импорт моделей
from .models import (
    SiteSEO, Project, ProjectImage, Application
)

# Настройка логгера
logger = logging.getLogger(__name__)

def index(request):
    """
    Главная страница сайта (одностраничник)
    """
    print(f"\n📄 Главная страница запрошена: {datetime.now().strftime('%H:%M:%S')}")
    
    try:
        # SEO настройки
        seo_settings = SiteSEO.objects.first()
        
        # Предзагрузка изображений для проектов
        gallery_images_prefetch = Prefetch(
            'gallery_images',
            queryset=ProjectImage.objects.filter(is_active=True).order_by('order'),
            to_attr='active_gallery_images'
        )
        
        # Все активные проекты для портфолио с предзагрузкой изображений
        projects = Project.objects.filter(is_active=True)\
            .prefetch_related(gallery_images_prefetch)\
            .order_by('order', '-created_at')[:12]
        
        # Избранные проекты для главной
        featured_projects = Project.objects.filter(
            is_active=True, 
            is_featured=True
        ).prefetch_related(gallery_images_prefetch)\
         .order_by('order')[:6]
        
        context = {
            'seo_settings': seo_settings,
            'projects': projects,
            'featured_projects': featured_projects,
            'current_year': datetime.now().year,
        }
        
    except Exception as e:
        print(f"⚠️ Ошибка загрузки данных для главной страницы: {e}")
        context = {
            'seo_settings': None,
            'projects': [],
            'featured_projects': [],
            'current_year': datetime.now().year,
        }
    
    return render(request, 'main/index.html', context)


# Обработчик для многошаговой формы
@csrf_exempt
def send_application(request):
    """
    API endpoint для отправки заявки из многошаговой формы
    Этот URL используется в JavaScript: /send-application/
    """
    print("\n" + "="*100)
    print("📧 API ЗАПРОС НА ОТПРАВКУ EMAIL (МНОГОШАГОВАЯ ФОРМА)")
    print("="*100)
    
    # Логируем все детали запроса
    print(f"📨 Метод запроса: {request.method}")
    print(f"📨 Content-Type: {request.content_type}")
    print(f"📨 IP: {request.META.get('REMOTE_ADDR')}")
    
    if request.method != 'POST':
        print("❌ Ошибка: не POST запрос")
        return JsonResponse({
            'success': False,
            'message': 'Метод не разрешен',
            'error': 'method_not_allowed'
        }, status=405)
    
    try:
        # Пробуем прочитать тело запроса
        try:
            body = request.body.decode('utf-8')
            print(f"📨 Raw тело запроса: {body[:500]}...")
            data = json.loads(body)
        except json.JSONDecodeError as e:
            print(f"❌ Ошибка декодирования JSON: {e}")
            return JsonResponse({
                'success': False,
                'message': 'Неверный формат данных JSON'
            }, status=400)
        
        # Извлекаем данные из многошаговой формы
        name = data.get('name', '').strip()
        phone = data.get('phone', '').strip()
        email = data.get('email', '').strip()
        service_type = data.get('service_type', 'Дизайн-проект').strip()
        message = data.get('message', '').strip()
        
        # Дополнительные поля из многошаговой формы
        object_type = data.get('object_type', '')
        property_type = data.get('property_type', '')
        area = data.get('area', '')
        city = data.get('city', '')
        other_city = data.get('other_city', '')
        
        print(f"\n📊 ДАННЫЕ ИЗ ФОРМЫ:")
        print(f"   • Имя: {name}")
        print(f"   • Телефон: {phone}")
        print(f"   • Email: {email}")
        print(f"   • Тип услуги: {service_type}")
        print(f"   • Тип объекта: {object_type}")
        print(f"   • Тип недвижимости: {property_type}")
        print(f"   • Площадь: {area}")
        print(f"   • Город: {city}")
        print(f"   • Другой город: {other_city}")
        
        # Валидация
        if not name:
            return JsonResponse({
                'success': False,
                'message': 'Введите ваше имя'
            }, status=400)
            
        if not phone:
            return JsonResponse({
                'success': False,
                'message': 'Введите номер телефона'
            }, status=400)
        
        # Формируем полный текст письма
        if not message:
            # Создаем сообщение на основе данных многошаговой формы
            object_type_labels = {
                'apartment': 'Квартира',
                'house': 'Дом',
                'commercial': 'Коммерческое помещение'
            }
            
            property_type_labels = {
                'new': 'Новостройка',
                'secondary': 'Вторичное помещение'
            }
            
            actual_city = other_city if city == 'Другой город' else city
            
            message = f"""
🏠 ДЕТАЛИ ПРОЕКТА:
• Тип объекта: {object_type_labels.get(object_type, object_type)}
• Вид недвижимости: {property_type_labels.get(property_type, property_type)}
• Общая площадь: {area} м²
• Город: {actual_city}

📋 ИСТОЧНИК:
• Форма: Многошаговая форма на сайте
• Время отправки: {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}
            """
        
        email_subject = f'🚀 НОВАЯ ЗАЯВКА OKDESIGN: {service_type}'
        
        email_body = f"""
⭐ НОВАЯ ЗАЯВКА С САЙТА OKDESIGN.KZ ⭐

👤 ДАННЫЕ КЛИЕНТА:
• Имя: {name}
• Телефон: {phone}
• Email: {email if email else 'Не указан'}
• Тип услуги: {service_type}

📝 СООБЩЕНИЕ:
{message}

📊 МЕТАДАННЫЕ:
• Время получения: {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}
• Источник: Многошаговая форма на сайте OKDESIGN
• Статус: Новая (требует обработки)

⚡ ТРЕБУЕТСЯ ОБРАТНЫЙ ЗВОНОК В ТЕЧЕНИЕ 30 МИНУТ!
{'='*50}

💼 РЕКОМЕНДАЦИЯ:
1. Позвонить клиенту по номеру: {phone}
2. Представиться как специалист OKDESIGN
3. Уточнить детали заявки
4. Записать на консультацию

📞 КОНТАКТЫ КЛИЕНТА ДЛЯ БЫСТРОГО ДОСТУПА:
• Имя: {name}
• Телефон: {phone}
{'• Email: ' + email if email else ''}
        """
        
        print(f"\n📧 ОТПРАВКА EMAIL:")
        print(f"   Тема: {email_subject}")
        print(f"   Получатель: {settings.RECEIVER_EMAIL}")
        
        # Проверяем настройки email
        print(f"\n🔧 ПРОВЕРКА НАСТРОЕК EMAIL:")
        print(f"   EMAIL_HOST: {settings.EMAIL_HOST}")
        print(f"   EMAIL_PORT: {settings.EMAIL_PORT}")
        print(f"   EMAIL_HOST_USER: {settings.EMAIL_HOST_USER}")
        print(f"   RECEIVER_EMAIL: {settings.RECEIVER_EMAIL}")
        
        # Отправляем email администратору
        try:
            result = send_mail(
                subject=email_subject,
                message=email_body,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[settings.RECEIVER_EMAIL],
                fail_silently=False,
            )
            print(f"✅ Email отправлен успешно! Результат: {result}")
            email_sent = True
        except Exception as email_error:
            print(f"❌ Ошибка отправки email: {email_error}")
            print(f"❌ Трассировка: {traceback.format_exc()}")
            email_sent = False
        
        # Создаем запись в базе данных
        try:
            app = Application.objects.create(
                name=name,
                phone=phone,
                email=email if email else None,
                object_type=object_type,
                property_type=property_type,
                area=area if area else None,
                city=city,
                other_city=other_city,
                comment=message,
                source='multi_step_form',
                status='new',
                email_sent=email_sent,
                email_sent_at=timezone.now() if email_sent else None
            )
            print(f"✅ Запись в БД создана: ID {app.id}")
        except Exception as db_error:
            print(f"⚠️ Ошибка создания записи в БД: {db_error}")
        
        return JsonResponse({
            'success': True,
            'message': 'Заявка успешно отправлена! Мы свяжемся с Вами в ближайшее время.'
        })
        
    except Exception as e:
        print(f"\n❌ КРИТИЧЕСКАЯ ОШИБКА:")
        print(f"   Ошибка: {str(e)}")
        print(f"   Трассировка: {traceback.format_exc()}")
        
        return JsonResponse({
            'success': False,
            'message': 'Произошла внутренняя ошибка сервера'
        }, status=500)


# API для получения деталей проекта (для модального окна)
@csrf_exempt
def get_project_details(request, slug):
    """
    API endpoint для получения детальной информации о проекте
    Используется для модального окна на одностраничнике
    """
    try:
        # Предзагрузка изображений
        gallery_images_prefetch = Prefetch(
            'gallery_images',
            queryset=ProjectImage.objects.filter(is_active=True).order_by('order'),
            to_attr='active_gallery_images'
        )
        
        project = get_object_or_404(
            Project.objects.prefetch_related(gallery_images_prefetch),
            slug=slug, 
            is_active=True
        )
        
        # Получаем изображения проекта
        gallery_images = project.get_gallery_images()
        
        # Получаем URL изображения
        image_url = project.get_display_image_url() or ''
        
        # Подготавливаем данные проекта (упрощенные)
        project_data = {
            'id': project.id,
            'title': project.title,
            'slug': project.slug,
            'location': project.location,
            'area': project.area,
            'description': project.description or '',
            'main_image_url': image_url,
            'gallery_images': [],
            'gallery_count': project.gallery_images_count(),
        }
        
        # Добавляем изображения галереи
        for img in gallery_images.filter(is_active=True):
            if img.image:
                project_data['gallery_images'].append({
                    'id': img.id,
                    'title': img.title or '',
                    'description': img.description or '',
                    'image_url': img.image.url,
                    'order': img.order,
                })
        
        return JsonResponse({
            'success': True,
            'project': project_data
        })
        
    except Exception as e:
        print(f"⚠️ Ошибка получения проекта: {e}")
        return JsonResponse({
            'success': False,
            'message': 'Проект не найден'
        }, status=404)


# API для получения всех проектов (упрощенный)
@csrf_exempt
def get_all_projects(request):
    """
    API endpoint для получения всех проектов
    """
    try:
        search_query = request.GET.get('q', '')
        
        # Предзагрузка изображений
        gallery_images_prefetch = Prefetch(
            'gallery_images',
            queryset=ProjectImage.objects.filter(is_active=True),
            to_attr='active_gallery_images'
        )
        
        # Базовый запрос с предзагрузкой
        projects_qs = Project.objects.filter(is_active=True)\
            .prefetch_related(gallery_images_prefetch)
        
        # Применяем поиск
        if search_query:
            projects_qs = projects_qs.filter(
                Q(title__icontains=search_query) |
                Q(location__icontains=search_query) |
                Q(description__icontains=search_query)
            )
        
        # Сортировка
        projects_qs = projects_qs.order_by('order', '-created_at')
        
        # Формируем ответ (упрощенный)
        projects_data = []
        for project in projects_qs:
            project_data = {
                'id': project.id,
                'title': project.title,
                'slug': project.slug,
                'location': project.location,
                'area': project.area,
                'description': project.description or '',
                'main_image_url': project.get_display_image_url() or '',
                'gallery_count': project.gallery_images_count(),
                'is_featured': project.is_featured,
            }
            projects_data.append(project_data)
        
        return JsonResponse({
            'success': True,
            'projects': projects_data,
            'count': len(projects_data)
        })
        
    except Exception as e:
        print(f"⚠️ Ошибка получения проектов: {e}")
        return JsonResponse({
            'success': False,
            'message': 'Ошибка загрузки проектов'
        }, status=500)


# API для загрузки дополнительных проектов (пагинация)
@csrf_exempt
def load_more_projects(request):
    """
    API endpoint для загрузки дополнительных проектов
    """
    try:
        offset = int(request.GET.get('offset', 0))
        limit = int(request.GET.get('limit', 6))
        
        # Предзагрузка изображений
        gallery_images_prefetch = Prefetch(
            'gallery_images',
            queryset=ProjectImage.objects.filter(is_active=True),
            to_attr='active_gallery_images'
        )
        
        # Базовый запрос с предзагрузкой
        projects_qs = Project.objects.filter(is_active=True)\
            .prefetch_related(gallery_images_prefetch)
        
        # Сортировка и срез
        projects_qs = projects_qs.order_by('order', '-created_at')[offset:offset + limit]
        
        # Формируем ответ
        projects_data = []
        for project in projects_qs:
            project_data = {
                'id': project.id,
                'title': project.title,
                'slug': project.slug,
                'location': project.location,
                'area': project.area,
                'description': project.description or '',
                'main_image_url': project.get_display_image_url() or '',
                'gallery_count': project.gallery_images_count(),
                'is_featured': project.is_featured,
            }
            projects_data.append(project_data)
        
        return JsonResponse({
            'success': True,
            'projects': projects_data,
            'has_more': Project.objects.filter(is_active=True).count() > offset + limit
        })
        
    except Exception as e:
        print(f"⚠️ Ошибка загрузки дополнительных проектов: {e}")
        return JsonResponse({
            'success': False,
            'message': 'Ошибка загрузки проектов'
        }, status=500)


# Отправка заявки (простая форма)
@csrf_exempt
def send_application_email(request):
    """
    API endpoint для отправки заявки на email (простая форма)
    """
    print("\n" + "="*100)
    print("📧 API ЗАПРОС НА ОТПРАВКУ EMAIL (ПРОСТАЯ ФОРМА)")
    print("="*100)
    
    if request.method != 'POST':
        return JsonResponse({
            'success': False,
            'message': 'Метод не разрешен',
            'error': 'method_not_allowed'
        }, status=405)
    
    try:
        # Получаем данные из тела запроса
        data = json.loads(request.body)
        
        # Извлекаем данные
        name = data.get('name', '').strip()
        phone = data.get('phone', '').strip()
        email = data.get('email', '').strip()
        message = data.get('message', '').strip()
        service_type = data.get('service_type', 'Консультация').strip()
        
        # Валидация
        if not name or not phone:
            return JsonResponse({
                'success': False,
                'message': 'Заполните обязательные поля',
                'error': 'validation_error'
            }, status=400)
        
        # Формируем текст письма
        email_subject = f'🚀 НОВАЯ ЗАЯВКА OKDESIGN: {service_type}'
        
        email_body = f"""
⭐ НОВАЯ ЗАЯВКА С САЙТА OKDESIGN.KZ ⭐

👤 ДАННЫЕ КЛИЕНТА:
• Имя: {name}
• Телефон: {phone}
• Email: {email if email else 'Не указан'}
• Тип услуги: {service_type}

📝 СООБЩЕНИЕ КЛИЕНТА:
{message if message else 'Клиент не оставил сообщения'}

📊 МЕТАДАННЫЕ:
• Время получения: {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}
• Источник: Веб-сайт OKDESIGN
• Статус: Новая (требует обработки)

⚡ ТРЕБУЕТСЯ ОБРАТНЫЙ ЗВОНОК В ТЕЧЕНИЕ 30 МИНУТ!
{'='*50}

💼 РЕКОМЕНДАЦИЯ:
1. Позвонить клиенту по номеру: {phone}
2. Представиться как специалист OKDESIGN
3. Уточнить детали заявки
4. Записать на консультацию

📞 КОНТАКТЫ КЛИЕНТА ДЛЯ БЫСТРОГО ДОСТУПА:
• Имя: {name}
• Телефон: {phone}
{'• Email: ' + email if email else ''}
        """
        
        print(f"\n📧 ОТПРАВКА EMAIL:")
        print(f"   Тема: {email_subject}")
        print(f"   Клиент: {name}, Телефон: {phone}")
        
        # Отправляем email администратору
        send_mail(
            subject=email_subject,
            message=email_body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[settings.RECEIVER_EMAIL],
            fail_silently=False,
        )
        
        # Создаем запись в базе данных
        Application.objects.create(
            name=name,
            phone=phone,
            email=email if email else None,
            comment=message,
            source='website',
            status='new',
            email_sent=True,
            email_sent_at=timezone.now()
        )
        
        return JsonResponse({
            'success': True,
            'message': 'Заявка успешно отправлена! Мы свяжемся с Вами в ближайшее время.'
        })
        
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'message': 'Неверный формат данных'
        }, status=400)
    except Exception as e:
        print(f"❌ Ошибка отправки заявки: {e}")
        return JsonResponse({
            'success': False,
            'message': 'Ошибка отправки заявки'
        }, status=500)


# Отправка заявки на конкретный проект
@csrf_exempt
def send_project_application(request, slug):
    """
    API endpoint для отправки заявки на конкретный проект
    """
    try:
        project = get_object_or_404(Project, slug=slug, is_active=True)
        
        if request.method != 'POST':
            return JsonResponse({
                'success': False,
                'message': 'Метод не разрешен'
            }, status=405)
        
        data = json.loads(request.body)
        name = data.get('name', '').strip()
        phone = data.get('phone', '').strip()
        email = data.get('email', '').strip()
        message = data.get('message', '').strip()
        
        if not name or not phone:
            return JsonResponse({
                'success': False,
                'message': 'Заполните обязательные поля'
            }, status=400)
        
        # Формируем текст с информацией о проекте
        full_message = f"Интересует проект: {project.title}\n{message}"
        
        # Используем существующую функцию отправки
        return send_application_email(request)
        
    except Exception as e:
        print(f"❌ Ошибка отправки заявки на проект: {e}")
        return JsonResponse({
            'success': False,
            'message': 'Ошибка отправки заявки'
        }, status=500)


# Тестовая функция для проверки email
@csrf_exempt
def test_email_send(request):
    """
    API endpoint для тестирования отправки email
    """
    print("\n" + "="*80)
    print("🧪 ТЕСТОВЫЙ ЗАПРОС EMAIL")
    print("="*80)
    
    if request.method == 'POST':
        try:
            test_subject = '✅ ТЕСТОВОЕ ПИСЬМО из OKDESIGN'
            test_body = f"""
Это тестовое письмо для проверки настроек email сервера OKDESIGN.

📊 Информация о запросе:
• Время отправки: {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}
• Сервер: Django приложение OKDESIGN
• URL: {request.build_absolute_uri()}

🔧 Настройки email:
• Хост: {settings.EMAIL_HOST}
• Порт: {settings.EMAIL_PORT}
• Пользователь: {settings.EMAIL_HOST_USER}
• Получатель: {settings.RECEIVER_EMAIL}

---
✅ Если вы видите это письмо, значит настройки email работают корректно!
            """
            
            print(f"📧 Отправка тестового письма на: {settings.RECEIVER_EMAIL}")
            
            result = send_mail(
                subject=test_subject,
                message=test_body,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[settings.RECEIVER_EMAIL],
                fail_silently=False,
            )
            
            print(f"✅ Результат: {'Успешно отправлено' if result == 1 else f'Ошибка (код: {result})'}")
            
            return JsonResponse({
                'success': True,
                'message': f'Тестовое письмо отправлено! ID: {result}'
            })
            
        except Exception as e:
            print(f"❌ Ошибка тестовой отправки: {e}")
            return JsonResponse({
                'success': False,
                'message': f'Ошибка отправки тестового письма: {str(e)}',
            }, status=500)
    
    return JsonResponse({
        'success': False,
        'message': 'Используйте POST запрос для тестирования email'
    }, status=405)


# Проверка работоспособности API
@csrf_exempt
def health_check(request):
    """
    Проверка работоспособности сервера
    """
    print("\n" + "="*80)
    print("🏥 HEALTH CHECK ЗАПРОС")
    print("="*80)
    
    status = {
        'django': 'ok',
        'database': 'unknown',
        'email': 'unknown',
        'projects_count': 0,
        'time': datetime.now().isoformat()
    }
    
    # Проверка базы данных
    try:
        from django.db import connection
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
        status['database'] = 'ok'
        
        # Считаем проекты
        status['projects_count'] = Project.objects.filter(is_active=True).count()
        
        print("✅ База данных: OK")
    except Exception as e:
        status['database'] = f'error: {str(e)}'
        print(f"❌ База данных: Ошибка - {e}")
    
    # Проверка email настроек
    try:
        email_configured = bool(settings.EMAIL_HOST_USER and settings.EMAIL_HOST_PASSWORD)
        status['email'] = 'configured' if email_configured else 'not_configured'
        print(f"✅ Email настройки: {'Сконфигурированы' if email_configured else 'Не сконфигурированы'}")
    except Exception as e:
        status['email'] = f'error: {str(e)}'
        print(f"❌ Email настройки: Ошибка - {e}")
    
    return JsonResponse({
        'status': 'healthy',
        'message': 'Сервер работает нормально',
        'details': status,
        'debug': {
            'DEBUG': settings.DEBUG,
            'ALLOWED_HOSTS': settings.ALLOWED_HOSTS[:3] if settings.ALLOWED_HOSTS else [],
            'TIME_ZONE': settings.TIME_ZONE,
            'SITE_NAME': settings.SITE_SETTINGS.get('site_name', 'OKDESIGN')
        }
    })


# 404 страница
def page_not_found_view(request, exception=None):
    """
    Кастомная страница 404
    """
    print(f"\n🔍 Страница не найдена: {request.path}")
    try:
        seo_settings = SiteSEO.objects.first()
        return render(request, 'main/404.html', {
            'seo_settings': seo_settings,
            'current_year': datetime.now().year
        }, status=404)
    except:
        return render(request, 'main/404.html', status=404)


# 500 страница
def server_error_view(request):
    """
    Кастомная страница 500
    """
    print(f"\n💥 Внутренняя ошибка сервера: {request.path}")
    try:
        seo_settings = SiteSEO.objects.first()
        return render(request, 'main/500.html', {
            'seo_settings': seo_settings,
            'current_year': datetime.now().year
        }, status=500)
    except:
        return render(request, 'main/500.html', status=500)


# Контекстный процессор для глобальных настроек
def global_context(request):
    """
    Контекстный процессор для глобальных настроек сайта
    """
    try:
        seo_settings = SiteSEO.objects.first()
        
        return {
            'site_settings': settings.SITE_SETTINGS,
            'seo_settings': seo_settings,
            'debug': settings.DEBUG,
            'current_year': datetime.now().year
        }
    except Exception as e:
        print(f"⚠️ Ошибка в контекстном процессе: {e}")
        return {
            'site_settings': settings.SITE_SETTINGS,
            'seo_settings': None,
            'debug': settings.DEBUG,
            'current_year': datetime.now().year
        }