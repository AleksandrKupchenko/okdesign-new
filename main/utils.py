# main/utils.py
import logging
from django.core.mail import send_mail
from django.conf import settings

logger = logging.getLogger(__name__)

def send_application_email_backend(application):
    """
    Отправляет email уведомление о заявке
    """
    try:
        email_subject = f'Новая заявка: {application.name} - {application.get_object_type_display()}'
        email_body = f"""
        Новая заявка с сайта OKDESIGN:
        
        Имя: {application.name}
        Телефон: {application.phone}
        Email: {application.email or 'Не указан'}
        Тип объекта: {application.get_object_type_display()}
        Тип недвижимости: {application.get_property_type_display()}
        Площадь: {application.area or 'Не указана'}
        Город: {application.get_city_display()}
        
        Комментарий:
        {application.comment or 'Нет комментария'}
        
        Источник: {application.get_source_display()}
        Статус: {application.get_status_display()}
        """
        
        send_mail(
            subject=email_subject,
            message=email_body,
            from_email=settings.EMAIL_HOST_USER,
            recipient_list=[settings.RECEIVER_EMAIL],
            fail_silently=False,
        )
        
        application.email_sent = True
        application.save()
        
        return True
        
    except Exception as e:
        logger.error(f"Ошибка отправки email для заявки {application.id}: {str(e)}")
        return False