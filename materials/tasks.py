from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail

from users.models import Subscription


@shared_task
def test_task():
    return "Celery работает!"

@shared_task
def send_course_update_email(course_id):
    subscriptions = Subscription.objects.filter(course_id=course_id)
    for subscription in subscriptions:
        send_mail(
            subject="Обновление курса",
            message="В курсе, на который вы подписаны, появились обновления.",
            from_email=settings.EMAIL_HOST_USER,
            recipient_list=[subscription.user.email],
            fail_silently=False,
        )
