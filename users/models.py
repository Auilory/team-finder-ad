import io
import random
import uuid

from django.conf import settings
from django.contrib.auth.models import (
    AbstractBaseUser,
    BaseUserManager,
    PermissionsMixin,
)
from django.core.files.base import ContentFile
from django.db import models
from PIL import Image, ImageDraw, ImageFont


AVATAR_COLORS = [
    (52, 73, 94),
    (41, 128, 185),
    (39, 174, 96),
    (142, 68, 173),
    (211, 84, 0),
    (44, 62, 80),
    (22, 160, 133),
]


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Необходимо указать email")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)
        extra_fields.setdefault("name", "Admin")
        extra_fields.setdefault("surname", "User")
        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True)
    name = models.CharField(max_length=124)
    surname = models.CharField(max_length=124)
    avatar = models.ImageField(upload_to="avatars/")
    phone = models.CharField(max_length=12)
    github_url = models.URLField(blank=True, default="")
    about = models.TextField(max_length=256, blank=True, default="")
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    favorites = models.ManyToManyField(
        "projects.Project",
        blank=True,
        related_name="interested_users",
    )

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["name", "surname"]

    objects = UserManager()

    def _generate_avatar(self):
        size = 150
        bg_color = random.choice(AVATAR_COLORS)
        image = Image.new("RGB", (size, size), color=bg_color)
        draw = ImageDraw.Draw(image)
        letter = self.name[0].upper() if self.name else "U"

        font = None
        custom_font_path = settings.BASE_DIR.joinpath(
            "static",
            "fonts",
            "Neue_Haas_Grotesk_Display_Pro_75_Bold.otf",
        )
        font_candidates = (
            "arial.ttf",
            "DejaVuSans-Bold.ttf",
            "DejaVuSans.ttf",
            str(custom_font_path),
        )
        for font_path in font_candidates:
            try:
                font = ImageFont.truetype(font_path, 75)
                break
            except OSError:
                continue
        if font is None:
            font = ImageFont.load_default(size=75)

        bbox = draw.textbbox((0, 0), letter, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        x = (size - text_width) / 2 - bbox[0]
        y = (size - text_height) / 2 - bbox[1]
        draw.text((x, y), letter, fill=(255, 255, 255), font=font)

        buffer = io.BytesIO()
        image.save(buffer, format="PNG")
        return ContentFile(buffer.getvalue())

    def save(self, *args, **kwargs):
        if not self.avatar:
            filename = f"avatar_{uuid.uuid4()}.png"
            self.avatar.save(filename, self._generate_avatar(), save=False)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} {self.surname} ({self.email})"
