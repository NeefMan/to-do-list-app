from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Task


class TaskFlowTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user("owner", "owner@example.com", "Strong-Passphrase-482!")
        self.other = User.objects.create_user("other", "other@example.com", "Strong-Passphrase-482!")

    def test_tasks_require_login(self):
        self.assertRedirects(
            self.client.get(reverse("todolistapp:index")),
            reverse("accounts:signin") + "?next=/",
        )

    def test_create_toggle_and_delete_task(self):
        self.client.force_login(self.owner)
        response = self.client.post(reverse("todolistapp:index"), {"title": "  Read a book  "})
        self.assertRedirects(response, reverse("todolistapp:index"))
        task = Task.objects.get(owner=self.owner)
        self.assertEqual(task.title, "Read a book")
        toggle_url = reverse("todolistapp:toggle", args=[task.pk])
        self.assertEqual(self.client.get(toggle_url).status_code, 405)
        self.assertRedirects(self.client.post(toggle_url), reverse("todolistapp:index"))
        task.refresh_from_db()
        self.assertTrue(task.completed)
        self.assertRedirects(self.client.post(toggle_url), reverse("todolistapp:index"))
        task.refresh_from_db()
        self.assertFalse(task.completed)
        delete_url = reverse("todolistapp:delete", args=[task.pk])
        self.assertEqual(self.client.get(delete_url).status_code, 405)
        self.assertRedirects(self.client.post(delete_url), reverse("todolistapp:index"))
        self.assertFalse(Task.objects.filter(pk=task.pk).exists())

    def test_invalid_title_does_not_create_task(self):
        self.client.force_login(self.owner)
        response = self.client.post(reverse("todolistapp:index"), {"title": "   "})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "This field is required")
        self.assertEqual(Task.objects.count(), 0)

    def test_users_cannot_see_or_change_each_others_tasks(self):
        task = Task.objects.create(owner=self.other, title="Private task")
        self.client.force_login(self.owner)
        response = self.client.get(reverse("todolistapp:index"))
        self.assertNotContains(response, "Private task")
        self.assertEqual(self.client.post(reverse("todolistapp:toggle", args=[task.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse("todolistapp:delete", args=[task.pk])).status_code, 404)
        task.refresh_from_db()
        self.assertFalse(task.completed)
