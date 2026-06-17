"""
Django settings for okdesign_site project.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Загружаем переменные окружения из .env файла
load_dotenv()

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# Quick-start development settings - unsuitable for production
# See https://docs.djangoproject.com/en/4.2/howto/deployment/checklist/

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = os.getenv('DJANGO_SECRET_KEY', 'django-insecure-your-secret-key-here')

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = os.getenv('DEBUG', 'True') == 'True'

ALLOWED_HOSTS = os.getenv('ALLOWED_HOSTS', 'localhost,127.0.0.1').split(',')

# Настройки Gmail для отправки заявок
GMAIL_USER = os.getenv('GMAIL_USER', 'olyakupchenko05082003@gmail.com')
GMAIL_APP_PASSWORD = os.getenv('GMAIL_APP_PASSWORD', '')
# Глобальная переменная для использования в views
RECEIVER_EMAIL = os.getenv('RECEIVER_EMAIL', 'olyakupchenko05082003@gmail.com')

# Проверка настроек Gmail при запуске
print("\n" + "="*80)
print("🚀 ЗАГРУЗКА НАСТРОЕК DJANGO OKDESIGN")
print("="*80)
print(f"📁 Базовая директория: {BASE_DIR}")
print(f"🐛 Режим отладки: {DEBUG}")
print(f"🌐 Разрешенные хосты: {ALLOWED_HOSTS}")
print(f"📧 Email пользователь: {GMAIL_USER}")
print(f"🔑 Email пароль: {'УСТАНОВЛЕН' if GMAIL_APP_PASSWORD else 'НЕ УСТАНОВЛЕН'}")
print(f"📨 Email получатель: {RECEIVER_EMAIL}")
print("="*80 + "\n")

# Application definition
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    
    # Сторонние приложения
    'django.contrib.sitemaps',
    'corsheaders',  # Для CORS
    
    # Наши приложения
    'main',
]

# Добавляем debug_toolbar только в режиме DEBUG
if DEBUG:
    INSTALLED_APPS.insert(0, 'debug_toolbar')

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'corsheaders.middleware.CorsMiddleware',  # CORS middleware
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'django.middleware.locale.LocaleMiddleware',
]

# Добавляем debug_toolbar middleware только в режиме DEBUG
if DEBUG:
    MIDDLEWARE.insert(0, 'debug_toolbar.middleware.DebugToolbarMiddleware')

ROOT_URLCONF = 'okdesign_site.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [os.path.join(BASE_DIR, 'templates')],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'main.context_processors.global_context',  # Наш контекстный процессор
            ],
        },
    },
]

WSGI_APPLICATION = 'okdesign_site.wsgi.application'

# Database
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
        'OPTIONS': {
            'min_length': 8,
        }
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

# Internationalization
LANGUAGE_CODE = 'ru-ru'
TIME_ZONE = 'Asia/Almaty'
USE_I18N = True
USE_TZ = True

# Static files (CSS, JavaScript, Images)
STATIC_URL = 'static/'
STATICFILES_DIRS = [os.path.join(BASE_DIR, 'static')]
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')

# Media files
MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')

# Default primary key field type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Настройки безопасности
if not DEBUG:
    SECURE_BROWSER_XSS_FILTER = True
    SECURE_CONTENT_TYPE_NOSNIFF = True
    X_FRAME_OPTIONS = 'DENY'
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = 31536000  # 1 год
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True

# CORS настройки для разработки
if DEBUG:
    CORS_ALLOW_ALL_ORIGINS = True
    CSRF_TRUSTED_ORIGINS = [
        "http://localhost:8000",
        "http://127.0.0.1:8000",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]
else:
    CORS_ALLOWED_ORIGINS = [
        "https://okdesign.kz",
        "http://okdesign.kz",
    ]
    CSRF_TRUSTED_ORIGINS = [
        "https://okdesign.kz",
        "http://okdesign.kz",
    ]

# Настройки сессии
SESSION_COOKIE_AGE = 1209600  # 2 недели
SESSION_SAVE_EVERY_REQUEST = True
SESSION_EXPIRE_AT_BROWSER_CLOSE = False

# Настройки кэширования
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.dummy.DummyCache',
    }
}

# Настройки логирования
LOGGING_DIR = os.path.join(BASE_DIR, 'logs')
os.makedirs(LOGGING_DIR, exist_ok=True)

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {message}',
            'style': '{',
        },
        'simple': {
            'format': '{levelname} {message}',
            'style': '{',
        },
        'detailed': {
            'format': '{asctime} | {levelname} | {name} | {message}',
            'style': '{',
        },
    },
    'handlers': {
        'file': {
            'level': 'INFO',
            'class': 'logging.FileHandler',
            'filename': os.path.join(LOGGING_DIR, 'django.log'),
            'formatter': 'verbose',
        },
        'email_log': {
            'level': 'INFO',
            'class': 'logging.FileHandler',
            'filename': os.path.join(LOGGING_DIR, 'email.log'),
            'formatter': 'detailed',
        },
        'console': {
            'level': 'DEBUG' if DEBUG else 'INFO',
            'class': 'logging.StreamHandler',
            'formatter': 'simple',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['file', 'console'],
            'level': 'INFO',
            'propagate': True,
        },
        'main': {
            'handlers': ['file', 'console', 'email_log'],
            'level': 'DEBUG',
            'propagate': False,
        },
    },
}

# Настройки email (для Gmail)
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_USE_SSL = False
EMAIL_HOST_USER = GMAIL_USER
EMAIL_HOST_PASSWORD = GMAIL_APP_PASSWORD
DEFAULT_FROM_EMAIL = f'OKDESIGN <{GMAIL_USER}>'
SERVER_EMAIL = GMAIL_USER

# Проверка email настроек при запуске
print("\n" + "="*80)
print("📧 ПРОВЕРКА НАСТРОЕК EMAIL")
print("="*80)
print(f"📮 EMAIL_BACKEND: {EMAIL_BACKEND}")
print(f"🌐 EMAIL_HOST: {EMAIL_HOST}")
print(f"🔢 EMAIL_PORT: {EMAIL_PORT}")
print(f"🔐 EMAIL_USE_TLS: {EMAIL_USE_TLS}")
print(f"🔏 EMAIL_USE_SSL: {EMAIL_USE_SSL}")
print(f"👤 EMAIL_HOST_USER: {EMAIL_HOST_USER}")
print(f"🔑 EMAIL_HOST_PASSWORD: {'***УСТАНОВЛЕН***' if EMAIL_HOST_PASSWORD else '❌ НЕ УСТАНОВЛЕН'}")
print(f"📨 DEFAULT_FROM_EMAIL: {DEFAULT_FROM_EMAIL}")
print(f"📨 RECEIVER_EMAIL: {RECEIVER_EMAIL}")

if not EMAIL_HOST_PASSWORD:
    print("\n⚠️  ВНИМАНИЕ: GMAIL_APP_PASSWORD не настроен!")
    print("   Убедитесь, что в файле .env в корне проекта есть строка:")
    print(f"   GMAIL_APP_PASSWORD=ваш_пароль_приложения (БЕЗ КАВЫЧЕК!)")
else:
    print("\n✅ Настройки email загружены успешно!")

print("="*80 + "\n")

# Настройки для приложений
APPLICATION_SETTINGS = {
    'auto_response_enabled': True,
    'notification_email': RECEIVER_EMAIL,
    'admin_notification': True,
    'max_file_size': 5 * 1024 * 1024,
    'allowed_extensions': ['.jpg', '.jpeg', '.png', '.pdf', '.doc', '.docx'],
}

# Настройки сайта
SITE_SETTINGS = {
    'site_name': 'OKDESIGN',
    'site_description': 'Студия дизайна интерьера',
    'site_url': 'https://okdesign.kz',
    'support_email': 'info@okdesign.kz',
    'support_phone': '+7 (777) 123-45-67',
    'default_meta_keywords': 'дизайн интерьера, ремонт, студия дизайна, квартира, офис, дизайн проект, Казахстан, Караганда, Астана',
    'default_meta_description': 'OKDESIGN - профессиональная студия дизайна интерьера. Создаем современные и функциональные пространства. Опыт 8 лет, более 100 реализованных проектов.',
}

# Настройки Django Debug Toolbar
if DEBUG:
    INTERNAL_IPS = [
        '127.0.0.1',
        'localhost',
    ]
    
    DEBUG_TOOLBAR_PANELS = [
        'debug_toolbar.panels.history.HistoryPanel',
        'debug_toolbar.panels.versions.VersionsPanel',
        'debug_toolbar.panels.timer.TimerPanel',
        'debug_toolbar.panels.settings.SettingsPanel',
        'debug_toolbar.panels.headers.HeadersPanel',
        'debug_toolbar.panels.request.RequestPanel',
        'debug_toolbar.panels.sql.SQLPanel',
        'debug_toolbar.panels.staticfiles.StaticFilesPanel',
        'debug_toolbar.panels.templates.TemplatesPanel',
        'debug_toolbar.panels.cache.CachePanel',
        'debug_toolbar.panels.signals.SignalsPanel',
        'debug_toolbar.panels.redirects.RedirectsPanel',
        'debug_toolbar.panels.profiling.ProfilingPanel',
    ]
    
    DEBUG_TOOLBAR_CONFIG = {
        'SHOW_TOOLBAR_CALLBACK': lambda request: DEBUG,
        'RESULTS_STORE_SIZE': 100,
        'SHOW_COLLAPSED': True,
        'RENDER_PANELS': True,
    }

# Проверка обязательных настроек
REQUIRED_ENV_VARS = ['GMAIL_APP_PASSWORD']

if DEBUG:
    missing_vars = []
    for var in REQUIRED_ENV_VARS:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print(f"\n❌ ОШИБКА: Отсутствуют переменные окружения: {', '.join(missing_vars)}")
        print("   Создайте файл .env в корне проекта с содержимым:")
        print("   ="*40)
        print("   GMAIL_APP_PASSWORD=ваш_пароль_приложения_из_gmail")
        print("   GMAIL_USER=olyakupchenko05082003@gmail.com")
        print("   RECEIVER_EMAIL=olyakupchenko05082003@gmail.com")
        print("   ="*40)
        print("   Убедитесь, что пароль БЕЗ кавычек!")
    else:
        print(f"\n✅ Все необходимые переменные окружения установлены")