import shutil
import tempfile

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse

from constants import STATUS_OPEN
from projects.models import Project
from users.forms import EditProfileForm

User = get_user_model()
TEMP_MEDIA_ROOT = tempfile.mkdtemp()


@override_settings(MEDIA_ROOT=TEMP_MEDIA_ROOT)
class UserModelAndViewsTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TEMP_MEDIA_ROOT, ignore_errors=True)

    def setUp(self):
        self.user = User.objects.create_user(
            email="test@example.com",
            password="oldpassword123",
            name="Иван",
            surname="Петров",
            phone="+79991112233",
        )

    def test_avatar_autogeneration(self):
        self.assertTrue(bool(self.user.avatar))
        self.assertTrue(self.user.avatar.name.startswith("avatars/avatar_"))

    def test_register_view(self):
        response = self.client.post(
            reverse("users:register"),
            {
                "name": "Анна",
                "surname": "Смирнова",
                "email": "anna@example.com",
                "password": "password123",
            },
        )
        self.assertRedirects(
            response,
            reverse("projects:list"),
            fetch_redirect_response=False,
        )
        created = User.objects.get(email="anna@example.com")
        self.assertTrue(bool(created.avatar))

    def test_login_and_logout(self):
        bad_resp = self.client.post(
            reverse("users:login"),
            {"email": "test@example.com", "password": "wrong"},
        )
        self.assertEqual(bad_resp.status_code, 200)
        self.assertIn(
            "Неверный имейл или пароль",
            bad_resp.context["form"].non_field_errors(),
        )

        ok_resp = self.client.post(
            reverse("users:login"),
            {"email": "test@example.com", "password": "oldpassword123"},
        )
        self.assertRedirects(
            ok_resp,
            reverse("projects:list"),
            fetch_redirect_response=False,
        )

        out_resp = self.client.get(reverse("users:logout"))
        self.assertRedirects(
            out_resp,
            reverse("projects:list"),
            fetch_redirect_response=False,
        )

    def test_phone_and_github_validation(self):
        form = EditProfileForm(
            data={
                "name": "Иван",
                "surname": "Петров",
                "about": "Разработчик",
                "phone": "89997778899",
                "github_url": "https://github.com/ivanpetrov",
            },
            instance=self.user,
        )
        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data["phone"], "+79997778899")

        other = User.objects.create_user(
            email="other@example.com",
            password="pass",
            name="Олег",
            surname="Иванов",
            phone="+79990001122",
        )
        dup_form = EditProfileForm(
            data={
                "name": "Иван",
                "surname": "Петров",
                "about": "",
                "phone": "89990001122",
                "github_url": "",
            },
            instance=self.user,
        )
        self.assertFalse(dup_form.is_valid())
        self.assertIn("phone", dup_form.errors)

        bad_github_form = EditProfileForm(
            data={
                "name": "Иван",
                "surname": "Петров",
                "about": "",
                "phone": "+79991112233",
                "github_url": "https://gitlab.com/ivan",
            },
            instance=self.user,
        )
        self.assertFalse(bad_github_form.is_valid())
        self.assertIn("github_url", bad_github_form.errors)
        self.assertIsNotNone(other.pk)

    def test_users_list_and_details(self):
        owner_user = User.objects.create_user(
            email="owner@example.com",
            password="pass",
            name="Петр",
            surname="Сидоров",
            phone="+79993334455",
        )
        project = Project.objects.create(
            name="Test Project",
            owner=owner_user,
            status=STATUS_OPEN,
        )
        self.user.favorites.add(project)
        project.participants.add(self.user)

        self.client.force_login(self.user)
        resp = self.client.get(
            f"{reverse('users:list')}?filter=owners-of-favorite-projects"
        )
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(
            resp.context["active_filter"],
            "owners-of-favorite-projects",
        )
        self.assertEqual(
            resp.context["query_prefix"],
            "filter=owners-of-favorite-projects&",
        )
        self.assertIn(owner_user, list(resp.context["page_obj"]))

        detail_resp = self.client.get(
            reverse("users:details", kwargs={"user_id": owner_user.pk})
        )
        self.assertEqual(detail_resp.status_code, 200)
        self.assertEqual(detail_resp.context["user"], owner_user)
