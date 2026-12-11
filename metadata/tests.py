from django.test import TestCase
from datetime import date

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models.deletion import ProtectedError

from .models import Attribute, Patient, PossibleValue, Value, Visit

# Create your tests here.

class ModelTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.patient = Patient.objects.create(patient_code="TEST-001")
        cls.visit = Visit.objects.create(
            patient=cls.patient, period_value=6, period_unit="month",
            planned_date=date(2026, 7, 1),
        )
        cls.sbp = Attribute.objects.create(name="САД", attribute_type="num")
        cls.category = Attribute.objects.create(name="Степень", attribute_type="cat")
        cls.high = PossibleValue.objects.create(
            attribute=cls.category, code="H", description="Высокая", position=2,
        )
        cls.low = PossibleValue.objects.create(
            attribute=cls.category, code="L", description="Низкая", position=1,
        )

    def test_planned_visit_without_actual_date(self):
        self.visit.full_clean()
        self.assertIsNone(self.patient.visits.get().actual_date)

    def test_measurements_at_two_visits(self):
        second = Visit.objects.create(
            patient=self.patient, period_value=12, period_unit="month",
        )
        for visit, number in [(self.visit, 140), (second, 125)]:
            Value.objects.create(visit=visit, attribute=self.sbp, value_num=number)
        values = Value.objects.filter(visit__patient=self.patient, attribute=self.sbp)
        self.assertEqual(
            list(values.order_by("visit__period_value").values_list("value_num", flat=True)),
            [140, 125],
        )

    def test_five_value_types(self):
        cases = [
            (self.sbp, "value_num", 0),
            (Attribute.objects.create(name="Курение", attribute_type="bool"), "value_bool", False),
            (Attribute.objects.create(name="Дата", attribute_type="date"), "value_date", date(2026, 7, 2)),
            (Attribute.objects.create(name="Текст", attribute_type="str"), "value_str", "А" * 1151),
            (self.category, "value_cat", self.high),
        ]
        for attr, field, expected in cases:
            with self.subTest(field=field):
                row = Value(visit=self.visit, attribute=attr, **{field: expected})
                row.full_clean()
                row.save()
                row.refresh_from_db()
                self.assertEqual(getattr(row, field), expected)

    def test_option_order_and_stable_reference(self):
        row = Value.objects.create(visit=self.visit, attribute=self.category, value_cat=self.high)
        self.assertEqual(list(self.category.possible_values.all()), [self.low, self.high])
        self.high.position = 0
        self.high.save()
        row.refresh_from_db()
        self.assertEqual(self.category.possible_values.first(), self.high)
        self.assertEqual(row.value_cat.code, "H")

    def test_option_uniqueness_per_attribute(self):
        for code, position in [("L", 3), ("M", 1)]:
            with self.subTest(code=code), self.assertRaises(IntegrityError), transaction.atomic():
                PossibleValue.objects.create(attribute=self.category, code=code, position=position)
        other = Attribute.objects.create(name="Риск", attribute_type="cat")
        PossibleValue.objects.create(attribute=other, code="L", position=1)

    def test_db_rejects_empty_value(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            Value.objects.create(visit=self.visit, attribute=self.sbp)

    def test_db_rejects_two_values(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            Value.objects.create(visit=self.visit, attribute=self.sbp, value_num=0, value_bool=False)

    def test_wrong_field(self):
        row = Value(visit=self.visit, attribute=self.sbp, value_str="140")
        with self.assertRaises(ValidationError) as error:
            row.full_clean()
        self.assertIn("value_num", error.exception.message_dict)

    def test_option_from_another_attribute(self):
        other = Attribute.objects.create(name="Риск", attribute_type="cat")
        row = Value(visit=self.visit, attribute=other, value_cat=self.low)
        with self.assertRaises(ValidationError) as error:
            row.full_clean()
        self.assertIn("value_cat", error.exception.message_dict)

    def test_protect_patient_with_visits(self):
        with self.assertRaises(ProtectedError):
            self.patient.delete()
