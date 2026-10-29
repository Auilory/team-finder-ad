import io
import random
import uuid

from django.conf import settings
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.core.files.base import ContentFile
from django.db import models
from django.urls import reverse
from PIL import Image, ImageDraw, ImageFont

from constants import (
    AVATAR_ANCHOR,
    AVATAR_COLORS,
    AVATAR_SIZE,
    AVATAR_TEXT_COLOR,
    USER_ABOUT_MAX_LENGTH,
    USER_NAME_MAX_LENGTH,
    USER_PHONE_MAX_LENGTH,
    USER_SURNAME_MAX_LENGTH,
)
from .managers import UserManager


class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(
        unique=True,
        verbose_name="Электронная почта",
    )
    name = models.CharField(
        max_length=USER_NAME_MAX_LENGTH,
        verbose_name="Имя",
    )
    surname = models.CharField(
        max_length=USER_SURNAME_MAX_LENGTH,
        verbose_name="Фамилия",
    )
    avatar = models.ImageField(
        upload_to="avatars/",
        verbose_name="Аватар",
    )
    phone = models.CharField(
        max_length=USER_PHONE_MAX_LENGTH,
        verbose_name="Телефон",
    )
    github_url = models.URLField(
        blank=True,
        default="",
        verbose_name="Ссылка на GitHub",
    )
    about = models.TextField(
        max_length=USER_ABOUT_MAX_LENGTH,
        blank=True,
        default="",
        verbose_name="О себе",
    )
    is_active = models.BooleanField(
        default=True,
        verbose_name="Активен",
    )
    is_staff = models.BooleanField(
        default=False,
        verbose_name="Персонал",
    )
    favorites = models.ManyToManyField(
        "projects.Project",
        blank=True,
        related_name="interested_users",
        verbose_name="Избранные проекты",
    )

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["name", "surname"]

    objects = UserManager()

    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"

    def __str__(self):
        return f"{self.name} {self.surname} ({self.email})"

    def save(self, *args, **kwargs):
        if not self.avatar:
            filename = f"avatar_{uuid.uuid4()}.png"
            self.avatar.save(filename, self._generate_avatar(), save=False)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("users:details", kwargs={"user_id": self.pk})

    def _generate_avatar(self):
        bg_color = random.choice(AVATAR_COLORS)
        image = Image.new("RGB", (AVATAR_SIZE, AVATAR_SIZE), color=bg_color)
        draw = ImageDraw.Draw(image)
        letter = self.name[0].upper() if self.name else "U"
        font_size = AVATAR_SIZE // 2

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
                font = ImageFont.truetype(font_path, font_size)
                break
            except OSError:
                continue
        if font is None:
            font = ImageFont.load_default(size=font_size)

        bbox = draw.textbbox(AVATAR_ANCHOR, letter, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        x = (AVATAR_SIZE - text_width) / 2 - bbox[0]
        y = (AVATAR_SIZE - text_height) / 2 - bbox[1]
        draw.text((x, y), letter, fill=AVATAR_TEXT_COLOR, font=font)

        buffer = io.BytesIO()
        image.save(buffer, format="PNG")
        return ContentFile(buffer.getvalue())
