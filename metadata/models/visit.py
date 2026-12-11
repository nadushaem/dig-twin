from django.db import models

from .patient import Patient


PERIOD_CHOICES = [
    ("day", "день"),
    ("week", "неделя"),
    ("month", "месяц"),
    ("year", "год"),
]


class Visit(models.Model):
    patient = models.ForeignKey(
        Patient, on_delete=models.PROTECT, related_name="visits"
    )
    period_value = models.PositiveIntegerField()
    period_unit = models.CharField(max_length=5, choices=PERIOD_CHOICES)
    planned_date = models.DateField(null=True, blank=True)
    actual_date = models.DateField(null=True, blank=True)