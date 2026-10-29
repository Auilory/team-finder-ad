import json
import shutil
import tempfile

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse

from constants import STATUS_CLOSED, STATUS_OPEN
from projects.models import Project

User = get_user_model()
TEMP_MEDIA_ROOT = tempfile.mkdtemp()


@override_settings(MEDIA_ROOT=TEMP_MEDIA_ROOT)
class ProjectViewsTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TEMP_MEDIA_ROOT, ignore_errors=True)

    def setUp(self):
        self.owner = User.objects.create_user(
            email="owner@example.com",
            password="password123",
            name="Мария",
            surname="Соколова",
            phone="+79991112233",
        )
        self.member = User.objects.create_user(
            email="member@example.com",
            password="password123",
            name="Алексей",
            surname="Морозов",
            phone="+79992223344",
        )
        self.project = Project.objects.create(
            name="Demo Project",
            description="Описание проекта",
            owner=self.owner,
            github_url="https://github.com/maria/demo",
            status=STATUS_OPEN,
        )
        self.project.participants.add(self.owner)

    def test_root_redirect_and_project_list(self):
        root_resp = self.client.get(reverse("root"))
        self.assertRedirects(root_resp, reverse("projects:list"))

        list_resp = self.client.get(reverse("project_list_alias"))
        self.assertEqual(list_resp.status_code, 200)
        self.assertIn(self.project, list(list_resp.context["projects"]))

        list_alias_resp = self.client.get(reverse("projects:list"))
        self.assertEqual(list_alias_resp.status_code, 200)

    def test_toggle_favorite_and_participate_and_complete(self):
        self.client.force_login(self.member)

        fav_resp = self.client.post(
            reverse(
                "projects:toggle_favorite",
                kwargs={"project_id": self.project.id},
            )
        )
        self.assertEqual(fav_resp.status_code, 200)
        self.assertEqual(
            json.loads(fav_resp.content),
            {"status": "ok", "favorited": True},
        )

        part_resp = self.client.post(
            reverse(
                "projects:toggle_participate",
                kwargs={"project_id": self.project.id},
            )
        )
        self.assertEqual(part_resp.status_code, 200)
        self.assertEqual(
            json.loads(part_resp.content),
            {"status": "ok", "participant": True},
        )

        self.client.force_login(self.owner)
        comp_resp = self.client.post(
            reverse(
                "projects:complete_project",
                kwargs={"project_id": self.project.id},
            )
        )
        self.assertEqual(comp_resp.status_code, 200)
        self.assertEqual(
            json.loads(comp_resp.content),
            {"status": "ok", "project_status": STATUS_CLOSED},
        )
        self.project.refresh_from_db()
        self.assertEqual(self.project.status, STATUS_CLOSED)

    def test_create_and_edit_project(self):
        self.client.force_login(self.owner)
        create_resp = self.client.post(
            reverse("projects:create_project"),
            {
                "name": "New Project",
                "description": "Текст",
                "github_url": "https://github.com/maria/new",
                "status": STATUS_OPEN,
            },
        )
        new_proj = Project.objects.get(name="New Project")
        self.assertRedirects(
            create_resp,
            reverse("projects:details", kwargs={"project_id": new_proj.id}),
        )
        self.assertIn(self.owner, new_proj.participants.all())

        edit_resp = self.client.post(
            reverse("projects:edit_project", kwargs={"project_id": new_proj.id}),
            {
                "name": "Updated Project",
                "description": "Обновленный текст",
                "github_url": "https://github.com/maria/new",
                "status": STATUS_CLOSED,
            },
        )
        self.assertRedirects(
            edit_resp,
            reverse("projects:details", kwargs={"project_id": new_proj.id}),
        )
        new_proj.refresh_from_db()
        self.assertEqual(new_proj.name, "Updated Project")
        self.assertEqual(new_proj.status, STATUS_CLOSED)
