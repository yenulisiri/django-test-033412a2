from django.test import TestCase
from rest_framework.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import Calculation
from testapp.serializers import CalculationSerializer

class SerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

    def test_serializer_valid_data(self):
        data = {
            'operand1': 10.0,
            'operator': '+',
            'operand2': 5.0
        }
        serializer = CalculationSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        calculation = serializer.save()
        self.assertEqual(calculation.result, 15.0)
        self.assertIsNone(calculation.error)

    def test_serializer_division_by_zero(self):
        data = {
            'operand1': 10.0,
            'operator': '/',
            'operand2': 0.0
        }
        serializer = CalculationSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("Division by zero is not allowed.", serializer.errors['non_field_errors'])

    def test_serializer_invalid_operator(self):
        data = {
            'operand1': 10.0,
            'operator': '$',
            'operand2': 5.0
        }
        serializer = CalculationSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        calculation = serializer.save()
        self.assertIsNone(calculation.result)
        self.assertIn("Invalid operator.", calculation.error)

    def test_serializer_decimal_addition(self):
        data = {
            'operand1': 12.34,
            'operator': '+',
            'operand2': 56.78
        }
        serializer = CalculationSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        calculation = serializer.save()
        self.assertEqual(calculation.result, 69.12)

    def test_serializer_decimal_multiplication(self):
        data = {
            'operand1': 3.14,
            'operator': '*',
            'operand2': 2.5
        }
        serializer = CalculationSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        calculation = serializer.save()
        self.assertEqual(calculation.result, 7.85)

    def test_serializer_non_numeric_input(self):
        data = {
            'operand1': 'abc',
            'operator': '+',
            'operand2': 12.34
        }
        serializer = CalculationSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("A valid number is required.", serializer.errors['operand1'])