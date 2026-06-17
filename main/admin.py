from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.contrib import messages
import os

from .models import (
    SiteSEO, Project, ProjectImage
)

@admin.register(SiteSEO)
class SiteSEOAdmin(admin.ModelAdmin):
    list_display = ('company_name', 'phone', 'email', 'updated_at')
    fieldsets = (
        ('Основная информация', {
            'fields': ('company_name', 'phone', 'email', 'address')
        }),
        ('Социальные сети', {
            'fields': ('whatsapp', 'instagram', 'telegram', 'facebook'),
            'classes': ('collapse',)
        }),
        ('SEO настройки', {
            'fields': ('page_title', 'meta_description', 'meta_keywords')
        }),
        ('Open Graph (для соцсетей)', {
            'fields': ('og_title', 'og_description', 'og_image'),
            'classes': ('collapse',)
        }),
    )
    
    def has_add_permission(self, request):
        # Разрешаем только одну запись
        return not SiteSEO.objects.exists()
    
    def has_delete_permission(self, request, obj=None):
        # Запрещаем удаление единственной записи
        return False


class ProjectImageInline(admin.TabularInline):
    """Инлайн для изображений проекта"""
    model = ProjectImage
    extra = 3
    fields = ('image_preview', 'image', 'title', 'description', 'order', 'is_active')
    readonly_fields = ('image_preview',)
    ordering = ('order',)
    verbose_name = "Фото проекта"
    verbose_name_plural = "Фотографии проекта"
    
    def image_preview(self, obj):
        """Превью изображения"""
        if obj.image:
            return format_html(
                '<img src="{}" width="60" height="60" style="object-fit: cover; border-radius: 5px;" />', 
                obj.image.url
            )
        return "Нет изображения"
    image_preview.short_description = "Превью"


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('title', 'location', 'area', 'order', 
                   'is_active', 'is_featured', 'main_image_preview', 
                   'gallery_images_count_display', 'created_at_display')
    list_filter = ('is_active', 'is_featured', 'created_at')
    list_editable = ('order', 'is_active', 'is_featured')
    search_fields = ('title', 'location', 'description')
    list_per_page = 20
    inlines = [ProjectImageInline]
    readonly_fields = ('created_at', 'slug', 'main_image_preview', 'image_preview')
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('title', 'slug', 'location', 'area', 'description', 
                      'main_image', 'image', 'main_image_preview', 'image_preview')
        }),
        ('Настройки отображения', {
            'fields': ('order', 'is_active', 'is_featured')
        }),
    )
    
    def main_image_preview(self, obj):
        """Превью главного изображения"""
        if obj.main_image:
            return format_html(
                '<img src="{}" width="100" height="100" style="object-fit: cover; border-radius: 5px;" />', 
                obj.get_display_image_url()
            )
        return "Нет изображения"
    main_image_preview.short_description = "Превью главного фото"
    
    def image_preview(self, obj):
        """Превью старого изображения (для обратной совместимости)"""
        if obj.image:
            return format_html(
                '<img src="{}" width="100" height="100" style="object-fit: cover; border-radius: 5px;" />', 
                obj.image.url
            )
        return "Нет изображения"
    image_preview.short_description = "Превью старого фото"
    
    def gallery_images_count_display(self, obj):
        """Количество изображений в галерее"""
        count = obj.gallery_images_count()
        return format_html(
            '<a href="{}?project__id__exact={}">{}</a>', 
            reverse('admin:main_projectimage_changelist'), 
            obj.id,
            f"{count} фото"
        )
    gallery_images_count_display.short_description = "Фото в проекте"
    
    def created_at_display(self, obj):
        return obj.created_at.strftime('%d.%m.%Y')
    created_at_display.short_description = "Дата создания"
    
    def save_model(self, request, obj, form, change):
        """Автоматическое сохранение и копирование main_image в image"""
        # Копируем main_image в image если image пустое
        if obj.main_image and not obj.image:
            obj.image = obj.main_image
        super().save_model(request, obj, form, change)
    
    def response_add(self, request, obj, post_url_continue=None):
        """После добавления проекта показываем сообщение"""
        messages.success(request, f'Проект "{obj.title}" успешно создан! Теперь вы можете добавить фотографии в галерею.')
        return super().response_add(request, obj, post_url_continue)


@admin.register(ProjectImage)
class ProjectImageAdmin(admin.ModelAdmin):
    list_display = ('project', 'image_preview', 'title', 'order', 'is_active', 'uploaded_at_display')
    list_filter = ('project', 'is_active', 'uploaded_at')
    list_editable = ('order', 'is_active', 'title')
    search_fields = ('project__title', 'title', 'description')
    list_per_page = 20
    raw_id_fields = ('project',)
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('project', 'image', 'image_preview', 'title', 'description')
        }),
        ('Настройки', {
            'fields': ('order', 'is_active')
        }),
    )
    
    readonly_fields = ('image_preview',)
    
    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" width="80" height="80" style="object-fit: cover; border-radius: 5px;" />', 
                obj.image.url
            )
        return "Нет изображения"
    image_preview.short_description = "Изображение"
    
    def uploaded_at_display(self, obj):
        return obj.uploaded_at.strftime('%d.%m.%Y %H:%M')
    uploaded_at_display.short_description = "Дата загрузки"
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('project')
    
    def save_model(self, request, obj, form, change):
        """Автоматическое присвоение названия изображению"""
        if not obj.title and obj.image:
            # Берем имя файла без расширения как название
            filename = os.path.splitext(os.path.basename(obj.image.name))[0]
            obj.title = filename.replace('_', ' ').title()
        super().save_model(request, obj, form, change)
    
    actions = ['activate_images', 'deactivate_images']
    
    def activate_images(self, request, queryset):
        updated = queryset.update(is_active=True)
        self.message_user(request, f'{updated} изображений активировано')
    activate_images.short_description = "Активировать выбранные изображения"
    
    def deactivate_images(self, request, queryset):
        updated = queryset.update(is_active=False)
        self.message_user(request, f'{updated} изображений деактивировано')
    deactivate_images.short_description = "Деактивировать выбранные изображения"


# Настройки админки
admin.site.site_header = "🚀 OKDESIGN - Панель управления"
admin.site.site_title = "OKDESIGN Admin"
admin.site.index_title = "📊 Управление проектами и SEO"