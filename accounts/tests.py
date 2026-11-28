from django.core import mail
from django.test import override_settings
from rest_framework.test import APITestCase
from rest_framework import status
from .models import CustomUser, EmailVerification, PasswordReset


@override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
class AccountTests(APITestCase):

    def setUp(self):
        self.user = CustomUser.objects.create_user(
            email="student@example.com",
            username="student_one",
            password="Blue-Sky!8492-Window",
            is_active=True,
            role="student"
        )

    def test_register(self):
        data = {
            "username": "new_student",
            "email": "newstudent@example.com",
            "password": "Green-Cloud!7392-Window",
            "password2": "Green-Cloud!7392-Window"
        }

        response = self.client.post("/accounts/register/", data)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(CustomUser.objects.filter(email=data["email"]).exists())
        self.assertTrue(EmailVerification.objects.filter(user__email=data["email"]).exists())
        self.assertEqual(len(mail.outbox), 1)

    def test_register_passwords_do_not_match(self):
        data = {
            "username": "new_student",
            "email": "newstudent@example.com",
            "password": "Green-Cloud!7392-Window",
            "password2": "Different-Password!7392"
        }

        response = self.client.post("/accounts/register/", data)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_verify_email(self):
        verification = EmailVerification.objects.create(
            user=self.user,
            code="123456"
        )

        self.user.is_active = False
        self.user.save()

        response = self.client.post("/accounts/verify-email/", {
            "email": self.user.email,
            "code": "123456"
        })

        self.user.refresh_from_db()

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(self.user.is_active)
        self.assertFalse(EmailVerification.objects.filter(id=verification.id).exists())

    def test_verify_email_wrong_code(self):
        EmailVerification.objects.create(
            user=self.user,
            code="123456"
        )

        response = self.client.post("/accounts/verify-email/", {
            "email": self.user.email,
            "code": "999999"
        })

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_login(self):
        response = self.client.post("/accounts/login/", {
            "email": self.user.email,
            "password": "Blue-Sky!8492-Window"
        })

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

    def test_logout(self):
        from rest_framework_simplejwt.tokens import RefreshToken

        refresh = RefreshToken.for_user(self.user)

        self.client.force_authenticate(user=self.user)

        response = self.client.post("/accounts/logout/", {
            "refresh": str(refresh)
        })

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_change_password(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.post("/accounts/change-password/", {
            "old_password": "Blue-Sky!8492-Window",
            "new_password": "Different-Cloud!7382",
            "new_password2": "Different-Cloud!7382"
        })

        self.user.refresh_from_db()

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(self.user.check_password("Different-Cloud!7382"))

    def test_change_password_wrong_old_password(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.post("/accounts/change-password/", {
            "old_password": "Wrong-Password!123",
            "new_password": "Different-Cloud!7382",
            "new_password2": "Different-Cloud!7382"
        })

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_password_reset(self):
        response = self.client.post("/accounts/password-reset/", {
            "email": self.user.email
        })

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(PasswordReset.objects.filter(user=self.user).exists())
        self.assertEqual(len(mail.outbox), 1)

    def test_password_reset_confirm(self):
        PasswordReset.objects.create(
            user=self.user,
            code="123456"
        )

        response = self.client.post("/accounts/password-reset-confirm/", {
            "email": self.user.email,
            "code": "123456",
            "new_password": "New-Password!8492-Cloud",
            "new_password2": "New-Password!8492-Cloud"
        })

        self.user.refresh_from_db()

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(self.user.check_password("New-Password!8492-Cloud"))
        self.assertFalse(PasswordReset.objects.filter(user=self.user).exists())
