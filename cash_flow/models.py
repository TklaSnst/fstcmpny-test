from django.db import models
from django.core.validators import MinValueValidator
from decimal import Decimal


class Status(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name="Название статуса")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    
    class Meta:
        verbose_name = "Статус"
        verbose_name_plural = "Статусы"
        ordering = ['name']
    
    def __str__(self):
        return self.name


class TransactionType(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name="Название типа")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    
    class Meta:
        verbose_name = "Тип транзакции"
        verbose_name_plural = "Типы транзакций"
        ordering = ['name']
    
    def __str__(self):
        return self.name


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name="Название категории")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    
    class Meta:
        verbose_name = "Категория"
        verbose_name_plural = "Категории"
        ordering = ['name']
    
    def __str__(self):
        return self.name


class Subcategory(models.Model):
    name = models.CharField(max_length=100, verbose_name="Название подкатегории")
    category = models.ForeignKey(
        Category, 
        on_delete=models.CASCADE, 
        related_name='subcategories',
        verbose_name="Категория"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    
    class Meta:
        verbose_name = "Подкатегория"
        verbose_name_plural = "Подкатегории"
        ordering = ['category', 'name']
        unique_together = ['name', 'category']
    
    def __str__(self):
        return f"{self.category.name} - {self.name}"


class CashFlow(models.Model):
    date = models.DateField(verbose_name="Дата создания записи")
    status = models.ForeignKey(
        Status, 
        on_delete=models.PROTECT, 
        verbose_name="Статус"
    )
    transaction_type = models.ForeignKey(
        TransactionType, 
        on_delete=models.PROTECT, 
        verbose_name="Тип"
    )
    category = models.ForeignKey(
        Category, 
        on_delete=models.PROTECT, 
        verbose_name="Категория"
    )
    subcategory = models.ForeignKey(
        Subcategory, 
        on_delete=models.PROTECT, 
        verbose_name="Подкатегория"
    )
    amount = models.DecimalField(
        max_digits=15, 
        decimal_places=2, 
        validators=[MinValueValidator(Decimal('0.01'))],
        verbose_name="Сумма (руб.)"
    )
    comment = models.TextField(
        blank=True, 
        null=True, 
        verbose_name="Комментарий"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")
    
    class Meta:
        verbose_name = "Движение денежных средств"
        verbose_name_plural = "Движения денежных средств"
        ordering = ['-date', '-created_at']
    
    def __str__(self):
        return f"{self.date} - {self.status.name} - {self.amount} руб."
    
    def clean(self):
        from django.core.exceptions import ValidationError
        if hasattr(self, 'subcategory') and self.subcategory and hasattr(self, 'category') and self.category and self.subcategory.category != self.category:
            raise ValidationError("Подкатегория должна соответствовать выбранной категории")
    
    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)
