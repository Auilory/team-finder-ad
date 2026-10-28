import re
from urllib.parse import urlparse

from django import forms
from django.core.exceptions import ValidationError

from .models import User


class RegisterForm(forms.ModelForm):
    password = forms.CharField(
        label="Пароль",
        widget=forms.PasswordInput,
    )

    class Meta:
        model = User
        fields = ("name", "surname", "email", "password")
        labels = {
            "name": "Имя",
            "surname": "Фамилия",
            "email": "Электронная почта",
        }

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password"])
        if commit:
            user.save()
        return user


class LoginForm(forms.Form):
    email = forms.EmailField(label="Электронная почта")
    password = forms.CharField(label="Пароль", widget=forms.PasswordInput)


class EditProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ("name", "surname", "avatar", "about", "phone", "github_url")
        labels = {
            "name": "Имя",
            "surname": "Фамилия",
            "about": "О себе",
            "phone": "Телефон",
            "github_url": "Ссылка на GitHub",
        }
        widgets = {
            "avatar": forms.FileInput(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["avatar"].required = False

    def clean_avatar(self):
        avatar = self.cleaned_data.get("avatar")
        if not avatar and self.instance and self.instance.pk:
            return self.instance.avatar
        return avatar

    def clean_phone(self):
        phone = self.cleaned_data.get("phone", "").strip()
        if not re.fullmatch(r"(\+7|8)\d{10}", phone):
            raise ValidationError(
                "Номер телефона должен быть в формате +7XXXXXXXXXX или 8XXXXXXXXXX."
            )
        if phone.startswith("8"):
            phone = "+7" + phone[1:]
        alt_phone = "8" + phone[2:]
        qs = User.objects.filter(phone__in=[phone, alt_phone])
        if self.instance and self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise ValidationError(
                "Пользователь с таким номером телефона уже существует."
            )
        return phone

    def clean_github_url(self):
        url = self.cleaned_data.get("github_url", "").strip()
        if not url:
            return ""
        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https") or parsed.hostname not in (
            "github.com",
            "www.github.com",
        ):
            raise ValidationError("Ссылка должна указывать на домен github.com.")
        return url
