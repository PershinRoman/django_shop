from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.db import transaction

from catalog.models import Category, Product


class Command(BaseCommand):
    help = 'Удаляет товары и категории и загружает тестовый каталог.'

    @transaction.atomic
    def handle(self, *args, **options):
        Product.objects.all().delete()
        Category.objects.all().delete()
        call_command('loaddata', 'category.json', 'product.json', stdout=self.stdout)
        self.stdout.write(self.style.SUCCESS('Данные загружены!'))
