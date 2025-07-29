from django.db import models
from django.utils import timezone
from django.contrib.auth import get_user_model

# Create your models here.

class CashFlow(models.Model):
    INCOME = 'income'
    EXPENSE = 'expense'
    TYPE_CHOICES = [
        (INCOME, 'Приход'),
        (EXPENSE, 'Расход'),
    ]
    date = models.DateField(verbose_name='Дата', blank=True, null=True, default=timezone.now)
    amount = models.DecimalField(max_digits=12, decimal_places=2, verbose_name='Сумма')
    description = models.CharField(max_length=255, verbose_name='Описание')
    type = models.CharField(max_length=7, choices=TYPE_CHOICES, verbose_name='Тип')
    user = models.ForeignKey(get_user_model(), on_delete=models.CASCADE, related_name='cashflows')

    def __str__(self):
        return f"{self.date} | {self.get_type_display()} | {self.amount}"
