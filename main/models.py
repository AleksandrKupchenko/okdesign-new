from django.db import models
from django.utils import timezone
from django.core.exceptions import ValidationError
from django.utils.text import slugify
from django.urls import reverse

class SiteSEO(models.Model):
    """SEO настройки для одностраничного сайта"""
    
    page_title = models.CharField(
        max_length=200, 
        default='OKDESIGN - Студия дизайна интерьера', 
        verbose_name="Title страницы",
        help_text="Мета-тег title (до 70 символов рекомендуется)"
    )
    
    meta_description = models.TextField(
        default='OKDESIGN - профессиональная студия дизайна интерьера. Создаем современные и функциональные пространства. Опыт 8 лет, более 100 реализованных проектов.',
        verbose_name="Meta Description",
        help_text="Мета-описание для поисковых систем (до 160 символов)"
    )
    
    meta_keywords = models.TextField(
        default='дизайн интерьера, ремонт, студия дизайна, квартира, офис, дизайн проект, Казахстан, Караганда, Астана',
        verbose_name="Ключевые слова",
        help_text="Ключевые слова через запятую"
    )
    
    og_title = models.CharField(
        max_length=200, 
        blank=True, 
        verbose_name="OG Title",
        help_text="Заголовок для соцсетей (Facebook, VK)"
    )
    
    og_description = models.TextField(
        blank=True, 
        verbose_name="OG Description",
        help_text="Описание для соцсетей"
    )
    
    og_image = models.ImageField(
        upload_to='seo/', 
        blank=True, 
        null=True,
        verbose_name="OG Image",
        help_text="Изображение для соцсетей (1200x630px)"
    )
    
    # Контактная информация для SEO
    company_name = models.CharField(
        max_length=200, 
        default='OKDESIGN', 
        verbose_name="Название компании"
    )
    
    phone = models.CharField(
        max_length=20, 
        default='+7 (777) 123-45-67', 
        verbose_name="Телефон",
        help_text="Формат: +7 (777) 123-45-67"
    )
    
    email = models.EmailField(
        default='info@okdesign.kz', 
        verbose_name="Email"
    )
    
    address = models.TextField(
        default='Казахстан, г. Караганда', 
        verbose_name="Адрес"
    )
    
    whatsapp = models.CharField(
        max_length=20,
        blank=True,
        verbose_name="WhatsApp номер",
        help_text="Номер для WhatsApp (без +)"
    )
    
    instagram = models.URLField(
        blank=True,
        verbose_name="Instagram ссылка"
    )
    
    telegram = models.URLField(
        blank=True,
        verbose_name="Telegram ссылка"
    )
    
    facebook = models.URLField(
        blank=True,
        verbose_name="Facebook ссылка"
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Дата обновления"
    )
    
    def save(self, *args, **kwargs):
        """Разрешаем только одну запись SEO настроек"""
        if SiteSEO.objects.exists() and not self.pk:
            raise ValidationError('Может быть только одна запись SEO настроек')
        
        if not self.pk:
            self.pk = 1
        
        # Автоматически заполняем OG поля, если они пустые
        if not self.og_title and self.page_title:
            self.og_title = self.page_title
        if not self.og_description and self.meta_description:
            self.og_description = self.meta_description[:200]
        
        super().save(*args, **kwargs)
    
    def clean(self):
        """Валидация данных"""
        if self.phone and not any(char.isdigit() for char in self.phone.replace('+', '')):
            raise ValidationError({'phone': 'Введите корректный номер телефона'})
    
    def __str__(self):
        return "SEO настройки сайта"
    
    class Meta:
        verbose_name = "SEO настройки"
        verbose_name_plural = "SEO настройки"


class Project(models.Model):
    """Проекты для портфолио"""
    
    title = models.CharField(
        max_length=200, 
        verbose_name="Название проекта",
        help_text="Название проекта для отображения на сайте"
    )
    
    slug = models.SlugField(
        max_length=200,
        blank=True,
        unique=True,
        verbose_name="URL адрес",
        help_text="Автоматически генерируется из названия"
    )
    
    location = models.CharField(
        max_length=100, 
        verbose_name="Город",
        help_text="Например: Караганда, Астана"
    )
    
    area = models.IntegerField(
        verbose_name="Площадь (м²)",
        help_text="Площадь проекта в квадратных метрах"
    )
    
    description = models.TextField(
        verbose_name="Описание проекта",
        help_text="Подробное описание проекта"
    )
    
    # ДОБАВЛЕННО: Главное изображение проекта
    main_image = models.ImageField(
        upload_to='projects/main/%Y/%m/', 
        verbose_name="Главное фото проекта",
        help_text="Основное фото проекта для обложки (рекомендуемый размер: 1200x800px)"
    )
    
    # ДОБАВЛЕНО ОБРАТНО для совместимости: старое поле изображения
    image = models.ImageField(
        upload_to='projects/', 
        blank=True,
        null=True,
        verbose_name="Изображение проекта (старое, для совместимости)",
        help_text="Старое поле для обратной совместимости"
    )
    
    order = models.IntegerField(
        default=0, 
        verbose_name="Порядок сортировки",
        help_text="Чем меньше число, тем выше проект в списке"
    )
    
    is_active = models.BooleanField(
        default=True, 
        verbose_name="Активно",
        help_text="Показывать проект на сайте"
    )
    
    is_featured = models.BooleanField(
        default=False,
        verbose_name="Избранный проект",
        help_text="Показывать проект в блоке избранных на главной странице"
    )
    
    created_at = models.DateTimeField(
        default=timezone.now, 
        verbose_name="Дата создания"
    )
    
    def save(self, *args, **kwargs):
        """Автоматическая генерация slug и совместимость с image"""
        if not self.slug and self.title:
            base_slug = slugify(self.title)
            slug = base_slug
            counter = 1
            while Project.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
        
        # Для обратной совместимости: копируем main_image в image если image пустое
        if self.main_image and not self.image:
            self.image = self.main_image
        
        super().save(*args, **kwargs)
    
    def get_absolute_url(self):
        """Получение абсолютного URL для проекта"""
        return reverse('project_detail', kwargs={'slug': self.slug})
    
    # ВАЖНО: Методы для совместимости со старыми шаблонами
    def get_display_image_url(self):
        """Получить URL главного изображения (для совместимости)"""
        if self.main_image:
            return self.main_image.url
        if self.image:
            return self.image.url
        return None
    
    def get_gallery_images(self):
        """Получить изображения галереи"""
        return ProjectImage.objects.filter(project=self, is_active=True).order_by('order')
    
    def gallery_images_count(self):
        """Количество изображений в галерее"""
        return ProjectImage.objects.filter(project=self, is_active=True).count()
    
    def __str__(self):
        return f"{self.title} ({self.area} м², {self.location})"
    
    class Meta:
        verbose_name = "Проект"
        verbose_name_plural = "Проекты"
        ordering = ['order', '-created_at']
        indexes = [
            models.Index(fields=['is_active', 'order']),
            models.Index(fields=['is_featured', 'is_active']),
        ]


