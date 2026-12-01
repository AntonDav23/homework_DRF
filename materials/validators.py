from django.core.exceptions import ValidationError


def validate_youtube_url(value):
    """Разрешает ссылки только на youtube.com."""
    if "youtube.com" not in value:
        raise ValidationError("Разрешены только ссылки на youtube.com.")
