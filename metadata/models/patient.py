from django.db import models


class Patient(models.Model):
    patient_code = models.CharField(max_length=100, unique=True)
    birth_date = models.DateField(null=True, blank=True)