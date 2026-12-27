from datetime import timedelta

from django.utils import timezone
from drf_yasg.utils import swagger_auto_schema
from rest_framework import generics, viewsets
from rest_framework.exceptions import PermissionDenied

from materials.models import Course, Lesson
from materials.pagination import CustomPagination
from materials.permissions import CoursePermission, LessonPermission
from materials.serializers import CourseSerializer, LessonSerializer
from materials.tasks import send_course_update_email


class LessonListCreateAPIView(generics.ListCreateAPIView):
    queryset = Lesson.objects.all()
    serializer_class = LessonSerializer
    permission_classes = [LessonPermission]
    pagination_class = CustomPagination

    @swagger_auto_schema(
        operation_description=(
                "Получение списка уроков. Модератор видит все курсы, "
                "обычный пользователь - уроки своих курсов."
        ),
        responses={
            200: "Список уроков успешно получен",
            401: "Пользователь не авторизован",
            403: "Недостаточно прав",
        },
    )
    def get(self, request, *args, **kwargs):
        return super().get(request,*args, **kwargs)

    @swagger_auto_schema(
        operation_description="Создание нового урока. Урок можно создать только в собственном курсе.",
        responses={
            201: "Урок успешно создан",
            400: "Ошибка валидации данных",
            401: "Пользователь не авторизован",
            403: "Нельзя создать урок в чужом курсе",
        },
    )
    def post(self, request, *args, **kwargs):
        return super().post(request,*args, **kwargs)

    def get_queryset(self):
        user = self.request.user

        if user.groups.filter(name="moderators").exists():
            return Lesson.objects.all()
        return Lesson.objects.filter(course__owner=user)

    def perform_create(self, serializer):
        course = serializer.validated_data["course"]
        if course.owner != self.request.user:
            raise PermissionDenied("Нельзя создать урок в чужом курсе.")

        serializer.save()


class LessonRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Lesson.objects.all()
    serializer_class = LessonSerializer
    permission_classes = [LessonPermission]

    @swagger_auto_schema(
        operation_description="Получение информации о конкретном уроке.",
        responses={
            200: "Информация об уроке успешно получен",
            401: "Пользователь не авторизован",
            403: "Недостаточно прав",
            404: "Урок не найден",
        },
    )
    def get(self, request, *args, **kwargs):
        return super().get(request,*args, **kwargs)

    @swagger_auto_schema(
        operation_description="Полное обновление информации об уроке.",
        responses={
            200: "Урок успешно обновлен",
            400: "Ошибка валидации данных",
            401: "Пользователь не авторизован",
            403: "Недостаточно прав",
            404: "Урок не найден",
        },
    )
    def put(self, request, *args, **kwargs):
        return super().put(request,*args, **kwargs)

    @swagger_auto_schema(
        operation_description="Частичное обновление информации об уроке.",
        responses={
            200: "Урок успешно обновлен",
            400: "Ошибка валидации данных",
            401: "Пользователь не авторизован",
            403: "Недостаточно прав",
            404: "Урок не найден",
        },
    )
    def patch(self, request, *args, **kwargs):
        return super().patch(request,*args, **kwargs)

    @swagger_auto_schema(
        operation_description="Удаление урока.",
        responses={
            204: "Урок успешно удален",
            401: "Пользователь не авторизован",
            403: "Недостаточно прав",
            404: "Урок не найден",
        },
    )
    def delete(self, request, *args, **kwargs):
        return super().delete(request,*args, **kwargs)

    def perform_update(self, serializer):
        lesson = serializer.save()
        course = lesson.course

        if timezone.now() - course.updated_at > timedelta(hours=4):
            send_course_update_email.delay(course.id)


class CourseViewSet(viewsets.ModelViewSet):
    queryset = Course.objects.all()
    serializer_class = CourseSerializer
    permission_classes = [CoursePermission]
    pagination_class = CustomPagination

    @swagger_auto_schema(
        operation_description="Получение списка курсов текущего пользователя. Модератор видит все курсы.",
        responses={
            200: "Список курсов успешно получен",
            401: "Пользователь не авторизован",
        },
    )
    def list(self, request, *args, **kwargs):
        return super().list(request,*args, **kwargs)

    @swagger_auto_schema(
        operation_description="Создание нового курса. Владельцем курса становится текущий пользователь.",
        responses={
            201: "Курс успешно создан",
            400: "Ошибка валидации данных",
            401: "Пользователь не авторизован",
            403: "Недостаточно прав создания курса",
        },
    )
    def create(self, request, *args, **kwargs):
        return super().create(request,*args, **kwargs)

    @swagger_auto_schema(
        operation_description="Получение информации о конкретном курсе.",
        responses={
            200: "Информация о курсе успешно получена",
            404: "Курс не найден",
            401: "Пользователь не авторизован",
        },
    )
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Полное обновление информации о конкретном курсе. Доступно владельцу курса",
        responses={
            200: "Курс успешно обновлен",
            400: "Ошибка валидации данных",
            404: "Курс не найден",
            403: "Недостаточно прав",
            401: "Пользователь не авторизован",
        },
    )
    def update(self, request, *args, **kwargs):
        return super().update(request,*args, **kwargs)

    @swagger_auto_schema(
        operation_description="Частичное обновление информации о курсе. Доступно владельцу курса",
        responses={
            200: "Курс успешно обновлен",
            400: "Ошибка валидации данных",
            404: "Курс не найден",
            403: "Недостаточно прав",
            401: "Пользователь не авторизован",
        },
    )
    def partial_update(self, request, *args, **kwargs):
        return super().partial_update(request, *args, **kwargs)

    @swagger_auto_schema(
        operation_description="Удаление кура. Доступно владельцу курса",
        responses={
            204: "Курс успешно удален",
            404: "Курс не найден",
            403: "Недостаточно прав",
            401: "Пользователь не авторизован",
        },
    )
    def destroy(self, request, *args, **kwargs):
        return super().destroy(request,*args, **kwargs)

    def get_queryset(self):
        user = self.request.user

        if user.groups.filter(name="moderators").exists():
            return Course.objects.all()
        return Course.objects.filter(owner=self.request.user)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    def perform_update(self, serializer):
        course = serializer.save()
        send_course_update_email.delay(course.id)
