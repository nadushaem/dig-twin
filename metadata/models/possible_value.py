from django.db import models

from .attribute import Attribute


class PossibleValue(models.Model):
    attribute = models.ForeignKey(
        Attribute, on_delete=models.PROTECT, related_name="possible_values"
    )
    code = models.CharField(max_length=100)
    description = models.TextField(blank=True, default="")
    position = models.PositiveIntegerField()

    class Meta:
        ordering = ["position", "pk"]
        constraints = [
            models.UniqueConstraint(
                fields=["attribute", "code"], name="unique_option_code_per_attr"
            ),
            models.UniqueConstraint(
                fields=["attribute", "position"], name="unique_option_pos_per_attr"
            ),
        ]