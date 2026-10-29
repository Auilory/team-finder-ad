from urllib.parse import urlparse

from django.core.exceptions import ValidationError


class GitHubUrlValidatorMixin:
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
