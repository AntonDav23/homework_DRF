from django.conf import settings
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from phonenumber_field.modelfields import PhoneNumberField

from materials.models import Course, Lesson


class UserManager(BaseUserManager):
    def create_user(self, email, password=None):
        email = self.normalize_email(email)
        user = self.model(email=email)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None):
        user = self.create_user(email, password)
        user.is_staff = True
        user.is_superuser = True
        user.is_active = True

        if user.is_staff is not True:
            raise ValueError("Суперпользователь должен иметь is_staff=True")
        if user.is_superuser is not True:
            raise ValueError("Суперпользователь должен иметь user.is_superuser=True")

        user.save(using=self._db)
        return user


class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(
        unique=True,
        verbose_name="Электронная почта",
        help_text="Укажите действующий адрес электронной почты",
    )

    phone = PhoneNumberField(
        verbose_name="Телефон",
        help_text="Укажите контактный номер телефона",
        blank=True,
        null=True,
    )

    city = models.CharField(
        max_length=100,
        verbose_name="Город",
        help_text="Укажите город проживания",
        blank=True,
    )

    avatar = models.ImageField(
        upload_to="users/avatars/",
        verbose_name="Аватар",
        help_text="Загрузите изображение профиля",
        blank=True,
        null=True,
    )

    is_active = models.BooleanField(
        default=True,
        verbose_name="Активный пользователь",
    )

    is_staff = models.BooleanField(
        default=False,
        verbose_name="Персонал",
    )

    date_joined = models.DateTimeField(
        auto_now_add=True,
        verbose_name = "Дата регистрации",
    )

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []


    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"


class Payment(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        verbose_name="Пользователь",
    )

    payment_date = models.DateField(
        verbose_name="Дата оплаты"
    )

    course = models.ForeignKey(
        Course,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        verbose_name="Оплаченный курс",
    )
    lesson = models.ForeignKey(
        Lesson,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        verbose_name="Оплаченный урок",
    )

    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Сумма оплаты",
    )

    PAYMENT_METHOD_CHOICES = [
        ("cash", "Наличные"),
        ("transfer", "Перевод на счет"),
        ("stripe", "Stripe"),
    ]

    payment_method = models.CharField(
        max_length=10,
        choices=PAYMENT_METHOD_CHOICES,
        verbose_name="Способ оплаты",
    )

    stripe_product_id = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name="ID продукта Stripe",
    )

    stripe_price_id = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name="ID цены Stripe",
    )

    stripe_session_id = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name="ID сессии Stripe",
    )

    payment_url = models.URLField(
        max_length=500,
        blank=True,
        null=True,
        verbose_name="Ссылка на оплату",
    )

class Subscription(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        verbose_name="Пользователь",
    )

    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        verbose_name="Курс",
    )

    class Meta:
        verbose_name = "Подписка"
        verbose_name_plural = "Подписки"
        unique_together = ("user", "course")

    def __str__(self):
        return f"{self.user} - {self.course}"
