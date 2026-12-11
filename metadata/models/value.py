from django.core.exceptions import ValidationError
from django.db import models

from .attribute import Attribute
from .possible_value import PossibleValue
from .visit import Visit


VALUE_FIELDS = {
    "num": "value_num",
    "bool": "value_bool",
    "date": "value_date",
    "str": "value_str",
    "cat": "value_cat",
}


def exactly_one_value():
    """Для каждого варианта только соответствующее поле имеет значение."""
    condition = models.Q()
    for selected in VALUE_FIELDS.values():
        condition |= models.Q(**{
            f"{field}__isnull": field != selected
            for field in VALUE_FIELDS.values()
        })
    return condition


class Value(models.Model):
    attribute = models.ForeignKey(
        Attribute, on_delete=models.PROTECT, related_name="values"
    )
    visit = models.ForeignKey(
        Visit, on_delete=models.PROTECT, related_name="values"
    )
    value_num = models.FloatField(null=True, blank=True)
    value_bool = models.BooleanField(null=True, blank=True)
    value_date = models.DateField(null=True, blank=True)
    value_str = models.TextField(null=True, blank=True)
    value_cat = models.ForeignKey(
        PossibleValue, on_delete=models.PROTECT, related_name="patient_values",
        null=True, blank=True,
    )
    description = models.TextField(blank=True, default="")

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=exactly_one_value(), name="exactly_one_patient_value"
            ),
        ]

    def clean(self):
        super().clean()
        if self.attribute_id is None:
            return
        try:
            expected = VALUE_FIELDS.get(self.attribute.attribute_type)
        except Attribute.DoesNotExist:
            return  # Отсутствующую ссылку проверяет full_clean().
        if expected is None:
            raise ValidationError({"attribute": "Неизвестный тип признака."})
        value = self.value_cat_id if expected == "value_cat" else getattr(self, expected)
        if value is None or value == "":
            raise ValidationError({expected: "Заполните поле для этого типа признака."})
        if self.value_cat_id is not None and not PossibleValue.objects.filter(
            pk=self.value_cat_id, attribute_id=self.attribute_id
        ).exists():
            raise ValidationError({"value_cat": "Вариант не принадлежит этому признаку."})