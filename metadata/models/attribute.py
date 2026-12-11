from django.db import models
from django_currentuser.db.models import CurrentUserField


TYPE_CHOICES = [
    ("cat", "категориальный"),
    ("num", "числовой"),
    ("bool", "логический"),
    ("date", "дата"),
    ("str", "строковый"),
]


class Attribute(models.Model):
    name = models.CharField(
        max_length=100,
        unique=True
    )
    attribute_type = models.CharField(
        max_length=4,
        choices=TYPE_CHOICES
    )
    description = models.TextField(
        blank=True,
        default=""
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = CurrentUserField()