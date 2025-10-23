from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Calculation
import time

class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.client.force_authenticate(user=self.user) # Authenticate the client

    def test_post_valid_calculation(self):
        url = reverse('calculation-list')
        data = {
            'operand1': 10.0,
            'operator': '+',
            'operand2': 5.0
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 15.0)

        calculation = Calculation.objects.get(pk=response.data['id'])
        self.assertEqual(calculation.operand1, 10.0)
        self.assertEqual(calculation.operand2, 5.0)
        self.assertEqual(calculation.operator, '+')
        self.assertEqual(calculation.result, 15.0)


    def test_post_division_by_zero(self):
        url = reverse('calculation-list')
        data = {
            'operand1': 10.0,
            'operator': '/',
            'operand2': 0.0
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("Division by zero is not allowed.", response.data['non_field_errors'])

    def test_get_calculation_list(self):
        url = reverse('calculation-list')
        Calculation.objects.create(operand1=1.0, operator='+', operand2=2.0, result=3.0)
        Calculation.objects.create(operand1=4.0, operator='*', operand2=5.0, result=20.0)

        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)  # Check that we got two calculations

    def test_get_calculation_detail(self):
        calculation = Calculation.objects.create(operand1=7.0, operator='-', operand2=3.0, result=4.0)
        url = reverse('calculation-detail', kwargs={'pk': calculation.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 4.0)

    def test_get_calculation_detail_not_found(self):
        url = reverse('calculation-detail', kwargs={'pk': 999})  # Non-existent PK
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_put_calculation(self):
        calculation = Calculation.objects.create(operand1=1.0, operator='+', operand2=1.0, result=2.0)
        url = reverse('calculation-detail', kwargs={'pk': calculation.pk})
        data = {
            'operand1': 5.0,
            'operator': '*',
            'operand2': 2.0
        }
        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['operand1'], 5.0)
        self.assertEqual(response.data['operand2'], 2.0)

        updated_calculation = Calculation.objects.get(pk=calculation.pk)
        self.assertEqual(updated_calculation.operand1, 5.0)
        self.assertEqual(updated_calculation.operand2, 2.0)

    def test_delete_calculation(self):
        calculation = Calculation.objects.create(operand1=8.0, operator='/', operand2=2.0, result=4.0)
        url = reverse('calculation-detail', kwargs={'pk': calculation.pk})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        with self.assertRaises(Calculation.DoesNotExist):
            Calculation.objects.get(pk=calculation.pk)


    def test_process_valid_integer_input(self):
        url = reverse('calculation-list')
        data = {
            'operand1': 123,
            'operator': '+',
            'operand2': 0,
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        calculation = Calculation.objects.get(pk=response.data['id'])
        self.assertEqual(calculation.operand1, 123.0)

    def test_process_valid_decimal_input(self):
        url = reverse('calculation-list')
        data = {
            'operand1': 3.14,
            'operator': '+',
            'operand2': 0
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        calculation = Calculation.objects.get(pk=response.data['id'])
        self.assertEqual(calculation.operand1, 3.14)

    def test_reject_non_numeric_input(self):
        url = reverse('calculation-list')
        data = {
            'operand1': 'abc',
            'operator': '+',
            'operand2': 0
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("A valid number is required.", response.data['operand1'])

    def test_calculate_sum_within_performance_budget(self):
        url = reverse('calculation-list')
        data = {
            'operand1': 1000,
            'operator': '+',
            'operand2': 2000
        }
        start_time = time.time()
        response = self.client.post(url, data, format='json')
        end_time = time.time()

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 3000.0)  # Result is always a float.
        response_time = end_time - start_time
        self.assertLess(response_time, 0.5)  # Ensure within 500ms