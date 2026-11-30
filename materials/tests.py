from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from rest_framework.test import APITestCase

from materials.models import Course, Lesson
from users.models import Subscription

User = get_user_model()

class MaterialsAPITestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="test@example.com",
            password="testpass123",
        )
        self.client.force_authenticate(user=self.user)

        self.course = Course.objects.create(
            name="Тестовый курс",
            owner=self.user,
        )

        self.lesson = Lesson.objects.create(
            name="Тестовый урок",
            course=self.course,
            link="https://www.youtube.com/watch?v=test123",
        )
        self.other_user = User.objects.create_user(
            email="other@example.com",
            password="testpass123",
        )
        self.moderator = User.objects.create_user(
            email="moderator@example.com",
            password="testpass123",
        )
        moderators_group, created = Group.objects.get_or_create(name="moderators")
        self.moderator.groups.add(moderators_group)

    def test_get_lesson(self):
         response = self.client.get("/api/lessons/")

         self.assertEqual(response.status_code, 200)
         self.assertEqual(response.data["count"], 1)
         self.assertEqual(response.data["results"][0]["name"], "Тестовый урок",)

    def test_create_lesson(self):
        data = {
            "name": "Новый урок",
            "course": self.course.id,
            "link": "https://www.youtube.com/watch?v=test123",
        }

        response = self.client.post("/api/lessons/", data)
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Lesson.objects.count(), 2)

    def test_update_lesson(self):
        data = {
            "name": "Обновленный урок",
            "course": self.course.id,
            "link": "https://www.youtube.com/watch?v=updated123",
        }

        response = self.client.patch(f"/api/lessons/{self.lesson.id}/", data,)
        self.assertEqual(response.status_code, 200)

        self.lesson.refresh_from_db()
        self.assertEqual(self.lesson.name, "Обновленный урок")

    def test_delete_lesson(self):

        response = self.client.delete(f"/api/lessons/{self.lesson.id}/")

        self.assertEqual(response.status_code, 204)
        self.assertEqual(Lesson.objects.count(), 0)

    def test_is_subscribed(self):
        Subscription.objects.create(user=self.user, course=self.course, )

        response = self.client.get("/api/courses/")

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data["results"][0]["is_subscribed"])

    def test_is_not_subscribed(self):
        response = self.client.get("/api/courses/")

        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.data["results"][0]["is_subscribed"])

    def test_update_foreign_lesson(self):
        data = {
            "name": "Чужой урок",
            "course": self.course.id,
            "link": "https://www.youtube.com/watch?v=test123",
        }
        self.client.force_authenticate(user=self.other_user)

        response = self.client.patch(f"/api/lessons/{self.lesson.id}/", data, )
        self.assertEqual(response.status_code, 403)

    def test_moderator_update_lesson(self):
        data = {
            "name": "Урок изменен модератором",
            "course": self.course.id,
            "link": "https://www.youtube.com/watch?v=test123",
        }
        self.client.force_authenticate(user=self.moderator)
        response = self.client.patch(f"/api/lessons/{self.lesson.id}/", data,)
        self.assertEqual(response.status_code, 200)

        self.lesson.refresh_from_db()
        self.assertEqual(self.lesson.name, "Урок изменен модератором")

    def test_moderator_cannot_delete_lesson(self):
        self.client.force_authenticate(user=self.moderator)

        response = self.client.delete(f"/api/lessons/{self.lesson.id}/")

        self.assertEqual(response.status_code, 403)
        self.assertTrue(Lesson.objects.filter(id=self.lesson.id).exists())

    def test_moderator_cannot_create_lesson(self):
        self.client.force_authenticate(user=self.moderator)

        data = {
            "name": "Новый урок",
            "course": self.course.id,
            "link": "https://www.youtube.com/watch?v=new123",
        }
        response = self.client.post("/api/lessons/", data)
        self.assertEqual(response.status_code, 403)
        self.assertEqual(Lesson.objects.count(), 1)