class ProjectImage(models.Model):
    """Изображения для галереи проекта"""
    
    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name='gallery_images',
        verbose_name="Проект"
    )
    
    image = models.ImageField(
        upload_to='projects/gallery/%Y/%m/',
        verbose_name="Изображение",
        help_text="Фото для галереи проекта"
    )
    
    title = models.CharField(
        max_length=200,
        blank=True,
        verbose_name="Название",
        help_text="Необязательно: название фото"
    )
    
    description = models.TextField(
        blank=True,
        verbose_name="Описание",
        help_text="Необязательно: описание фото"
    )
    
    order = models.IntegerField(
        default=0,
        verbose_name="Порядок",
        help_text="Чем меньше число, тем выше в галерее"
    )
    
    is_active = models.BooleanField(
        default=True,
        verbose_name="Активно"
    )
    
    uploaded_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата загрузки"
    )
    
    def __str__(self):
        if self.title:
            return f"{self.title} ({self.project.title})"
        return f"Изображение для {self.project.title}"
    
    class Meta:
        verbose_name = "Изображение проекта"
        verbose_name_plural = "Изображения проектов"
        ordering = ['order', '-uploaded_at']


class Application(models.Model):
    """Заявки на дизайн-проект"""
    
    STATUS_CHOICES = [
        ('new', 'Новая'),
        ('contacted', 'Связались'),
        ('in_progress', 'В работе'),
        ('completed', 'Завершена'),
        ('rejected', 'Отклонена'),
    ]
    
    OBJECT_TYPE_CHOICES = [
        ('apartment', 'Квартира'),
        ('house', 'Дом'),
        ('commercial', 'Коммерческое помещение'),
    ]
    
    PROPERTY_TYPE_CHOICES = [
        ('new', 'Новостройка'),
        ('secondary', 'Вторичное помещение'),
    ]
    
    SOURCE_CHOICES = [
        ('website', 'Сайт'),
        ('phone', 'Телефон'),
        ('whatsapp', 'WhatsApp'),
        ('instagram', 'Instagram'),
        ('telegram', 'Telegram'),
        ('email', 'Email'),
        ('multi_step_form', 'Многошаговая форма'),
    ]
    
    name = models.CharField(
        max_length=100,
        verbose_name="Имя клиента"
    )
    
    phone = models.CharField(
        max_length=20,
        verbose_name="Телефон"
    )
    
    email = models.EmailField(
        blank=True,
        null=True,
        verbose_name="Email"
    )
    
    object_type = models.CharField(
        max_length=20,
        choices=OBJECT_TYPE_CHOICES,
        blank=True,
        verbose_name="Тип объекта"
    )
    
    property_type = models.CharField(
        max_length=20,
        choices=PROPERTY_TYPE_CHOICES,
        blank=True,
        verbose_name="Тип недвижимости"
    )
    
    area = models.IntegerField(
        blank=True,
        null=True,
        verbose_name="Площадь (м²)"
    )
    
    city = models.CharField(
        max_length=100,
        blank=True,
        verbose_name="Город"
    )
    
    other_city = models.CharField(
        max_length=100,
        blank=True,
        verbose_name="Другой город"
    )
    
    comment = models.TextField(
        blank=True,
        verbose_name="Комментарий клиента"
    )
    
    source = models.CharField(
        max_length=20,
        default='website',
        choices=SOURCE_CHOICES,
        verbose_name="Источник"
    )
    
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='new',
        verbose_name="Статус"
    )
    
    email_sent = models.BooleanField(
        default=False,
        verbose_name="Email отправлен"
    )
    
    email_sent_at = models.DateTimeField(
        blank=True,
        null=True,
        verbose_name="Дата отправки email"
    )
    
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата создания"
    )
    
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Дата обновления"
    )
    
    def get_city_display(self):
        """Получить отображаемое название города"""
        if self.city == 'Другой город' and self.other_city:
            return self.other_city
        return self.city
    
    def __str__(self):
        return f"{self.name} - {self.phone} ({self.get_status_display()})"
    
    class Meta:
        verbose_name = "Заявка"
        verbose_name_plural = "Заявки"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status', 'created_at']),
            models.Index(fields=['email_sent', 'created_at']),
        ]