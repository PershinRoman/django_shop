from io import StringIO
from unittest.mock import patch

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase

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
