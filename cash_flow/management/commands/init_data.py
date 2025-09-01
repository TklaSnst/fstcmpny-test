from django.core.management.base import BaseCommand
from cash_flow.models import Status, TransactionType, Category, Subcategory


class Command(BaseCommand):
    help = 'Инициализация начальных данных для системы управления движением денежных средств'

    def handle(self, *args, **options):
        self.stdout.write('Создание начальных данных...')
        
        statuses = ['Бизнес', 'Личное', 'Налог']
        for status_name in statuses:
            status, created = Status.objects.get_or_create(name=status_name)
            if created:
                self.stdout.write(f'Создан статус: {status_name}')
            else:
                self.stdout.write(f'Статус уже существует: {status_name}')
        
        transaction_types = ['Пополнение', 'Списание']
        for type_name in transaction_types:
            trans_type, created = TransactionType.objects.get_or_create(name=type_name)
            if created:
                self.stdout.write(f'Создан тип транзакции: {type_name}')
            else:
                self.stdout.write(f'Тип транзакции уже существует: {type_name}')
        
        categories_data = {
            'Инфраструктура': ['VPS', 'Proxy'],
            'Маркетинг': ['Farpost', 'Avito'],
            'Зарплата': ['Основная', 'Премия'],
            'Продукты': ['Продукты питания', 'Бытовые товары'],
            'Транспорт': ['Бензин', 'Общественный транспорт'],
            'Развлечения': ['Кино', 'Рестораны'],
        }
        
        for category_name, subcategories in categories_data.items():
            category, created = Category.objects.get_or_create(name=category_name)
            if created:
                self.stdout.write(f'Создана категория: {category_name}')
            else:
                self.stdout.write(f'Категория уже существует: {category_name}')
            
            for subcategory_name in subcategories:
                subcategory, created = Subcategory.objects.get_or_create(
                    name=subcategory_name,
                    category=category
                )
                if created:
                    self.stdout.write(f'  Создана подкатегория: {subcategory_name}')
                else:
                    self.stdout.write(f'  Подкатегория уже существует: {subcategory_name}')
        
        self.stdout.write(
            self.style.SUCCESS('Инициализация данных завершена успешно!')
        )
