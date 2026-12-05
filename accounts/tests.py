from django.contrib.auth.models import User
from django.core import mail
from django.test import TestCase
from django.urls import reverse


class AccountFlowTests(TestCase):
    def registration_data(self, **overrides):
        data = {
            "first_name": "Ada", "last_name": "Lovelace", "email": "ada@example.com",
            "username": "ada", "password1": "Strong-Passphrase-482!",
            "password2": "Strong-Passphrase-482!",
        }
        data.update(overrides)
        return data

    def test_registration_creates_user_and_signs_in(self):
        response = self.client.post(reverse("accounts:register"), self.registration_data())
        self.assertRedirects(response, reverse("todolistapp:index"))
        user = User.objects.get(username="ada")
        self.assertEqual(user.email, "ada@example.com")
        self.assertEqual(user.first_name, "Ada")
        self.assertTrue(user.check_password("Strong-Passphrase-482!"))
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.pk)

    def test_registration_rejects_invalid_password_and_duplicate_username(self):
        response = self.client.post(reverse("accounts:register"), self.registration_data(password2="different"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(User.objects.count(), 0)
        User.objects.create_user("ada", "old@example.com", "Another-Passphrase-123!")
        response = self.client.post(reverse("accounts:register"), self.registration_data())
        self.assertContains(response, "already exists")
        self.assertEqual(User.objects.count(), 1)

    def test_registration_rejects_duplicate_email_case_insensitively(self):
        User.objects.create_user("other", "ADA@example.com", "Another-Passphrase-123!")
        response = self.client.post(reverse("accounts:register"), self.registration_data())
        self.assertContains(response, "email already exists")
        self.assertEqual(User.objects.count(), 1)

    def test_signin_failure_and_post_logout(self):
        User.objects.create_user("ada", "ada@example.com", "Strong-Passphrase-482!")
        login_url = reverse("accounts:signin")
        response = self.client.post(login_url, {"username": "ada", "password": "wrong"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "correct username and password")
        self.assertNotIn("_auth_user_id", self.client.session)
        response = self.client.post(login_url, {"username": "ada", "password": "Strong-Passphrase-482!"})
        self.assertRedirects(response, reverse("todolistapp:index"))
        logout_url = reverse("accounts:logout")
        self.assertEqual(self.client.get(logout_url).status_code, 405)
        self.assertRedirects(self.client.post(logout_url), login_url)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_password_reset_sends_link_and_changes_password(self):
        user = User.objects.create_user("ada", "ada@example.com", "Strong-Passphrase-482!")
        response = self.client.post(reverse("accounts:password_reset"), {"email": "ada@example.com"})
        self.assertRedirects(response, reverse("accounts:password_reset_done"))
        self.assertEqual(len(mail.outbox), 1)
        reset_url = next(part for part in mail.outbox[0].body.split() if "/accounts/reset/" in part)
        response = self.client.get(reset_url)
        self.assertEqual(response.status_code, 302)
        response = self.client.post(response.url, {"new_password1": "New-Passphrase-924!", "new_password2": "New-Passphrase-924!"})
        self.assertRedirects(response, reverse("accounts:password_reset_complete"))
        user.refresh_from_db()
        self.assertTrue(user.check_password("New-Passphrase-924!"))

    def test_password_reset_does_not_reveal_unknown_email(self):
        response = self.client.post(reverse("accounts:password_reset"), {"email": "missing@example.com"})
        self.assertRedirects(response, reverse("accounts:password_reset_done"))
        self.assertEqual(len(mail.outbox), 0)
