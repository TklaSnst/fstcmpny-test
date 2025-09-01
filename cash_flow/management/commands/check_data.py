from django.core.management.base import BaseCommand
from cash_flow.models import Status, TransactionType, Category, Subcategory


class Command(BaseCommand):
    help = 'Проверка данных в базе'

    def handle(self, *args, **options):
        self.stdout.write('Проверка данных в базе...')
        
        statuses = Status.objects.all()
        self.stdout.write(f'Статусы ({statuses.count()}):')
        for status in statuses:
            self.stdout.write(f'  - {status.name}')
        
        transaction_types = TransactionType.objects.all()
        self.stdout.write(f'\nТипы транзакций ({transaction_types.count()}):')
        for trans_type in transaction_types:
            self.stdout.write(f'  - {trans_type.name}')
        
        categories = Category.objects.all()
        self.stdout.write(f'\nКатегории и подкатегории:')
        for category in categories:
            self.stdout.write(f'  - {category.name}:')
            subcategories = category.subcategories.all()
            for subcategory in subcategories:
                self.stdout.write(f'    * {subcategory.name}')
        
        self.stdout.write(
            self.style.SUCCESS('Проверка завершена!')
        )
