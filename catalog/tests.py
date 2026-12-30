from io import StringIO
from unittest.mock import patch

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase
from django.urls import reverse

from catalog.models import Category, Product


class LoadTestDataTests(TestCase):
    def test_reload_replaces_catalog(self):
        Category.objects.create(name='Старая категория')
        for _ in range(2):
            call_command('load_test_data', stdout=StringIO())
            self.assertEqual(Category.objects.count(), 2)
            self.assertCountEqual(
                Product.objects.values_list('name', 'category__name'),
                [('Смартфон', 'Электроника'), ('Футболка', 'Одежда')],
            )

    def test_failure_restores_catalog(self):
        category = Category.objects.create(name='Книги')
        product = Product.objects.create(name='Роман', category=category, price=500)
        with patch('catalog.management.commands.load_test_data.call_command',
                   side_effect=CommandError('Ошибка загрузки')):
            with self.assertRaises(CommandError):
                call_command('load_test_data')
        self.assertEqual(Product.objects.get(pk=product.pk).category, category)


class ProductViewTests(TestCase):
    def test_create_and_view_product(self):
        category = Category.objects.create(name='Книги')
        url = reverse('product_create')
        self.assertTemplateUsed(self.client.get(url), 'catalog/product_form.html')
        response = self.client.post(url, {
            'name': 'Роман', 'description': 'Книга',
            'category': category.pk, 'price': '350.50',
        })
        self.assertRedirects(response, reverse('home'))
        product = Product.objects.get()
        response = self.client.get(reverse('product_detail', args=[product.pk]))
        self.assertContains(response, 'Роман')
        self.assertEqual(response.context['product'], product)

    def test_invalid_form(self):
        response = self.client.post(reverse('product_create'), {'price': 'abc'})
        self.assertEqual(response.status_code, 200)
        self.assertIn('price', response.context['form'].errors)
        self.assertFalse(Product.objects.exists())

    def test_missing_product(self):
        response = self.client.get(reverse('product_detail', args=[999]))
        self.assertEqual(response.status_code, 404)
