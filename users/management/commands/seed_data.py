from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from constants import STATUS_CLOSED, STATUS_OPEN
from projects.models import Project

User = get_user_model()


class Command(BaseCommand):
    help = "Заполнение базы данных тестовыми пользователями и проектами"

    def handle(self, *args, **options):
        admin_user, created = User.objects.get_or_create(
            email="admin@teamfinder.ru",
            defaults={
                "name": "Админ",
                "surname": "Системный",
                "phone": "+79990000001",
                "is_staff": True,
                "is_superuser": True,
            },
        )
        if created:
            admin_user.set_password("admin12345")
            admin_user.save()

        maria, created = User.objects.get_or_create(
            email="maria@yandex.ru",
            defaults={
                "name": "Мария",
                "surname": "Соколова",
                "phone": "+79991112233",
                "github_url": "https://github.com/maria-sokolova",
                "about": "Fullstack-разработчик на Python и React. Ищу команду для хакатонов.",
            },
        )
        if created:
            maria.set_password("password")
            maria.save()

        sample_users_data = [
            {
                "email": "alexey@yandex.ru",
                "name": "Алексей",
                "surname": "Морозов",
                "phone": "+79992223344",
                "github_url": "https://github.com/alexey-morozov",
                "about": "Backend-разработчик (Django, FastAPI, PostgreSQL).",
            },
            {
                "email": "dmitry@yandex.ru",
                "name": "Дмитрий",
                "surname": "Волков",
                "phone": "+79993334455",
                "github_url": "https://github.com/dmitry-volkov",
                "about": "Frontend-инженер, увлекаюсь UI/UX и веб-анимациями.",
            },
            {
                "email": "elena@yandex.ru",
                "name": "Елена",
                "surname": "Новикова",
                "phone": "+79994445566",
                "github_url": "https://github.com/elena-novikova",
                "about": "ML-инженер и аналитик данных. Работаю с NLP и компьютерным зрением.",
            },
            {
                "email": "ivan@yandex.ru",
                "name": "Иван",
                "surname": "Кузнецов",
                "phone": "+79995556677",
                "github_url": "https://github.com/ivan-kuznetsov",
                "about": "DevOps и инфраструктурный инженер (Docker, Kubernetes, CI/CD).",
            },
        ]

        sample_users = []
        for data in sample_users_data:
            user, created = User.objects.get_or_create(
                email=data["email"],
                defaults=data,
            )
            if created:
                user.set_password("password123")
                user.save()
            sample_users.append(user)

        alexey, dmitry, elena, ivan = sample_users

        projects_data = [
            {
                "name": "AI Code Reviewer",
                "description": (
                    "Сервис автоматического ревью пул-реквестов на базе LLM "
                    "с интеграцией в GitHub Actions."
                ),
                "owner": maria,
                "github_url": "https://github.com/maria-sokolova/ai-code-reviewer",
                "status": STATUS_OPEN,
                "participants": [maria, alexey, elena],
            },
            {
                "name": "StudyBuddy — Платформа для совместного обучения",
                "description": (
                    "Веб-приложение для поиска напарников по изучению программирования "
                    "и подготовки к техническим собеседованиям."
                ),
                "owner": alexey,
                "github_url": "https://github.com/alexey-morozov/study-buddy",
                "status": STATUS_OPEN,
                "participants": [alexey, maria, dmitry],
            },
            {
                "name": "EcoTracker Mobile",
                "description": (
                    "Трекер полезных экологических привычек с геймификацией "
                    "и командными челленджами."
                ),
                "owner": dmitry,
                "github_url": "https://github.com/dmitry-volkov/ecotracker",
                "status": STATUS_OPEN,
                "participants": [dmitry, ivan],
            },
            {
                "name": "SmartDocs OCR",
                "description": (
                    "Система распознавания и классификации сканов документов "
                    "с использованием нейросетей."
                ),
                "owner": elena,
                "github_url": "https://github.com/elena-novikova/smartdocs-ocr",
                "status": STATUS_CLOSED,
                "participants": [elena, alexey],
            },
            {
                "name": "CloudDeploy CLI",
                "description": (
                    "Утилита командной строки для быстрого деплоя пет-проектов "
                    "в облачные контейнеры."
                ),
                "owner": ivan,
                "github_url": "https://github.com/ivan-kuznetsov/cloud-deploy",
                "status": STATUS_OPEN,
                "participants": [ivan, maria],
            },
            {
                "name": "EventPulse — Агрегатор IT-митапов",
                "description": (
                    "Интерактивная карта и календарь локальных технологических "
                    "конференций, хакатонов и воркшопов."
                ),
                "owner": maria,
                "github_url": "https://github.com/maria-sokolova/event-pulse",
                "status": STATUS_CLOSED,
                "participants": [maria, dmitry, elena, ivan],
            },
        ]

        created_projects = []
        for pdata in projects_data:
            members = pdata.pop("participants")
            project, _ = Project.objects.get_or_create(
                name=pdata["name"],
                owner=pdata["owner"],
                defaults=pdata,
            )
            project.participants.set(members)
            created_projects.append(project)

        maria.favorites.set([created_projects[1], created_projects[2], created_projects[4]])
        alexey.favorites.set([created_projects[0], created_projects[3]])
        dmitry.favorites.set([created_projects[0], created_projects[1]])
        elena.favorites.set([created_projects[0], created_projects[5]])

        self.stdout.write(self.style.SUCCESS("Seed data loaded successfully."))
