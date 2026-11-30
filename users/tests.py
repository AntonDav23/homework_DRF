from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from materials.models import Course
from users.models import Subscription


User = get_user_model()

class SubscriptionAPITestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="subscriber@example.com",
            password="testpass123",
        )
        self.course = Course.objects.create(
            name="Тестовый курс",
            owner=self.user,
        )
        self.client.force_authenticate(user=self.user)

    def test_create_subscription(self):
        response = self.client.post(f"/api/users/subscription/{self.course.id}/")

        self.assertEqual(response.status_code, 201)
        self.assertEqual(Subscription.objects.count(), 1)
        self.assertTrue(Subscription.objects.filter(user=self.user, course=self.course,).exists())

    def test_repeat_subscription(self):
        self.client.post(f"/api/users/subscription/{self.course.id}/")

        response = self.client.post(f"/api/users/subscription/{self.course.id}/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Subscription.objects.count(), 1)

    def test_delete_subscription(self):
        Subscription.objects.create(user=self.user, course=self.course,)

        response = self.client.delete(f"/api/users/subscription/{self.course.id}/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Subscription.objects.count(), 0)

    def test_get_user_list(self):
        response = self.client.get("/api/users/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)

    def test_create_user_list(self):
        data = {
            "email": "newuser@example.com",
            "password": "testpass123",
        }
        response = self.client.post("/api/users/", data)
        self.assertEqual(response.status_code, 201)
        self.assertTrue(User.objects.filter(email="newuser@example.com").exists())

    def test_get_user_detail(self):
        response = self.client.get(f"/api/users/{self.user.id}/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["email"], self.user.email)

    def test_update_user(self):
        data = {
            "email": "updated@example.com",
        }
        response = self.client.patch(f"/api/users/{self.user.id}/", data,)

        self.assertEqual(response.status_code, 200)
        self.user.refresh_from_db()
        self.assertEqual(self.user.email, "updated@example.com")

    def test_delete_user(self):

        response = self.client.delete(f"/api/users/{self.user.id}/")

        self.assertEqual(response.status_code, 204)
        self.assertFalse(User.objects.filter(id=self.user.id).exists())
