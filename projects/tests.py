import json
import shutil
import tempfile

from django.test import TestCase, override_settings

from projects.models import Project
from users.models import User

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
            status="open",
        )
        self.project.participants.add(self.owner)

    def test_root_redirect_and_project_list(self):
        root_resp = self.client.get("/")
        self.assertRedirects(root_resp, "/project/list/")

        list_resp = self.client.get("/project/list/")
        self.assertEqual(list_resp.status_code, 200)
        self.assertIn(self.project, list(list_resp.context["projects"]))

        list_alias_resp = self.client.get("/projects/list/")
        self.assertEqual(list_alias_resp.status_code, 200)

    def test_toggle_favorite_and_participate_and_complete(self):
        self.client.force_login(self.member)

        fav_resp = self.client.post(f"/projects/{self.project.id}/toggle-favorite/")
        self.assertEqual(fav_resp.status_code, 200)
        self.assertEqual(
            json.loads(fav_resp.content),
            {"status": "ok", "favorited": True},
        )

        part_resp = self.client.post(
            f"/projects/{self.project.id}/toggle-participate/"
        )
        self.assertEqual(part_resp.status_code, 200)
        self.assertEqual(
            json.loads(part_resp.content),
            {"status": "ok", "participant": True},
        )

        self.client.force_login(self.owner)
        comp_resp = self.client.post(f"/projects/{self.project.id}/complete/")
        self.assertEqual(comp_resp.status_code, 200)
        self.assertEqual(
            json.loads(comp_resp.content),
            {"status": "ok", "project_status": "closed"},
        )
        self.project.refresh_from_db()
        self.assertEqual(self.project.status, "closed")

    def test_create_and_edit_project(self):
        self.client.force_login(self.owner)
        create_resp = self.client.post(
            "/projects/create-project/",
            {
                "name": "New Project",
                "description": "Текст",
                "github_url": "https://github.com/maria/new",
                "status": "open",
            },
        )
        new_proj = Project.objects.get(name="New Project")
        self.assertRedirects(create_resp, f"/projects/{new_proj.id}/")
        self.assertIn(self.owner, new_proj.participants.all())

        edit_resp = self.client.post(
            f"/projects/{new_proj.id}/edit/",
            {
                "name": "Updated Project",
                "description": "Обновленный текст",
                "github_url": "https://github.com/maria/new",
                "status": "closed",
            },
        )
        self.assertRedirects(edit_resp, f"/projects/{new_proj.id}/")
        new_proj.refresh_from_db()
        self.assertEqual(new_proj.name, "Updated Project")
        self.assertEqual(new_proj.status, "closed")
