from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from apps.accounts.models import User

class AuthAPITests(APITestCase):
    def test_citizen_registration(self):
        data = {
            "first_name": "John",
            "last_name": "Doe",
            "email": "johndoe@example.com",
            "password": "SecurePassword123!",
            "phone": "+91 9876543210",
            "use_case": "student"
        }
        response = self.client.post("/api/v1/auth/citizen/register/", data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn("tokens", response.data)
        self.assertTrue(User.objects.filter(email="johndoe@example.com").exists())

    def test_enterprise_registration(self):
        data = {
            "first_name": "Corporate",
            "last_name": "Admin",
            "email": "admin@company.com",
            "organization_name": "Tech Corp",
            "password": "EnterprisePassword123!"
        }
        response = self.client.post("/api/v1/auth/enterprise/register/", data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn("tokens", response.data)

    def test_login_and_token_generation(self):
        User.objects.create_user(
            username="loginuser",
            email="login@example.com",
            password="Password123!",
            role=User.Role.CITIZEN
        )
        data = {
            "email": "login@example.com",
            "password": "Password123!"
        }
        response = self.client.post("/api/v1/auth/login/", data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

    def test_invalid_login(self):
        data = {
            "email": "wrong@example.com",
            "password": "wrongpassword"
        }
        response = self.client.post("/api/v1/auth/login/", data)
        self.assertIn(response.status_code, [status.HTTP_400_BAD_REQUEST, status.HTTP_401_UNAUTHORIZED])
